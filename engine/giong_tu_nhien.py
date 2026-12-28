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
import os
import re
import subprocess
import tempfile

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
    """Tính (rate_str, pitch_str, gain_db) chuẩn hội thoại người thật theo cảm xúc và vị trí câu."""
    raw = str(text or '').strip()
    emo_key = chuan_cam_xuc(emotion)
    rate_d, pitch_d, gain_d = EMOTIONS.get(emo_key, (0, 0, 0.0))

    # Đưa speed (0.8..1.3) vào rate% để bảo toàn cao độ tự nhiên của giọng Neural
    spd_pct = int(round((float(speed or 1.0) - 1.0) * 100))
    rate = _parse_int(base_rate_pct, '%') + rate_d + spd_pct
    pitch = _parse_int(base_pitch_hz, 'Hz') + pitch_d
    gain = float(gain_d)

    # 1. Hook mở đầu: tươi và hút người nghe ngay từ câu đầu tiên
    if idx == 0 and total > 1:
        rate += 1
        pitch += 1
        gain += 0.25

    # 2. Từ chuyển ý / tương phản: chùng nhịp nhẹ để tạo trọng lượng lời nói
    if _CONTRAST_PIVOT_RX.match(raw):
        rate -= 2
        pitch += 1
        gain += 0.35

    # 3. Dấu câu ngữ nghĩa: hỏi lên giọng, cảm thán nhấn lực, ngập ngừng giảm nhịp
    if raw.endswith('?'):
        pitch += 2
        rate -= 1
    elif raw.endswith('!'):
        rate += 2
        pitch += 1
        gain += 0.40

    if '...' in raw or '…' in raw:
        rate -= 2

    # 4. Câu kết: hạ nhịp chắc chắn, ấm áp
    if total > 2 and idx == total - 1:
        rate -= 2
        pitch -= 1

    # 5. Biến thiên vi mô như người nói thật (không bao giờ 2 câu kề nhau phẳng đều giống nhau)
    jitter = (idx % 3) - 1  # -1, 0, +1
    if emo_key == 'neutral':
        rate += jitter
        pitch += jitter
    else:
        rate += 1 if idx % 2 == 0 else 0

    rate = max(-25, min(35, int(round(rate))))
    pitch = max(-12, min(12, int(round(pitch))))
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


async def _edge_save_mp3_retry(text: str, mp3_path: str, voice: str, rate: str, pitch: str, retries: int = 3):
    import edge_tts
    base_p = _parse_int(pitch, 'Hz')
    last_err = None
    for attempt in range(max(1, retries)):
        try:
            p_try = f'{max(-12, min(12, base_p + (1 if attempt == 1 else -1 if attempt == 2 else 0))):+d}Hz'
            comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=p_try)
            await comm.save(mp3_path)
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 256:
                return
            last_err = RuntimeError('Edge-TTS trả về file rỗng')
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.35 * (attempt + 1))
    raise last_err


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
    """Đọc 1 câu bằng Microsoft Edge Neural TTS có ngữ điệu hội thoại như người thật."""
    raw = str(text or '').strip()
    clean = chuan_hoa_tu_nhien(raw) or ' '
    v_id = _normalize_voice_id(voice)
    r_str, p_str, gain_db = tinh_ngu_dieu(
        raw,
        emotion=emotion,
        idx=idx,
        total=total,
        base_pitch_hz=_parse_int(pitch, 'Hz'),
        base_rate_pct=_parse_int(rate, '%'),
        speed=speed,
    )
    fd, mp3_tmp = tempfile.mkstemp(suffix='.mp3')
    os.close(fd)
    try:
        asyncio.run(_edge_save_mp3_retry(clean, mp3_tmp, voice=v_id, rate=r_str, pitch=p_str))
        master_voice_wav(mp3_tmp, out_wav, speed=1.0, gain_db=gain_db, ff=ff, sr=sr)
    finally:
        if os.path.exists(mp3_tmp):
            try:
                os.remove(mp3_tmp)
            except OSError:
                pass
    return out_wav


def doc_edge_tts_batch(items, ff: str = None, sr: int = 44100, concurrency: int = 4):
    """Tổng hợp hàng loạt câu thoại song song bằng asyncio.gather + FFmpeg ThreadPoolExecutor.
    items: list[dict] với khóa {'text', 'out_wav', 'voice', 'pitch', 'rate', 'speed', 'emotion', 'idx', 'total'}
    """
    if not items:
        return []
    workers = max(1, min(int(concurrency or 4), len(items)))
    prepared = []
    for pos, it in enumerate(items):
        raw = str(it.get('text') or '').strip()
        clean = chuan_hoa_tu_nhien(raw) or ' '
        v_id = _normalize_voice_id(it.get('voice', 'vi-VN-HoaiMyNeural'))
        idx = it.get('idx', pos)
        total = it.get('total', len(items))
        r_str, p_str, gain_db = tinh_ngu_dieu(
            raw,
            emotion=it.get('emotion', ''),
            idx=idx,
            total=total,
            base_pitch_hz=_parse_int(it.get('pitch', '+0Hz'), 'Hz'),
            base_rate_pct=_parse_int(it.get('rate', '+0%'), '%'),
            speed=float(it.get('speed', 1.0) or 1.0),
        )
        fd, mp3_tmp = tempfile.mkstemp(suffix='.mp3')
        os.close(fd)
        prepared.append((clean, mp3_tmp, it['out_wav'], v_id, r_str, p_str, gain_db))

    async def _run_all():
        sem = asyncio.Semaphore(workers)

        async def _one(clean, mp3_tmp, v_id, r_str, p_str):
            async with sem:
                await _edge_save_mp3_retry(clean, mp3_tmp, voice=v_id, rate=r_str, pitch=p_str)

        await asyncio.gather(*[_one(c, m, v, r, p) for c, m, _, v, r, p, _ in prepared])

    ff_bin = _ff(ff)
    try:
        asyncio.run(_run_all())
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [
                ex.submit(master_voice_wav, mp3_tmp, out_wav, 1.0, gain_db, ff_bin, sr)
                for _, mp3_tmp, out_wav, _, _, _, gain_db in prepared
            ]
            for fut in futs:
                fut.result()
    finally:
        for _, mp3_tmp, _, _, _, _, _ in prepared:
            if os.path.exists(mp3_tmp):
                try:
                    os.remove(mp3_tmp)
                except OSError:
                    pass
    return [it['out_wav'] for it in items]
