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
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import hashlib
import io
import json
import math
import multiprocessing
import os
import platform
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
import numpy as np

FFMPEG_FILTER_STUDIO = (
    'highpass=f=80,'
    'equalizer=f=220:width_type=o:width=1.4:g=1.2,'
    'equalizer=f=3200:width_type=o:width=1.5:g=1.0,'
    'equalizer=f=7000:width_type=o:width=1.2:g=-1.5,'
    'acompressor=threshold=-19dB:ratio=2.0:attack=12:release=140:makeup=1.2,'
    'alimiter=limit=0.94'
)

FEMALE_HINTS = (
    'mẹ', 'me', 'cô', 'co', 'chị', 'chi', 'bà', 'ba', 'nữ', 'nu', 'em gái', 'vợ',
    'lan', 'mai', 'linh', 'vy', 'hà', 'ha', 'hạ', 'an', 'nga', 'hoa', 'trang', 'nhung',
    'ly', 'my', 'thảo', 'thao', 'ngọc', 'ngoc', 'dâu', 'dau', 'mc', 'phi', 'hậu', 'hau',
    'thư', 'thu', 'nương', 'nuong', 'mẫu', 'mau', 'y tá', 'y ta', 'cung nữ', 'ca sĩ',
)

# Tốc độ nền kể chuyện tiếng Việt tự nhiên cho Edge Neural (+4%, ấm rõ có nhịp thở)
BASE_VI_EDGE_RATE = 4

# Bảng cảm xúc hội thoại tự nhiên (16 trạng thái drama): (rate_delta_%, pitch_delta_Hz, gain_dB)
EMOTIONS = {
    'neutral':    (0, 0, 0.0),
    'excited':    (7, 4, 1.0),
    'curious':    (2, 4, 0.3),
    'serious':    (-4, -3, 0.4),
    'warm':       (-6, 1, -0.5),
    'surprised':  (9, 6, 1.3),
    'sad':        (-10, -4, -1.4),
    'funny':      (6, 4, 0.8),
    'calm':       (-8, -2, -0.6),
    'dramatic':   (8, 5, 1.8),
    'whisper':    (-10, -4, -2.2),
    'fear':       (4, 6, -0.8),
    'smug':       (-5, -3, 0.5),
    'menacing':   (-10, -7, 0.6),
    'shy':        (-6, 4, -1.0),
    'determined': (4, -1, 1.3),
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
    'phẫn nộ': 'dramatic',
    'phan no': 'dramatic',
    'gào': 'dramatic',
    'gao': 'dramatic',
    'khoc': 'sad',
    'khóc': 'sad',
    'buon': 'sad',
    'buồn': 'sad',
    'dau': 'sad',
    'đau': 'sad',
    'tủi thân': 'sad',
    'tui than': 'sad',
    'lo': 'fear',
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
    'thì thầm': 'whisper',
    'thi tham': 'whisper',
    'nói nhỏ': 'whisper',
    'noi nho': 'whisper',
    'whisper': 'whisper',
    # 6 trạng thái drama viral mới
    'deu': 'smug',
    'đểu': 'smug',
    'cười đểu': 'smug',
    'cuoi deu': 'smug',
    'nhếch mép': 'smug',
    'nhech mep': 'smug',
    'mưu mô': 'smug',
    'muu mo': 'smug',
    'gian xảo': 'smug',
    'gian xao': 'smug',
    'khẩy': 'smug',
    'khay': 'smug',
    'cười khẩy': 'smug',
    'cuoi khay': 'smug',
    'khinh': 'smug',
    'khinh bỉ': 'smug',
    'khinh bi': 'smug',
    'coi thường': 'smug',
    'coi thuong': 'smug',
    'liếc': 'smug',
    'liec': 'smug',
    'ghê tởm': 'smug',
    'ghe tom': 'smug',
    'am_anh': 'menacing',
    'ám ảnh': 'menacing',
    'am anh': 'menacing',
    'độc ác': 'menacing',
    'doc ac': 'menacing',
    'sát khí': 'menacing',
    'sat khi': 'menacing',
    'nguy hiểm': 'menacing',
    'nguy hiem': 'menacing',
    'nham hiểm': 'menacing',
    'nham hiem': 'menacing',
    'lạnh gáy': 'menacing',
    'lanh gay': 'menacing',
    'so_hai': 'fear',
    'sợ hãi': 'fear',
    'so hai': 'fear',
    'hoảng loạn': 'fear',
    'hoang loan': 'fear',
    'tái mặt': 'fear',
    'tai mat': 'fear',
    'kinh hãi': 'fear',
    'kinh hai': 'fear',
    'run sợ': 'fear',
    'run so': 'fear',
    'run': 'fear',
    'sợ': 'fear',
    'so': 'fear',
    'ngai': 'shy',
    'ngại': 'shy',
    'đỏ mặt': 'shy',
    'do mat': 'shy',
    'xấu hổ': 'shy',
    'xau ho': 'shy',
    'e thẹn': 'shy',
    'e then': 'shy',
    'bẽn lẽn': 'shy',
    'ben len': 'shy',
    'quyet_tam': 'determined',
    'quyết tâm': 'determined',
    'quyet tam': 'determined',
    'rực lửa': 'determined',
    'ruc lua': 'determined',
    'kiên cường': 'determined',
    'kien cuong': 'determined',
    'mạnh mẽ': 'determined',
    'manh me': 'determined',
    'bản lĩnh': 'determined',
    'ban linh': 'determined',
    'hùng hồn': 'determined',
    'hung hon': 'determined',
}

# Tham số diễn xuất VieNeu-TTS v3-Turbo + FFmpeg Mastering cho từng cảm xúc:
# (tempo_mul, semitones, eq_mode, max_pause_s, target_pause_s, tremolo_hz, gain_db)
VIENEU_EMOTION_ACTING = {
    'dramatic':   (1.04, +0.25, 'shout',   0.48, 0.24, 0.0, +1.8),
    'surprised':  (1.05, +0.45, 'bright',  0.48, 0.24, 0.0, +1.2),
    'sad':        (0.90, -0.35, 'soft',    0.74, 0.38, 0.0, -1.4),
    'fear':       (1.02, +0.40, 'soft',    0.52, 0.25, 0.0, -0.6),
    'menacing':   (0.91, -0.45, 'dark',    0.66, 0.34, 0.0, +0.5),
    'smug':       (0.95, -0.20, 'bright',  0.56, 0.28, 0.0, +0.5),
    'funny':      (1.02, +0.35, 'bright',  0.50, 0.24, 0.0, +0.8),
    'excited':    (1.04, +0.35, 'bright',  0.48, 0.24, 0.0, +1.0),
    'determined': (1.01, -0.10, 'shout',   0.50, 0.25, 0.0, +1.3),
    'warm':       (0.93, +0.10, 'warm',    0.66, 0.33, 0.0, -0.6),
    'shy':        (0.94, +0.30, 'warm',    0.64, 0.32, 0.0, -0.8),
    'whisper':    (0.90, -0.25, 'whisper', 0.68, 0.34, 0.0, -2.1),
    'curious':    (0.99, +0.35, 'bright',  0.54, 0.26, 0.0, +0.3),
    'serious':    (0.95, -0.25, 'dark',    0.58, 0.28, 0.0, +0.4),
    'calm':       (0.92, -0.10, 'warm',    0.68, 0.34, 0.0, -0.4),
    'neutral':    (0.97,  0.00, 'studio',  0.56, 0.26, 0.0,  0.0),
}

_EQ_PRESETS = {
    'studio': FFMPEG_FILTER_STUDIO,
    'shout': (
        'highpass=f=95,'
        'equalizer=f=240:width_type=o:width=1.4:g=0.8,'
        'equalizer=f=2800:width_type=o:width=1.2:g=3.2,'
        'equalizer=f=5800:width_type=o:width=1.2:g=-1.2,'
        'acompressor=threshold=-20dB:ratio=3.2:attack=8:release=110:makeup=2.2'
    ),
    'dark': (
        'highpass=f=65,'
        'equalizer=f=150:width_type=o:width=1.3:g=3.2,'
        'equalizer=f=320:width_type=o:width=1.3:g=1.4,'
        'equalizer=f=4500:width_type=o:width=1.2:g=-2.8,'
        'lowpass=f=9500,'
        'acompressor=threshold=-19dB:ratio=2.6:attack=14:release=160:makeup=1.5'
    ),
    'soft': (
        'highpass=f=85,'
        'equalizer=f=260:width_type=o:width=1.4:g=1.8,'
        'equalizer=f=3600:width_type=o:width=1.3:g=-2.2,'
        'lowpass=f=10500,'
        'acompressor=threshold=-21dB:ratio=1.8:attack=18:release=180:makeup=1.0'
    ),
    'warm': (
        'highpass=f=75,'
        'equalizer=f=210:width_type=o:width=1.4:g=2.4,'
        'equalizer=f=2900:width_type=o:width=1.5:g=0.5,'
        'equalizer=f=6500:width_type=o:width=1.3:g=-2.0,'
        'acompressor=threshold=-20dB:ratio=2.0:attack=14:release=150:makeup=1.0'
    ),
    'bright': (
        'highpass=f=90,'
        'equalizer=f=220:width_type=o:width=1.4:g=0.5,'
        'equalizer=f=3400:width_type=o:width=1.3:g=2.6,'
        'equalizer=f=7200:width_type=o:width=1.2:g=0.8,'
        'acompressor=threshold=-19dB:ratio=2.4:attack=10:release=130:makeup=1.5'
    ),
    'whisper': (
        'highpass=f=120,'
        'equalizer=f=300:width_type=o:width=1.5:g=-1.2,'
        'equalizer=f=4800:width_type=o:width=1.2:g=2.4,'
        'lowpass=f=11000,'
        'acompressor=threshold=-24dB:ratio=2.2:attack=16:release=170:makeup=1.0'
    ),
}


def emotion_target_rms(emotion: str) -> float:
    """Trả về mức âm lượng RMS mục tiêu theo cảm xúc để tạo tương phản động thật giữa quát/thì thầm/khóc."""
    emo = chuan_cam_xuc(emotion)
    return {
        'whisper': 0.130,
        'sad': 0.145,
        'fear': 0.145,
        'warm': 0.155,
        'shy': 0.155,
        'neutral': 0.170,
        'serious': 0.170,
        'curious': 0.170,
        'calm': 0.170,
        'menacing': 0.170,
        'funny': 0.185,
        'smug': 0.185,
        'surprised': 0.195,
        'excited': 0.195,
        'determined': 0.195,
        'dramatic': 0.212,
    }.get(emo, 0.170)

_CONTRAST_PIVOT_RX = re.compile(
    r'^(?:nhưng(?:\s+mà)?|tuy\s+nhiên|ngược\s+lại|thực\s+tế(?:\s+là)?|sự\s+thật(?:\s+là)?|'
    r'hóa\s+ra|bất\s+ngờ(?:\s+là)?|đáng\s+tiếc(?:\s+là)?|trái\s+lại|thế\s+nhưng|'
    r'khoan\s+đã|đợi\s+đã|nhưng\s+đừng|có\s+điều)\b',
    re.I,
)

# Bộ tách cụm hơi thở tiếng Việt port từ VideoPaint Studio (videopaint/audio.py)
_CONJ_RX = re.compile(
    r'\s+(?=(?:nhưng\s+mà|vậy\s+nên|cho\s+nên|vì\s+vậy|tuy\s+nhiên|'
    r'nhưng|(?<!trở\s)(?<!tạo\s)nên|mà|thì|rồi|vì|nếu|khi|để|còn|hoặc|và)\s)',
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


def natural_chunks(sentence: str, max_words: int = 18, min_words: int = 4):
    """Chỉ tách các câu rất dài (> 18 từ) thành cụm hơi thở tự nhiên theo dấu phẩy/liên từ;
    giữ nguyên câu thoại thông thường để giọng Neural nối âm, ngắt nhịp liền mạch như người nói chuyện thật."""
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
    """Khoảng nghỉ hơi thở tự nhiên như người kể chuyện thật (giây)."""
    if is_clause:
        return 0.14
    if i >= n - 1:
        return 0.0
    st = str(s or '').strip()
    if st.endswith('…') or st.endswith('...'):
        return 0.48
    if st.endswith('?'):
        return 0.38
    if len(st.split()) <= 5:
        return 0.32
    return 0.30 if st.endswith('!') else 0.28


def pre_pause_before(text: str, is_first: bool = False) -> float:
    """Nghỉ lấy hơi rõ ràng trước từ chuyển ý tương phản ('Nhưng...', 'Thực tế là...', 'Hóa ra...')."""
    if is_first:
        return 0.0
    return 0.18 if _CONTRAST_PIVOT_RX.match(str(text or '').strip()) else 0.0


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


_EMO_RULES = [
    ('surprised', re.compile(r'(\?!|!\?|\b(?:sốc|chấn động|bất ngờ|không thể tin|giật mình|ngỡ ngàng|cái gì|kinh ngạc|vỡ lẽ|hóa ra là)\b)', re.I)),
    ('dramatic',  re.compile(r'\b(?:cảnh báo|sai lầm|cái bẫy|nguy hiểm|đừng bao giờ|tuyệt đối tránh|phẫn nộ|lừa đảo|bắt giữ|phạm tội|diệt khẩu|ác mộng|đe dọa|bóc trần)\b', re.I)),
    ('sad',       re.compile(r'\b(?:buồn|khóc|đau lòng|tội lỗi|trì hoãn|kiệt sức|mệt mỏi|uể oải|cô đơn|mất mát|tiếc nuối|thất bại|trằn trọc|đáng tiếc|rỗng túi|áp lực|tổn thương|bất lực|tụt dốc|gục ngã)\b', re.I)),
    ('excited',   re.compile(r'\b(?:tuyệt vời|chúc mừng|thành công|vỡ òa|kỷ lục|bứt phá|tăng vọt|đột phá|siêu nhanh|xuất sắc|dẫn đầu|chiến thắng|hào hứng|phấn khích)\b', re.I)),
    ('funny',     re.compile(r'\b(?:hạnh phúc|vui vẻ|mỉm cười|nhẹ nhõm|tươi sáng|hài hước|dí dỏm|buồn cười|ngọt ngào|rạng rỡ|tuyệt hảo)\b', re.I)),
    ('warm',      re.compile(r'\b(?:tha thứ|chữa lành|bình an|gia đình|yêu thương|dịu dàng|ấm áp|nhẹ nhàng|đừng lo|an yên|biết ơn|tự thương|lưu video|theo dõi kênh|chia sẻ nhé|bình luận nhé)\b', re.I)),
    ('serious',   re.compile(r'\b(?:tuy nhiên|thực tế là|sự thật là|nguyên nhân|bản chất|quy tắc|bước ngoặt|nghiêm túc|trọng tâm|phân tích|báo cáo)\b', re.I)),
]


def infer_vietnamese_emotion(text: str, idx: int = 0, total: int = 1, default: str = 'neutral') -> str:
    """Tự suy luận cảm xúc giàu nhịp điệu cho câu tiếng Việt (ưu tiên thẻ [...] -> dấu câu -> từ khóa -> vị trí câu)."""
    inline = extract_bracket_emotion(text)
    if inline:
        return inline
    clean = strip_vina_tags(text)
    if not clean:
        return chuan_cam_xuc(default)
    for emo, rx in _EMO_RULES:
        if rx.search(clean):
            # Nếu là câu kết có chữ 'lưu video'/'theo dõi kênh' thì ưu tiên ấm áp
            if emo == 'warm' and idx < total - 1 and '?' in clean:
                continue
            return emo
    if '?' in clean:
        return 'curious'
    if clean.endswith('!') or clean.count('!') >= 1:
        return 'excited'
    if total > 2 and idx == total - 1:
        return 'warm'
    if total > 1 and idx == 0:
        return 'curious' if re.search(r'\b(?:tại sao|vì sao|bạn có biết|có bao giờ|làm thế nào)\b', clean, re.I) else 'excited'
    return chuan_cam_xuc(default)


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

    # Đưa speed (0.8..1.3) vào rate% trên nền tốc độ nói chuyện tự nhiên (+14%)
    spd_pct = int(round((float(speed or 1.0) - 1.0) * 100))
    b_rate = BASE_VI_EDGE_RATE + _parse_int(base_rate_pct, '%') + spd_pct
    b_pitch = _parse_int(base_pitch_hz, 'Hz')
    # Cường độ cảm xúc giàu biểu cảm như diễn viên lồng tiếng drama thật
    rate_off = round(rate_d * 0.95)
    pitch_off = round(pitch_d * 0.95)
    gain = float(gain_d)

    # 1. Hook mở đầu: tươi và nhanh nhẹn
    if idx == 0 and total > 1:
        rate_off += 2
        pitch_off += 1
        gain += 0.25

    # 2. Từ chuyển ý / tương phản: nhấn rõ kịch tính
    if _CONTRAST_PIVOT_RX.match(raw):
        rate_off -= 2
        pitch_off += 2
        gain += 0.40

    # 3. Dấu câu ngữ nghĩa: hỏi lên giọng, cảm thán bật nhấn, ngập ngừng chùng sâu
    if raw.endswith('?!') or raw.endswith('!?'):
        rate_off += 4
        pitch_off += 4
        gain += 0.55
    elif raw.endswith('?'):
        pitch_off += 3
    elif raw.endswith('!'):
        rate_off += 4
        pitch_off += 2
        gain += 0.45

    if '...' in raw or '…' in raw:
        rate_off -= 3
        pitch_off -= 1

    # 4. Câu kết: hạ nhịp ấm áp vừa đủ
    if total > 2 and idx == total - 1:
        rate_off -= 2
        pitch_off -= 1

    # 5. Biến thiên xác định theo hash (+-2% rate, +-1Hz pitch)
    h = int(hashlib.md5(f'{idx}|{raw}'.encode('utf-8')).hexdigest()[:4], 16) / 0xFFFF
    rate_off += round((h - 0.5) * 4)
    pitch_off += round(((h * 7) % 1 - 0.5) * 2)

    # Biên độ giàu cảm xúc drama nhưng vẫn giữ trong ngưỡng tự nhiên không méo tiếng
    rate_off = max(-16, min(20, int(round(rate_off))))
    pitch_off = max(-9, min(9, int(round(pitch_off))))
    rate = max(-18, min(42, b_rate + rate_off))
    pitch = max(-11, min(11, b_pitch + pitch_off))
    gain = max(-2.8, min(2.5, round(gain, 2)))
    return f'{rate:+d}%', f'{pitch:+d}Hz', gain


def _atempo_chain(speed: float) -> str:
    s = max(0.50, min(2.2, float(speed or 1.0)))
    if abs(s - 1.0) < 0.015:
        return ''
    parts = []
    while s > 2.0:
        parts.append('atempo=2.000')
        s /= 2.0
    while s < 0.5:
        parts.append('atempo=0.500')
        s /= 0.5
    if abs(s - 1.0) >= 0.015:
        parts.append(f'atempo={s:.3f}')
    return ','.join(parts) + ',' if parts else ''


def master_voice_wav(
    in_wav: str,
    out_wav: str,
    speed: float = 1.0,
    gain_db: float = 0.0,
    ff: str = None,
    sr: int = 44100,
    emotion: str = '',
    apply_pitch: bool = True,
    engine_mode: str = 'vieneu',
) -> str:
    """Áp dụng chuỗi diễn xuất + xử lý âm thanh phòng thu theo cảm xúc (pitch shift, EQ sắc thái, rung giọng, limiter)."""
    emo_key = chuan_cam_xuc(emotion) if emotion else ''
    if engine_mode == 'vina' and emo_key:
        _, _, _, semitones, eq_mode, _, _, tremolo_hz, _ = VINA_EMOTION_ACTING.get(
            emo_key, VINA_EMOTION_ACTING['neutral']
        )
    else:
        _, semitones, eq_mode, _, _, tremolo_hz, _ = VIENEU_EMOTION_ACTING.get(
            emo_key, (1.0, 0.0, 'studio', 0.30, 0.14, 0.0, 0.0)
        )
    parts = []
    eff_speed = float(speed or 1.0)
    if apply_pitch and abs(semitones) >= 0.05:
        in_sr = int(sr)
        try:
            with wave.open(in_wav, 'rb') as wf_in:
                in_sr = int(wf_in.getframerate() or sr)
        except Exception:
            in_sr = int(sr)
        ratio = 2.0 ** (semitones / 12.0)
        parts.append(f'asetrate={int(round(in_sr * ratio))},aresample={sr}')
        eff_speed = eff_speed / ratio
    at = _atempo_chain(eff_speed)
    if at:
        parts.append(at.rstrip(','))
    if abs(float(gain_db or 0.0)) >= 0.1:
        parts.append(f'volume={float(gain_db):+.2f}dB')
    parts.append(_EQ_PRESETS.get(eq_mode, FFMPEG_FILTER_STUDIO))
    if tremolo_hz > 0:
        parts.append(f'tremolo=f={tremolo_hz:.1f}:d=0.14')
    parts.append('alimiter=limit=0.94')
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
        return 'vi-VN-NamMinhNeural', '-1Hz', '+2%'
    if is_nu:
        presets = [
            ('vi-VN-HoaiMyNeural', '+0Hz', '+0%'),
            ('vi-VN-HoaiMyNeural', '+2Hz', '+3%'),
            ('vi-VN-HoaiMyNeural', '-2Hz', '+1%'),
            ('vi-VN-HoaiMyNeural', '+3Hz', '+2%'),
        ]
    else:
        presets = [
            ('vi-VN-NamMinhNeural', '+0Hz', '+0%'),
            ('vi-VN-NamMinhNeural', '-2Hz', '+1%'),
            ('vi-VN-NamMinhNeural', '+2Hz', '+3%'),
            ('vi-VN-NamMinhNeural', '-3Hz', '+0%'),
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
            if attempt >= 2:
                r_try, p_try = '+0%', '+0Hz'
                tx_try = re.sub(r'[,;:]+$', '', str(text or '').strip()) or ' '
            else:
                r_try = rate
                p_val = max(-5, min(5, base_p + (1 if attempt == 1 else 0)))
                p_try = f'{p_val:+d}Hz'
                tx_try = text
            comm = edge_tts.Communicate(tx_try, voice=voice, rate=r_try, pitch=p_try)
            await comm.save(mp3_path)
            if os.path.exists(mp3_path) and os.path.getsize(mp3_path) > 256:
                return
            last_err = RuntimeError('Edge-TTS trả về file rỗng')
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.6 * (attempt + 1))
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
    """Tách 1 đoạn/ô kịch bản thành các đơn vị đọc tự nhiên:
    Câu thoại thông thường (<= 28 từ và <= 180 ký tự) giữ NGUYÊN 1 lượt đọc để Neural nối âm tự nhiên;
    chỉ tách khi đoạn quá dài theo ranh giới câu (max_words=26)."""
    raw = str(raw_text or '').strip()
    if not raw:
        return [(' ', 0.0, 0.0, '+0%', '+0Hz', 0.0)]
    spd = max(0.8, float(speed or 1.0))
    # Tách nhịp ngập ngừng (...) / (…) / (?!) để tạo khoảng lặng kịch tính thật ngay cả với câu ngắn
    if len(raw.split()) <= 28 and len(raw) <= 180:
        hes_parts = [p.strip() for p in re.split(r'(\.{3,}|…|\?!|\!\?)', raw) if p and p.strip()]
        if len(raw.split()) > 6 and len(hes_parts) >= 3:
            segs = []
            buf = ''
            for tok in hes_parts:
                if re.fullmatch(r'\.{3,}|…|\?!|\!\?', tok):
                    if buf.strip():
                        segs.append((buf.strip(), tok))
                    buf = ''
                else:
                    buf = (buf + ' ' + tok).strip() if buf else tok
            if buf.strip():
                segs.append((buf.strip(), ''))
            if len(segs) >= 2:
                units = []
                for si, (seg_txt, delim) in enumerate(segs):
                    is_last = (si == len(segs) - 1)
                    raw_for_pros = seg_txt + (delim if delim in ('?!', '!?') else ('...' if delim else ''))
                    clean = chuan_hoa_tu_nhien(seg_txt) or ' '
                    if delim in ('?!', '!?') and not clean.endswith(('?', '!')):
                        clean += '?'
                    r_str, p_str, gain_db = tinh_ngu_dieu(
                        raw_for_pros,
                        emotion=emotion,
                        idx=idx if si == 0 else si,
                        total=max(total, len(segs)),
                        base_pitch_hz=base_pitch_hz,
                        base_rate_pct=base_rate_pct,
                        speed=speed,
                    )
                    post_p = 0.0 if is_last else ((0.32 if delim in ('...', '…') or delim.startswith('.') else 0.28) / spd)
                    units.append((clean, 0.0, round(post_p, 4), r_str, p_str, gain_db))
                return units
        clean = chuan_hoa_tu_nhien(raw) or ' '
        r_str, p_str, gain_db = tinh_ngu_dieu(
            raw,
            emotion=emotion,
            idx=idx,
            total=total,
            base_pitch_hz=base_pitch_hz,
            base_rate_pct=base_rate_pct,
            speed=speed,
        )
        return [(clean, 0.0, 0.0, r_str, p_str, gain_db)]

    sents = split_sentences(raw)
    if not sents:
        sents = [raw]
    units = []
    unit_k = 0
    for si, sent in enumerate(sents):
        chunks = natural_chunks(sent, max_words=26, min_words=5)
        if not chunks:
            chunks = [sent]
        for ci, chunk in enumerate(chunks):
            is_last_chunk = (ci == len(chunks) - 1)
            is_clause = not is_last_chunk
            had_comma = chunk.rstrip().endswith((',', ';', ':'))
            clean = chuan_hoa_tu_nhien(chunk) or ' '
            if is_clause and had_comma and not clean.endswith((',', ';', ':', '.', '!', '?')):
                clean = clean + ','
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
    head = int(0.014 * sr)
    tail = int(0.020 * sr)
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
    """Tổng hợp song song hàng loạt câu/cụm thoại chuẩn nhịp người kể chuyện thật:
    - Tách cả thẻ phi ngôn ngữ ([thở dài], [cười], [cười nhẹ], [hắng giọng], [há hốc], [hít thở]) và [nghỉ Xs].
    - Tự suy luận cảm xúc tiếng Việt cho câu không gắn thẻ để lên xuống vui/buồn/bất ngờ/ấm áp rõ rệt.
    - Ghép âm thanh hơi thở/thở dài/cười khớp giới tính giọng đọc + khoảng nghỉ tự nhiên + master phòng thu 1 lần.
    """
    if not items:
        return []
    import vocal_cues as VC
    workers = max(1, min(10, int(concurrency or 8)))
    flat_chunks = []  # (item_pos, seg_pos, clean, mp3_tmp, v_id, r_str, p_str, pre_p, post_p, gain_db)
    item_timelines = [[] for _ in items]  # list of ('cue', kind) | ('pause', sec) | ('mp3', entry)
    item_gains = [0.0 for _ in items]
    item_voices = ['' for _ in items]

    for pos, it in enumerate(items):
        raw_orig = str(it.get('text') or '').strip()
        inline_emo = extract_bracket_emotion(raw_orig)
        v_id = _normalize_voice_id(it.get('voice', 'vi-VN-HoaiMyNeural'))
        item_voices[pos] = v_id
        idx = it.get('idx', pos)
        total = it.get('total', len(items))
        raw_emo = str(it.get('emotion') or '').strip()
        eff_emo = raw_emo if (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')) else (
            inline_emo or infer_vietnamese_emotion(raw_orig, idx=idx, total=total, default='neutral')
        )
        segs = VC.parse_paralinguistic_segments(raw_orig)
        if not segs:
            segs = [('text', strip_vina_tags(raw_orig) or ' ')]

        gains_acc = []
        active_emo = eff_emo
        for s_idx, (stype, sval) in enumerate(segs):
            if stype == 'pause':
                item_timelines[pos].append(('pause', float(sval)))
                continue
            if stype == 'cue':
                ck = str(sval)
                item_timelines[pos].append(('cue', ck))
                hint = VC.cue_mood_hint(ck)
                if hint:
                    active_emo = hint
                continue
            seg_text = str(sval or '').strip()
            if not seg_text:
                continue
            units = _plan_speaking_units(
                seg_text,
                emotion=active_emo,
                idx=idx if s_idx == 0 else idx + s_idx,
                total=max(total, len(segs)),
                base_pitch_hz=_parse_int(it.get('pitch', '+0Hz'), 'Hz'),
                base_rate_pct=_parse_int(it.get('rate', '+0%'), '%'),
                speed=float(it.get('speed', 1.0) or 1.0),
            )
            for clean, pre_p, post_p, r_str, p_str, gain_db in units:
                gains_acc.append(gain_db)
                fd, mp3_tmp = tempfile.mkstemp(suffix='.mp3')
                os.close(fd)
                entry = (pos, len(flat_chunks), clean, mp3_tmp, v_id, r_str, p_str, pre_p, post_p, gain_db)
                flat_chunks.append(entry)
                item_timelines[pos].append(('mp3', entry))
        if gains_acc:
            item_gains[pos] = sum(gains_acc) / len(gains_acc)

    async def _run_all():
        sem = asyncio.Semaphore(workers)

        async def _one(clean, mp3_tmp, v_id, r_str, p_str):
            async with sem:
                await _edge_save_mp3_retry(clean, mp3_tmp, voice=v_id, rate=r_str, pitch=p_str)

        if flat_chunks:
            await asyncio.gather(*[_one(c[2], c[3], c[4], c[5], c[6]) for c in flat_chunks])

    ff_bin = _ff(ff)

    def _stitch_and_master(pos: int):
        timeline = item_timelines[pos]
        out_wav = items[pos]['out_wav']
        is_fem = ('HoaiMy' in item_voices[pos])
        pieces = []
        cue_n = 0
        for kind, val in timeline:
            if kind == 'pause':
                pieces.append(np.zeros(int(float(val) * sr), dtype=np.float32))
            elif kind == 'cue':
                # Chuyển sang khoảng thở tự nhiên khớp ngữ cảnh cảm xúc (không chèn tiếng nhiễu DSP giả!)
                cue_pause = {
                    'sigh': 0.38,
                    'chuckle': 0.16,
                    'laugh': 0.22,
                    'gasp': 0.20,
                    'throat_clear': 0.28,
                    'breath': 0.30,
                }.get(str(val), 0.24)
                pieces.append(np.zeros(int(cue_pause * sr), dtype=np.float32))
                cue_n += 1
            else:
                _, _, _, mp3_tmp, _, _, _, pre_p, post_p, gain_db = val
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
            master_voice_wav(raw_wav, out_wav, speed=1.0, gain_db=item_gains[pos], ff=ff_bin, sr=sr, emotion=items[pos].get('emotion', ''), apply_pitch=False)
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


# ==============================================================================
# VieNeu-TTS v3-Turbo Human-Voice Pipeline (ported from VideoPaint Studio)
# ==============================================================================

_VIENEU_EMOTION_SAMPLING = {
    'calm': (-0.06, -4, -0.02),
    'whisper': (-0.06, -4, -0.02),
    'menacing': (-0.06, -4, -0.02),
    'serious': (-0.03, -2, -0.01),
    'sad': (-0.06, -4, -0.02),
    'fear': (+0.05, +4, +0.02),
    'shy': (-0.03, -2, -0.01),
    'neutral': (0.00, 0, 0.00),
    'warm': (0.00, 0, 0.00),
    'smug': (+0.02, +2, +0.01),
    'curious': (+0.03, +2, +0.01),
    'determined': (+0.05, +4, +0.02),
    'dramatic': (+0.08, +6, +0.03),
    'excited': (+0.08, +6, +0.03),
    'surprised': (+0.08, +6, +0.03),
    'funny': (+0.08, +6, +0.03),
}


def _clean_text_for_vieneu(text: str) -> str:
    """Chuẩn hóa đơn vị/tiền tệ/dấu câu cho VieNeu v3-Turbo mà GIỮ NGUYÊN từ tiếng Anh
    (AI, CEO, USB, VIP, studio, camera...) và các thẻ phi ngôn ngữ [cười], [thở dài], [hắng giọng]
    để bộ phát âm song ngữ IPA kích hoạt cảm xúc thật `<|emotion_1..3|>`."""
    s = str(text or '').strip()
    if not s:
        return ''
    # Ánh xạ alias phi ngôn ngữ -> 3 thẻ gốc của VieNeu v3-Turbo, XÓA SẠCH mọi thẻ [...] khác
    s = _PARALINGUISTIC_RX.sub(lambda m: f" {PARALINGUISTIC_VIENEU.get(_norm_para_key(m.group(1)), '')} ", s)
    saved_vn = []
    def _save_vn(m):
        saved_vn.append(m.group(0))
        return f'\x01{len(saved_vn) - 1}\x02'
    s = re.sub(r'\[(?:cười|thở dài|hắng giọng)\]', _save_vn, s, flags=re.I)
    s = _ANY_BRACKET_TAG_RE.sub(' ', s)
    for idx_v, tok in enumerate(saved_vn):
        s = s.replace(f'\x01{idx_v}\x02', tok)
    s = re.sub(r'\$(\d+(?:[.,]\d+)?)\s*T\b', r'\1 nghìn tỷ đô la', s)
    s = re.sub(r'\$(\d+(?:[.,]\d+)?)\s*B\b', r'\1 tỷ đô la', s)
    s = re.sub(r'\$(\d+(?:[.,]\d+)?)\s*M\b', r'\1 triệu đô la', s)
    s = re.sub(r'\$(\d+(?:[.,]\d+)?)\s*K\b', r'\1 nghìn đô la', s)
    s = re.sub(r'\b(\d+)\s*tr\b', r'\1 triệu', s, flags=re.I)
    s = re.sub(r'\b(\d+)\s*k\b', r'\1 nghìn', s, flags=re.I)
    s = re.sub(r'\b(\d+)\s*đ\b', r'\1 đồng', s, flags=re.I)
    s = re.sub(r'\bVNĐ\b|\bVND\b', 'việt nam đồng', s)
    s = re.sub(r'\bUSD\b', 'đô la Mỹ', s)
    s = re.sub(r'(?<!\w)P/E(?!\w)', 'pê trên e', s)
    s = re.sub(r'(?<!\w)Q([1-4])(?!\w)', r'quý \1', s)
    s = re.sub(r'\b(\d+(?:[.,]\d+)?)x\b', r'\1 lần', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*\+\s*ha\b', r'hơn \1 héc ta', s, flags=re.I)
    s = re.sub(r'\b(\d+(?:[.,]\d+)?)\s*ha\b', r'\1 héc ta', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*\+(?=\s|$|[.,!?;:])', r'hơn \1', s)
    s = re.sub(r'\bkm2\b|km²', 'ki lô mét vuông', s, flags=re.I)
    s = re.sub(r'\bm2\b|m²', 'mét vuông', s, flags=re.I)
    s = re.sub(r'\b24\s*/\s*7\b', 'hai mươi bốn trên bảy', s)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*°\s*C\b', r'\1 độ xê', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*mg\b', r'\1 mi li gam', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*ml\b', r'\1 mi li lít', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*cm\b', r'\1 xăng ti mét', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*mm\b', r'\1 mi li mét', s, flags=re.I)
    s = re.sub(r'(\d+(?:[.,]\d+)?)\s*kg\b', r'\1 ki lô gam', s, flags=re.I)
    s = re.sub(r'(\d)\s*%', r'\1 phần trăm', s)
    s = re.sub(r'(?<![:/\d])\b(\d+(?:[.,]\d+)?)\s*[\-\u2013~]\s*(\d+(?:[.,]\d+)?)\b(?![:/\d])', r'\1 đến \2', s)
    s = re.sub(r'(\d+)\.(\d+)(?=\s*(?:%|phần trăm|nghìn tỷ|tỷ|triệu|nghìn|lần|héc ta|ki lô mét|mét))', r'\1,\2', s, flags=re.I)
    s = re.sub(r'\s*(?:\.{3,}|…)\s*(?=\S)', ', ', s)
    s = re.sub(r'\s*[—–]\s*', ', ', s)
    s = re.sub(r'\s*(\[(?:cười|thở dài|hắng giọng)\])\s*', r' \1 ', s, flags=re.I)
    s = re.sub(r'\s*,\s*([.!?])', r'\1', s)
    s = re.sub(r'(\s*,\s*){2,}', ', ', s)
    s = re.sub(r'\s{2,}', ' ', s).strip(' ,')
    return s


def _speech_activity_mask_float(x, sr: int):
    """Two-stage hysteresis Speech-Envelope VAD trên float32 [-1..1] port từ VideoPaint Studio."""
    arr = np.asarray(x, dtype=np.float32).flatten()
    win = max(1, sr // 100)  # 10ms
    n_win = arr.size // win
    if n_win < 12:
        return win, np.ones(max(1, n_win), dtype=bool)
    frames = arr[: n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(frames * frames, axis=1))
    pk = float(np.max(rms))
    if pk < 1e-4:
        return win, np.zeros(n_win, dtype=bool)
    sm = np.convolve(rms, np.array([0.25, 0.50, 0.25], dtype=np.float32), mode='same')
    core_thr = max(pk * 0.042, 0.0040)
    cons_thr = max(pk * 0.008, 0.0012)
    core = sm > core_thr
    if not np.any(core):
        return win, rms > max(pk * 0.015, 0.0015)
    active = core.copy()
    for ci in np.flatnonzero(core):
        l0 = max(0, int(ci) - 4)
        r1 = min(n_win, int(ci) + 6)
        active[l0:ci] |= rms[l0:ci] > cons_thr
        active[ci:r1] |= rms[ci:r1] > cons_thr
    return win, active


def compress_long_internal_pauses(
    wav_np,
    sr: int,
    max_pause_s: float = 0.30,
    target_pause_s: float = 0.14,
):
    """Cắt tạp hơi/khoảng lặng chết ở 2 đầu (chừa 35ms đầu / 55ms cuối bảo toàn phụ âm)
    và nén các khoảng ngừng lê thê giữa câu (>0.30s → 0.14s) bằng crossfade 16ms."""
    x = np.asarray(wav_np, dtype=np.float32).flatten()
    if x.size < int(sr * 0.35):
        return x
    win, is_active = _speech_activity_mask_float(x, sr)
    active_idx = np.flatnonzero(is_active)
    if active_idx.size < 2:
        return x
    first_a, last_a = int(active_idx[0]), int(active_idx[-1])
    head_s = max(0, first_a * win - int(round(0.035 * sr)))
    tail_s = min(x.size, (last_a + 1) * win + int(round(0.055 * sr)))
    if tail_s - head_s > int(sr * 0.22):
        x = x[head_s:tail_s]
        win, is_active = _speech_activity_mask_float(x, sr)
        active_idx = np.flatnonzero(is_active)
        if active_idx.size < 2:
            return x
        first_a, last_a = int(active_idx[0]), int(active_idx[-1])

    min_run_frames = max(12, int(round(max_pause_s * 100)))
    keep_half = max(4, int(round((target_pause_s * 0.5) * 100)))
    xfade_n = max(16, int(0.016 * sr))

    cuts = []
    i = first_a + 1
    while i < last_a:
        if not is_active[i]:
            j = i
            while j < last_a and not is_active[j]:
                j += 1
            if (j - i) > min_run_frames:
                s_start = (i + keep_half) * win
                s_end = (j - keep_half) * win
                if s_end - s_start > xfade_n * 2:
                    cuts.append((s_start, s_end))
            i = j
        else:
            i += 1

    if not cuts:
        return x

    out_chunks = []
    cursor = 0
    for s_start, s_end in cuts:
        left_seg = x[cursor:s_start]
        if left_seg.size:
            out_chunks.append(left_seg)
        a_end = min(x.size, s_start + xfade_n)
        b_start = max(0, s_end - xfade_n)
        n_ov = min(a_end - s_start, s_end - b_start)
        if n_ov > 4:
            fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, n_ov, dtype=np.float32)))
            fade_in = 1.0 - fade_out
            blend = x[s_start : s_start + n_ov] * fade_out + x[s_end - n_ov : s_end] * fade_in
            out_chunks.append(blend)
        cursor = s_end
    if cursor < x.size:
        out_chunks.append(x[cursor:])
    return np.concatenate(out_chunks) if out_chunks else x


def _estimate_spoken_syllables(text: str) -> float:
    clean = re.sub(r'\[[^\]]*\]', ' ', str(text or ''))
    total = 0.0
    for raw_w in clean.split():
        stripped = ''.join(ch for ch in raw_w if ch.isalnum())
        if not stripped:
            continue
        digit_cnt = sum(1 for ch in stripped if ch.isdigit())
        if digit_cnt == len(stripped):
            if digit_cnt == 1:
                total += 1.0
            elif digit_cnt == 2:
                total += 2.0
            elif digit_cnt == 3:
                total += 3.5
            elif digit_cnt == 4:
                total += 5.5
            else:
                total += digit_cnt * 1.35
        elif stripped.isascii() and stripped.isalpha() and len(stripped) >= 6:
            total += max(1.0, min(4.0, len(stripped) / 3.4))
        elif digit_cnt > 0:
            total += 1.0 + digit_cnt * 0.9
        else:
            total += 1.0
    return total


def _measure_active_speech_sec(wav_np, sr: int) -> float:
    x = np.asarray(wav_np, dtype=np.float32).flatten()
    if x.size == 0 or sr <= 0:
        return 0.05
    win = max(1, sr // 50)  # 20ms
    n_win = x.size // win
    if n_win < 3:
        return max(0.05, x.size / float(sr))
    frames = x[: n_win * win].reshape(n_win, win)
    rms = np.sqrt(np.mean(frames * frames, axis=1))
    pk = float(np.max(rms))
    if pk <= 1e-4:
        return max(0.05, x.size / float(sr))
    thr = max(pk * 0.032, 0.0033)
    sm = np.convolve(rms, np.array([0.25, 0.50, 0.25], dtype=np.float32), mode='same')
    active = sm > thr
    idx = np.flatnonzero(active)
    if idx.size == 0:
        return max(0.05, x.size / float(sr))
    first_a, last_a = int(idx[0]), int(idx[-1])
    i = first_a
    while i <= last_a:
        if not active[i]:
            gs = i
            while i <= last_a and not active[i]:
                i += 1
            if i - gs < 8:
                active[gs:i] = True
        else:
            i += 1
    active_frames = int(np.count_nonzero(active[first_a : last_a + 1]))
    return max(0.05, active_frames * (win / float(sr)))


def compute_human_cadence_tempo(
    raw_sps: float,
    anchor_sps: float = 4.25,
    syllables: float = 0.0,
    user_speed: float = 1.0,
    deadband: float = 0.09,
    max_shift: float = 0.18,
) -> float:
    """Ổn định tốc độ kể chuyện tự nhiên quanh ~4.25 âm tiết/giây (có nhịp thở & chiều sâu cảm xúc)."""
    u = float(user_speed or 1.0)
    user_mul = 1.0 if abs(u - 1.0) < 0.025 else max(0.76, min(1.28, u))
    if syllables < 4.5 or not math.isfinite(raw_sps) or raw_sps <= 0.5:
        return max(0.76, min(1.28, user_mul))
    anchor = max(3.75, min(4.65, anchor_sps if (math.isfinite(anchor_sps) and anchor_sps > 1.0) else 4.25))
    lo = anchor * (1.0 - deadband)
    hi = anchor * (1.0 + deadband)
    if lo <= raw_sps <= hi:
        corr = 1.0
    elif raw_sps > hi:
        excess = raw_sps / hi
        corr = max(1.0 - max_shift, min(1.0, 1.0 / (1.0 + (excess - 1.0) * 0.85)))
    else:
        deficit = lo / raw_sps
        corr = max(1.0, min(1.0 + max_shift, 1.0 + (deficit - 1.0) * 0.85))
    return max(0.78, min(1.32, corr * user_mul))


def _cpu_supports_vnni() -> bool:
    proc = (platform.processor() or '').lower()
    if 'intel' in proc:
        m_fam = re.search(r'family\s+(\d+)', proc)
        m_mod = re.search(r'model\s+(\d+)', proc)
        if m_fam and m_mod and int(m_fam.group(1)) == 6:
            model_num = int(m_mod.group(1))
            if model_num in (125, 126, 140, 141, 167) or model_num >= 151:
                return True
    if 'amd' in proc:
        m_fam = re.search(r'family\s+(\d+)', proc)
        m_mod = re.search(r'model\s+(\d+)', proc)
        if m_fam and m_mod:
            fam, mod = int(m_fam.group(1)), int(m_mod.group(1))
            if fam >= 26 or (fam == 25 and mod >= 96):
                return True
    return False


def _load_vieneu_engine(threads: int = 2):
    from vieneu import Vieneu
    env_p = (os.environ.get('VIENEU_PRECISION') or '').strip().lower()
    prec = env_p if env_p in ('fp32', 'int8') else ('int8' if _cpu_supports_vnni() else 'fp32')
    th = max(1, int(threads or 2))
    try:
        return Vieneu(mode='v3turbo', precision=prec, threads=th)
    except Exception:
        try:
            return Vieneu(precision='fp32')
        except TypeError:
            return Vieneu()


def _vieneu_infer_safe(
    tts,
    text: str,
    voice=None,
    ref_audio=None,
    temperature: float = 0.76,
    top_k: int = 26,
    top_p: float = 0.93,
):
    kw = {'ref_audio': ref_audio} if ref_audio else ({'voice': voice} if voice else {})
    try:
        return tts.infer(
            text=text,
            temperature=float(max(0.50, min(0.96, temperature))),
            top_k=int(max(10, min(50, top_k))),
            top_p=float(max(0.75, min(0.98, top_p))),
            repetition_penalty=1.18,
            max_chars=185,
            silence_p=0.14,
            crossfade_p=0.012,
            apply_watermark=False,
            **kw,
        )
    except TypeError:
        return tts.infer(text, **kw)


def _write_pcm16_wav(path: str, wav_np, sr: int):
    x = np.asarray(wav_np, dtype=np.float32).flatten()
    pk = float(np.max(np.abs(x))) if x.size else 0.0
    if pk > 0.95:
        x = x * (0.94 / pk)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())


def _vieneu_synth_one(tts, it: dict, default_sr: int = 48000):
    """Tổng hợp 1 câu VieNeu v3-Turbo + nén khoảng lặng chết + 1-shot retry nếu quá chậm/nhanh."""
    raw_text = str(it.get('text') or '').strip()
    spoken = _clean_text_for_vieneu(raw_text)
    raw_wav = it['raw_wav']
    if not spoken:
        _write_pcm16_wav(raw_wav, np.zeros(int(0.4 * default_sr), dtype=np.float32), default_sr)
        return it['pos'], raw_wav, 0.0, 0.0, True

    emo_key = chuan_cam_xuc(it.get('emotion', ''))
    dt, dk, dp = _VIENEU_EMOTION_SAMPLING.get(emo_key, (0.0, 0, 0.0))
    _, _, _, max_pause_s, target_pause_s, _, _ = VIENEU_EMOTION_ACTING.get(
        emo_key, (1.0, 0.0, 'studio', 0.30, 0.14, 0.0, 0.0)
    )
    temp = max(0.64, min(0.88, 0.76 + dt))
    top_k = max(16, min(38, int(round(26 + dk))))
    top_p = max(0.86, min(0.97, 0.93 + dp))

    voice = it.get('voice') or None
    ref_audio = it.get('ref_audio') or None
    if ref_audio and not os.path.isfile(str(ref_audio)):
        ref_audio = None

    src_sr = int(getattr(tts, 'sample_rate', default_sr) or default_sr)
    syl = _estimate_spoken_syllables(spoken)

    def _run_once(t_val, k_val, p_val):
        audio = _vieneu_infer_safe(
            tts, spoken, voice=voice, ref_audio=ref_audio,
            temperature=t_val, top_k=k_val, top_p=p_val,
        )
        arr = np.asarray(audio, dtype=np.float32).flatten()
        if arr.size < int(src_sr * 0.12) or float(np.max(np.abs(arr))) < 0.003:
            raise RuntimeError('VieNeu trả về audio rỗng/câm')
        arr = compress_long_internal_pauses(arr, src_sr, max_pause_s=max_pause_s, target_pause_s=target_pause_s)
        act_s = _measure_active_speech_sec(arr, src_sr)
        sps = syl / max(act_s, 0.05)
        return arr, sps

    best_arr, best_sps = None, 0.0
    last_err = None
    for attempt in range(2):
        try:
            a_t = temp if attempt == 0 else max(0.62, temp - 0.05)
            a_k = top_k if attempt == 0 else max(14, top_k - 3)
            a_p = top_p if attempt == 0 else max(0.84, top_p - 0.03)
            arr, sps = _run_once(a_t, a_k, a_p)
            if best_arr is None or abs(sps - 4.95) < abs(best_sps - 4.95):
                best_arr, best_sps = arr, sps
            if syl < 6.0 or (3.3 <= sps <= 6.5):
                break
        except Exception as e:
            last_err = e

    if best_arr is None:
        sil_len = int(src_sr * max(0.8, len(spoken.split()) / 4.2))
        _write_pcm16_wav(raw_wav, np.zeros(sil_len, dtype=np.float32), src_sr)
        print(f"  [VieNeu] bỏ qua câu lỗi {it['pos']}: {last_err}", flush=True)
        return it['pos'], raw_wav, syl, 0.0, False

    _write_pcm16_wav(raw_wav, best_arr, src_sr)
    return it['pos'], raw_wav, syl, best_sps, True


def _vieneu_worker_chunk(args):
    """Hàm top-level picklable cho ProcessPoolExecutor (chạy an toàn cả Windows spawn lẫn Linux fork)."""
    chunk, threads = args
    tts = _load_vieneu_engine(threads=threads)
    results = []
    for it in chunk:
        results.append(_vieneu_synth_one(tts, it))
    return results


def doc_vieneu_batch(items, ff: str = None, sr: int = 44100, max_workers: int = None, progress_cb=None):
    """Tổng hợp hàng loạt bằng VieNeu-TTS v3-Turbo chuẩn VideoPaint Studio:
    - Pass 1: Chạy 2 tiến trình song song khi có >= 6 câu và >= 4 lõi CPU (mỗi tiến trình 2 threads).
    - Nén khoảng lặng chết/lê thê (>0.30s → 0.14s) + retry 1 lần nếu outlier tốc độ (<3.3 hoặc >6.5 syl/s).
    - Pass 2: Ổn định nhịp nói tự nhiên (~4.95 syl/s) + master phòng thu 1 lần bằng ThreadPoolExecutor.
    items: list[dict] với khóa {'text', 'out_wav', 'voice', 'ref_audio', 'emotion', 'speed'}
    Trả về list dict {'out_wav', 'ok', 'syl', 'raw_sps', 'tempo'}.
    """
    if not items:
        return []
    ff_bin = _ff(ff)
    tmp_files = []
    work_items = []
    for pos, it in enumerate(items):
        fd, raw_wav = tempfile.mkstemp(prefix='vn_raw_', suffix='.wav')
        os.close(fd)
        tmp_files.append(raw_wav)
        work_items.append({
            'pos': pos,
            'text': it.get('text', ''),
            'raw_wav': raw_wav,
            'out_wav': it['out_wav'],
            'voice': it.get('voice'),
            'ref_audio': it.get('ref_audio'),
            'emotion': it.get('emotion', ''),
            'speed': float(it.get('speed', 1.0) or 1.0),
        })

    cpu_n = os.cpu_count() or 2
    if max_workers is None:
        use_workers = 2 if (len(work_items) >= 6 and cpu_n >= 4) else 1
    else:
        use_workers = max(1, min(int(max_workers), 2))

    raw_results = []
    try:
        if use_workers > 1:
            chunks = [work_items[i::use_workers] for i in range(use_workers)]
            chunks = [c for c in chunks if c]
            try:
                ctx = multiprocessing.get_context('spawn' if os.name == 'nt' else 'fork')
                with ProcessPoolExecutor(max_workers=len(chunks), mp_context=ctx) as ex:
                    for part_res in ex.map(_vieneu_worker_chunk, [(c, 2) for c in chunks]):
                        raw_results.extend(part_res)
            except Exception as e:
                print(f'  [VieNeu] chuyển về chế độ 1 tiến trình ({e})', flush=True)
                raw_results = []

        if not raw_results:
            th = max(2, min(4, cpu_n))
            tts = _load_vieneu_engine(threads=th)
            for k, it in enumerate(work_items):
                res = _vieneu_synth_one(tts, it)
                raw_results.append(res)
                if progress_cb:
                    progress_cb(k + 1, len(work_items), it)

        raw_results.sort(key=lambda r: r[0])

        # Tính anchor_sps từ trung vị các câu hợp lệ, kẹp [3.85, 4.55] (mặc định 4.25 kể chuyện tự nhiên)
        valid_sps = sorted(r[3] for r in raw_results if r[4] and r[2] >= 4.5 and math.isfinite(r[3]) and 2.2 <= r[3] <= 8.5)
        if valid_sps:
            mid = len(valid_sps) // 2
            med = valid_sps[mid] if len(valid_sps) % 2 == 1 else 0.5 * (valid_sps[mid - 1] + valid_sps[mid])
            anchor_sps = max(3.85, min(4.55, med))
        else:
            anchor_sps = 4.25

        def _master_one(r):
            pos, raw_wav, syl, sps, ok = r
            it = work_items[pos]
            out_wav = it['out_wav']
            emo_key = chuan_cam_xuc(it.get('emotion', ''))
            tempo_mul, _, _, _, _, _, emo_gain = VIENEU_EMOTION_ACTING.get(
                emo_key, (1.0, 0.0, 'studio', 0.30, 0.14, 0.0, 0.0)
            )
            base_tempo = compute_human_cadence_tempo(sps, anchor_sps=anchor_sps, syllables=syl, user_speed=it['speed']) if ok else 1.0
            tempo = max(0.75, min(1.38, base_tempo * tempo_mul)) if ok else 1.0
            master_voice_wav(raw_wav, out_wav, speed=tempo, gain_db=emo_gain, ff=ff_bin, sr=sr, emotion=emo_key)
            return {'out_wav': out_wav, 'ok': ok, 'syl': syl, 'raw_sps': round(sps, 2), 'tempo': round(tempo, 3)}

        with ThreadPoolExecutor(max_workers=max(2, min(6, cpu_n))) as ex:
            final_meta = list(ex.map(_master_one, raw_results))
        return final_meta
    finally:
        for p in tmp_files:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass


# ==============================================================================
# Vina-TTS (vina-tts-micro Rust, Apache 2.0) — 13x Faster + Native Neural Moods
# ==============================================================================

# Ánh xạ đủ 16 sắc thái drama sang (vina_mood, vina_speed, vina_temp, dsp_semitones, eq_mode,
# max_pause_s, target_pause_s, tremolo_hz, gain_db)
# Hiệu chỉnh tốc độ kể chuyện người thật (0.85–1.02), giữ khoảng thở tự nhiên (0.22–0.40s)
# và nâng/hạ cao độ DSP siêu tinh tế (-0.45..+0.40 bán cung) để giọng giàu hồn vui/buồn/giận/bất ngờ!
VINA_EMOTION_ACTING = {
    'dramatic':   ('giận',       1.02, 0.82, +0.20, 'shout',   0.48, 0.22, 0.0, +1.7),
    'surprised':  ('ngạc nhiên', 1.01, 0.82, +0.40, 'bright',  0.48, 0.22, 0.0, +1.1),
    'sad':        ('buồn',       0.85, 0.74, -0.35, 'soft',    0.76, 0.40, 0.0, -1.3),
    'fear':       ('ngạc nhiên', 0.98, 0.80, +0.35, 'soft',    0.52, 0.24, 0.0, -0.5),
    'menacing':   ('giận',       0.87, 0.74, -0.45, 'dark',    0.68, 0.34, 0.0, +0.6),
    'smug':       ('vui',        0.93, 0.78, -0.15, 'bright',  0.56, 0.26, 0.0, +0.5),
    'funny':      ('vui',        0.98, 0.82, +0.30, 'bright',  0.50, 0.24, 0.0, +0.8),
    'excited':    ('vui',        1.00, 0.82, +0.35, 'bright',  0.48, 0.22, 0.0, +1.0),
    'determined': ('giận',       0.97, 0.78, -0.05, 'shout',   0.50, 0.24, 0.0, +1.2),
    'warm':       ('dịu dàng',   0.89, 0.75, +0.10, 'warm',    0.68, 0.34, 0.0, -0.5),
    'shy':        ('dịu dàng',   0.90, 0.75, +0.25, 'warm',    0.66, 0.32, 0.0, -0.8),
    'whisper':    ('dịu dàng',   0.86, 0.72, -0.25, 'whisper', 0.72, 0.36, 0.0, -2.2),
    'curious':    ('ngạc nhiên', 0.95, 0.78, +0.25, 'bright',  0.54, 0.25, 0.0, +0.3),
    'serious':    (None,         0.91, 0.74, -0.20, 'dark',    0.58, 0.28, 0.0, +0.4),
    'calm':       ('dịu dàng',   0.88, 0.73, -0.15, 'warm',    0.70, 0.35, 0.0, -0.4),
    'neutral':    (None,         0.93, 0.75,  0.00, 'studio',  0.56, 0.26, 0.0,  0.0),
}

PARALINGUISTIC_VIENEU = {
    'cười': '[cười]', 'cuoi': '[cười]', 'haha': '[cười]', 'laugh': '[cười]',
    'laughter': '[cười]', 'chuckle': '[cười]', 'cười nhẹ': '[cười]', 'cuoi nhe': '[cười]',
    'cười lớn': '[cười]', 'cuoi lon': '[cười]', 'hihi': '[cười]', 'cười đểu': '[cười]',
    'cuoi deu': '[cười]', 'khẩy': '[cười]', 'khay': '[cười]',
    'thở dài': '[thở dài]', 'tho dai': '[thở dài]', 'sigh': '[thở dài]', 'haizz': '[thở dài]',
    'breath': '[thở dài]', 'inhale': '[thở dài]', 'exhale': '[thở dài]',
    'hắng giọng': '[hắng giọng]', 'hang giong': '[hắng giọng]',
    'ahem': '[hắng giọng]', 'khụ': '[hắng giọng]', 'khu': '[hắng giọng]',
    'clear throat': '[hắng giọng]', 'clear_throat': '[hắng giọng]',
}

PARALINGUISTIC_VINA = {
    'cười': '[vui] Ha ha, ', 'cuoi': '[vui] Ha ha, ', 'haha': '[vui] Ha ha, ',
    'laugh': '[vui] Ha ha, ', 'laughter': '[vui] Ha ha, ', 'cười lớn': '[vui] Ha ha, ',
    'cuoi lon': '[vui] Ha ha, ',
    'cười nhẹ': '[vui] Hì, ', 'cuoi nhe': '[vui] Hì, ', 'chuckle': '[vui] Hì, ', 'hihi': '[vui] Hì, ',
    'cười đểu': '[vui] Hừm, ', 'cuoi deu': '[vui] Hừm, ', 'khẩy': '[vui] Hừm, ', 'khay': '[vui] Hừm, ',
    'thở dài': '[buồn] Haizz, ', 'tho dai': '[buồn] Haizz, ', 'sigh': '[buồn] Haizz, ', 'haizz': '[buồn] Haizz, ',
    'breath': '[buồn] Haizz, ', 'inhale': '[buồn] Haizz, ', 'exhale': '[buồn] Haizz, ',
    'hắng giọng': 'Khụ, ', 'hang giong': 'Khụ, ', 'ahem': 'Khụ, ', 'khụ': 'Khụ, ', 'khu': 'Khụ, ',
    'clear throat': 'Khụ, ', 'clear_throat': 'Khụ, ',
    'gasp': '[ngạc nhiên] Ồ! ', 'há hốc': '[ngạc nhiên] Ồ! ', 'ha hoc': '[ngạc nhiên] Ồ! ',
    'ồ': '[ngạc nhiên] Ồ! ',
}

_PARALINGUISTIC_RX = re.compile(
    r'\[\s*(cười\s+nhẹ|cuoi\s+nhe|cười\s+lớn|cuoi\s+lon|cười\s+đểu|cuoi\s+deu|'
    r'cười|cuoi|haha|laugh(?:ter)?|chuckle|hihi|khẩy|khay|'
    r'thở\s+dài|tho\s+dai|sigh|haizz|breath|inhale|exhale|'
    r'hắng\s+giọng|hang\s+giong|clear[\s_]+throat|ahem|khụ|khu|'
    r'há\s+hốc|ha\s+hoc|gasp|ồ)\s*\]',
    re.I,
)


def _norm_para_key(raw: str) -> str:
    return re.sub(r'\s+', ' ', str(raw or '').strip().lower().replace('_', ' '))


VINA_INLINE_TAG_RE = re.compile(
    r'\[\s*(?:vui(?:\s+vẻ)?|happy|buồn(?:\s+bã)?|sad|giận(?:\s+dữ)?|tức\s+giận|angry|'
    r'ngạc\s+nhiên|bất\s+ngờ|surprised|dịu\s+dàng|nhẹ\s+nhàng|gentle|'
    r'bình\s+thường|thường|neutral|(?:nghỉ|ngắt)(?:\s+[\d.,]+\s*(?:ms|s)?)?|'
    r'cười\s+nhẹ|cuoi\s+nhe|cười\s+lớn|cuoi\s+lon|cười\s+đểu|cuoi\s+deu|'
    r'cười|cuoi|haha|laugh(?:ter)?|chuckle|hihi|khẩy|khay|'
    r'thở\s+dài|tho\s+dai|sigh|haizz|breath|inhale|exhale|'
    r'hắng\s+giọng|hang\s+giong|clear[\s_]+throat|ahem|khụ|khu|'
    r'há\s+hốc|ha\s+hoc|gasp|ồ)\s*\]',
    re.I,
)

_VINA_LEADING_MOOD_RE = re.compile(
    r'^\s*\[\s*(?:vui(?:\s+vẻ)?|happy|buồn(?:\s+bã)?|sad|giận(?:\s+dữ)?|tức\s+giận|angry|'
    r'ngạc\s+nhiên|bất\s+ngờ|surprised|dịu\s+dàng|nhẹ\s+nhàng|gentle|'
    r'bình\s+thường|thường|neutral)\s*\]',
    re.I,
)


_ANY_BRACKET_TAG_RE = re.compile(r'\[[^\]\n]{1,48}\]')
_VINA_PAUSE_ONLY_RE = re.compile(r'\[\s*(?:nghỉ|ngắt)\s+[\d.,]+\s*(?:ms|s)?\s*\]', re.I)
_VINA_NATIVE_MOOD_RE = re.compile(
    r'\[\s*(?:vui(?:\s+vẻ)?|happy|buồn(?:\s+bã)?|sad|giận(?:\s+dữ)?|tức\s+giận|angry|'
    r'ngạc\s+nhiên|bất\s+ngờ|surprised|dịu\s+dàng|nhẹ\s+nhàng|gentle|'
    r'bình\s+thường|thường|neutral)\s*\]',
    re.I,
)

_BRACKET_EMOTION_MAP = [
    (('nghiêm túc', 'nghiêm', 'chững chạc', 'trang trọng', 'nhấn mạnh', 'cảnh báo', 'dứt khoát', 'serious'), 'serious'),
    (('trầm tư', 'suy tư', 'trầm', 'bình tĩnh', 'điềm tĩnh', 'nhẹ', 'calm'), 'calm'),
    (('hào hứng', 'phấn khích', 'nhiệt huyết', 'bùng nổ', 'năng lượng', 'excited'), 'excited'),
    (('vui vẻ', 'vui', 'happy', 'mỉm cười', 'cười nhẹ', 'cười lớn', 'cười đểu', 'cười', 'haha', 'hihi', 'laugh', 'chuckle', 'hài hước', 'khẩy'), 'funny'),
    (('buồn bã', 'buồn', 'sad', 'thở dài', 'tho dai', 'sigh', 'haizz', 'tiếc nuối', 'xúc động', 'khóc'), 'sad'),
    (('giận dữ', 'tức giận', 'giận', 'angry', 'phẫn nộ', 'gắt', 'dramatic'), 'dramatic'),
    (('ngạc nhiên', 'bất ngờ', 'surprised', 'sốc', 'há hốc', 'gasp', 'ồ'), 'surprised'),
    (('dịu dàng', 'ấm áp', 'nhẹ nhàng', 'gentle', 'tâm sự', 'warm'), 'warm'),
    (('thì thầm', 'nhỏ giọng', 'whisper'), 'whisper'),
    (('lo lắng', 'căng thẳng', 'hồi hộp', 'sợ hãi', 'sợ', 'lo', 'fear'), 'fear'),
    (('bình thường', 'thường', 'neutral'), 'neutral'),
]


def extract_bracket_emotion(text: str) -> str:
    """Rút cảm xúc đầu tiên từ mọi thẻ [...] trong câu để điều khiển nhịp/âm lượng/EQ mà KHÔNG đọc thành tiếng."""
    for m in _ANY_BRACKET_TAG_RE.finditer(str(text or '')):
        inner = re.sub(r'\s+', ' ', m.group(0)[1:-1].strip().lower().replace('_', ' '))
        if re.match(r'^(?:nghỉ|nghi|ngắt|ngat|pause)(?:\s|$)', inner):
            continue
        for keys, target_emo in _BRACKET_EMOTION_MAP:
            if any(inner == k or inner.startswith(k + ' ') for k in keys):
                return target_emo
    return ''


def strip_vina_tags(text: str) -> str:
    """Xóa SẠCH mọi thẻ [...] khỏi lời phụ đề và văn bản hiển thị."""
    s = _ANY_BRACKET_TAG_RE.sub(' ', str(text or ''))
    return re.sub(r'\s+', ' ', s).strip()


_VINA_FEMALE_VOICES = {
    'ngọc huyền', 'trúc ly', 'quỳnh anh', 'mai anh', 'ngọc linh', 'đoan trang',
    'ngọc trân', 'thùy dung', 'thục đoan', 'mỹ duyên', 'kim thanh',
}


def _inject_natural_vina_rhythm(text: str) -> str:
    """Chèn nhịp nghỉ hơi thở tự nhiên tại dấu `...`/`…` và trước từ chuyển ý tương phản cho Vina-TTS."""
    s = str(text or '').strip()
    if not s:
        return ''
    s = re.sub(r'\s*(?:\.{3,}|…)\s*(?=\S)', ' [nghỉ 0.42s] ', s)
    s = re.sub(
        r'([,;:])\s+(?=(?:nhưng(?:\s+mà)?|tuy\s+nhiên|thực\s+tế(?:\s+là)?|sự\s+thật(?:\s+là)?|hóa\s+ra|ngược\s+lại|đáng\s+tiếc(?:\s+là)?)\b)',
        r'\1 [nghỉ 0.24s] ',
        s,
        flags=re.I,
    )
    return re.sub(r'\s{2,}', ' ', s).strip()


def _clean_text_for_vina(text: str, allow_mood_tags: bool = True) -> str:
    """Chuẩn hóa câu cho vina-tts:
    - KHÔNG chèn từ giả ('Haizz', 'Ha ha', 'Khụ'...) gây đọc ngớ ngẩn.
    - Giữ 5 mood gốc của Vina (`[vui]`, `[buồn]`, `[giận]`, `[ngạc nhiên]`, `[dịu dàng]`) khi `allow_mood_tags=True`
      cùng thẻ nghỉ `[nghỉ Xs]` (nhân dạng giọng vẫn khóa cứng qua `voice` + `voice_seed`).
    - Xóa sạch mọi thẻ đạo diễn lạ còn lại để không bao giờ bị đọc thành tiếng."""
    s = str(text or '').strip()
    if not s:
        return ''
    s = _inject_natural_vina_rhythm(s)
    s = re.sub(r'\s*[—–]\s*', ', ', s)
    saved_tags = []

    def _save_tag(m):
        saved_tags.append(m.group(0))
        return f'\x01{len(saved_tags) - 1}\x02'

    if allow_mood_tags:
        s = _VINA_NATIVE_MOOD_RE.sub(_save_tag, s)
    s = _VINA_PAUSE_ONLY_RE.sub(_save_tag, s)
    s = _ANY_BRACKET_TAG_RE.sub(' ', s)
    s = re.sub(r'(\s*,\s*){2,}', ', ', s)
    s = re.sub(r'\s{2,}', ' ', s).strip(' ,')
    for idx_t, tag in enumerate(saved_tags):
        s = s.replace(f'\x01{idx_t}\x02', tag)
    return s


def vina_home_dir() -> str:
    env_h = (os.environ.get('VINA_HOME') or '').strip()
    return env_h if env_h else os.path.join(os.path.expanduser('~'), '.vina-tts')


def find_vina_tts_bin() -> str | None:
    """Tìm binary vina-tts theo thứ tự ưu tiên."""
    env_b = (os.environ.get('VINA_TTS_BIN') or '').strip()
    if env_b:
        return env_b if os.path.isfile(env_b) else None
    w = shutil.which('vina-tts')
    if w:
        return w
    home = os.path.expanduser('~')
    cands = [
        os.path.join(home, '.local', 'bin', 'vina-tts'),
        os.path.join(home, '.local', 'bin', 'vina-tts.exe'),
        os.path.join(home, '.cargo', 'bin', 'vina-tts'),
        os.path.join(home, '.cargo', 'bin', 'vina-tts.exe'),
    ]
    local_app = os.environ.get('LOCALAPPDATA') or ''
    if local_app:
        cands.insert(1, os.path.join(local_app, 'Programs', 'vina-tts', 'vina-tts.exe'))
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def vina_tts_ready():
    """Trả về (bin_path, is_ready) — ready khi có cả binary và mô hình speech.vina."""
    b = find_vina_tts_bin()
    if not b:
        return None, False
    model_file = os.path.join(vina_home_dir(), 'speech.vina')
    return b, os.path.isfile(model_file)


def _decode_wav_bytes(wav_bytes: bytes):
    with wave.open(io.BytesIO(wav_bytes), 'rb') as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        arr = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        arr = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
    if nch > 1:
        arr = arr.reshape(-1, nch).mean(axis=1)
    return arr, int(sr)


def _pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return int(s.getsockname()[1])


def _http_json(url: str, method: str = 'GET', payload=None, timeout: float = 120.0):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.status


def doc_vina_batch(
    items,
    ff: str = None,
    sr: int = 44100,
    phat_am_map=None,
    base_url: str = None,
    max_workers: int = 4,
    progress_cb=None,
    allow_mood_shift: bool = True,
):
    """Tổng hợp hàng loạt giọng đọc bằng vina-tts (vina-tts-micro Rust, siêu nhanh ~13x + 5 sắc thái gốc):
    - Nếu không truyền `base_url`, tự khởi chạy 1 tiến trình `vina-tts serve` cục bộ trên cổng động localhost.
    - Đồng bộ từ điển phát âm (`phat_am_map`) qua POST /v1/words.
    - Đăng ký giọng nhân bản (`ref_audio`) qua POST /v1/voices?name=... và tự xóa ở finally:.
    - Chạy song song tối đa 4 request qua POST /v1/audio/speech (loudness=None để giữ tương phản RMS động!).
    - Áp dụng nén khoảng lặng theo cảm xúc + master_voice_wav(..., engine_mode='vina').
    """
    if not items:
        return []
    ff_bin = _ff(ff)
    proc = None
    srv_url = (base_url or '').rstrip('/')
    clone_ids = []
    clone_map = {}
    tmp_files = []

    try:
        if not srv_url:
            bin_path, ready = vina_tts_ready()
            if not bin_path or not ready:
                raise RuntimeError(
                    f'vina-tts chưa sẵn sàng (bin={bin_path}, model_dir={vina_home_dir()}).'
                )
            port = _pick_free_port()
            threads = max(2, min(4, os.cpu_count() or 2))
            srv_url = f'http://127.0.0.1:{port}'
            proc = subprocess.Popen(
                [bin_path, 'serve', '--host', '127.0.0.1', '--port', str(port), '--threads', str(threads)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            deadline = time.time() + 25.0
            healthy = False
            while time.time() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f'Tiến trình vina-tts thoát sớm (code={proc.returncode}).')
                try:
                    _, st = _http_json(f'{srv_url}/health', timeout=2.0)
                    if st == 200:
                        healthy = True
                        break
                except Exception:
                    time.sleep(0.15)
            if not healthy:
                raise RuntimeError('Hết thời gian chờ vina-tts serve khởi động (/health).')

        # Đồng bộ từ điển phát âm (best-effort)
        if isinstance(phat_am_map, dict):
            for wk, wv in phat_am_map.items():
                wk_s, wv_s = str(wk or '').strip(), str(wv or '').strip()
                if not wk_s or not wv_s:
                    continue
                try:
                    _http_json(
                        f'{srv_url}/v1/words',
                        method='POST',
                        payload={'word': wk_s, 'text': wv_s},
                        timeout=5.0,
                    )
                except Exception:
                    pass

        # Đăng ký giọng nhân bản (nếu có ref_audio)
        for it in items:
            ra = str(it.get('ref_audio') or '').strip()
            if ra and ra not in clone_map and os.path.isfile(ra):
                cid = 'studio_clone_' + hashlib.md5(ra.encode('utf-8')).hexdigest()[:10]
                with open(ra, 'rb') as fh:
                    raw_ref = fh.read()
                q_name = urllib.parse.quote(cid, safe='')
                req = urllib.request.Request(
                    f'{srv_url}/v1/voices?name={q_name}',
                    data=raw_ref,
                    headers={'Content-Type': 'audio/wav'},
                    method='POST',
                )
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    if resp.status >= 400:
                        raise RuntimeError(f'Không đăng ký được giọng clone lên vina-tts (HTTP {resp.status}).')
                clone_map[ra] = cid
                clone_ids.append(cid)

        def _synth_one(pos: int):
            import vocal_cues as VC
            it = items[pos]
            out_wav = it['out_wav']
            raw_text = str(it.get('text') or '').strip()
            inline_emo = extract_bracket_emotion(raw_text)
            raw_emo = str(it.get('emotion') or '').strip()
            eff_emo_in = inline_emo if (inline_emo and (not raw_emo or raw_emo.lower() in ('neutral', 'bình thường', 'thuong'))) else (
                raw_emo if (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')) else
                infer_vietnamese_emotion(raw_text, idx=pos, total=len(items), default='neutral')
            )
            emo_key = chuan_cam_xuc(eff_emo_in)
            vina_mood, vina_speed, vina_temp, _, _, max_pause_s, target_pause_s, _, emo_gain = (
                VINA_EMOTION_ACTING.get(emo_key, VINA_EMOTION_ACTING['neutral'])
            )

            ra = str(it.get('ref_audio') or '').strip()
            voice_name = clone_map[ra] if ra in clone_map else (str(it.get('voice') or '').strip() or 'Hải Đăng')
            is_fem = voice_name.lower() in _VINA_FEMALE_VOICES
            user_speed = float(it.get('speed', 1.0) or 1.0)
            eff_speed = round(max(0.65, min(1.45, user_speed * vina_speed)), 3)
            # Khóa cố định seed theo TÊN GIỌNG để 100% các câu giữ nguyên âm sắc 1 người đọc
            voice_seed = 1000 + (int(hashlib.md5(voice_name.encode('utf-8')).hexdigest()[:6], 16) % 50000)
            base_temp = max(0.70, min(0.84, vina_temp)) if allow_mood_shift else 0.72

            segs = VC.parse_paralinguistic_segments(raw_text)
            has_cues = any(sk == 'cue' for sk, _ in segs)

            def _call_vina_seg(seg_txt: str, seg_mood: str | None, seg_max_p: float, seg_tgt_p: float):
                spoken = _clean_text_for_vina(seg_txt, allow_mood_tags=allow_mood_shift)
                if not spoken:
                    return np.zeros(0, dtype=np.float32), sr, 0.0, 0.0
                pl = {
                    'input': spoken,
                    'voice': voice_name,
                    'speed': eff_speed,
                    'temperature': base_temp,
                    'seed': voice_seed,
                    'loudness': None,
                    'response_format': 'wav',
                    'sample_rate': 48000,
                }
                if allow_mood_shift and seg_mood and not _VINA_LEADING_MOOD_RE.match(spoken):
                    pl['mood'] = seg_mood
                syl_s = _estimate_spoken_syllables(strip_vina_tags(spoken))
                wb, st_code = _http_json(
                    f'{srv_url}/v1/audio/speech',
                    method='POST',
                    payload=pl,
                    timeout=120.0,
                )
                if st_code != 200 or len(wb) < 100:
                    raise RuntimeError(f'vina-tts lỗi HTTP {st_code} ở câu {pos + 1}')
                a_raw, a_sr = _decode_wav_bytes(wb)
                if a_raw.size < int(a_sr * 0.08):
                    raise RuntimeError(f'vina-tts trả về audio quá ngắn ở câu {pos + 1}')
                a_comp = compress_long_internal_pauses(a_raw, a_sr, max_pause_s=seg_max_p, target_pause_s=seg_tgt_p)
                act_sec = _measure_active_speech_sec(a_comp, a_sr)
                return a_comp, a_sr, syl_s, syl_s / max(act_sec, 0.05)

            if not segs or (len(segs) == 1 and segs[0][0] == 'text' and not str(segs[0][1]).strip()):
                fd, raw_wav = tempfile.mkstemp(prefix='vina_raw_', suffix='.wav')
                os.close(fd)
                tmp_files.append(raw_wav)
                _write_pcm16_wav(raw_wav, np.zeros(int(0.4 * sr), dtype=np.float32), sr)
                master_voice_wav(raw_wav, out_wav, speed=1.0, gain_db=0.0, ff=ff_bin, sr=sr, emotion='neutral', engine_mode='vina')
                return {'out_wav': out_wav, 'ok': True, 'syl': 0.0, 'raw_sps': 0.0, 'tempo': 1.0, 'mood': 'normal'}

            if has_cues:
                # Tổng hợp từng đoạn lời sạch & ghép âm thanh hơi thở/thở dài/cười thật đúng vị trí
                pieces = []
                total_syl = 0.0
                active_mood = vina_mood
                out_sr = 48000
                cue_idx = 0
                for sk, sv in segs:
                    if sk == 'pause':
                        pieces.append(np.zeros(int(float(sv) * out_sr), dtype=np.float32))
                    elif sk == 'cue':
                        # Dùng khoảng nghỉ tự nhiên + chuyển mood neural gốc Vina cho đoạn sau (không chèn tiếng nhiễu DSP giả!)
                        cue_pause = {
                            'sigh': 0.38,
                            'chuckle': 0.16,
                            'laugh': 0.22,
                            'gasp': 0.20,
                            'throat_clear': 0.28,
                            'breath': 0.30,
                        }.get(str(sv), 0.24)
                        pieces.append(np.zeros(int(cue_pause * out_sr), dtype=np.float32))
                        hint = VC.cue_mood_hint(str(sv))
                        if hint:
                            active_mood = VINA_EMOTION_ACTING.get(hint, VINA_EMOTION_ACTING['neutral'])[0]
                        cue_idx += 1
                    else:
                        a_seg, a_sr, syl_s, _ = _call_vina_seg(str(sv), active_mood, max_pause_s, target_pause_s)
                        if a_seg.size:
                            if a_sr != out_sr:
                                out_sr = a_sr
                            pieces.append(a_seg)
                            total_syl += syl_s
                arr = np.concatenate(pieces) if pieces else np.zeros(int(0.4 * out_sr), dtype=np.float32)
                src_sr = out_sr
                syl = total_syl
                act_all = _measure_active_speech_sec(arr, src_sr)
                sps = syl / max(act_all, 0.05)
                used_mood = vina_mood or 'cue+auto'
                cadence_tempo = 1.0
            else:
                target_sps = max(3.6, min(4.65, 4.15 * vina_speed * user_speed))
                arr, src_sr, syl, sps = _call_vina_seg(raw_text, vina_mood, max_pause_s, target_pause_s)
                if arr.size == 0:
                    arr = np.zeros(int(0.4 * sr), dtype=np.float32)
                    src_sr = sr
                if syl >= 6.0 and (sps < 3.1 or sps > 5.8):
                    try:
                        arr2, sr2, _, sps2 = _call_vina_seg(raw_text, vina_mood, max_pause_s, target_pause_s)
                        if abs(sps2 - target_sps) < abs(sps - target_sps):
                            arr, src_sr, sps = arr2, sr2, sps2
                    except Exception:
                        pass
                cadence_tempo = compute_human_cadence_tempo(
                    sps, anchor_sps=target_sps, syllables=syl,
                    user_speed=1.0, deadband=0.18, max_shift=0.10,
                )
                used_mood = vina_mood if (allow_mood_shift and vina_mood) else 'normal'

            fd, raw_wav = tempfile.mkstemp(prefix='vina_raw_', suffix='.wav')
            os.close(fd)
            tmp_files.append(raw_wav)
            _write_pcm16_wav(raw_wav, arr, src_sr)
            master_voice_wav(
                raw_wav, out_wav, speed=cadence_tempo, gain_db=emo_gain,
                ff=ff_bin, sr=sr, emotion=emo_key, engine_mode='vina',
            )
            return {
                'out_wav': out_wav,
                'ok': True,
                'syl': syl,
                'raw_sps': round(sps, 2),
                'tempo': round(eff_speed * cadence_tempo, 3),
                'mood': used_mood,
            }

        workers = min(max(1, int(max_workers or 4)), max(1, len(items)))
        results = [None] * len(items)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(_synth_one, pos): pos for pos in range(len(items))}
            done_n = 0
            for fut in futs:
                pos = futs[fut]
                results[pos] = fut.result()
                done_n += 1
                if progress_cb:
                    progress_cb(done_n, len(items), items[pos])
        return results
    finally:
        for cid in clone_ids:
            try:
                q_cid = urllib.parse.quote(cid, safe='')
                _http_json(f'{srv_url}/v1/voices/{q_cid}', method='DELETE', timeout=5.0)
            except Exception:
                pass
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=5)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
        for p in tmp_files:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass
