# -*- coding: utf-8 -*-
"""Bộ tổng hợp giọng đọc tiếng Việt tự nhiên chuẩn hội thoại người thật (VideoPaint Prosody + Broadcast Mastering).
- Port từ VideoPaint Studio: điều biến ngữ điệu theo từng câu (mở đầu nâng năng lượng, từ chuyển ý tương phản
  "nhưng/tuy nhiên/thực tế/sự thật/hóa ra", câu hỏi `?` lên giọng, cảm thán `!` bật nhấn, dấu `...` trầm lắng,
  câu kết hạ nhịp chắc chắn) + biến thiên nhẹ giữa các câu liên tiếp để KHÔNG nghe đều như robot.
- Hỗ trợ tổng hợp song song `doc_edge_tts_batch()` (asyncio.gather + Semaphore + ThreadPoolExecutor FFmpeg)
  giúp tăng tốc tạo giọng ~3x–4x và tự động retry khi mạng/Edge API chập chờn.
- Chuỗi lọc phòng thu FFmpeg: lọc ù nền, EQ ấm 240Hz, rõ chữ 3.1kHz, khử chói 6.8kHz, nén động phát thanh, limiter.
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
import re
import subprocess
import tempfile
import wave
import numpy as np

FFMPEG_FILTER_STUDIO = (
    'highpass=f=75,'
    'equalizer=f=240:width_type=o:width=1.4:g=1.6,'
    'equalizer=f=3100:width_type=o:width=1.5:g=1.2,'
    'equalizer=f=6800:width_type=o:width=1.2:g=-1.8,'
    'acompressor=threshold=-18dB:ratio=2.3:attack=12:release=140:makeup=1.5,'
    'alimiter=limit=0.92'
)

FEMALE_HINTS = (
    'mẹ', 'me', 'cô', 'co', 'chị', 'chi', 'bà', 'ba', 'nữ', 'nu', 'em gái', 'vợ',
    'lan', 'mai', 'linh', 'vy', 'hà', 'ha', 'hạ', 'an', 'nga', 'hoa', 'trang', 'nhung',
    'ly', 'my', 'thảo', 'thao', 'ngọc', 'ngoc', 'dâu', 'dau', 'mc', 'phi', 'hậu', 'hau',
    'thư', 'thu', 'nương', 'nuong', 'mẫu', 'mau', 'y tá', 'y ta', 'cung nữ', 'ca sĩ',
)

# Bảng cảm xúc từ VideoPaint Studio: (rate_delta_%, pitch_delta_Hz, gain_dB)
EMOTIONS = {
    'neutral': (0, 0, 0.0),
    'excited': (5, 2, 0.8),
    'curious': (-2, 3, 0.2),
    'serious': (-4, -2, 0.3),
    'warm': (-3, 0, 0.1),
    'surprised': (4, 4, 0.9),
    'sad': (-7, -3, -0.5),
    'funny': (4, 2, 0.5),
    'calm': (-5, -1, -0.2),
    'dramatic': (-4, 1, 0.9),
    'whisper': (-6, -2, -1.6),
}

# Ánh xạ cảm xúc tiếng Việt từ tất cả 4 engine (Drama + Story 2D + tự do)
EMOTION_ALIASES = {
    '': 'neutral',
    'n': 'neutral',
    'binh thuong': 'neutral',
    'bình thường': 'neutral',
    'thuong': 'warm',
    'thương': 'warm',
    'ai ngai': 'warm',
    'ái ngại': 'warm',
    'yeu': 'warm',
    'yêu': 'warm',
    'diu dang': 'warm',
    'dịu dàng': 'warm',
    'am': 'warm',
    'ấm': 'warm',
    'am ap': 'warm',
    'ấm áp': 'warm',
    'soc': 'surprised',
    'sốc': 'surprised',
    'hoang': 'surprised',
    'hoảng': 'surprised',
    'giat minh': 'surprised',
    'giật mình': 'surprised',
    'ngac': 'surprised',
    'ngạc': 'surprised',
    'ngac nhien': 'surprised',
    'ngạc nhiên': 'surprised',
    'gian': 'dramatic',
    'giận': 'dramatic',
    'tuc': 'dramatic',
    'tức': 'dramatic',
    'quat': 'dramatic',
    'quát': 'dramatic',
    'khoc': 'sad',
    'khóc': 'sad',
    'buon': 'sad',
    'buồn': 'sad',
    'dau': 'sad',
    'đau': 'sad',
    'lo': 'serious',
    'nghiem': 'serious',
    'nghiêm': 'serious',
    'lanh': 'serious',
    'lạnh': 'serious',
    'vua': 'excited',
    'vênh': 'excited',
    'venh': 'excited',
    'dac y': 'excited',
    'đắc ý': 'excited',
    'cuoi': 'funny',
    'cười': 'funny',
    'vui': 'funny',
    'hai': 'funny',
    'hài': 'funny',
    'ngo': 'curious',
    'ngơ': 'curious',
    'kho hieu': 'curious',
    'khó hiểu': 'curious',
    'met': 'calm',
    'mệt': 'calm',
}

_CONTRAST_PIVOT_RX = re.compile(
    r'^(?:nhưng(?:\s+mà)?|tuy\s+nhiên|ngược\s+lại|thực\s+tế(?:\s+là)?|sự\s+thật(?:\s+là)?|'
    r'hóa\s+ra|bất\s+ngờ(?:\s+là)?|đáng\s+tiếc(?:\s+là)?|trái\s+lại|thế\s+nhưng|'
    r'khoan\s+đã|đợi\s+đã|nhưng\s+đừng|có\s+điều)\b',
    re.I,
)

# Bộ tách cụm hơi thở tiếng Việt port từ VideoPaint Studio (videopaint/audio.py)
_CONJ_RX = re.compile(
    r'\s+(?=(?:nhưng\s+mà|vậy\s+nên|cho\s+nên|vì\s+vậy|tuy\s+nhiên|'
    r'nhưng|nên|mà|thì|rồi|vì|nếu|khi|để|còn|hoặc|và)\s)',
    re.I,
)


def split_sentences(text: str):
    """Tách đoạn văn thành các câu tự nhiên (giữ nguyên dấu ... / … để tính nhịp nghỉ)."""
    raw = str(text or '').strip()
    if not raw:
        return []
    # Bảo vệ viết tắt thông dụng (vd: TP. HCM, ThS. , v.v.)
    guarded = re.sub(r'\b(TP|TS|ThS|BS|KS|Mr|Mrs|Ms|Dr|St|v\.v)\.\s+', lambda m: m.group(1) + '\x00 ', raw)
    parts = [p.replace('\x00', '.').strip() for p in re.split(r'(?<=[.!?…])\s+', guarded) if p.strip()]
    merged = []
    for p in parts:
        if merged and len(p.split()) <= 2 and not merged[-1].endswith(('?', '!')):
            merged[-1] = merged[-1] + ' ' + p
        else:
            merged.append(p)
    return merged or [raw]


def natural_chunks(sentence: str, max_words: int = 10, min_words: int = 3):
    """Tách câu dài thành các cụm hơi thở 3–10 từ theo dấu phẩy/chấm phẩy và liên từ tiếng Việt.
    Giữ lại dấu phẩy ở cuối cụm để Edge-TTS giữ ngữ điệu 'đang nói tiếp' như người thật."""
    s = str(sentence or '').strip()
    if not s:
        return []
    if len(s.split()) <= max_words:
        return [s]

    # Đổi gạch ngang dài thành dấu phẩy nhẹ trước khi tách cụm hơi thở
    s_norm = re.sub(r'\s*[—–]\s*', ', ', s)
    parts = [p.strip() for p in re.split(r'(?<=[,;:])\s+', s_norm) if p.strip()]
    out = []
    for p in parts:
        if len(p.split()) > max_words:
            sub = [x.strip() for x in _CONJ_RX.split(p) if x.strip()]
            if len(sub) > 1:
                for j, sx in enumerate(sub):
                    # Thêm dấu phẩy nhẹ ở cụm giữa nếu chưa có dấu câu để tránh tụt giọng ngang
                    if j < len(sub) - 1 and not sx.endswith((',', ';', ':', '.', '!', '?', '…')):
                        sx = sx + ','
                    out.append(sx)
            else:
                out.append(p)
        else:
            out.append(p)

    # Gộp cụm quá ngắn (< min_words) vào cụm bên cạnh để không bị ngắt cụt
    merged = []
    for p in out:
        if merged and len(p.split()) < min_words:
            merged[-1] = merged[-1] + ' ' + p
        else:
            merged.append(p)
    if len(merged) > 1 and len(merged[0].split()) < min_words:
        merged[1] = merged[0] + ' ' + merged[1]
        merged.pop(0)

    # Nếu vẫn còn cụm quá dài (không có dấu phẩy hay liên từ), chia đôi ở giữa
    final = []
    for p in merged:
        ws = p.split()
        if len(ws) > max_words + 4:
            mid = len(ws) // 2
            left = ' '.join(ws[:mid])
            if not left.endswith((',', ';', ':', '.', '!', '?', '…')):
                left += ','
            final.extend([left, ' '.join(ws[mid:])])
        else:
            final.append(p)
    return final or [s]


def pause_after(s: str, i: int, n: int, is_clause: bool = False) -> float:
    """Khoảng nghỉ hơi thở tự nhiên chuẩn VideoPaint Studio (giây)."""
    if is_clause:
        return 0.10
    if i >= n - 1:
        return 0.0
    st = str(s or '').strip()
    if st.endswith('…') or st.endswith('...'):
        return 0.58
    if st.endswith('?'):
        return 0.42
    if len(st.split()) <= 5:
        return 0.44
    return 0.32 if st.endswith('!') else 0.28


def pre_pause_before(text: str, is_first: bool = False) -> float:
    """Nghỉ nhẹ trước từ chuyển ý tương phản ('Nhưng...', 'Thực tế...', 'Hóa ra...')."""
    if is_first:
        return 0.0
    return 0.045 if _CONTRAST_PIVOT_RX.match(str(text or '').strip()) else 0.0


def _ff(ff=None):
    if ff:
        return ff
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


def _parse_int(val, suffix: str) -> int:
    if isinstance(val, (int, float)):
        return int(round(val))
    s = str(val or '').strip().replace(suffix, '').replace('+', '')
    try:
        return int(round(float(s)))
    except ValueError:
        return 0


def chuan_hoa_tu_nhien(text: str) -> str:
    """Chuyển viết tắt, số, đơn vị tiếng Việt sang dạng đọc mượt mà như người nói chuyện."""
    t = str(text or '').strip()
    t = re.sub(r'\b(\d+)\s*tr\b', r'\1 triệu', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*tỷ\b', r'\1 tỷ', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*k\b', r'\1 nghìn', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*đ\b', r'\1 đồng', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*[–-]\s*(\d+)\b', r'\1 đến \2', t)
    t = re.sub(r'\b24\s*/\s*7\b', 'hai mươi tư trên bảy', t)
    t = re.sub(r'\bVNĐ\b|\bVND\b', 'việt nam đồng', t)
    t = re.sub(r'\bUSD\b', 'đô la Mỹ', t)
    t = re.sub(r'\bGDP\b', 'gi đi pi', t)
    t = re.sub(r'\bAI\b', 'ây ai', t)
    t = re.sub(r'\bCEO\b', 'xi i ô', t)
    t = re.sub(r'\bKPI\b', 'cây pi ai', t)
    t = re.sub(r'\bROI\b', 'a ô ai', t)
    t = re.sub(r'\b3D\b', 'ba đê', t)
    t = re.sub(r'\b2D\b', 'hai đê', t)
    t = re.sub(r'(\d)\s*%', r'\1 phần trăm', t)
    t = re.sub(r'\s*[—–]\s*', ', ', t)
    t = re.sub(r'\s*\.{3,}\s*', ', ', t)
    t = re.sub(r'\s*…\s*', ', ', t)
    t = re.sub(r'\s*,\s*([.!?])', r'\1', t)
    t = re.sub(r'(\s*,\s*){2,}', ', ', t)
    t = re.sub(r'\s+', ' ', t).strip(' ,')
    return t


def chuan_cam_xuc(emotion: str) -> str:
    low = str(emotion or '').strip().lower()
    if low in EMOTIONS:
        return low
    return EMOTION_ALIASES.get(low, 'neutral')


def tinh_ngu_dieu(
    text: str,
    emotion: str = '',
    idx: int = 0,
    total: int = 1,
    base_pitch_hz: int = 0,
    base_rate_pct: int = 0,
    speed: float = 1.0,
):
    """Tính (rate_str, pitch_str, gain_db) chuẩn VideoPaint Studio: điều biến nhẹ theo cảm xúc,
    cấu trúc câu (mở đầu/chuyển ý/hỏi/cảm thán/ngắn nhấn/kết) và biến thiên hash để không đều như robot."""
    raw = str(text or '').strip()
    emo_key = chuan_cam_xuc(emotion)
    rate_d, pitch_d, gain_d = EMOTIONS.get(emo_key, (0, 0, 0.0))

    # Đưa speed (0.8..1.3) vào rate% để bảo toàn cao độ tự nhiên của giọng Neural
    spd_pct = int(round((float(speed or 1.0) - 1.0) * 100))
    b_rate = _parse_int(base_rate_pct, '%') + spd_pct
    b_pitch = _parse_int(base_pitch_hz, 'Hz')
    # Giảm nhẹ cường độ offset cảm xúc (như VideoPaint: 0.65x) để giọng tự nhiên, không bị kịch
    rate_off = round(rate_d * 0.65)
    pitch_off = round(pitch_d * 0.65)
    gain = float(gain_d)

    # 1. Hook mở đầu: nâng năng lượng nhẹ để hút người nghe ngay câu đầu
    if idx == 0 and total > 1:
        rate_off += 1
        pitch_off += 1
        gain += 0.20

    # 2. Từ chuyển ý / tương phản: chùng nhịp tạo trọng lượng lời nói
    if _CONTRAST_PIVOT_RX.match(raw):
        rate_off -= 2
        pitch_off += 1
        gain += 0.30

    # 3. Dấu câu ngữ nghĩa: hỏi lên giọng, cảm thán bật nhấn, ngập ngừng giảm nhịp
    if raw.endswith('?'):
        pitch_off += 2
        rate_off -= 1
    elif raw.endswith('!'):
        rate_off += 2
        pitch_off += 1
        gain += 0.35

    if '...' in raw or '…' in raw:
        rate_off -= 2

    # Câu ngắn nhấn mạnh (<= 5 từ): chậm nhẹ cho thấm ý
    if len(raw.split()) <= 5 and not raw.endswith('!'):
        rate_off -= 2
        pitch_off += 1

    # 4. Câu kết: hạ nhịp ấm áp, chắc chắn
    if total > 2 and idx == total - 1:
        rate_off -= 2
        pitch_off -= 1

    # 5. Biến thiên xác định theo hash (VideoPaint: +-2% rate, +-1Hz pitch)
    h = int(hashlib.md5(f'{idx}|{raw}'.encode('utf-8')).hexdigest()[:4], 16) / 0xFFFF
    rate_off += round((h - 0.5) * 4)
    pitch_off += round(((h * 7) % 1 - 0.5) * 2)

    # Giữ biên độ tự nhiên quanh nền tốc độ & cao độ để không bao giờ nghe máy móc
    rate_off = max(-12, min(14, int(round(rate_off))))
    pitch_off = max(-5, min(6, int(round(pitch_off))))
    rate = max(-25, min(35, b_rate + rate_off))
    pitch = max(-12, min(12, b_pitch + pitch_off))
    gain = max(-2.0, min(2.0, round(gain, 2)))
    return f'{rate:+d}%', f'{pitch:+d}Hz', gain


def _atempo_chain(speed: float) -> str:
    s = max(0.75, min(1.5, float(speed or 1.0)))
    if abs(s - 1.0) < 0.02:
        return ''
    return f'atempo={s:.3f},'


def master_voice_wav(
    in_wav: str,
    out_wav: str,
    speed: float = 1.0,
    gain_db: float = 0.0,
    ff: str = None,
    sr: int = 44100,
) -> str:
    """Áp dụng chuỗi xử lý ấm giọng hội thoại chuẩn phòng thu cho file âm thanh bất kỳ."""
    parts = []
    at = _atempo_chain(speed)
    if at:
        parts.append(at.rstrip(','))
    if abs(float(gain_db or 0.0)) >= 0.1:
        parts.append(f'volume={float(gain_db):+.2f}dB')
    parts.append(FFMPEG_FILTER_STUDIO)
    af = ','.join(parts)
    subprocess.run(
        [_ff(ff), '-v', 'error', '-y', '-i', in_wav, '-af', af, '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16', out_wav],
        check=True,
    )
    return out_wav


def chon_giong_edge_theo_vai(role_name: str, gender_hint: str = '', role_index: int = 0):
    """Chọn giọng Edge Neural tự nhiên kèm biến tấu pitch/rate nhẹ để phân biệt rõ từng vai."""
    low = (role_name or '').strip().lower()
    is_nu = gender_hint == 'nu' or (
        gender_hint != 'nam' and any(re.search(r'(?<!\w)' + re.escape(h) + r'(?!\w)', low) for h in FEMALE_HINTS)
    )
    if low in ('', 'ke', 'kể', 'nguoi_ke', 'người kể', 'narrator'):
        return 'vi-VN-NamMinhNeural', '-1Hz', '+0%'
    if is_nu:
        presets = [
            ('vi-VN-HoaiMyNeural', '+0Hz', '+0%'),
            ('vi-VN-HoaiMyNeural', '+2Hz', '+2%'),
            ('vi-VN-HoaiMyNeural', '-2Hz', '-2%'),
            ('vi-VN-HoaiMyNeural', '+3Hz', '+1%'),
        ]
    else:
        presets = [
            ('vi-VN-NamMinhNeural', '+0Hz', '+0%'),
            ('vi-VN-NamMinhNeural', '-3Hz', '-2%'),
            ('vi-VN-NamMinhNeural', '+2Hz', '+3%'),
            ('vi-VN-NamMinhNeural', '-1Hz', '+2%'),
        ]
    return presets[role_index % len(presets)]


def _normalize_voice_id(voice: str) -> str:
    if voice in ('auto:nam', 'nam'):
        return 'vi-VN-NamMinhNeural'
    if voice in ('auto:nu', 'nu', 'tu_nhien'):
        return 'vi-VN-HoaiMyNeural'
    return voice or 'vi-VN-HoaiMyNeural'


def _run_coro(coro_fn):
    """Chạy coroutine factory an toàn kể cả khi luồng hiện tại đang có asyncio event loop (vd: trong sync_playwright)."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro_fn())
    with ThreadPoolExecutor(max_workers=1) as ex:
        return ex.submit(lambda: asyncio.run(coro_fn())).result()


async def _edge_save_mp3_retry(text: str, mp3_path: str, voice: str, rate: str, pitch: str, retries: int = 5):
    import edge_tts
    base_p = _parse_int(pitch, 'Hz')
    last_err = None
    for attempt in range(max(1, retries)):
        try:
            if attempt >= 3:
                r_try, p_try = '+0%', '+0Hz'
                tx_try = re.sub(r'[,;:]+$', '', str(text or '').strip()) or ' '
            else:
                r_try = rate
                p_try = f'{max(-12, min(12, base_p + (1 if attempt == 1 else -1 if attempt == 2 else 0))):+d}Hz'
                tx_try = text
            comm = edge_tts.Communicate(tx_try, voice=voice, rate=r_try, pitch=p_try)
            await comm.save(mp3_path)
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 256:
                return
            last_err = RuntimeError('Edge-TTS trả về file rỗng')
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.25 * (attempt + 1))
    raise last_err


def _plan_speaking_units(
    raw_text: str,
    emotion: str = '',
    idx: int = 0,
    total: int = 1,
    base_pitch_hz: int = 0,
    base_rate_pct: int = 0,
    speed: float = 1.0,
):
    """Tách 1 đoạn/ô kịch bản thành các đơn vị đọc chuẩn VideoPaint Studio:
    (clean_text, pre_pause_s, post_pause_s, rate_str, pitch_str, gain_db)."""
    raw = str(raw_text or '').strip()
    if not raw:
        return [(' ', 0.0, 0.0, '+0%', '+0Hz', 0.0)]
    sents = split_sentences(raw)
    if not sents:
        sents = [raw]
    spd = max(0.8, float(speed or 1.0))
    units = []
    unit_k = 0
    for si, sent in enumerate(sents):
        chunks = natural_chunks(sent, max_words=10, min_words=3)
        if not chunks:
            chunks = [sent]
        for ci, chunk in enumerate(chunks):
            is_last_chunk = (ci == len(chunks) - 1)
            is_clause = not is_last_chunk
            had_comma = chunk.rstrip().endswith((',', ';', ':'))
            clean = chuan_hoa_tu_nhien(chunk) or ' '
            if is_clause and had_comma and not clean.endswith((',', ';', ':', '.', '!', '?')):
                clean = clean + ','
            # Tính vị trí tương đối câu để mở/kết mượt cả ở cấp đoạn lẫn cấp câu
            eff_idx = idx if (len(sents) == 1 and len(chunks) == 1) else unit_k
            eff_tot = total if (len(sents) == 1 and len(chunks) == 1) else max(total, len(sents) * len(chunks))
            r_str, p_str, gain_db = tinh_ngu_dieu(
                chunk,
                emotion=emotion,
                idx=eff_idx,
                total=eff_tot,
                base_pitch_hz=base_pitch_hz,
                base_rate_pct=base_rate_pct,
                speed=speed,
            )
            pre_p = pre_pause_before(chunk, is_first=(si == 0 and ci == 0)) / spd
            post_p = pause_after(sent if is_last_chunk else chunk, si, len(sents), is_clause=is_clause) / spd
            units.append((clean, round(pre_p, 4), round(post_p, 4), r_str, p_str, gain_db))
            unit_k += 1
    return units


def _decode_trim_mp3(mp3_path: str, ff_bin: str, sr: int = 44100) -> np.ndarray:
    """Giải mã MP3 → mono float32 và cắt khoảng lặng chết đầu/cuối (chừa đệm 22ms/35ms + fade chống tách tiếng)."""
    if not mp3_path or not os.path.exists(mp3_path) or os.path.getsize(mp3_path) < 128:
        return np.zeros(int(0.15 * sr), dtype=np.float32)
    try:
        raw = subprocess.run(
            [ff_bin, '-v', 'error', '-i', mp3_path, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'],
            capture_output=True,
            check=True,
        ).stdout
    except Exception:
        return np.zeros(int(0.15 * sr), dtype=np.float32)
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if len(x) < 256:
        return x
    win = max(64, int(0.010 * sr))
    env = np.convolve(np.abs(x), np.ones(win, dtype=np.float32) / win, mode='same')
    thr = max(0.0025, float(env.max()) * 0.025)
    nz = np.nonzero(env > thr)[0]
    if len(nz) == 0:
        return np.zeros(int(0.12 * sr), dtype=np.float32)
    head = int(0.022 * sr)
    tail = int(0.035 * sr)
    s0 = max(0, int(nz[0]) - head)
    s1 = min(len(x), int(nz[-1]) + tail)
    y = x[s0:s1].copy()
    fi = min(int(0.008 * sr), len(y) // 4)
    fo = min(int(0.010 * sr), len(y) // 4)
    if fi > 1:
        y[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
    if fo > 1:
        y[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    return y


def doc_edge_tts(
    text: str,
    out_wav: str,
    voice: str = 'vi-VN-HoaiMyNeural',
    rate: str = '+0%',
    pitch: str = '+0Hz',
    speed: float = 1.0,
    emotion: str = '',
    idx: int = 0,
    total: int = 1,
    ff: str = None,
    sr: int = 44100,
) -> str:
    """Đọc 1 đoạn bằng Microsoft Edge Neural TTS theo đúng nhịp tách câu & cụm hơi thở VideoPaint Studio."""
    doc_edge_tts_batch(
        [{
            'text': text,
            'out_wav': out_wav,
            'voice': voice,
            'rate': rate,
            'pitch': pitch,
            'speed': speed,
            'emotion': emotion,
            'idx': idx,
            'total': total,
        }],
        ff=ff,
        sr=sr,
        concurrency=4,
    )
    return out_wav


def doc_edge_tts_batch(items, ff: str = None, sr: int = 44100, concurrency: int = 8):
    """Tổng hợp song song hàng loạt câu/cụm thoại chuẩn VideoPaint Studio:
    Tách mỗi block thành câu + cụm hơi thở 3–10 từ → gọi Edge-TTS song song →
    cắt khoảng lặng chết → nối bằng nhịp nghỉ hơi thở tự nhiên → master phòng thu 1 lần.
    items: list[dict] với khóa {'text', 'out_wav', 'voice', 'pitch', 'rate', 'speed', 'emotion', 'idx', 'total'}
    """
    if not items:
        return []
    workers = max(6, min(10, int(concurrency or 8)))
    flat_chunks = []  # (item_pos, chunk_pos, clean, mp3_tmp, v_id, r_str, p_str, pre_p, post_p, gain_db)
    item_buckets = [[] for _ in items]
    item_gains = [0.0 for _ in items]

    for pos, it in enumerate(items):
        raw = str(it.get('text') or '').strip()
        v_id = _normalize_voice_id(it.get('voice', 'vi-VN-HoaiMyNeural'))
        idx = it.get('idx', pos)
        total = it.get('total', len(items))
        units = _plan_speaking_units(
            raw,
            emotion=it.get('emotion', ''),
            idx=idx,
            total=total,
            base_pitch_hz=_parse_int(it.get('pitch', '+0Hz'), 'Hz'),
            base_rate_pct=_parse_int(it.get('rate', '+0%'), '%'),
            speed=float(it.get('speed', 1.0) or 1.0),
        )
        if units:
            item_gains[pos] = sum(u[5] for u in units) / len(units)
        for cpos, (clean, pre_p, post_p, r_str, p_str, gain_db) in enumerate(units):
            fd, mp3_tmp = tempfile.mkstemp(suffix='.mp3')
            os.close(fd)
            entry = (pos, cpos, clean, mp3_tmp, v_id, r_str, p_str, pre_p, post_p, gain_db)
            flat_chunks.append(entry)
            item_buckets[pos].append(entry)

    async def _run_all():
        sem = asyncio.Semaphore(workers)

        async def _one(clean, mp3_tmp, v_id, r_str, p_str):
            async with sem:
                await _edge_save_mp3_retry(clean, mp3_tmp, voice=v_id, rate=r_str, pitch=p_str)

        await asyncio.gather(*[_one(c[2], c[3], c[4], c[5], c[6]) for c in flat_chunks])

    ff_bin = _ff(ff)

    def _stitch_and_master(pos: int):
        bucket = item_buckets[pos]
        out_wav = items[pos]['out_wav']
        pieces = []
        for _, _, _, mp3_tmp, _, _, _, pre_p, post_p, gain_db in bucket:
            if pre_p > 0.005:
                pieces.append(np.zeros(int(pre_p * sr), dtype=np.float32))
            pcm = _decode_trim_mp3(mp3_tmp, ff_bin, sr=sr)
            if abs(gain_db - item_gains[pos]) >= 0.15 and len(pcm) > 0:
                pcm = np.clip(pcm * (10.0 ** ((gain_db - item_gains[pos]) / 20.0)), -1.0, 1.0)
            pieces.append(pcm)
            if post_p > 0.005:
                pieces.append(np.zeros(int(post_p * sr), dtype=np.float32))
        joined = np.concatenate(pieces) if pieces else np.zeros(int(0.5 * sr), dtype=np.float32)
        fd, raw_wav = tempfile.mkstemp(suffix='.wav')
        os.close(fd)
        try:
            with wave.open(raw_wav, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes((np.clip(joined, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())
            master_voice_wav(raw_wav, out_wav, speed=1.0, gain_db=item_gains[pos], ff=ff_bin, sr=sr)
        finally:
            if os.path.exists(raw_wav):
                try:
                    os.remove(raw_wav)
                except OSError:
                    pass

    try:
        _run_coro(_run_all)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_stitch_and_master, pos) for pos in range(len(items))]
            for fut in futs:
                fut.result()
    finally:
        for entry in flat_chunks:
            mp3_tmp = entry[3]
            if os.path.exists(mp3_tmp):
                try:
                    os.remove(mp3_tmp)
                except OSError:
                    pass
    return [it['out_wav'] for it in items]
