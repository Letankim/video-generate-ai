# -*- coding: utf-8 -*-
"""Bộ tổng hợp giọng đọc tiếng Việt tự nhiên chuẩn phát thanh (Studio Broadcast Mastering).
- Hỗ trợ Microsoft Edge Neural TTS (`vi-VN-HoaiMyNeural`, `vi-VN-NamMinhNeural`) tự nhiên như người thật.
- Tự động biến tấu cao độ (pitch) & tốc độ (rate) nhẹ cho từng nhân vật trong hội thoại đa vai.
- Lọc EQ ấm, khử chói kim loại, nén động (broadcast compressor) và giới hạn đỉnh (limiter) qua FFmpeg.
- Dùng lại được cho cả VieNeu-TTS lẫn Edge-TTS.
"""
import asyncio
import os
import re
import subprocess
import tempfile

FFMPEG_FILTER_STUDIO = (
    'highpass=f=75,'
    'equalizer=f=240:width_type=o:width=1.4:g=1.4,'
    'equalizer=f=3100:width_type=o:width=1.5:g=1.1,'
    'equalizer=f=6800:width_type=o:width=1.2:g=-1.6,'
    'acompressor=threshold=-18dB:ratio=2.3:attack=12:release=140:makeup=1.5,'
    'alimiter=limit=0.92'
)

FEMALE_HINTS = (
    'mẹ', 'me', 'cô', 'co', 'chị', 'chi', 'bà', 'ba', 'nữ', 'nu', 'em gái', 'vợ',
    'lan', 'mai', 'linh', 'vy', 'hà', 'ha', 'hạ', 'an', 'nga', 'hoa', 'trang', 'nhung',
    'ly', 'my', 'thảo', 'thao', 'ngọc', 'ngoc', 'dâu', 'dau', 'mc', 'phi', 'hậu', 'hau',
    'thư', 'thu', 'nương', 'nuong', 'mẫu', 'mau', 'y tá', 'y ta',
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


def chuan_hoa_tu_nhien(text: str) -> str:
    """Chuyển viết tắt tiếng Việt sang dạng đọc tự nhiên như người nói."""
    t = str(text or '').strip()
    t = re.sub(r'\b(\d+)\s*tr\b', r'\1 triệu', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*k\b', r'\1 nghìn', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*đ\b', r'\1 đồng', t, flags=re.I)
    t = re.sub(r'\b24\s*/\s*7\b', 'hai mươi tư trên bảy', t)
    t = re.sub(r'\bUSD\b', 'đô la Mỹ', t)
    t = re.sub(r'\bAI\b', 'ây ai', t)
    t = re.sub(r'\bCEO\b', 'xi i ô', t)
    t = re.sub(r'\bKPI\b', 'cây pi ai', t)
    t = re.sub(r'\bROI\b', 'a ô ai', t)
    t = re.sub(r'\b(\d)\s*%', r'\1 phần trăm', t)
    t = re.sub(r'\s*\.{3,}\s*', ', ', t)
    t = re.sub(r'\s*…\s*', ', ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    return t


def _atempo_chain(speed: float) -> str:
    s = max(0.75, min(1.5, float(speed or 1.0)))
    if abs(s - 1.0) < 0.02:
        return ''
    return f'atempo={s:.3f},'


def master_voice_wav(in_wav: str, out_wav: str, speed: float = 1.0, ff: str = None, sr: int = 44100) -> str:
    """Áp dụng chuỗi xử lý ấm giọng chuẩn phòng thu cho file âm thanh bất kỳ."""
    af = _atempo_chain(speed) + FFMPEG_FILTER_STUDIO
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


async def _edge_save_mp3(text: str, mp3_path: str, voice: str, rate: str, pitch: str):
    import edge_tts
    comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(mp3_path)


def doc_edge_tts(
    text: str,
    out_wav: str,
    voice: str = 'vi-VN-HoaiMyNeural',
    rate: str = '+0%',
    pitch: str = '+0Hz',
    speed: float = 1.0,
    ff: str = None,
    sr: int = 44100,
) -> str:
    """Đọc 1 câu bằng Microsoft Edge Neural TTS, tự chuẩn hóa và xuất WAV 44.1 kHz chuẩn phòng thu."""
    clean = chuan_hoa_tu_nhien(text)
    if not clean:
        clean = ' '
    if voice in ('auto:nam', 'nam'):
        voice = 'vi-VN-NamMinhNeural'
    elif voice in ('auto:nu', 'nu', 'tu_nhien'):
        voice = 'vi-VN-HoaiMyNeural'

    # Apply speed via Edge rate parameter when possible for cleanest prosody
    if abs(float(speed or 1.0) - 1.0) >= 0.02 and rate == '+0%':
        pct = int(round((float(speed) - 1.0) * 100))
        pct = max(-25, min(35, pct))
        rate = f'{pct:+d}%'
        ffmpeg_speed = 1.0
    else:
        ffmpeg_speed = float(speed or 1.0)

    fd, mp3_tmp = tempfile.mkstemp(suffix='.mp3')
    os.close(fd)
    try:
        asyncio.run(_edge_save_mp3(clean, mp3_tmp, voice=voice, rate=rate, pitch=pitch))
        master_voice_wav(mp3_tmp, out_wav, speed=ffmpeg_speed, ff=ff, sr=sr)
    finally:
        if os.path.exists(mp3_tmp):
            try:
                os.remove(mp3_tmp)
            except OSError:
                pass
    return out_wav
