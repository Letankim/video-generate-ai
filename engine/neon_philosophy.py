# -*- coding: utf-8 -*-
"""Engine Triết Lý Neon Studio (`triet_ly`) — Motion Essay Wireframe Đêm Khuya.

Phong cách thị giác:
- Không gian phối cảnh 1 điểm tụ dạng wireframe trên nền đen obsidian (`#000000`–`#05070e`).
- 12 bối cảnh kiến trúc wireframe + 12 đồ họa ẩn dụ neon chuyển động theo tiến trình câu nói.
- Nhân vật vector tối giản (4 trang phục × 6 tư thế, chớp mắt & nhép môi theo biên độ giọng thật).
- Phụ đề trắng in nghiêng sắc nét ở vùng trên trung tâm (giống phong cách video luận điểm đêm khuya).
- Hồ sơ giọng `midnight_essay` (Radio Đêm Khuya trầm ấm, nén mượt, nhịp lắng sâu 0.36s).

Chạy: python engine/neon_philosophy.py job.json out/
job.json = {
  "id": "...",
  "script": "...",
  "khung": "ngang" | "doc",
  "nhac": "tram_lang",
  "nhac_vol": 42,
  "voice": "vina:Quang Sơn",
  "voice_style": "midnight_essay",
  "elevenlabs_voice_id": "",
  "toc_do": 0.97,
  "accent_theme": "amber_cyan" | "violet_ice" | "crimson_gold" | "emerald_mint" | "monochrome_gold",
  "host_style": "nam_hoodie" | "nam_ao_choang" | "nu_ao_choang" | "nu_len",
  "show_brand": true,
  "brand": "GÓC SUY NGẪM",
  "_frames": [0, 30]   # tùy chọn test nhanh ảnh tĩnh PNG
}
"""
from __future__ import annotations

import base64
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOC, 'ke_chuyen'))

import giong_tu_nhien as GTN  # noqa: E402
import studio_sfx as SFX  # noqa: E402

SR = 44100
FPS = 24


def _find_ff() -> str:
    env_ff = os.environ.get('FFMPEG')
    if env_ff:
        return env_ff
    w = shutil.which('ffmpeg')
    if w:
        return w
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


FF = _find_ff()


def log(*a):
    print(*a, flush=True)


PHILOSOPHY_SCENES: Dict[str, str] = {
    'hanh_lang_vo_tan': 'Hành lang vô tận',
    'can_phong_trong': 'Căn phòng trống có cửa',
    'phong_dem_suy_tu': 'Phòng đêm suy tư',
    'tram_xe_dem': 'Trạm xe đêm',
    'san_thuong_dem': 'Sân thượng thành phố đêm',
    'cau_thang_xoan': 'Cầu thang xoắn vô cực',
    'thu_vien_bong_toi': 'Thư viện bóng tối',
    'ga_tau_dem': 'Sân ga tàu đêm',
    'cua_so_mua': 'Cửa sổ đêm mưa',
    'con_duong_ngan_sao': 'Con đường ngàn sao',
    'san_khau_anh_sang': 'Sân khấu ánh sáng',
    'ban_lam_viec_dem': 'Bàn làm việc nửa đêm',
}

PHILOSOPHY_METAPHORS: Dict[str, str] = {
    'con_lac': 'Con lắc nhị nguyên (trái / phải)',
    'dau_x': 'Dấu X gạch bỏ lý do',
    'thanh_nang_luong': 'Thanh năng lượng cạn dần',
    'so_sanh': 'So sánh đối chiếu 2 khái niệm',
    'dien_thoai_dem': 'Điện thoại sáng lúc 0:00',
    'ban_co': 'Bàn cờ bế tắc & thu hồi',
    'khoi_lap_phuong': 'Khối lập phương danh dự sống',
    'cua_anh_sang': 'Cánh cửa ánh sáng cuối hành lang',
    'can_bang': 'Cán cân tâm lý nghiêng lệch',
    'vong_lap': 'Vòng lặp thói quen vô tận',
    'do_thi_song': 'Đồ thị sóng cảm xúc',
    'la_ban': 'La bàn tìm lại phương hướng',
}

PHILOSOPHY_POSES = {'dung', 'suy_ngam', 'chi_tay', 'mo_cua', 'quay_lung', 'hai_nguoi'}
PHILOSOPHY_OUTFITS = {'nam_hoodie', 'nam_ao_choang', 'nu_ao_choang', 'nu_len'}

ACCENT_THEMES: Dict[str, Dict[str, str]] = {
    'amber_cyan': {
        'name': 'Vàng Hổ Phách & Xanh Băng',
        'bg': '#000000',
        'wire': 'rgba(226,232,240,0.46)',
        'wire_dim': 'rgba(148,163,184,0.22)',
        'primary': '#eab308',
        'secondary': '#38bdf8',
        'pink': '#ec4899',
        'danger': '#ef4444',
        'glow': 'rgba(234,179,8,0.28)',
        'text': '#f8fafc',
        'muted': '#cbd5e1',
    },
    'violet_ice': {
        'name': 'Tím Đêm & Xanh Băng',
        'bg': '#03030a',
        'wire': 'rgba(216,180,254,0.34)',
        'wire_dim': 'rgba(167,139,250,0.16)',
        'primary': '#a78bfa',
        'secondary': '#67e8f9',
        'pink': '#f472b6',
        'danger': '#fb7185',
        'glow': 'rgba(167,139,250,0.30)',
        'text': '#f8fafc',
        'muted': '#cbd5e1',
    },
    'crimson_gold': {
        'name': 'Đỏ Điện Ảnh & Vàng Kim',
        'bg': '#050204',
        'wire': 'rgba(248,250,252,0.30)',
        'wire_dim': 'rgba(244,63,94,0.14)',
        'primary': '#f59e0b',
        'secondary': '#fb7185',
        'pink': '#f43f5e',
        'danger': '#ef4444',
        'glow': 'rgba(245,158,11,0.26)',
        'text': '#fff7ed',
        'muted': '#fed7aa',
    },
    'emerald_mint': {
        'name': 'Xanh Ngọc & Bạc Hà',
        'bg': '#010605',
        'wire': 'rgba(209,250,229,0.32)',
        'wire_dim': 'rgba(52,211,153,0.14)',
        'primary': '#34d399',
        'secondary': '#38bdf8',
        'pink': '#fbbf24',
        'danger': '#f87171',
        'glow': 'rgba(52,211,153,0.26)',
        'text': '#f0fdf4',
        'muted': '#bbf7d0',
    },
    'monochrome_gold': {
        'name': 'Tối Giản Trắng & Vàng Ấm',
        'bg': '#000000',
        'wire': 'rgba(255,255,255,0.40)',
        'wire_dim': 'rgba(255,255,255,0.16)',
        'primary': '#fde047',
        'secondary': '#e2e8f0',
        'pink': '#fbbf24',
        'danger': '#ef4444',
        'glow': 'rgba(253,224,71,0.24)',
        'text': '#ffffff',
        'muted': '#d4d4d8',
    },
}

_SCENE_ALIASES = {
    'hanh lang vo tan': 'hanh_lang_vo_tan', 'hành lang vô tận': 'hanh_lang_vo_tan', 'hanh_lang': 'hanh_lang_vo_tan',
    'can phong trong': 'can_phong_trong', 'căn phòng trống': 'can_phong_trong', 'phong trong': 'can_phong_trong',
    'phong dem suy tu': 'phong_dem_suy_tu', 'phòng đêm suy tư': 'phong_dem_suy_tu', 'phong dem': 'phong_dem_suy_tu',
    'tram xe dem': 'tram_xe_dem', 'trạm xe đêm': 'tram_xe_dem', 'tram xe buyt': 'tram_xe_dem',
    'san thuong dem': 'san_thuong_dem', 'sân thượng đêm': 'san_thuong_dem', 'san thuong': 'san_thuong_dem',
    'cau thang xoan': 'cau_thang_xoan', 'cầu thang xoắn': 'cau_thang_xoan', 'cau thang': 'cau_thang_xoan',
    'thu vien bong toi': 'thu_vien_bong_toi', 'thư viện bóng tối': 'thu_vien_bong_toi', 'thu vien': 'thu_vien_bong_toi',
    'ga tau dem': 'ga_tau_dem', 'ga tàu đêm': 'ga_tau_dem', 'san ga': 'ga_tau_dem',
    'cua so mua': 'cua_so_mua', 'cửa sổ mưa': 'cua_so_mua', 'dem mua': 'cua_so_mua',
    'con duong ngan sao': 'con_duong_ngan_sao', 'con đường ngàn sao': 'con_duong_ngan_sao', 'con duong': 'con_duong_ngan_sao',
    'san khau anh sang': 'san_khau_anh_sang', 'sân khấu ánh sáng': 'san_khau_anh_sang', 'san khau': 'san_khau_anh_sang',
    'ban lam viec dem': 'ban_lam_viec_dem', 'bàn làm việc đêm': 'ban_lam_viec_dem', 'ban lam viec': 'ban_lam_viec_dem',
}

_METAPHOR_ALIASES = {
    'con lac': 'con_lac', 'con lắc': 'con_lac',
    'dau x': 'dau_x', 'dấu x': 'dau_x', 'gach bo': 'dau_x',
    'thanh nang luong': 'thanh_nang_luong', 'thanh năng lượng': 'thanh_nang_luong', 'nang luong': 'thanh_nang_luong',
    'so sanh': 'so_sanh', 'so sánh': 'so_sanh',
    'dien thoai dem': 'dien_thoai_dem', 'điện thoại đêm': 'dien_thoai_dem', 'dien thoai': 'dien_thoai_dem',
    'ban co': 'ban_co', 'bàn cờ': 'ban_co',
    'khoi lap phuong': 'khoi_lap_phuong', 'khối lập phương': 'khoi_lap_phuong', 'lap phuong': 'khoi_lap_phuong',
    'cua anh sang': 'cua_anh_sang', 'cửa ánh sáng': 'cua_anh_sang', 'anh sang': 'cua_anh_sang',
    'can bang': 'can_bang', 'cân bằng': 'can_bang', 'can can': 'can_bang',
    'vong lap': 'vong_lap', 'vòng lặp': 'vong_lap',
    'do thi song': 'do_thi_song', 'đồ thị sóng': 'do_thi_song', 'song': 'do_thi_song',
    'la ban': 'la_ban', 'la bàn': 'la_ban',
}

_DEFAULT_SCENE_ORDER = list(PHILOSOPHY_SCENES.keys())
_DEFAULT_METAPHOR_ORDER = list(PHILOSOPHY_METAPHORS.keys())


def _norm_key(s: str) -> str:
    x = unicodedata.normalize('NFD', str(s or '').strip().lower().replace('đ', 'd'))
    x = ''.join(ch for ch in x if unicodedata.category(ch) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9_ ]+', ' ', x)).strip()


def resolve_scene_id(raw: str, fallback_idx: int = 0) -> str:
    k = str(raw or '').strip().lower()
    if k in PHILOSOPHY_SCENES:
        return k
    nk = _norm_key(raw)
    if nk.replace(' ', '_') in PHILOSOPHY_SCENES:
        return nk.replace(' ', '_')
    if nk in _SCENE_ALIASES:
        return _SCENE_ALIASES[nk]
    for ak, av in _SCENE_ALIASES.items():
        if ak in nk or nk in ak:
            return av
    return _DEFAULT_SCENE_ORDER[fallback_idx % len(_DEFAULT_SCENE_ORDER)]


def resolve_metaphor_id(raw: str, fallback_idx: int = 0) -> str:
    k = str(raw or '').strip().lower()
    if k in PHILOSOPHY_METAPHORS:
        return k
    nk = _norm_key(raw)
    if nk.replace(' ', '_') in PHILOSOPHY_METAPHORS:
        return nk.replace(' ', '_')
    if nk in _METAPHOR_ALIASES:
        return _METAPHOR_ALIASES[nk]
    for ak, av in _METAPHOR_ALIASES.items():
        if ak in nk or nk in ak:
            return av
    return _DEFAULT_METAPHOR_ORDER[fallback_idx % len(_DEFAULT_METAPHOR_ORDER)]


def parse_philosophy_script(script: str, default_theme: str = 'amber_cyan', default_host: str = 'nam_hoodie') -> Dict[str, Any]:
    """Phân tích kịch bản Triết Lý Neon thành metadata + danh sách cảnh và nhịp thoại."""
    meta: Dict[str, Any] = {
        'title': 'Góc Suy Ngẫm Đêm Khuya',
        'music': 'tram_lang',
        'host_style': default_host if default_host in PHILOSOPHY_OUTFITS else 'nam_hoodie',
        'accent_theme': default_theme if default_theme in ACCENT_THEMES else 'amber_cyan',
    }
    scenes: List[Dict[str, Any]] = []
    cur: Dict[str, Any] | None = None
    used_scenes: List[str] = []

    def _flush():
        nonlocal cur
        if cur is not None:
            if not cur['lines']:
                cur['lines'] = ['...']
            scenes.append(cur)
            cur = None

    for raw_line in str(script or '').splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        m_title = re.match(r'^(?:TIÊU\s*ĐỀ|TIEU\s*DE|TÊN|TEN)\s*:\s*(.+)$', line, re.I)
        if m_title:
            meta['title'] = m_title.group(1).strip()
            continue
        m_mus = re.match(r'^(?:NHẠC|NHAC)\s*:\s*([a-z0-9_]+)', line, re.I)
        if m_mus:
            meta['music'] = m_mus.group(1).strip().lower()
            continue
        m_host = re.match(r'^(?:NHÂN\s*VẬT|NHAN\s*VAT|HOST)\s*:\s*([a-z0-9_]+)', line, re.I)
        if m_host:
            hv = m_host.group(1).strip().lower()
            if hv in PHILOSOPHY_OUTFITS:
                meta['host_style'] = hv
            continue
        m_col = re.match(r'^(?:MÀU|MAU|THEME)\s*:\s*([a-z0-9_]+)', line, re.I)
        if m_col:
            cv = m_col.group(1).strip().lower()
            if cv in ACCENT_THEMES:
                meta['accent_theme'] = cv
            continue
        m_sc = re.match(r'^(?:CẢNH|CANH)\s*:\s*(.+)$', line, re.I)
        if m_sc:
            _flush()
            parts = [p.strip() for p in m_sc.group(1).split('|') if p.strip()]
            sc_idx = len(scenes)
            sc_id = resolve_scene_id(parts[0] if parts else '', fallback_idx=sc_idx)
            # Tránh lặp bối cảnh liền kề nếu người dùng vô tình ghi trùng
            if used_scenes and sc_id == used_scenes[-1]:
                alts = [k for k in _DEFAULT_SCENE_ORDER if k != used_scenes[-1]]
                sc_id = alts[sc_idx % len(alts)]
            used_scenes.append(sc_id)

            met_id = resolve_metaphor_id(parts[1] if len(parts) >= 2 else '', fallback_idx=sc_idx)
            opts: Dict[str, Any] = {'left': '', 'right': '', 'labels': [], 'time': '0:00', 'pose': ''}
            for extra in parts[2:]:
                kv = re.match(r'^([^:]+)\s*:\s*(.+)$', extra)
                if not kv:
                    continue
                k_norm = _norm_key(kv.group(1))
                val = kv.group(2).strip()
                if k_norm in ('trai', 'left'):
                    opts['left'] = val
                elif k_norm in ('phai', 'right'):
                    opts['right'] = val
                elif k_norm in ('nhan', 'labels', 'label'):
                    opts['labels'] = [x.strip() for x in re.split(r'[;,]', val) if x.strip()]
                elif k_norm in ('gio', 'time', 'dong ho'):
                    opts['time'] = val
                elif k_norm in ('pose', 'tu the', 'dang'):
                    pk = _norm_key(val).replace(' ', '_')
                    if pk in PHILOSOPHY_POSES:
                        opts['pose'] = pk
            if not opts['pose']:
                if met_id == 'cua_anh_sang':
                    opts['pose'] = 'quay_lung'
                elif met_id == 'ban_co':
                    opts['pose'] = 'hai_nguoi'
                elif met_id in ('so_sanh', 'dien_thoai_dem'):
                    opts['pose'] = 'chi_tay'
                elif sc_id == 'can_phong_trong':
                    opts['pose'] = 'mo_cua'
                elif sc_idx % 3 == 1:
                    opts['pose'] = 'suy_ngam'
                else:
                    opts['pose'] = 'dung'

            cur = {
                'scene': sc_id,
                'metaphor': met_id,
                'left': opts['left'],
                'right': opts['right'],
                'labels': opts['labels'],
                'time': opts['time'],
                'pose': opts['pose'],
                'lines': [],
            }
            continue

        if cur is None:
            sc_id = _DEFAULT_SCENE_ORDER[0]
            used_scenes.append(sc_id)
            cur = {
                'scene': sc_id,
                'metaphor': 'con_lac',
                'left': '',
                'right': '',
                'labels': [],
                'time': '0:00',
                'pose': 'dung',
                'lines': [],
            }
        cur['lines'].append(line)

    _flush()
    if not scenes:
        scenes.append({
            'scene': 'hanh_lang_vo_tan',
            'metaphor': 'con_lac',
            'left': 'giữ lại',
            'right': 'buông tay',
            'labels': ['lưng chừng'],
            'time': '0:00',
            'pose': 'dung',
            'lines': [meta['title']],
        })
    return {'meta': meta, 'scenes': scenes}


def _mix_audio(
    beats: List[Dict[str, Any]],
    wavs: List[np.ndarray],
    scenes: List[Dict[str, Any]],
    total_s: float,
    music_key: str,
    music_vol: float,
    work: str,
) -> Tuple[str, List[float]]:
    n_tot = int(math.ceil(total_s * SR)) + SR
    vo = np.zeros(n_tot, dtype=np.float32)
    fx = np.zeros(n_tot, dtype=np.float32)

    for b, arr in zip(beats, wavs):
        i0 = max(0, int(b['t0'] * SR))
        m = min(len(arr), n_tot - i0)
        if m > 0:
            vo[i0 : i0 + m] += arr[:m]

    # Âm thanh chuyển cảnh rất tinh tế, giữ không khí radio đêm khuya
    for si, sc in enumerate(scenes):
        if si == 0:
            s_snd = SFX.synth('curtain_swell', SR) * 0.28
            i0 = 0
        else:
            s_snd = SFX.synth('ui_glass_tick', SR) * 0.22
            i0 = max(0, int((sc['t0'] - 0.08) * SR))
        m = min(len(s_snd), n_tot - i0)
        if m > 0:
            fx[i0 : i0 + m] += s_snd[:m]

    # Nhịp hoạt động giọng đọc để duck nhạc nền êm ái
    step = SR // 100
    n_env = n_tot // step
    act = np.zeros(n_env, dtype=np.float32)
    if n_env > 0:
        frames = vo[: n_env * step].reshape(n_env, step)
        rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
        act = np.convolve((rms > 0.012).astype(np.float32), np.ones(45, dtype=np.float32) / 45.0, mode='same')
    t_axis = np.arange(n_tot, dtype=np.float32) / float(SR)
    noi = np.clip(np.interp(t_axis, np.arange(n_env, dtype=np.float32) * 0.01, act) * 1.45, 0.0, 1.0)

    mu = np.zeros(n_tot, dtype=np.float32)
    m_file = next(
        (os.path.join(GOC, 'engine', 'assets', 'nhac', music_key + ext)
         for ext in ('.m4a', '.mp3', '.wav')
         if os.path.isfile(os.path.join(GOC, 'engine', 'assets', 'nhac', music_key + ext))),
        None,
    )
    if m_file and music_key != 'tat' and music_vol > 0:
        raw = subprocess.run(
            [FF, '-v', 'error', '-i', m_file, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
            capture_output=True,
            check=True,
        ).stdout
        m_arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if m_arr.size > 100:
            m_rms = float(np.sqrt(np.mean(m_arr * m_arr) + 1e-12))
            gain = 0.16 * (10.0 ** ((-13.0 + (float(music_vol) - 50.0) * 0.24) / 20.0))
            m_norm = m_arr / m_rms * gain
            mu = np.tile(m_norm, (n_tot // m_norm.size) + 1)[:n_tot] * (1.0 - 0.62 * noi)
            fi = min(int(1.2 * SR), n_tot // 4)
            mu[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)

    n_out = int(total_s * SR)
    y = (vo * 1.05 + fx * 0.65 + mu)[:n_out].astype(np.float32)
    fo = min(int(1.4 * SR), len(y) // 4)
    if fo > 4:
        y[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)
    # Soft-knee limiter sạch: tuyến tính 1:1 dưới 0.84
    ay = np.abs(y)
    thr = 0.84
    knee = 0.12
    y = np.where(ay <= thr, y, np.sign(y) * (thr + knee * np.tanh((ay - thr) / knee)))
    pk = float(np.max(np.abs(y))) if y.size else 0.0
    if pk > 0.92:
        y = y * (0.92 / pk)
    out_wav = os.path.join(work, 'tl_mix.wav')
    GTN._write_pcm16_wav(out_wav, y, SR)

    hop = max(1, SR // 60)
    k_hop = max(1, len(vo[:n_out]) // hop)
    e = np.sqrt(np.mean(vo[: k_hop * hop].reshape(k_hop, hop) ** 2, axis=1))
    env = [round(float(z), 2) for z in np.clip(e / 0.20, 0.0, 1.15)]
    return out_wav, env


def _build_html_doc(
    data: Dict[str, Any],
    w: int,
    h: int,
) -> str:
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<title>Triết Lý Neon Studio</title>
<style>
  html, body {{
    margin: 0; padding: 0; width: {w}px; height: {h}px;
    background: #000; overflow: hidden;
    font-family: "Be Vietnam Pro", "Inter", "Segoe UI", Arial, sans-serif;
  }}
  canvas {{ display: block; width: {w}px; height: {h}px; }}
</style>
</head>
<body>
<canvas id="c" width="{w}" height="{h}"></canvas>
<script>
const DATA = {payload};
const W = {w}, H = {h}, IS_VERT = H > W;
const C = document.getElementById('c');
const G = C.getContext('2d', {{ alpha: false }});
const T = DATA.theme;
const SCENES = DATA.scenes;
const BEATS = DATA.beats;
const ENV = DATA.env || [];

function clamp(v, a, b) {{ return Math.max(a, Math.min(b, v)); }}
function lerp(a, b, t) {{ return a + (b - a) * t; }}
function easeOut(t) {{ t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }}
function easeInOut(t) {{ t = clamp(t, 0, 1); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3)/2; }}

function getEnv(sec) {{
  const idx = Math.floor(sec * 60);
  return (idx >= 0 && idx < ENV.length) ? ENV[idx] : 0;
}}

function drawRoundRect(x, y, rw, rh, r) {{
  r = Math.min(r, rw / 2, rh / 2);
  G.beginPath();
  G.moveTo(x + r, y);
  G.arcTo(x + rw, y, x + rw, y + rh, r);
  G.arcTo(x + rw, y + rh, x, y + rh, r);
  G.arcTo(x, y + rh, x, y, r);
  G.arcTo(x, y, x + rw, y, r);
  G.closePath();
}}

function drawPill(text, cx, cy, col, bg, size) {{
  G.save();
  G.font = `700 ${{size}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  const tw = G.measureText(text).width;
  const px = size * 0.72, ph = size * 1.65, pw = tw + px * 2;
  drawRoundRect(cx - pw / 2, cy - ph / 2, pw, ph, ph / 2);
  G.fillStyle = bg || 'rgba(10,12,20,0.88)';
  G.fill();
  G.lineWidth = Math.max(1.5, size * 0.08);
  G.strokeStyle = col;
  G.shadowColor = col;
  G.shadowBlur = 10;
  G.stroke();
  G.shadowBlur = 0;
  G.fillStyle = col;
  G.textAlign = 'center';
  G.textBaseline = 'middle';
  G.fillText(text, cx, cy + 1);
  G.restore();
}}

function drawGlowText(text, x, y, size, col, align='center', italic=false, weight=700) {{
  G.save();
  G.font = `${{italic ? 'italic ' : ''}}${{weight}} ${{size}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  G.textAlign = align;
  G.textBaseline = 'middle';
  G.shadowColor = col;
  G.shadowBlur = 12;
  G.fillStyle = col;
  G.fillText(text, x, y);
  G.shadowBlur = 0;
  G.fillText(text, x, y);
  G.restore();
}}

// Bụi sao / hạt ánh sáng lơ lửng rất dịu tạo chiều sâu
function drawAtmosphere(t, alpha=1.0) {{
  const rg = G.createRadialGradient(W * 0.5, H * 0.48, Math.min(W, H) * 0.08, W * 0.5, H * 0.5, Math.max(W, H) * 0.68);
  rg.addColorStop(0, T.glow);
  rg.addColorStop(0.55, 'rgba(0,0,0,0)');
  rg.addColorStop(1, 'rgba(0,0,0,0.65)');
  G.fillStyle = T.bg;
  G.fillRect(0, 0, W, H);
  G.save();
  G.globalAlpha = 0.25 * alpha;
  G.fillStyle = rg;
  G.fillRect(0, 0, W, H);
  G.restore();

  G.save();
  for (let i = 0; i < 34; i++) {{
    const px = ((i * 197.3 + t * (4 + (i % 5) * 2.2)) % (W + 40)) - 20;
    const py = ((i * 131.7 + Math.sin(t * 0.5 + i) * 18) % H + H) % H;
    const r = 1.0 + (i % 3) * 0.65;
    G.globalAlpha = (0.12 + 0.14 * (0.5 + 0.5 * Math.sin(t * 1.4 + i * 2.1))) * alpha;
    G.fillStyle = (i % 4 === 0) ? T.primary : '#e2e8f0';
    G.beginPath();
    G.arc(px, py, r, 0, Math.PI * 2);
    G.fill();
  }}
  G.restore();
}}

// ----------------- 12 BỐI CẢNH WIREFRAME 1 ĐIỂM TỤ -----------------
function drawPerspectiveRoom(cx, cy, bw, bh, alpha=1.0) {{
  G.save();
  G.globalAlpha = alpha;
  G.strokeStyle = T.wire;
  G.lineWidth = Math.max(1.2, W / 1100);
  const bx = cx - bw / 2, by = cy - bh / 2;
  G.strokeRect(bx, by, bw, bh);
  // 4 đường phối cảnh tới 4 góc màn hình
  [[bx, by, 0, 0], [bx + bw, by, W, 0], [bx, by + bh, 0, H], [bx + bw, by + bh, W, H]].forEach(([x1, y1, x2, y2]) => {{
    G.beginPath(); G.moveTo(x1, y1); G.lineTo(x2, y2); G.stroke();
  }});
  // Lưới sàn nhẹ
  G.strokeStyle = T.wire_dim;
  for (let i = 1; i < 6; i++) {{
    const u = i / 6;
    const y = lerp(by + bh, H, u * u);
    const xl = lerp(bx, 0, (y - (by + bh)) / Math.max(1, H - (by + bh)));
    const xr = lerp(bx + bw, W, (y - (by + bh)) / Math.max(1, H - (by + bh)));
    G.beginPath(); G.moveTo(xl, y); G.lineTo(xr, y); G.stroke();
  }}
  G.restore();
}}

function drawSceneBG(sceneId, t, p) {{
  const vx = W * 0.5, vy = IS_VERT ? H * 0.45 : H * 0.46;
  const bw = IS_VERT ? W * 0.62 : W * 0.54;
  const bh = IS_VERT ? H * 0.36 : H * 0.44;
  const bx = vx - bw / 2, by = vy - bh / 2;
  G.save();
  G.lineWidth = Math.max(1.2, W / 1050);

  if (sceneId === 'hanh_lang_vo_tan') {{
    const layers = 7;
    const drift = (t * 0.22) % 1;
    for (let i = 0; i < layers; i++) {{
      const k = ((i + drift) / layers);
      const s = Math.pow(k, 1.55);
      const rw = lerp(W * 0.14, W * 1.15, s);
      const rh = lerp(H * 0.12, H * 1.05, s);
      G.strokeStyle = T.wire;
      G.globalAlpha = lerp(0.10, 0.52, s);
      G.strokeRect(vx - rw / 2, vy - rh / 2, rw, rh);
    }}
    G.globalAlpha = 0.26;
    G.strokeStyle = T.wire_dim;
    [[0,0],[W,0],[0,H],[W,H]].forEach(([x,y]) => {{ G.beginPath(); G.moveTo(vx, vy); G.lineTo(x, y); G.stroke(); }});
  }} else if (sceneId === 'can_phong_trong') {{
    drawPerspectiveRoom(vx, vy, bw, bh, 0.9);
    // Cửa sổ 4 ô trên tường sau (đặt cao hơn vùng nhãn dấu X)
    const wx = bx + bw * 0.12, wy = by + bh * 0.10, ww = bw * 0.18, wh = bh * 0.26;
    G.strokeStyle = T.wire; G.strokeRect(wx, wy, ww, wh);
    G.beginPath(); G.moveTo(wx + ww/2, wy); G.lineTo(wx + ww/2, wy + wh); G.moveTo(wx, wy + wh/2); G.lineTo(wx + ww, wy + wh/2); G.stroke();
    // Cánh cửa bên phải hé mở dần theo tiến trình
    const dx = bx + bw + (W - (bx + bw)) * 0.22;
    const dw = (W - (bx + bw)) * 0.58;
    const dy = by + bh * 0.08;
    const dh = bh * 1.12;
    G.strokeStyle = 'rgba(248,250,252,0.72)'; G.lineWidth = 2.2;
    G.strokeRect(dx, dy, dw, dh);
    const open = 0.12 + 0.18 * easeInOut(p);
    G.fillStyle = 'rgba(234,179,8,0.08)';
    G.fillRect(dx, dy, dw * (1 - open), dh);
    G.fillStyle = T.primary;
    G.fillRect(dx + dw * 0.12, dy + dh * 0.52, 16, 4);
  }} else if (sceneId === 'phong_dem_suy_tu') {{
    drawPerspectiveRoom(vx, vy, bw, bh, 0.85);
    // 2 đèn trần ánh vàng ấm
    [0.34, 0.66].forEach(u => {{
      const lx = bx + bw * u;
      G.strokeStyle = T.wire; G.beginPath(); G.moveTo(lx, 0); G.lineTo(lx, by + bh * 0.14); G.stroke();
      const rg = G.createRadialGradient(lx, by + bh * 0.16, 4, lx, by + bh * 0.18, bw * 0.16);
      rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
      G.fillStyle = rg; G.beginPath(); G.arc(lx, by + bh * 0.18, bw * 0.16, 0, Math.PI*2); G.fill();
      G.strokeStyle = T.primary; G.beginPath(); G.arc(lx, by + bh * 0.15, 14, Math.PI, 0); G.stroke();
    }});
    // Cửa sổ xanh neon bên trái
    const sx = bx * 0.14, sy = by * 0.9, sw = bx * 0.62, sh = bh * 0.88;
    G.strokeStyle = T.secondary; G.lineWidth = 2.0; G.shadowColor = T.secondary; G.shadowBlur = 12;
    G.strokeRect(sx, sy, sw, sh);
    G.shadowBlur = 0;
    G.beginPath(); G.moveTo(sx + sw * 0.5, sy); G.lineTo(sx + sw * 0.5, sy + sh); G.stroke();
    // Vòng elip mặt sàn
    G.strokeStyle = 'rgba(248,250,252,0.32)'; G.setLineDash([8, 8]);
    G.beginPath(); G.ellipse(vx, by + bh + (H - (by + bh)) * 0.34, bw * 0.44, bh * 0.14, 0, 0, Math.PI * 2); G.stroke();
    G.setLineDash([]);
  }} else if (sceneId === 'tram_xe_dem') {{
    const horizon = IS_VERT ? H * 0.60 : H * 0.62;
    G.strokeStyle = T.wire_dim;
    G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    // Tòa nhà xa mờ
    for (let i = 0; i < 10; i++) {{
      const rx = (i / 10) * W + 16;
      const rw = W * 0.055;
      const rh = H * (0.10 + (i * 37 % 11) * 0.014);
      G.strokeStyle = T.wire_dim;
      G.strokeRect(rx, horizon - rh, rw, rh);
    }}
    // Nhà chờ xe buýt wireframe
    const shw = IS_VERT ? W * 0.78 : W * 0.48;
    const shh = IS_VERT ? H * 0.24 : H * 0.36;
    const shx = vx - shw / 2, shy = horizon - shh * 0.72;
    G.strokeStyle = 'rgba(248,250,252,0.68)'; G.lineWidth = 2.0;
    G.beginPath(); G.moveTo(shx - 20, shy); G.lineTo(shx + shw + 20, shy); G.stroke();
    G.beginPath(); G.moveTo(shx, shy); G.lineTo(shx, horizon + 40); G.moveTo(shx + shw, shy); G.lineTo(shx + shw, horizon + 40); G.stroke();
    // Ghế dài
    G.strokeRect(shx + shw * 0.16, horizon - 20, shw * 0.68, 20);
    // Đèn nhỏ dưới mái
    [0.2, 0.5, 0.8].forEach(u => {{
      const lx = shx + shw * u;
      G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 10;
      G.beginPath(); G.arc(lx, shy + 10, 3.5, 0, Math.PI * 2); G.fill();
    }});
    G.shadowBlur = 0;
  }} else if (sceneId === 'san_thuong_dem') {{
    const horizon = IS_VERT ? H * 0.58 : H * 0.60;
    // Lưới chân trời
    G.strokeStyle = T.wire;
    G.beginPath(); G.moveTo(0, horizon + H * 0.12); G.lineTo(W, horizon + H * 0.12); G.stroke();
    for (let i = 0; i <= 14; i++) {{
      const rx = (i / 14) * W;
      G.strokeStyle = T.wire_dim;
      G.beginPath(); G.moveTo(vx, horizon - H * 0.18); G.lineTo(rx, H); G.stroke();
    }}
    // Skyline thành phố đêm
    for (let i = 0; i < 16; i++) {{
      const bx2 = i * (W / 16) + 8;
      const bw2 = W / 18;
      const bh2 = H * (0.08 + ((i * 53) % 13) * 0.016);
      G.strokeStyle = T.wire;
      G.strokeRect(bx2, horizon - bh2, bw2, bh2);
      if (i % 3 === 0) {{
        G.fillStyle = T.primary; G.globalAlpha = 0.35;
        G.fillRect(bx2 + bw2 * 0.3, horizon - bh2 + 12, 4, 4);
        G.globalAlpha = 1;
      }}
    }}
    // Lan can sân thượng
    G.strokeStyle = 'rgba(248,250,252,0.52)'; G.lineWidth = 2;
    G.beginPath(); G.moveTo(0, horizon + 46); G.lineTo(W, horizon + 46); G.stroke();
  }} else if (sceneId === 'cau_thang_xoan') {{
    const steps = 14;
    for (let i = 0; i < steps; i++) {{
      const u = i / steps;
      const ang = u * Math.PI * 2.2 + t * 0.3;
      const r = lerp(Math.min(W, H) * 0.08, Math.min(W, H) * 0.42, u);
      const sx = vx + Math.cos(ang) * r;
      const sy = vy + Math.sin(ang) * r * 0.62 - (u - 0.5) * H * 0.32;
      G.strokeStyle = i % 3 === 0 ? T.primary : T.wire;
      G.globalAlpha = 0.28 + 0.52 * u;
      G.strokeRect(sx - 24 * (0.5 + u), sy - 8, 48 * (0.5 + u), 14);
    }}
    G.globalAlpha = 1;
  }} else if (sceneId === 'thu_vien_bong_toi') {{
    drawPerspectiveRoom(vx, vy, bw * 0.9, bh, 0.72);
    // Kệ sách hai bên phối cảnh
    for (let side of [-1, 1]) {{
      for (let r = 0; r < 5; r++) {{
        const y1 = by + bh * (0.14 + r * 0.18);
        const y2 = lerp(0, H, 0.14 + r * 0.18);
        const x1 = side < 0 ? bx : bx + bw * 0.9;
        const x2 = side < 0 ? 0 : W;
        G.strokeStyle = T.wire_dim;
        G.beginPath(); G.moveTo(x1, y1); G.lineTo(x2, y2); G.stroke();
      }}
    }}
  }} else if (sceneId === 'ga_tau_dem') {{
    const horizon = IS_VERT ? H * 0.54 : H * 0.52;
    G.strokeStyle = T.wire;
    [-1, 1].forEach(s => {{
      G.beginPath(); G.moveTo(vx + s * 14, horizon); G.lineTo(vx + s * W * 0.45, H); G.stroke();
      G.beginPath(); G.moveTo(vx + s * 36, horizon); G.lineTo(vx + s * W * 0.72, H); G.stroke();
    }});
    for (let i = 0; i < 10; i++) {{
      const u = ((i + (t * 0.5) % 1) / 10);
      const y = lerp(horizon, H, u * u);
      const hw = lerp(22, W * 0.65, u * u);
      G.strokeStyle = T.wire_dim;
      G.beginPath(); G.moveTo(vx - hw, y); G.lineTo(vx + hw, y); G.stroke();
    }}
  }} else if (sceneId === 'cua_so_mua') {{
    const wx = vx - bw * 0.46, wy = vy - bh * 0.46, ww = bw * 0.92, wh = bh * 0.92;
    G.strokeStyle = T.secondary; G.lineWidth = 2; G.shadowColor = T.secondary; G.shadowBlur = 10;
    G.strokeRect(wx, wy, ww, wh);
    G.shadowBlur = 0;
    G.beginPath(); G.moveTo(wx + ww * 0.5, wy); G.lineTo(wx + ww * 0.5, wy + wh); G.moveTo(wx, wy + wh * 0.55); G.lineTo(wx + ww, wy + wh * 0.55); G.stroke();
    // Hạt mưa rơi chéo
    G.strokeStyle = 'rgba(186,230,253,0.42)'; G.lineWidth = 1.1;
    for (let i = 0; i < 36; i++) {{
      const rx = wx + ((i * 67.3 + t * 55) % ww);
      const ry = wy + ((i * 41.9 + t * 290) % wh);
      G.beginPath(); G.moveTo(rx, ry); G.lineTo(rx - 6, ry + 18); G.stroke();
    }}
  }} else if (sceneId === 'con_duong_ngan_sao') {{
    const horizon = IS_VERT ? H * 0.52 : H * 0.54;
    G.strokeStyle = T.wire_dim;
    G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    // Vạch đường hút về chân trời
    G.strokeStyle = T.primary; G.lineWidth = 2;
    G.beginPath(); G.moveTo(vx, horizon); G.lineTo(vx - W * 0.28, H); G.moveTo(vx, horizon); G.lineTo(vx + W * 0.28, H); G.stroke();
    for (let i = 0; i < 9; i++) {{
      const u = ((i + (t * 0.65) % 1) / 9);
      const y1 = lerp(horizon, H, u * u), y2 = lerp(horizon, H, Math.min(1, (u + 0.05) ** 2));
      G.strokeStyle = T.wire; G.beginPath(); G.moveTo(vx, y1); G.lineTo(vx, y2); G.stroke();
    }}
  }} else if (sceneId === 'san_khau_anh_sang') {{
    const floorY = IS_VERT ? H * 0.72 : H * 0.76;
    const rg = G.createRadialGradient(vx, 0, 12, vx, floorY, W * 0.45);
    rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg;
    G.beginPath(); G.moveTo(vx - 60, 0); G.lineTo(vx + 60, 0); G.lineTo(vx + W * 0.34, floorY); G.lineTo(vx - W * 0.34, floorY); G.closePath(); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 1.6;
    G.beginPath(); G.ellipse(vx, floorY, W * 0.28, H * 0.06, 0, 0, Math.PI * 2); G.stroke();
  }} else {{
    // ban_lam_viec_dem
    drawPerspectiveRoom(vx, vy, bw, bh, 0.75);
    const ty = IS_VERT ? H * 0.72 : H * 0.74;
    G.strokeStyle = 'rgba(248,250,252,0.58)'; G.lineWidth = 2;
    G.strokeRect(vx - W * 0.28, ty, W * 0.56, 12);
    G.beginPath(); G.moveTo(vx - W * 0.24, ty + 12); G.lineTo(vx - W * 0.24, H); G.moveTo(vx + W * 0.24, ty + 12); G.lineTo(vx + W * 0.24, H); G.stroke();
    // Màn hình laptop neon phát sáng nhẹ
    G.strokeStyle = T.secondary; G.strokeRect(vx - 72, ty - 84, 144, 82);
  }}
  G.restore();
}}

// ----------------- 12 ĐỒ HỌA ẨN DỤ NEON -----------------
function drawMetaphor(sc, t, p, bi) {{
  const id = sc.metaphor;
  const cx = IS_VERT ? W * 0.5 : (sc.pose === 'mo_cua' ? W * 0.42 : sc.pose === 'chi_tay' ? W * 0.56 : W * 0.5);
  const cy = IS_VERT ? H * 0.47 : H * 0.52;
  const scale = IS_VERT ? 0.92 : 1.0;
  const lblSize = Math.round((IS_VERT ? 26 : 24) * scale);
  const leftTxt = sc.left || 'giữ lại';
  const rightTxt = sc.right || 'buông tay';
  const labels = (sc.labels && sc.labels.length) ? sc.labels : ['câu trả lời', 'lý do'];

  G.save();
  if (id === 'con_lac') {{
    const pivotY = cy - H * 0.20;
    const arm = Math.min(W, H) * (IS_VERT ? 0.30 : 0.34);
    const swing = Math.sin(t * 2.1) * 0.58;
    const bx = cx + Math.sin(swing) * arm;
    const by = pivotY + Math.cos(swing) * arm;
    const bobCol = swing < -0.15 ? T.pink : swing > 0.15 ? T.primary : T.secondary;
    G.strokeStyle = 'rgba(248,250,252,0.85)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx, pivotY); G.lineTo(bx, by); G.stroke();
    G.fillStyle = '#fff'; G.beginPath(); G.arc(cx, pivotY, 5, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(bx, by, 26 * scale, 0, Math.PI * 2);
    G.strokeStyle = bobCol; G.lineWidth = 4; G.shadowColor = bobCol; G.shadowBlur = 22; G.stroke();
    G.fillStyle = 'rgba(0,0,0,0.65)'; G.fill(); G.shadowBlur = 0;
    drawGlowText(leftTxt, cx - Math.min(W, H) * 0.30, cy + H * 0.08, lblSize, swing < -0.1 ? T.pink : T.muted, 'center', false, 700);
    drawGlowText(rightTxt, cx + Math.min(W, H) * 0.30, cy + H * 0.08, lblSize, swing > 0.1 ? T.primary : T.muted, 'center', false, 700);
    if (labels[0]) drawPill(labels[0], cx, cy - H * 0.06, T.secondary, 'rgba(8,14,26,0.88)', Math.round(lblSize * 0.85));
  }} else if (id === 'dau_x') {{
    const rows = labels.slice(0, 3);
    if (rows.length < 2) rows.push('lý do đủ đẹp để ở lại');
    const gap = Math.round(70 * scale);
    const startY = cy + 36 * scale - ((rows.length - 1) * gap) / 2;
    rows.forEach((tx, idx) => {{
      const ry = startY + idx * gap;
      const show = easeOut((p * rows.length * 1.15) - idx * 0.72);
      if (show <= 0.02) return;
      G.save(); G.globalAlpha = show;
      drawGlowText(tx, cx - 24 * scale, ry, lblSize, T.text, 'right', false, 600);
      const x0 = cx + 26 * scale, sz = 18 * scale;
      G.strokeStyle = T.danger; G.lineWidth = 5; G.lineCap = 'round';
      G.shadowColor = T.danger; G.shadowBlur = 14;
      G.beginPath(); G.moveTo(x0 - sz, ry - sz); G.lineTo(x0 + sz, ry + sz);
      G.moveTo(x0 + sz, ry - sz); G.lineTo(x0 - sz, ry + sz); G.stroke();
      G.restore();
    }});
  }} else if (id === 'thanh_nang_luong') {{
    const rows = labels.slice(0, 3);
    if (rows.length < 2) rows.push('sự tỉnh táo');
    const bw2 = Math.min(W * 0.42, 340 * scale), bh2 = 22 * scale, gap = 74 * scale;
    const startY = cy - ((rows.length - 1) * gap) / 2 + 18 * scale;
    rows.forEach((tx, idx) => {{
      const ry = startY + idx * gap;
      const lvl = clamp(1.0 - easeInOut(p * 1.05 - idx * 0.14) * 0.88, 0.08, 1.0);
      const col = idx % 2 === 0 ? T.primary : T.secondary;
      drawGlowText(tx, cx, ry - 26 * scale, Math.round(lblSize * 0.92), T.text, 'center', false, 600);
      drawRoundRect(cx - bw2 / 2, ry - bh2 / 2, bw2, bh2, bh2 / 2);
      G.strokeStyle = 'rgba(248,250,252,0.75)'; G.lineWidth = 2; G.stroke();
      drawRoundRect(cx - bw2 / 2 + 4, ry - bh2 / 2 + 4, (bw2 - 8) * lvl, bh2 - 8, (bh2 - 8) / 2);
      G.fillStyle = col; G.shadowColor = col; G.shadowBlur = 14; G.fill(); G.shadowBlur = 0;
    }});
  }} else if (id === 'so_sanh') {{
    const dist = IS_VERT ? W * 0.24 : 185 * scale;
    const pop = easeOut(p * 2.2);
    G.save(); G.globalAlpha = pop;
    drawPill(leftTxt, cx - dist, cy + 28 * scale, T.pink, 'rgba(20,6,14,0.9)', Math.round(lblSize * 0.95));
    drawPill(rightTxt, cx + dist, cy + 28 * scale, T.primary, 'rgba(20,16,4,0.9)', Math.round(lblSize * 0.95));
    G.strokeStyle = T.wire; G.setLineDash([7, 7]); G.lineWidth = 2;
    G.beginPath(); G.moveTo(cx - dist + 85, cy + 28 * scale); G.lineTo(cx + dist - 85, cy + 28 * scale); G.stroke();
    G.setLineDash([]);
    drawGlowText('≠', cx, cy + 26 * scale, Math.round(lblSize * 1.45), T.text, 'center', false, 800);
    G.restore();
  }} else if (id === 'dien_thoai_dem') {{
    const pw = 112 * scale, ph = 200 * scale;
    const pulse = 0.7 + 0.3 * Math.sin(t * 3.8);
    G.save();
    G.shadowColor = T.secondary; G.shadowBlur = 28 * pulse;
    drawRoundRect(cx - pw / 2, cy - ph / 2, pw, ph, 18 * scale);
    G.fillStyle = 'rgba(10,18,32,0.92)'; G.fill();
    G.strokeStyle = T.secondary; G.lineWidth = 3.2; G.stroke();
    G.shadowBlur = 0;
    drawGlowText(sc.time || '0:00', cx, cy - 26 * scale, Math.round(30 * scale), '#ffffff', 'center', false, 800);
    G.fillStyle = 'rgba(56,189,248,0.22)';
    drawRoundRect(cx - pw * 0.36, cy + 10 * scale, pw * 0.72, 24 * scale, 6); G.fill();
    if (labels[0]) drawPill(labels[0], cx, cy + ph / 2 + 38 * scale, T.pink, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
    G.restore();
  }} else if (id === 'ban_co') {{
    const cols = 6, rows = 3, cw = 54 * scale, ch = 36 * scale;
    const gx = cx - (cols * cw) / 2, gy = cy - (rows * ch) / 2;
    G.save();
    for (let r = 0; r < rows; r++) {{
      for (let c = 0; c < cols; c++) {{
        G.strokeStyle = (r + c) % 2 === 0 ? T.secondary : T.wire;
        G.fillStyle = (r + c) % 2 === 0 ? 'rgba(56,189,248,0.12)' : 'rgba(255,255,255,0.03)';
        G.fillRect(gx + c * cw, gy + r * ch, cw, ch);
        G.strokeRect(gx + c * cw, gy + r * ch, cw, ch);
      }}
    }}
    const fade = 1 - easeInOut((p - 0.55) / 0.4) * 0.65;
    G.globalAlpha = fade;
    [[1, 1, T.primary], [4, 1, T.pink]].forEach(([c, r, col]) => {{
      G.strokeStyle = col; G.lineWidth = 3; G.shadowColor = col; G.shadowBlur = 12;
      G.beginPath(); G.arc(gx + (c + 0.5) * cw, gy + (r + 0.5) * ch, 12 * scale, 0, Math.PI * 2); G.stroke();
    }});
    G.shadowBlur = 0; G.globalAlpha = 1;
    if (labels[0]) drawPill(labels[0], cx, gy + rows * ch + 40 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.88));
    G.restore();
  }} else if (id === 'khoi_lap_phuong') {{
    const s = 66 * scale;
    const a = t * 0.65;
    const pts = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([x,y,z]) => {{
      const rx = x * Math.cos(a) - z * Math.sin(a);
      const rz = x * Math.sin(a) + z * Math.cos(a);
      const ry = y * Math.cos(0.48) - rz * Math.sin(0.48);
      const fz = y * Math.sin(0.48) + rz * Math.cos(0.48);
      const persp = 4.2 / (4.2 + fz * 0.55);
      return [cx + rx * s * persp, cy + ry * s * persp];
    }});
    const edges = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    G.save();
    const rg = G.createRadialGradient(cx, cy, 8, cx, cy, s * 1.9);
    rg.addColorStop(0, 'rgba(56,189,248,0.28)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy, s * 1.9, 0, Math.PI * 2); G.fill();
    G.strokeStyle = T.secondary; G.lineWidth = 2.6; G.shadowColor = T.secondary; G.shadowBlur = 14;
    edges.forEach(([i, j]) => {{
      G.beginPath(); G.moveTo(pts[i][0], pts[i][1]); G.lineTo(pts[j][0], pts[j][1]); G.stroke();
    }});
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + s * 1.7, T.secondary, 'rgba(8,14,26,0.92)', Math.round(lblSize * 0.90));
    G.restore();
  }} else if (id === 'cua_anh_sang') {{
    const dw = lerp(120, 175, easeOut(p)) * scale;
    const dh = lerp(90, 130, easeOut(p)) * scale;
    const px = W * 0.5, py = IS_VERT ? H * 0.45 : H * 0.46;
    const rg = G.createRadialGradient(px, py, 16, px, py, Math.max(dw, dh) * 2.4);
    rg.addColorStop(0, 'rgba(254,240,138,0.92)');
    rg.addColorStop(0.28, T.glow);
    rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(px, py, Math.max(dw, dh) * 2.4, 0, Math.PI * 2); G.fill();
    G.fillStyle = '#fef3c7';
    G.shadowColor = T.primary; G.shadowBlur = 32;
    G.fillRect(px - dw / 2, py - dh / 2, dw, dh);
    G.shadowBlur = 0;
  }} else if (id === 'can_bang') {{
    const tilt = Math.sin(t * 1.3) * 0.14 - 0.12 * easeOut(p);
    const arm = 175 * scale;
    G.strokeStyle = 'rgba(248,250,252,0.82)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx, cy + 90 * scale); G.lineTo(cx, cy - 35 * scale); G.stroke();
    G.beginPath(); G.moveTo(cx - Math.cos(tilt) * arm, cy - 35 * scale - Math.sin(tilt) * arm);
    G.lineTo(cx + Math.cos(tilt) * arm, cy - 35 * scale + Math.sin(tilt) * arm); G.stroke();
    drawPill(leftTxt, cx - Math.cos(tilt) * arm, cy + 16 * scale - Math.sin(tilt) * arm, T.pink, 'rgba(15,8,18,0.9)', Math.round(lblSize * 0.86));
    drawPill(rightTxt, cx + Math.cos(tilt) * arm, cy + 16 * scale + Math.sin(tilt) * arm, T.primary, 'rgba(16,14,6,0.9)', Math.round(lblSize * 0.86));
  }} else if (id === 'vong_lap') {{
    const r = 98 * scale;
    G.strokeStyle = T.wire_dim; G.lineWidth = 2; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    const ang = t * 1.9;
    G.strokeStyle = T.primary; G.lineWidth = 5; G.shadowColor = T.primary; G.shadowBlur = 16;
    G.beginPath(); G.arc(cx, cy, r, ang, ang + Math.PI * 1.25); G.stroke();
    G.shadowBlur = 0;
    const dx = cx + Math.cos(ang + Math.PI * 1.25) * r, dy = cy + Math.sin(ang + Math.PI * 1.25) * r;
    G.fillStyle = T.secondary; G.beginPath(); G.arc(dx, dy, 8 * scale, 0, Math.PI * 2); G.fill();
    if (labels[0]) drawGlowText(labels[0], cx, cy, Math.round(lblSize * 0.95), T.text, 'center', false, 700);
  }} else if (id === 'do_thi_song') {{
    const gw = 380 * scale, gh = 110 * scale;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(cx - gw / 2, cy); G.lineTo(cx + gw / 2, cy); G.stroke();
    G.strokeStyle = T.secondary; G.lineWidth = 3.5; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath();
    for (let i = 0; i <= 80; i++) {{
      const u = i / 80;
      const x = cx - gw / 2 + u * gw;
      const amp = lerp(1.0, 0.22, p) * gh * 0.45;
      const y = cy + Math.sin(u * Math.PI * 6 - t * 3.0) * amp;
      if (i === 0) G.moveTo(x, y); else G.lineTo(x, y);
    }}
    G.stroke(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + gh * 0.72, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else {{
    // la_ban
    const r = 92 * scale;
    G.strokeStyle = T.wire; G.lineWidth = 2.5; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    ['B', 'Đ', 'N', 'T'].forEach((ch, idx) => {{
      const a = -Math.PI / 2 + idx * Math.PI / 2;
      drawGlowText(ch, cx + Math.cos(a) * (r + 24), cy + Math.sin(a) * (r + 24), Math.round(lblSize * 0.8), T.muted, 'center', false, 700);
    }});
    const targetAng = -Math.PI / 2 + Math.sin(t * 2.2) * (1 - p) * 1.4;
    G.save(); G.translate(cx, cy); G.rotate(targetAng);
    G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(r * 0.78, 0); G.lineTo(-14, -10); G.lineTo(-14, 10); G.closePath(); G.fill();
    G.shadowBlur = 0; G.fillStyle = T.secondary;
    G.beginPath(); G.moveTo(-r * 0.65, 0); G.lineTo(0, -8); G.lineTo(0, 8); G.closePath(); G.fill();
    G.restore();
    if (labels[0]) drawPill(labels[0], cx, cy + r + 52, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }}
  G.restore();
}}

// ----------------- NHÂN VẬT VECTOR TỐI GIẢN -----------------
function getOutfitPalette(style) {{
  if (style === 'nam_ao_choang') return {{ coat: '#1e293b', inner: '#e2e8f0', pants: '#0f172a', hair: '#271e19', skin: '#f1c7a6', fem: false }};
  if (style === 'nu_ao_choang')  return {{ coat: '#475569', inner: '#f1f5f9', pants: '#1e293b', hair: '#2a1d17', skin: '#f6d1b6', fem: true }};
  if (style === 'nu_len')        return {{ coat: '#9a6b52', inner: '#fef3c7', pants: '#334155', hair: '#231814', skin: '#f5d0b5', fem: true }};
  return {{ coat: '#4b5563', inner: '#9a5b32', pants: '#1e2d4d', hair: '#2b1e16', skin: '#f2c8a8', fem: false }};
}}

function drawHost(x, footY, scale, style, pose, t, env, alpha=1.0, silhouette=false) {{
  const pal = getOutfitPalette(style);
  const breath = Math.sin(t * 2.2) * 2.2 * scale;
  const isBack = pose === 'quay_lung';
  const blink = (Math.sin(t * 1.15) > 0.96);

  G.save();
  G.globalAlpha = alpha;
  G.translate(x, footY);
  if (silhouette) {{
    G.filter = 'brightness(0.55) saturate(0.2)';
  }}

  // Bóng chân dịu
  G.fillStyle = 'rgba(0,0,0,0.45)';
  G.beginPath(); G.ellipse(0, 0, 42 * scale, 9 * scale, 0, 0, Math.PI * 2); G.fill();

  // Chân & giày
  G.fillStyle = pal.pants;
  drawRoundRect(-28 * scale, -112 * scale, 24 * scale, 100 * scale, 8 * scale); G.fill();
  drawRoundRect(4 * scale, -112 * scale, 24 * scale, 100 * scale, 8 * scale); G.fill();
  G.fillStyle = '#0f172a';
  drawRoundRect(-31 * scale, -16 * scale, 28 * scale, 14 * scale, 6 * scale); G.fill();
  drawRoundRect(3 * scale, -16 * scale, 28 * scale, 14 * scale, 6 * scale); G.fill();
  G.fillStyle = '#e2e8f0';
  G.fillRect(-30 * scale, -5 * scale, 26 * scale, 3 * scale);
  G.fillRect(4 * scale, -5 * scale, 26 * scale, 3 * scale);

  // Thân áo khoác + áo trong
  const torsoY = -226 * scale + breath;
  G.fillStyle = pal.coat;
  drawRoundRect(-42 * scale, torsoY, 84 * scale, 122 * scale, 18 * scale); G.fill();
  if (!isBack) {{
    G.fillStyle = pal.inner;
    drawRoundRect(-22 * scale, torsoY + 6 * scale, 44 * scale, 108 * scale, 10 * scale); G.fill();
    // Khóa kéo / đường chỉ
    G.strokeStyle = 'rgba(255,255,255,0.22)'; G.lineWidth = 2 * scale;
    G.beginPath(); G.moveTo(-22 * scale, torsoY + 6 * scale); G.lineTo(-22 * scale, torsoY + 112 * scale);
    G.moveTo(22 * scale, torsoY + 6 * scale); G.lineTo(22 * scale, torsoY + 112 * scale); G.stroke();
  }}

  // Cánh tay theo tư thế
  G.fillStyle = pal.coat;
  const armW = 20 * scale;
  if (pose === 'chi_tay' || pose === 'mo_cua') {{
    // Tay trái hạ tự nhiên
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    // Tay phải giơ sang phải chỉ điểm / chạm tay nắm cửa
    G.save();
    G.translate(38 * scale, torsoY + 18 * scale);
    G.rotate(pose === 'mo_cua' ? -0.35 : -0.18);
    G.fillStyle = pal.coat; drawRoundRect(0, -10 * scale, 92 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(96 * scale, 0, 9.5 * scale, 0, Math.PI * 2); G.fill();
    G.restore();
  }} else if (pose === 'suy_ngam') {{
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    // Tay phải đưa lên cằm suy tư
    G.save();
    G.translate(34 * scale, torsoY + 26 * scale);
    G.rotate(-1.85);
    G.fillStyle = pal.coat; drawRoundRect(-8 * scale, -8 * scale, 64 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(58 * scale, 2 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.restore();
  }} else {{
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 94 * scale, 10 * scale); G.fill();
    drawRoundRect(36 * scale, torsoY + 8 * scale, armW, 94 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin;
    G.beginPath(); G.arc(-46 * scale, torsoY + 106 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(46 * scale, torsoY + 106 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
  }}

  // Cổ & đầu
  const headCY = torsoY - 38 * scale;
  G.fillStyle = pal.skin;
  G.fillRect(-10 * scale, torsoY - 12 * scale, 20 * scale, 16 * scale);
  G.beginPath(); G.arc(0, headCY, 34 * scale, 0, Math.PI * 2); G.fill();

  // Tóc (không bao giờ che mắt)
  G.fillStyle = pal.hair;
  if (isBack) {{
    G.beginPath(); G.arc(0, headCY - 2 * scale, 36 * scale, 0, Math.PI * 2); G.fill();
  }} else {{
    if (pal.fem) {{
      drawRoundRect(-38 * scale, headCY - 18 * scale, 15 * scale, 64 * scale, 8 * scale); G.fill();
      drawRoundRect(23 * scale, headCY - 18 * scale, 15 * scale, 64 * scale, 8 * scale); G.fill();
    }}
    // Nắp tóc phía trên trán gọn gàng
    G.beginPath();
    G.arc(0, headCY - 11 * scale, 35 * scale, Math.PI * 1.03, Math.PI * 1.97);
    G.closePath();
    G.fill();
    // Vài lọn tóc mái lệch nhẹ
    G.beginPath();
    G.moveTo(-24 * scale, headCY - 22 * scale);
    G.lineTo(-10 * scale, headCY - 10 * scale);
    G.lineTo(0, headCY - 20 * scale);
    G.lineTo(14 * scale, headCY - 11 * scale);
    G.lineTo(26 * scale, headCY - 22 * scale);
    G.closePath();
    G.fill();
    // Tai nhỏ hai bên
    G.fillStyle = pal.skin;
    G.beginPath(); G.arc(-34 * scale, headCY + 2 * scale, 5.5 * scale, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(34 * scale, headCY + 2 * scale, 5.5 * scale, 0, Math.PI * 2); G.fill();
    // Lông mày & mắt biểu cảm rõ nét
    G.fillStyle = '#1e1612';
    drawRoundRect(-19 * scale, headCY - 8 * scale, 13 * scale, 3.2 * scale, 2 * scale); G.fill();
    drawRoundRect(6 * scale, headCY - 8 * scale, 13 * scale, 3.2 * scale, 2 * scale); G.fill();
    if (blink) {{
      G.fillRect(-17 * scale, headCY + 2 * scale, 10 * scale, 2.5 * scale);
      G.fillRect(7 * scale, headCY + 2 * scale, 10 * scale, 2.5 * scale);
    }} else {{
      G.fillStyle = '#ffffff';
      G.beginPath(); G.ellipse(-12 * scale, headCY + 2 * scale, 6.2 * scale, 5.2 * scale, 0, 0, Math.PI * 2); G.fill();
      G.beginPath(); G.ellipse(12 * scale, headCY + 2 * scale, 6.2 * scale, 5.2 * scale, 0, 0, Math.PI * 2); G.fill();
      G.fillStyle = '#0f172a';
      G.beginPath(); G.arc(-11.5 * scale, headCY + 2 * scale, 3.4 * scale, 0, Math.PI * 2); G.fill();
      G.beginPath(); G.arc(12.5 * scale, headCY + 2 * scale, 3.4 * scale, 0, Math.PI * 2); G.fill();
      G.fillStyle = '#ffffff';
      G.beginPath(); G.arc(-10.2 * scale, headCY + 0.6 * scale, 1.3 * scale, 0, Math.PI * 2); G.fill();
      G.beginPath(); G.arc(13.8 * scale, headCY + 0.6 * scale, 1.3 * scale, 0, Math.PI * 2); G.fill();
    }}
    // Miệng nhép theo biên độ giọng đọc thật
    const mouthOpen = clamp(env * 10.0, 0, 8.5) * scale;
    if (mouthOpen > 1.8 * scale) {{
      G.fillStyle = '#5b2323';
      drawRoundRect(-7 * scale, headCY + 16 * scale - mouthOpen / 2, 14 * scale, mouthOpen, 4 * scale); G.fill();
    }} else {{
      G.strokeStyle = '#3f2e26'; G.lineWidth = 2.4 * scale;
      G.beginPath(); G.moveTo(-7 * scale, headCY + 16 * scale); G.lineTo(7 * scale, headCY + 16 * scale); G.stroke();
    }}
  }}
  G.restore();
}}

// ----------------- HEADER & PHỤ ĐỀ -----------------
function drawTopBrand() {{
  if (!DATA.show_brand || !DATA.brand) return;
  const txt = DATA.brand.toUpperCase();
  G.save();
  const sz = IS_VERT ? 38 : 34;
  G.font = `900 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  G.textAlign = 'center';
  G.textBaseline = 'middle';
  G.lineWidth = 2.2;
  G.strokeStyle = 'rgba(248,250,252,0.88)';
  G.strokeText(txt, W / 2, IS_VERT ? H * 0.055 : H * 0.068);
  G.restore();
}}

function wrapBalanced(text, font, maxW, maxLines=2) {{
  G.font = font;
  const words = String(text || '').trim().split(/\\s+/).filter(Boolean);
  if (!words.length) return [];
  const full = words.join(' ');
  if (G.measureText(full).width <= maxW || maxLines <= 1) return [full];
  let bestIdx = 1, bestDiff = 1e9;
  for (let i = 1; i < words.length; i++) {{
    const l1 = words.slice(0, i).join(' ');
    const l2 = words.slice(i).join(' ');
    const w1 = G.measureText(l1).width, w2 = G.measureText(l2).width;
    if (w1 <= maxW && w2 <= maxW) {{
      const d = Math.abs(w1 - w2);
      if (d < bestDiff) {{ bestDiff = d; bestIdx = i; }}
    }}
  }}
  return [words.slice(0, bestIdx).join(' '), words.slice(bestIdx).join(' ')];
}}

function drawSubtitle(beatText, alpha=1.0) {{
  if (!beatText) return;
  G.save();
  G.globalAlpha = alpha;
  const sz = IS_VERT ? 38 : 32;
  const font = `italic 700 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  const lines = wrapBalanced(beatText, font, W * (IS_VERT ? 0.84 : 0.66), 2);
  const y0 = IS_VERT ? H * 0.16 : H * 0.175;
  const lh = sz * 1.32;
  G.font = font;
  G.textAlign = 'center';
  G.textBaseline = 'middle';
  lines.forEach((ln, i) => {{
    const yy = y0 + i * lh;
    G.lineWidth = Math.max(5, sz * 0.18);
    G.strokeStyle = 'rgba(0,0,0,0.92)';
    G.lineJoin = 'round';
    G.strokeText(ln, W / 2, yy);
    G.fillStyle = '#ffffff';
    G.fillText(ln, W / 2, yy);
  }});
  G.restore();
}}

function ve(t) {{
  let scIdx = 0;
  for (let i = 0; i < SCENES.length; i++) {{
    if (t >= SCENES[i].t0) scIdx = i;
  }}
  const sc = SCENES[scIdx];
  const p = clamp((t - sc.t0) / Math.max(0.2, sc.t1 - sc.t0), 0, 1);

  let beat = null, bi = 0;
  for (let i = 0; i < BEATS.length; i++) {{
    if (t >= BEATS[i].t0 && t < BEATS[i].t1 + 0.2) {{
      beat = BEATS[i]; bi = i; break;
    }}
  }}
  const env = getEnv(t);

  drawAtmosphere(t, 1.0);
  drawSceneBG(sc.scene, t, p);
  drawMetaphor(sc, t, p, bi);

  // Nhân vật bố trí gọn, không che biểu đồ trung tâm
  const hostScale = IS_VERT ? 0.96 : 0.98;
  const footY = IS_VERT ? H * 0.89 : H * 0.90;
  let hx = W * 0.5;
  if (sc.pose === 'quay_lung') {{
    hx = W * 0.5;
  }} else if (sc.pose === 'mo_cua') {{
    hx = IS_VERT ? W * 0.72 : W * 0.74;
  }} else if (sc.pose === 'hai_nguoi') {{
    hx = IS_VERT ? W * 0.24 : W * 0.28;
    const partnerAlpha = clamp(1 - easeInOut((p - 0.50) / 0.38), 0, 0.88);
    if (partnerAlpha > 0.04) {{
      const pStyle = DATA.host_style.startsWith('nu') ? 'nam_ao_choang' : 'nu_ao_choang';
      drawHost(IS_VERT ? W * 0.76 : W * 0.72, footY, hostScale, pStyle, 'dung', t, 0, partnerAlpha, true);
    }}
  }} else if (sc.pose === 'chi_tay' || sc.pose === 'suy_ngam') {{
    hx = IS_VERT ? W * 0.22 : W * 0.16;
  }} else {{
    hx = IS_VERT ? W * 0.22 : (scIdx % 2 === 0 ? W * 0.16 : W * 0.82);
  }}
  drawHost(hx, footY, hostScale, DATA.host_style, sc.pose, t, env, 1.0, false);

  drawTopBrand();
  if (beat) {{
    const ba = clamp(Math.min((t - beat.t0) / 0.22, (beat.t1 + 0.12 - t) / 0.18), 0, 1);
    drawSubtitle(beat.clean_text, ba);
  }}

  // Fade chuyển cảnh mượt đầu/cuối cảnh
  const fadeEdge = Math.min(clamp((t - sc.t0) / 0.32, 0, 1), clamp((sc.t1 - t) / 0.25, 0, 1));
  if (fadeEdge < 0.99) {{
    G.fillStyle = `rgba(0,0,0,${{(1 - fadeEdge) * 0.72}})`;
    G.fillRect(0, 0, W, H);
  }}
}}

window.ve = ve;
window.renderBatch = (a, n, fps) => {{
  const out = [];
  for (let i = a; i < n; i++) {{
    ve(i / fps);
    out.push(C.toDataURL('image/jpeg', 0.88));
  }}
  return out;
}};
window.renderFrame = (t) => {{
  ve(t);
  return C.toDataURL('image/png');
}};
ve(0);
</script>
</body>
</html>"""


def _render_video(job: Dict[str, Any], out: str) -> Dict[str, Any]:
    t0 = time.time()
    os.makedirs(out, exist_ok=True)
    work = tempfile.mkdtemp(prefix='tl_')

    khung = str(job.get('khung') or 'ngang').strip().lower()
    if khung not in ('ngang', 'doc'):
        khung = 'ngang'
    W, H = (1080, 1920) if khung == 'doc' else (1920, 1080)

    parsed = parse_philosophy_script(
        str(job.get('script') or ''),
        default_theme=str(job.get('accent_theme') or 'amber_cyan'),
        default_host=str(job.get('host_style') or 'nam_hoodie'),
    )
    meta = parsed['meta']
    scenes = parsed['scenes']

    accent_id = str(job.get('accent_theme') or meta['accent_theme']).strip()
    if accent_id not in ACCENT_THEMES:
        accent_id = 'amber_cyan'
    host_style = str(job.get('host_style') or meta['host_style']).strip()
    if host_style not in PHILOSOPHY_OUTFITS:
        host_style = 'nam_hoodie'
    show_brand = job.get('show_brand', True) is not False
    brand_text = str(job.get('brand') or 'GÓC SUY NGẪM').strip()[:42] if show_brand else ''
    music_key = str(job.get('nhac') or meta['music'] or 'tram_lang').strip()
    music_vol = float(job.get('nhac_vol', 42))
    voice = str(job.get('voice') or 'vina:Quang Sơn').strip()
    voice_style = str(job.get('voice_style') or 'midnight_essay').strip()
    custom_el = str(job.get('elevenlabs_voice_id') or '').strip()
    speed = float(job.get('toc_do') or 0.97)

    # Tạo danh sách câu thoại phẳng theo từng cảnh
    loi_items = []
    beat_meta = []
    for si, sc in enumerate(scenes):
        for li, line_txt in enumerate(sc['lines']):
            loi_items.append({
                'loi': line_txt,
                'ai': 'ke',
                'cam': GTN.infer_vietnamese_emotion(line_txt, idx=len(loi_items), total=max(2, len(scenes) * 2), default='calm'),
            })
            beat_meta.append((si, li, line_txt))

    import dung_phim as DP
    v_eng = 'elevenlabs' if voice.startswith('elevenlabs:') else ('vina' if voice.startswith('vina:') else ('edge' if voice.startswith('edge:') else 'vieneu'))
    log(f"Triết Lý Neon: {meta['title']} | {len(scenes)} cảnh | {len(loi_items)} câu | {voice} ({voice_style})")
    giong, _ = DP.doc_giong(
        loi_items, work,
        engine=v_eng, speed=speed, voice=voice,
        acting_style=voice_style, custom_elevenlabs_id=custom_el,
    )

    profile = GTN.get_voice_style_profile(voice_style)
    base_gap = float(profile.get('inter_line_gap_s', 0.36))
    beats: List[Dict[str, Any]] = []
    t_cur = 0.25
    cur_si = -1
    for (si, li, raw_txt), arr in zip(beat_meta, giong):
        if si != cur_si:
            if cur_si >= 0:
                t_cur += max(0.32, base_gap * 1.15)
            scenes[si]['t0'] = round(t_cur - (0.25 if si == 0 else 0.14), 3)
            cur_si = si
        dur = max(1.6, len(arr) / float(SR))
        beats.append({
            'si': si,
            't0': round(t_cur, 3),
            't1': round(t_cur + dur, 3),
            'clean_text': GTN.strip_vina_tags(raw_txt),
        })
        extra_pause = 0.48 if raw_txt.rstrip().endswith(('...', '…')) else base_gap
        t_cur += dur + extra_pause
        scenes[si]['t1'] = round(t_cur, 3)

    total_s = max(3.0, t_cur + 1.0)
    scenes[-1]['t1'] = round(total_s, 3)

    mix_wav, voice_env = _mix_audio(beats, giong, scenes, total_s, music_key, music_vol, work)
    html_doc = _build_html_doc(
        {
            'theme': ACCENT_THEMES[accent_id],
            'host_style': host_style,
            'show_brand': show_brand,
            'brand': brand_text,
            'scenes': scenes,
            'beats': beats,
            'env': voice_env,
        },
        W,
        H,
    )
    html_path = os.path.join(work, 'index.html')
    with open(html_path, 'w', encoding='utf-8') as fh:
        fh.write(html_doc)

    from playwright.sync_api import sync_playwright
    n_frames = int(math.ceil(total_s * FPS))
    req_frames = job.get('_frames')

    with sync_playwright() as p:
        args = ['--allow-file-access-from-files', '--force-color-profile=srgb']
        try:
            br = p.chromium.launch(args=args)
        except Exception:
            br = p.chromium.launch(args=args, channel='chrome')
        pg = br.new_page(viewport={'width': W, 'height': H})
        js_errs = []
        pg.on('pageerror', lambda e: js_errs.append(str(e)))
        pg.goto(Path(html_path).resolve().as_uri(), wait_until='domcontentloaded')

        if isinstance(req_frames, list) and req_frames:
            for fi in req_frames:
                t_sec = max(0.0, min(total_s - 0.05, float(fi) / FPS))
                uri = pg.evaluate('t => window.renderFrame(t)', t_sec)
                out_png = os.path.join(out, f'frame_{int(fi):04d}.png')
                with open(out_png, 'wb') as fh:
                    fh.write(base64.b64decode(uri.split(',', 1)[1]))
            br.close()
            if js_errs:
                raise RuntimeError('Lỗi vẽ JS: ' + js_errs[0])
            return {'ok': True, 'loai': 'triet_ly', 'frames': len(req_frames), 'seconds': round(total_s, 1)}

        # Ảnh bìa ở khoảng 12% video
        cover_uri = pg.evaluate('t => window.renderFrame(t)', min(total_s * 0.14, total_s - 0.2))
        with open(os.path.join(out, 'bia.jpg'), 'wb') as fh:
            # Convert PNG data URI -> jpg via ffmpeg or save directly
            tmp_png = os.path.join(work, 'cover.png')
            open(tmp_png, 'wb').write(base64.b64decode(cover_uri.split(',', 1)[1]))
            subprocess.run([FF, '-v', 'error', '-y', '-i', tmp_png, '-q:v', '3', os.path.join(out, 'bia.jpg')], check=True)

        vid_tmp = os.path.join(work, 'vid.mp4')
        ff_proc = subprocess.Popen(
            [
                FF, '-v', 'error', '-y',
                '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-',
                '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast',
                vid_tmp,
            ],
            stdin=subprocess.PIPE,
        )
        batch = 24
        for a in range(0, n_frames, batch):
            urls = pg.evaluate('([a, n, fps]) => window.renderBatch(a, n, fps)', [a, min(n_frames, a + batch), FPS])
            for u in urls:
                ff_proc.stdin.write(base64.b64decode(u.split(',', 1)[1]))
        ff_proc.stdin.close()
        rc = ff_proc.wait()
        br.close()
        if rc != 0 or js_errs:
            raise RuntimeError('Lỗi kết xuất video: ' + (js_errs[0] if js_errs else f'ffmpeg rc={rc}'))

    slug = re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', meta['title'].lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('_')[:48] or 'triet_ly'
    out_mp4_name = f'{slug}.mp4'
    aac = os.path.join(work, 'audio.m4a')
    subprocess.run([FF, '-v', 'error', '-y', '-i', mix_wav, '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', str(SR), '-c:a', 'aac', '-b:a', '160k', aac], check=True)
    subprocess.run([FF, '-v', 'error', '-y', '-i', vid_tmp, '-i', aac, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-shortest', '-movflags', '+faststart', os.path.join(out, out_mp4_name)], check=True)

    return {
        'ok': True,
        'loai': 'triet_ly',
        'title': meta['title'],
        'seconds': round(total_s, 1),
        'file': out_mp4_name,
        'khung': khung,
        'accent_theme': accent_id,
        'host_style': host_style,
        'phut_dung': round((time.time() - t0) / 60.0, 2),
        'script': job['script'],
    }


def main() -> int:
    if len(sys.argv) < 3:
        print('Usage: python engine/neon_philosophy.py job.json out/', file=sys.stderr)
        return 1
    job = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    try:
        info = _render_video(job, out)
    except Exception as exc:
        import traceback
        traceback.print_exc()
        info = {'ok': False, 'loai': 'triet_ly', 'error': str(exc)[:400]}
    with open(os.path.join(out, 'info.json'), 'w', encoding='utf-8') as fh:
        json.dump(info, fh, ensure_ascii=False)
    log(json.dumps({k: v for k, v in info.items() if k != 'script'}, ensure_ascii=False))
    return 0 if info.get('ok') else 1


if __name__ == '__main__':
    raise SystemExit(main())
