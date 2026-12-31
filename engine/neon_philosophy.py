# -*- coding: utf-8 -*-
"""Engine Triết Lý Neon Studio (`triet_ly`) — Motion Essay Wireframe Đêm Khuya (3.600+ bối cảnh & 24 ẩn dụ neon).

Quy mô thư viện (tải từ `engine/neon_philosophy_catalog.json`):
- 40 kiến trúc wireframe 1 điểm tụ gốc (28 họ hình học chuyên biệt)
- 15 biến thể không khí / ánh sáng / góc máy (depth, rain, stars, fog, reflect, grid, spot)
- 6 bảng màu neon (`amber_cyan`, `violet_ice`, `crimson_gold`, `emerald_mint`, `monochrome_gold`, `cobalt_rose`)
=> 40 × 15 × 6 = 3.600 bối cảnh wireframe duy nhất!
- 24 đồ họa ẩn dụ neon chuyển động đồng bộ theo tiến trình cảnh & nhịp câu.
- Giọng mặc định: `vina:clone:triet_ly_dem_khuya.wav` (nếu đã tách) + hồ sơ `midnight_essay`.
- Nhạc mặc định: `triet_ly_dem_khuya` (nếu đã tách), fallback `tram_lang`.

Chạy: python engine/neon_philosophy.py job.json out/
"""
from __future__ import annotations

import base64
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
import wave

SR = 44100
FPS = 24
DEFAULT_VOICE_CLONE_FILE = 'triet_ly_dem_khuya.wav'
DEFAULT_PHILOSOPHY_VOICE = (
    f'vina:clone:{DEFAULT_VOICE_CLONE_FILE}'
    if os.path.isfile(os.path.join(HERE, 'assets', 'giong', DEFAULT_VOICE_CLONE_FILE))
    else 'vina:Đức Trí'
)
DEFAULT_MUSIC_KEY = 'triet_ly_dem_khuya'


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


def _load_catalog() -> Dict[str, Any]:
    cat_path = os.path.join(HERE, 'neon_philosophy_catalog.json')
    if os.path.isfile(cat_path):
        with open(cat_path, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    return {'base_scenes': [], 'variants': [], 'accents': [], 'metaphors': [], 'domains': [], 'total_scenes': 0}


CATALOG = _load_catalog()
BASE_SCENES_LIST: List[Dict[str, Any]] = list(CATALOG.get('base_scenes') or [])
VARIANTS_LIST: List[Dict[str, Any]] = list(CATALOG.get('variants') or [])
ACCENTS_LIST: List[Dict[str, Any]] = list(CATALOG.get('accents') or [])
METAPHORS_LIST: List[Dict[str, Any]] = list(CATALOG.get('metaphors') or [])

BASE_SCENE_MAP: Dict[str, Dict[str, Any]] = {b['id']: b for b in BASE_SCENES_LIST}
VARIANT_MAP: Dict[str, Dict[str, Any]] = {v['id']: v for v in VARIANTS_LIST}
ACCENT_THEMES: Dict[str, Dict[str, str]] = {a['id']: a for a in ACCENTS_LIST}
PHILOSOPHY_SCENES: Dict[str, str] = {b['id']: b['label'] for b in BASE_SCENES_LIST}
PHILOSOPHY_METAPHORS: Dict[str, str] = {m['id']: m['label'] for m in METAPHORS_LIST}
PHILOSOPHY_POSES = {'dung', 'suy_ngam', 'chi_tay', 'mo_cua', 'quay_lung', 'hai_nguoi'}
PHILOSOPHY_OUTFITS = {'nam_hoodie', 'nam_ao_choang', 'nu_ao_choang', 'nu_len'}
TOTAL_EXPANDED_SCENES = int(CATALOG.get('total_scenes') or len(BASE_SCENES_LIST) * max(1, len(VARIANTS_LIST)) * max(1, len(ACCENTS_LIST)))

_DEFAULT_VARIANT = VARIANTS_LIST[0] if VARIANTS_LIST else {
    'id': 'tinh_lang', 'label': 'Tĩnh lặng', 'depth': 1.0, 'rain': 0.0, 'stars': 0.45,
    'fog': 0.15, 'reflect': 0.0, 'grid': 1.0, 'spot': 0.35,
}
_DEFAULT_SCENE_ORDER = [b['id'] for b in BASE_SCENES_LIST] or ['hanh_lang_vo_tan']
_DEFAULT_METAPHOR_ORDER = [m['id'] for m in METAPHORS_LIST] or ['con_lac']


def _norm_key(s: str) -> str:
    x = unicodedata.normalize('NFD', str(s or '').strip().lower().replace('đ', 'd'))
    x = ''.join(ch for ch in x if unicodedata.category(ch) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9_ ]+', ' ', x)).strip()


def resolve_scene_spec(raw: str, fallback_idx: int = 0) -> Dict[str, Any]:
    """Phân giải bất kỳ ID nào trong 3.600 bối cảnh (`<base>__<variant>__<accent>`, `<base>__<variant>`, `<base>`, hoặc từ khóa tiếng Việt)."""
    s = str(raw or '').strip()
    parts = [p.strip().lower() for p in s.split('__') if p.strip()]
    base_raw = parts[0] if parts else ''
    var_raw = parts[1] if len(parts) >= 2 else ''
    acc_raw = parts[2] if len(parts) >= 3 else ''

    base_obj = BASE_SCENE_MAP.get(base_raw)
    if base_obj is None:
        nk = _norm_key(base_raw)
        if nk.replace(' ', '_') in BASE_SCENE_MAP:
            base_obj = BASE_SCENE_MAP[nk.replace(' ', '_')]
        else:
            for b in BASE_SCENES_LIST:
                kws = [_norm_key(b['label'])] + [_norm_key(k) for k in b.get('keywords', [])]
                if any(k and (k in nk or nk in k) for k in kws if nk):
                    base_obj = b
                    break
    if base_obj is None:
        base_obj = BASE_SCENES_LIST[fallback_idx % len(BASE_SCENES_LIST)]

    var_obj = VARIANT_MAP.get(var_raw)
    if var_obj is None:
        # Gán tự động biến thể không khí đa dạng nếu người dùng chỉ ghi tên gốc
        var_obj = VARIANTS_LIST[fallback_idx % len(VARIANTS_LIST)] if VARIANTS_LIST else _DEFAULT_VARIANT

    acc_override = acc_raw if acc_raw in ACCENT_THEMES else ''
    return {
        'id': f"{base_obj['id']}__{var_obj['id']}" + (f"__{acc_override}" if acc_override else ''),
        'base': base_obj['id'],
        'arch': base_obj['arch'],
        'variant': var_obj['id'],
        'accent_override': acc_override,
        'depth': float(var_obj.get('depth', 1.0)),
        'rain': float(var_obj.get('rain', 0.0)),
        'stars': float(var_obj.get('stars', 0.45)),
        'fog': float(var_obj.get('fog', 0.15)),
        'reflect': float(var_obj.get('reflect', 0.0)),
        'grid': float(var_obj.get('grid', 1.0)),
        'spot': float(var_obj.get('spot', 0.35)),
    }


def resolve_scene_id(raw: str, fallback_idx: int = 0) -> str:
    return resolve_scene_spec(raw, fallback_idx)['id']


def resolve_metaphor_id(raw: str, fallback_idx: int = 0) -> str:
    k = str(raw or '').strip().lower()
    if k in PHILOSOPHY_METAPHORS:
        return k
    nk = _norm_key(raw)
    if nk.replace(' ', '_') in PHILOSOPHY_METAPHORS:
        return nk.replace(' ', '_')
    for m in METAPHORS_LIST:
        ml = _norm_key(m['label'])
        if nk and (nk in ml or ml in nk or m['id'].replace('_', ' ') in nk):
            return m['id']
    return _DEFAULT_METAPHOR_ORDER[fallback_idx % len(_DEFAULT_METAPHOR_ORDER)]


def _split_into_clean_beats(line_txt: str) -> List[str]:
    """Tách đoạn văn dài nhiều câu (>= 23 từ) thành từng beat 1 câu gọn (8–22 từ) để tránh trôi tông/nhịp TTS."""
    s = str(line_txt or '').strip()
    if not s:
        return []
    plain = re.sub(r'\[[^\]\n]{1,48}\]', '', s).strip()
    if len(plain.split()) <= 22:
        return [s]
    parts = [p.strip() for p in re.split(r'(?<=[.!?…])\s+', s) if p.strip()]
    if len(parts) <= 1:
        return [s]
    merged: List[str] = []
    for p in parts:
        p_words = len(re.sub(r'\[[^\]\n]{1,48}\]', '', p).split())
        if merged and p_words < 5:
            merged[-1] = f'{merged[-1]} {p}'
        else:
            merged.append(p)
    # Gộp mảnh đầu nếu quá ngắn (< 5 từ)
    if len(merged) >= 2 and len(re.sub(r'\[[^\]\n]{1,48}\]', '', merged[0]).split()) < 5:
        merged[1] = f'{merged[0]} {merged[1]}'
        merged.pop(0)
    return merged


def parse_philosophy_script(script: str, default_theme: str = 'amber_cyan', default_host: str = 'nam_hoodie') -> Dict[str, Any]:
    """Phân tích kịch bản Triết Lý Neon thành metadata + danh sách cảnh và nhịp thoại (chống lặp liền kề)."""
    default_mus = DEFAULT_MUSIC_KEY if os.path.isfile(os.path.join(HERE, 'assets', 'nhac', f'{DEFAULT_MUSIC_KEY}.m4a')) else 'tram_lang'
    meta: Dict[str, Any] = {
        'title': 'Góc Suy Ngẫm Đêm Khuya',
        'music': default_mus,
        'host_style': default_host if default_host in PHILOSOPHY_OUTFITS else 'nam_hoodie',
        'accent_theme': default_theme if default_theme in ACCENT_THEMES else 'amber_cyan',
    }
    scenes: List[Dict[str, Any]] = []
    cur: Dict[str, Any] | None = None
    used_bases: List[str] = []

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
            spec = resolve_scene_spec(parts[0] if parts else '', fallback_idx=sc_idx)
            # Đảm bảo không trùng bối cảnh gốc liền kề
            if used_bases and spec['base'] == used_bases[-1]:
                alts = [k for k in _DEFAULT_SCENE_ORDER if k != used_bases[-1]]
                alt_base = alts[sc_idx % len(alts)]
                spec = resolve_scene_spec(f"{alt_base}__{spec['variant']}" + (f"__{spec['accent_override']}" if spec['accent_override'] else ''), fallback_idx=sc_idx)
            used_bases.append(spec['base'])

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
                elif met_id in ('ban_co', 'cau_noi'):
                    opts['pose'] = 'hai_nguoi'
                elif met_id in ('so_sanh', 'dien_thoai_dem', 'tin_nhan_chua_gui'):
                    opts['pose'] = 'chi_tay'
                elif spec['arch'] == 'empty_room':
                    opts['pose'] = 'mo_cua'
                elif sc_idx % 3 == 1:
                    opts['pose'] = 'suy_ngam'
                else:
                    opts['pose'] = 'dung'

            cur = {
                'scene': spec['id'],
                'base': spec['base'],
                'arch': spec['arch'],
                'variant': spec['variant'],
                'accent_override': spec['accent_override'],
                'params': {
                    'depth': spec['depth'],
                    'rain': spec['rain'],
                    'stars': spec['stars'],
                    'fog': spec['fog'],
                    'reflect': spec['reflect'],
                    'grid': spec['grid'],
                    'spot': spec['spot'],
                },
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
            spec = resolve_scene_spec('hanh_lang_vo_tan', fallback_idx=0)
            used_bases.append(spec['base'])
            cur = {
                'scene': spec['id'],
                'base': spec['base'],
                'arch': spec['arch'],
                'variant': spec['variant'],
                'accent_override': '',
                'params': {'depth': 1.0, 'rain': 0.0, 'stars': 0.45, 'fog': 0.15, 'reflect': 0.0, 'grid': 1.0, 'spot': 0.35},
                'metaphor': 'con_lac',
                'left': '', 'right': '', 'labels': [], 'time': '0:00', 'pose': 'dung',
                'lines': [],
            }
        cur['lines'].append(line)

    _flush()
    if not scenes:
        spec = resolve_scene_spec('hanh_lang_vo_tan', fallback_idx=0)
        scenes.append({
            'scene': spec['id'],
            'base': spec['base'],
            'arch': spec['arch'],
            'variant': spec['variant'],
            'accent_override': '',
            'params': {'depth': 1.0, 'rain': 0.0, 'stars': 0.45, 'fog': 0.15, 'reflect': 0.0, 'grid': 1.0, 'spot': 0.35},
            'metaphor': 'con_lac',
            'left': 'giữ lại', 'right': 'buông tay', 'labels': ['lưng chừng'], 'time': '0:00', 'pose': 'dung',
            'lines': [meta['title']],
        })
    return {'meta': meta, 'scenes': scenes}


def _write_stereo_pcm16_wav(path: str, y_lr: np.ndarray, sr: int = SR) -> None:
    arr = np.asarray(y_lr, dtype=np.float32)
    if arr.ndim == 1:
        arr = np.stack([arr, arr], axis=1)
    pk = float(np.max(np.abs(arr))) if arr.size else 0.0
    if pk > 0.95:
        arr = arr * (0.92 / pk)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    pcm16 = (np.clip(arr, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(int(sr))
        wf.writeframes(pcm16.tobytes())


def _mix_audio(
    beats: List[Dict[str, Any]],
    wavs: List[np.ndarray],
    scenes: List[Dict[str, Any]],
    total_s: float,
    music_key: str,
    music_vol: float,
    work: str,
    continuous_pcm: np.ndarray | None = None,
    pad_start_s: float = 0.20,
) -> Tuple[str, List[float]]:
    n_tot = int(math.ceil(total_s * SR)) + SR
    vo = np.zeros(n_tot, dtype=np.float32)

    if continuous_pcm is not None and len(continuous_pcm) > 0:
        i0 = max(0, int(pad_start_s * SR))
        m = min(len(continuous_pcm), n_tot - i0)
        if m > 0:
            vo[i0 : i0 + m] += continuous_pcm[:m]
    else:
        for b, arr in zip(beats, wavs):
            i0 = max(0, int(b['t0'] * SR))
            m = min(len(arr), n_tot - i0)
            if m > 0:
                vo[i0 : i0 + m] += arr[:m]

    # Không chèn bất kỳ âm thanh chuyển cảnh (SFX) nào để giữ mạch cảm xúc sâu lắng thuần khiết.
    step = SR // 100
    n_env = n_tot // step
    act = np.zeros(n_env, dtype=np.float32)
    if n_env > 0:
        frames = vo[: n_env * step].reshape(n_env, step)
        rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
        act = np.convolve((rms > 0.012).astype(np.float32), np.ones(45, dtype=np.float32) / 45.0, mode='same')
    t_axis = np.arange(n_tot, dtype=np.float32) / float(SR)
    noi = np.clip(np.interp(t_axis, np.arange(n_env, dtype=np.float32) * 0.01, act) * 1.45, 0.0, 1.0)

    mu = np.zeros((n_tot, 2), dtype=np.float32)
    m_file = next(
        (os.path.join(GOC, 'engine', 'assets', 'nhac', music_key + ext)
         for ext in ('.m4a', '.mp3', '.wav')
         if os.path.isfile(os.path.join(GOC, 'engine', 'assets', 'nhac', music_key + ext))),
        None,
    )
    if m_file and music_key != 'tat' and music_vol > 0:
        raw = subprocess.run(
            [FF, '-v', 'error', '-i', m_file, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'],
            capture_output=True,
            check=True,
        ).stdout
        m_arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
        if m_arr.shape[0] > 100:
            m_rms = float(np.sqrt(np.mean(m_arr * m_arr) + 1e-12))
            gain = 0.16 * (10.0 ** ((-13.0 + (float(music_vol) - 50.0) * 0.24) / 20.0))
            m_norm = (m_arr / m_rms) * gain
            reps = (n_tot // m_norm.shape[0]) + 1
            duck = (1.0 - 0.78 * noi)[:, None]
            mu = np.tile(m_norm, (reps, 1))[:n_tot] * duck
            fi = min(int(1.2 * SR), n_tot // 4)
            mu[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]

    n_out = int(total_s * SR)
    vo_c = (vo[:n_out] * 1.04)[:, None]
    y = (np.concatenate([vo_c, vo_c], axis=1) + mu[:n_out]).astype(np.float32)
    fo = min(int(1.4 * SR), y.shape[0] // 4)
    if fo > 4:
        y[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    ay = np.abs(y)
    thr = 0.86
    knee = 0.10
    y = np.where(ay <= thr, y, np.sign(y) * (thr + knee * np.tanh((ay - thr) / knee)))
    pk = float(np.max(np.abs(y))) if y.size else 0.0
    if pk > 0.92:
        y = y * (0.92 / pk)
    out_wav = os.path.join(work, 'tl_mix.wav')
    _write_stereo_pcm16_wav(out_wav, y, SR)

    hop = max(1, SR // 60)
    k_hop = max(1, len(vo[:n_out]) // hop)
    e = np.sqrt(np.mean(vo[: k_hop * hop].reshape(k_hop, hop) ** 2, axis=1))
    env = [round(float(z), 2) for z in np.clip(e / 0.20, 0.0, 1.15)]
    return out_wav, env


def _build_html_doc(data: Dict[str, Any], w: int, h: int) -> str:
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
const THEMES = DATA.themes;
let T = DATA.theme;
const SCENES = DATA.scenes;
const BEATS = DATA.beats;
const ENV = DATA.env || [];

function clamp(v, a, b) {{ return Math.max(a, Math.min(b, v)); }}
function lerp(a, b, t) {{ return a + (b - a) * t; }}
function easeOut(t) {{ t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }}
function easeInOut(t) {{ t = clamp(t, 0, 1); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3)/2; }}
function getEnv(sec) {{ const idx = Math.floor(sec * 60); return (idx >= 0 && idx < ENV.length) ? ENV[idx] : 0; }}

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

function drawPill(text, cx, cy, col, bg, size, maxW) {{
  const limitW = maxW || W * 0.86;
  let sz = Math.max(15, size || 22);
  G.save();
  G.font = `700 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  let px = sz * 0.72, tw = G.measureText(text).width;
  while (tw + px * 2 > limitW && sz > 15) {{
    sz -= 1;
    px = sz * 0.66;
    G.font = `700 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
    tw = G.measureText(text).width;
  }}
  const ph = sz * 1.65, pw = Math.min(limitW, tw + px * 2);
  const drawX = clamp(cx, pw / 2 + 24, W - pw / 2 - 24);
  drawRoundRect(drawX - pw / 2, cy - ph / 2, pw, ph, ph / 2);
  G.fillStyle = bg || 'rgba(10,12,20,0.88)';
  G.fill();
  G.lineWidth = Math.max(1.5, sz * 0.08);
  G.strokeStyle = col;
  G.shadowColor = col;
  G.shadowBlur = 10;
  G.stroke();
  G.shadowBlur = 0;
  G.fillStyle = col;
  G.textAlign = 'center';
  G.textBaseline = 'middle';
  G.fillText(text, drawX, cy + 1, Math.max(40, pw - px * 1.2));
  G.restore();
}}

function drawGlowText(text, x, y, size, col, align='center', italic=false, weight=700, maxW=null) {{
  const safeLimit = maxW || (align === 'center' ? W * 0.88 : (align === 'right' ? Math.max(80, x - 28) : Math.max(80, W - x - 28)));
  let sz = Math.max(15, size || 24);
  G.save();
  G.font = `${{italic ? 'italic ' : ''}}${{weight}} ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  while (G.measureText(text).width > safeLimit && sz > 15) {{
    sz -= 1;
    G.font = `${{italic ? 'italic ' : ''}}${{weight}} ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  }}
  let drawX = x;
  const estW = Math.min(G.measureText(text).width, safeLimit);
  if (align === 'center') drawX = clamp(x, estW / 2 + 28, W - estW / 2 - 28);
  else if (align === 'left') drawX = clamp(x, 28, Math.max(28, W - estW - 28));
  else if (align === 'right') drawX = clamp(x, Math.min(W - 28, estW + 28), W - 28);
  G.textAlign = align;
  G.textBaseline = 'middle';
  G.shadowColor = col;
  G.shadowBlur = 12;
  G.fillStyle = col;
  G.fillText(text, drawX, y, safeLimit);
  G.shadowBlur = 0;
  G.fillText(text, drawX, y, safeLimit);
  G.restore();
}}

function drawAtmosphere(t, P) {{
  const rg = G.createRadialGradient(W * 0.5, H * 0.48, Math.min(W, H) * 0.06, W * 0.5, H * 0.5, Math.max(W, H) * 0.72);
  rg.addColorStop(0, T.glow);
  rg.addColorStop(0.55, 'rgba(0,0,0,0)');
  rg.addColorStop(1, 'rgba(0,0,0,0.72)');
  G.fillStyle = T.bg;
  G.fillRect(0, 0, W, H);
  G.save();
  G.globalAlpha = clamp(0.18 + P.spot * 0.30, 0.12, 0.52);
  G.fillStyle = rg;
  G.fillRect(0, 0, W, H);
  G.restore();

  // Sương mù đáy khung hình nếu fog > 0.2
  if (P.fog > 0.18) {{
    const fg = G.createLinearGradient(0, H * 0.48, 0, H);
    fg.addColorStop(0, 'rgba(0,0,0,0)');
    fg.addColorStop(1, T.glow);
    G.save();
    G.globalAlpha = clamp(P.fog * 0.22, 0, 0.22);
    G.fillStyle = fg;
    G.fillRect(0, H * 0.48, W, H * 0.52);
    G.restore();
  }}

  // Bụi sao điều biến theo biến thể `stars`
  const nStars = Math.round(18 + P.stars * 52);
  G.save();
  for (let i = 0; i < nStars; i++) {{
    const px = ((i * 197.3 + t * (3.5 + (i % 5) * 1.9)) % (W + 40)) - 20;
    const py = ((i * 131.7 + Math.sin(t * 0.5 + i) * 18) % H + H) % H;
    const r = 0.9 + (i % 3) * 0.65;
    G.globalAlpha = (0.10 + 0.16 * (0.5 + 0.5 * Math.sin(t * 1.4 + i * 2.1))) * clamp(P.stars + 0.3, 0.3, 1.0);
    G.fillStyle = (i % 4 === 0) ? T.primary : '#e2e8f0';
    G.beginPath(); G.arc(px, py, r, 0, Math.PI * 2); G.fill();
  }}
  G.restore();

  // Mưa đêm chéo nếu rain > 0.1
  if (P.rain > 0.1) {{
    const nDrops = Math.round(P.rain * 55);
    G.save();
    G.strokeStyle = 'rgba(186,230,253,0.34)';
    G.lineWidth = 1.1;
    for (let i = 0; i < nDrops; i++) {{
      const rx = ((i * 93.7 + t * 80) % (W + 60)) - 30;
      const ry = ((i * 57.3 + t * 420) % (H + 60)) - 30;
      G.beginPath(); G.moveTo(rx, ry); G.lineTo(rx - 8, ry + 24); G.stroke();
    }}
    G.restore();
  }}
}}

function drawPerspectiveRoom(cx, cy, bw, bh, alpha, gridMul=1.0) {{
  G.save();
  G.globalAlpha = alpha;
  G.strokeStyle = T.wire;
  G.lineWidth = Math.max(1.2, W / 1080);
  const bx = cx - bw / 2, by = cy - bh / 2;
  G.strokeRect(bx, by, bw, bh);
  [[bx, by, 0, 0], [bx + bw, by, W, 0], [bx, by + bh, 0, H], [bx + bw, by + bh, W, H]].forEach(([x1, y1, x2, y2]) => {{
    G.beginPath(); G.moveTo(x1, y1); G.lineTo(x2, y2); G.stroke();
  }});
  const lines = Math.max(4, Math.round(6 * gridMul));
  G.strokeStyle = T.wire_dim;
  for (let i = 1; i < lines; i++) {{
    const u = i / lines;
    const y = lerp(by + bh, H, u * u);
    const xl = lerp(bx, 0, (y - (by + bh)) / Math.max(1, H - (by + bh)));
    const xr = lerp(bx + bw, W, (y - (by + bh)) / Math.max(1, H - (by + bh)));
    G.beginPath(); G.moveTo(xl, y); G.lineTo(xr, y); G.stroke();
  }}
  G.restore();
}}

// ----------------- 28 HỌ KIẾN TRÚC WIREFRAME (40 BỐI CẢNH × 15 KHÔNG KHÍ × 6 MÀU = 3.600) -----------------
function drawSceneBG(sc, t, p) {{
  const arch = sc.arch || 'corridor';
  const P = sc.params || {{ depth: 1.0, rain: 0, stars: 0.45, fog: 0.15, reflect: 0, grid: 1.0, spot: 0.35 }};
  const vx = W * 0.5, vy = IS_VERT ? H * 0.45 : H * 0.46;
  const bw = IS_VERT ? W * 0.62 / P.depth : W * 0.54 / P.depth;
  const bh = IS_VERT ? H * 0.36 / P.depth : H * 0.44 / P.depth;
  const bx = vx - bw / 2, by = vy - bh / 2;

  G.save();
  G.lineWidth = Math.max(1.2, W / 1040);

  if (arch === 'corridor' || arch === 'mirror_hall' || arch === 'metro_tunnel') {{
    const layers = arch === 'metro_tunnel' ? 9 : 7;
    const drift = (t * (arch === 'metro_tunnel' ? 0.42 : 0.22)) % 1;
    for (let i = 0; i < layers; i++) {{
      const k = (i + drift) / layers;
      const s = Math.pow(k, 1.55);
      const rw = lerp(W * 0.14 / P.depth, W * 1.15, s);
      const rh = lerp(H * 0.12 / P.depth, H * 1.05, s);
      G.strokeStyle = (arch === 'mirror_hall' && i % 2 === 0) ? T.secondary : T.wire;
      G.globalAlpha = lerp(0.12, 0.56, s);
      if (arch === 'metro_tunnel') {{
        G.beginPath(); G.ellipse(vx, vy, rw * 0.52, rh * 0.54, 0, Math.PI * 0.85, Math.PI * 2.15); G.stroke();
      }} else {{
        G.strokeRect(vx - rw / 2, vy - rh / 2, rw, rh);
      }}
    }}
    G.globalAlpha = 0.28; G.strokeStyle = T.wire_dim;
    [[0,0],[W,0],[0,H],[W,H]].forEach(([x,y]) => {{ G.beginPath(); G.moveTo(vx, vy); G.lineTo(x, y); G.stroke(); }});
  }} else if (arch === 'empty_room') {{
    drawPerspectiveRoom(vx, vy, bw, bh, 0.9, P.grid);
    const wx = bx + bw * 0.12, wy = by + bh * 0.10, ww = bw * 0.18, wh = bh * 0.26;
    G.strokeStyle = T.wire; G.strokeRect(wx, wy, ww, wh);
    G.beginPath(); G.moveTo(wx + ww/2, wy); G.lineTo(wx + ww/2, wy + wh); G.moveTo(wx, wy + wh/2); G.lineTo(wx + ww, wy + wh/2); G.stroke();
    const dx = bx + bw + (W - (bx + bw)) * 0.22;
    const dw = (W - (bx + bw)) * 0.58;
    const dy = by + bh * 0.08, dh = bh * 1.12;
    G.strokeStyle = 'rgba(248,250,252,0.74)'; G.lineWidth = 2.2; G.strokeRect(dx, dy, dw, dh);
    const open = 0.12 + 0.18 * easeInOut(p);
    G.fillStyle = T.glow; G.globalAlpha = 0.22; G.fillRect(dx, dy, dw * (1 - open), dh); G.globalAlpha = 1;
    G.fillStyle = T.primary; G.fillRect(dx + dw * 0.12, dy + dh * 0.52, 16, 4);
  }} else if (arch === 'midnight_lounge' || arch === 'cafe_night') {{
    drawPerspectiveRoom(vx, vy, bw, bh, 0.85, P.grid);
    [0.34, 0.66].forEach(u => {{
      const lx = bx + bw * u;
      G.strokeStyle = T.wire; G.beginPath(); G.moveTo(lx, 0); G.lineTo(lx, by + bh * 0.14); G.stroke();
      const rg = G.createRadialGradient(lx, by + bh * 0.16, 4, lx, by + bh * 0.18, bw * 0.18);
      rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
      G.fillStyle = rg; G.beginPath(); G.arc(lx, by + bh * 0.18, bw * 0.18, 0, Math.PI*2); G.fill();
      G.strokeStyle = T.primary; G.beginPath(); G.arc(lx, by + bh * 0.15, 14, Math.PI, 0); G.stroke();
    }});
    const sx = bx * 0.14, sy = by * 0.9, sw = Math.max(40, bx * 0.62), sh = bh * 0.86;
    G.strokeStyle = T.secondary; G.lineWidth = 2; G.shadowColor = T.secondary; G.shadowBlur = 12;
    G.strokeRect(sx, sy, sw, sh); G.shadowBlur = 0;
    G.beginPath(); G.moveTo(sx + sw * 0.5, sy); G.lineTo(sx + sw * 0.5, sy + sh); G.stroke();
    if (arch === 'cafe_night') {{
      G.strokeStyle = 'rgba(248,250,252,0.52)';
      G.beginPath(); G.ellipse(vx, by + bh + 60, bw * 0.22, 16, 0, 0, Math.PI * 2); G.stroke();
    }}
  }} else if (arch === 'bus_stop' || arch === 'street_corner' || arch === 'park_lamps') {{
    const horizon = IS_VERT ? H * 0.60 : H * 0.62;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    for (let i = 0; i < 11; i++) {{
      const rx = (i / 11) * W + 12, rw = W * 0.056, rh = H * (0.09 + ((i * 37) % 12) * 0.015);
      G.strokeStyle = T.wire_dim; G.strokeRect(rx, horizon - rh, rw, rh);
    }}
    if (arch === 'park_lamps') {{
      [0.24, 0.76].forEach(u => {{
        const lx = W * u;
        G.strokeStyle = 'rgba(248,250,252,0.65)'; G.lineWidth = 2;
        G.beginPath(); G.moveTo(lx, horizon + 44); G.lineTo(lx, horizon - H * 0.26); G.stroke();
        const lg = G.createRadialGradient(lx, horizon - H * 0.26, 4, lx, horizon - H * 0.26, 90);
        lg.addColorStop(0, T.glow); lg.addColorStop(1, 'rgba(0,0,0,0)');
        G.fillStyle = lg; G.beginPath(); G.arc(lx, horizon - H * 0.26, 90, 0, Math.PI * 2); G.fill();
      }});
    }} else {{
      const shw = IS_VERT ? W * 0.78 : W * 0.48, shh = IS_VERT ? H * 0.24 : H * 0.36;
      const shx = vx - shw / 2, shy = horizon - shh * 0.72;
      G.strokeStyle = 'rgba(248,250,252,0.68)'; G.lineWidth = 2.0;
      G.beginPath(); G.moveTo(shx - 20, shy); G.lineTo(shx + shw + 20, shy); G.stroke();
      G.beginPath(); G.moveTo(shx, shy); G.lineTo(shx, horizon + 40); G.moveTo(shx + shw, shy); G.lineTo(shx + shw, horizon + 40); G.stroke();
      G.strokeRect(shx + shw * 0.16, horizon - 20, shw * 0.68, 20);
      [0.2, 0.5, 0.8].forEach(u => {{
        G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 10;
        G.beginPath(); G.arc(shx + shw * u, shy + 10, 3.5, 0, Math.PI * 2); G.fill();
      }});
      G.shadowBlur = 0;
    }}
  }} else if (arch === 'rooftop' || arch === 'balcony_city' || arch === 'bridge_overpass') {{
    const horizon = IS_VERT ? H * 0.58 : H * 0.60;
    for (let i = 0; i <= 14; i++) {{
      G.strokeStyle = T.wire_dim;
      G.beginPath(); G.moveTo(vx, horizon - H * 0.16); G.lineTo((i / 14) * W, H); G.stroke();
    }}
    for (let i = 0; i < 16; i++) {{
      const bx2 = i * (W / 16) + 8, bw2 = W / 18, bh2 = H * (0.08 + ((i * 53) % 13) * 0.017);
      G.strokeStyle = T.wire; G.strokeRect(bx2, horizon - bh2, bw2, bh2);
    }}
    if (arch === 'bridge_overpass') {{
      G.strokeStyle = T.primary; G.lineWidth = 2;
      G.beginPath(); G.moveTo(0, horizon - H * 0.18); G.quadraticCurveTo(vx, horizon + H * 0.06, W, horizon - H * 0.18); G.stroke();
      for (let i = 1; i < 14; i++) {{
        const x = (i / 14) * W;
        G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(x, horizon - H * 0.12); G.lineTo(x, horizon + 44); G.stroke();
      }}
    }}
    G.strokeStyle = 'rgba(248,250,252,0.52)'; G.lineWidth = 2;
    G.beginPath(); G.moveTo(0, horizon + 46); G.lineTo(W, horizon + 46); G.stroke();
  }} else if (arch === 'spiral_stairs') {{
    for (let i = 0; i < 16; i++) {{
      const u = i / 16, ang = u * Math.PI * 2.4 + t * 0.28;
      const r = lerp(Math.min(W, H) * 0.08, Math.min(W, H) * 0.42, u);
      const sx = vx + Math.cos(ang) * r, sy = vy + Math.sin(ang) * r * 0.62 - (u - 0.5) * H * 0.32;
      G.strokeStyle = i % 3 === 0 ? T.primary : T.wire; G.globalAlpha = 0.28 + 0.52 * u;
      G.strokeRect(sx - 24 * (0.5 + u), sy - 8, 48 * (0.5 + u), 14);
    }}
    G.globalAlpha = 1;
  }} else if (arch === 'library' || arch === 'hospital_corridor' || arch === 'underground_garage') {{
    drawPerspectiveRoom(vx, vy, bw * 0.9, bh, 0.78, P.grid);
    for (const side of [-1, 1]) {{
      for (let r = 0; r < 5; r++) {{
        const y1 = by + bh * (0.14 + r * 0.18), y2 = lerp(0, H, 0.14 + r * 0.18);
        G.strokeStyle = (arch === 'hospital_corridor' && r === 0) ? T.secondary : T.wire_dim;
        G.beginPath(); G.moveTo(side < 0 ? bx : bx + bw * 0.9, y1); G.lineTo(side < 0 ? 0 : W, y2); G.stroke();
      }}
    }}
  }} else if (arch === 'train_station' || arch === 'star_road' || arch === 'pier_fog' || arch === 'night_beach') {{
    const horizon = IS_VERT ? H * 0.54 : H * 0.54;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    if (arch === 'night_beach') {{
      for (let r = 0; r < 8; r++) {{
        const u = (r + (t * 0.3) % 1) / 8;
        const y = lerp(horizon, H, u * u);
        G.strokeStyle = r % 2 === 0 ? T.secondary : T.wire_dim;
        G.beginPath();
        for (let x = 0; x <= W; x += 36) {{
          const yy = y + Math.sin(x * 0.015 + t * 2 + r) * 5;
          if (x === 0) G.moveTo(x, yy); else G.lineTo(x, yy);
        }}
        G.stroke();
      }}
    }} else {{
      G.strokeStyle = arch === 'star_road' ? T.primary : T.wire; G.lineWidth = 2;
      G.beginPath(); G.moveTo(vx - 14, horizon); G.lineTo(vx - W * 0.32, H); G.moveTo(vx + 14, horizon); G.lineTo(vx + W * 0.32, H); G.stroke();
      for (let i = 0; i < 9; i++) {{
        const u = (i + (t * 0.55) % 1) / 9, y = lerp(horizon, H, u * u);
        G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(vx - lerp(18, W * 0.45, u * u), y); G.lineTo(vx + lerp(18, W * 0.45, u * u), y); G.stroke();
      }}
    }}
  }} else if (arch === 'rain_window' || arch === 'bamboo_wind' || arch === 'starlit_hill') {{
    if (arch === 'bamboo_wind') {{
      for (let i = 0; i < 12; i++) {{
        const bx2 = (i / 11) * W;
        const sway = Math.sin(t * 1.4 + i) * 14;
        G.strokeStyle = i % 3 === 0 ? T.primary : T.wire;
        G.beginPath(); G.moveTo(bx2, H); G.quadraticCurveTo(bx2 + sway, H * 0.5, bx2 + sway * 1.6, 0); G.stroke();
      }}
    }} else if (arch === 'starlit_hill') {{
      G.strokeStyle = T.primary; G.lineWidth = 2.2;
      G.beginPath(); G.moveTo(0, H * 0.72); G.quadraticCurveTo(vx, H * 0.48, W, H * 0.76); G.stroke();
      G.strokeStyle = T.wire_dim;
      G.beginPath(); G.arc(W * 0.78, H * 0.24, 34, 0, Math.PI * 2); G.stroke();
    }} else {{
      const wx = vx - bw * 0.46, wy = vy - bh * 0.46, ww = bw * 0.92, wh = bh * 0.92;
      G.strokeStyle = T.secondary; G.lineWidth = 2; G.shadowColor = T.secondary; G.shadowBlur = 10;
      G.strokeRect(wx, wy, ww, wh); G.shadowBlur = 0;
      G.beginPath(); G.moveTo(wx + ww * 0.5, wy); G.lineTo(wx + ww * 0.5, wy + wh); G.moveTo(wx, wy + wh * 0.55); G.lineTo(wx + ww, wy + wh * 0.55); G.stroke();
    }}
  }} else if (arch === 'stage_spotlight' || arch === 'cinema_empty' || arch === 'studio_mic') {{
    const floorY = IS_VERT ? H * 0.72 : H * 0.76;
    const rg = G.createRadialGradient(vx, 0, 12, vx, floorY, W * 0.45);
    rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg;
    G.beginPath(); G.moveTo(vx - 60, 0); G.lineTo(vx + 60, 0); G.lineTo(vx + W * 0.34, floorY); G.lineTo(vx - W * 0.34, floorY); G.closePath(); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 1.6;
    G.beginPath(); G.ellipse(vx, floorY, W * 0.28, H * 0.06, 0, 0, Math.PI * 2); G.stroke();
    if (arch === 'cinema_empty') {{
      for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++) {{
        G.strokeStyle = T.wire_dim;
        G.strokeRect(W * 0.14 + c * W * 0.095, floorY + 26 + r * 30, W * 0.065, 18);
      }}
    }}
  }} else {{
    // midnight_desk / atelier_canvas
    drawPerspectiveRoom(vx, vy, bw, bh, 0.78, P.grid);
    const ty = IS_VERT ? H * 0.72 : H * 0.74;
    G.strokeStyle = 'rgba(248,250,252,0.58)'; G.lineWidth = 2;
    G.strokeRect(vx - W * 0.28, ty, W * 0.56, 12);
    G.beginPath(); G.moveTo(vx - W * 0.24, ty + 12); G.lineTo(vx - W * 0.24, H); G.moveTo(vx + W * 0.24, ty + 12); G.lineTo(vx + W * 0.24, H); G.stroke();
    G.strokeStyle = T.secondary; G.strokeRect(vx - 72, ty - 84, 144, 82);
  }}
  if (P.reflect > 0.25) {{
    G.globalAlpha = P.reflect * 0.14;
    G.fillStyle = T.secondary;
    G.fillRect(0, H * 0.80, W, H * 0.20);
  }}
  G.restore();
}}

// ----------------- 24 ĐỒ HỌA ẨN DỤ NEON -----------------
function drawMetaphor(sc, t, p) {{
  const id = sc.metaphor;
  const cx = IS_VERT ? W * 0.5 : (sc.pose === 'mo_cua' ? W * 0.42 : sc.pose === 'chi_tay' ? W * 0.56 : W * 0.5);
  const cy = IS_VERT ? H * 0.52 : H * 0.52;
  const scale = IS_VERT ? 0.92 : 1.0;
  const lblSize = Math.round((IS_VERT ? 26 : 24) * scale);
  const leftTxt = sc.left || 'giữ lại';
  const rightTxt = sc.right || 'buông tay';
  const labels = (sc.labels && sc.labels.length) ? sc.labels : ['câu trả lời', 'lý do'];

  G.save();
  if (id === 'con_lac') {{
    const pivotY = cy - H * 0.19, arm = Math.min(W, H) * (IS_VERT ? 0.28 : 0.34);
    const swing = Math.sin(t * 2.1) * 0.58;
    const bx = cx + Math.sin(swing) * arm, by = pivotY + Math.cos(swing) * arm;
    const bobCol = swing < -0.15 ? T.pink : swing > 0.15 ? T.primary : T.secondary;
    G.strokeStyle = 'rgba(248,250,252,0.85)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx, pivotY); G.lineTo(bx, by); G.stroke();
    G.fillStyle = '#fff'; G.beginPath(); G.arc(cx, pivotY, 5, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(bx, by, 26 * scale, 0, Math.PI * 2);
    G.strokeStyle = bobCol; G.lineWidth = 4; G.shadowColor = bobCol; G.shadowBlur = 22; G.stroke();
    G.fillStyle = 'rgba(0,0,0,0.65)'; G.fill(); G.shadowBlur = 0;
    const sideOff = IS_VERT ? W * 0.25 : Math.min(W, H) * 0.30;
    drawGlowText(leftTxt, cx - sideOff, cy + H * 0.08, lblSize, swing < -0.1 ? T.pink : T.muted, 'center', false, 700, W * 0.42);
    drawGlowText(rightTxt, cx + sideOff, cy + H * 0.08, lblSize, swing > 0.1 ? T.primary : T.muted, 'center', false, 700, W * 0.42);
    if (labels[0]) drawPill(labels[0], cx, cy - H * 0.06, T.secondary, 'rgba(8,14,26,0.88)', Math.round(lblSize * 0.85), W * 0.82);
  }} else if (id === 'dau_x') {{
    const rows = labels.slice(0, 3); if (rows.length < 2) rows.push('lý do đủ đẹp để ở lại');
    const gap = Math.round(74 * scale), startY = cy + 28 * scale - ((rows.length - 1) * gap) / 2;
    const x0 = IS_VERT ? W * 0.84 : cx + 80 * scale;
    const txtX = IS_VERT ? x0 - 44 * scale : x0 - 48 * scale;
    const txtMaxW = IS_VERT ? W * 0.72 : W * 0.50;
    rows.forEach((tx, idx) => {{
      const ry = startY + idx * gap, show = easeOut((p * rows.length * 1.15) - idx * 0.72);
      if (show <= 0.02) return;
      G.save(); G.globalAlpha = show;
      drawGlowText(tx, txtX, ry, lblSize, T.text, 'right', false, 600, txtMaxW);
      const sz = 18 * scale;
      G.strokeStyle = T.danger; G.lineWidth = 5; G.lineCap = 'round'; G.shadowColor = T.danger; G.shadowBlur = 14;
      G.beginPath(); G.moveTo(x0 - sz, ry - sz); G.lineTo(x0 + sz, ry + sz); G.moveTo(x0 + sz, ry - sz); G.lineTo(x0 - sz, ry + sz); G.stroke();
      G.restore();
    }});
  }} else if (id === 'thanh_nang_luong') {{
    const rows = labels.slice(0, 3); if (rows.length < 2) rows.push('sự tỉnh táo');
    const bw2 = Math.min(W * 0.42, 340 * scale), bh2 = 22 * scale, gap = 74 * scale;
    const startY = cy - ((rows.length - 1) * gap) / 2 + 18 * scale;
    rows.forEach((tx, idx) => {{
      const ry = startY + idx * gap, lvl = clamp(1.0 - easeInOut(p * 1.05 - idx * 0.14) * 0.88, 0.08, 1.0);
      const col = idx % 2 === 0 ? T.primary : T.secondary;
      drawGlowText(tx, cx, ry - 26 * scale, Math.round(lblSize * 0.92), T.text, 'center', false, 600);
      drawRoundRect(cx - bw2 / 2, ry - bh2 / 2, bw2, bh2, bh2 / 2);
      G.strokeStyle = 'rgba(248,250,252,0.75)'; G.lineWidth = 2; G.stroke();
      drawRoundRect(cx - bw2 / 2 + 4, ry - bh2 / 2 + 4, (bw2 - 8) * lvl, bh2 - 8, (bh2 - 8) / 2);
      G.fillStyle = col; G.shadowColor = col; G.shadowBlur = 14; G.fill(); G.shadowBlur = 0;
    }});
  }} else if (id === 'so_sanh') {{
    const dist = IS_VERT ? W * 0.25 : 185 * scale;
    const pillMaxW = IS_VERT ? W * 0.38 : W * 0.34;
    G.save(); G.globalAlpha = easeOut(p * 2.2);
    G.strokeStyle = T.wire; G.setLineDash([7, 7]); G.lineWidth = 2;
    G.beginPath(); G.moveTo(cx - dist * 0.42, cy + 28 * scale); G.lineTo(cx + dist * 0.42, cy + 28 * scale); G.stroke(); G.setLineDash([]);
    drawGlowText('≠', cx, cy + 26 * scale, Math.round(lblSize * 1.45), T.text, 'center', false, 800, 60);
    drawPill(leftTxt, cx - dist, cy + 28 * scale, T.pink, 'rgba(20,6,14,0.9)', Math.round(lblSize * 0.92), pillMaxW);
    drawPill(rightTxt, cx + dist, cy + 28 * scale, T.primary, 'rgba(20,16,4,0.9)', Math.round(lblSize * 0.92), pillMaxW);
    G.restore();
  }} else if (id === 'dien_thoai_dem') {{
    const pw = 112 * scale, ph = 200 * scale, pulse = 0.7 + 0.3 * Math.sin(t * 3.8);
    G.shadowColor = T.secondary; G.shadowBlur = 28 * pulse;
    drawRoundRect(cx - pw / 2, cy - ph / 2, pw, ph, 18 * scale);
    G.fillStyle = 'rgba(10,18,32,0.92)'; G.fill(); G.strokeStyle = T.secondary; G.lineWidth = 3.2; G.stroke(); G.shadowBlur = 0;
    drawGlowText(sc.time || '0:00', cx, cy - 26 * scale, Math.round(30 * scale), '#ffffff', 'center', false, 800);
    G.fillStyle = 'rgba(56,189,248,0.22)'; drawRoundRect(cx - pw * 0.36, cy + 10 * scale, pw * 0.72, 24 * scale, 6); G.fill();
    if (labels[0]) drawPill(labels[0], cx, cy + ph / 2 + 38 * scale, T.pink, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'ban_co') {{
    const cols = 6, rows = 3, cw = 54 * scale, ch = 36 * scale;
    const gx = cx - (cols * cw) / 2, gy = cy - (rows * ch) / 2;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {{
      G.strokeStyle = (r + c) % 2 === 0 ? T.secondary : T.wire;
      G.fillStyle = (r + c) % 2 === 0 ? 'rgba(56,189,248,0.12)' : 'rgba(255,255,255,0.03)';
      G.fillRect(gx + c * cw, gy + r * ch, cw, ch); G.strokeRect(gx + c * cw, gy + r * ch, cw, ch);
    }}
    G.globalAlpha = 1 - easeInOut((p - 0.55) / 0.4) * 0.65;
    [[1, 1, T.primary], [4, 1, T.pink]].forEach(([c, r, col]) => {{
      G.strokeStyle = col; G.lineWidth = 3; G.shadowColor = col; G.shadowBlur = 12;
      G.beginPath(); G.arc(gx + (c + 0.5) * cw, gy + (r + 0.5) * ch, 12 * scale, 0, Math.PI * 2); G.stroke();
    }});
    G.shadowBlur = 0; G.globalAlpha = 1;
    if (labels[0]) drawPill(labels[0], cx, gy + rows * ch + 40 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.88));
  }} else if (id === 'khoi_lap_phuong') {{
    const s = 66 * scale, a = t * 0.65;
    const pts = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([x,y,z]) => {{
      const rx = x * Math.cos(a) - z * Math.sin(a), rz = x * Math.sin(a) + z * Math.cos(a);
      const ry = y * Math.cos(0.48) - rz * Math.sin(0.48), fz = y * Math.sin(0.48) + rz * Math.cos(0.48);
      const persp = 4.2 / (4.2 + fz * 0.55); return [cx + rx * s * persp, cy + ry * s * persp];
    }});
    const rg = G.createRadialGradient(cx, cy, 8, cx, cy, s * 1.9);
    rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy, s * 1.9, 0, Math.PI * 2); G.fill();
    G.strokeStyle = T.secondary; G.lineWidth = 2.6; G.shadowColor = T.secondary; G.shadowBlur = 14;
    [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]].forEach(([i, j]) => {{
      G.beginPath(); G.moveTo(pts[i][0], pts[i][1]); G.lineTo(pts[j][0], pts[j][1]); G.stroke();
    }});
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + s * 1.7, T.secondary, 'rgba(8,14,26,0.92)', Math.round(lblSize * 0.90));
  }} else if (id === 'cua_anh_sang') {{
    const dw = lerp(120, 175, easeOut(p)) * scale, dh = lerp(90, 130, easeOut(p)) * scale;
    const px = W * 0.5, py = IS_VERT ? H * 0.45 : H * 0.46;
    const rg = G.createRadialGradient(px, py, 16, px, py, Math.max(dw, dh) * 2.4);
    rg.addColorStop(0, 'rgba(254,240,138,0.92)'); rg.addColorStop(0.28, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(px, py, Math.max(dw, dh) * 2.4, 0, Math.PI * 2); G.fill();
    G.fillStyle = '#fef3c7'; G.shadowColor = T.primary; G.shadowBlur = 32; G.fillRect(px - dw / 2, py - dh / 2, dw, dh); G.shadowBlur = 0;
  }} else if (id === 'can_bang') {{
    const tilt = Math.sin(t * 1.3) * 0.14 - 0.12 * easeOut(p);
    const arm = IS_VERT ? Math.min(155 * scale, W * 0.23) : 175 * scale;
    const pillMaxW = IS_VERT ? W * 0.40 : W * 0.34;
    G.strokeStyle = 'rgba(248,250,252,0.82)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx, cy + 90 * scale); G.lineTo(cx, cy - 35 * scale); G.stroke();
    G.beginPath(); G.moveTo(cx - Math.cos(tilt) * arm, cy - 35 * scale - Math.sin(tilt) * arm);
    G.lineTo(cx + Math.cos(tilt) * arm, cy - 35 * scale + Math.sin(tilt) * arm); G.stroke();
    drawPill(leftTxt, cx - Math.cos(tilt) * arm, cy + 16 * scale - Math.sin(tilt) * arm, T.pink, 'rgba(15,8,18,0.9)', Math.round(lblSize * 0.84), pillMaxW);
    drawPill(rightTxt, cx + Math.cos(tilt) * arm, cy + 16 * scale + Math.sin(tilt) * arm, T.primary, 'rgba(16,14,6,0.9)', Math.round(lblSize * 0.84), pillMaxW);
  }} else if (id === 'vong_lap') {{
    const r = 98 * scale, ang = t * 1.9;
    G.strokeStyle = T.wire_dim; G.lineWidth = 2; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 5; G.shadowColor = T.primary; G.shadowBlur = 16;
    G.beginPath(); G.arc(cx, cy, r, ang, ang + Math.PI * 1.25); G.stroke(); G.shadowBlur = 0;
    G.fillStyle = T.secondary; G.beginPath(); G.arc(cx + Math.cos(ang + Math.PI * 1.25) * r, cy + Math.sin(ang + Math.PI * 1.25) * r, 8 * scale, 0, Math.PI * 2); G.fill();
    if (labels[0]) drawGlowText(labels[0], cx, cy, Math.round(lblSize * 0.95), T.text, 'center', false, 700);
  }} else if (id === 'do_thi_song') {{
    const gw = 380 * scale, gh = 110 * scale;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(cx - gw / 2, cy); G.lineTo(cx + gw / 2, cy); G.stroke();
    G.strokeStyle = T.secondary; G.lineWidth = 3.5; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath();
    for (let i = 0; i <= 80; i++) {{
      const u = i / 80, x = cx - gw / 2 + u * gw, y = cy + Math.sin(u * Math.PI * 6 - t * 3.0) * lerp(1.0, 0.22, p) * gh * 0.45;
      if (i === 0) G.moveTo(x, y); else G.lineTo(x, y);
    }}
    G.stroke(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + gh * 0.72, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'la_ban') {{
    const r = 92 * scale;
    G.strokeStyle = T.wire; G.lineWidth = 2.5; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    ['B', 'Đ', 'N', 'T'].forEach((ch, idx) => {{ const a = -Math.PI / 2 + idx * Math.PI / 2; drawGlowText(ch, cx + Math.cos(a) * (r + 24), cy + Math.sin(a) * (r + 24), Math.round(lblSize * 0.8), T.muted, 'center', false, 700); }});
    G.save(); G.translate(cx, cy); G.rotate(-Math.PI / 2 + Math.sin(t * 2.2) * (1 - p) * 1.4);
    G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 14; G.beginPath(); G.moveTo(r * 0.78, 0); G.lineTo(-14, -10); G.lineTo(-14, 10); G.closePath(); G.fill();
    G.shadowBlur = 0; G.fillStyle = T.secondary; G.beginPath(); G.moveTo(-r * 0.65, 0); G.lineTo(0, -8); G.lineTo(0, 8); G.closePath(); G.fill(); G.restore();
    if (labels[0]) drawPill(labels[0], cx, cy + r + 52, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'dong_ho_cat') {{
    const w2 = 76 * scale, h2 = 104 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 3; G.shadowColor = T.primary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx - w2, cy - h2); G.lineTo(cx + w2, cy - h2); G.lineTo(cx, cy); G.closePath(); G.stroke();
    G.beginPath(); G.moveTo(cx - w2, cy + h2); G.lineTo(cx + w2, cy + h2); G.lineTo(cx, cy); G.closePath(); G.stroke();
    G.shadowBlur = 0;
    const topH = (1 - p) * h2 * 0.82, botH = p * h2 * 0.82;
    G.fillStyle = T.primary;
    G.beginPath(); G.moveTo(cx - topH * 0.7, cy - topH); G.lineTo(cx + topH * 0.7, cy - topH); G.lineTo(cx, cy - 2); G.closePath(); G.fill();
    G.beginPath(); G.moveTo(cx - botH * 0.75, cy + h2 - 3); G.lineTo(cx + botH * 0.75, cy + h2 - 3); G.lineTo(cx, cy + h2 - botH); G.closePath(); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 2; G.beginPath(); G.moveTo(cx, cy); G.lineTo(cx, cy + h2 - botH); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + h2 + 40 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'mat_na') {{
    const sep = easeInOut(p) * (IS_VERT ? 82 : 90) * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 3; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.arc(cx - sep * 0.6, cy, 56 * scale, 0, Math.PI * 2); G.stroke();
    G.strokeStyle = T.pink; G.shadowColor = T.pink;
    G.beginPath(); G.ellipse(cx + sep * 0.8, cy, 46 * scale, 60 * scale, 0.14, 0, Math.PI * 2); G.stroke();
    G.shadowBlur = 0;
    drawGlowText(leftTxt || 'bản thể', cx - sep * 0.6, cy + 88 * scale, Math.round(lblSize * 0.85), T.secondary, 'center', false, 700, W * 0.42);
    drawGlowText(rightTxt || 'mặt nạ', cx + sep * 0.8, cy + 88 * scale, Math.round(lblSize * 0.85), T.pink, 'center', false, 700, W * 0.42);
  }} else if (id === 'cau_noi') {{
    const span = IS_VERT ? Math.min(210 * scale, W * 0.38) : 210 * scale, gap = lerp(18, 92, easeInOut(p)) * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 4; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx - span, cy); G.lineTo(cx - gap / 2, cy); G.stroke();
    G.strokeStyle = T.pink; G.shadowColor = T.pink;
    G.beginPath(); G.moveTo(cx + gap / 2, cy); G.lineTo(cx + span, cy); G.stroke(); G.shadowBlur = 0;
    drawGlowText(leftTxt, cx - span * 0.65, cy + 44 * scale, Math.round(lblSize * 0.86), T.secondary, 'center', false, 700, W * 0.42);
    drawGlowText(rightTxt, cx + span * 0.65, cy + 44 * scale, Math.round(lblSize * 0.86), T.pink, 'center', false, 700, W * 0.42);
  }} else if (id === 'nhiet_ke_cam_xuc') {{
    const tw = 30 * scale, th = 160 * scale;
    drawRoundRect(cx - tw / 2, cy - th / 2, tw, th, tw / 2);
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.lineWidth = 2.5; G.stroke();
    const fillH = (0.2 + 0.72 * easeInOut(p)) * (th - 16);
    G.fillStyle = T.danger; G.shadowColor = T.danger; G.shadowBlur = 18;
    drawRoundRect(cx - tw / 2 + 6, cy + th / 2 - 8 - fillH, tw - 12, fillH, 8); G.fill();
    G.beginPath(); G.arc(cx, cy + th / 2 + 12, 26 * scale, 0, Math.PI * 2); G.fill(); G.shadowBlur = 0;
    if (labels[0]) {{
      if (IS_VERT) drawPill(labels[0], cx, cy + th / 2 + 68 * scale, T.danger, 'rgba(20,8,10,0.9)', Math.round(lblSize * 0.82), W * 0.82);
      else drawPill(labels[0], cx + 140 * scale, cy, T.danger, 'rgba(20,8,10,0.9)', Math.round(lblSize * 0.82), W * 0.38);
    }}
  }} else if (id === 'ngon_nen') {{
    const flicker = Math.sin(t * 9.0) * 3.5;
    const rg = G.createRadialGradient(cx, cy - 30 * scale, 10, cx, cy - 30 * scale, 190 * scale);
    rg.addColorStop(0, 'rgba(254,240,138,0.58)'); rg.addColorStop(0.45, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy - 30 * scale, 190 * scale, 0, Math.PI * 2); G.fill();
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.lineWidth = 2.5; G.strokeRect(cx - 24 * scale, cy - 12 * scale, 48 * scale, 108 * scale);
    G.fillStyle = '#fde047'; G.shadowColor = '#f59e0b'; G.shadowBlur = 24;
    G.beginPath(); G.moveTo(cx, cy - 68 * scale + flicker); G.quadraticCurveTo(cx + 18 * scale, cy - 34 * scale, cx, cy - 16 * scale);
    G.quadraticCurveTo(cx - 18 * scale, cy - 34 * scale, cx, cy - 68 * scale + flicker); G.fill(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 130 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'chiec_long') {{
    const cw = 156 * scale, ch = 150 * scale;
    const lift = easeInOut(p) * 38 * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 2.4; G.shadowColor = T.secondary; G.shadowBlur = 10;
    for (let i = -3; i <= 3; i++) {{
      const x = cx + i * (cw / 6);
      G.beginPath(); G.moveTo(x, cy - ch / 2 - lift); G.lineTo(x, cy + ch / 2 - lift); G.stroke();
    }}
    G.strokeRect(cx - cw / 2, cy - ch / 2 - lift, cw, ch); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + ch / 2 + 38 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'tam_guong') {{
    G.strokeStyle = T.secondary; G.lineWidth = 3; G.shadowColor = T.secondary; G.shadowBlur = 16;
    G.beginPath(); G.ellipse(cx, cy, 88 * scale, 118 * scale, 0, 0, Math.PI * 2); G.stroke(); G.shadowBlur = 0;
    G.strokeStyle = 'rgba(255,255,255,0.22)'; G.lineWidth = 2;
    G.beginPath(); G.moveTo(cx - 34 * scale, cy - 66 * scale); G.lineTo(cx + 22 * scale, cy + 56 * scale); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + 150 * scale, T.secondary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'cuon_so_thoi_gian') {{
    const bw2 = 110 * scale, bh2 = 136 * scale, flip = Math.sin(t * 2.0) * 18 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 2.6; G.shadowColor = T.primary; G.shadowBlur = 12;
    G.strokeRect(cx - bw2, cy - bh2 / 2, bw2, bh2); G.strokeRect(cx, cy - bh2 / 2, bw2, bh2);
    G.beginPath(); G.moveTo(cx, cy - bh2 / 2); G.lineTo(cx + flip, cy - bh2 / 2 - 14 * scale); G.lineTo(cx + flip, cy + bh2 / 2 - 14 * scale); G.lineTo(cx, cy + bh2 / 2); G.stroke();
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + bh2 / 2 + 40 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }} else if (id === 'con_duong_re_nhanh') {{
    const dx = IS_VERT ? W * 0.23 : 165 * scale;
    const pillMaxW = IS_VERT ? W * 0.40 : W * 0.36;
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.lineWidth = 4;
    G.beginPath(); G.moveTo(cx, cy + 110 * scale); G.lineTo(cx, cy + 10 * scale); G.stroke();
    G.strokeStyle = T.pink; G.shadowColor = T.pink; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx, cy + 10 * scale); G.quadraticCurveTo(cx - dx * 0.30, cy - 20 * scale, cx - dx, cy - 86 * scale); G.stroke();
    G.strokeStyle = T.primary; G.shadowColor = T.primary;
    G.beginPath(); G.moveTo(cx, cy + 10 * scale); G.quadraticCurveTo(cx + dx * 0.30, cy - 20 * scale, cx + dx, cy - 86 * scale); G.stroke();
    G.shadowBlur = 0;
    drawPill(leftTxt, cx - dx, cy - 122 * scale, T.pink, 'rgba(15,8,18,0.9)', Math.round(lblSize * 0.82), pillMaxW);
    drawPill(rightTxt, cx + dx, cy - 122 * scale, T.primary, 'rgba(16,14,6,0.9)', Math.round(lblSize * 0.82), pillMaxW);
  }} else if (id === 'vien_pin') {{
    const bw2 = 220 * scale, bh2 = 96 * scale;
    drawRoundRect(cx - bw2 / 2, cy - bh2 / 2, bw2, bh2, 16 * scale);
    G.strokeStyle = 'rgba(248,250,252,0.85)'; G.lineWidth = 3; G.stroke();
    G.fillStyle = 'rgba(248,250,252,0.85)'; G.fillRect(cx + bw2 / 2 + 4, cy - 22 * scale, 12 * scale, 44 * scale);
    const pct = clamp(1 - easeInOut(p) * 0.86, 0.1, 1.0);
    const col = pct < 0.3 ? T.danger : T.primary;
    G.fillStyle = col; G.shadowColor = col; G.shadowBlur = 16;
    drawRoundRect(cx - bw2 / 2 + 10, cy - bh2 / 2 + 10, (bw2 - 20) * pct, bh2 - 20, 10); G.fill(); G.shadowBlur = 0;
    drawGlowText(`${{Math.round(pct * 100)}}%`, cx, cy, Math.round(30 * scale), '#ffffff', 'center', false, 800, bw2 - 30);
  }} else if (id === 'tin_nhan_chua_gui') {{
    const raw = labels[0] || 'Anh có ổn không...';
    const msgSz = Math.round(lblSize * 0.88);
    G.font = `600 ${{msgSz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
    const fullW = G.measureText(raw + '|').width;
    const bw2 = Math.min(W * 0.86, Math.max(340 * scale, fullW + 72)), bh2 = 76 * scale;
    drawRoundRect(cx - bw2 / 2, cy - bh2 / 2, bw2, bh2, 38 * scale);
    G.fillStyle = 'rgba(10,16,28,0.92)'; G.fill(); G.strokeStyle = T.secondary; G.lineWidth = 2.6;
    G.shadowColor = T.secondary; G.shadowBlur = 14; G.stroke(); G.shadowBlur = 0;
    const visLen = Math.max(0, Math.round((p < 0.55 ? p / 0.55 : (1 - p) / 0.45) * raw.length));
    const shown = raw.slice(0, visLen) + (Math.sin(t * 7) > 0 ? '|' : '');
    drawGlowText(shown, cx - bw2 / 2 + 30, cy, msgSz, T.text, 'left', false, 600, bw2 - 56);
  }} else {{
    // ngoi_nha_noi_tam
    const s = 92 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 3; G.shadowColor = T.primary; G.shadowBlur = 16;
    G.beginPath(); G.moveTo(cx - s, cy); G.lineTo(cx, cy - s * 0.85); G.lineTo(cx + s, cy); G.stroke();
    G.strokeRect(cx - s * 0.72, cy, s * 1.44, s * 0.95); G.shadowBlur = 0;
    const rg = G.createRadialGradient(cx, cy + s * 0.46, 6, cx, cy + s * 0.46, s * 0.8);
    rg.addColorStop(0, 'rgba(254,240,138,0.85)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.fillRect(cx - s * 0.35, cy + s * 0.25, s * 0.7, s * 0.5);
    if (labels[0]) drawPill(labels[0], cx, cy + s * 1.32, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.86));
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
  if (silhouette) G.filter = 'brightness(0.55) saturate(0.2)';

  G.fillStyle = 'rgba(0,0,0,0.45)';
  G.beginPath(); G.ellipse(0, 0, 42 * scale, 9 * scale, 0, 0, Math.PI * 2); G.fill();

  G.fillStyle = pal.pants;
  drawRoundRect(-28 * scale, -112 * scale, 24 * scale, 100 * scale, 8 * scale); G.fill();
  drawRoundRect(4 * scale, -112 * scale, 24 * scale, 100 * scale, 8 * scale); G.fill();
  G.fillStyle = '#0f172a';
  drawRoundRect(-31 * scale, -16 * scale, 28 * scale, 14 * scale, 6 * scale); G.fill();
  drawRoundRect(3 * scale, -16 * scale, 28 * scale, 14 * scale, 6 * scale); G.fill();
  G.fillStyle = '#e2e8f0';
  G.fillRect(-30 * scale, -5 * scale, 26 * scale, 3 * scale);
  G.fillRect(4 * scale, -5 * scale, 26 * scale, 3 * scale);

  const torsoY = -226 * scale + breath;
  G.fillStyle = pal.coat;
  drawRoundRect(-42 * scale, torsoY, 84 * scale, 122 * scale, 18 * scale); G.fill();
  if (!isBack) {{
    G.fillStyle = pal.inner;
    drawRoundRect(-22 * scale, torsoY + 6 * scale, 44 * scale, 108 * scale, 10 * scale); G.fill();
    G.strokeStyle = 'rgba(255,255,255,0.22)'; G.lineWidth = 2 * scale;
    G.beginPath(); G.moveTo(-22 * scale, torsoY + 6 * scale); G.lineTo(-22 * scale, torsoY + 112 * scale);
    G.moveTo(22 * scale, torsoY + 6 * scale); G.lineTo(22 * scale, torsoY + 112 * scale); G.stroke();
  }}

  G.fillStyle = pal.coat;
  const armW = 20 * scale;
  if (pose === 'chi_tay' || pose === 'mo_cua') {{
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.save(); G.translate(38 * scale, torsoY + 18 * scale); G.rotate(pose === 'mo_cua' ? -0.35 : -0.18);
    G.fillStyle = pal.coat; drawRoundRect(0, -10 * scale, 92 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(96 * scale, 0, 9.5 * scale, 0, Math.PI * 2); G.fill(); G.restore();
  }} else if (pose === 'suy_ngam') {{
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.save(); G.translate(34 * scale, torsoY + 26 * scale); G.rotate(-1.85);
    G.fillStyle = pal.coat; drawRoundRect(-8 * scale, -8 * scale, 64 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(58 * scale, 2 * scale, 9 * scale, 0, Math.PI * 2); G.fill(); G.restore();
  }} else {{
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 94 * scale, 10 * scale); G.fill();
    drawRoundRect(36 * scale, torsoY + 8 * scale, armW, 94 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin;
    G.beginPath(); G.arc(-46 * scale, torsoY + 106 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(46 * scale, torsoY + 106 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
  }}

  const headCY = torsoY - 38 * scale;
  G.fillStyle = pal.skin;
  G.fillRect(-10 * scale, torsoY - 12 * scale, 20 * scale, 16 * scale);
  G.beginPath(); G.arc(0, headCY, 34 * scale, 0, Math.PI * 2); G.fill();

  G.fillStyle = pal.hair;
  if (isBack) {{
    G.beginPath(); G.arc(0, headCY - 2 * scale, 36 * scale, 0, Math.PI * 2); G.fill();
  }} else {{
    if (pal.fem) {{
      drawRoundRect(-38 * scale, headCY - 18 * scale, 15 * scale, 64 * scale, 8 * scale); G.fill();
      drawRoundRect(23 * scale, headCY - 18 * scale, 15 * scale, 64 * scale, 8 * scale); G.fill();
    }}
    G.beginPath(); G.arc(0, headCY - 11 * scale, 35 * scale, Math.PI * 1.03, Math.PI * 1.97); G.closePath(); G.fill();
    G.beginPath(); G.moveTo(-24 * scale, headCY - 22 * scale); G.lineTo(-10 * scale, headCY - 10 * scale);
    G.lineTo(0, headCY - 20 * scale); G.lineTo(14 * scale, headCY - 11 * scale); G.lineTo(26 * scale, headCY - 22 * scale); G.closePath(); G.fill();
    G.fillStyle = pal.skin;
    G.beginPath(); G.arc(-34 * scale, headCY + 2 * scale, 5.5 * scale, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(34 * scale, headCY + 2 * scale, 5.5 * scale, 0, Math.PI * 2); G.fill();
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

function drawTopBrand() {{
  if (!DATA.show_brand || !DATA.brand) return;
  G.save();
  const txt = String(DATA.brand).toUpperCase();
  const maxW = W * 0.88;
  let sz = IS_VERT ? 36 : 34;
  G.font = `900 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  while (G.measureText(txt).width > maxW && sz > 20) {{
    sz -= 2;
    G.font = `900 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  }}
  G.textAlign = 'center'; G.textBaseline = 'middle'; G.lineWidth = 2.2;
  G.strokeStyle = 'rgba(248,250,252,0.88)';
  G.strokeText(txt, W / 2, IS_VERT ? H * 0.055 : H * 0.068, maxW);
  G.restore();
}}

function wrapLines(text, font, maxW) {{
  G.font = font;
  const words = String(text || '').trim().split(/\\s+/).filter(Boolean);
  if (!words.length) return [];
  const lines = [];
  let cur = '';
  for (const w of words) {{
    const cand = cur ? cur + ' ' + w : w;
    if (G.measureText(cand).width <= maxW) {{
      cur = cand;
    }} else {{
      if (cur) lines.push(cur);
      if (G.measureText(w).width <= maxW) {{
        cur = w;
      }} else {{
        // Cắt token quá dài hiếm gặp để không bao giờ tràn mép màn hình
        let chunk = '';
        for (const ch of w) {{
          if (G.measureText(chunk + ch).width > maxW && chunk) {{
            lines.push(chunk);
            chunk = ch;
          }} else {{
            chunk += ch;
          }}
        }}
        cur = chunk;
      }}
    }}
  }}
  if (cur) lines.push(cur);
  // Cân bằng đẹp khi chỉ có đúng 2 dòng
  if (lines.length === 2) {{
    let bestIdx = -1, bestDiff = 1e9;
    for (let i = 1; i < words.length; i++) {{
      const l1 = words.slice(0, i).join(' '), l2 = words.slice(i).join(' ');
      const w1 = G.measureText(l1).width, w2 = G.measureText(l2).width;
      if (w1 <= maxW && w2 <= maxW) {{
        const d = Math.abs(w1 - w2);
        if (d < bestDiff) {{ bestDiff = d; bestIdx = i; }}
      }}
    }}
    if (bestIdx > 0) return [words.slice(0, bestIdx).join(' '), words.slice(bestIdx).join(' ')];
  }}
  return lines;
}}

function drawSubtitle(beatText, alpha=1.0) {{
  if (!beatText) return;
  G.save(); G.globalAlpha = alpha;
  const maxLines = IS_VERT ? 4 : 3;
  const maxW = W * (IS_VERT ? 0.86 : 0.74);
  let sz = IS_VERT ? 36 : 32;
  let font = `italic 700 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  let lines = wrapLines(beatText, font, maxW);
  while (lines.length > maxLines && sz > 24) {{
    sz -= 2;
    font = `italic 700 ${{sz}}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
    lines = wrapLines(beatText, font, maxW);
  }}
  const y0 = IS_VERT ? H * 0.135 : H * 0.165, lh = sz * 1.32;
  G.font = font; G.textAlign = 'center'; G.textBaseline = 'middle';
  lines.forEach((ln, i) => {{
    const yy = y0 + i * lh;
    G.lineWidth = Math.max(5, sz * 0.18); G.strokeStyle = 'rgba(0,0,0,0.92)'; G.lineJoin = 'round';
    G.strokeText(ln, W / 2, yy, maxW); G.fillStyle = '#ffffff'; G.fillText(ln, W / 2, yy, maxW);
  }});
  G.restore();
}}

function ve(t) {{
  let scIdx = 0;
  for (let i = 0; i < SCENES.length; i++) if (t >= SCENES[i].t0) scIdx = i;
  const sc = SCENES[scIdx];
  T = (sc.accent_override && THEMES[sc.accent_override]) ? THEMES[sc.accent_override] : DATA.theme;
  const P = sc.params || {{ depth: 1.0, rain: 0, stars: 0.45, fog: 0.15, reflect: 0, grid: 1.0, spot: 0.35 }};
  const p = clamp((t - sc.t0) / Math.max(0.2, sc.t1 - sc.t0), 0, 1);

  let beat = null;
  for (let i = 0; i < BEATS.length; i++) if (t >= BEATS[i].t0 && t < BEATS[i].t1 + 0.2) {{ beat = BEATS[i]; break; }}
  const env = getEnv(t);

  drawAtmosphere(t, P);
  drawSceneBG(sc, t, p);
  drawMetaphor(sc, t, p);

  const hostScale = IS_VERT ? 0.96 : 0.98, footY = IS_VERT ? H * 0.89 : H * 0.90;
  let hx = W * 0.5;
  if (sc.pose === 'quay_lung') hx = W * 0.5;
  else if (sc.pose === 'mo_cua') hx = IS_VERT ? W * 0.72 : W * 0.74;
  else if (sc.pose === 'hai_nguoi') {{
    hx = IS_VERT ? W * 0.24 : W * 0.28;
    const partnerAlpha = clamp(1 - easeInOut((p - 0.50) / 0.38), 0, 0.88);
    if (partnerAlpha > 0.04) {{
      drawHost(IS_VERT ? W * 0.76 : W * 0.72, footY, hostScale, DATA.host_style.startsWith('nu') ? 'nam_ao_choang' : 'nu_ao_choang', 'dung', t, 0, partnerAlpha, true);
    }}
  }} else if (sc.pose === 'chi_tay' || sc.pose === 'suy_ngam') hx = IS_VERT ? W * 0.22 : W * 0.16;
  else hx = IS_VERT ? W * 0.22 : (scIdx % 2 === 0 ? W * 0.16 : W * 0.82);

  drawHost(hx, footY, hostScale, DATA.host_style, sc.pose, t, env, 1.0, false);
  drawTopBrand();
  if (beat) drawSubtitle(beat.clean_text, clamp(Math.min((t - beat.t0) / 0.22, (beat.t1 + 0.12 - t) / 0.18), 0, 1));
  const fadeEdge = Math.min(clamp((t - sc.t0) / 0.32, 0, 1), clamp((sc.t1 - t) / 0.25, 0, 1));
  if (fadeEdge < 0.99) {{ G.fillStyle = `rgba(0,0,0,${{(1 - fadeEdge) * 0.72}})`; G.fillRect(0, 0, W, H); }}
}}

window.ve = ve;
window.renderBatch = (a, n, fps) => {{
  const out = [];
  for (let i = a; i < n; i++) {{ ve(i / fps); out.push(C.toDataURL('image/jpeg', 0.88)); }}
  return out;
}};
window.renderFrame = (t) => {{ ve(t); return C.toDataURL('image/png'); }};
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

    has_custom_mus = os.path.isfile(os.path.join(HERE, 'assets', 'nhac', f'{DEFAULT_MUSIC_KEY}.m4a'))
    music_key = str(job.get('nhac') or meta['music'] or (DEFAULT_MUSIC_KEY if has_custom_mus else 'tram_lang')).strip()
    music_vol = float(job.get('nhac_vol', 28))

    voice = str(job.get('voice') or DEFAULT_PHILOSOPHY_VOICE).strip()
    voice_style = str(job.get('voice_style') or 'midnight_essay').strip()
    custom_el = str(job.get('elevenlabs_voice_id') or '').strip()
    speed = float(job.get('toc_do') or 1.0)

    loi_items = []
    beat_meta = []
    scene_paragraphs = [' '.join(sc['lines']).strip() for sc in scenes]
    for si, sc in enumerate(scenes):
        for li, raw_line_txt in enumerate(sc['lines']):
            for sub_idx, beat_txt in enumerate(_split_into_clean_beats(raw_line_txt)):
                loi_items.append({
                    'loi': beat_txt,
                    'ai': 'ke',
                    'cam': 'neutral',
                })
                beat_meta.append((si, li + sub_idx, beat_txt))

    import dung_phim as DP
    v_eng = 'elevenlabs' if voice.startswith('elevenlabs:') else ('vina' if voice.startswith('vina:') else ('edge' if voice.startswith('edge:') else 'vieneu'))
    log(f"Triết Lý: {meta['title']} | {len(scenes)} cảnh/{TOTAL_EXPANDED_SCENES} kho | {len(loi_items)} câu | {voice} ({voice_style})")

    continuous_pcm: np.ndarray | None = None
    beats: List[Dict[str, Any]] = []
    giong: List[np.ndarray] = []
    pad_start = 0.20

    if v_eng == 'vina' and not os.environ.get('FAKE_TTS'):
        try:
            _, pa_map = DP.phat_am()
            v_inner = voice[5:].strip() if voice.startswith('vina:') else voice
            ref_audio_path = None
            chosen_v = 'Đức Trí'
            if v_inner.startswith('clone:'):
                cand = os.path.join(HERE, 'assets', 'giong', v_inner[6:].strip())
                if not os.path.isfile(cand):
                    raise RuntimeError(f'Không tìm thấy file giọng mẫu: {v_inner[6:]}')
                ref_wav = os.path.join(work, 'clone_ref.wav')
                subprocess.run([FF, '-v', 'error', '-y', '-i', cand, '-ac', '1', '-ar', '24000', '-t', '15', ref_wav], check=True)
                ref_audio_path = ref_wav
                chosen_v = ''
            elif v_inner == 'auto:nam_bo':
                chosen_v = 'Đức Trí'
            elif v_inner == 'auto:nu':
                chosen_v = 'Thục Đoan'
            elif v_inner in ('', 'auto', 'auto:nam'):
                chosen_v = 'Đức Trí'
            else:
                chosen_v = v_inner
            essay_wav = os.path.join(work, 'tl_continuous.wav')
            essay_res = GTN.doc_vina_continuous_essay(
                scene_paragraphs=scene_paragraphs,
                scene_beats_meta=beat_meta,
                out_wav=essay_wav,
                voice=chosen_v,
                ref_audio=ref_audio_path,
                speed=speed,
                ff=FF,
                sr=SR,
                phat_am_map=pa_map,
                acting_style=voice_style,
                pause_scale=0.72,
            )
            continuous_pcm = essay_res['pcm']
            dur_voice = float(essay_res['duration'])
            total_s = max(3.0, pad_start + dur_voice + 0.85)
            for b in essay_res['beats']:
                beats.append({
                    'si': int(b['si']),
                    't0': round(pad_start + float(b['t0']), 3),
                    't1': round(pad_start + float(b['t1']), 3),
                    'clean_text': b['clean_text'],
                })
            bound_map = {int(sb['si']): sb for sb in essay_res['scene_bounds']}
            for si in range(len(scenes)):
                sb = bound_map.get(si)
                if sb:
                    scenes[si]['t0'] = 0.0 if si == 0 else round(pad_start + float(sb['t0']), 3)
                    scenes[si]['t1'] = round(total_s, 3) if si == len(scenes) - 1 else round(pad_start + float(sb['t1']), 3)
                else:
                    scenes[si]['t0'] = round((si / max(1, len(scenes))) * total_s, 3)
                    scenes[si]['t1'] = round(((si + 1) / max(1, len(scenes))) * total_s, 3)
            log(f"[Triết Lý] tổng hợp liền mạch 1 lượt (Vina-TTS subtitled · {voice} · {voice_style}) -> {dur_voice:.1f}s")
        except Exception as exc:
            log(f"[Triết Lý] chuyển về đọc từng câu ({exc})")
            continuous_pcm = None
            beats = []

    if continuous_pcm is None:
        giong, _ = DP.doc_giong(
            loi_items, work,
            engine=v_eng, speed=speed, voice=voice,
            acting_style=voice_style, custom_elevenlabs_id=custom_el,
            lock_tone=True,
        )
        spd_div = max(0.85, min(1.40, float(speed or 1.0)))
        same_scene_gap = round(0.14 / spd_div, 3)
        scene_change_gap = round(0.24 / spd_div, 3)
        ellip_gap = round(0.30 / spd_div, 3)
        t_cur = pad_start
        cur_si = -1
        for (si, li, raw_txt), arr in zip(beat_meta, giong):
            if si != cur_si:
                if cur_si >= 0:
                    t_cur += scene_change_gap
                scenes[si]['t0'] = round(t_cur - (pad_start if si == 0 else 0.12), 3)
                cur_si = si
            dur = max(0.75, len(arr) / float(SR))
            beats.append({
                'si': si,
                't0': round(t_cur, 3),
                't1': round(t_cur + dur, 3),
                'clean_text': GTN.strip_vina_tags(raw_txt),
            })
            t_cur += dur + (ellip_gap if raw_txt.rstrip().endswith(('...', '…')) else same_scene_gap)
            scenes[si]['t1'] = round(t_cur, 3)
        total_s = max(3.0, t_cur + 0.85)
        scenes[-1]['t1'] = round(total_s, 3)

    mix_wav, voice_env = _mix_audio(
        beats, giong, scenes, total_s, music_key, music_vol, work,
        continuous_pcm=continuous_pcm, pad_start_s=pad_start,
    )
    html_doc = _build_html_doc(
        {
            'theme': ACCENT_THEMES[accent_id],
            'themes': ACCENT_THEMES,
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
                with open(os.path.join(out, f'frame_{int(fi):04d}.png'), 'wb') as fh:
                    fh.write(base64.b64decode(uri.split(',', 1)[1]))
            br.close()
            if js_errs:
                raise RuntimeError('Lỗi vẽ JS: ' + js_errs[0])
            return {'ok': True, 'loai': 'triet_ly', 'frames': len(req_frames), 'seconds': round(total_s, 1)}

        cover_uri = pg.evaluate('t => window.renderFrame(t)', min(total_s * 0.14, total_s - 0.2))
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
        for a in range(0, n_frames, 24):
            urls = pg.evaluate('([a, n, fps]) => window.renderBatch(a, n, fps)', [a, min(n_frames, a + 24), FPS])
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
