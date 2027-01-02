# -*- coding: utf-8 -*-
"""Chuẩn hóa đầu vào / đầu ra (I/O) âm thanh, video & metadata cho toàn bộ 6 Engine.

Chuẩn phát sóng (Broadcast Standard):
  - Video: H.264 (yuv420p, bt709, setsar=1, profile=high@L4.1, +faststart)
  - Audio: AAC-LC 48kHz Stereo 192kbps, Loudness -14 LUFS / True Peak -1.0 dBTP / LRA 7
  - Preview/Nghe thử: AAC-LC 48kHz Stereo 128kbps, Loudness -16 LUFS / True Peak -1.5 dBTP
  - Text input: Unicode NFC, \\n thống nhất, loại bỏ ký tự điều khiển & ký tự ẩn
  - Metadata: `schema_version: 2` + `media_qa` từ `verify_media_output()` (ffprobe + fallback ffmpeg -i)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import unicodedata
from pathlib import Path
from typing import Any

import numpy as np

BROADCAST_SR = 48000
BROADCAST_AUDIO_BITRATE = '192k'
BROADCAST_PREVIEW_BITRATE = '128k'
BROADCAST_AUDIO_CHANNELS = 2
BROADCAST_LUFS = -14.0
BROADCAST_TP = -1.0
BROADCAST_LRA = 7.0

VALID_VOICE_STYLES = (
    'natural',
    'storyteller_pro',
    'midnight_essay',
    'cinematic_drama',
    'news_anchor',
)
VALID_LOOKS = ('studio_paint', 'warm_cinema', 'noir_thriller', 'clean_broadcast')
VALID_TRANSITIONS = ('auto', 'paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus')
VALID_PAPERCUT_TRANSITIONS = ('auto', 'paper_rip', 'paper_rip_diag', 'paper_slide', 'page_curl', 'paper_drop', 'zoom_rip', 'snap_cut')
VALID_SUB_STYLES = ('cinema_pill', 'highlighter', 'clean_stroke')
VALID_WATERMARK_POSITIONS = (
    'top_left',
    'top_right',
    'bottom_left',
    'bottom_right',
    'top_center',
    'bottom_center',
)

_ZERO_WIDTH_RE = re.compile(r'[\u200b-\u200f\u202a-\u202e\ufeff]')
_CTRL_CHAR_RE = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')
_MUSIC_EXTS = ('.m4a', '.mp3', '.wav')
_MUSIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'nhac')

_ENGINE_DEFAULT_VOICE_STYLE = {
    'ban_tin': 'news_anchor',
    'triet_ly': 'midnight_essay',
    'vetay': 'storyteller_pro',
    'ke_chuyen': 'storyteller_pro',
    'kich_tinh': 'storyteller_pro',
    'anime': 'storyteller_pro',
    'cat_giay': 'storyteller_pro',
}
_ENGINE_DEFAULT_MUSIC = {
    'ban_tin': 'tin_tuc',
    'triet_ly': 'triet_ly_dem_khuya',
    'vetay': 'nhe_nhang',
    'ke_chuyen': 'nhe_nhang',
    'kich_tinh': 'kich_tinh',
    'anime': 'cong_nghe',
    'cat_giay': 'hai_huoc',
}


def find_ffmpeg() -> str:
    env_ff = os.environ.get('FFMPEG', '').strip()
    if env_ff and (os.path.isfile(env_ff) or shutil.which(env_ff)):
        return env_ff
    w = shutil.which('ffmpeg')
    if w:
        return w
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


def find_ffprobe() -> str | None:
    env_fp = os.environ.get('FFPROBE', '').strip()
    if env_fp and (os.path.isfile(env_fp) or shutil.which(env_fp)):
        return env_fp
    w = shutil.which('ffprobe')
    if w:
        return w
    ff = find_ffmpeg()
    if ff and os.path.isfile(ff):
        d = os.path.dirname(ff)
        base = os.path.basename(ff).lower()
        for cand_name in ('ffprobe', 'ffprobe.exe'):
            cand = os.path.join(d, cand_name)
            if os.path.isfile(cand):
                return cand
        if 'ffmpeg' in base:
            alt = os.path.join(d, re.sub(r'ffmpeg', 'ffprobe', os.path.basename(ff), flags=re.I))
            if os.path.isfile(alt):
                return alt
    return None


def clean_text_input(text: Any, max_len: int = 120000) -> str:
    """Chuẩn hóa Unicode NFC, newline \\n, xóa ký tự ẩn/điều khiển."""
    if text is None:
        return ''
    s = str(text)
    s = unicodedata.normalize('NFC', s)
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    s = _ZERO_WIDTH_RE.sub('', s)
    s = _CTRL_CHAR_RE.sub('', s)
    if max_len > 0 and len(s) > max_len:
        s = s[:max_len]
    return s


def _music_file_exists(key: str) -> bool:
    if not key:
        return False
    return any(os.path.isfile(os.path.join(_MUSIC_DIR, key + ext)) for ext in _MUSIC_EXTS)


def resolve_music_key(key: Any, default_key: str = 'nhe_nhang') -> str:
    """Làm sạch mã nhạc và fallback an toàn nếu file không tồn tại."""
    raw = re.sub(r'[^a-z0-9_]', '', str(key or '').strip().lower())[:50]
    if raw == 'tat':
        return 'tat'
    if raw and _music_file_exists(raw):
        return raw
    d_clean = re.sub(r'[^a-z0-9_]', '', str(default_key or 'nhe_nhang').strip().lower())[:50]
    if d_clean == 'tat':
        return 'tat'
    if d_clean and _music_file_exists(d_clean):
        return d_clean
    if _music_file_exists('nhe_nhang'):
        return 'nhe_nhang'
    return d_clean or 'nhe_nhang'


def _clamp_float(val: Any, lo: float, hi: float, default: float) -> float:
    try:
        v = float(val)
        if not np.isfinite(v):
            return default
        return max(lo, min(hi, v))
    except Exception:
        return default


def _sanitize_voice_id(val: Any) -> str:
    s = clean_text_input(val, max_len=96).strip()
    # Giữ chữ cái tiếng Việt/Latin, số, dấu cách, `:`, `_`, `-`, `.`
    s = re.sub(r'[^\w\s:\-\.]', '', s, flags=re.UNICODE).strip()
    return s[:96]


def normalize_job(job: dict | None, engine: str) -> dict[str, Any]:
    """Chuẩn hóa input job trước khi engine bắt đầu xử lý."""
    eng = str(engine or 'vetay').strip().lower()
    d: dict[str, Any] = dict(job or {})

    # Chuẩn hóa văn bản
    if 'script' in d:
        d['script'] = clean_text_input(d.get('script'), max_len=120000)
    if 'title' in d:
        d['title'] = clean_text_input(d.get('title'), max_len=120).strip()
    if 'brand' in d:
        d['brand'] = clean_text_input(d.get('brand'), max_len=60).strip()
    if 'kenh' in d:
        d['kenh'] = clean_text_input(d.get('kenh'), max_len=60).strip()
    if 'ghichu' in d:
        d['ghichu'] = clean_text_input(d.get('ghichu'), max_len=100).strip()
    if 'phone' in d:
        d['phone'] = clean_text_input(d.get('phone'), max_len=60).strip()

    # Tốc độ & âm lượng nhạc nền
    default_spd = 1.08 if eng in ('ke_chuyen', 'cat_giay') else 1.0
    d['toc_do'] = round(_clamp_float(d.get('toc_do', default_spd), 0.75, 1.45, default_spd), 3)
    d['strict_voice_lock'] = d.get('strict_voice_lock', True) is not False
    default_vol = 45.0 if eng == 'ban_tin' else (30.0 if eng == 'triet_ly' else (55.0 if eng == 'anime' else 50.0))
    d['nhac_vol'] = round(_clamp_float(d.get('nhac_vol', default_vol), 0.0, 100.0, default_vol), 1)

    # Nhạc nền
    default_music = _ENGINE_DEFAULT_MUSIC.get(eng, 'nhe_nhang')
    if 'nhac' in d and d['nhac'] is not None:
        raw_m = str(d['nhac']).strip()
        if raw_m:
            d['nhac'] = resolve_music_key(raw_m, default_key=default_music)
        else:
            d['nhac'] = resolve_music_key(default_music, default_key='nhe_nhang')
    else:
        d['nhac'] = resolve_music_key(default_music, default_key='nhe_nhang')

    # Giọng đọc & phong cách diễn xuất
    default_vs = _ENGINE_DEFAULT_VOICE_STYLE.get(eng, 'storyteller_pro')
    vs = str(d.get('voice_style') or default_vs).strip().lower()
    d['voice_style'] = vs if vs in VALID_VOICE_STYLES else default_vs

    if 'voice' in d and d.get('voice') is not None:
        d['voice'] = _sanitize_voice_id(d.get('voice'))
    if 'elevenlabs_voice_id' in d and d.get('elevenlabs_voice_id') is not None:
        d['elevenlabs_voice_id'] = re.sub(r'[^A-Za-z0-9_-]', '', str(d.get('elevenlabs_voice_id') or ''))[:64]

    # Hình thức hiển thị studio
    look = str(d.get('look') or 'studio_paint').strip().lower()
    d['look'] = look if look in VALID_LOOKS else 'studio_paint'
    trans = str(d.get('transition') or 'auto').strip().lower()
    if eng == 'cat_giay':
        d['transition'] = trans if trans in VALID_PAPERCUT_TRANSITIONS else 'auto'
    else:
        d['transition'] = trans if trans in VALID_TRANSITIONS else 'auto'
    sub = str(d.get('sub_style') or 'cinema_pill').strip().lower()
    d['sub_style'] = sub if sub in VALID_SUB_STYLES else 'cinema_pill'
    d['show_brand'] = d.get('show_brand', True) is not False

    # Ràng buộc riêng cho Anime 3D
    if eng == 'anime':
        d['seconds'] = round(_clamp_float(d.get('seconds', 10.0), 4.0, 60.0, 10.0), 2)
        if isinstance(d.get('shots'), list):
            clean_shots = []
            for s in d['shots'][:12]:
                if not isinstance(s, dict):
                    continue
                clean_shots.append({
                    'scene': re.sub(r'[^a-z0-9_]', '', str(s.get('scene') or 'van_phong_ai').lower())[:60] or 'van_phong_ai',
                    'buoi': re.sub(r'[^a-zA-Z]', '', str(s.get('buoi') or ''))[:24],
                    'camera': re.sub(r'[^a-z_]', '', str(s.get('camera') or 'zoom_in').lower())[:24] or 'zoom_in',
                    'character': re.sub(r'[^a-z_]', '', str(s.get('character') or 'nam').lower())[:24] or 'nam',
                    'seconds': round(_clamp_float(s.get('seconds', 4.0), 2.0, 20.0, 4.0), 2),
                    'title': clean_text_input(s.get('title') or '', max_len=80).strip(),
                    'sub': clean_text_input(s.get('sub') or '', max_len=200).strip(),
                })
            d['shots'] = clean_shots
        if isinstance(d.get('captions'), list):
            d['captions'] = [
                clean_text_input(c, max_len=200).strip() if not isinstance(c, dict) else c
                for c in d['captions'][:12]
            ]

    # Watermark đa kênh (tùy chọn)
    wm = d.get('watermark')
    if isinstance(wm, dict) and wm.get('enabled') is True:
        pos = str(wm.get('position') or 'top_right').strip().lower()
        if pos not in VALID_WATERMARK_POSITIONS:
            pos = 'top_right'
        d['watermark'] = {
            'enabled': True,
            'channel_id': re.sub(r'[^a-z0-9_]', '', str(wm.get('channel_id') or '').lower())[:40],
            'name': clean_text_input(wm.get('name') or '', max_len=60).strip(),
            'logo_url': str(wm.get('logo_url') or '').strip()[:512],
            'logo_path': str(wm.get('logo_path') or '').strip()[:512],
            'logo_data_uri': str(wm.get('logo_data_uri') or '').strip(),
            'position': pos,
            'opacity': round(_clamp_float(wm.get('opacity', 0.85), 0.15, 1.0, 0.85), 2),
            'scale': round(_clamp_float(wm.get('scale', 0.22), 0.08, 0.35, 0.22), 2),
        }
    else:
        d.pop('watermark', None)

    return d


def sanitize_pcm(
    arr: np.ndarray,
    sr: int = 44100,
    peak_ceiling: float = 0.92,
    fade_ms: float = 5.0,
) -> np.ndarray:
    """Làm sạch tín hiệu PCM float32: khử NaN/Inf, khử DC offset, soft-knee limiter, cosine fade."""
    x = np.asarray(arr, dtype=np.float32).reshape(-1)
    if x.size == 0:
        return x
    if not np.all(np.isfinite(x)):
        x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    if x.size > 128:
        x = x - float(np.mean(x))
    # Soft-knee limiter tuyến tính 1:1 dưới 0.85, nén tanh mượt phía trên
    ax = np.abs(x)
    thr = 0.85
    knee = 0.12
    x = np.where(ax <= thr, x, np.sign(x) * (thr + knee * np.tanh((ax - thr) / knee))).astype(np.float32)
    pk = float(np.max(np.abs(x))) if x.size else 0.0
    if pk > peak_ceiling and pk > 1e-6:
        x = x * (float(peak_ceiling) / pk)
    nf = min(x.size // 4, max(4, int(round(int(sr) * float(fade_ms) / 1000.0))))
    if nf > 0:
        ramp = (0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, nf)))).astype(np.float32)
        x = x.copy()
        x[:nf] *= ramp
        x[-nf:] *= ramp[::-1]
    return x.astype(np.float32)


def video_vf_standard(w: int, h: int, extra_prefix: str = '') -> str:
    """Bộ filter chuẩn hóa khung hình H.264 phát sóng: SAR 1:1, bt709, TV range, yuv420p."""
    core = f'scale={int(w)}:{int(h)}:flags=lanczos,setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    pref = str(extra_prefix or '').strip().strip(',')
    return f'{pref},{core}' if pref else core


def master_audio_to_m4a(
    src_wav: str,
    out_m4a: str,
    *,
    ff: str | None = None,
    target_lufs: float = BROADCAST_LUFS,
    true_peak: float = BROADCAST_TP,
    lra: float = BROADCAST_LRA,
    extra_af: str = '',
    bitrate: str = BROADCAST_AUDIO_BITRATE,
    channels: int = BROADCAST_AUDIO_CHANNELS,
    sr: int = BROADCAST_SR,
) -> str:
    """Master âm thanh từ WAV/media sang M4A AAC-LC 48kHz stereo chuẩn phát sóng."""
    ffmpeg_bin = ff or find_ffmpeg()
    parts = [p.strip().strip(',') for p in (extra_af, 'alimiter=limit=0.95', f'loudnorm=I={target_lufs:.1f}:TP={true_peak:.1f}:LRA={lra:.1f}') if p and p.strip()]
    af = ','.join(parts)
    os.makedirs(os.path.dirname(os.path.abspath(out_m4a)), exist_ok=True)
    cmd = [
        ffmpeg_bin, '-v', 'error', '-y',
        '-i', src_wav,
        '-af', af,
        '-ar', str(int(sr)),
        '-ac', str(int(channels)),
        '-c:a', 'aac',
        '-b:a', str(bitrate),
        '-movflags', '+faststart',
        out_m4a,
    ]
    subprocess.run(cmd, check=True)
    return out_m4a


def master_audio_file(
    src_wav: str,
    out_path: str,
    *,
    ff: str | None = None,
    target_lufs: float = BROADCAST_LUFS,
    true_peak: float = BROADCAST_TP,
    lra: float = BROADCAST_LRA,
    channels: int = BROADCAST_AUDIO_CHANNELS,
    sr: int = BROADCAST_SR,
) -> str:
    """Master âm thanh WAV/M4A chuẩn phát sóng (hỗ trợ cả .m4a lẫn .wav)."""
    if str(out_path or '').lower().endswith('.m4a'):
        return master_audio_to_m4a(
            src_wav,
            out_path,
            ff=ff,
            target_lufs=target_lufs,
            true_peak=true_peak,
            lra=lra,
            channels=channels,
            sr=sr,
        )
    ffmpeg_bin = ff or find_ffmpeg()
    af = f'alimiter=limit=0.95,loudnorm=I={target_lufs:.1f}:TP={true_peak:.1f}:LRA={lra:.1f}'
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    cmd = [
        ffmpeg_bin, '-v', 'error', '-y',
        '-i', src_wav,
        '-af', af,
        '-ar', str(int(sr)),
        '-ac', str(int(channels)),
        '-c:a', 'pcm_s16le',
        out_path,
    ]
    subprocess.run(cmd, check=True)
    return out_path


def mux_broadcast_mp4(
    video_src: str,
    audio_src: str,
    out_mp4: str,
    *,
    ff: str | None = None,
    master_audio: bool = True,
    target_lufs: float = BROADCAST_LUFS,
    true_peak: float = BROADCAST_TP,
    lra: float = BROADCAST_LRA,
    audio_already_m4a: bool = False,
) -> str:
    """Đóng gói video + audio thành MP4 chuẩn streaming (+faststart)."""
    ffmpeg_bin = ff or find_ffmpeg()
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        ffmpeg_bin, '-v', 'error', '-y',
        '-i', video_src,
        '-i', audio_src,
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'copy',
    ]
    if audio_already_m4a or not master_audio:
        cmd.extend(['-c:a', 'copy'])
    else:
        af = f'alimiter=limit=0.95,loudnorm=I={target_lufs:.1f}:TP={true_peak:.1f}:LRA={lra:.1f}'
        cmd.extend([
            '-af', af,
            '-ar', str(BROADCAST_SR),
            '-ac', str(BROADCAST_AUDIO_CHANNELS),
            '-c:a', 'aac',
            '-b:a', BROADCAST_AUDIO_BITRATE,
        ])
    cmd.extend(['-shortest', '-movflags', '+faststart', out_mp4])
    subprocess.run(cmd, check=True)
    return out_mp4


def _parse_ffmpeg_info(stderr_txt: str) -> dict[str, Any]:
    out: dict[str, Any] = {
        'codec_v': '',
        'pix_fmt': '',
        'width': 0,
        'height': 0,
        'fps': 0.0,
        'duration_s': 0.0,
        'codec_a': '',
        'sample_rate': 0,
        'channels': 0,
    }
    m_dur = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', stderr_txt)
    if m_dur:
        out['duration_s'] = round(int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3)), 2)

    m_v = re.search(r'Stream\s+#\d+:\d+.*?Video:\s*([a-zA-Z0-9_]+).*?,\s*([a-z0-9_]+)(?:\([^)]*\))?,\s*(\d{2,5})x(\d{2,5})', stderr_txt)
    if m_v:
        out['codec_v'] = m_v.group(1).lower()
        out['pix_fmt'] = m_v.group(2).lower()
        out['width'] = int(m_v.group(3))
        out['height'] = int(m_v.group(4))
    else:
        m_v2 = re.search(r'Stream\s+#\d+:\d+.*?Video:\s*([a-zA-Z0-9_]+).*?\s(\d{2,5})x(\d{2,5})', stderr_txt)
        if m_v2:
            out['codec_v'] = m_v2.group(1).lower()
            out['width'] = int(m_v2.group(2))
            out['height'] = int(m_v2.group(3))
        m_pf = re.search(r'\b(yuv420p|yuv422p|yuv444p|nv12|rgb24)\b', stderr_txt)
        if m_pf:
            out['pix_fmt'] = m_pf.group(1)

    m_fps = re.search(r'(\d+(?:\.\d+)?)\s*fps', stderr_txt)
    if m_fps:
        out['fps'] = round(float(m_fps.group(1)), 2)

    m_a = re.search(r'Stream\s+#\d+:\d+.*?Audio:\s*([a-zA-Z0-9_]+).*?,\s*(\d+)\s*Hz,\s*(mono|stereo|5\.1|\d+\s*channels?)', stderr_txt, re.I)
    if m_a:
        out['codec_a'] = m_a.group(1).lower()
        out['sample_rate'] = int(m_a.group(2))
        ch_tok = m_a.group(3).lower()
        if ch_tok == 'mono':
            out['channels'] = 1
        elif ch_tok == 'stereo':
            out['channels'] = 2
        elif ch_tok == '5.1':
            out['channels'] = 6
        else:
            m_cn = re.search(r'(\d+)', ch_tok)
            out['channels'] = int(m_cn.group(1)) if m_cn else 0
    return out


def verify_media_output(
    mp4_path: str,
    *,
    ff: str | None = None,
    expected_w: int | None = None,
    expected_h: int | None = None,
    min_duration: float = 1.0,
    require_audio: bool = True,
) -> dict[str, Any]:
    """Hậu kiểm tệp MP4 đầu ra bằng ffprobe (hoặc fallback ffmpeg -i + volumedetect)."""
    warnings: list[str] = []
    if not mp4_path or not os.path.isfile(mp4_path):
        return {
            'ok': False,
            'size_bytes': 0,
            'warnings': ['Không tìm thấy tệp MP4 đầu ra'],
        }
    size_bytes = int(os.path.getsize(mp4_path))
    if size_bytes <= 10_000:
        warnings.append(f'Kích thước MP4 bất thường: {size_bytes} bytes')

    ffmpeg_bin = ff or find_ffmpeg()
    ffprobe_bin = find_ffprobe()
    meta: dict[str, Any] = {
        'codec_v': '',
        'pix_fmt': '',
        'width': 0,
        'height': 0,
        'fps': 0.0,
        'duration_s': 0.0,
        'codec_a': '',
        'sample_rate': 0,
        'channels': 0,
    }

    parsed_ok = False
    if ffprobe_bin:
        try:
            r = subprocess.run(
                [ffprobe_bin, '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', mp4_path],
                capture_output=True, text=True, timeout=30,
            )
            if r.returncode == 0 and r.stdout.strip():
                pj = json.loads(r.stdout)
                fmt = pj.get('format') or {}
                meta['duration_s'] = round(float(fmt.get('duration') or 0.0), 2)
                for st in (pj.get('streams') or []):
                    ct = st.get('codec_type')
                    if ct == 'video' and not meta['codec_v']:
                        meta['codec_v'] = str(st.get('codec_name') or '').lower()
                        meta['pix_fmt'] = str(st.get('pix_fmt') or '').lower()
                        meta['width'] = int(st.get('width') or 0)
                        meta['height'] = int(st.get('height') or 0)
                        rfps = str(st.get('r_frame_rate') or '0/1')
                        if '/' in rfps:
                            num, den = rfps.split('/', 1)
                            if float(den) > 0:
                                meta['fps'] = round(float(num) / float(den), 2)
                    elif ct == 'audio' and not meta['codec_a']:
                        meta['codec_a'] = str(st.get('codec_name') or '').lower()
                        meta['sample_rate'] = int(st.get('sample_rate') or 0)
                        meta['channels'] = int(st.get('channels') or 0)
                parsed_ok = True
        except Exception:
            parsed_ok = False

    if not parsed_ok:
        r_info = subprocess.run(
            [ffmpeg_bin, '-hide_banner', '-i', mp4_path],
            capture_output=True, text=True, errors='replace', timeout=30,
        )
        meta = _parse_ffmpeg_info((r_info.stderr or '') + '\n' + (r_info.stdout or ''))

    mean_db: float | None = None
    max_db: float | None = None
    if require_audio and meta['codec_a']:
        try:
            r_vol = subprocess.run(
                [ffmpeg_bin, '-hide_banner', '-v', 'info', '-i', mp4_path, '-vn', '-af', 'volumedetect', '-f', 'null', '-'],
                capture_output=True, text=True, errors='replace', timeout=60,
            )
            txt = r_vol.stderr or ''
            m_mean = re.search(r'mean_volume:\s*(-?\d+(?:\.\d+)?)\s*dB', txt)
            m_max = re.search(r'max_volume:\s*(-?\d+(?:\.\d+)?)\s*dB', txt)
            if m_mean:
                mean_db = round(float(m_mean.group(1)), 2)
            if m_max:
                max_db = round(float(m_max.group(1)), 2)
        except Exception:
            pass

    if meta['duration_s'] < min_duration:
        warnings.append(f"Thời lượng ngắn hơn mức tối thiểu: {meta['duration_s']}s < {min_duration}s")
    if meta['codec_v'] and meta['codec_v'] != 'h264':
        warnings.append(f"Codec video không phải h264: {meta['codec_v']}")
    if meta['pix_fmt'] and meta['pix_fmt'] != 'yuv420p':
        warnings.append(f"Pixel format không phải yuv420p: {meta['pix_fmt']}")
    if expected_w and meta['width'] and meta['width'] != int(expected_w):
        warnings.append(f"Sai chiều rộng: {meta['width']} != {expected_w}")
    if expected_h and meta['height'] and meta['height'] != int(expected_h):
        warnings.append(f"Sai chiều cao: {meta['height']} != {expected_h}")
    if require_audio:
        if not meta['codec_a']:
            warnings.append('Thiếu kênh âm thanh trong MP4')
        elif meta['sample_rate'] and meta['sample_rate'] != BROADCAST_SR:
            warnings.append(f"Sample rate âm thanh khác chuẩn 48kHz: {meta['sample_rate']} Hz")
        if mean_db is not None and mean_db < -45.0:
            warnings.append(f'Âm lượng trung bình quá nhỏ: {mean_db} dB')

    ok = (
        size_bytes > 10_000
        and meta['codec_v'] == 'h264'
        and meta['width'] > 0
        and meta['height'] > 0
        and meta['duration_s'] >= min_duration
        and ((not require_audio) or bool(meta['codec_a']))
    )
    return {
        'ok': bool(ok),
        'codec_v': meta['codec_v'],
        'pix_fmt': meta['pix_fmt'],
        'width': meta['width'],
        'height': meta['height'],
        'fps': meta['fps'],
        'duration_s': meta['duration_s'],
        'codec_a': meta['codec_a'],
        'sample_rate': meta['sample_rate'],
        'channels': meta['channels'],
        'mean_volume_db': mean_db,
        'max_volume_db': max_db,
        'size_bytes': size_bytes,
        'warnings': warnings,
    }


def _load_watermark_image(cfg: dict[str, Any]):
    """Load watermark logo as Pillow RGBA Image from local path, data URI, URL, or text pill fallback."""
    import base64
    import io
    import urllib.request
    from PIL import Image, ImageDraw, ImageFont

    # 1) Local path (used in tests or local batch renders)
    lp = str(cfg.get('logo_path') or '').strip()
    if lp and os.path.isfile(lp):
        return Image.open(lp).convert('RGBA')

    # 2) Data URI
    du = str(cfg.get('logo_data_uri') or '').strip()
    if du.startswith('data:image/') and ';base64,' in du:
        raw = base64.b64decode(du.split(';base64,', 1)[1])
        return Image.open(io.BytesIO(raw)).convert('RGBA')

    # 3) Signed HTTP URL (/wmlogo/:id/:token)
    lu = str(cfg.get('logo_url') or '').strip()
    if lu.startswith(('http://', 'https://')):
        last_err = None
        for _ in range(3):
            try:
                req = urllib.request.Request(lu, headers={'User-Agent': 'Mozilla/5.0 AI-Video-Studio-Pro'})
                with urllib.request.urlopen(req, timeout=20) as resp:
                    raw = resp.read()
                if raw:
                    return Image.open(io.BytesIO(raw)).convert('RGBA')
            except Exception as exc:
                last_err = exc
        if last_err:
            print(f'[watermark] Warning: failed to fetch logo_url ({last_err})', flush=True)

    # 4) Clean text pill fallback if channel has name but no uploaded logo
    name = str(cfg.get('name') or '').strip()
    if not name:
        return None
    font_candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'fonts', 'Montserrat.ttf'),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'PatrickHand-Regular.ttf'),
    ]
    font = None
    for fp in font_candidates:
        if os.path.isfile(fp):
            try:
                font = ImageFont.truetype(fp, 44)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()
    tmp_im = Image.new('RGBA', (10, 10), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp_im)
    bb = td.textbbox((0, 0), name, font=font)
    tw, th = max(20, bb[2] - bb[0]), max(20, bb[3] - bb[1])
    pad_x, pad_y = 26, 14
    im = Image.new('RGBA', (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=14, fill=(12, 12, 15, 165))
    d.text((pad_x - bb[0], pad_y - bb[1]), name, font=font, fill=(244, 239, 230, 245))
    return im


def prepare_watermark_overlay(
    watermark_cfg: dict | None,
    width: int,
    height: int,
    out_png_path: str,
) -> dict[str, Any] | None:
    """Chuẩn bị sẵn ảnh PNG RGBA đã resize + áp opacity và tọa độ (ox, oy) để ghép 1-pass trong FFmpeg."""
    if not isinstance(watermark_cfg, dict) or not watermark_cfg.get('enabled'):
        return None
    try:
        from PIL import Image

        logo_im = _load_watermark_image(watermark_cfg)
        if logo_im is None:
            return None

        w_vid, h_vid = max(16, int(width)), max(16, int(height))
        scale_ratio = _clamp_float(watermark_cfg.get('scale', 0.22), 0.08, 0.35, 0.22)
        opacity = _clamp_float(watermark_cfg.get('opacity', 0.85), 0.15, 1.0, 0.85)
        pos = str(watermark_cfg.get('position') or 'top_right').strip().lower()
        if pos not in VALID_WATERMARK_POSITIONS:
            pos = 'top_right'

        target_w = max(48, int(round(w_vid * scale_ratio)))
        aspect = logo_im.height / float(max(1, logo_im.width))
        target_h = max(16, int(round(target_w * aspect)))
        max_h = max(32, int(round(h_vid * 0.22)))
        if target_h > max_h:
            target_h = max_h
            target_w = max(32, int(round(target_h / max(0.01, aspect))))

        resized = logo_im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        r, g, b, a = resized.split()
        a_np = (np.asarray(a, dtype=np.float32) * float(opacity)).clip(0, 255).astype(np.uint8)
        resized = Image.merge('RGBA', (r, g, b, Image.fromarray(a_np, mode='L')))

        is_portrait = h_vid > w_vid
        pad_x = int(round(w_vid * (0.032 if is_portrait else 0.028)))
        pad_top = int(round(h_vid * (0.032 if is_portrait else 0.035)))
        pad_bot = int(round(h_vid * (0.026 if is_portrait else 0.032)))

        if pos == 'top_left':
            ox, oy = pad_x, pad_top
        elif pos == 'top_center':
            ox, oy = (w_vid - target_w) // 2, pad_top
        elif pos == 'bottom_left':
            ox, oy = pad_x, max(pad_top, h_vid - target_h - pad_bot)
        elif pos == 'bottom_center':
            ox, oy = (w_vid - target_w) // 2, max(pad_top, h_vid - target_h - pad_bot)
        elif pos == 'bottom_right':
            ox, oy = max(pad_x, w_vid - target_w - pad_x), max(pad_top, h_vid - target_h - pad_bot)
        else:  # top_right
            ox, oy = max(pad_x, w_vid - target_w - pad_x), pad_top

        os.makedirs(os.path.dirname(os.path.abspath(out_png_path)), exist_ok=True)
        resized.save(out_png_path, format='PNG')
        return {'png': out_png_path, 'ox': int(ox), 'oy': int(oy), 'w': int(target_w), 'h': int(target_h)}
    except Exception as exc:
        print(f'[watermark] Warning: failed to prepare watermark overlay ({exc})', flush=True)
        return None


def ffmpeg_wm_filter(
    wm_info: dict[str, Any] | None,
    *,
    pre_vf: str = '',
    video_idx: int = 0,
    wm_idx: int = 1,
    audio_idx: int | None = None,
) -> tuple[list[str], list[str]]:
    """Trả về (extra_inputs, filter_and_map_args) để ghép watermark 1-pass chuẩn bt709/yuv420p."""
    tail_vf = 'setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
    if wm_info and wm_info.get('png') and os.path.isfile(str(wm_info['png'])):
        ox, oy = int(wm_info.get('ox', 0)), int(wm_info.get('oy', 0))
        if pre_vf:
            fc = f'[{video_idx}:v]{pre_vf}[bg];[bg][{wm_idx}:v]overlay={ox}:{oy}:format=auto,{tail_vf}[v]'
        else:
            fc = f'[{video_idx}:v][{wm_idx}:v]overlay={ox}:{oy}:format=auto,{tail_vf}[v]'
        map_args = ['-filter_complex', fc, '-map', '[v]']
        if audio_idx is not None:
            map_args += ['-map', f'{audio_idx}:a']
        return (['-i', str(wm_info['png'])], map_args)
    vf = f'{pre_vf},{tail_vf}' if pre_vf else tail_vf
    return ([], ['-vf', vf])


def apply_video_watermark(
    mp4_path: str,
    watermark_cfg: dict | None,
    *,
    ff: str | None = None,
    width: int | None = None,
    height: int | None = None,
) -> bool:
    """Ghép logo watermark kênh (PNG/RGBA) lên MP4 đã xuất, giữ nguyên âm thanh (-c:a copy)."""
    if not isinstance(watermark_cfg, dict) or not watermark_cfg.get('enabled'):
        return False
    if not mp4_path or not os.path.isfile(mp4_path):
        return False

    try:
        import tempfile

        ffmpeg_bin = ff or find_ffmpeg()
        w_vid, h_vid = int(width or 0), int(height or 0)
        if w_vid <= 0 or h_vid <= 0:
            qa_pre = verify_media_output(mp4_path, ff=ffmpeg_bin, min_duration=0.1, require_audio=False)
            w_vid, h_vid = int(qa_pre.get('width') or 1080), int(qa_pre.get('height') or 1920)

        with tempfile.TemporaryDirectory(prefix='wm_') as td:
            wm_png = os.path.join(td, 'wm.png')
            wm_info = prepare_watermark_overlay(watermark_cfg, w_vid, h_vid, wm_png)
            if not wm_info:
                return False
            tmp_out = os.path.join(td, 'out_wm.mp4')
            extra_in, filter_args = ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=1)
            subprocess.run(
                [
                    ffmpeg_bin, '-v', 'error', '-y',
                    '-i', mp4_path,
                    *extra_in,
                    *filter_args,
                    '-map', '0:a?',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1',
                    '-crf', '19', '-preset', 'veryfast',
                    '-c:a', 'copy',
                    '-movflags', '+faststart',
                    tmp_out,
                ],
                check=True,
            )
            os.replace(tmp_out, mp4_path)
        return True
    except Exception as exc:
        print(f'[watermark] Warning: failed to apply watermark ({exc})', flush=True)
        return False


def build_standard_info(
    base_info: dict[str, Any],
    *,
    engine: str,
    job: dict[str, Any],
    out_mp4_path: str | None = None,
    expected_w: int | None = None,
    expected_h: int | None = None,
) -> dict[str, Any]:
    """Bọc info.json với schema_version=2 + metadata chuẩn hóa + media_qa (giữ nguyên toàn bộ khóa cũ)."""
    out = dict(base_info or {})
    out.setdefault('loai', engine)
    out['schema_version'] = 2
    if job.get('voice') and not out.get('voice'):
        out['voice'] = job['voice']
    out.setdefault('voice_style', job.get('voice_style') or _ENGINE_DEFAULT_VOICE_STYLE.get(engine, 'storyteller_pro'))
    out.setdefault('toc_do', float(job.get('toc_do') or 1.0))
    if job.get('nhac'):
        out.setdefault('nhac', job['nhac'])
    if out_mp4_path and os.path.isfile(out_mp4_path):
        out['media_qa'] = verify_media_output(
            out_mp4_path,
            expected_w=expected_w,
            expected_h=expected_h,
            min_duration=0.5,
            require_audio=True,
        )
    return out
