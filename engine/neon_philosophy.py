# -*- coding: utf-8 -*-
"""Engine Triết Lý Studio (`triet_ly`) — Motion Essay Wireframe Đêm Khuya (14.400+ bối cảnh · 48 ẩn dụ × 6 kiểu · 24 nhân vật × 12 phụ kiện × 16 tư thế × 12 vị trí).

Quy mô thư viện (tải từ `engine/neon_philosophy_catalog.json`):
- 100 kiến trúc wireframe 1 điểm tụ gốc (44 họ hình học vẽ riêng biệt)
- 18 biến thể không khí / ánh sáng / góc máy (depth, rain, stars, fog, reflect, grid, spot, snow, wind)
- 8 bảng màu chủ đạo
=> 100 × 18 × 8 = 14.400 bối cảnh wireframe duy nhất!
- 48 đồ họa ẩn dụ chuyển động × 6 kiểu hiển thị × 8 bảng màu = 2.304 biến thể.
- 24 nhân vật (trang phục & kiểu tóc Việt Nam/hiện đại) × 12 phụ kiện × 16 tư thế × 12 vị trí dàn dựng.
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
import wave
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOC, 'ke_chuyen'))

import giong_tu_nhien as GTN  # noqa: E402
import io_standard as IO  # noqa: E402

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
    return {
        'base_scenes': [], 'variants': [], 'accents': [], 'metaphors': [],
        'metaphor_styles': [], 'outfits': [], 'accessories': [], 'poses': [],
        'positions': [], 'domains': [], 'total_scenes': 0, 'total_visual_elements': 0,
    }


CATALOG = _load_catalog()
BASE_SCENES_LIST: List[Dict[str, Any]] = list(CATALOG.get('base_scenes') or [])
VARIANTS_LIST: List[Dict[str, Any]] = list(CATALOG.get('variants') or [])
ACCENTS_LIST: List[Dict[str, Any]] = list(CATALOG.get('accents') or [])
METAPHORS_LIST: List[Dict[str, Any]] = list(CATALOG.get('metaphors') or [])
METAPHOR_STYLES_LIST: List[Dict[str, Any]] = list(CATALOG.get('metaphor_styles') or [])
OUTFITS_LIST: List[Dict[str, Any]] = list(CATALOG.get('outfits') or [])
ACCESSORIES_LIST: List[Dict[str, Any]] = list(CATALOG.get('accessories') or [])
POSES_LIST: List[Dict[str, Any]] = list(CATALOG.get('poses') or [])
POSITIONS_LIST: List[Dict[str, Any]] = list(CATALOG.get('positions') or [])

BASE_SCENE_MAP: Dict[str, Dict[str, Any]] = {b['id']: b for b in BASE_SCENES_LIST}
VARIANT_MAP: Dict[str, Dict[str, Any]] = {v['id']: v for v in VARIANTS_LIST}
ACCENT_THEMES: Dict[str, Dict[str, str]] = {a['id']: a for a in ACCENTS_LIST}
PHILOSOPHY_SCENES: Dict[str, str] = {b['id']: b['label'] for b in BASE_SCENES_LIST}
PHILOSOPHY_METAPHORS: Dict[str, str] = {m['id']: m['label'] for m in METAPHORS_LIST}
PHILOSOPHY_METAPHOR_STYLES = {s['id'] for s in METAPHOR_STYLES_LIST} or {'co_dien'}
OUTFIT_SPECS: Dict[str, Dict[str, Any]] = {o['id']: o for o in OUTFITS_LIST}
PHILOSOPHY_OUTFITS = set(OUTFIT_SPECS.keys()) or {'nam_hoodie'}
PHILOSOPHY_ACCESSORIES = {a['id'] for a in ACCESSORIES_LIST} or {'khong'}
PHILOSOPHY_POSES = {p['id'] for p in POSES_LIST} or {'dung'}
PHILOSOPHY_POSITIONS = {p['id'] for p in POSITIONS_LIST} or {'tu_dong'}
TOTAL_EXPANDED_SCENES = int(
    CATALOG.get('total_scenes') or len(BASE_SCENES_LIST) * max(1, len(VARIANTS_LIST)) * max(1, len(ACCENTS_LIST))
)
TOTAL_VISUAL_ELEMENTS = int(CATALOG.get('total_visual_elements') or TOTAL_EXPANDED_SCENES)

_DEFAULT_VARIANT = VARIANTS_LIST[0] if VARIANTS_LIST else {
    'id': 'tinh_lang', 'label': 'Tĩnh lặng', 'depth': 1.0, 'rain': 0.0, 'stars': 0.45,
    'fog': 0.15, 'reflect': 0.0, 'grid': 1.0, 'spot': 0.35, 'snow': 0.0, 'wind': 0.0,
}
_DEFAULT_SCENE_ORDER = [b['id'] for b in BASE_SCENES_LIST] or ['hanh_lang_vo_tan']
_DEFAULT_METAPHOR_ORDER = [m['id'] for m in METAPHORS_LIST] or ['con_lac']
_AUTO_POSE_CYCLE = [
    'dung', 'suy_ngam', 'buoc_di', 'nhin_len', 'chi_tay',
    'khoanh_tay', 'om_nguc', 'cam_ly_ca_phe', 'gio_tay_don_gio', 'quay_nghieng',
]


def _norm_key(s: str) -> str:
    x = unicodedata.normalize('NFD', str(s or '').strip().lower().replace('đ', 'd'))
    x = ''.join(ch for ch in x if unicodedata.category(ch) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9_ ]+', ' ', x)).strip()


def _resolve_from_list(raw: str, items: List[Dict[str, Any]], valid_ids: set, default_id: str) -> str:
    k = str(raw or '').strip().lower()
    if k in valid_ids:
        return k
    nk = _norm_key(raw)
    nk_u = nk.replace(' ', '_')
    if nk_u in valid_ids:
        return nk_u
    if nk:
        for it in items:
            lbl = _norm_key(it.get('label', ''))
            iid = it['id'].replace('_', ' ')
            if nk in lbl or lbl in nk or nk in iid or iid in nk:
                return it['id']
    return default_id


def resolve_outfit_id(raw: str, default_id: str = 'nam_hoodie') -> str:
    return _resolve_from_list(raw, OUTFITS_LIST, PHILOSOPHY_OUTFITS, default_id)


def resolve_accessory_id(raw: str, default_id: str = 'khong') -> str:
    return _resolve_from_list(raw, ACCESSORIES_LIST, PHILOSOPHY_ACCESSORIES, default_id)


def resolve_pose_id(raw: str, default_id: str = '') -> str:
    if not str(raw or '').strip():
        return default_id
    return _resolve_from_list(raw, POSES_LIST, PHILOSOPHY_POSES, default_id)


def resolve_position_id(raw: str, default_id: str = 'tu_dong') -> str:
    return _resolve_from_list(raw, POSITIONS_LIST, PHILOSOPHY_POSITIONS, default_id)


def resolve_metaphor_style_id(raw: str, default_id: str = 'co_dien') -> str:
    return _resolve_from_list(raw, METAPHOR_STYLES_LIST, PHILOSOPHY_METAPHOR_STYLES, default_id)


def resolve_scene_spec(raw: str, fallback_idx: int = 0) -> Dict[str, Any]:
    """Phân giải bất kỳ ID nào trong 14.400 bối cảnh (`<base>__<variant>__<accent>`, `<base>__<variant>`, `<base>`, hoặc từ khóa tiếng Việt)."""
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
        'snow': float(var_obj.get('snow', 0.0)),
        'wind': float(var_obj.get('wind', 0.0)),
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
    if len(merged) >= 2 and len(re.sub(r'\[[^\]\n]{1,48}\]', '', merged[0]).split()) < 5:
        merged[1] = f'{merged[0]} {merged[1]}'
        merged.pop(0)
    return merged


def _make_scene_params(spec: Dict[str, Any]) -> Dict[str, float]:
    return {
        'depth': spec['depth'],
        'rain': spec['rain'],
        'stars': spec['stars'],
        'fog': spec['fog'],
        'reflect': spec['reflect'],
        'grid': spec['grid'],
        'spot': spec['spot'],
        'snow': spec.get('snow', 0.0),
        'wind': spec.get('wind', 0.0),
    }


def _infer_pose(met_id: str, arch: str, sc_idx: int) -> str:
    if met_id in ('cua_anh_sang', 'ngon_hai_dang', 'mat_troi_moc'):
        return 'quay_lung'
    if met_id in ('ban_co', 'cau_noi'):
        return 'hai_nguoi'
    if met_id in ('so_sanh', 'tin_nhan_chua_gui', 'banh_rang', 'dong_ho_kim'):
        return 'chi_tay'
    if met_id == 'dien_thoai_dem':
        return 'cam_dien_thoai'
    if met_id in ('ngoi_sao_bang', 'canh_chim'):
        return 'nhin_len'
    if met_id == 'ban_tay_buong':
        return 'gio_tay_don_gio'
    if arch == 'empty_room':
        return 'mo_cua'
    if arch in ('cafe_night', 'rain_window'):
        return 'cam_ly_ca_phe'
    if arch in ('mountain_pass', 'starlit_hill', 'lighthouse_cliff', 'night_beach'):
        return 'gio_tay_don_gio'
    if arch in ('park_lamps', 'lake_dock', 'cinema_empty'):
        return 'ngoi_tram_tu'
    if arch in ('rain_alley', 'lantern_street', 'forest_path', 'corridor'):
        return 'buoc_di'
    return _AUTO_POSE_CYCLE[sc_idx % len(_AUTO_POSE_CYCLE)]


def parse_philosophy_script(
    script: str,
    default_theme: str = 'amber_cyan',
    default_host: str = 'nam_hoodie',
    default_accessory: str = 'khong',
) -> Dict[str, Any]:
    """Phân tích kịch bản Triết Lý thành metadata + danh sách cảnh và nhịp thoại (chống lặp liền kề)."""
    default_mus = DEFAULT_MUSIC_KEY if os.path.isfile(os.path.join(HERE, 'assets', 'nhac', f'{DEFAULT_MUSIC_KEY}.m4a')) else 'tram_lang'
    meta: Dict[str, Any] = {
        'title': 'Góc Suy Ngẫm Đêm Khuya',
        'music': default_mus,
        'host_style': resolve_outfit_id(default_host, 'nam_hoodie'),
        'host_accessory': resolve_accessory_id(default_accessory, 'khong'),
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
            meta['title'] = GTN.strip_vina_tags(m_title.group(1))
            continue
        m_mus = re.match(r'^(?:NHẠC|NHAC)\s*:\s*([a-z0-9_]+)', line, re.I)
        if m_mus:
            meta['music'] = m_mus.group(1).strip().lower()
            continue
        m_host = re.match(r'^(?:NHÂN\s*VẬT|NHAN\s*VAT|HOST)\s*:\s*([a-z0-9_]+)', line, re.I)
        if m_host:
            hv = resolve_outfit_id(m_host.group(1), '')
            if hv:
                meta['host_style'] = hv
            continue
        m_acc = re.match(r'^(?:PHỤ\s*KIỆN|PHU\s*KIEN|ACCESSORY)\s*:\s*([a-z0-9_]+)', line, re.I)
        if m_acc:
            av = resolve_accessory_id(m_acc.group(1), '')
            if av:
                meta['host_accessory'] = av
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
                spec = resolve_scene_spec(
                    f"{alt_base}__{spec['variant']}" + (f"__{spec['accent_override']}" if spec['accent_override'] else ''),
                    fallback_idx=sc_idx,
                )
            used_bases.append(spec['base'])

            met_id = resolve_metaphor_id(parts[1] if len(parts) >= 2 else '', fallback_idx=sc_idx)
            opts: Dict[str, Any] = {
                'left': '',
                'right': '',
                'labels': [],
                'time': '0:00',
                'pose': '',
                'position': 'tu_dong',
                'host_override': '',
                'accessory_override': '',
                'metaphor_style': 'co_dien',
            }
            for extra in parts[2:]:
                kv = re.match(r'^([^:]+)\s*:\s*(.+)$', extra)
                if not kv:
                    continue
                k_norm = _norm_key(kv.group(1))
                val = kv.group(2).strip()
                if k_norm in ('trai', 'left'):
                    opts['left'] = GTN.strip_vina_tags(val)
                elif k_norm in ('phai', 'right'):
                    opts['right'] = GTN.strip_vina_tags(val)
                elif k_norm in ('nhan', 'labels', 'label'):
                    opts['labels'] = [GTN.strip_vina_tags(x) for x in re.split(r'[;,]', val) if GTN.strip_vina_tags(x)]
                elif k_norm in ('gio', 'time', 'dong ho'):
                    opts['time'] = val
                elif k_norm in ('pose', 'tu the', 'dang'):
                    pk = resolve_pose_id(val, '')
                    if pk:
                        opts['pose'] = pk
                elif k_norm in ('vi tri', 'vi_tri', 'pos', 'position', 'goc'):
                    opts['position'] = resolve_position_id(val, 'tu_dong')
                elif k_norm in ('nhan vat', 'nhan_vat', 'host', 'trang phuc'):
                    hk = resolve_outfit_id(val, '')
                    if hk:
                        opts['host_override'] = hk
                elif k_norm in ('phu kien', 'phu_kien', 'acc', 'dao cu'):
                    ak = resolve_accessory_id(val, '')
                    if ak:
                        opts['accessory_override'] = ak
                elif k_norm in ('kieu', 'style', 'hieu ung'):
                    opts['metaphor_style'] = resolve_metaphor_style_id(val, 'co_dien')
            if not opts['pose']:
                opts['pose'] = _infer_pose(met_id, spec['arch'], sc_idx)

            cur = {
                'scene': spec['id'],
                'base': spec['base'],
                'arch': spec['arch'],
                'variant': spec['variant'],
                'accent_override': spec['accent_override'],
                'params': _make_scene_params(spec),
                'metaphor': met_id,
                'metaphor_style': opts['metaphor_style'],
                'left': opts['left'],
                'right': opts['right'],
                'labels': opts['labels'],
                'time': opts['time'],
                'pose': opts['pose'],
                'position': opts['position'],
                'host_override': opts['host_override'],
                'accessory_override': opts['accessory_override'],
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
                'params': _make_scene_params(spec),
                'metaphor': 'con_lac',
                'metaphor_style': 'co_dien',
                'left': '', 'right': '', 'labels': [], 'time': '0:00', 'pose': 'dung',
                'position': 'tu_dong', 'host_override': '', 'accessory_override': '',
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
            'params': _make_scene_params(spec),
            'metaphor': 'con_lac',
            'metaphor_style': 'co_dien',
            'left': 'giữ lại', 'right': 'buông tay', 'labels': ['lưng chừng'], 'time': '0:00', 'pose': 'dung',
            'position': 'tu_dong', 'host_override': '', 'accessory_override': '',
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
        act = np.convolve((rms > 0.012).astype(np.float32), (lambda w: w / w.sum())(np.hanning(68).astype(np.float32)), mode='same')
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
            [
                FF, '-v', 'error', '-i', m_file,
                '-af', 'equalizer=f=240:width_type=o:width=1.2:g=-1.6,equalizer=f=2200:width_type=o:width=1.4:g=-2.4',
                '-f', 's16le', '-ac', '2', '-ar', str(SR), '-',
            ],
            capture_output=True,
            check=True,
        ).stdout
        m_arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
        if m_arr.shape[0] > 100:
            m_rms = float(np.sqrt(np.mean(m_arr * m_arr) + 1e-12))
            gain = 0.16 * (10.0 ** ((-13.0 + (float(music_vol) - 50.0) * 0.24) / 20.0))
            m_norm = (m_arr / m_rms) * gain
            reps = (n_tot // m_norm.shape[0]) + 1
            duck = (1.0 - 0.68 * noi)[:, None]
            mu = np.tile(m_norm, (reps, 1))[:n_tot] * duck
            fi = min(int(1.2 * SR), n_tot // 4)
            mu[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]

    n_out = int(total_s * SR)
    vo_c = (vo[:n_out] * 1.04)[:, None]
    y = (np.concatenate([vo_c, vo_c], axis=1) + mu[:n_out]).astype(np.float32)
    fo = min(int(1.4 * SR), y.shape[0] // 4)
    if fo > 4:
        y[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    y = np.stack([
        IO.sanitize_pcm(y[:, 0], sr=SR, peak_ceiling=0.92, fade_ms=8.0),
        IO.sanitize_pcm(y[:, 1], sr=SR, peak_ceiling=0.92, fade_ms=8.0),
    ], axis=1)
    out_wav = os.path.join(work, 'tl_mix.wav')
    _write_stereo_pcm16_wav(out_wav, y, SR)

    hop = max(1, SR // 60)
    k_hop = max(1, len(vo[:n_out]) // hop)
    e = np.sqrt(np.mean(vo[: k_hop * hop].reshape(k_hop, hop) ** 2, axis=1))
    env = [round(float(z), 2) for z in np.clip(e / 0.20, 0.0, 1.15)]
    return out_wav, env


_HTML_TEMPLATE = r"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<title>Triết Lý Studio</title>
<style>
  html, body {
    margin: 0; padding: 0; width: __W__px; height: __H__px;
    background: #000; overflow: hidden;
    font-family: "Be Vietnam Pro", "Inter", "Segoe UI", Arial, sans-serif;
  }
  canvas { display: block; width: __W__px; height: __H__px; }
</style>
</head>
<body>
<canvas id="c" width="__W__" height="__H__"></canvas>
<script>
const DATA = __DATA__;
const W = __W__, H = __H__, IS_VERT = H > W;
const C = document.getElementById('c');
const G = C.getContext('2d', { alpha: false });
const THEMES = DATA.themes;
let T = DATA.theme;
const SCENES = DATA.scenes;
const BEATS = DATA.beats;
const ENV = DATA.env || [];
const OUTFITS = DATA.outfits || {};

function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
function lerp(a, b, t) { return a + (b - a) * t; }
function easeOut(t) { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); }
function easeInOut(t) { t = clamp(t, 0, 1); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3)/2; }
function getEnv(sec) { const idx = Math.floor(sec * 60); return (idx >= 0 && idx < ENV.length) ? ENV[idx] : 0; }

function drawRoundRect(x, y, rw, rh, r) {
  r = Math.min(r, rw / 2, rh / 2);
  if (rw <= 0 || rh <= 0) return;
  G.beginPath();
  G.moveTo(x + r, y);
  G.arcTo(x + rw, y, x + rw, y + rh, r);
  G.arcTo(x + rw, y + rh, x, y + rh, r);
  G.arcTo(x, y + rh, x, y, r);
  G.arcTo(x, y, x + rw, y, r);
  G.closePath();
}

function drawPill(text, cx, cy, col, bg, size, maxW) {
  text = String(text || '').replace(/\[[^\]\n]{1,48}\]/g, ' ').replace(/\s+([,.;:!?…])/g, '$1').replace(/\s+/g, ' ').trim();
  if (!text) return;
  const limitW = maxW || W * 0.86;
  let sz = Math.max(15, size || 22);
  G.save();
  G.font = `700 ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  let px = sz * 0.72, tw = G.measureText(text).width;
  while (tw + px * 2 > limitW && sz > 15) {
    sz -= 1;
    px = sz * 0.66;
    G.font = `700 ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
    tw = G.measureText(text).width;
  }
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
}

function drawGlowText(text, x, y, size, col, align='center', italic=false, weight=700, maxW=null) {
  text = String(text || '').replace(/\[[^\]\n]{1,48}\]/g, ' ').replace(/\s+([,.;:!?…])/g, '$1').replace(/\s+/g, ' ').trim();
  if (!text) return;
  const safeLimit = maxW || (align === 'center' ? W * 0.88 : (align === 'right' ? Math.max(80, x - 28) : Math.max(80, W - x - 28)));
  let sz = Math.max(15, size || 24);
  G.save();
  G.font = `${italic ? 'italic ' : ''}${weight} ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  while (G.measureText(text).width > safeLimit && sz > 15) {
    sz -= 1;
    G.font = `${italic ? 'italic ' : ''}${weight} ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  }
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
}

function drawAtmosphere(t, P) {
  const rg = G.createRadialGradient(W * 0.5, H * 0.48, Math.min(W, H) * 0.06, W * 0.5, H * 0.5, Math.max(W, H) * 0.72);
  rg.addColorStop(0, T.glow);
  rg.addColorStop(0.55, 'rgba(0,0,0,0)');
  rg.addColorStop(1, 'rgba(0,0,0,0.74)');
  G.fillStyle = T.bg;
  G.fillRect(0, 0, W, H);
  G.save();
  G.globalAlpha = clamp(0.18 + (P.spot || 0.35) * 0.30, 0.12, 0.52);
  G.fillStyle = rg;
  G.fillRect(0, 0, W, H);
  G.restore();

  if ((P.fog || 0) > 0.18) {
    const fg = G.createLinearGradient(0, H * 0.48, 0, H);
    fg.addColorStop(0, 'rgba(0,0,0,0)');
    fg.addColorStop(1, T.glow);
    G.save();
    G.globalAlpha = clamp(P.fog * 0.22, 0, 0.22);
    G.fillStyle = fg;
    G.fillRect(0, H * 0.48, W, H * 0.52);
    G.restore();
  }

  const stars = P.stars !== undefined ? P.stars : 0.45;
  const nStars = Math.round(18 + stars * 52);
  G.save();
  for (let i = 0; i < nStars; i++) {
    const px = ((i * 197.3 + t * (3.5 + (i % 5) * 1.9)) % (W + 40)) - 20;
    const py = ((i * 131.7 + Math.sin(t * 0.5 + i) * 18) % H + H) % H;
    const r = 0.9 + (i % 3) * 0.65;
    G.globalAlpha = (0.10 + 0.16 * (0.5 + 0.5 * Math.sin(t * 1.4 + i * 2.1))) * clamp(stars + 0.3, 0.3, 1.0);
    G.fillStyle = (i % 4 === 0) ? T.primary : '#e2e8f0';
    G.beginPath(); G.arc(px, py, r, 0, Math.PI * 2); G.fill();
  }
  G.restore();

  if ((P.rain || 0) > 0.1) {
    const nDrops = Math.round(P.rain * 58);
    G.save();
    G.strokeStyle = 'rgba(186,230,253,0.34)';
    G.lineWidth = 1.1;
    for (let i = 0; i < nDrops; i++) {
      const rx = ((i * 93.7 + t * 80) % (W + 60)) - 30;
      const ry = ((i * 57.3 + t * 420) % (H + 60)) - 30;
      G.beginPath(); G.moveTo(rx, ry); G.lineTo(rx - 8, ry + 24); G.stroke();
    }
    G.restore();
  }

  if ((P.snow || 0) > 0.1) {
    const nFlakes = Math.round(P.snow * 46);
    G.save();
    for (let i = 0; i < nFlakes; i++) {
      const fx = ((i * 137.5 + t * (16 + (i % 4) * 9) + Math.sin(t + i) * 22) % (W + 40)) - 20;
      const fy = ((i * 89.2 + t * (48 + (i % 5) * 14)) % (H + 40)) - 20;
      const fr = 1.6 + (i % 3) * 1.15;
      G.globalAlpha = 0.28 + (i % 4) * 0.12;
      G.fillStyle = '#f8fafc';
      G.beginPath(); G.arc(fx, fy, fr, 0, Math.PI * 2); G.fill();
    }
    G.restore();
  }

  if ((P.wind || 0) > 0.1) {
    const nLines = Math.round(P.wind * 14);
    G.save();
    G.strokeStyle = T.wire_dim;
    G.lineWidth = 1.25;
    for (let i = 0; i < nLines; i++) {
      const wx = ((i * 271.3 + t * (210 + (i % 3) * 65)) % (W + 260)) - 130;
      const wy = H * (0.12 + ((i * 19) % 76) * 0.01);
      const len = 85 + (i % 4) * 38;
      G.globalAlpha = 0.14 + 0.10 * P.wind;
      G.beginPath();
      G.moveTo(wx, wy);
      G.quadraticCurveTo(wx + len * 0.5, wy - 8 + Math.sin(t * 2 + i) * 5, wx + len, wy);
      G.stroke();
    }
    G.restore();
  }
}

function drawPerspectiveRoom(cx, cy, bw, bh, alpha, gridMul=1.0) {
  G.save();
  G.globalAlpha = alpha;
  G.strokeStyle = T.wire;
  G.lineWidth = Math.max(1.2, W / 1080);
  const bx = cx - bw / 2, by = cy - bh / 2;
  G.strokeRect(bx, by, bw, bh);
  [[bx, by, 0, 0], [bx + bw, by, W, 0], [bx, by + bh, 0, H], [bx + bw, by + bh, W, H]].forEach(([x1, y1, x2, y2]) => {
    G.beginPath(); G.moveTo(x1, y1); G.lineTo(x2, y2); G.stroke();
  });
  const lines = Math.max(4, Math.round(6 * gridMul));
  G.strokeStyle = T.wire_dim;
  for (let i = 1; i < lines; i++) {
    const u = i / lines;
    const y = lerp(by + bh, H, u * u);
    const xl = lerp(bx, 0, (y - (by + bh)) / Math.max(1, H - (by + bh)));
    const xr = lerp(bx + bw, W, (y - (by + bh)) / Math.max(1, H - (by + bh)));
    G.beginPath(); G.moveTo(xl, y); G.lineTo(xr, y); G.stroke();
  }
  G.restore();
}

// ----------------- 44 HỌ KIẾN TRÚC WIREFRAME (100 BỐI CẢNH × 18 KHÍ QUYỂN × 8 MÀU = 14.400) -----------------
function drawSceneBG(sc, t, p) {
  const arch = sc.arch || 'corridor';
  const P = sc.params || { depth: 1.0, rain: 0, stars: 0.45, fog: 0.15, reflect: 0, grid: 1.0, spot: 0.35, snow: 0, wind: 0 };
  const vx = W * 0.5, vy = IS_VERT ? H * 0.45 : H * 0.46;
  const bw = IS_VERT ? W * 0.62 / P.depth : W * 0.54 / P.depth;
  const bh = IS_VERT ? H * 0.36 / P.depth : H * 0.44 / P.depth;
  const bx = vx - bw / 2, by = vy - bh / 2;
  const horizon = IS_VERT ? H * 0.59 : H * 0.60;

  G.save();
  G.lineWidth = Math.max(1.2, W / 1040);

  if (arch === 'corridor') {
    const drift = (t * 0.22) % 1;
    for (let i = 0; i < 7; i++) {
      const s = Math.pow((i + drift) / 7, 1.55);
      const rw = lerp(W * 0.14 / P.depth, W * 1.15, s), rh = lerp(H * 0.12 / P.depth, H * 1.05, s);
      G.strokeStyle = T.wire; G.globalAlpha = lerp(0.12, 0.56, s);
      G.strokeRect(vx - rw / 2, vy - rh / 2, rw, rh);
    }
    G.globalAlpha = 0.28; G.strokeStyle = T.wire_dim;
    [[0,0],[W,0],[0,H],[W,H]].forEach(([x,y]) => { G.beginPath(); G.moveTo(vx, vy); G.lineTo(x, y); G.stroke(); });
  } else if (arch === 'mirror_hall') {
    const drift = (t * 0.18) % 1;
    for (let i = 0; i < 8; i++) {
      const s = Math.pow((i + drift) / 8, 1.45);
      const rw = lerp(W * 0.16 / P.depth, W * 1.12, s), rh = lerp(H * 0.14 / P.depth, H * 1.02, s);
      G.strokeStyle = i % 2 === 0 ? T.secondary : T.wire;
      G.globalAlpha = lerp(0.15, 0.54, s);
      G.strokeRect(vx - rw / 2, vy - rh / 2, rw, rh);
      if (i % 2 === 0) {
        G.globalAlpha = lerp(0.06, 0.22, s);
        G.beginPath(); G.moveTo(vx - rw / 2 + 12, vy - rh / 2); G.lineTo(vx - rw / 2 + 34, vy + rh / 2); G.stroke();
        G.beginPath(); G.moveTo(vx + rw / 2 - 12, vy - rh / 2); G.lineTo(vx + rw / 2 - 34, vy + rh / 2); G.stroke();
      }
    }
  } else if (arch === 'metro_tunnel') {
    const drift = (t * 0.44) % 1;
    for (let i = 0; i < 10; i++) {
      const s = Math.pow((i + drift) / 10, 1.5);
      const rw = lerp(W * 0.14 / P.depth, W * 1.18, s), rh = lerp(H * 0.14 / P.depth, H * 1.10, s);
      G.strokeStyle = i % 3 === 0 ? T.primary : T.wire;
      G.globalAlpha = lerp(0.12, 0.58, s);
      G.beginPath(); G.ellipse(vx, vy, rw * 0.54, rh * 0.56, 0, Math.PI * 0.85, Math.PI * 2.15); G.stroke();
    }
    G.strokeStyle = T.secondary; G.globalAlpha = 0.42; G.lineWidth = 2;
    G.beginPath(); G.moveTo(vx - 16, vy + 24); G.lineTo(W * 0.18, H); G.moveTo(vx + 16, vy + 24); G.lineTo(W * 0.82, H); G.stroke();
  } else if (arch === 'empty_room') {
    drawPerspectiveRoom(vx, vy, bw, bh, 0.9, P.grid);
    const wx = bx + bw * 0.12, wy = by + bh * 0.10, ww = bw * 0.18, wh = bh * 0.26;
    G.strokeStyle = T.wire; G.strokeRect(wx, wy, ww, wh);
    G.beginPath(); G.moveTo(wx + ww/2, wy); G.lineTo(wx + ww/2, wy + wh); G.moveTo(wx, wy + wh/2); G.lineTo(wx + ww, wy + wh/2); G.stroke();
    const dx = bx + bw + (W - (bx + bw)) * 0.22, dw = Math.max(40, (W - (bx + bw)) * 0.58);
    const dy = by + bh * 0.08, dh = bh * 1.12;
    G.strokeStyle = 'rgba(248,250,252,0.74)'; G.lineWidth = 2.2; G.strokeRect(dx, dy, dw, dh);
    const open = 0.12 + 0.18 * easeInOut(p);
    G.fillStyle = T.glow; G.globalAlpha = 0.22; G.fillRect(dx, dy, dw * (1 - open), dh); G.globalAlpha = 1;
    G.fillStyle = T.primary; G.fillRect(dx + dw * 0.12, dy + dh * 0.52, 16, 4);
  } else if (arch === 'midnight_lounge') {
    drawPerspectiveRoom(vx, vy, bw, bh, 0.85, P.grid);
    [0.34, 0.66].forEach(u => {
      const lx = bx + bw * u;
      G.strokeStyle = T.wire; G.beginPath(); G.moveTo(lx, 0); G.lineTo(lx, by + bh * 0.14); G.stroke();
      const rg = G.createRadialGradient(lx, by + bh * 0.16, 4, lx, by + bh * 0.18, bw * 0.18);
      rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
      G.fillStyle = rg; G.beginPath(); G.arc(lx, by + bh * 0.18, bw * 0.18, 0, Math.PI*2); G.fill();
      G.strokeStyle = T.primary; G.beginPath(); G.arc(lx, by + bh * 0.15, 14, Math.PI, 0); G.stroke();
    });
    const sx = bx * 0.14, sy = by * 0.9, sw = Math.max(40, bx * 0.62), sh = bh * 0.86;
    G.strokeStyle = T.secondary; G.lineWidth = 2; G.shadowColor = T.secondary; G.shadowBlur = 12;
    G.strokeRect(sx, sy, sw, sh); G.shadowBlur = 0;
    G.strokeStyle = T.wire;
    G.strokeRect(vx - bw * 0.26, by + bh - 26, bw * 0.52, 26);
  } else if (arch === 'cafe_night') {
    drawPerspectiveRoom(vx, vy, bw, bh, 0.78, P.grid);
    for (let i = 0; i < 3; i++) {
      const lx = bx + bw * (0.24 + i * 0.26);
      const ly = by + bh * (0.16 + (i % 2) * 0.08);
      G.strokeStyle = T.wire; G.beginPath(); G.moveTo(lx, 0); G.lineTo(lx, ly); G.stroke();
      G.strokeStyle = T.primary; G.beginPath(); G.arc(lx, ly + 8, 12, Math.PI, 0); G.stroke();
      const lg = G.createRadialGradient(lx, ly + 12, 2, lx, ly + 12, 85);
      lg.addColorStop(0, T.glow); lg.addColorStop(1, 'rgba(0,0,0,0)');
      G.fillStyle = lg; G.beginPath(); G.arc(lx, ly + 12, 85, 0, Math.PI * 2); G.fill();
    }
    const ty = by + bh + 52;
    G.strokeStyle = 'rgba(248,250,252,0.56)';
    G.beginPath(); G.ellipse(vx, ty, bw * 0.22, 16, 0, 0, Math.PI * 2); G.stroke();
    G.beginPath(); G.moveTo(vx, ty + 16); G.lineTo(vx, H * 0.90); G.stroke();
    // Ly cà phê nhỏ trên bàn
    G.strokeStyle = T.primary; G.strokeRect(vx - 12, ty - 22, 24, 18);
    const st = Math.sin(t * 2.5) * 6;
    G.globalAlpha = 0.45; G.beginPath(); G.moveTo(vx - 4, ty - 26); G.quadraticCurveTo(vx + st, ty - 42, vx - 2, ty - 54); G.stroke();
    G.globalAlpha = 1;
  } else if (arch === 'bus_stop') {
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    for (let i = 0; i < 11; i++) {
      const rx = (i / 11) * W + 12, rw = W * 0.056, rh = H * (0.09 + ((i * 37) % 12) * 0.015);
      G.strokeStyle = T.wire_dim; G.strokeRect(rx, horizon - rh, rw, rh);
    }
    const shw = IS_VERT ? W * 0.78 : W * 0.48, shh = IS_VERT ? H * 0.24 : H * 0.36;
    const shx = vx - shw / 2, shy = horizon - shh * 0.72;
    G.strokeStyle = 'rgba(248,250,252,0.68)'; G.lineWidth = 2.0;
    G.beginPath(); G.moveTo(shx - 20, shy); G.lineTo(shx + shw + 20, shy); G.stroke();
    G.beginPath(); G.moveTo(shx, shy); G.lineTo(shx, horizon + 40); G.moveTo(shx + shw, shy); G.lineTo(shx + shw, horizon + 40); G.stroke();
    G.strokeRect(shx + shw * 0.16, horizon - 20, shw * 0.68, 20);
    [0.2, 0.5, 0.8].forEach(u => {
      G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 10;
      G.beginPath(); G.arc(shx + shw * u, shy + 10, 3.5, 0, Math.PI * 2); G.fill();
    });
    G.shadowBlur = 0;
  } else if (arch === 'street_corner') {
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    G.strokeStyle = T.wire;
    G.strokeRect(W * 0.10, horizon - H * 0.28, W * 0.34, H * 0.28);
    G.strokeStyle = T.secondary;
    G.strokeRect(W * 0.14, horizon - H * 0.22, W * 0.26, H * 0.10);
    // Đèn đường & vạch sang đường
    G.strokeStyle = 'rgba(248,250,252,0.66)';
    G.beginPath(); G.moveTo(W * 0.78, horizon + 48); G.lineTo(W * 0.78, horizon - H * 0.30); G.lineTo(W * 0.68, horizon - H * 0.30); G.stroke();
    const lg = G.createRadialGradient(W * 0.68, horizon - H * 0.29, 3, W * 0.68, horizon - H * 0.29, 120);
    lg.addColorStop(0, T.glow); lg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = lg; G.beginPath(); G.arc(W * 0.68, horizon - H * 0.29, 120, 0, Math.PI * 2); G.fill();
    G.strokeStyle = T.wire_dim;
    for (let i = 0; i < 6; i++) G.strokeRect(W * 0.24 + i * W * 0.09, horizon + 36, W * 0.055, 16);
  } else if (arch === 'park_lamps') {
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, horizon); G.lineTo(W, horizon); G.stroke();
    [0.20, 0.50, 0.80].forEach((u, idx) => {
      const lx = W * u, topY = horizon - H * (idx === 1 ? 0.22 : 0.28);
      G.strokeStyle = 'rgba(248,250,252,0.65)'; G.lineWidth = 2;
      G.beginPath(); G.moveTo(lx, horizon + 46); G.lineTo(lx, topY); G.stroke();
      const lg = G.createRadialGradient(lx, topY, 4, lx, topY, 92);
      lg.addColorStop(0, T.glow); lg.addColorStop(1, 'rgba(0,0,0,0)');
      G.fillStyle = lg; G.beginPath(); G.arc(lx, topY, 92, 0, Math.PI * 2); G.fill();
      G.fillStyle = T.primary; G.beginPath(); G.arc(lx, topY, 4.5, 0, Math.PI * 2); G.fill();
    });
    // Ghế đá công viên
    G.strokeStyle = T.wire; G.strokeRect(vx - 78, horizon + 20, 156, 12);
    G.strokeRect(vx - 70, horizon + 32, 10, 22); G.strokeRect(vx + 60, horizon + 32, 10, 22);
  } else if (arch === 'rooftop') {
    for (let i = 0; i <= 14; i++) {
      G.strokeStyle = T.wire_dim;
      G.beginPath(); G.moveTo(vx, horizon - H * 0.16); G.lineTo((i / 14) * W, H); G.stroke();
    }
    for (let i = 0; i < 16; i++) {
      const bx2 = i * (W / 16) + 8, bw2 = W / 18, bh2 = H * (0.08 + ((i * 53) % 13) * 0.017);
      G.strokeStyle = T.wire; G.strokeRect(bx2, horizon - bh2, bw2, bh2);
    }
    G.strokeStyle = 'rgba(248,250,252,0.55)'; G.lineWidth = 2;
    G.beginPath(); G.moveTo(0, horizon + 46); G.lineTo(W, horizon + 46); G.stroke();
  } else if (arch === 'balcony_city') {
    for (let i = 0; i < 14; i++) {
      const bx2 = i * (W / 14) + 10, bh2 = H * (0.10 + ((i * 41) % 11) * 0.022);
      G.strokeStyle = i % 3 === 0 ? T.secondary : T.wire_dim;
      G.strokeRect(bx2, horizon - bh2, W / 17, bh2);
    }
    // Lan can ban công kính phía trước
    const ry = IS_VERT ? H * 0.68 : H * 0.70;
    G.strokeStyle = 'rgba(248,250,252,0.72)'; G.lineWidth = 2.4;
    G.beginPath(); G.moveTo(0, ry); G.lineTo(W, ry); G.stroke();
    G.strokeStyle = T.wire_dim; G.lineWidth = 1.4;
    for (let i = 1; i < 12; i++) {
      G.beginPath(); G.moveTo(i * W / 12, ry); G.lineTo(i * W / 12, H * 0.90); G.stroke();
    }
  } else if (arch === 'bridge_overpass') {
    for (let i = 0; i < 16; i++) {
      const bx2 = i * (W / 16) + 8, bh2 = H * (0.06 + ((i * 29) % 9) * 0.015);
      G.strokeStyle = T.wire_dim; G.strokeRect(bx2, horizon - bh2, W / 20, bh2);
    }
    G.strokeStyle = T.primary; G.lineWidth = 2.2;
    G.beginPath(); G.moveTo(0, horizon - H * 0.18); G.quadraticCurveTo(vx, horizon + H * 0.08, W, horizon - H * 0.18); G.stroke();
    for (let i = 1; i < 14; i++) {
      const x = (i / 14) * W;
      G.strokeStyle = T.wire; G.lineWidth = 1.2;
      G.beginPath(); G.moveTo(x, horizon - H * 0.14); G.lineTo(x, horizon + 44); G.stroke();
    }
    G.strokeStyle = 'rgba(248,250,252,0.58)'; G.lineWidth = 2;
    G.beginPath(); G.moveTo(0, horizon + 46); G.lineTo(W, horizon + 46); G.stroke();
  } else if (arch === 'spiral_stairs') {
    for (let i = 0; i < 18; i++) {
      const u = i / 18, ang = u * Math.PI * 2.5 + t * 0.28;
      const r = lerp(Math.min(W, H) * 0.08, Math.min(W, H) * 0.42, u);
      const sx = vx + Math.cos(ang) * r, sy = vy + Math.sin(ang) * r * 0.62 - (u - 0.5) * H * 0.32;
      G.strokeStyle = i % 3 === 0 ? T.primary : T.wire; G.globalAlpha = 0.26 + 0.54 * u;
      G.strokeRect(sx - 24 * (0.5 + u), sy - 8, 48 * (0.5 + u), 14);
    }
    G.globalAlpha = 1;
  } else if (arch === 'library') {
    drawPerspectiveRoom(vx, vy, bw * 0.9, bh, 0.78, P.grid);
    for (const side of [-1, 1]) {
      for (let r = 0; r < 5; r++) {
        const y1 = by + bh * (0.14 + r * 0.18), y2 = lerp(0, H, 0.14 + r * 0.18);
        G.strokeStyle = r % 2 === 0 ? T.primary : T.wire_dim;
        G.globalAlpha = 0.45;
        G.beginPath(); G.moveTo(side < 0 ? bx : bx + bw * 0.9, y1); G.lineTo(side < 0 ? 0 : W, y2); G.stroke();
      }
    }
    G.globalAlpha = 1;
  } else if (arch === 'hospital_corridor') {
    drawPerspectiveRoom(vx, vy, bw * 0.76, bh, 0.85, P.grid);
    // Đèn trần dài lạnh
    for (let i = 0; i < 4; i++) {
      const u = (i + (t * 0.22) % 1) / 4;
      const y = lerp(by, 12, u);
      const lw = lerp(26, 220, u);
      G.strokeStyle = T.secondary; G.lineWidth = 2.6;
      G.beginPath(); G.moveTo(vx - lw / 2, y); G.lineTo(vx + lw / 2, y); G.stroke();
    }
    // Ký hiệu dấu cộng nhẹ phía cuối
    G.strokeStyle = T.secondary; G.globalAlpha = 0.45;
    G.strokeRect(vx - 6, vy - 18, 12, 36); G.strokeRect(vx - 18, vy - 6, 36, 12);
    G.globalAlpha = 1;
  } else if (arch === 'underground_garage') {
    drawPerspectiveRoom(vx, vy, bw * 1.05, bh * 0.82, 0.82, P.grid);
    // Cột bê tông hai bên
    [0.18, 0.34, 0.66, 0.82].forEach(u => {
      const cx2 = W * u;
      G.strokeStyle = T.wire; G.strokeRect(cx2 - 18, H * 0.14, 36, H * 0.72);
      G.strokeStyle = T.primary; G.fillStyle = T.primary; G.globalAlpha = 0.22;
      G.fillRect(cx2 - 18, H * 0.62, 36, 10); G.globalAlpha = 1;
    });
  } else if (arch === 'train_station') {
    const hz = H * 0.54;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, hz); G.lineTo(W, hz); G.stroke();
    G.strokeStyle = T.wire; G.lineWidth = 2;
    G.beginPath(); G.moveTo(vx - 14, hz); G.lineTo(vx - W * 0.32, H); G.moveTo(vx + 14, hz); G.lineTo(vx + W * 0.32, H); G.stroke();
    for (let i = 0; i < 9; i++) {
      const u = (i + (t * 0.55) % 1) / 9, y = lerp(hz, H, u * u);
      G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(vx - lerp(18, W * 0.42, u * u), y); G.lineTo(vx + lerp(18, W * 0.42, u * u), y); G.stroke();
    }
    // Mái vòm sân ga
    G.strokeStyle = T.primary; G.globalAlpha = 0.36;
    G.beginPath(); G.moveTo(W * 0.06, hz - H * 0.24); G.lineTo(vx, hz - H * 0.06); G.lineTo(W * 0.94, hz - H * 0.24); G.stroke();
    G.globalAlpha = 1;
  } else if (arch === 'star_road') {
    const hz = H * 0.52;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, hz); G.lineTo(W, hz); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 2.4;
    G.beginPath(); G.moveTo(vx - 10, hz); G.lineTo(vx - W * 0.42, H); G.moveTo(vx + 10, hz); G.lineTo(vx + W * 0.42, H); G.stroke();
    for (let i = 0; i < 8; i++) {
      const u = (i + (t * 0.45) % 1) / 8, y = lerp(hz, H, u * u);
      G.fillStyle = T.primary; G.fillRect(vx - 2, y, 4, lerp(4, 24, u));
    }
  } else if (arch === 'pier_fog') {
    const hz = H * 0.54;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, hz); G.lineTo(W, hz); G.stroke();
    // Mặt cầu gỗ dài hút về chân trời
    G.strokeStyle = T.wire; G.lineWidth = 2;
    G.beginPath(); G.moveTo(vx - 24, hz); G.lineTo(vx - W * 0.28, H); G.moveTo(vx + 24, hz); G.lineTo(vx + W * 0.28, H); G.stroke();
    for (let i = 1; i < 8; i++) {
      const u = i / 8, y = lerp(hz, H, u * u), hw = lerp(24, W * 0.28, u * u);
      G.strokeStyle = T.secondary; G.globalAlpha = 0.45;
      G.beginPath(); G.moveTo(vx - hw, y); G.lineTo(vx - hw, y - 16 * u); G.moveTo(vx + hw, y); G.lineTo(vx + hw, y - 16 * u); G.stroke();
    }
    G.globalAlpha = 1;
  } else if (arch === 'night_beach') {
    const hz = H * 0.54;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, hz); G.lineTo(W, hz); G.stroke();
    G.strokeStyle = T.primary; G.beginPath(); G.arc(W * 0.78, H * 0.24, 34, 0, Math.PI * 2); G.stroke();
    for (let r = 0; r < 8; r++) {
      const u = (r + (t * 0.3) % 1) / 8, y = lerp(hz, H, u * u);
      G.strokeStyle = r % 2 === 0 ? T.secondary : T.wire_dim;
      G.beginPath();
      for (let x = 0; x <= W; x += 36) {
        const yy = y + Math.sin(x * 0.015 + t * 2 + r) * 5;
        if (x === 0) G.moveTo(x, yy); else G.lineTo(x, yy);
      }
      G.stroke();
    }
  } else if (arch === 'rain_window') {
    const wx = vx - bw * 0.46, wy = vy - bh * 0.46, ww = bw * 0.92, wh = bh * 0.92;
    G.strokeStyle = T.secondary; G.lineWidth = 2; G.shadowColor = T.secondary; G.shadowBlur = 10;
    G.strokeRect(wx, wy, ww, wh); G.shadowBlur = 0;
    G.beginPath(); G.moveTo(wx + ww * 0.5, wy); G.lineTo(wx + ww * 0.5, wy + wh); G.moveTo(wx, wy + wh * 0.55); G.lineTo(wx + ww, wy + wh * 0.55); G.stroke();
    for (let i = 0; i < 16; i++) {
      const rx = wx + ((i * 53.7) % ww);
      const ry = wy + ((i * 41.3 + t * 140) % wh);
      G.strokeStyle = 'rgba(186,230,253,0.42)';
      G.beginPath(); G.moveTo(rx, ry); G.lineTo(rx - 4, ry + 18); G.stroke();
    }
  } else if (arch === 'bamboo_wind') {
    for (let i = 0; i < 12; i++) {
      const bx2 = (i / 11) * W, sway = Math.sin(t * 1.4 + i) * 14;
      G.strokeStyle = i % 3 === 0 ? T.primary : T.wire;
      G.beginPath(); G.moveTo(bx2, H); G.quadraticCurveTo(bx2 + sway, H * 0.5, bx2 + sway * 1.6, 0); G.stroke();
    }
  } else if (arch === 'starlit_hill') {
    G.strokeStyle = T.primary; G.lineWidth = 2.2;
    G.beginPath(); G.moveTo(0, H * 0.72); G.quadraticCurveTo(vx, H * 0.48, W, H * 0.76); G.stroke();
    G.strokeStyle = T.wire_dim;
    G.beginPath(); G.arc(W * 0.78, H * 0.24, 34, 0, Math.PI * 2); G.stroke();
    G.beginPath(); G.moveTo(0, H * 0.80); G.quadraticCurveTo(vx * 0.65, H * 0.62, W, H * 0.84); G.stroke();
  } else if (arch === 'stage_spotlight') {
    const floorY = IS_VERT ? H * 0.72 : H * 0.76;
    const rg = G.createRadialGradient(vx, 0, 12, vx, floorY, W * 0.45);
    rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg;
    G.beginPath(); G.moveTo(vx - 60, 0); G.lineTo(vx + 60, 0); G.lineTo(vx + W * 0.34, floorY); G.lineTo(vx - W * 0.34, floorY); G.closePath(); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 1.6;
    G.beginPath(); G.ellipse(vx, floorY, W * 0.28, H * 0.06, 0, 0, Math.PI * 2); G.stroke();
  } else if (arch === 'cinema_empty') {
    const floorY = IS_VERT ? H * 0.68 : H * 0.72;
    G.strokeStyle = T.secondary; G.lineWidth = 2;
    G.strokeRect(vx - W * 0.32, H * 0.16, W * 0.64, H * 0.34);
    for (let r = 0; r < 3; r++) for (let c = 0; c < 8; c++) {
      G.strokeStyle = r === 0 ? T.wire : T.wire_dim;
      G.strokeRect(W * 0.14 + c * W * 0.095, floorY + 18 + r * 30, W * 0.065, 18);
    }
  } else if (arch === 'studio_mic') {
    const floorY = H * 0.78;
    // Sóng âm tròn sau micro
    for (let i = 1; i <= 4; i++) {
      const r = i * 48 + Math.sin(t * 2.4 + i) * 8;
      G.strokeStyle = T.secondary; G.globalAlpha = 0.28 - i * 0.05;
      G.beginPath(); G.arc(vx, vy, r, 0, Math.PI * 2); G.stroke();
    }
    G.globalAlpha = 1;
    // Giá treo micro
    G.strokeStyle = T.primary; G.lineWidth = 2.4;
    G.beginPath(); G.moveTo(vx, floorY); G.lineTo(vx, vy + 36); G.stroke();
    drawRoundRect(vx - 18, vy - 26, 36, 56, 18); G.stroke();
    // Khung tiêu âm hai bên
    G.strokeStyle = T.wire_dim;
    G.strokeRect(W * 0.08, H * 0.22, W * 0.12, H * 0.44);
    G.strokeRect(W * 0.80, H * 0.22, W * 0.12, H * 0.44);
  } else if (arch === 'midnight_desk') {
    drawPerspectiveRoom(vx, vy, bw, bh, 0.78, P.grid);
    const ty = IS_VERT ? H * 0.72 : H * 0.74;
    G.strokeStyle = 'rgba(248,250,252,0.58)'; G.lineWidth = 2;
    G.strokeRect(vx - W * 0.28, ty, W * 0.56, 12);
    G.beginPath(); G.moveTo(vx - W * 0.24, ty + 12); G.lineTo(vx - W * 0.24, H); G.moveTo(vx + W * 0.24, ty + 12); G.lineTo(vx + W * 0.24, H); G.stroke();
    G.strokeStyle = T.secondary; G.strokeRect(vx - 72, ty - 84, 144, 82);
  } else if (arch === 'atelier_canvas') {
    drawPerspectiveRoom(vx, vy, bw, bh, 0.72, P.grid);
    const ex = W * 0.72, ey = H * 0.54;
    G.strokeStyle = T.primary; G.lineWidth = 2.2;
    G.beginPath(); G.moveTo(ex, ey - 90); G.lineTo(ex - 48, ey + 110); G.moveTo(ex, ey - 90); G.lineTo(ex + 48, ey + 110); G.stroke();
    G.strokeStyle = 'rgba(248,250,252,0.72)'; G.strokeRect(ex - 46, ey - 60, 92, 108);
    // Giá tranh tựa tường trái
    G.strokeStyle = T.wire; G.strokeRect(W * 0.10, H * 0.48, 86, 118); G.strokeRect(W * 0.14, H * 0.52, 74, 102);

  // ==================== 16 HỌ KIẾN TRÚC HOÀN TOÀN MỚI ====================
  } else if (arch === 'lighthouse_cliff') {
    const hz = H * 0.62;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, hz); G.lineTo(W, hz); G.stroke();
    // Vách đá bên phải
    const lx = W * 0.78;
    G.strokeStyle = T.wire; G.lineWidth = 2;
    G.beginPath(); G.moveTo(W * 0.58, H); G.lineTo(W * 0.68, hz + 12); G.lineTo(W * 0.90, hz + 6); G.lineTo(W, H * 0.84); G.stroke();
    // Tháp hải đăng
    G.beginPath(); G.moveTo(lx - 26, hz + 8); G.lineTo(lx - 14, hz - H * 0.28); G.lineTo(lx + 14, hz - H * 0.28); G.lineTo(lx + 26, hz + 8); G.stroke();
    G.strokeStyle = T.primary; G.strokeRect(lx - 18, hz - H * 0.32, 36, H * 0.04);
    // Chùm sáng xoay quét ngang bầu trời
    const sw = Math.sin(t * 0.7) * 0.22;
    const bg = G.createLinearGradient(lx, hz - H * 0.30, W * 0.10, hz - H * 0.24 + Math.sin(sw) * 200);
    bg.addColorStop(0, T.glow); bg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = bg;
    G.beginPath(); G.moveTo(lx, hz - H * 0.30); G.lineTo(0, hz - H * 0.44 + sw * 320); G.lineTo(0, hz - H * 0.14 + sw * 320); G.closePath(); G.fill();
  } else if (arch === 'mountain_pass') {
    // 3 lớp núi chồng chiều sâu + cung đèo uốn lượn
    G.strokeStyle = T.wire_dim;
    G.beginPath(); G.moveTo(0, H * 0.58); G.lineTo(W * 0.24, H * 0.30); G.lineTo(W * 0.48, H * 0.52); G.lineTo(W * 0.76, H * 0.26); G.lineTo(W, H * 0.54); G.stroke();
    G.strokeStyle = T.wire;
    G.beginPath(); G.moveTo(0, H * 0.68); G.lineTo(W * 0.34, H * 0.42); G.lineTo(W * 0.66, H * 0.62); G.lineTo(W, H * 0.40); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 2.2;
    G.beginPath(); G.moveTo(W * 0.46, H * 0.52); G.bezierCurveTo(W * 0.76, H * 0.64, W * 0.12, H * 0.76, W * 0.48, H); G.stroke();
  } else if (arch === 'clock_tower') {
    const cx2 = vx, cy2 = IS_VERT ? H * 0.38 : H * 0.36, r = Math.min(W, H) * 0.22;
    G.strokeStyle = T.wire; G.lineWidth = 2;
    G.strokeRect(cx2 - r * 1.15, cy2 - r * 1.15, r * 2.3, H - (cy2 - r * 1.15));
    G.strokeStyle = T.primary; G.lineWidth = 2.6;
    G.beginPath(); G.arc(cx2, cy2, r, 0, Math.PI * 2); G.stroke();
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      G.beginPath(); G.moveTo(cx2 + Math.cos(a) * r * 0.84, cy2 + Math.sin(a) * r * 0.84); G.lineTo(cx2 + Math.cos(a) * r * 0.96, cy2 + Math.sin(a) * r * 0.96); G.stroke();
    }
    const ma = t * 0.35 - Math.PI / 2, ha = t * 0.04 - Math.PI / 3;
    G.strokeStyle = T.secondary;
    G.beginPath(); G.moveTo(cx2, cy2); G.lineTo(cx2 + Math.cos(ma) * r * 0.70, cy2 + Math.sin(ma) * r * 0.70); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 3.2;
    G.beginPath(); G.moveTo(cx2, cy2); G.lineTo(cx2 + Math.cos(ha) * r * 0.46, cy2 + Math.sin(ha) * r * 0.46); G.stroke();
  } else if (arch === 'cathedral_arch') {
    for (let i = 0; i < 5; i++) {
      const u = i / 4;
      const aw = lerp(W * 0.22, W * 0.86, u), ah = lerp(H * 0.36, H * 0.88, u);
      G.strokeStyle = i === 0 ? T.primary : T.wire;
      G.globalAlpha = lerp(0.65, 0.24, u);
      G.beginPath(); G.moveTo(vx - aw / 2, H * 0.92); G.lineTo(vx - aw / 2, H * 0.92 - ah * 0.56);
      G.quadraticCurveTo(vx - aw / 2, H * 0.92 - ah, vx, H * 0.92 - ah);
      G.quadraticCurveTo(vx + aw / 2, H * 0.92 - ah, vx + aw / 2, H * 0.92 - ah * 0.56);
      G.lineTo(vx + aw / 2, H * 0.92); G.stroke();
    }
    G.globalAlpha = 1;
    // Tia sáng xiên từ đỉnh vòm
    const sg = G.createLinearGradient(vx, H * 0.14, vx, H * 0.88);
    sg.addColorStop(0, T.glow); sg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = sg; G.beginPath(); G.moveTo(vx - 30, H * 0.14); G.lineTo(vx + 30, H * 0.14); G.lineTo(vx + 160, H * 0.92); G.lineTo(vx - 160, H * 0.92); G.closePath(); G.fill();
  } else if (arch === 'rain_alley') {
    // Hẻm nhỏ hai dãy nhà cao hút về cuối ngõ
    for (const side of [-1, 1]) {
      G.strokeStyle = T.wire; G.lineWidth = 2;
      G.beginPath(); G.moveTo(side < 0 ? 0 : W, H * 0.08); G.lineTo(vx + side * 62, H * 0.42);
      G.lineTo(vx + side * 62, H * 0.66); G.lineTo(side < 0 ? 0 : W, H * 0.94); G.stroke();
      for (let k = 1; k <= 4; k++) {
        const u = k / 5;
        const x = lerp(side < 0 ? 0 : W, vx + side * 62, u);
        const yTop = lerp(H * 0.08, H * 0.42, u), yBot = lerp(H * 0.94, H * 0.66, u);
        G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(x, yTop); G.lineTo(x, yBot); G.stroke();
        if (k % 2 === 0) {
          G.fillStyle = T.primary; G.globalAlpha = 0.35;
          G.fillRect(x - 10, (yTop + yBot) * 0.44, 18, 22); G.globalAlpha = 1;
        }
      }
    }
    // Dây điện vắt ngang hẻm
    G.strokeStyle = T.wire_dim;
    G.beginPath(); G.moveTo(0, H * 0.24); G.quadraticCurveTo(vx, H * 0.34, W, H * 0.22); G.stroke();
    G.beginPath(); G.moveTo(0, H * 0.30); G.quadraticCurveTo(vx, H * 0.40, W, H * 0.28); G.stroke();
  } else if (arch === 'airport_gate') {
    // Khung kính lớn nhìn ra đường băng + bảng số cửa
    G.strokeStyle = T.wire; G.lineWidth = 2;
    for (let i = 0; i <= 6; i++) {
      const gx = i * W / 6;
      G.beginPath(); G.moveTo(gx, H * 0.14); G.lineTo(gx, H * 0.66); G.stroke();
    }
    G.beginPath(); G.moveTo(0, H * 0.66); G.lineTo(W, H * 0.66); G.stroke();
    // Đèn đường băng hút xa
    for (let i = 0; i < 6; i++) {
      const u = (i + 0.5) / 6;
      G.fillStyle = i % 2 === 0 ? T.primary : T.secondary;
      G.beginPath(); G.arc(lerp(W * 0.20, vx, u * 0.9), lerp(H * 0.62, H * 0.50, u), 3.5, 0, Math.PI * 2); G.fill();
    }
    // Máy bay nét mảnh đậu ngoài kính
    G.strokeStyle = T.secondary;
    G.beginPath(); G.moveTo(W * 0.62, H * 0.44); G.lineTo(W * 0.78, H * 0.42); G.lineTo(W * 0.80, H * 0.36); G.stroke();
  } else if (arch === 'ferris_wheel') {
    const wx = W * 0.70, wy = H * 0.44, wr = Math.min(W, H) * 0.26;
    G.strokeStyle = T.secondary; G.lineWidth = 2.2;
    G.beginPath(); G.arc(wx, wy, wr, 0, Math.PI * 2); G.stroke();
    G.strokeStyle = T.wire_dim; G.beginPath(); G.arc(wx, wy, wr * 0.72, 0, Math.PI * 2); G.stroke();
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 + t * 0.14;
      const gx = wx + Math.cos(a) * wr, gy = wy + Math.sin(a) * wr;
      G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(wx, wy); G.lineTo(gx, gy); G.stroke();
      G.fillStyle = i % 2 === 0 ? T.primary : T.pink;
      G.beginPath(); G.arc(gx, gy, 5, 0, Math.PI * 2); G.fill();
    }
    G.strokeStyle = T.wire; G.lineWidth = 2.5;
    G.beginPath(); G.moveTo(wx, wy); G.lineTo(wx - wr * 0.55, H * 0.84); G.moveTo(wx, wy); G.lineTo(wx + wr * 0.55, H * 0.84); G.stroke();
  } else if (arch === 'sky_bridge') {
    const y1 = H * 0.34, y2 = H * 0.54;
    G.strokeStyle = T.wire; G.lineWidth = 2.2;
    G.strokeRect(0, 0, W * 0.16, H); G.strokeRect(W * 0.84, 0, W * 0.16, H);
    // Cầu kính bắc ngang trên cao
    G.strokeStyle = T.secondary; G.lineWidth = 2.5;
    G.strokeRect(W * 0.16, y1, W * 0.68, y2 - y1);
    G.strokeStyle = T.wire_dim; G.lineWidth = 1.3;
    for (let i = 1; i < 8; i++) {
      const bx2 = W * 0.16 + i * (W * 0.68 / 8);
      G.beginPath(); G.moveTo(bx2, y1); G.lineTo(bx2, y2); G.stroke();
    }
    for (let i = 0; i < 10; i++) {
      G.fillStyle = i % 3 === 0 ? T.primary : T.wire_dim;
      G.globalAlpha = 0.25; G.fillRect(W * 0.22 + i * W * 0.06, H * 0.72 + (i % 3) * 18, 12, 6);
    }
    G.globalAlpha = 1;
  } else if (arch === 'desert_dunes') {
    G.strokeStyle = T.primary; G.lineWidth = 2;
    G.beginPath(); G.moveTo(0, H * 0.68); G.quadraticCurveTo(W * 0.28, H * 0.48, W * 0.58, H * 0.66); G.quadraticCurveTo(W * 0.82, H * 0.52, W, H * 0.64); G.stroke();
    G.strokeStyle = T.wire;
    G.beginPath(); G.moveTo(0, H * 0.78); G.quadraticCurveTo(W * 0.42, H * 0.58, W, H * 0.80); G.stroke();
    G.strokeStyle = T.wire_dim;
    G.beginPath(); G.moveTo(0, H * 0.88); G.quadraticCurveTo(W * 0.66, H * 0.72, W, H * 0.90); G.stroke();
    G.strokeStyle = T.primary; G.beginPath(); G.arc(W * 0.24, H * 0.26, 38, 0, Math.PI * 2); G.stroke();
  } else if (arch === 'forest_path') {
    const hz = H * 0.56;
    G.strokeStyle = T.primary; G.lineWidth = 2;
    G.beginPath(); G.moveTo(vx - 16, hz); G.lineTo(vx - W * 0.30, H); G.moveTo(vx + 16, hz); G.lineTo(vx + W * 0.30, H); G.stroke();
    for (let i = 0; i < 10; i++) {
      const side = i % 2 === 0 ? -1 : 1, d = Math.floor(i / 2) / 5;
      const tx = vx + side * lerp(W * 0.09, W * 0.44, d);
      const baseY = lerp(hz + 10, H * 0.94, d), th = lerp(90, 320, d);
      G.strokeStyle = d > 0.5 ? T.wire : T.wire_dim;
      G.beginPath(); G.moveTo(tx, baseY); G.lineTo(tx, baseY - th); G.stroke();
      for (let b = 0; b < 3; b++) {
        const by2 = baseY - th * (0.45 + b * 0.18), bw2 = lerp(18, 62, d) * (1 - b * 0.24);
        G.beginPath(); G.moveTo(tx - bw2, by2 + 24); G.lineTo(tx, by2); G.lineTo(tx + bw2, by2 + 24); G.stroke();
      }
    }
  } else if (arch === 'lake_dock') {
    const hz = H * 0.56;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, hz); G.lineTo(W, hz); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 2;
    G.beginPath(); G.moveTo(0, hz); G.quadraticCurveTo(W * 0.28, hz - 90, W * 0.55, hz); G.quadraticCurveTo(W * 0.80, hz - 65, W, hz); G.stroke();
    // Cầu gỗ giữa mặt hồ phẳng
    G.strokeStyle = T.wire;
    G.beginPath(); G.moveTo(vx - 18, hz + 10); G.lineTo(vx - W * 0.18, H); G.moveTo(vx + 18, hz + 10); G.lineTo(vx + W * 0.18, H); G.stroke();
    for (let i = 1; i <= 7; i++) {
      const u = i / 7, y = lerp(hz + 10, H, u * u), hw = lerp(18, W * 0.18, u * u);
      G.beginPath(); G.moveTo(vx - hw, y); G.lineTo(vx + hw, y); G.stroke();
    }
    // Gợn nước nhẹ
    G.strokeStyle = T.secondary; G.globalAlpha = 0.28;
    for (let i = 0; i < 4; i++) {
      G.beginPath(); G.ellipse(W * (0.20 + i * 0.22), hz + 34 + i * 24, 48 + Math.sin(t + i) * 10, 6, 0, 0, Math.PI * 2); G.stroke();
    }
    G.globalAlpha = 1;
  } else if (arch === 'pagoda_courtyard') {
    // Mái ngói cong Việt Nam & cột tam quan
    const ry = H * 0.34;
    G.strokeStyle = T.primary; G.lineWidth = 2.4;
    G.beginPath(); G.moveTo(vx - W * 0.34, ry + 32); G.quadraticCurveTo(vx, ry - 48, vx + W * 0.34, ry + 32); G.stroke();
    G.beginPath(); G.moveTo(vx - W * 0.26, ry + 78); G.quadraticCurveTo(vx, ry + 18, vx + W * 0.26, ry + 78); G.stroke();
    G.strokeStyle = T.wire; G.lineWidth = 2;
    [-0.22, -0.08, 0.08, 0.22].forEach(u => {
      G.beginPath(); G.moveTo(vx + W * u, ry + 70); G.lineTo(vx + W * u, H * 0.80); G.stroke();
    });
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(0, H * 0.80); G.lineTo(W, H * 0.80); G.stroke();
    // Trăng tròn sau mái chùa
    G.strokeStyle = T.primary; G.globalAlpha = 0.55;
    G.beginPath(); G.arc(W * 0.78, H * 0.20, 38, 0, Math.PI * 2); G.stroke();
    G.globalAlpha = 1;
  } else if (arch === 'observatory_dome') {
    const r = Math.min(W, H) * 0.44;
    G.strokeStyle = T.wire; G.lineWidth = 2;
    G.beginPath(); G.arc(vx, H * 0.76, r, Math.PI, 0); G.stroke();
    // Khe mở ngắm sao
    G.strokeStyle = T.primary; G.lineWidth = 2.4;
    G.beginPath(); G.moveTo(vx - 38, H * 0.76 - r + 14); G.lineTo(vx - 90, H * 0.76); G.moveTo(vx + 38, H * 0.76 - r + 14); G.lineTo(vx + 90, H * 0.76); G.stroke();
    // Kính thiên văn nghiêng
    G.strokeStyle = T.secondary; G.lineWidth = 3;
    G.beginPath(); G.moveTo(vx, H * 0.68); G.lineTo(vx + 72, H * 0.36); G.stroke();
    // Đường kinh vĩ trên mái vòm
    G.strokeStyle = T.wire_dim; G.lineWidth = 1.2;
    for (let i = -2; i <= 2; i++) {
      G.beginPath(); G.ellipse(vx, H * 0.76, r * (0.28 + Math.abs(i) * 0.16), r * 0.99, 0, Math.PI, 0); G.stroke();
    }
  } else if (arch === 'greenhouse_glass') {
    // Khung vòm kính nhà vườn
    G.strokeStyle = T.wire; G.lineWidth = 2;
    for (let i = 0; i <= 6; i++) {
      const gx = W * (0.08 + i * 0.84 / 6);
      G.beginPath(); G.moveTo(gx, H * 0.84); G.lineTo(gx, H * 0.32); G.lineTo(vx, H * 0.14); G.stroke();
    }
    G.strokeStyle = T.primary; G.globalAlpha = 0.50;
    for (let r = 0; r < 4; r++) {
      const ly = H * (0.38 + r * 0.12);
      G.beginPath(); G.moveTo(W * 0.08, ly); G.lineTo(W * 0.92, ly); G.stroke();
    }
    G.globalAlpha = 1;
    // Cây dây mảnh
    [0.22, 0.78].forEach(u => {
      G.strokeStyle = T.secondary;
      G.beginPath(); G.moveTo(W * u, H * 0.84); G.quadraticCurveTo(W * u + 16, H * 0.66, W * u - 10, H * 0.54); G.stroke();
    });
  } else if (arch === 'elevator_glass') {
    drawPerspectiveRoom(vx, vy, bw * 0.68, bh * 1.15, 0.88, P.grid);
    // Đèn thành phố trôi xuống khi thang đi lên
    const slide = (t * 95) % 90;
    for (let i = 0; i < 12; i++) {
      const y = ((i * 90 + slide) % (H + 90)) - 45;
      G.strokeStyle = i % 3 === 0 ? T.primary : T.wire_dim;
      G.beginPath(); G.moveTo(0, y); G.lineTo(W * 0.24, y); G.moveTo(W * 0.76, y); G.lineTo(W, y); G.stroke();
    }
    G.strokeStyle = T.secondary; G.lineWidth = 2;
    G.beginPath(); G.moveTo(vx, 0); G.lineTo(vx, H); G.stroke();
  } else if (arch === 'lantern_street') {
    // Phố cổ Việt Nam với dây lồng đèn đung đưa
    for (const side of [-1, 1]) {
      G.strokeStyle = T.wire; G.lineWidth = 2;
      G.strokeRect(side < 0 ? 0 : W * 0.80, H * 0.24, W * 0.20, H * 0.60);
    }
    [0.24, 0.38].forEach((uy, row) => {
      const y0 = H * uy;
      G.strokeStyle = T.wire_dim; G.lineWidth = 1.4;
      G.beginPath(); G.moveTo(0, y0); G.quadraticCurveTo(vx, y0 + 52, W, y0); G.stroke();
      for (let i = 1; i <= 7; i++) {
        const u = i / 8, lx = u * W;
        const sag = 4 * u * (1 - u) * 52;
        const sway = Math.sin(t * 1.6 + i + row) * 4;
        const ly = y0 + sag + 18;
        G.strokeStyle = i % 2 === 0 ? T.primary : T.pink;
        G.lineWidth = 1.8;
        G.beginPath(); G.ellipse(lx + sway, ly, 12, 16, 0, 0, Math.PI * 2); G.stroke();
        const lg = G.createRadialGradient(lx + sway, ly, 2, lx + sway, ly, 42);
        lg.addColorStop(0, T.glow); lg.addColorStop(1, 'rgba(0,0,0,0)');
        G.fillStyle = lg; G.beginPath(); G.arc(lx + sway, ly, 42, 0, Math.PI * 2); G.fill();
      }
    });
  } else {
    drawPerspectiveRoom(vx, vy, bw, bh, 0.78, P.grid);
  }

  if (P.reflect > 0.25) {
    G.globalAlpha = P.reflect * 0.14;
    G.fillStyle = T.secondary;
    G.fillRect(0, H * 0.80, W, H * 0.20);
  }
  G.restore();
}

// ----------------- 6 KIỂU HIỆU ỨNG HIỂN THỊ ẨN DỤ -----------------
function drawMetaphorStyleFrame(style, cx, cy, scale, t) {
  if (!style || style === 'co_dien') return;
  G.save();
  const r = 165 * scale;
  if (style === 'hologram') {
    G.strokeStyle = T.secondary; G.globalAlpha = 0.22; G.lineWidth = 1.4;
    for (let y = -r; y <= r; y += 16 * scale) {
      G.beginPath(); G.moveTo(cx - r * 1.15, cy + y); G.lineTo(cx + r * 1.15, cy + y); G.stroke();
    }
    const c = 24 * scale;
    G.globalAlpha = 0.72; G.lineWidth = 2.4;
    [[-1,-1],[1,-1],[-1,1],[1,1]].forEach(([sx, sy]) => {
      const px = cx + sx * r * 1.12, py = cy + sy * r * 0.92;
      G.beginPath(); G.moveTo(px - sx * c, py); G.lineTo(px, py); G.lineTo(px, py - sy * c); G.stroke();
    });
  } else if (style === 'vong_song') {
    for (let i = 0; i < 3; i++) {
      const u = ((t * 0.45 + i / 3) % 1);
      G.strokeStyle = T.primary; G.globalAlpha = (1 - u) * 0.34; G.lineWidth = 2;
      G.beginPath(); G.arc(cx, cy, r * (0.45 + u * 0.9), 0, Math.PI * 2); G.stroke();
    }
  } else if (style === 'hat_sang') {
    for (let i = 0; i < 14; i++) {
      const a = t * 0.48 + (i / 14) * Math.PI * 2;
      const rr = r * (0.86 + Math.sin(t * 2 + i) * 0.12);
      G.fillStyle = i % 2 === 0 ? T.primary : T.secondary;
      G.globalAlpha = 0.42 + 0.3 * Math.sin(t * 3 + i);
      G.beginPath(); G.arc(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * 0.72, 3.2 * scale, 0, Math.PI * 2); G.fill();
    }
  } else if (style === 'khung_kinh') {
    const fw = r * 2.45, fh = r * 1.85;
    drawRoundRect(cx - fw / 2, cy - fh / 2, fw, fh, 26 * scale);
    G.fillStyle = 'rgba(10,14,24,0.34)'; G.fill();
    G.strokeStyle = 'rgba(248,250,252,0.28)'; G.lineWidth = 1.6; G.stroke();
  } else if (style === 'toi_gian') {
    G.strokeStyle = T.wire_dim; G.lineWidth = 1.2; G.globalAlpha = 0.45;
    G.beginPath(); G.moveTo(cx - r * 1.15, cy - r * 0.92); G.lineTo(cx + r * 1.15, cy - r * 0.92); G.stroke();
    G.beginPath(); G.moveTo(cx - r * 1.15, cy + r * 0.92); G.lineTo(cx + r * 1.15, cy + r * 0.92); G.stroke();
  }
  G.restore();
}

// ----------------- 48 ĐỒ HỌA ẨN DỤ CHUYỂN ĐỘNG -----------------
function drawMetaphor(sc, t, p, layout) {
  const id = sc.metaphor;
  const cx = layout.metX;
  const cy = layout.metY;
  const scale = layout.metScale;
  const lblSize = Math.round((IS_VERT ? 25 : 23) * scale);
  const leftTxt = sc.left || 'giữ lại';
  const rightTxt = sc.right || 'buông tay';
  const labels = (sc.labels && sc.labels.length) ? sc.labels : ['câu trả lời', 'lý do'];

  drawMetaphorStyleFrame(sc.metaphor_style, cx, cy, scale, t);

  G.save();
  if (id === 'con_lac') {
    const pivotY = cy - H * 0.16 * (IS_VERT ? 0.88 : 1.0), arm = Math.min(W, H) * (IS_VERT ? 0.25 : 0.30) * scale;
    const swing = Math.sin(t * 2.1) * 0.56;
    const bx = cx + Math.sin(swing) * arm, by = pivotY + Math.cos(swing) * arm;
    const bobCol = swing < -0.15 ? T.pink : swing > 0.15 ? T.primary : T.secondary;
    G.strokeStyle = 'rgba(248,250,252,0.85)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx, pivotY); G.lineTo(bx, by); G.stroke();
    G.fillStyle = '#fff'; G.beginPath(); G.arc(cx, pivotY, 5, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(bx, by, 24 * scale, 0, Math.PI * 2);
    G.strokeStyle = bobCol; G.lineWidth = 4; G.shadowColor = bobCol; G.shadowBlur = 22; G.stroke();
    G.fillStyle = 'rgba(0,0,0,0.65)'; G.fill(); G.shadowBlur = 0;
    const sideOff = IS_VERT ? W * 0.25 : Math.min(W, H) * 0.26 * scale;
    drawGlowText(leftTxt, cx - sideOff, cy + H * 0.08, lblSize, swing < -0.1 ? T.pink : T.muted, 'center', false, 700, W * 0.36);
    drawGlowText(rightTxt, cx + sideOff, cy + H * 0.08, lblSize, swing > 0.1 ? T.primary : T.muted, 'center', false, 700, W * 0.36);
    if (labels[0]) drawPill(labels[0], cx, cy - H * 0.05, T.secondary, 'rgba(8,14,26,0.88)', Math.round(lblSize * 0.85), W * 0.72);
  } else if (id === 'dau_x') {
    const rows = labels.slice(0, 3); if (rows.length < 2) rows.push('lý do đủ đẹp để ở lại');
    const gap = Math.round(70 * scale), startY = cy + 16 * scale - ((rows.length - 1) * gap) / 2;
    const x0 = clamp(cx + 120 * scale, W * 0.25, W - 64);
    const txtX = x0 - 44 * scale;
    const txtMaxW = Math.min(IS_VERT ? W * 0.72 : W * 0.44, txtX - 36);
    rows.forEach((tx, idx) => {
      const ry = startY + idx * gap, show = easeOut((p * rows.length * 1.15) - idx * 0.72);
      if (show <= 0.02) return;
      G.save(); G.globalAlpha = show;
      drawGlowText(tx, txtX, ry, lblSize, T.text, 'right', false, 600, Math.max(120, txtMaxW));
      const sz = 17 * scale;
      G.strokeStyle = T.danger; G.lineWidth = 5; G.lineCap = 'round'; G.shadowColor = T.danger; G.shadowBlur = 14;
      G.beginPath(); G.moveTo(x0 - sz, ry - sz); G.lineTo(x0 + sz, ry + sz); G.moveTo(x0 + sz, ry - sz); G.lineTo(x0 - sz, ry + sz); G.stroke();
      G.restore();
    });
  } else if (id === 'thanh_nang_luong') {
    const rows = labels.slice(0, 3); if (rows.length < 2) rows.push('sự tỉnh táo');
    const bw2 = Math.min(W * 0.42, 340 * scale), bh2 = 22 * scale, gap = 72 * scale;
    const startY = cy - ((rows.length - 1) * gap) / 2 + 12 * scale;
    rows.forEach((tx, idx) => {
      const ry = startY + idx * gap, lvl = clamp(1.0 - easeInOut(p * 1.05 - idx * 0.14) * 0.88, 0.08, 1.0);
      const col = idx % 2 === 0 ? T.primary : T.secondary;
      drawGlowText(tx, cx, ry - 26 * scale, Math.round(lblSize * 0.92), T.text, 'center', false, 600);
      drawRoundRect(cx - bw2 / 2, ry - bh2 / 2, bw2, bh2, bh2 / 2);
      G.strokeStyle = 'rgba(248,250,252,0.75)'; G.lineWidth = 2; G.stroke();
      drawRoundRect(cx - bw2 / 2 + 4, ry - bh2 / 2 + 4, (bw2 - 8) * lvl, bh2 - 8, (bh2 - 8) / 2);
      G.fillStyle = col; G.shadowColor = col; G.shadowBlur = 14; G.fill(); G.shadowBlur = 0;
    });
  } else if (id === 'so_sanh') {
    const dist = IS_VERT ? W * 0.25 : 175 * scale;
    const pillMaxW = IS_VERT ? W * 0.38 : W * 0.30;
    G.save(); G.globalAlpha = easeOut(p * 2.2);
    G.strokeStyle = T.wire; G.setLineDash([7, 7]); G.lineWidth = 2;
    G.beginPath(); G.moveTo(cx - dist * 0.42, cy + 18 * scale); G.lineTo(cx + dist * 0.42, cy + 18 * scale); G.stroke(); G.setLineDash([]);
    drawGlowText('≠', cx, cy + 16 * scale, Math.round(lblSize * 1.45), T.text, 'center', false, 800, 60);
    drawPill(leftTxt, cx - dist, cy + 18 * scale, T.pink, 'rgba(20,6,14,0.9)', Math.round(lblSize * 0.90), pillMaxW);
    drawPill(rightTxt, cx + dist, cy + 18 * scale, T.primary, 'rgba(20,16,4,0.9)', Math.round(lblSize * 0.90), pillMaxW);
    G.restore();
  } else if (id === 'dien_thoai_dem') {
    const pw = 108 * scale, ph = 192 * scale, pulse = 0.7 + 0.3 * Math.sin(t * 3.8);
    G.shadowColor = T.secondary; G.shadowBlur = 28 * pulse;
    drawRoundRect(cx - pw / 2, cy - ph / 2, pw, ph, 18 * scale);
    G.fillStyle = 'rgba(10,18,32,0.92)'; G.fill(); G.strokeStyle = T.secondary; G.lineWidth = 3.2; G.stroke(); G.shadowBlur = 0;
    drawGlowText(sc.time || '0:00', cx, cy - 26 * scale, Math.round(29 * scale), '#ffffff', 'center', false, 800);
    G.fillStyle = 'rgba(56,189,248,0.22)'; drawRoundRect(cx - pw * 0.36, cy + 10 * scale, pw * 0.72, 24 * scale, 6); G.fill();
    if (labels[0]) drawPill(labels[0], cx, cy + ph / 2 + 36 * scale, T.pink, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'ban_co') {
    const cols = 6, rows = 3, cw = 52 * scale, ch = 34 * scale;
    const gx = cx - (cols * cw) / 2, gy = cy - (rows * ch) / 2;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      G.strokeStyle = (r + c) % 2 === 0 ? T.secondary : T.wire;
      G.fillStyle = (r + c) % 2 === 0 ? 'rgba(56,189,248,0.12)' : 'rgba(255,255,255,0.03)';
      G.fillRect(gx + c * cw, gy + r * ch, cw, ch); G.strokeRect(gx + c * cw, gy + r * ch, cw, ch);
    }
    G.globalAlpha = 1 - easeInOut((p - 0.55) / 0.4) * 0.65;
    [[1, 1, T.primary], [4, 1, T.pink]].forEach(([c, r, col]) => {
      G.strokeStyle = col; G.lineWidth = 3; G.shadowColor = col; G.shadowBlur = 12;
      G.beginPath(); G.arc(gx + (c + 0.5) * cw, gy + (r + 0.5) * ch, 12 * scale, 0, Math.PI * 2); G.stroke();
    });
    G.shadowBlur = 0; G.globalAlpha = 1;
    if (labels[0]) drawPill(labels[0], cx, gy + rows * ch + 38 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.88));
  } else if (id === 'khoi_lap_phuong') {
    const s = 64 * scale, a = t * 0.65;
    const pts = [[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]].map(([x,y,z]) => {
      const rx = x * Math.cos(a) - z * Math.sin(a), rz = x * Math.sin(a) + z * Math.cos(a);
      const ry = y * Math.cos(0.48) - rz * Math.sin(0.48), fz = y * Math.sin(0.48) + rz * Math.cos(0.48);
      const persp = 4.2 / (4.2 + fz * 0.55); return [cx + rx * s * persp, cy + ry * s * persp];
    });
    const rg = G.createRadialGradient(cx, cy, 8, cx, cy, s * 1.9);
    rg.addColorStop(0, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy, s * 1.9, 0, Math.PI * 2); G.fill();
    G.strokeStyle = T.secondary; G.lineWidth = 2.6; G.shadowColor = T.secondary; G.shadowBlur = 14;
    [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]].forEach(([i, j]) => {
      G.beginPath(); G.moveTo(pts[i][0], pts[i][1]); G.lineTo(pts[j][0], pts[j][1]); G.stroke();
    });
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + s * 1.7, T.secondary, 'rgba(8,14,26,0.92)', Math.round(lblSize * 0.88));
  } else if (id === 'cua_anh_sang') {
    const dw = lerp(115, 168, easeOut(p)) * scale, dh = lerp(85, 124, easeOut(p)) * scale;
    const rg = G.createRadialGradient(cx, cy, 16, cx, cy, Math.max(dw, dh) * 2.3);
    rg.addColorStop(0, 'rgba(254,240,138,0.92)'); rg.addColorStop(0.28, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy, Math.max(dw, dh) * 2.3, 0, Math.PI * 2); G.fill();
    G.fillStyle = '#fef3c7'; G.shadowColor = T.primary; G.shadowBlur = 32; G.fillRect(cx - dw / 2, cy - dh / 2, dw, dh); G.shadowBlur = 0;
  } else if (id === 'can_bang') {
    const tilt = Math.sin(t * 1.3) * 0.14 - 0.12 * easeOut(p);
    const arm = IS_VERT ? Math.min(150 * scale, W * 0.22) : 165 * scale;
    const pillMaxW = IS_VERT ? W * 0.38 : W * 0.30;
    G.strokeStyle = 'rgba(248,250,252,0.82)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx, cy + 84 * scale); G.lineTo(cx, cy - 32 * scale); G.stroke();
    G.beginPath(); G.moveTo(cx - Math.cos(tilt) * arm, cy - 32 * scale - Math.sin(tilt) * arm);
    G.lineTo(cx + Math.cos(tilt) * arm, cy - 32 * scale + Math.sin(tilt) * arm); G.stroke();
    drawPill(leftTxt, cx - Math.cos(tilt) * arm, cy + 14 * scale - Math.sin(tilt) * arm, T.pink, 'rgba(15,8,18,0.9)', Math.round(lblSize * 0.84), pillMaxW);
    drawPill(rightTxt, cx + Math.cos(tilt) * arm, cy + 14 * scale + Math.sin(tilt) * arm, T.primary, 'rgba(16,14,6,0.9)', Math.round(lblSize * 0.84), pillMaxW);
  } else if (id === 'vong_lap') {
    const r = 92 * scale, ang = t * 1.9;
    G.strokeStyle = T.wire_dim; G.lineWidth = 2; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 5; G.shadowColor = T.primary; G.shadowBlur = 16;
    G.beginPath(); G.arc(cx, cy, r, ang, ang + Math.PI * 1.25); G.stroke(); G.shadowBlur = 0;
    G.fillStyle = T.secondary; G.beginPath(); G.arc(cx + Math.cos(ang + Math.PI * 1.25) * r, cy + Math.sin(ang + Math.PI * 1.25) * r, 8 * scale, 0, Math.PI * 2); G.fill();
    if (labels[0]) drawGlowText(labels[0], cx, cy, Math.round(lblSize * 0.92), T.text, 'center', false, 700, r * 1.7);
  } else if (id === 'do_thi_song') {
    const gw = 360 * scale, gh = 104 * scale;
    G.strokeStyle = T.wire_dim; G.beginPath(); G.moveTo(cx - gw / 2, cy); G.lineTo(cx + gw / 2, cy); G.stroke();
    G.strokeStyle = T.secondary; G.lineWidth = 3.5; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath();
    for (let i = 0; i <= 80; i++) {
      const u = i / 80, x = cx - gw / 2 + u * gw, y = cy + Math.sin(u * Math.PI * 6 - t * 3.0) * lerp(1.0, 0.22, p) * gh * 0.45;
      if (i === 0) G.moveTo(x, y); else G.lineTo(x, y);
    }
    G.stroke(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + gh * 0.72, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'la_ban') {
    const r = 88 * scale;
    G.strokeStyle = T.wire; G.lineWidth = 2.5; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    ['B', 'Đ', 'N', 'T'].forEach((ch, idx) => { const a = -Math.PI / 2 + idx * Math.PI / 2; drawGlowText(ch, cx + Math.cos(a) * (r + 22), cy + Math.sin(a) * (r + 22), Math.round(lblSize * 0.8), T.muted, 'center', false, 700); });
    G.save(); G.translate(cx, cy); G.rotate(-Math.PI / 2 + Math.sin(t * 2.2) * (1 - p) * 1.4);
    G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 14; G.beginPath(); G.moveTo(r * 0.78, 0); G.lineTo(-14, -10); G.lineTo(-14, 10); G.closePath(); G.fill();
    G.shadowBlur = 0; G.fillStyle = T.secondary; G.beginPath(); G.moveTo(-r * 0.65, 0); G.lineTo(0, -8); G.lineTo(0, 8); G.closePath(); G.fill(); G.restore();
    if (labels[0]) drawPill(labels[0], cx, cy + r + 50, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'dong_ho_cat') {
    const w2 = 72 * scale, h2 = 98 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 3; G.shadowColor = T.primary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx - w2, cy - h2); G.lineTo(cx + w2, cy - h2); G.lineTo(cx, cy); G.closePath(); G.stroke();
    G.beginPath(); G.moveTo(cx - w2, cy + h2); G.lineTo(cx + w2, cy + h2); G.lineTo(cx, cy); G.closePath(); G.stroke();
    G.shadowBlur = 0;
    const topH = (1 - p) * h2 * 0.82, botH = p * h2 * 0.82;
    G.fillStyle = T.primary;
    G.beginPath(); G.moveTo(cx - topH * 0.7, cy - topH); G.lineTo(cx + topH * 0.7, cy - topH); G.lineTo(cx, cy - 2); G.closePath(); G.fill();
    G.beginPath(); G.moveTo(cx - botH * 0.75, cy + h2 - 3); G.lineTo(cx + botH * 0.75, cy + h2 - 3); G.lineTo(cx, cy + h2 - botH); G.closePath(); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 2; G.beginPath(); G.moveTo(cx, cy); G.lineTo(cx, cy + h2 - botH); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + h2 + 38 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'mat_na') {
    const sep = easeInOut(p) * (IS_VERT ? 76 : 84) * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 3; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.arc(cx - sep * 0.6, cy, 52 * scale, 0, Math.PI * 2); G.stroke();
    G.strokeStyle = T.pink; G.shadowColor = T.pink;
    G.beginPath(); G.ellipse(cx + sep * 0.8, cy, 44 * scale, 56 * scale, 0.14, 0, Math.PI * 2); G.stroke();
    G.shadowBlur = 0;
    drawGlowText(leftTxt || 'bản thể', cx - sep * 0.6, cy + 84 * scale, Math.round(lblSize * 0.85), T.secondary, 'center', false, 700, W * 0.36);
    drawGlowText(rightTxt || 'mặt nạ', cx + sep * 0.8, cy + 84 * scale, Math.round(lblSize * 0.85), T.pink, 'center', false, 700, W * 0.36);
  } else if (id === 'cau_noi') {
    const span = IS_VERT ? Math.min(200 * scale, W * 0.36) : 195 * scale, gap = lerp(18, 86, easeInOut(p)) * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 4; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx - span, cy); G.lineTo(cx - gap / 2, cy); G.stroke();
    G.strokeStyle = T.pink; G.shadowColor = T.pink;
    G.beginPath(); G.moveTo(cx + gap / 2, cy); G.lineTo(cx + span, cy); G.stroke(); G.shadowBlur = 0;
    drawGlowText(leftTxt, cx - span * 0.65, cy + 44 * scale, Math.round(lblSize * 0.86), T.secondary, 'center', false, 700, W * 0.36);
    drawGlowText(rightTxt, cx + span * 0.65, cy + 44 * scale, Math.round(lblSize * 0.86), T.pink, 'center', false, 700, W * 0.36);
  } else if (id === 'nhiet_ke_cam_xuc') {
    const tw = 28 * scale, th = 148 * scale;
    drawRoundRect(cx - tw / 2, cy - th / 2, tw, th, tw / 2);
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.lineWidth = 2.5; G.stroke();
    const fillH = (0.2 + 0.72 * easeInOut(p)) * (th - 16);
    G.fillStyle = T.danger; G.shadowColor = T.danger; G.shadowBlur = 18;
    drawRoundRect(cx - tw / 2 + 6, cy + th / 2 - 8 - fillH, tw - 12, fillH, 8); G.fill();
    G.beginPath(); G.arc(cx, cy + th / 2 + 12, 24 * scale, 0, Math.PI * 2); G.fill(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + th / 2 + 62 * scale, T.danger, 'rgba(20,8,10,0.9)', Math.round(lblSize * 0.82), W * 0.70);
  } else if (id === 'ngon_nen') {
    const flicker = Math.sin(t * 9.0) * 3.5;
    const rg = G.createRadialGradient(cx, cy - 28 * scale, 10, cx, cy - 28 * scale, 175 * scale);
    rg.addColorStop(0, 'rgba(254,240,138,0.58)'); rg.addColorStop(0.45, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy - 28 * scale, 175 * scale, 0, Math.PI * 2); G.fill();
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.lineWidth = 2.5; G.strokeRect(cx - 24 * scale, cy - 12 * scale, 48 * scale, 102 * scale);
    G.fillStyle = '#fde047'; G.shadowColor = '#f59e0b'; G.shadowBlur = 24;
    G.beginPath(); G.moveTo(cx, cy - 66 * scale + flicker); G.quadraticCurveTo(cx + 18 * scale, cy - 34 * scale, cx, cy - 16 * scale);
    G.quadraticCurveTo(cx - 18 * scale, cy - 34 * scale, cx, cy - 66 * scale + flicker); G.fill(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 124 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_long') {
    const cw = 148 * scale, ch = 140 * scale, lift = easeInOut(p) * 36 * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 2.4; G.shadowColor = T.secondary; G.shadowBlur = 10;
    for (let i = -3; i <= 3; i++) {
      const x = cx + i * (cw / 6);
      G.beginPath(); G.moveTo(x, cy - ch / 2 - lift); G.lineTo(x, cy + ch / 2 - lift); G.stroke();
    }
    G.strokeRect(cx - cw / 2, cy - ch / 2 - lift, cw, ch); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + ch / 2 + 38 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'tam_guong') {
    G.strokeStyle = T.secondary; G.lineWidth = 3; G.shadowColor = T.secondary; G.shadowBlur = 16;
    G.beginPath(); G.ellipse(cx, cy, 82 * scale, 112 * scale, 0, 0, Math.PI * 2); G.stroke(); G.shadowBlur = 0;
    G.strokeStyle = 'rgba(255,255,255,0.22)'; G.lineWidth = 2;
    G.beginPath(); G.moveTo(cx - 32 * scale, cy - 62 * scale); G.lineTo(cx + 22 * scale, cy + 52 * scale); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + 144 * scale, T.secondary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'cuon_so_thoi_gian') {
    const bw2 = 102 * scale, bh2 = 128 * scale, flip = Math.sin(t * 2.0) * 18 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 2.6; G.shadowColor = T.primary; G.shadowBlur = 12;
    G.strokeRect(cx - bw2, cy - bh2 / 2, bw2, bh2); G.strokeRect(cx, cy - bh2 / 2, bw2, bh2);
    G.beginPath(); G.moveTo(cx, cy - bh2 / 2); G.lineTo(cx + flip, cy - bh2 / 2 - 14 * scale); G.lineTo(cx + flip, cy + bh2 / 2 - 14 * scale); G.lineTo(cx, cy + bh2 / 2); G.stroke();
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + bh2 / 2 + 38 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'con_duong_re_nhanh') {
    const dx = IS_VERT ? W * 0.23 : 155 * scale;
    const pillMaxW = IS_VERT ? W * 0.38 : W * 0.30;
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.lineWidth = 4;
    G.beginPath(); G.moveTo(cx, cy + 102 * scale); G.lineTo(cx, cy + 10 * scale); G.stroke();
    G.strokeStyle = T.pink; G.shadowColor = T.pink; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx, cy + 10 * scale); G.quadraticCurveTo(cx - dx * 0.30, cy - 20 * scale, cx - dx, cy - 80 * scale); G.stroke();
    G.strokeStyle = T.primary; G.shadowColor = T.primary;
    G.beginPath(); G.moveTo(cx, cy + 10 * scale); G.quadraticCurveTo(cx + dx * 0.30, cy - 20 * scale, cx + dx, cy - 80 * scale); G.stroke();
    G.shadowBlur = 0;
    drawPill(leftTxt, cx - dx, cy - 114 * scale, T.pink, 'rgba(15,8,18,0.9)', Math.round(lblSize * 0.82), pillMaxW);
    drawPill(rightTxt, cx + dx, cy - 114 * scale, T.primary, 'rgba(16,14,6,0.9)', Math.round(lblSize * 0.82), pillMaxW);
  } else if (id === 'vien_pin') {
    const bw2 = 210 * scale, bh2 = 90 * scale;
    drawRoundRect(cx - bw2 / 2, cy - bh2 / 2, bw2, bh2, 16 * scale);
    G.strokeStyle = 'rgba(248,250,252,0.85)'; G.lineWidth = 3; G.stroke();
    G.fillStyle = 'rgba(248,250,252,0.85)'; G.fillRect(cx + bw2 / 2 + 4, cy - 20 * scale, 12 * scale, 40 * scale);
    const pct = clamp(1 - easeInOut(p) * 0.86, 0.1, 1.0);
    const col = pct < 0.3 ? T.danger : T.primary;
    G.fillStyle = col; G.shadowColor = col; G.shadowBlur = 16;
    drawRoundRect(cx - bw2 / 2 + 10, cy - bh2 / 2 + 10, (bw2 - 20) * pct, bh2 - 20, 10); G.fill(); G.shadowBlur = 0;
    drawGlowText(`${Math.round(pct * 100)}%`, cx, cy, Math.round(28 * scale), '#ffffff', 'center', false, 800, bw2 - 30);
  } else if (id === 'tin_nhan_chua_gui') {
    const raw = labels[0] || 'Bạn có ổn không...';
    const msgSz = Math.round(lblSize * 0.86);
    G.font = `600 ${msgSz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
    const bw2 = Math.min(W * 0.72, Math.max(300 * scale, G.measureText(raw + '|').width + 64)), bh2 = 72 * scale;
    drawRoundRect(cx - bw2 / 2, cy - bh2 / 2, bw2, bh2, 36 * scale);
    G.fillStyle = 'rgba(10,16,28,0.92)'; G.fill(); G.strokeStyle = T.secondary; G.lineWidth = 2.6;
    G.shadowColor = T.secondary; G.shadowBlur = 14; G.stroke(); G.shadowBlur = 0;
    const visLen = Math.max(0, Math.round((p < 0.55 ? p / 0.55 : (1 - p) / 0.45) * raw.length));
    const shown = raw.slice(0, visLen) + (Math.sin(t * 7) > 0 ? '|' : '');
    drawGlowText(shown, cx - bw2 / 2 + 28, cy, msgSz, T.text, 'left', false, 600, bw2 - 52);
  } else if (id === 'ngoi_nha_noi_tam') {
    const s = 88 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 3; G.shadowColor = T.primary; G.shadowBlur = 16;
    G.beginPath(); G.moveTo(cx - s, cy); G.lineTo(cx, cy - s * 0.85); G.lineTo(cx + s, cy); G.stroke();
    G.strokeRect(cx - s * 0.72, cy, s * 1.44, s * 0.95); G.shadowBlur = 0;
    const rg = G.createRadialGradient(cx, cy + s * 0.46, 6, cx, cy + s * 0.46, s * 0.8);
    rg.addColorStop(0, 'rgba(254,240,138,0.85)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.fillRect(cx - s * 0.35, cy + s * 0.25, s * 0.7, s * 0.5);
    if (labels[0]) drawPill(labels[0], cx, cy + s * 1.32, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));

  // ==================== 24 ẨN DỤ MỚI VẼ CHUYỂN ĐỘNG THẬT ====================
  } else if (id === 'canh_chim') {
    for (let i = 0; i < 3; i++) {
      const ox = (i - 1) * 78 * scale + Math.sin(t * 1.1 + i) * 14, oy = -i * 22 * scale + Math.cos(t * 1.8 + i) * 12;
      const flap = Math.sin(t * 4.0 + i * 0.9) * 18 * scale, span = (44 - i * 8) * scale;
      G.strokeStyle = i === 0 ? T.primary : T.secondary; G.lineWidth = 3; G.shadowColor = G.strokeStyle; G.shadowBlur = 12;
      G.beginPath(); G.moveTo(cx + ox - span, cy + oy - flap); G.quadraticCurveTo(cx + ox - span * 0.45, cy + oy - 22 * scale, cx + ox, cy + oy);
      G.quadraticCurveTo(cx + ox + span * 0.45, cy + oy - 22 * scale, cx + ox + span, cy + oy - flap); G.stroke();
    }
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 92 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_thuyen') {
    const bob = Math.sin(t * 2.2) * 8 * scale, tilt = Math.cos(t * 1.8) * 0.08;
    G.strokeStyle = T.secondary; G.lineWidth = 2;
    G.beginPath();
    for (let x = -150; x <= 150; x += 10) {
      const yy = cy + 44 * scale + Math.sin(x * 0.045 + t * 2.6) * 8 * scale;
      if (x === -150) G.moveTo(cx + x * scale, yy); else G.lineTo(cx + x * scale, yy);
    }
    G.stroke();
    G.save(); G.translate(cx, cy + 16 * scale + bob); G.rotate(tilt);
    G.strokeStyle = T.primary; G.lineWidth = 2.8; G.shadowColor = T.primary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(-64 * scale, 0); G.lineTo(64 * scale, 0); G.lineTo(42 * scale, 26 * scale); G.lineTo(-42 * scale, 26 * scale); G.closePath(); G.stroke();
    G.beginPath(); G.moveTo(0, 0); G.lineTo(0, -68 * scale); G.lineTo(44 * scale, -14 * scale); G.closePath(); G.stroke();
    G.restore(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 98 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'ngon_hai_dang') {
    G.strokeStyle = 'rgba(248,250,252,0.82)'; G.lineWidth = 2.8;
    G.beginPath(); G.moveTo(cx - 34 * scale, cy + 88 * scale); G.lineTo(cx - 18 * scale, cy - 56 * scale); G.lineTo(cx + 18 * scale, cy - 56 * scale); G.lineTo(cx + 34 * scale, cy + 88 * scale); G.stroke();
    G.strokeStyle = T.primary; G.strokeRect(cx - 22 * scale, cy - 78 * scale, 44 * scale, 22 * scale);
    const sw = Math.sin(t * 1.4) * 28 * scale;
    const lg = G.createLinearGradient(cx, cy - 68 * scale, cx + 220 * scale, cy - 68 * scale + sw);
    lg.addColorStop(0, 'rgba(254,240,138,0.68)'); lg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = lg;
    G.beginPath(); G.moveTo(cx, cy - 68 * scale); G.lineTo(cx + 210 * scale, cy - 118 * scale + sw); G.lineTo(cx + 210 * scale, cy - 18 * scale + sw); G.closePath(); G.fill();
    G.beginPath(); G.moveTo(cx, cy - 68 * scale); G.lineTo(cx - 210 * scale, cy - 118 * scale - sw); G.lineTo(cx - 210 * scale, cy - 18 * scale - sw); G.closePath(); G.fill();
    if (labels[0]) drawPill(labels[0], cx, cy + 128 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'trai_tim_han_gan') {
    const gap = lerp(18, 0, easeInOut(p)) * scale;
    G.strokeStyle = T.pink; G.lineWidth = 3.2; G.shadowColor = T.pink; G.shadowBlur = 16;
    G.beginPath(); G.moveTo(cx - gap, cy + 68 * scale); G.bezierCurveTo(cx - 96 * scale - gap, cy + 6 * scale, cx - 84 * scale - gap, cy - 76 * scale, cx - gap, cy - 32 * scale); G.stroke();
    G.beginPath(); G.moveTo(cx + gap, cy + 68 * scale); G.bezierCurveTo(cx + 96 * scale + gap, cy + 6 * scale, cx + 84 * scale + gap, cy - 76 * scale, cx + gap, cy - 32 * scale); G.stroke();
    // Vết hàn vàng kim
    G.strokeStyle = T.primary; G.shadowColor = T.primary; G.lineWidth = 2.6;
    G.beginPath(); G.moveTo(cx, cy - 32 * scale); G.lineTo(cx - 10 * scale, cy - 4 * scale); G.lineTo(cx + 12 * scale, cy + 28 * scale); G.lineTo(cx, cy + 66 * scale); G.stroke();
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 114 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_chia_khoa') {
    G.save(); G.translate(cx, cy); G.rotate(Math.sin(t * 1.4) * 0.14 - lerp(0.5, 0, easeOut(p)));
    G.strokeStyle = T.primary; G.lineWidth = 3.4; G.shadowColor = T.primary; G.shadowBlur = 14;
    G.beginPath(); G.arc(-58 * scale, 0, 34 * scale, 0, Math.PI * 2); G.stroke();
    G.beginPath(); G.moveTo(-24 * scale, 0); G.lineTo(86 * scale, 0); G.moveTo(52 * scale, 0); G.lineTo(52 * scale, 24 * scale); G.moveTo(74 * scale, 0); G.lineTo(74 * scale, 18 * scale); G.stroke();
    G.restore(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 88 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_o_mua') {
    const sway = Math.sin(t * 1.6) * 0.08;
    G.save(); G.translate(cx, cy); G.rotate(sway);
    G.strokeStyle = T.secondary; G.lineWidth = 3.2; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.arc(0, -10 * scale, 92 * scale, Math.PI, 0); G.closePath(); G.stroke();
    G.beginPath(); G.moveTo(0, -10 * scale); G.lineTo(0, 74 * scale); G.arc(-14 * scale, 74 * scale, 14 * scale, 0, Math.PI); G.stroke();
    G.restore(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 124 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'banh_rang') {
    const drawGear = (gx, gy, r, teeth, ang, col) => {
      G.save(); G.translate(gx, gy); G.rotate(ang);
      G.strokeStyle = col; G.lineWidth = 2.6; G.shadowColor = col; G.shadowBlur = 10;
      G.beginPath(); G.arc(0, 0, r * 0.72, 0, Math.PI * 2); G.stroke();
      for (let i = 0; i < teeth; i++) {
        const a = (i / teeth) * Math.PI * 2;
        G.strokeRect(Math.cos(a) * r * 0.86 - 6, Math.sin(a) * r * 0.86 - 6, 12, 12);
      }
      G.restore(); G.shadowBlur = 0;
    };
    const spd = lerp(1.8, 0.35, easeOut(p));
    drawGear(cx - 42 * scale, cy - 10 * scale, 56 * scale, 8, t * spd, T.primary);
    drawGear(cx + 46 * scale, cy + 28 * scale, 40 * scale, 6, -t * spd * 1.33, T.secondary);
    if (labels[0]) drawPill(labels[0], cx, cy + 114 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'dam_may_mua') {
    const drift = easeInOut(p) * 36 * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 3; G.globalAlpha = lerp(1.0, 0.45, p);
    G.beginPath();
    G.arc(cx - 40 * scale + drift, cy - 18 * scale, 34 * scale, Math.PI * 0.5, Math.PI * 1.5);
    G.arc(cx + drift, cy - 38 * scale, 42 * scale, Math.PI, 0);
    G.arc(cx + 48 * scale + drift, cy - 18 * scale, 30 * scale, Math.PI * 1.5, Math.PI * 0.5);
    G.closePath(); G.stroke();
    const rainA = 1 - p * 0.85;
    G.globalAlpha = rainA;
    for (let i = -3; i <= 3; i++) {
      const rx = cx + i * 22 * scale + drift;
      const ry = cy + 22 * scale + ((t * 90 + i * 19) % 52) * scale;
      G.beginPath(); G.moveTo(rx, ry); G.lineTo(rx - 6 * scale, ry + 16 * scale); G.stroke();
    }
    G.globalAlpha = 1;
    if (labels[0]) drawPill(labels[0], cx, cy + 116 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'mat_troi_moc') {
    const rise = lerp(42, -32, easeOut(p)) * scale;
    const rg = G.createRadialGradient(cx, cy + rise, 12, cx, cy + rise, 148 * scale);
    rg.addColorStop(0, 'rgba(254,240,138,0.85)'); rg.addColorStop(0.45, T.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy + rise, 148 * scale, 0, Math.PI * 2); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 3.2;
    G.beginPath(); G.arc(cx, cy + rise, 52 * scale, Math.PI, 0); G.stroke();
    G.strokeStyle = 'rgba(248,250,252,0.8)'; G.beginPath(); G.moveTo(cx - 150 * scale, cy + 26 * scale); G.lineTo(cx + 150 * scale, cy + 26 * scale); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + 88 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'bong_den_sang') {
    const glow = 0.4 + 0.6 * easeOut(p * 1.4);
    const rg = G.createRadialGradient(cx, cy - 18 * scale, 8, cx, cy - 18 * scale, 145 * scale * glow);
    rg.addColorStop(0, 'rgba(254,240,138,0.72)'); rg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = rg; G.beginPath(); G.arc(cx, cy - 18 * scale, 145 * scale * glow, 0, Math.PI * 2); G.fill();
    G.strokeStyle = T.primary; G.lineWidth = 3;
    G.beginPath(); G.arc(cx, cy - 24 * scale, 52 * scale, 0.72 * Math.PI, 2.28 * Math.PI);
    G.lineTo(cx + 22 * scale, cy + 44 * scale); G.lineTo(cx - 22 * scale, cy + 44 * scale); G.closePath(); G.stroke();
    G.strokeRect(cx - 18 * scale, cy + 46 * scale, 36 * scale, 18 * scale);
    if (labels[0]) drawPill(labels[0], cx, cy + 104 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_ghe_trong') {
    const lg = G.createLinearGradient(cx, cy - 150 * scale, cx, cy + 92 * scale);
    lg.addColorStop(0, T.glow); lg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = lg; G.beginPath(); G.moveTo(cx - 24 * scale, cy - 150 * scale); G.lineTo(cx + 24 * scale, cy - 150 * scale); G.lineTo(cx + 120 * scale, cy + 92 * scale); G.lineTo(cx - 120 * scale, cy + 92 * scale); G.closePath(); G.fill();
    G.strokeStyle = 'rgba(248,250,252,0.84)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx - 42 * scale, cy - 58 * scale); G.lineTo(cx - 42 * scale, cy + 84 * scale);
    G.moveTo(cx - 42 * scale, cy + 18 * scale); G.lineTo(cx + 46 * scale, cy + 18 * scale); G.lineTo(cx + 46 * scale, cy + 84 * scale); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + 126 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'con_duong_doc') {
    for (let i = 0; i < 6; i++) {
      const sx = cx - 120 * scale + i * 44 * scale, sy = cy + 72 * scale - i * 26 * scale;
      G.strokeStyle = i <= Math.floor(p * 6) ? T.primary : T.wire_dim; G.lineWidth = 3;
      G.beginPath(); G.moveTo(sx, sy); G.lineTo(sx + 44 * scale, sy); G.lineTo(sx + 44 * scale, sy - 26 * scale); G.stroke();
    }
    const dotU = easeInOut(p);
    G.fillStyle = T.secondary; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.arc(cx - 98 * scale + dotU * 220 * scale, cy + 56 * scale - dotU * 130 * scale, 10 * scale, 0, Math.PI * 2); G.fill();
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 114 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'vong_tron_an_toan') {
    G.strokeStyle = T.wire; G.setLineDash([8, 8]); G.lineWidth = 2.5;
    G.beginPath(); G.arc(cx - 32 * scale, cy, 78 * scale, 0, Math.PI * 2); G.stroke(); G.setLineDash([]);
    const outX = lerp(cx - 32 * scale, cx + 108 * scale, easeInOut(p));
    G.fillStyle = T.primary; G.shadowColor = T.primary; G.shadowBlur = 18;
    G.beginPath(); G.arc(outX, cy, 14 * scale, 0, Math.PI * 2); G.fill(); G.shadowBlur = 0;
    drawGlowText(leftTxt || 'vùng quen', cx - 32 * scale, cy + 108 * scale, Math.round(lblSize * 0.82), T.muted, 'center', false, 600, W * 0.34);
    drawGlowText(rightTxt || 'bước ra', cx + 108 * scale, cy + 44 * scale, Math.round(lblSize * 0.82), T.primary, 'center', false, 700, W * 0.28);
  } else if (id === 'giot_nuoc_tran') {
    const gw = 104 * scale, gh = 132 * scale;
    G.strokeStyle = 'rgba(248,250,252,0.82)'; G.lineWidth = 3;
    G.beginPath(); G.moveTo(cx - gw / 2, cy - gh / 2); G.lineTo(cx - gw * 0.42, cy + gh / 2); G.lineTo(cx + gw * 0.42, cy + gh / 2); G.lineTo(cx + gw / 2, cy - gh / 2); G.stroke();
    const lvl = lerp(0.55, 1.0, easeOut(p)), fh = gh * 0.92 * lvl;
    G.fillStyle = T.secondary; G.globalAlpha = 0.42;
    G.fillRect(cx - gw * 0.42, cy + gh / 2 - fh, gw * 0.84, fh); G.globalAlpha = 1;
    // Giọt rơi từ trên xuống
    const dy = cy - gh / 2 - 70 * scale + ((t * 140) % 95) * scale;
    G.fillStyle = T.primary; G.beginPath(); G.arc(cx, dy, 7 * scale, 0, Math.PI * 2); G.fill();
    if (labels[0]) drawPill(labels[0], cx, cy + gh / 2 + 44 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'canh_cua_xoay') {
    for (let i = 0; i < 4; i++) {
      const a = t * 1.1 + i * Math.PI / 2;
      G.strokeStyle = i === 0 ? T.primary : T.secondary; G.lineWidth = 3;
      G.beginPath(); G.moveTo(cx, cy); G.lineTo(cx + Math.cos(a) * 86 * scale, cy + Math.sin(a) * 44 * scale); G.stroke();
    }
    G.strokeStyle = T.wire_dim; G.lineWidth = 2; G.beginPath(); G.ellipse(cx, cy, 94 * scale, 52 * scale, 0, 0, Math.PI * 2); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + 96 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_la_roi') {
    const fx = cx + Math.sin(t * 2.2) * 58 * scale, fy = cy - 72 * scale + ((t * 36) % 150) * scale;
    G.save(); G.translate(fx, fy); G.rotate(Math.sin(t * 2.2) * 0.65);
    G.strokeStyle = T.primary; G.lineWidth = 2.8; G.shadowColor = T.primary; G.shadowBlur = 12;
    G.beginPath(); G.moveTo(-36 * scale, 0); G.quadraticCurveTo(0, -34 * scale, 36 * scale, 0); G.quadraticCurveTo(0, 34 * scale, -36 * scale, 0); G.stroke();
    G.beginPath(); G.moveTo(-32 * scale, 0); G.lineTo(32 * scale, 0); G.stroke();
    G.restore(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 114 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'ngon_nui') {
    G.strokeStyle = T.wire; G.lineWidth = 2.4;
    G.beginPath(); G.moveTo(cx - 160 * scale, cy + 72 * scale); G.lineTo(cx - 60 * scale, cy - 36 * scale); G.lineTo(cx + 22 * scale, cy + 32 * scale); G.stroke();
    G.strokeStyle = T.primary; G.lineWidth = 3; G.shadowColor = T.primary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(cx - 72 * scale, cy + 72 * scale); G.lineTo(cx + 22 * scale, cy - 82 * scale); G.lineTo(cx + 150 * scale, cy + 72 * scale); G.stroke();
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 114 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'chiec_neo') {
    G.strokeStyle = T.secondary; G.lineWidth = 3.2; G.shadowColor = T.secondary; G.shadowBlur = 12;
    G.beginPath(); G.arc(cx, cy - 68 * scale, 16 * scale, 0, Math.PI * 2); G.stroke();
    G.beginPath(); G.moveTo(cx, cy - 52 * scale); G.lineTo(cx, cy + 68 * scale); G.moveTo(cx - 42 * scale, cy - 28 * scale); G.lineTo(cx + 42 * scale, cy - 28 * scale); G.stroke();
    G.beginPath(); G.arc(cx, cy + 18 * scale, 62 * scale, 0.2 * Math.PI, 0.8 * Math.PI); G.stroke();
    G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 118 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'day_dan') {
    for (let i = 0; i < 4; i++) {
      const yy = cy - 48 * scale + i * 32 * scale, amp = Math.sin(t * (7 + i * 2.2) + i) * lerp(18, 4, p) * scale;
      G.strokeStyle = i % 2 === 0 ? T.primary : T.secondary; G.lineWidth = 2.6;
      G.beginPath(); G.moveTo(cx - 150 * scale, yy); G.quadraticCurveTo(cx, yy + amp, cx + 150 * scale, yy); G.stroke();
    }
    if (labels[0]) drawPill(labels[0], cx, cy + 96 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'khung_anh_cu') {
    G.save(); G.translate(cx, cy); G.rotate(-0.07 + Math.sin(t * 1.1) * 0.03);
    G.strokeStyle = T.primary; G.lineWidth = 3; G.strokeRect(-92 * scale, -104 * scale, 184 * scale, 208 * scale);
    G.strokeStyle = T.wire_dim; G.strokeRect(-72 * scale, -84 * scale, 144 * scale, 134 * scale);
    G.fillStyle = 'rgba(248,250,252,0.10)'; G.fillRect(-72 * scale, -84 * scale, 144 * scale, 134 * scale);
    G.restore();
    if (labels[0]) drawPill(labels[0], cx, cy + 136 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'dong_ho_kim') {
    const r = 88 * scale;
    G.strokeStyle = T.secondary; G.lineWidth = 3; G.beginPath(); G.arc(cx, cy, r, 0, Math.PI * 2); G.stroke();
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      G.beginPath(); G.moveTo(cx + Math.cos(a) * r * 0.82, cy + Math.sin(a) * r * 0.82); G.lineTo(cx + Math.cos(a) * r * 0.94, cy + Math.sin(a) * r * 0.94); G.stroke();
    }
    const ma = -t * 1.2 - Math.PI / 2, ha = -t * 0.25 - Math.PI / 3;
    G.strokeStyle = T.primary; G.lineWidth = 3.5;
    G.beginPath(); G.moveTo(cx, cy); G.lineTo(cx + Math.cos(ma) * r * 0.72, cy + Math.sin(ma) * r * 0.72); G.stroke();
    G.strokeStyle = T.pink; G.lineWidth = 4;
    G.beginPath(); G.moveTo(cx, cy); G.lineTo(cx + Math.cos(ha) * r * 0.48, cy + Math.sin(ha) * r * 0.48); G.stroke();
    if (labels[0]) drawPill(labels[0], cx, cy + r + 42 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'to_giay_trang') {
    const fx = lerp(-90, 90, easeInOut(p)) * scale, fy = -Math.sin(p * Math.PI) * 56 * scale;
    G.save(); G.translate(cx + fx, cy + fy); G.rotate(-0.18 + Math.sin(t * 2) * 0.06);
    G.strokeStyle = '#f8fafc'; G.lineWidth = 2.8; G.shadowColor = T.secondary; G.shadowBlur = 14;
    G.beginPath(); G.moveTo(-64 * scale, 18 * scale); G.lineTo(74 * scale, -18 * scale); G.lineTo(-22 * scale, 48 * scale); G.closePath(); G.stroke();
    G.beginPath(); G.moveTo(-64 * scale, 18 * scale); G.lineTo(-26 * scale, 4 * scale); G.lineTo(74 * scale, -18 * scale); G.stroke();
    G.restore(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 96 * scale, T.secondary, 'rgba(8,14,26,0.9)', Math.round(lblSize * 0.85));
  } else if (id === 'ban_tay_buong') {
    const open = easeOut(p) * 18 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 3;
    G.beginPath(); G.arc(cx, cy + 32 * scale, 42 * scale, 0, Math.PI); G.stroke();
    for (let i = -2; i <= 2; i++) {
      G.beginPath(); G.moveTo(cx + i * 16 * scale, cy + 32 * scale); G.lineTo(cx + i * 24 * scale, cy - 18 * scale - Math.abs(i) * 4); G.stroke();
    }
    G.fillStyle = T.secondary; G.shadowColor = T.secondary; G.shadowBlur = 18;
    G.beginPath(); G.arc(cx, cy - 28 * scale - open * 2.2, 16 * scale, 0, Math.PI * 2); G.fill(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 108 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  } else {
    // ngoi_sao_bang
    const u = (t * 0.42) % 1;
    const sx = cx - 160 * scale + u * 320 * scale, sy = cy - 92 * scale + u * 160 * scale;
    const tg = G.createLinearGradient(sx, sy, sx - 120 * scale, sy - 60 * scale);
    tg.addColorStop(0, T.primary); tg.addColorStop(1, 'rgba(0,0,0,0)');
    G.strokeStyle = tg; G.lineWidth = 4;
    G.beginPath(); G.moveTo(sx, sy); G.lineTo(sx - 120 * scale, sy - 60 * scale); G.stroke();
    G.fillStyle = '#ffffff'; G.shadowColor = T.primary; G.shadowBlur = 20;
    G.beginPath(); G.arc(sx, sy, 8 * scale, 0, Math.PI * 2); G.fill(); G.shadowBlur = 0;
    if (labels[0]) drawPill(labels[0], cx, cy + 104 * scale, T.primary, 'rgba(10,12,20,0.9)', Math.round(lblSize * 0.85));
  }
  G.restore();
}

// ----------------- 24 NHÂN VẬT × 12 PHỤ KIỆN × 16 TƯ THẾ -----------------
function getOutfitPalette(style) {
  if (OUTFITS && OUTFITS[style]) return OUTFITS[style];
  return { coat: '#4b5563', inner: '#9a5b32', pants: '#1e2d4d', hair: '#2b1e16', skin: '#f2c8a8', fem: false, hairStyle: 'short', garment: 'hoodie' };
}

function drawAccessory(acc, pal, headCY, torsoY, scale, isBack, pose, t) {
  if (!acc || acc === 'khong') return;
  G.save();
  if (acc === 'kinh_tron' && !isBack) {
    G.strokeStyle = '#e2e8f0'; G.lineWidth = 2.2 * scale;
    G.beginPath(); G.arc(-12 * scale, headCY + 2 * scale, 9.5 * scale, 0, Math.PI * 2); G.stroke();
    G.beginPath(); G.arc(12 * scale, headCY + 2 * scale, 9.5 * scale, 0, Math.PI * 2); G.stroke();
    G.beginPath(); G.moveTo(-2.5 * scale, headCY + 2 * scale); G.lineTo(2.5 * scale, headCY + 2 * scale); G.stroke();
  } else if (acc === 'kinh_vuong' && !isBack) {
    G.strokeStyle = '#1e293b'; G.lineWidth = 2.6 * scale;
    G.strokeRect(-22 * scale, headCY - 6 * scale, 18 * scale, 14 * scale);
    G.strokeRect(4 * scale, headCY - 6 * scale, 18 * scale, 14 * scale);
    G.beginPath(); G.moveTo(-4 * scale, headCY + 1 * scale); G.lineTo(4 * scale, headCY + 1 * scale); G.stroke();
  } else if (acc === 'khan_choang') {
    G.fillStyle = T.primary;
    drawRoundRect(-28 * scale, torsoY - 4 * scale, 56 * scale, 18 * scale, 8 * scale); G.fill();
    drawRoundRect(8 * scale, torsoY + 6 * scale, 14 * scale, 48 * scale, 6 * scale); G.fill();
  } else if (acc === 'tai_nghe') {
    G.strokeStyle = '#38bdf8'; G.lineWidth = 4 * scale;
    G.beginPath(); G.arc(0, headCY - 2 * scale, 36 * scale, Math.PI, 0); G.stroke();
    G.fillStyle = '#0f172a';
    drawRoundRect(-41 * scale, headCY - 8 * scale, 12 * scale, 22 * scale, 5 * scale); G.fill();
    drawRoundRect(29 * scale, headCY - 8 * scale, 12 * scale, 22 * scale, 5 * scale); G.fill();
  } else if (acc === 'mu_len') {
    G.fillStyle = '#9f1239';
    G.beginPath(); G.arc(0, headCY - 12 * scale, 37 * scale, Math.PI, 0); G.fill();
    drawRoundRect(-38 * scale, headCY - 16 * scale, 76 * scale, 14 * scale, 6 * scale); G.fill();
    G.beginPath(); G.arc(0, headCY - 52 * scale, 8 * scale, 0, Math.PI * 2); G.fill();
  } else if (acc === 'mu_noi') {
    G.fillStyle = '#334155';
    G.save(); G.translate(-4 * scale, headCY - 28 * scale); G.rotate(-0.18);
    G.beginPath(); G.ellipse(0, 0, 38 * scale, 12 * scale, 0, 0, Math.PI * 2); G.fill(); G.restore();
  } else if (acc === 'o_trong_suot') {
    G.strokeStyle = 'rgba(226,232,240,0.85)'; G.lineWidth = 2.6 * scale;
    G.beginPath(); G.moveTo(46 * scale, torsoY + 34 * scale); G.lineTo(46 * scale, headCY - 82 * scale); G.stroke();
    G.fillStyle = 'rgba(186,230,253,0.16)';
    G.beginPath(); G.arc(20 * scale, headCY - 62 * scale, 74 * scale, Math.PI * 1.06, Math.PI * 1.94); G.closePath(); G.fill(); G.stroke();
  } else if (acc === 'ly_ca_phe' && !isBack) {
    G.fillStyle = '#f8fafc';
    drawRoundRect(34 * scale, torsoY + 26 * scale, 18 * scale, 22 * scale, 4 * scale); G.fill();
    G.fillStyle = '#92400e'; G.fillRect(36 * scale, torsoY + 32 * scale, 14 * scale, 8 * scale);
    G.strokeStyle = 'rgba(248,250,252,0.55)'; G.lineWidth = 1.6 * scale;
    const sw = Math.sin(t * 3) * 3 * scale;
    G.beginPath(); G.moveTo(43 * scale, torsoY + 22 * scale); G.quadraticCurveTo(43 * scale + sw, torsoY + 10 * scale, 43 * scale, torsoY + 2 * scale); G.stroke();
  } else if (acc === 'cuon_sach' && !isBack) {
    G.fillStyle = '#d97706';
    drawRoundRect(-22 * scale, torsoY + 36 * scale, 44 * scale, 34 * scale, 4 * scale); G.fill();
    G.fillStyle = '#fef3c7'; G.fillRect(-18 * scale, torsoY + 40 * scale, 36 * scale, 4 * scale);
  } else if (acc === 'den_long') {
    const sway = Math.sin(t * 2.2) * 4 * scale;
    G.strokeStyle = T.primary; G.lineWidth = 2 * scale;
    G.beginPath(); G.moveTo(-48 * scale, torsoY + 96 * scale); G.lineTo(-48 * scale + sway, torsoY + 118 * scale); G.stroke();
    const lg = G.createRadialGradient(-48 * scale + sway, torsoY + 132 * scale, 3, -48 * scale + sway, torsoY + 132 * scale, 42 * scale);
    lg.addColorStop(0, 'rgba(254,240,138,0.85)'); lg.addColorStop(1, 'rgba(0,0,0,0)');
    G.fillStyle = lg; G.beginPath(); G.arc(-48 * scale + sway, torsoY + 132 * scale, 42 * scale, 0, Math.PI * 2); G.fill();
    G.fillStyle = '#f59e0b'; G.beginPath(); G.ellipse(-48 * scale + sway, torsoY + 132 * scale, 13 * scale, 16 * scale, 0, 0, Math.PI * 2); G.fill();
  } else if (acc === 'tui_cheo') {
    G.strokeStyle = '#78350f'; G.lineWidth = 4.5 * scale;
    G.beginPath(); G.moveTo(-26 * scale, torsoY + 6 * scale); G.lineTo(34 * scale, torsoY + 86 * scale); G.stroke();
    G.fillStyle = '#92400e';
    drawRoundRect(22 * scale, torsoY + 76 * scale, 28 * scale, 26 * scale, 5 * scale); G.fill();
  }
  G.restore();
}

function drawHost(x, footY, scale, style, pose, t, env, alpha=1.0, silhouette=false, accessory='khong', flipX=false) {
  const pal = getOutfitPalette(style);
  const sit = pose === 'ngoi_tram_tu';
  const walk = pose === 'buoc_di' ? Math.sin(t * 4.2) * 10 * scale : 0;
  const breath = Math.sin(t * 2.2) * 2.2 * scale;
  const isBack = pose === 'quay_lung';
  const blink = (Math.sin(t * 1.15) > 0.96);

  G.save();
  G.globalAlpha = alpha;
  G.translate(x, footY);
  if (flipX) G.scale(-1, 1);
  if (silhouette) G.filter = 'brightness(0.55) saturate(0.2)';

  // Bóng chân
  G.fillStyle = 'rgba(0,0,0,0.45)';
  G.beginPath(); G.ellipse(0, 0, 44 * scale, 9 * scale, 0, 0, Math.PI * 2); G.fill();

  const legDrop = sit ? 42 * scale : 0;
  if (sit) {
    // Ghế đẩu mảnh tối giản khi ngồi trầm tư
    G.strokeStyle = 'rgba(226,232,240,0.45)'; G.lineWidth = 2.4 * scale;
    G.beginPath(); G.moveTo(-46 * scale, -64 * scale); G.lineTo(46 * scale, -64 * scale);
    G.moveTo(-36 * scale, -64 * scale); G.lineTo(-36 * scale, 0);
    G.moveTo(36 * scale, -64 * scale); G.lineTo(36 * scale, 0); G.stroke();
  }

  // Chân / quần / váy / tà áo dài
  if (pal.garment === 'dress') {
    G.fillStyle = pal.coat;
    G.beginPath(); G.moveTo(-34 * scale, -118 * scale + legDrop * 0.4); G.lineTo(34 * scale, -118 * scale + legDrop * 0.4);
    G.lineTo(52 * scale, -14 * scale); G.lineTo(-52 * scale, -14 * scale); G.closePath(); G.fill();
  } else {
    G.fillStyle = pal.pants;
    drawRoundRect(-28 * scale - walk * 0.4, -112 * scale + legDrop, 24 * scale, 100 * scale - legDrop * 0.85, 8 * scale); G.fill();
    drawRoundRect(4 * scale + walk * 0.4, -112 * scale + legDrop, 24 * scale, 100 * scale - legDrop * 0.85, 8 * scale); G.fill();
    if (pal.garment === 'aodai') {
      G.fillStyle = pal.coat;
      drawRoundRect(-32 * scale, -118 * scale + legDrop * 0.5, 28 * scale, 82 * scale - legDrop * 0.3, 8 * scale); G.fill();
      drawRoundRect(4 * scale, -118 * scale + legDrop * 0.5, 28 * scale, 82 * scale - legDrop * 0.3, 8 * scale); G.fill();
    }
  }
  G.fillStyle = '#0f172a';
  drawRoundRect(-31 * scale - walk * 0.4, -16 * scale, 28 * scale, 14 * scale, 6 * scale); G.fill();
  drawRoundRect(3 * scale + walk * 0.4, -16 * scale, 28 * scale, 14 * scale, 6 * scale); G.fill();
  G.fillStyle = '#e2e8f0';
  G.fillRect(-30 * scale - walk * 0.4, -5 * scale, 26 * scale, 3 * scale);
  G.fillRect(4 * scale + walk * 0.4, -5 * scale, 26 * scale, 3 * scale);

  // Thân áo
  const torsoY = -226 * scale + breath + legDrop * 0.65;
  G.fillStyle = pal.coat;
  drawRoundRect(-42 * scale, torsoY, 84 * scale, 122 * scale, 18 * scale); G.fill();
  if (!isBack) {
    if (pal.garment === 'suit' || pal.garment === 'shirt' || pal.garment === 'blouse') {
      G.fillStyle = pal.inner;
      drawRoundRect(-18 * scale, torsoY + 6 * scale, 36 * scale, 98 * scale, 8 * scale); G.fill();
      if (pal.tieColor) {
        G.fillStyle = pal.tieColor;
        G.beginPath(); G.moveTo(0, torsoY + 14 * scale); G.lineTo(-6 * scale, torsoY + 66 * scale); G.lineTo(0, torsoY + 78 * scale); G.lineTo(6 * scale, torsoY + 66 * scale); G.closePath(); G.fill();
      }
      if (pal.garment === 'blouse') {
        G.strokeStyle = '#94a3b8'; G.lineWidth = 1.6 * scale;
        G.strokeRect(14 * scale, torsoY + 42 * scale, 18 * scale, 18 * scale);
      }
    } else if (pal.garment === 'apron') {
      G.fillStyle = pal.inner; drawRoundRect(-22 * scale, torsoY + 4 * scale, 44 * scale, 34 * scale, 8 * scale); G.fill();
      G.fillStyle = '#44403c'; drawRoundRect(-26 * scale, torsoY + 34 * scale, 52 * scale, 82 * scale, 6 * scale); G.fill();
    } else if (pal.garment === 'jacket') {
      G.strokeStyle = '#94a3b8'; G.lineWidth = 2.2 * scale;
      G.beginPath(); G.moveTo(-6 * scale, torsoY + 8 * scale); G.lineTo(8 * scale, torsoY + 114 * scale); G.stroke();
    } else if (pal.garment === 'aodai') {
      G.strokeStyle = pal.inner; G.lineWidth = 2.4 * scale;
      G.beginPath(); G.moveTo(-14 * scale, torsoY + 6 * scale); G.lineTo(14 * scale, torsoY + 6 * scale); G.lineTo(22 * scale, torsoY + 46 * scale); G.stroke();
    } else {
      G.fillStyle = pal.inner;
      drawRoundRect(-22 * scale, torsoY + 6 * scale, 44 * scale, 108 * scale, 10 * scale); G.fill();
      if (pal.garment === 'hoodie') {
        G.strokeStyle = '#f8fafc'; G.lineWidth = 2 * scale;
        G.beginPath(); G.moveTo(-12 * scale, torsoY + 16 * scale); G.lineTo(-12 * scale, torsoY + 48 * scale);
        G.moveTo(12 * scale, torsoY + 16 * scale); G.lineTo(12 * scale, torsoY + 48 * scale); G.stroke();
      } else if (pal.garment === 'cardigan') {
        G.fillStyle = 'rgba(255,255,255,0.65)';
        for (let b = 0; b < 3; b++) { G.beginPath(); G.arc(0, torsoY + 36 * scale + b * 24 * scale, 3 * scale, 0, Math.PI * 2); G.fill(); }
      }
    }
  }

  // Tay theo 16 tư thế
  const armW = 20 * scale;
  G.fillStyle = pal.coat;
  if (pose === 'chi_tay' || pose === 'mo_cua') {
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.save(); G.translate(38 * scale, torsoY + 18 * scale); G.rotate(pose === 'mo_cua' ? -0.35 : -0.18);
    G.fillStyle = pal.coat; drawRoundRect(0, -10 * scale, 92 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(96 * scale, 0, 9.5 * scale, 0, Math.PI * 2); G.fill(); G.restore();
  } else if (pose === 'suy_ngam') {
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.save(); G.translate(34 * scale, torsoY + 26 * scale); G.rotate(-1.85);
    G.fillStyle = pal.coat; drawRoundRect(-8 * scale, -8 * scale, 64 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(58 * scale, 2 * scale, 9 * scale, 0, Math.PI * 2); G.fill(); G.restore();
  } else if (pose === 'khoanh_tay') {
    drawRoundRect(-52 * scale, torsoY + 26 * scale, 104 * scale, armW * 1.15, 10 * scale); G.fill();
    G.strokeStyle = 'rgba(0,0,0,0.28)'; G.lineWidth = 2 * scale;
    G.beginPath(); G.moveTo(-42 * scale, torsoY + 38 * scale); G.lineTo(42 * scale, torsoY + 38 * scale); G.stroke();
  } else if (pose === 'om_nguc') {
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-46 * scale, torsoY + 104 * scale, 9 * scale, 0, Math.PI * 2); G.fill();
    G.save(); G.translate(38 * scale, torsoY + 22 * scale); G.rotate(-2.45);
    G.fillStyle = pal.coat; drawRoundRect(-6 * scale, -8 * scale, 56 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(52 * scale, 2 * scale, 9.5 * scale, 0, Math.PI * 2); G.fill(); G.restore();
  } else if (pose === 'gio_tay_don_gio') {
    G.save(); G.translate(-40 * scale, torsoY + 18 * scale); G.rotate(0.68);
    G.fillStyle = pal.coat; drawRoundRect(-82 * scale, -10 * scale, 82 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(-84 * scale, 0, 9 * scale, 0, Math.PI * 2); G.fill(); G.restore();
    G.save(); G.translate(40 * scale, torsoY + 18 * scale); G.rotate(-0.68);
    G.fillStyle = pal.coat; drawRoundRect(0, -10 * scale, 82 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = pal.skin; G.beginPath(); G.arc(84 * scale, 0, 9 * scale, 0, Math.PI * 2); G.fill(); G.restore();
  } else if (pose === 'cam_dien_thoai') {
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.save(); G.translate(36 * scale, torsoY + 24 * scale); G.rotate(-1.28);
    G.fillStyle = pal.coat; drawRoundRect(-6 * scale, -8 * scale, 60 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = '#38bdf8'; G.shadowColor = '#38bdf8'; G.shadowBlur = 12;
    drawRoundRect(52 * scale, -14 * scale, 14 * scale, 26 * scale, 3 * scale); G.fill(); G.shadowBlur = 0; G.restore();
  } else if (pose === 'cam_ly_ca_phe') {
    drawRoundRect(-56 * scale, torsoY + 8 * scale, armW, 92 * scale, 10 * scale); G.fill();
    G.save(); G.translate(36 * scale, torsoY + 26 * scale); G.rotate(-1.35);
    G.fillStyle = pal.coat; drawRoundRect(-6 * scale, -8 * scale, 54 * scale, armW, 10 * scale); G.fill();
    G.fillStyle = '#f8fafc'; drawRoundRect(46 * scale, -12 * scale, 16 * scale, 20 * scale, 3 * scale); G.fill(); G.restore();
  } else {
    const sw = pose === 'buoc_di' ? walk * 0.45 : 0;
    drawRoundRect(-56 * scale, torsoY + 8 * scale + sw, armW, 94 * scale, 10 * scale); G.fill();
    drawRoundRect(36 * scale, torsoY + 8 * scale - sw, armW, 94 * scale, 10 * scale); G.fill();
    G.fillStyle = pal.skin;
    G.beginPath(); G.arc(-46 * scale, torsoY + 106 * scale + sw, 9 * scale, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(46 * scale, torsoY + 106 * scale - sw, 9 * scale, 0, Math.PI * 2); G.fill();
  }

  // Đầu & cổ
  const headTilt = pose === 'nhin_len' ? -0.14 : pose === 'cui_dau' ? 0.16 : pose === 'quay_nghieng' ? 0.08 : 0;
  const headCY = torsoY - 38 * scale;
  G.save();
  G.translate(0, headCY); G.rotate(headTilt);
  G.fillStyle = pal.skin;
  G.fillRect(-10 * scale, 24 * scale, 20 * scale, 16 * scale);
  G.beginPath(); G.arc(0, 0, 34 * scale, 0, Math.PI * 2); G.fill();

  // Tóc theo 9 kiểu
  G.fillStyle = pal.hair;
  if (isBack) {
    G.beginPath(); G.arc(0, -2 * scale, 36 * scale, 0, Math.PI * 2); G.fill();
  } else {
    const hs = pal.hairStyle || (pal.fem ? 'long' : 'short');
    if (hs === 'long' || hs === 'wavy') {
      drawRoundRect(-38 * scale, -18 * scale, 16 * scale, (hs === 'long' ? 72 : 58) * scale, 8 * scale); G.fill();
      drawRoundRect(22 * scale, -18 * scale, 16 * scale, (hs === 'long' ? 72 : 58) * scale, 8 * scale); G.fill();
    } else if (hs === 'bob') {
      drawRoundRect(-39 * scale, -18 * scale, 17 * scale, 48 * scale, 8 * scale); G.fill();
      drawRoundRect(22 * scale, -18 * scale, 17 * scale, 48 * scale, 8 * scale); G.fill();
    } else if (hs === 'ponytail') {
      G.beginPath(); G.ellipse(36 * scale, -12 * scale, 12 * scale, 28 * scale, 0.35, 0, Math.PI * 2); G.fill();
    } else if (hs === 'bun') {
      G.beginPath(); G.arc(0, -40 * scale, 14 * scale, 0, Math.PI * 2); G.fill();
    }
    G.beginPath(); G.arc(0, -11 * scale, 35 * scale, Math.PI * 1.03, Math.PI * 1.97); G.closePath(); G.fill();
    if (hs === 'messy') {
      G.beginPath(); G.moveTo(-28 * scale, -22 * scale); G.lineTo(-14 * scale, -8 * scale); G.lineTo(-2 * scale, -20 * scale);
      G.lineTo(12 * scale, -7 * scale); G.lineTo(28 * scale, -22 * scale); G.closePath(); G.fill();
    } else if (hs === 'slick') {
      G.beginPath(); G.arc(0, -15 * scale, 35 * scale, Math.PI, 0); G.fill();
    } else {
      G.beginPath(); G.moveTo(-24 * scale, -22 * scale); G.lineTo(-10 * scale, -10 * scale);
      G.lineTo(0, -20 * scale); G.lineTo(14 * scale, -11 * scale); G.lineTo(26 * scale, -22 * scale); G.closePath(); G.fill();
    }

    // Tai & mắt & miệng
    const eyeShiftX = pose === 'quay_nghieng' ? 5 * scale : 0;
    const eyeShiftY = pose === 'nhin_len' ? -4 * scale : pose === 'cui_dau' ? 4 * scale : 0;
    G.fillStyle = pal.skin;
    G.beginPath(); G.arc(-34 * scale, 2 * scale, 5.5 * scale, 0, Math.PI * 2); G.fill();
    G.beginPath(); G.arc(34 * scale, 2 * scale, 5.5 * scale, 0, Math.PI * 2); G.fill();
    G.fillStyle = '#1e1612';
    drawRoundRect(-19 * scale + eyeShiftX, -8 * scale + eyeShiftY, 13 * scale, 3.2 * scale, 2 * scale); G.fill();
    drawRoundRect(6 * scale + eyeShiftX, -8 * scale + eyeShiftY, 13 * scale, 3.2 * scale, 2 * scale); G.fill();
    if (blink) {
      G.fillRect(-17 * scale + eyeShiftX, 2 * scale + eyeShiftY, 10 * scale, 2.5 * scale);
      G.fillRect(7 * scale + eyeShiftX, 2 * scale + eyeShiftY, 10 * scale, 2.5 * scale);
    } else {
      G.fillStyle = '#ffffff';
      G.beginPath(); G.ellipse(-12 * scale + eyeShiftX, 2 * scale + eyeShiftY, 6.2 * scale, 5.2 * scale, 0, 0, Math.PI * 2); G.fill();
      G.beginPath(); G.ellipse(12 * scale + eyeShiftX, 2 * scale + eyeShiftY, 6.2 * scale, 5.2 * scale, 0, 0, Math.PI * 2); G.fill();
      G.fillStyle = '#0f172a';
      G.beginPath(); G.arc(-11.5 * scale + eyeShiftX, 2 * scale + eyeShiftY, 3.4 * scale, 0, Math.PI * 2); G.fill();
      G.beginPath(); G.arc(12.5 * scale + eyeShiftX, 2 * scale + eyeShiftY, 3.4 * scale, 0, Math.PI * 2); G.fill();
      G.fillStyle = '#ffffff';
      G.beginPath(); G.arc(-10.2 * scale + eyeShiftX, 0.6 * scale + eyeShiftY, 1.3 * scale, 0, Math.PI * 2); G.fill();
      G.beginPath(); G.arc(13.8 * scale + eyeShiftX, 0.6 * scale + eyeShiftY, 1.3 * scale, 0, Math.PI * 2); G.fill();
    }
    const mouthOpen = clamp(env * 10.0, 0, 8.5) * scale;
    if (mouthOpen > 1.8 * scale) {
      G.fillStyle = '#5b2323';
      drawRoundRect(-7 * scale + eyeShiftX, 16 * scale - mouthOpen / 2, 14 * scale, mouthOpen, 4 * scale); G.fill();
    } else {
      G.strokeStyle = '#3f2e26'; G.lineWidth = 2.4 * scale;
      G.beginPath(); G.moveTo(-7 * scale + eyeShiftX, 16 * scale); G.lineTo(7 * scale + eyeShiftX, 16 * scale); G.stroke();
    }
  }
  G.restore();

  // Phụ kiện vẽ sau cùng để không bị che
  drawAccessory(accessory, pal, headCY, torsoY, scale, isBack, pose, t);
  G.restore();
}

// ----------------- 12 VỊ TRÍ DÀN DỰNG CHỐNG ĐÈ -----------------
function computeStageLayout(sc, scIdx, p) {
  let pos = sc.position || 'tu_dong';
  if (pos === 'tu_dong') {
    if (sc.pose === 'quay_lung') pos = 'giua_duoi';
    else if (sc.pose === 'mo_cua') pos = 'phai';
    else if (sc.pose === 'hai_nguoi') pos = 'doi_dien';
    else if (sc.pose === 'chi_tay' || sc.pose === 'suy_ngam') pos = 'trai';
    else {
      const autoCycle = ['trai', 'phai', 'goc_trai_sau', 'goc_phai_sau', 'giua_duoi'];
      pos = autoCycle[scIdx % autoCycle.length];
    }
  }

  let showHost = pos !== 'an_nhan_vat';
  let hx = IS_VERT ? W * 0.24 : W * 0.16;
  let footY = IS_VERT ? H * 0.750 : H * 0.90;
  let hostScale = IS_VERT ? 0.84 : 0.96;
  let flipX = false;
  let metX = W * 0.5;
  let metY = IS_VERT ? H * 0.435 : H * 0.50;
  let metScale = IS_VERT ? 0.86 : 0.98;
  let partner = { show: false, x: W * 0.70, scale: hostScale, alpha: 0, flipX: true };

  if (pos === 'trai') {
    hx = IS_VERT ? W * 0.24 : W * 0.16;
    metX = IS_VERT ? W * 0.50 : W * 0.56;
  } else if (pos === 'phai') {
    hx = IS_VERT ? W * 0.70 : W * 0.84;
    flipX = true;
    metX = IS_VERT ? W * 0.50 : W * 0.44;
  } else if (pos === 'giua_duoi') {
    hx = W * 0.50;
    hostScale = IS_VERT ? 0.80 : 0.84;
    footY = IS_VERT ? H * 0.755 : H * 0.93;
    metY = IS_VERT ? H * 0.42 : H * 0.43;
    metScale = IS_VERT ? 0.84 : 0.92;
  } else if (pos === 'goc_trai_sau') {
    hx = IS_VERT ? W * 0.20 : W * 0.12;
    hostScale = IS_VERT ? 0.66 : 0.70;
    footY = IS_VERT ? H * 0.720 : H * 0.84;
    metX = IS_VERT ? W * 0.52 : W * 0.54;
  } else if (pos === 'goc_phai_sau') {
    hx = IS_VERT ? W * 0.74 : W * 0.88;
    hostScale = IS_VERT ? 0.66 : 0.70;
    footY = IS_VERT ? H * 0.720 : H * 0.84;
    flipX = true;
    metX = IS_VERT ? W * 0.48 : W * 0.46;
  } else if (pos === 'can_trai') {
    hx = IS_VERT ? W * 0.28 : W * 0.22;
    hostScale = IS_VERT ? 0.92 : 1.12;
    footY = IS_VERT ? H * 0.765 : H * 0.98;
    metX = IS_VERT ? W * 0.52 : W * 0.60;
    metScale = IS_VERT ? 0.82 : 0.90;
  } else if (pos === 'can_phai') {
    hx = IS_VERT ? W * 0.68 : W * 0.78;
    hostScale = IS_VERT ? 0.92 : 1.12;
    footY = IS_VERT ? H * 0.765 : H * 0.98;
    flipX = true;
    metX = IS_VERT ? W * 0.48 : W * 0.40;
    metScale = IS_VERT ? 0.82 : 0.90;
  } else if (pos === 'doi_dien') {
    hx = IS_VERT ? W * 0.24 : W * 0.24;
    partner = { show: true, x: IS_VERT ? W * 0.70 : W * 0.76, scale: hostScale, alpha: clamp(1 - easeInOut((p - 0.55) / 0.35), 0.15, 0.88), flipX: true };
    metY = IS_VERT ? H * 0.435 : H * 0.46;
    metScale = IS_VERT ? 0.84 : 0.92;
  } else if (pos === 'cung_huong') {
    hx = IS_VERT ? W * 0.32 : W * 0.22;
    partner = { show: true, x: IS_VERT ? W * 0.62 : W * 0.33, scale: hostScale * 0.96, alpha: 0.78, flipX: false };
    metX = IS_VERT ? W * 0.50 : W * 0.62;
  } else if (pos === 'xa_trung_tam') {
    hx = W * 0.50;
    hostScale = IS_VERT ? 0.56 : 0.58;
    footY = IS_VERT ? H * 0.710 : H * 0.82;
    metY = IS_VERT ? H * 0.42 : H * 0.42;
    metScale = IS_VERT ? 0.88 : 0.98;
  } else if (pos === 'an_nhan_vat') {
    showHost = false;
    metX = W * 0.50;
    metY = IS_VERT ? H * 0.48 : H * 0.54;
    metScale = IS_VERT ? 0.96 : 1.08;
  }
  return { showHost, hx, footY, hostScale, flipX, partner, metX, metY, metScale };
}

function drawTopBrand() {
  if (!DATA.show_brand || !DATA.brand) return;
  G.save();
  const txt = String(DATA.brand).toUpperCase();
  const maxW = W * 0.88;
  let sz = IS_VERT ? 36 : 34;
  G.font = `900 ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  while (G.measureText(txt).width > maxW && sz > 20) {
    sz -= 2;
    G.font = `900 ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  }
  G.textAlign = 'center'; G.textBaseline = 'middle'; G.lineWidth = 2.2;
  G.strokeStyle = 'rgba(248,250,252,0.88)';
  G.strokeText(txt, W / 2, IS_VERT ? H * 0.082 : H * 0.068, maxW);
  G.restore();
}

function wrapLines(text, font, maxW) {
  G.font = font;
  const words = String(text || '').trim().split(/\s+/).filter(Boolean);
  if (!words.length) return [];
  const lines = [];
  let cur = '';
  for (const w of words) {
    const cand = cur ? cur + ' ' + w : w;
    if (G.measureText(cand).width <= maxW) {
      cur = cand;
    } else {
      if (cur) lines.push(cur);
      if (G.measureText(w).width <= maxW) {
        cur = w;
      } else {
        let chunk = '';
        for (const ch of w) {
          if (G.measureText(chunk + ch).width > maxW && chunk) {
            lines.push(chunk);
            chunk = ch;
          } else {
            chunk += ch;
          }
        }
        cur = chunk;
      }
    }
  }
  if (cur) lines.push(cur);
  if (lines.length === 2) {
    let bestIdx = -1, bestDiff = 1e9;
    for (let i = 1; i < words.length; i++) {
      const l1 = words.slice(0, i).join(' '), l2 = words.slice(i).join(' ');
      const w1 = G.measureText(l1).width, w2 = G.measureText(l2).width;
      if (w1 <= maxW && w2 <= maxW) {
        const d = Math.abs(w1 - w2);
        if (d < bestDiff) { bestDiff = d; bestIdx = i; }
      }
    }
    if (bestIdx > 0) return [words.slice(0, bestIdx).join(' '), words.slice(bestIdx).join(' ')];
  }
  return lines;
}

function drawSubtitle(beatText, alpha=1.0) {
  beatText = String(beatText || '').replace(/\[[^\]\n]{1,48}\]/g, ' ').replace(/\s+([,.;:!?…])/g, '$1').replace(/\s+/g, ' ').trim();
  if (!beatText) return;
  G.save(); G.globalAlpha = alpha;
  const maxLines = IS_VERT ? 4 : 3;
  const maxW = W * (IS_VERT ? 0.86 : 0.74);
  let sz = IS_VERT ? 36 : 32;
  let font = `italic 700 ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
  let lines = wrapLines(beatText, font, maxW);
  while (lines.length > maxLines && sz > 24) {
    sz -= 2;
    font = `italic 700 ${sz}px "Be Vietnam Pro", "Segoe UI", sans-serif`;
    lines = wrapLines(beatText, font, maxW);
  }
  const y0 = IS_VERT ? H * 0.150 : H * 0.165, lh = sz * 1.32;
  G.font = font; G.textAlign = 'center'; G.textBaseline = 'middle';
  lines.forEach((ln, i) => {
    const yy = y0 + i * lh;
    G.lineWidth = Math.max(5, sz * 0.18); G.strokeStyle = 'rgba(0,0,0,0.92)'; G.lineJoin = 'round';
    G.strokeText(ln, W / 2, yy, maxW); G.fillStyle = '#ffffff'; G.fillText(ln, W / 2, yy, maxW);
  });
  G.restore();
}

function ve(t) {
  let scIdx = 0;
  for (let i = 0; i < SCENES.length; i++) if (t >= SCENES[i].t0) scIdx = i;
  const sc = SCENES[scIdx];
  T = (sc.accent_override && THEMES[sc.accent_override]) ? THEMES[sc.accent_override] : DATA.theme;
  const P = sc.params || { depth: 1.0, rain: 0, stars: 0.45, fog: 0.15, reflect: 0, grid: 1.0, spot: 0.35, snow: 0, wind: 0 };
  const p = clamp((t - sc.t0) / Math.max(0.2, sc.t1 - sc.t0), 0, 1);

  let beat = null;
  for (let i = 0; i < BEATS.length; i++) {
    if (t >= BEATS[i].t0 && t < BEATS[i].t1) { beat = BEATS[i]; break; }
  }
  if (!beat) {
    for (let i = 0; i < BEATS.length; i++) {
      const nxtT0 = (i + 1 < BEATS.length) ? BEATS[i + 1].t0 : (BEATS[i].t1 + 0.22);
      if (t >= BEATS[i].t1 && t < Math.min(BEATS[i].t1 + 0.18, nxtT0)) { beat = BEATS[i]; break; }
    }
  }
  const env = getEnv(t);
  const layout = computeStageLayout(sc, scIdx, p);

  drawAtmosphere(t, P);
  drawSceneBG(sc, t, p);
  drawMetaphor(sc, t, p, layout);

  const curStyle = (sc.host_override && OUTFITS[sc.host_override]) ? sc.host_override : DATA.host_style;
  const curAcc = (sc.accessory_override) ? sc.accessory_override : (DATA.host_accessory || 'khong');

  if (layout.partner.show && layout.partner.alpha > 0.04) {
    const pStyle = curStyle.startsWith('nu') ? 'nam_ao_choang' : 'nu_ao_choang';
    drawHost(layout.partner.x, layout.footY, layout.partner.scale, pStyle, sc.position === 'cung_huong' ? 'quay_lung' : 'dung', t, 0, layout.partner.alpha, true, 'khong', layout.partner.flipX);
  }
  if (layout.showHost) {
    drawHost(layout.hx, layout.footY, layout.hostScale, curStyle, sc.pose, t, env, 1.0, false, curAcc, layout.flipX);
  }

  drawTopBrand();
  if (beat) drawSubtitle(beat.clean_text, clamp(Math.min((t - beat.t0) / 0.22, (beat.t1 + 0.12 - t) / 0.18), 0, 1));
  const fadeEdge = Math.min(clamp((t - sc.t0) / 0.32, 0, 1), clamp((sc.t1 - t) / 0.25, 0, 1));
  if (fadeEdge < 0.99) { G.fillStyle = `rgba(0,0,0,${(1 - fadeEdge) * 0.72})`; G.fillRect(0, 0, W, H); }
}

window.ve = ve;
window.renderBatch = (a, n, fps) => {
  const out = [];
  for (let i = a; i < n; i++) { ve(i / fps); out.push(C.toDataURL('image/jpeg', 0.88)); }
  return out;
};
window.renderFrame = (t) => { ve(t); return C.toDataURL('image/png'); };
ve(0);
</script>
</body>
</html>"""


def _build_html_doc(data: Dict[str, Any], w: int, h: int) -> str:
    payload = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return (
        _HTML_TEMPLATE
        .replace('__W__', str(int(w)))
        .replace('__H__', str(int(h)))
        .replace('__DATA__', payload)
    )


def _render_video(job: Dict[str, Any], out: str) -> Dict[str, Any]:
    t0 = time.time()
    job = IO.normalize_job(job, 'triet_ly')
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
        default_accessory=str(job.get('host_accessory') or 'khong'),
    )
    meta = parsed['meta']
    scenes = parsed['scenes']

    accent_id = str(job.get('accent_theme') or meta['accent_theme']).strip()
    if accent_id not in ACCENT_THEMES:
        accent_id = 'amber_cyan'
    host_style = resolve_outfit_id(str(job.get('host_style') or meta['host_style']), 'nam_hoodie')
    host_accessory = resolve_accessory_id(str(job.get('host_accessory') or meta.get('host_accessory') or 'khong'), 'khong')
    show_brand = job.get('show_brand', True) is not False
    brand_text = GTN.strip_vina_tags(str(job.get('brand') or 'GÓC SUY NGẪM'))[:42] if show_brand else ''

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
    ref_audio_path: str | None = None
    essay_wav: str | None = None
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
                ref_audit = GTN.select_golden_clone_window(cand, ref_wav, ff=FF)
                log(
                    f"[Triết Lý] mẫu giọng clone: {os.path.basename(cand)} -> {ref_audit['duration_s']:.1f}s | "
                    f"F0={ref_audit['f0_hz']:.1f}Hz | spread={ref_audit['f0_spread_st']:.2f}st | "
                    f"SNR={ref_audit['snr_db']:.1f}dB ({ref_audit['verdict']} {ref_audit['score']}/100)"
                )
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
                pause_scale=0.62,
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
            for si in range(1, len(scenes)):
                scenes[si]['t0'] = scenes[si - 1]['t1']
                if scenes[si]['t1'] <= scenes[si]['t0']:
                    scenes[si]['t1'] = round(scenes[si]['t0'] + 0.2, 3)
            if scenes:
                scenes[0]['t0'] = 0.0
                scenes[-1]['t1'] = round(total_s, 3)
            log(
                f"[Triết Lý] tổng hợp liền mạch (Vina-TTS · {voice} · {voice_style}) -> {dur_voice:.1f}s "
                f"| re-roll {essay_res.get('rerolled_essays', 0)} bài "
                f"| kẹp lặng {essay_res.get('gaps_clamped', 0)} chỗ "
                f"| F0 spread {essay_res.get('f0_spread_before_st', 0.0):.2f}->{essay_res.get('f0_spread_after_st', 0.0):.2f}st "
                f"| hi_mi spread {essay_res.get('hi_mi_spread_after_db', 0.0):.2f}dB"
            )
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
                    prev_end = scenes[cur_si]['t1']
                    t_cur += scene_change_gap
                    mid_t = round(0.5 * (prev_end + t_cur), 3)
                    scenes[cur_si]['t1'] = mid_t
                    scenes[si]['t0'] = mid_t
                else:
                    scenes[si]['t0'] = 0.0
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

    voice_qa = None
    strict_lock = bool(job.get('strict_voice_lock', True) is not False)
    try:
        import voice_director as VD

        def _measure_tl_qa(pcm_opt: np.ndarray | None) -> dict | None:
            sc_clips, sc_texts = [], []
            if pcm_opt is not None and scenes:
                for sc in scenes:
                    s0 = max(0, min(pcm_opt.size, int(round(max(0.0, float(sc.get('t0', 0.0)) - pad_start) * SR))))
                    s1 = max(s0, min(pcm_opt.size, int(round(max(0.0, float(sc.get('t1', 0.0)) - pad_start) * SR))))
                    if s1 - s0 >= SR // 4:
                        sc_clips.append(pcm_opt[s0:s1])
                        sc_texts.append(' '.join(sc.get('lines') or []))
            elif giong:
                sc_clips = list(giong)
                sc_texts = [str(it.get('loi') or '') for it in loi_items]
            if not sc_clips:
                return None
            res_qa = VD.audit_program_consistency({'ke': sc_clips}, {'ke': sc_texts}, sr=SR, style=voice_style)
            res_qa['strict_lock'] = strict_lock
            res_qa['vc_applied'] = False
            return res_qa

        voice_qa = _measure_tl_qa(continuous_pcm)
        if voice_qa:
            # bshall/knn-vc (16kHz English LibriSpeech) phá hỏng thanh điệu tiếng Việt nếu tự chạy.
            # Chỉ kích hoạt thủ công khi đặt FORCE_KNNVC=1.
            need_vc = os.environ.get('FORCE_KNNVC') == '1'
            if (
                strict_lock
                and need_vc
                and continuous_pcm is not None
                and ref_audio_path
                and os.path.isfile(ref_audio_path)
                and VD.knnvc_available()
            ):
                try:
                    b_score = int(voice_qa.get('score', 0))
                    b_sim = float(voice_qa.get('min_similarity', 0.0))
                    log(f"[Triết Lý VC] phát hiện lệch giọng (score={b_score}/100, sim_min={b_sim:.3f}, f0={voice_qa.get('f0_spread_st', 0.0):.2f}st) -> chạy khóa kNN-VC...")
                    vc_pcm = VD.convert_voice_knnvc(continuous_pcm, SR, ref_audio_path, topk=4, max_chunk_s=28.0)
                    vc_qa = _measure_tl_qa(vc_pcm)
                    if vc_qa is not None:
                        vc_qa['vc_applied'] = True
                        vc_qa['vc_before_score'] = b_score
                        vc_qa['vc_before_sim'] = round(b_sim, 4)
                        continuous_pcm = vc_pcm
                        if essay_wav:
                            GTN._write_pcm16_wav(essay_wav, continuous_pcm, SR)
                        voice_qa = vc_qa
                        log(
                            f"[Triết Lý VC] xong: score {b_score}->{voice_qa['score']}/100 | "
                            f"sim_min {b_sim:.3f}->{voice_qa['min_similarity']:.3f} | "
                            f"f0={voice_qa['f0_spread_st']:.2f}st"
                        )
                except Exception as _vc_err:
                    log(f"[Triết Lý VC] fallback giữ giọng gốc ({_vc_err})")
            log(
                f"[Triết Lý QA] score={voice_qa['score']}/100 sim_min={voice_qa['min_similarity']:.3f} "
                f"f0={voice_qa['f0_spread_st']:.2f}st cv={voice_qa['sps_cv_pct']:.1f}% "
                f"rms={voice_qa['rms_spread_db']:.2f}dB vc={voice_qa.get('vc_applied', False)}"
            )
    except Exception as _qa_err:
        log(f"[Triết Lý QA] bỏ qua đo đồng nhất: {_qa_err}")

    mix_wav, voice_env = _mix_audio(
        beats, giong, scenes, total_s, music_key, music_vol, work,
        continuous_pcm=continuous_pcm, pad_start_s=pad_start,
    )
    html_doc = _build_html_doc(
        {
            'theme': ACCENT_THEMES[accent_id],
            'themes': ACCENT_THEMES,
            'outfits': OUTFIT_SPECS,
            'host_style': host_style,
            'host_accessory': host_accessory,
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

        s0_t1 = float(scenes[0].get('t1') or 5.0) if scenes else total_s * 0.3
        t_cover = min(max(1.8, s0_t1 * 0.45), max(0.5, total_s - 0.3))
        cover_uri = pg.evaluate('t => window.renderFrame(t)', t_cover)
        tmp_png = os.path.join(work, 'cover.png')
        open(tmp_png, 'wb').write(base64.b64decode(cover_uri.split(',', 1)[1]))
        bia_out = os.path.join(out, 'bia.jpg')
        try:
            import thumbnail_pro as TH
            TH.generate_pro_thumbnail(
                tmp_png, bia_out,
                engine='triet_ly',
                title=meta['title'],
                script=job.get('script', ''),
                width=W, height=H,
                accent_theme=accent_id,
                show_brand=show_brand,
                brand_label=brand_text,
                watermark=job.get('watermark'),
            )
        except Exception as _bia_err:
            log(f'[Triết Lý] fallback bìa gốc: {_bia_err}')
            subprocess.run([FF, '-v', 'error', '-y', '-i', tmp_png, '-q:v', '3', bia_out], check=True)

        vid_tmp = os.path.join(work, 'vid.mp4')
        wm_info = IO.prepare_watermark_overlay(job.get('watermark'), W, H, os.path.join(work, 'wm_overlay.png'))
        if n_frames <= 120:
            extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=1)
            ff_proc = subprocess.Popen(
                [
                    FF, '-v', 'error', '-y',
                    '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-',
                    *extra_in, *filter_args,
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-crf', '20', '-preset', 'veryfast',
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
        else:
            br.close()
            if js_errs:
                raise RuntimeError('Lỗi vẽ JS: ' + js_errs[0])
            json.dump(
                {'html_path': html_path, 'W': W, 'H': H, 'FPS': FPS, 'wm_info': wm_info},
                open(os.path.join(work, 'chunk_meta.json'), 'w', encoding='utf-8'),
                ensure_ascii=False,
            )
            may = max(2, min(4, os.cpu_count() or 2))
            khuc = max(120, -(-n_frames // (may * 2)))
            viec = [(a, min(n_frames, a + khuc)) for a in range(0, n_frames, khuc)]
            log(f'[Triết Lý] dựng song song {len(viec)} khúc trên {may} tiến trình Chromium...')
            chay = []
            while viec or chay:
                while viec and len(chay) < may:
                    a_i, b_i = viec.pop(0)
                    chay.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), '--phan', work, str(a_i), str(b_i)]))
                time.sleep(0.5)
                for proc in chay[:]:
                    if proc.poll() is not None:
                        chay.remove(proc)
                        if proc.returncode != 0:
                            for rem in chay:
                                rem.terminate()
                            raise RuntimeError('Lỗi khi dựng hình Triết Lý song song')
                        log(f'  còn {len(viec) + len(chay)} khúc ({time.time() - t0:.0f}s)')
            chunks = sorted(f for f in os.listdir(work) if f.startswith('chunk_') and f.endswith('.mp4') and not f.endswith('.t.mp4'))
            list_f = os.path.join(work, 'chunks.txt')
            with open(list_f, 'w', encoding='utf-8') as fh:
                fh.write(''.join(f"file '{fn}'\n" for fn in chunks))
            subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list_f, '-c', 'copy', vid_tmp], check=True)

    slug = re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', meta['title'].lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('_')[:48] or 'triet_ly'
    out_mp4_name = f'{slug}.mp4'
    out_mp4_path = os.path.join(out, out_mp4_name)
    aac = os.path.join(work, 'audio.m4a')
    IO.master_audio_to_m4a(
        mix_wav, aac, ff=FF,
        target_lufs=IO.BROADCAST_LUFS, true_peak=IO.BROADCAST_TP, lra=IO.BROADCAST_LRA,
        bitrate=IO.BROADCAST_AUDIO_BITRATE, channels=IO.BROADCAST_AUDIO_CHANNELS, sr=IO.BROADCAST_SR,
    )
    IO.mux_broadcast_mp4(vid_tmp, aac, out_mp4_path, ff=FF, audio_already_m4a=True)
    if (job.get('watermark') or {}).get('enabled') and not wm_info:
        IO.apply_video_watermark(out_mp4_path, job.get('watermark'), ff=FF, width=W, height=H)

    return IO.build_standard_info({
        'ok': True,
        'loai': 'triet_ly',
        'title': meta['title'],
        'seconds': round(total_s, 1),
        'file': out_mp4_name,
        'khung': khung,
        'accent_theme': accent_id,
        'host_style': host_style,
        'host_accessory': host_accessory,
        'phut_dung': round((time.time() - t0) / 60.0, 2),
        'script': job['script'],
        **({'voice_qa': voice_qa} if voice_qa else {}),
    }, engine='triet_ly', job=job, out_mp4_path=out_mp4_path, expected_w=W, expected_h=H)


def phan_render(work_dir: str, a: int, b: int) -> None:
    """Một tiến trình con dựng một khúc hình [a, b) cho Triết Lý (tăng tốc đa nhân)."""
    from playwright.sync_api import sync_playwright
    meta = json.load(open(os.path.join(work_dir, 'chunk_meta.json'), encoding='utf-8'))
    W, H, fps = int(meta['W']), int(meta['H']), int(meta['FPS'])
    html_path = str(meta['html_path'])
    wm_info = meta.get('wm_info')
    ra = os.path.join(work_dir, f'chunk_{a:06d}.mp4')
    extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=1)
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
        ff_proc = subprocess.Popen(
            [
                FF, '-v', 'error', '-y',
                '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(fps), '-i', '-',
                *extra_in, *filter_args,
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-crf', '20', '-preset', 'veryfast',
                '-threads', '2', ra + '.t.mp4',
            ],
            stdin=subprocess.PIPE,
        )
        for i in range(a, b, 24):
            urls = pg.evaluate('([x, y, fps]) => window.renderBatch(x, y, fps)', [i, min(b, i + 24), fps])
            for u in urls:
                ff_proc.stdin.write(base64.b64decode(u.split(',', 1)[1]))
        ff_proc.stdin.close()
        rc = ff_proc.wait()
        br.close()
        if rc != 0 or js_errs:
            raise RuntimeError('Lỗi khúc Triết Lý: ' + (js_errs[0] if js_errs else f'ffmpeg rc={rc}'))
    os.replace(ra + '.t.mp4', ra)


def main() -> int:
    if len(sys.argv) >= 5 and sys.argv[1] == '--phan':
        phan_render(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
        return 0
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
