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

# ==============================================================================
# Voice Style Profiles (calibrated via scripts/train_voice_style.py)
# ==============================================================================

_DEFAULT_STYLE_PROFILES = {
    'expressive_viral': {
        'label': 'Biểu cảm tự nhiên · Sôi nổi kiểu Creator',
        'target_max_pause_s': 0.28,
        'target_pause_s': 0.12,
        'inter_line_gap_s': 0.12,
        'speed_bias': 1.03,
        'pause_scale': 0.80,
        'clause_split': True,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 2.0,
        'eq_pres_db': 2.2,
        'deess_db': -1.8,
        'comp_threshold_db': -17.5,
        'comp_ratio': 2.6,
        'comp_makeup': 1.50,
    },
    'storyteller_pro': {
        'label': 'Kể chuyện biểu cảm Pro',
        'target_max_pause_s': 0.24,
        'target_pause_s': 0.10,
        'inter_line_gap_s': 0.11,
        'speed_bias': 1.06,
        'pause_scale': 0.72,
        'clause_split': True,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 2.2,
        'eq_pres_db': 1.8,
        'deess_db': -2.0,
        'comp_threshold_db': -18.0,
        'comp_ratio': 2.8,
        'comp_makeup': 1.55,
    },
    'cinematic_drama': {
        'label': 'Điện ảnh kịch tính',
        'target_max_pause_s': 0.36,
        'target_pause_s': 0.17,
        'inter_line_gap_s': 0.19,
        'speed_bias': 1.00,
        'pause_scale': 0.90,
        'clause_split': True,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 2.5,
        'eq_pres_db': 2.0,
        'deess_db': -2.2,
        'comp_threshold_db': -19.0,
        'comp_ratio': 2.6,
        'comp_makeup': 1.48,
    },
    'news_anchor': {
        'label': 'Phát thanh viên sắc nét',
        'target_max_pause_s': 0.30,
        'target_pause_s': 0.14,
        'inter_line_gap_s': 0.20,
        'speed_bias': 1.02,
        'pause_scale': 0.85,
        'clause_split': False,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 1.4,
        'eq_pres_db': 2.2,
        'deess_db': -2.4,
        'comp_threshold_db': -17.0,
        'comp_ratio': 3.0,
        'comp_makeup': 1.50,
    },
    'natural': {
        'label': 'Tự nhiên chuẩn phòng thu',
        'target_max_pause_s': 0.42,
        'target_pause_s': 0.18,
        'inter_line_gap_s': 0.22,
        'speed_bias': 1.00,
        'pause_scale': 1.00,
        'clause_split': False,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 1.2,
        'eq_pres_db': 1.2,
        'deess_db': -1.8,
        'comp_threshold_db': -18.0,
        'comp_ratio': 2.0,
        'comp_makeup': 1.20,
    },
    'midnight_essay': {
        'label': 'Radio Đêm Khuya · Trầm Ấm Tự Nhiên',
        'target_max_pause_s': 0.42,
        'target_pause_s': 0.14,
        'inter_line_gap_s': 0.28,
        'speed_bias': 1.00,
        'pause_scale': 0.94,
        'clause_split': False,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 2.8,
        'eq_pres_db': 2.3,
        'deess_db': -1.3,
        'comp_threshold_db': -18.5,
        'comp_ratio': 1.95,
        'comp_makeup': 1.32,
    },
}

_STYLE_PROFILES_CACHE = None


def _load_voice_style_profiles() -> dict:
    global _STYLE_PROFILES_CACHE
    if _STYLE_PROFILES_CACHE is not None:
        return _STYLE_PROFILES_CACHE
    merged = {k: dict(v) for k, v in _DEFAULT_STYLE_PROFILES.items()}
    cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'voice_style_profiles.json')
    if os.path.isfile(cfg_path):
        try:
            with open(cfg_path, 'r', encoding='utf-8') as fh:
                loaded = json.load(fh)
            if isinstance(loaded, dict):
                for k, v in loaded.items():
                    if isinstance(v, dict):
                        base = dict(merged.get(k, _DEFAULT_STYLE_PROFILES['natural']))
                        base.update(v)
                        merged[k] = base
        except Exception:
            pass
    _STYLE_PROFILES_CACHE = merged
    return merged


def get_voice_style_profile(style_name: str = 'natural') -> dict:
    profiles = _load_voice_style_profiles()
    key = str(style_name or 'natural').strip().lower()
    if key in profiles:
        return dict(profiles[key])
    return dict(profiles.get('natural', _DEFAULT_STYLE_PROFILES['natural']))


def build_style_ffmpeg_filter(style_name: str = 'natural') -> str:
    key = str(style_name or 'natural').strip().lower()
    if key == 'natural' or not key:
        return FFMPEG_FILTER_STUDIO
    p = get_voice_style_profile(key)
    eq_low = float(p.get('eq_low_db', 2.2))
    eq_pres = float(p.get('eq_pres_db', 1.8))
    deess = float(p.get('deess_db', -2.0))
    thr = float(p.get('comp_threshold_db', -18.0))
    ratio = float(p.get('comp_ratio', 2.8))
    makeup = float(p.get('comp_makeup', 1.55))
    if key == 'midnight_essay':
        # Radio đêm khuya / Triết lý: ấm áp, thoáng sáng, KHÔNG aecho gây vang rỗng/comb-filter
        return (
            'highpass=f=65,'
            'equalizer=f=175:width_type=o:width=1.35:g=1.60,'
            'equalizer=f=480:width_type=o:width=1.3:g=-0.60,'
            'equalizer=f=3050:width_type=o:width=1.45:g=1.30,'
            'equalizer=f=6200:width_type=o:width=0.9:g=-1.20,'
            'treble=f=8200:width_type=o:width=1.2:g=1.20,'
            'acompressor=threshold=-19.0dB:ratio=1.75:attack=18:release=200:makeup=1.18,'
            'alimiter=limit=0.95'
        )
    return (
        f'highpass=f=75,'
        f'equalizer=f=205:width_type=o:width=1.4:g={eq_low:.2f},'
        f'equalizer=f=3100:width_type=o:width=1.5:g={eq_pres:.2f},'
        f'equalizer=f=6600:width_type=o:width=1.2:g={deess:.2f},'
        f'acompressor=threshold={thr:.1f}dB:ratio={ratio:.2f}:attack=6:release=95:makeup={makeup:.2f},'
        f'alimiter=limit=0.94'
    )


def _concat_crossfade(chunks, sr: int = 44100, fade_ms: float = 18.0) -> np.ndarray:
    """Nối các đoạn PCM mượt bằng cosine crossfade ngắn (tránh tiếng tách/khựng giữa hơi thở và lời)."""
    valid = [np.asarray(c, dtype=np.float32).flatten() for c in chunks if c is not None and len(c) > 0]
    if not valid:
        return np.zeros(0, dtype=np.float32)
    out = valid[0].copy()
    xf = max(8, int(sr * (fade_ms / 1000.0)))
    for nxt in valid[1:]:
        n = min(xf, len(out) // 3, len(nxt) // 3)
        if n >= 8:
            w = np.sin(np.linspace(0.0, math.pi * 0.5, n, dtype=np.float32)) ** 2
            overlap = out[-n:] * (1.0 - w) + nxt[:n] * w
            out = np.concatenate([out[:-n], overlap, nxt[n:]])
        else:
            out = np.concatenate([out, nxt])
    return out


_PHAT_AM_CACHE = None


def _load_phat_am_rules():
    """Tải từ điển phát âm Anh-Việt (phat_am.json) sắp xếp khóa dài trước, biên Unicode an toàn."""
    global _PHAT_AM_CACHE
    if _PHAT_AM_CACHE is not None:
        return _PHAT_AM_CACHE
    rules = []
    cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phat_am.json')
    if os.path.isfile(cfg_path):
        try:
            with open(cfg_path, 'r', encoding='utf-8') as fh:
                raw_map = json.load(fh)
            if isinstance(raw_map, dict):
                items = sorted(raw_map.items(), key=lambda kv: -len(str(kv[0])))
                for k, v in items:
                    ks = str(k or '').strip()
                    vs = str(v or '').strip()
                    if not ks or not vs:
                        continue
                    # Từ viết tắt ngắn <= 2 ký tự (AI, UI, UX, OT, CV) bắt buộc khớp HOA đúng tránh đè từ Việt ('ai')
                    flags = 0 if (len(ks) <= 2 and ks.isupper()) else re.I
                    rx = re.compile(rf'(?<![0-9A-Za-zÀ-ỹ]){re.escape(ks)}(?![0-9A-Za-zÀ-ỹ])', flags)
                    rules.append((rx, vs))
        except Exception:
            pass
    _PHAT_AM_CACHE = rules
    return rules


def chuan_hoa_phat_am(text: str) -> str:
    """Chuẩn hóa phát âm từ mượn/viết tắt Anh-Việt CHỈ khi đưa vào TTS (không sửa phụ đề hiển thị)."""
    s = str(text or '')
    if not s:
        return s
    for rx, repl in _load_phat_am_rules():
        if rx.search(s):
            s = rx.sub(repl, s)
    return s


def parse_dialogue_turns(text: str):
    """Tách đoạn văn có nhiều nhân vật đối thoại ('Tên A: ...' / 'Tên B: ...') nếu có >= 2 người nói.
    Trả về [(speaker, line_text)] hoặc [] nếu là lời dẫn đơn.
    """
    lines = [ln.strip() for ln in str(text or '').splitlines() if ln.strip()]
    if len(lines) < 2:
        return []
    rx = re.compile(r'^([A-ZÀ-Ỹa-zà-ỹ][A-ZÀ-Ỹa-zà-ỹ0-9 _.-]{0,20})\s*:\s*(.+)$')
    parsed = []
    speakers = []
    for ln in lines:
        m = rx.match(ln)
        if not m:
            return []
        sp = m.group(1).strip()
        if sp.upper() in ('TIÊU ĐỀ', 'TIEU DE', 'NHẠC', 'NHAC', 'KHUNG', 'PHONG CÁCH', 'CẢNH', 'THƯƠNG HIỆU', 'CHUYỂN CẢNH'):
            return []
        if sp not in speakers:
            speakers.append(sp)
        parsed.append((sp, m.group(2).strip()))
    return parsed if len(speakers) >= 2 else []


def _render_vocal_cue_pcm(kind: str, sr: int = 44100, female: bool = False, target_rms: float = 0.08, seed: int = 0) -> np.ndarray:
    """Chuyển thẻ phi ngôn ngữ thành khoảng nghỉ tự nhiên sạch (không ghép WAV người lạ gây tiếng cười 'hí hí' lạc giọng)."""
    k = str(kind or 'breath').strip().lower()
    natural_pause_s = {
        'sigh': 0.26,
        'breath': 0.18,
        'gasp': 0.16,
        'chuckle': 0.14,
        'laugh': 0.14,
        'scream': 0.16,
        'sneeze': 0.18,
        'sob': 0.22,
        'throat_clear': 0.20,
    }.get(k, 0.16)
    return np.zeros(max(1, int(sr * natural_pause_s)), dtype=np.float32)


_CLAUSE_QUOTE_RX = re.compile(r'(["“][^"”\n]{6,180}["”])')
_CLAUSE_PIVOT_RX = re.compile(
    r'([,.!?;:]\s+)(?=(?:Thì ra|Nhưng mà|Nhưng rồi|Ai ngờ|Không ngờ|Bỗng nhiên|Hóa ra|Nào ngờ|Đột nhiên)\b)',
    re.I,
)
_CLAUSE_SHOUT_RX = re.compile(r'\b([A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ]{2,}(?:\s+[A-ZÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ]{2,}){1,}[!?]*)\b')


def split_expressive_clauses(text: str, base_emotion: str = 'neutral'):
    """Tách câu kể giàu tương phản thành [(clause_text, clause_emotion, pause_after_s)].
    Chỉ tách khi thực sự có:
    1) Lời thoại trực tiếp trong ngoặc kép ("..." / “...”) lồng trong lời kể.
    2) Tiếng hô/nhấn mạnh VIẾT HOA >= 2 từ (vd: BA THƯƠNG CON!).
    3) Bước ngoặt cảm xúc giữa câu (Thì ra / Nhưng mà / Ai ngờ / Không ngờ / Bỗng nhiên / Hóa ra).
    Câu ngắn (< 10 từ) hoặc đồng nhất giữ nguyên 1 đoạn để tránh ngắt vụn.
    """
    raw = str(text or '').strip()
    base_emo = chuan_cam_xuc(base_emotion)
    if not raw or len(strip_vina_tags(raw).split()) < 10:
        return [(raw, base_emo, 0.0)]

    # 1. Tách lời thoại trực tiếp trong ngoặc kép (CHỈ khi thực sự là câu thoại, tránh cắt ngoặc kép nhấn mạnh)
    if _CLAUSE_QUOTE_RX.search(raw):
        cue_verb_rx = re.compile(r'(?::|nói|hỏi|hét|đáp|gào|thét|nhắn|bảo|kêu)\s*$', re.I)
        matches = list(_CLAUSE_QUOTE_RX.finditer(raw))
        qualifying = []
        for m in matches:
            inner = m.group(1)[1:-1].strip()
            iw = len(inner.split())
            before_ctx = raw[: m.start()].rstrip()
            is_dialogue = (iw >= 5) or (iw >= 3 and bool(cue_verb_rx.search(before_ctx)))
            if is_dialogue:
                qualifying.append(m)
        if qualifying:
            parts = []
            cursor = 0
            for m in qualifying:
                if m.start() > cursor:
                    parts.append((raw[cursor : m.start()].strip(), False))
                parts.append((m.group(1).strip(), True))
                cursor = m.end()
            if cursor < len(raw):
                parts.append((raw[cursor:].strip(), False))
            out = []
            for ps, is_q in parts:
                if not ps:
                    continue
                if is_q:
                    inner = ps[1:-1].strip()
                    if '?!' in inner or '!?' in inner:
                        q_emo = 'surprised'
                    elif inner.endswith('!') or _CLAUSE_SHOUT_RX.search(inner):
                        q_emo = 'dramatic' if base_emo in ('dramatic', 'serious', 'menacing') else 'excited'
                    else:
                        q_emo = infer_vietnamese_emotion(inner, default=base_emo)
                        if q_emo == 'neutral' and any(w in inner.lower() for w in ('thương', 'yêu', 'ơi', 'đừng lo', 'cảm ơn', 'nhớ')):
                            q_emo = 'warm'
                    out.append((ps, q_emo, 0.09))
                else:
                    # Gộp từ nối ngắn (< 3 từ) vào mệnh đề liền kề để tránh gửi request 1-2 từ rời rạc
                    if len(ps.split()) < 3 and out:
                        t_prev, e_prev, _ = out[-1]
                        out[-1] = (f'{t_prev} {ps}', e_prev, 0.09)
                    else:
                        out.append((ps, base_emo, 0.09))
            # Nếu vẫn vượt quá 4 đoạn: GỘP phần đuôi thay vì cắt bỏ (bảo toàn 100% chữ!)
            if len(out) > 4:
                tail_txt = ' '.join(item[0] for item in out[3:])
                out = out[:3] + [(tail_txt, out[3][1], 0.0)]
            if len(out) >= 2:
                t_last, e_last, _ = out[-1]
                out[-1] = (t_last, e_last, 0.0)
                return out

    # 2. Tách tiếng hô/quát viết hoa >= 2 từ
    sm = _CLAUSE_SHOUT_RX.search(raw)
    if sm and sm.start() > 0:
        before = raw[:sm.start()].strip(' ,;:')
        shout = raw[sm.start():sm.end()].strip()
        after = raw[sm.end():].strip(' ,;:')
        if len(before.split()) >= 2 and len(shout.split()) >= 2:
            # Tránh nhận nhầm viết tắt kỹ thuật như AI CEO USB
            if not re.fullmatch(r'(?:AI|CEO|USB|VIP|TV|GDP|KPI|ROI|USD|VND|VNĐ|\s)+', shout):
                shout_emo = 'dramatic' if '!' in shout or len(shout.split()) >= 2 else 'excited'
                out = [(before, base_emo, 0.10), (shout, shout_emo, 0.10 if after else 0.0)]
                if after:
                    out.append((after, infer_vietnamese_emotion(after, default=base_emo), 0.0))
                return out

    # 3. Tách bước ngoặt cảm xúc giữa câu (Thì ra / Nhưng mà / Ai ngờ / Hóa ra / Bỗng nhiên)
    pm = _CLAUSE_PIVOT_RX.search(raw)
    if pm:
        left = raw[:pm.start() + 1].strip()
        right = raw[pm.end():].strip()
        if len(strip_vina_tags(left).split()) >= 4 and len(strip_vina_tags(right).split()) >= 4:
            r_low = right.lower()
            if r_low.startswith(('thì ra', 'nhưng mà')):
                r_emo = infer_vietnamese_emotion(right, default='warm')
            elif r_low.startswith(('bỗng nhiên', 'đột nhiên', 'ai ngờ', 'không ngờ', 'nào ngờ')):
                r_emo = 'surprised'
            else:
                r_emo = infer_vietnamese_emotion(right, default='dramatic')
            if r_emo != base_emo:
                return [(left, base_emo, 0.12), (right, r_emo, 0.0)]

    return [(raw, base_emo, 0.0)]

FEMALE_HINTS = (
    'mẹ', 'me', 'cô', 'co', 'chị', 'chi', 'bà', 'ba', 'nữ', 'nu', 'em gái', 'vợ',
    'lan', 'mai', 'linh', 'vy', 'hà', 'ha', 'hạ', 'an', 'nga', 'hoa', 'trang', 'nhung',
    'ly', 'my', 'thảo', 'thao', 'ngọc', 'ngoc', 'dâu', 'dau', 'mc', 'phi', 'hậu', 'hau',
    'thư', 'thu', 'nương', 'nuong', 'mẫu', 'mau', 'y tá', 'y ta', 'cung nữ', 'ca sĩ',
)

# Tốc độ nền kể chuyện tiếng Việt tự nhiên cho Edge Neural (+14%, liền mạch như người nói chuyện)
BASE_VI_EDGE_RATE = 14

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
    'dramatic':   (1.10, +0.25, 'shout',   0.28, 0.12, 0.0, +1.8),
    'surprised':  (1.12, +0.45, 'bright',  0.28, 0.12, 0.0, +1.2),
    'sad':        (0.96, -0.35, 'soft',    0.44, 0.20, 0.0, -1.4),
    'fear':       (1.08, +0.40, 'soft',    0.30, 0.13, 0.0, -0.6),
    'menacing':   (0.98, -0.45, 'dark',    0.40, 0.18, 0.0, +0.5),
    'smug':       (1.02, -0.20, 'bright',  0.34, 0.15, 0.0, +0.5),
    'funny':      (1.09, +0.35, 'bright',  0.30, 0.13, 0.0, +0.8),
    'excited':    (1.11, +0.35, 'bright',  0.28, 0.12, 0.0, +1.0),
    'determined': (1.07, -0.10, 'shout',   0.30, 0.13, 0.0, +1.3),
    'warm':       (0.99, +0.10, 'warm',    0.38, 0.17, 0.0, -0.6),
    'shy':        (1.00, +0.30, 'warm',    0.36, 0.16, 0.0, -0.8),
    'whisper':    (0.97, -0.25, 'whisper', 0.42, 0.19, 0.0, -2.1),
    'curious':    (1.06, +0.35, 'bright',  0.32, 0.14, 0.0, +0.3),
    'serious':    (1.01, -0.25, 'dark',    0.34, 0.15, 0.0, +0.4),
    'calm':       (0.98, -0.10, 'warm',    0.40, 0.18, 0.0, -0.4),
    'neutral':    (1.04,  0.00, 'studio',  0.32, 0.14, 0.0,  0.0),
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


_EMOJI_RX = re.compile(r'[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F\u200D]+')


def normalize_vietnamese_speech(text: str, preserve_english: bool = False) -> str:
    """Chuẩn hóa giờ, tiền tệ, viết tắt VN, markdown & emoji cho giọng đọc tiếng Việt mượt mà.
    - Bảo toàn nguyên vẹn thẻ `[...]` (gọi trước hoặc sau bước xử lý tag đều an toàn).
    - preserve_english=False (Edge): phiên âm AI/CEO/KPI/ROI/3D/2D sang tiếng Việt.
    - preserve_english=True (Vina/VieNeu/ElevenLabs): giữ nguyên từ tiếng Anh công nghệ.
    """
    t = str(text or '').strip()
    if not t:
        return ''
    saved_tags = []
    def _save_tg(m):
        saved_tags.append(m.group(0))
        return f'\x05{len(saved_tags) - 1}\x06'
    t = re.sub(r'\[[^\]\n]{1,48}\]', _save_tg, t)
    # Xóa emoji / markdown nhấn mạnh / dấu ngoặc kép thừa (chỉ gọi SAU khi split_expressive_clauses đã tách xong)
    t = _EMOJI_RX.sub(' ', t)
    t = re.sub(r'\*\*|__|~~|`', '', t)
    t = re.sub(r'["“”]', ' ', t)
    # Giờ giấc tiếng Việt: 8h30 -> 8 giờ 30, 20h -> 20 giờ, 0:00 -> 0 giờ, lúc 14:30 -> lúc 14 giờ 30
    t = re.sub(r'\b(\d{1,2})\s*[hH]\s*(\d{2})\b', r'\1 giờ \2', t)
    t = re.sub(r'\b(\d{1,2})[hH](?=\s|$|[,.!?;:])', r'\1 giờ', t)
    t = re.sub(r'\b([01]?\d|2[0-3]):00\b', r'\1 giờ', t)
    t = re.sub(
        r'\b(lúc|từ|đến|tới|khoảng|vào|sau|trước|nửa đêm)\s+([01]?\d|2[0-3]):([0-5]\d)\b',
        r'\1 \2 giờ \3',
        t,
        flags=re.I,
    )
    # Tiền tệ & viết tắt Việt Nam
    t = re.sub(r'\b(\d+)\s*tr\s*(\d+)\b', r'\1 triệu \2', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*tr\b', r'\1 triệu', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*tỷ\b', r'\1 tỷ', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*k\b', r'\1 nghìn', t, flags=re.I)
    t = re.sub(r'\b(\d+)\s*đ\b', r'\1 đồng', t, flags=re.I)
    t = re.sub(r'\bTP\.?\s*HCM\b', 'thành phố Hồ Chí Minh', t, flags=re.I)
    t = re.sub(r'\bBĐS\b', 'bất động sản', t)
    t = re.sub(r'\bVNĐ\b|\bVND\b', 'việt nam đồng', t)
    t = re.sub(r'\bVN\b', 'Việt Nam', t)
    t = re.sub(r'\bUSD\b', 'đô la Mỹ', t)
    t = re.sub(r'\b24\s*/\s*7\b', 'hai mươi tư trên bảy', t)
    if not preserve_english:
        t = re.sub(r'\bGDP\b', 'gi đi pi', t)
        t = re.sub(r'\bAI\b', 'ây ai', t)
        t = re.sub(r'\bCEO\b', 'xi i ô', t)
        t = re.sub(r'\bKPI\b', 'cây pi ai', t)
        t = re.sub(r'\bROI\b', 'a ô ai', t)
        t = re.sub(r'\b3D\b', 'ba đê', t)
        t = re.sub(r'\b2D\b', 'hai đê', t)
    t = re.sub(r'\b(\d+)\s*[–-]\s*(\d+)\b', r'\1 đến \2', t)
    t = re.sub(r'(\d)\s*%', r'\1 phần trăm', t)
    t = re.sub(r'\s*[—–]\s*', ', ', t)
    t = re.sub(r'\s*\.{3,}\s*', ', ', t)
    t = re.sub(r'\s*…\s*', ', ', t)
    t = re.sub(r'\s*,\s*([.!?])', r'\1', t)
    t = re.sub(r'(\s*,\s*){2,}', ', ', t)
    t = re.sub(r'\s+', ' ', t).strip(' ,')
    for i_t, tg in enumerate(saved_tags):
        t = t.replace(f'\x05{i_t}\x06', tg)
    return t


def chuan_hoa_tu_nhien(text: str) -> str:
    """Chuyển viết tắt, số, đơn vị tiếng Việt sang dạng đọc mượt mà như người nói chuyện (Edge Neural)."""
    return normalize_vietnamese_speech(text, preserve_english=False)


def chuan_cam_xuc(emotion: str) -> str:
    low = str(emotion or '').strip().lower()
    if low in EMOTIONS:
        return low
    return EMOTION_ALIASES.get(low, 'neutral')


_EMO_RULES = [
    ('surprised', re.compile(r'(\?!|!\?|\b(?:sốc|chấn động|bất ngờ|không thể tin|giật mình|ngỡ ngàng|cái gì|kinh ngạc|vỡ lẽ|hóa ra là)\b)', re.I)),
    ('dramatic',  re.compile(r'\b(?:cảnh báo|sai lầm|cái bẫy|nguy hiểm|đừng bao giờ|tuyệt đối tránh|phẫn nộ|lừa đảo|bắt giữ|phạm tội|diệt khẩu|ác mộng|đe dọa|bóc trần)\b', re.I)),
    ('sad',       re.compile(r'\b(?:buồn(?!\s+cười)|khóc|đau lòng|tội lỗi|trì hoãn|kiệt sức|mệt mỏi|uể oải|cô đơn|mất mát|tiếc nuối|thất bại|trằn trọc|đáng tiếc|rỗng túi|áp lực|tổn thương|bất lực|tụt dốc|gục ngã)\b', re.I)),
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


_RUBBERBAND_CACHE: dict = {}


def _has_rubberband(ff_bin: str = None) -> bool:
    """Kiểm tra FFmpeg có hỗ trợ bộ lọc `rubberband` (dịch F0 bảo toàn formant thanh quản) hay không."""
    exe = _ff(ff_bin)
    if exe in _RUBBERBAND_CACHE:
        return _RUBBERBAND_CACHE[exe]
    ok = False
    try:
        out = subprocess.run(
            [exe, '-hide_banner', '-filters'],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        txt = (out.stdout or '') + '\n' + (out.stderr or '')
        ok = bool(re.search(r'\brubberband\b', txt))
    except Exception:
        ok = False
    _RUBBERBAND_CACHE[exe] = ok
    return ok


def measure_voice_acoustic_signature(wav_path_or_arr, sr: int = None) -> dict:
    """Đo đặc trưng âm học của 1 đoạn giọng nói:
    - `f0_hz`: tần số cơ bản trung vị (75–310 Hz) trên các khung có tiếng nói (voiced autocorrelation).
    - `hi_mi_db`: độ sáng âm sắc (2000–5000 Hz so với 400–2000 Hz, dB).
    - `low_db`: độ dày trầm ngực (100–380 Hz so với 380–1000 Hz, dB).
    - `mid_db`: độ gắt/mũi trung cao (1000–2400 Hz so với 380–1000 Hz, dB).
    - `snr_db`: tỉ lệ dB giữa đỉnh lời nói (p95) và nền lặng (p05) để phát hiện bản mẫu đã lọc sạch.
    """
    from scipy.signal import butter, sosfiltfilt

    empty_sig = {
        'f0_hz': 0.0,
        'hi_mi_db': float('nan'),
        'low_db': float('nan'),
        'mid_db': float('nan'),
        'snr_db': 0.0,
    }
    if isinstance(wav_path_or_arr, (str, os.PathLike)):
        with wave.open(str(wav_path_or_arr), 'rb') as wf:
            in_sr = int(wf.getframerate() or 16000)
            ch = int(wf.getnchannels() or 1)
            sw = int(wf.getsampwidth() or 2)
            raw = wf.readframes(wf.getnframes())
        if sw == 2:
            x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        elif sw == 4:
            x = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
        else:
            x = np.zeros(0, dtype=np.float32)
        if ch > 1 and x.size >= ch:
            x = x.reshape(-1, ch).mean(axis=1)
        cur_sr = in_sr
    else:
        x = np.asarray(wav_path_or_arr, dtype=np.float32).flatten()
        cur_sr = int(sr or 44100)

    if x.size < max(640, cur_sr // 8):
        return empty_sig

    # Giảm tốc độ lấy mẫu về ~16kHz để autocorrelation cực nhanh (<8ms/câu)
    target_sr = 16000
    if cur_sr > target_sr * 1.2:
        step = max(1, int(round(cur_sr / float(target_sr))))
        x = x[::step].copy()
        cur_sr = int(round(cur_sr / float(step)))

    # Lọc bỏ các khung im lặng trước khi đo F0 và cân bằng 3 dải phổ
    hop = max(160, int(0.020 * cur_sr))
    win = max(320, int(0.040 * cur_sr))
    if x.size <= win:
        return empty_sig

    sos = butter(4, [75.0 / (cur_sr * 0.5), 310.0 / (cur_sr * 0.5)], btype='band', output='sos')
    low_sig = sosfiltfilt(sos, x).astype(np.float32)

    all_rms = []
    for i in range(0, x.size - win, hop):
        fr_r = float(np.sqrt(np.mean(x[i : i + win] ** 2) + 1e-12))
        all_rms.append(fr_r)
    if not all_rms:
        return empty_sig
    p95 = float(np.percentile(all_rms, 95))
    p05 = float(np.percentile(all_rms, 5))
    snr_db = float(20.0 * math.log10((p95 + 1e-9) / (p05 + 1e-9)))
    snr_db = max(0.0, min(90.0, snr_db)) if math.isfinite(snr_db) else 0.0
    thr = max(0.010, float(np.percentile(all_rms, 65)) * 0.30)

    lo_lag = max(2, int(cur_sr / 310.0))
    hi_lag = min(win - 2, int(cur_sr / 75.0))
    f0s = []
    voiced_chunks = []
    for idx_f, i in enumerate(range(0, x.size - win, hop)):
        if all_rms[idx_f] < thr:
            continue
        voiced_chunks.append(x[i : i + win])
        fr = low_sig[i : i + win]
        fr = fr - float(fr.mean())
        ac = np.correlate(fr, fr, mode='full')[win - 1 :]
        if ac[0] <= 1e-8 or hi_lag <= lo_lag:
            continue
        pk = lo_lag + int(np.argmax(ac[lo_lag:hi_lag]))
        if ac[pk] / ac[0] > 0.42:
            f0s.append(cur_sr / float(pk))

    f0_hz = float(np.median(f0s)) if f0s else 0.0
    vx = np.concatenate(voiced_chunks) if voiced_chunks else x
    spec = np.abs(np.fft.rfft(vx))
    freqs = np.fft.rfftfreq(vx.size, d=1.0 / cur_sr)

    def _band_rms(lo_f: float, hi_f: float) -> float:
        m = (freqs >= lo_f) & (freqs < hi_f)
        if not np.any(m):
            return 0.0
        return float(np.sqrt(np.mean(spec[m] ** 2) + 1e-18))

    mi_mask = (freqs >= 400.0) & (freqs < 2000.0)
    hi_mask = (freqs >= 2000.0) & (freqs < 5000.0)
    if np.any(mi_mask) and np.any(hi_mask):
        b_mi = float(np.mean(spec[mi_mask]))
        b_hi = float(np.mean(spec[hi_mask]))
        hi_mi_db = float(20.0 * np.log10((b_hi + 1e-9) / (b_mi + 1e-9)))
    else:
        hi_mi_db = float('nan')

    b_low = _band_rms(100.0, 380.0)
    b_m1 = _band_rms(380.0, 1000.0)
    b_m2 = _band_rms(1000.0, 2400.0)
    low_db = float(20.0 * np.log10((b_low + 1e-9) / (b_m1 + 1e-9))) if b_m1 > 0 else float('nan')
    mid_db = float(20.0 * np.log10((b_m2 + 1e-9) / (b_m1 + 1e-9))) if b_m1 > 0 else float('nan')

    return {
        'f0_hz': round(f0_hz, 2),
        'hi_mi_db': round(hi_mi_db, 2) if math.isfinite(hi_mi_db) else float('nan'),
        'low_db': round(low_db, 2) if math.isfinite(low_db) else float('nan'),
        'mid_db': round(mid_db, 2) if math.isfinite(mid_db) else float('nan'),
        'snr_db': round(snr_db, 2),
    }


def _finite_float(val) -> float:
    try:
        fv = float(val)
        return fv if math.isfinite(fv) else float('nan')
    except (TypeError, ValueError):
        return float('nan')


def voice_acoustic_drift(sig: dict, anchor: dict) -> tuple:
    """Tính độ lệch âm học của 1 beat so với neo giọng gốc: `(f0_err_st, spec_err_db, total_score)`."""
    if not sig or not anchor:
        return 0.0, 0.0, 0.0
    f0 = _finite_float(sig.get('f0_hz'))
    a_f0 = _finite_float(anchor.get('anchor_f0', anchor.get('f0_hz')))
    if math.isfinite(a_f0) and a_f0 > 0 and math.isfinite(f0) and 75.0 <= f0 <= 310.0:
        f0_err_st = abs(12.0 * math.log2(a_f0 / f0))
    else:
        f0_err_st = 0.0
    diffs = []
    for s_key, a_key in (('low_db', 'anchor_low'), ('mid_db', 'anchor_mid'), ('hi_mi_db', 'anchor_tilt')):
        sv = _finite_float(sig.get(s_key))
        av = _finite_float(anchor.get(a_key, anchor.get(s_key)))
        if math.isfinite(sv) and math.isfinite(av):
            diffs.append(abs(av - sv))
    spec_err_db = float(sum(diffs) / len(diffs)) if diffs else 0.0
    total_score = f0_err_st + 0.45 * spec_err_db
    emb = sig.get('emb')
    a_emb = anchor.get('anchor_emb', anchor.get('emb'))
    if emb is not None and a_emb is not None:
        try:
            a_v = np.asarray(emb, dtype=np.float32).flatten()
            b_v = np.asarray(a_emb, dtype=np.float32).flatten()
            if a_v.size > 0 and a_v.shape == b_v.shape:
                na, nb = float(np.linalg.norm(a_v)), float(np.linalg.norm(b_v))
                if na > 1e-8 and nb > 1e-8:
                    sim = float(np.clip(np.dot(a_v, b_v) / (na * nb), -1.0, 1.0))
                    total_score += (1.0 - sim) * 4.0
        except Exception:
            pass
    return float(f0_err_st), float(spec_err_db), float(total_score)


def _compute_band_anchor(signatures: list, key: str, ref_signature: dict = None, ref_weight: float = 0.40) -> float:
    vals = sorted(
        v for s in signatures if s
        for v in (_finite_float(s.get(key)),)
        if math.isfinite(v)
    )
    med = float(np.median(vals)) if vals else float('nan')
    ref_v = _finite_float(ref_signature.get(key)) if isinstance(ref_signature, dict) else float('nan')
    if math.isfinite(ref_v) and math.isfinite(med):
        return ref_weight * ref_v + (1.0 - ref_weight) * med
    if math.isfinite(med):
        return med
    return ref_v


def compute_batch_voice_harmonization(
    signatures: list,
    target_f0_deadband_st: float = 0.35,
    max_pitch_st: float = 2.6,
    f0_pull: float = 0.88,
    tilt_deadband_db: float = 0.7,
    max_tilt_db: float = 4.2,
    tilt_pull: float = 0.78,
    low_deadband_db: float = 0.7,
    max_low_db: float = 2.6,
    low_pull: float = 0.70,
    mid_deadband_db: float = 0.7,
    max_mid_db: float = 2.2,
    mid_pull: float = 0.68,
    ref_signature: dict = None,
    ref_weight: float = 0.40,
) -> list:
    """Tính độ chỉnh cao độ (semitones) & EQ 3 dải (trầm ngực · trung mũi · cao sáng) để kéo các cảnh về chung 1 chất giọng."""
    rw = max(0.0, min(0.85, float(ref_weight)))
    valid_f0 = sorted(
        f for s in signatures if s
        for f in (_finite_float(s.get('f0_hz')),)
        if math.isfinite(f) and 75.0 <= f <= 310.0
    )
    med_f0 = float(np.median(valid_f0)) if valid_f0 else 0.0
    ref_f0 = _finite_float(ref_signature.get('f0_hz')) if isinstance(ref_signature, dict) else 0.0
    ref_f0_ok = math.isfinite(ref_f0) and 75.0 <= ref_f0 <= 310.0
    if ref_f0_ok and med_f0 > 0:
        anchor_f0 = float(math.exp(rw * math.log(ref_f0) + (1.0 - rw) * math.log(med_f0)))
    elif med_f0 > 0:
        anchor_f0 = med_f0
    elif ref_f0_ok:
        anchor_f0 = ref_f0
    else:
        anchor_f0 = 0.0

    anchor_low = _compute_band_anchor(signatures, 'low_db', ref_signature=ref_signature, ref_weight=rw)
    anchor_mid = _compute_band_anchor(signatures, 'mid_db', ref_signature=ref_signature, ref_weight=rw)
    anchor_tilt = _compute_band_anchor(signatures, 'hi_mi_db', ref_signature=ref_signature, ref_weight=rw)

    def _band_corr(val, anchor, deadband, max_db, pull):
        if math.isfinite(anchor) and math.isfinite(val):
            diff = anchor - val
            if abs(diff) > deadband:
                return round(float(max(-max_db, min(max_db, diff * pull))), 2)
        return 0.0

    out = []
    for s in signatures:
        f0 = _finite_float(s.get('f0_hz')) if s else 0.0
        pitch_st = 0.0
        if anchor_f0 > 0 and math.isfinite(f0) and 75.0 <= f0 <= 310.0:
            diff_st = 12.0 * math.log2(anchor_f0 / f0)
            if abs(diff_st) > target_f0_deadband_st:
                pitch_st = max(-max_pitch_st, min(max_pitch_st, diff_st * f0_pull))
        low_eq_db = _band_corr(_finite_float(s.get('low_db')) if s else float('nan'), anchor_low, low_deadband_db, max_low_db, low_pull)
        mid_eq_db = _band_corr(_finite_float(s.get('mid_db')) if s else float('nan'), anchor_mid, mid_deadband_db, max_mid_db, mid_pull)
        tilt_db = _band_corr(_finite_float(s.get('hi_mi_db')) if s else float('nan'), anchor_tilt, tilt_deadband_db, max_tilt_db, tilt_pull)
        out.append({
            'pitch_st': round(float(pitch_st), 3),
            'low_eq_db': low_eq_db,
            'mid_eq_db': mid_eq_db,
            'tilt_db': tilt_db,
            'anchor_f0': round(anchor_f0, 2),
            'anchor_low': round(anchor_low, 2) if math.isfinite(anchor_low) else float('nan'),
            'anchor_mid': round(anchor_mid, 2) if math.isfinite(anchor_mid) else float('nan'),
            'anchor_tilt': round(anchor_tilt, 2) if math.isfinite(anchor_tilt) else float('nan'),
        })
    return out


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
    acting_style: str = 'natural',
    pitch_override_semitones: float = None,
    tilt_eq_db: float = 0.0,
    low_eq_db: float = 0.0,
    mid_eq_db: float = 0.0,
) -> str:
    """Áp dụng chuỗi diễn xuất + xử lý âm thanh phòng thu (ưu tiên rubberband bảo toàn formant + EQ 3 dải âm sắc + limiter)."""
    ff_bin = _ff(ff)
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
    use_semi = float(pitch_override_semitones) if pitch_override_semitones is not None else (float(semitones) if apply_pitch else 0.0)
    if abs(use_semi) >= 0.05:
        if _has_rubberband(ff_bin):
            ratio = 2.0 ** (use_semi / 12.0)
            parts.append(f'rubberband=pitch={ratio:.6f}:formant=preserved:pitchq=quality')
        else:
            safe_semi = max(-1.10, min(1.10, use_semi))
            if abs(safe_semi) >= 0.05:
                in_sr = int(sr)
                try:
                    with wave.open(in_wav, 'rb') as wf_in:
                        in_sr = int(wf_in.getframerate() or sr)
                except Exception:
                    in_sr = int(sr)
                ratio = 2.0 ** (safe_semi / 12.0)
                parts.append(f'asetrate={int(round(in_sr * ratio))},aresample={sr}')
                eff_speed = eff_speed / ratio
    at = _atempo_chain(eff_speed)
    if at:
        parts.append(at.rstrip(','))
    if abs(float(gain_db or 0.0)) >= 0.1:
        parts.append(f'volume={float(gain_db):+.2f}dB')
    style_key = str(acting_style or 'natural').strip().lower()
    if style_key != 'natural' and eq_mode != 'whisper':
        parts.append(build_style_ffmpeg_filter(style_key))
    else:
        parts.append(_EQ_PRESETS.get(eq_mode, FFMPEG_FILTER_STUDIO))
    if abs(float(low_eq_db or 0.0)) >= 0.25:
        parts.append(f'lowshelf=f=260:width_type=o:width=1.2:g={float(low_eq_db):+.2f}')
    if abs(float(mid_eq_db or 0.0)) >= 0.25:
        parts.append(f'equalizer=f=1450:width_type=o:width=1.3:g={float(mid_eq_db):+.2f}')
    if abs(float(tilt_eq_db or 0.0)) >= 0.25:
        parts.append(f'treble=f=2200:width_type=o:width=1.2:g={float(tilt_eq_db):+.2f}')
    if tremolo_hz > 0:
        parts.append(f'tremolo=f={tremolo_hz:.1f}:d=0.14')
    parts.append('alimiter=limit=0.94')
    af = ','.join(parts)
    subprocess.run(
        [ff_bin, '-v', 'error', '-y', '-i', in_wav, '-af', af, '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16', out_wav],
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
            tx_try = chuan_hoa_phat_am(tx_try)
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


def doc_edge_tts_batch(items, ff: str = None, sr: int = 44100, concurrency: int = 8, acting_style: str = 'natural', lock_tone: bool = False):
    """Tổng hợp song song hàng loạt câu/cụm thoại chuẩn nhịp người kể chuyện thật:
    - Tách cả thẻ phi ngôn ngữ ([thở dài], [cười], [cười nhẹ], [hắng giọng], [há hốc], [hít thở]) và [nghỉ Xs].
    - Tự suy luận cảm xúc tiếng Việt cho câu không gắn thẻ để lên xuống vui/buồn/bất ngờ/ấm áp rõ rệt.
    - Ghép âm thanh hơi thở/thở dài/cười khớp giới tính giọng đọc + khoảng nghỉ tự nhiên + master phòng thu 1 lần.
    """
    if not items:
        return []
    import vocal_cues as VC
    profile = get_voice_style_profile(acting_style)
    pause_scale = float(profile.get('pause_scale', 1.0))
    use_clause_split = False if lock_tone else bool(profile.get('clause_split', False))
    cue_mix_ratio = float(profile.get('cue_mix_ratio', 0.42))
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
        if lock_tone:
            eff_emo = 'neutral'
        else:
            has_explicit_edge = bool(inline_emo or (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')))
            eff_emo = raw_emo if (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')) else (
                inline_emo or 'neutral'
            )
            if not has_explicit_edge:
                eff_emo = 'neutral'
        segs = VC.parse_paralinguistic_segments(raw_orig)
        if not segs:
            segs = [('text', strip_vina_tags(raw_orig) or ' ')]

        gains_acc = []
        active_emo = eff_emo
        pending_stutter = False
        for s_idx, (stype, sval) in enumerate(segs):
            if stype == 'pause':
                item_timelines[pos].append(('pause', float(sval) * pause_scale))
                continue
            if stype == 'stutter':
                pending_stutter = True
                active_emo = 'surprised'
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
            if pending_stutter:
                seg_text = VC.apply_vietnamese_stutter(seg_text)
                pending_stutter = False
            clauses = split_expressive_clauses(seg_text, active_emo) if use_clause_split else [(seg_text, active_emo, 0.0)]
            for c_idx, (c_text, c_emo, c_pause) in enumerate(clauses):
                if lock_tone:
                    b_rate = BASE_VI_EDGE_RATE + _parse_int(it.get('rate', '+0%'), '%') + int(round((float(it.get('speed', 1.0) or 1.0) - 1.0) * 100))
                    b_pitch = _parse_int(it.get('pitch', '+0Hz'), 'Hz')
                    units = [(strip_vina_tags(c_text), 0.0, 0.0, f'{b_rate:+d}%', f'{b_pitch:+d}Hz', 0.0)]
                else:
                    units = _plan_speaking_units(
                        c_text,
                        emotion=c_emo,
                        idx=idx if (s_idx == 0 and c_idx == 0) else idx + s_idx + c_idx,
                        total=max(total, len(segs) + len(clauses) - 1),
                        base_pitch_hz=_parse_int(it.get('pitch', '+0Hz'), 'Hz'),
                        base_rate_pct=_parse_int(it.get('rate', '+0%'), '%'),
                        speed=float(it.get('speed', 1.0) or 1.0),
                    )
                for clean, pre_p, post_p, r_str, p_str, gain_db in units:
                    gains_acc.append(gain_db)
                    fd, mp3_tmp = tempfile.mkstemp(suffix='.mp3')
                    os.close(fd)
                    entry = (pos, len(flat_chunks), clean, mp3_tmp, v_id, r_str, p_str, pre_p * pause_scale, post_p * pause_scale, gain_db)
                    flat_chunks.append(entry)
                    item_timelines[pos].append(('mp3', entry))
                if c_pause > 0.01:
                    item_timelines[pos].append(('pause', c_pause))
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
        emo_key = chuan_cam_xuc(items[pos].get('emotion', ''))
        cue_rms = emotion_target_rms(emo_key) * cue_mix_ratio
        pieces = []
        cue_n = 0
        for kind, val in timeline:
            if kind == 'pause':
                pieces.append(np.zeros(int(float(val) * sr), dtype=np.float32))
            elif kind == 'cue':
                ck = str(val)
                cue_wav = _render_vocal_cue_pcm(ck, sr=sr, female=is_fem, target_rms=cue_rms, seed=pos * 31 + cue_n)
                pieces.append(cue_wav)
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
        joined = _concat_crossfade(pieces, sr=sr, fade_ms=16.0) if pieces else np.zeros(int(0.5 * sr), dtype=np.float32)
        if joined.size == 0:
            joined = np.zeros(int(0.5 * sr), dtype=np.float32)
        fd, raw_wav = tempfile.mkstemp(suffix='.wav')
        os.close(fd)
        try:
            with wave.open(raw_wav, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes((np.clip(joined, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())
            master_voice_wav(
                raw_wav, out_wav, speed=1.0, gain_db=(0.0 if lock_tone else item_gains[pos]),
                ff=ff_bin, sr=sr, emotion=('neutral' if lock_tone else items[pos].get('emotion', '')),
                apply_pitch=False, acting_style=acting_style,
            )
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
        if len(items) >= 2:
            v_groups = {}
            for p_idx, it_e in enumerate(items):
                v_groups.setdefault(item_voices[p_idx], []).append(p_idx)
            for _vk, p_list in v_groups.items():
                if len(p_list) < 2:
                    continue
                rms_vals = {}
                for p_idx in p_list:
                    ow = items[p_idx]['out_wav']
                    if os.path.isfile(ow):
                        try:
                            with open(ow, 'rb') as fh:
                                arr_m, sr_m = _decode_wav_bytes(fh.read())
                            rv = _active_speech_rms(arr_m, sr_m)
                            if rv > 0.01:
                                rms_vals[p_idx] = (rv, arr_m, sr_m)
                        except Exception:
                            pass
                if len(rms_vals) >= 2:
                    rvs = [v[0] for v in rms_vals.values()]
                    if 20.0 * math.log10(max(rvs) / min(rvs)) > 0.35:
                        tgt_rms = float(np.median(rvs))
                        for p_idx, (rv, arr_m, sr_m) in rms_vals.items():
                            gain = max(0.55, min(1.75, tgt_rms / rv))
                            scaled = arr_m * gain
                            pk = float(np.max(np.abs(scaled))) if scaled.size else 0.0
                            if pk > 0.94:
                                scaled = scaled * (0.94 / pk)
                            _write_pcm16_wav(items[p_idx]['out_wav'], scaled.astype(np.float32), sr_m)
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
    s = normalize_vietnamese_speech(s, preserve_english=True)
    s = re.sub(r'\s*(\[(?:cười|thở dài|hắng giọng)\])\s*', r' \1 ', s, flags=re.I)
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
    custom_backbone = (os.environ.get('VIENEU_BACKBONE_REPO') or '').strip()
    custom_codec = (os.environ.get('VIENEU_CODEC_REPO') or '').strip()
    if custom_backbone:
        try:
            kw = {'backbone_repo': custom_backbone}
            if custom_codec:
                kw['codec_repo'] = custom_codec
            print(f'  [VieNeu] đang nạp checkpoint fine-tuned: {custom_backbone}', flush=True)
            return Vieneu(**kw)
        except Exception as e:
            print(f'  [VieNeu] không nạp được checkpoint tùy chỉnh ({e}), chuyển về mặc định.', flush=True)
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
    if x.size and not np.all(np.isfinite(x)):
        x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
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
    p_scale = float(it.get('pause_scale', 1.0) or 1.0)
    max_pause_s = max(0.18, max_pause_s * p_scale)
    target_pause_s = max(0.08, target_pause_s * p_scale)
    temp = 0.42 if it.get('lock_tone') else max(0.54, min(0.64, 0.58 + dt * 0.5))
    top_k = 12 if it.get('lock_tone') else max(14, min(20, int(round(16 + dk * 0.5))))
    top_p = 0.82 if it.get('lock_tone') else max(0.82, min(0.90, 0.86 + dp * 0.5))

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


def doc_vieneu_batch(items, ff: str = None, sr: int = 44100, max_workers: int = None, progress_cb=None, acting_style: str = 'natural', lock_tone: bool = False):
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
    profile = get_voice_style_profile(acting_style)
    p_scale = float(profile.get('pause_scale', 1.0))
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
            'emotion': ('neutral' if lock_tone else it.get('emotion', '')),
            'speed': float(it.get('speed', 1.0) or 1.0),
            'pause_scale': p_scale,
            'lock_tone': bool(lock_tone),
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

        # Tính anchor_sps từ trung vị các câu hợp lệ, kẹp [4.55, 5.20] (mặc định 4.85 liền mạch tự nhiên)
        valid_sps = sorted(r[3] for r in raw_results if r[4] and r[2] >= 4.5 and math.isfinite(r[3]) and 2.2 <= r[3] <= 8.5)
        if valid_sps:
            mid = len(valid_sps) // 2
            med = valid_sps[mid] if len(valid_sps) % 2 == 1 else 0.5 * (valid_sps[mid - 1] + valid_sps[mid])
            anchor_sps = max(4.55, min(5.20, med))
        else:
            anchor_sps = 4.85

        # Đồng bộ F0 + cân bằng 3 dải âm sắc: toàn batch khi lock_tone=True, hoặc theo từng giọng khi lock_tone=False
        harm_map = {}
        ref_sig_cache = {}
        for it in work_items:
            ra_p = it.get('ref_audio')
            if ra_p and ra_p not in ref_sig_cache and os.path.isfile(str(ra_p)):
                try:
                    ref_sig_cache[ra_p] = measure_voice_acoustic_signature(ra_p)
                except Exception:
                    pass
        if raw_results:
            if lock_tone:
                sigs = [measure_voice_acoustic_signature(r[1]) if r[4] else {'f0_hz': 0.0, 'hi_mi_db': float('nan'), 'low_db': float('nan'), 'mid_db': float('nan')} for r in raw_results]
                single_ref = None
                unique_refs = {it.get('ref_audio') for it in work_items if it.get('ref_audio')}
                if len(unique_refs) == 1:
                    single_ref = ref_sig_cache.get(next(iter(unique_refs)))
                harms = compute_batch_voice_harmonization(sigs, ref_signature=single_ref)
                for r, hm in zip(raw_results, harms):
                    harm_map[r[0]] = hm
            else:
                groups = {}
                for r in raw_results:
                    if not r[4]:
                        continue
                    it_r = work_items[r[0]]
                    sk = str(it_r.get('ref_audio') or it_r.get('voice') or 'default')
                    groups.setdefault(sk, []).append(r)
                for sk, grp in groups.items():
                    if len(grp) < 2:
                        continue
                    grp_sigs = [measure_voice_acoustic_signature(r[1]) for r in grp]
                    grp_hms = compute_batch_voice_harmonization(
                        grp_sigs,
                        target_f0_deadband_st=0.55,
                        max_pitch_st=1.5,
                        f0_pull=0.58,
                        low_pull=0.48,
                        mid_pull=0.48,
                        tilt_pull=0.52,
                        ref_signature=ref_sig_cache.get(sk),
                    )
                    for r, hm in zip(grp, grp_hms):
                        harm_map[r[0]] = hm

        def _master_one(r):
            pos, raw_wav, syl, sps, ok = r
            it = work_items[pos]
            out_wav = it['out_wav']
            emo_key = 'neutral' if lock_tone else chuan_cam_xuc(it.get('emotion', ''))
            tempo_mul, emo_semi, _, _, _, _, emo_gain = VIENEU_EMOTION_ACTING.get(
                emo_key, (1.0, 0.0, 'studio', 0.30, 0.14, 0.0, 0.0)
            )
            base_tempo = compute_human_cadence_tempo(
                sps, anchor_sps=anchor_sps, syllables=syl, user_speed=it['speed'],
                deadband=(0.03 if lock_tone else 0.12), max_shift=(0.20 if lock_tone else 0.16),
            ) if ok else 1.0
            tempo = max(0.75, min(1.42, base_tempo * (1.0 if lock_tone else tempo_mul))) if ok else 1.0
            has_clone = bool(it.get('ref_audio'))
            hm = harm_map.get(pos)
            if lock_tone:
                p_ovr = hm['pitch_st'] if hm else None
                use_apply_pitch = False
            elif hm:
                comb = (float(emo_semi) if not has_clone else 0.0) + float(hm['pitch_st'])
                p_ovr = max(-1.8, min(1.8, comb))
                use_apply_pitch = False
            else:
                p_ovr = None
                use_apply_pitch = (not has_clone)
            master_voice_wav(
                raw_wav, out_wav, speed=tempo, gain_db=(0.0 if lock_tone else emo_gain),
                ff=ff_bin, sr=sr, emotion=emo_key,
                apply_pitch=use_apply_pitch,
                pitch_override_semitones=p_ovr,
                low_eq_db=(hm['low_eq_db'] if hm else 0.0),
                mid_eq_db=(hm['mid_eq_db'] if hm else 0.0),
                tilt_eq_db=(hm['tilt_db'] if hm else 0.0),
                acting_style=acting_style,
            )
            return {'out_wav': out_wav, 'ok': ok, 'syl': syl, 'raw_sps': round(sps, 2), 'tempo': round(tempo, 3)}

        with ThreadPoolExecutor(max_workers=max(2, min(6, cpu_n))) as ex:
            final_meta = list(ex.map(_master_one, raw_results))
        if len(final_meta) >= 2:
            vn_groups = {}
            for p_idx, it_v in enumerate(items):
                sk_v = str(it_v.get('ref_audio') or it_v.get('voice') or 'default').strip()
                vn_groups.setdefault(sk_v, []).append(p_idx)
            for _sk_v, p_list in vn_groups.items():
                if len(p_list) < 2:
                    continue
                rms_vals = {}
                for p_idx in p_list:
                    ow = final_meta[p_idx].get('out_wav')
                    if ow and os.path.isfile(ow):
                        try:
                            with open(ow, 'rb') as fh:
                                arr_m, sr_m = _decode_wav_bytes(fh.read())
                            rv = _active_speech_rms(arr_m, sr_m)
                            if rv > 0.01:
                                rms_vals[p_idx] = (rv, arr_m, sr_m)
                        except Exception:
                            pass
                if len(rms_vals) >= 2:
                    rvs = [v[0] for v in rms_vals.values()]
                    if 20.0 * math.log10(max(rvs) / min(rvs)) > 0.35:
                        tgt_rms = float(np.median(rvs))
                        for p_idx, (rv, arr_m, sr_m) in rms_vals.items():
                            gain = max(0.55, min(1.75, tgt_rms / rv))
                            scaled = arr_m * gain
                            pk = float(np.max(np.abs(scaled))) if scaled.size else 0.0
                            if pk > 0.94:
                                scaled = scaled * (0.94 / pk)
                            _write_pcm16_wav(final_meta[p_idx]['out_wav'], scaled.astype(np.float32), sr_m)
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
# Hiệu chỉnh tốc độ hội thoại tự nhiên (0.98–1.15), nén khoảng lặng giữa các từ (0.11–0.21s)
# để câu đọc trôi chảy liền mạch như người Việt nói chuyện, tuyệt đối KHÔNG bị rề rà từng chữ!
VINA_EMOTION_ACTING = {
    'dramatic':   ('giận',       1.15, 0.85, +0.20, 'shout',   0.26, 0.11, 0.0, +1.7),
    'surprised':  ('ngạc nhiên', 1.14, 0.85, +0.40, 'bright',  0.26, 0.11, 0.0, +1.1),
    'sad':        ('buồn',       0.98, 0.78, -0.35, 'soft',    0.44, 0.21, 0.0, -1.3),
    'fear':       ('ngạc nhiên', 1.11, 0.84, +0.35, 'soft',    0.28, 0.12, 0.0, -0.5),
    'menacing':   ('giận',       1.00, 0.78, -0.45, 'dark',    0.38, 0.18, 0.0, +0.6),
    'smug':       ('vui',        1.05, 0.82, -0.15, 'bright',  0.32, 0.14, 0.0, +0.5),
    'funny':      ('vui',        1.12, 0.85, +0.30, 'bright',  0.28, 0.12, 0.0, +0.8),
    'excited':    ('vui',        1.14, 0.85, +0.35, 'bright',  0.26, 0.11, 0.0, +1.0),
    'determined': ('giận',       1.10, 0.82, -0.05, 'shout',   0.28, 0.12, 0.0, +1.2),
    'warm':       ('dịu dàng',   1.01, 0.79, +0.10, 'warm',    0.38, 0.18, 0.0, -0.5),
    'shy':        ('dịu dàng',   1.03, 0.80, +0.25, 'warm',    0.36, 0.17, 0.0, -0.8),
    'whisper':    ('dịu dàng',   0.99, 0.77, -0.25, 'whisper', 0.42, 0.19, 0.0, -2.2),
    'curious':    ('ngạc nhiên', 1.09, 0.82, +0.25, 'bright',  0.30, 0.13, 0.0, +0.3),
    'serious':    (None,         1.04, 0.79, -0.20, 'dark',    0.32, 0.14, 0.0, +0.4),
    'calm':       ('dịu dàng',   1.00, 0.78, -0.15, 'warm',    0.40, 0.19, 0.0, -0.4),
    'neutral':    (None,         1.07, 0.80,  0.00, 'studio',  0.30, 0.13, 0.0,  0.0),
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
    """Chuyển dấu `...`/`…` thành dấu phẩy mượt để Vina-TTS ngắt nhịp tự nhiên, không chèn thẻ nghỉ giữa câu gây khựng."""
    s = str(text or '').strip()
    if not s:
        return ''
    s = re.sub(r'\s*(?:\.{3,}|…)\s*(?=\S)', ', ', s)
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
    s = normalize_vietnamese_speech(s, preserve_english=True)
    s = chuan_hoa_phat_am(s)
    s = _inject_natural_vina_rhythm(s)
    s = re.sub(r'\s*[—–]\s*', ', ', s)
    saved_tags = []

    def _save_tag(m):
        saved_tags.append(m.group(0))
        return f'\x01{len(saved_tags) - 1}\x02'

    if allow_mood_tags:
        s = _VINA_NATIVE_MOOD_RE.sub(_save_tag, s)
        s = _VINA_PAUSE_ONLY_RE.sub(_save_tag, s)
    else:
        # Khóa tông tuyệt đối: loại bỏ [nghỉ ...] ở ĐẦU/CUỐI beat để không lệch pha khởi phát sau voice.reference, giữ [nghỉ ...] giữa câu
        s = _VINA_PAUSE_ONLY_RE.sub(_save_tag, s)
    s = _ANY_BRACKET_TAG_RE.sub(' ', s)
    s = re.sub(r'(\s*,\s*){2,}', ', ', s)
    s = re.sub(r'\s{2,}', ' ', s).strip(' ,')
    for idx_t, tag in enumerate(saved_tags):
        s = s.replace(f'\x01{idx_t}\x02', tag)
    if not allow_mood_tags:
        s = re.sub(r'^(?:\s*\[\s*(?:nghỉ|ngắt)\s+[\d.,]+\s*(?:ms|s)?\s*\]\s*)+', '', s, flags=re.I)
        s = re.sub(r'(?:\s*\[\s*(?:nghỉ|ngắt)\s+[\d.,]+\s*(?:ms|s)?\s*\]\s*)+$', '', s, flags=re.I)
        s = re.sub(r'\s{2,}', ' ', s).strip(' ,')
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


def _load_audio_mono_any(in_path: str, sr: int = 24000, ff: str = None):
    """Đọc audio/video bất kỳ sang mảng float32 mono (ưu tiên giải mã trực tiếp nếu là WAV đúng sample rate)."""
    p = str(in_path or '').strip()
    if not p or not os.path.isfile(p):
        raise FileNotFoundError(f'Không tìm thấy file âm thanh: {p}')
    if p.lower().endswith('.wav'):
        try:
            with open(p, 'rb') as fh:
                raw_bytes = fh.read()
            arr, wav_sr = _decode_wav_bytes(raw_bytes)
            if wav_sr == sr and arr.size > 0:
                return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32), int(wav_sr)
        except Exception:
            pass
    ff_bin = _ff(ff)
    fd, tmp_wav = tempfile.mkstemp(prefix='aud_dec_', suffix='.wav')
    os.close(fd)
    try:
        subprocess.run(
            [ff_bin, '-v', 'error', '-y', '-i', p, '-vn', '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16', tmp_wav],
            check=True,
        )
        with open(tmp_wav, 'rb') as fh:
            arr, wav_sr = _decode_wav_bytes(fh.read())
        return np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0).astype(np.float32), int(wav_sr)
    finally:
        if os.path.exists(tmp_wav):
            try:
                os.remove(tmp_wav)
            except OSError:
                pass


def _window_f0_timbre_stats(arr: np.ndarray, sr: int, win_s: float = 1.5, step_s: float = 0.75) -> tuple:
    """Đo độ ổn định F0 (semitones) và hi_mi (dB) trên các cửa sổ trượt 1.5s có tiếng nói."""
    x = np.asarray(arr, dtype=np.float32).flatten()
    win = max(int(sr * 0.6), int(round(win_s * sr)))
    step = max(int(sr * 0.25), int(round(step_s * sr)))
    if x.size < win:
        sig = measure_voice_acoustic_signature(x, sr=sr)
        return 0.0, 0.0, (1 if 75.0 <= _finite_float(sig.get('f0_hz')) <= 310.0 else 0)
    f0s = []
    his = []
    for pos in range(0, x.size - win + 1, step):
        seg = x[pos : pos + win]
        _, act = _speech_activity_mask_float(seg, sr)
        act_r = float(np.mean(act)) if act.size else 0.0
        if act_r < 0.35:
            continue
        sg = measure_voice_acoustic_signature(seg, sr=sr)
        f0_v = _finite_float(sg.get('f0_hz'))
        if math.isfinite(f0_v) and 75.0 <= f0_v <= 310.0:
            f0s.append(f0_v)
        hm_v = _finite_float(sg.get('hi_mi_db'))
        if math.isfinite(hm_v):
            his.append(hm_v)
    f0_spread_st = (12.0 * math.log2(max(f0s) / min(f0s))) if len(f0s) >= 2 else 0.0
    hi_mi_spread_db = (max(his) - min(his)) if len(his) >= 2 else 0.0
    return float(f0_spread_st), float(hi_mi_spread_db), len(f0s)


def audit_clone_reference(wav_path: str, ff: str = None) -> dict:
    """Chấm điểm chất lượng mẫu giọng clone (thời lượng <= 8s, SNR, độ ổn định F0 đơn thanh khu, clipping, tỷ lệ thoại)."""
    arr, sr = _load_audio_mono_any(wav_path, sr=24000, ff=ff)
    dur_s = float(arr.size) / float(sr) if sr > 0 else 0.0
    peak = float(np.max(np.abs(arr))) if arr.size else 0.0
    _, act = _speech_activity_mask_float(arr, sr)
    active_ratio = float(np.mean(act)) if act.size else 0.0
    sig = measure_voice_acoustic_signature(arr, sr=sr)
    f0_hz = _finite_float(sig.get('f0_hz'))
    f0_hz = f0_hz if math.isfinite(f0_hz) else 0.0
    hi_mi_db = _finite_float(sig.get('hi_mi_db'))
    hi_mi_db = hi_mi_db if math.isfinite(hi_mi_db) else 0.0
    snr_db = _finite_float(sig.get('snr_db'))
    snr_db = snr_db if math.isfinite(snr_db) else 0.0
    f0_spread_st, hi_mi_spread_db, _ = _window_f0_timbre_stats(arr, sr, win_s=1.5, step_s=0.75)

    score = 100
    notes = []
    if dur_s < 4.0:
        score -= 20
        notes.append(f'Thời lượng quá ngắn ({dur_s:.1f}s < 4.0s), nên thu ít nhất 6–7.5s.')
    elif dur_s < 5.5:
        score -= 10
        notes.append(f'Thời lượng hơi ngắn ({dur_s:.1f}s), lý tưởng là 6.5–7.8s.')
    elif dur_s > 8.0:
        score -= 12
        notes.append(f'Thời lượng dài quá 8.0s ({dur_s:.1f}s); engine tự cắt ở 8s, nên chọn trước cửa sổ vàng 7.5s.')

    if snr_db < 20.0:
        score -= 25
        notes.append(f'SNR thấp ({snr_db:.1f} dB < 20 dB), có thể dính nhạc nền hoặc ồn phòng.')
    elif snr_db < 30.0:
        score -= 12
        notes.append(f'SNR trung bình ({snr_db:.1f} dB), nên lọc nhẹ tiếng ồn trước khi nhân bản.')

    if f0_spread_st > 3.5:
        score -= 22
        notes.append(f'F0 dao động mạnh ({f0_spread_st:.2f} st > 3.5 st), dễ làm giọng clone nhảy tông giữa các cảnh.')
    elif f0_spread_st > 2.4:
        score -= 10
        notes.append(f'F0 hơi biến thiên ({f0_spread_st:.2f} st); nếu muốn khóa tông chặt hơn nên chọn đoạn đều giọng.')

    if peak >= 0.98:
        score -= 15
        notes.append(f'Mẫu bị vỡ đỉnh/clipping (peak={peak:.3f} >= 0.98).')

    if active_ratio < 0.45:
        score -= 18
        notes.append(f'Quá nhiều khoảng lặng (active={active_ratio*100:.0f}% < 45%).')
    elif active_ratio < 0.55:
        score -= 8
        notes.append(f'Tỷ lệ tiếng nói hơi thưa (active={active_ratio*100:.0f}%).')

    score = int(max(0, min(100, score)))
    verdict = 'DAT_CHUAN' if score >= 80 else ('CHAP_NHAN' if score >= 60 else 'CAN_LOC_THEM')
    return {
        'duration_s': round(dur_s, 2),
        'active_ratio': round(active_ratio, 3),
        'f0_hz': round(f0_hz, 1),
        'f0_spread_st': round(f0_spread_st, 2),
        'hi_mi_db': round(hi_mi_db, 2),
        'hi_mi_spread_db': round(hi_mi_spread_db, 2),
        'snr_db': round(snr_db, 1),
        'peak': round(peak, 3),
        'score': score,
        'verdict': verdict,
        'notes': notes,
    }


def select_golden_clone_window(
    in_path: str,
    out_wav: str,
    min_s: float = 6.0,
    target_s: float = 7.5,
    max_s: float = 7.8,
    ff: str = None,
) -> dict:
    """Chọn tự động cửa sổ vàng đơn thanh khu (6.0–7.8s) sạch nhất, đều F0 nhất & SNR cao nhất từ mọi file mẫu giọng."""
    ff_bin = _ff(ff)
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    sr = 24000
    arr, _ = _load_audio_mono_any(in_path, sr=sr, ff=ff_bin)
    dur_s = float(arr.size) / float(sr) if sr > 0 else 0.0
    if arr.size == 0:
        raise ValueError('File âm thanh mẫu rỗng.')

    if dur_s <= max_s:
        seg = arr.copy()
        win_m, act_m = _speech_activity_mask_float(seg, sr)
        act_idx = np.flatnonzero(act_m)
        if act_idx.size > 0:
            lead_s = (int(act_idx[0]) * win_m) / float(sr)
            tail_s = (seg.size - (int(act_idx[-1]) + 1) * win_m) / float(sr)
            if lead_s > 0.35 or tail_s > 0.35:
                i0 = max(0, int(act_idx[0]) * win_m - int(0.08 * sr))
                i1 = min(seg.size, (int(act_idx[-1]) + 1) * win_m + int(0.12 * sr))
                if (i1 - i0) / float(sr) >= min(min_s, dur_s * 0.8):
                    seg = seg[i0:i1].copy()
        pk = float(np.max(np.abs(seg))) if seg.size else 0.0
        sig_s = measure_voice_acoustic_signature(seg, sr=sr)
        snr_s = _finite_float(sig_s.get('snr_db'))
        snr_s = snr_s if math.isfinite(snr_s) else 0.0
        if snr_s >= 18.0 and pk <= 0.97:
            _write_pcm16_wav(out_wav, seg, sr)
        else:
            fd_t, tmp_in = tempfile.mkstemp(prefix='gold_in_', suffix='.wav')
            os.close(fd_t)
            try:
                _write_pcm16_wav(tmp_in, seg, sr)
                subprocess.run(
                    [
                        ff_bin, '-v', 'error', '-y', '-i', tmp_in,
                        '-af', 'highpass=f=70,afftdn=nf=-25,alimiter=limit=0.95',
                        '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16',
                        out_wav,
                    ],
                    check=True,
                )
            finally:
                if os.path.exists(tmp_in):
                    try:
                        os.remove(tmp_in)
                    except OSError:
                        pass
        rep = audit_clone_reference(out_wav, ff=ff_bin)
        rep['selected_start_s'] = 0.0
        rep['selected_dur_s'] = round(seg.size / float(sr), 2)
        rep['source_dur_s'] = round(dur_s, 2)
        return rep

    win_s = min(float(target_s), float(max_s))
    win_n = int(round(win_s * sr))
    max_start = max(0, arr.size - win_n)
    raw_stride_s = 0.5
    if (max_start / float(sr)) / raw_stride_s > 60.0:
        raw_stride_s = max(0.5, (max_start / float(sr)) / 60.0)
    stride_n = max(1, int(round(raw_stride_s * sr)))

    starts = list(range(0, max_start + 1, stride_n))
    if starts and starts[-1] < max_start:
        starts.append(max_start)

    best_score = -1e18
    best_start = 0
    best_snr = 0.0
    best_pk = 0.0
    for pos in starts:
        seg = arr[pos : pos + win_n]
        pk = float(np.max(np.abs(seg))) if seg.size else 0.0
        _, act = _speech_activity_mask_float(seg, sr)
        act_r = float(np.mean(act)) if act.size else 0.0
        sig_c = measure_voice_acoustic_signature(seg, sr=sr)
        snr_c = _finite_float(sig_c.get('snr_db'))
        snr_c = snr_c if math.isfinite(snr_c) else 0.0
        f0_sp, hm_sp, n_f0 = _window_f0_timbre_stats(seg, sr, win_s=1.5, step_s=0.75)

        score = -abs(act_r - 0.78) * 30.0
        if act_r < 0.55:
            score -= (0.55 - act_r) * 80.0
        if n_f0 < 2:
            score -= 18.0
        else:
            score -= f0_sp * 6.0
        score -= hm_sp * 1.5
        score += min(snr_c, 50.0) * 0.45
        if pk > 0.96:
            score -= 20.0
        if score > best_score:
            best_score = score
            best_start = pos
            best_snr = snr_c
            best_pk = pk

    best_seg = arr[best_start : best_start + win_n].copy()
    fade_n = min(int(0.015 * sr), max(1, best_seg.size // 8))
    if fade_n > 2:
        best_seg[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        best_seg[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)

    if best_snr >= 18.0 and best_pk <= 0.96:
        _write_pcm16_wav(out_wav, best_seg, sr)
    else:
        fd_t, tmp_in = tempfile.mkstemp(prefix='gold_in_', suffix='.wav')
        os.close(fd_t)
        try:
            _write_pcm16_wav(tmp_in, best_seg, sr)
            subprocess.run(
                [
                    ff_bin, '-v', 'error', '-y', '-i', tmp_in,
                    '-af', 'highpass=f=70,afftdn=nf=-25,alimiter=limit=0.95',
                    '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16',
                    out_wav,
                ],
                check=True,
            )
        finally:
            if os.path.exists(tmp_in):
                try:
                    os.remove(tmp_in)
                except OSError:
                    pass

    rep = audit_clone_reference(out_wav, ff=ff_bin)
    rep['selected_start_s'] = round(best_start / float(sr), 2)
    rep['selected_dur_s'] = round(best_seg.size / float(sr), 2)
    rep['source_dur_s'] = round(dur_s, 2)
    return rep


def _wav_duration_safe(path: str) -> float:
    try:
        with wave.open(path, 'rb') as wf:
            fr = wf.getframerate() or 0
            return (wf.getnframes() / float(fr)) if fr > 0 else 0.0
    except Exception:
        try:
            arr, sr = _load_audio_mono_any(path, sr=24000)
            return (arr.size / float(sr)) if sr > 0 else 0.0
        except Exception:
            return 0.0


def doc_vina_batch(
    items,
    ff: str = None,
    sr: int = 44100,
    phat_am_map=None,
    base_url: str = None,
    max_workers: int = 4,
    progress_cb=None,
    allow_mood_shift: bool = True,
    acting_style: str = 'natural',
    lock_tone: bool = False,
):
    """Tổng hợp hàng loạt giọng đọc bằng vina-tts (vina-tts-micro Rust, siêu nhanh ~13x + 5 sắc thái gốc):
    - Nếu không truyền `base_url`, tự khởi chạy 1 tiến trình `vina-tts serve` cục bộ trên cổng động localhost.
    - Đồng bộ từ điển phát âm (`phat_am_map`) qua POST /v1/words.
    - Đăng ký giọng nhân bản (`ref_audio`) qua POST /v1/voices?name=... và tự xóa ở finally:.
    - Chạy song song tối đa 4 request qua POST /v1/audio/speech (loudness=None để giữ tương phản RMS động!).
    - Áp dụng nén khoảng lặng theo cảm xúc + master_voice_wav(..., engine_mode='vina', acting_style=acting_style).
    """
    if not items:
        return []
    ff_bin = _ff(ff)
    profile = get_voice_style_profile(acting_style)
    p_scale = float(profile.get('pause_scale', 1.0))
    eff_allow_mood = False if lock_tone else bool(allow_mood_shift)
    use_clause_split = False if lock_tone else bool(profile.get('clause_split', False))
    cue_mix_ratio = float(profile.get('cue_mix_ratio', 0.42))
    proc = None
    srv_url = (base_url or '').rstrip('/')
    clone_ids = []
    clone_map = {}
    clone_ref_sigs = {}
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

        # Đăng ký giọng nhân bản (nếu có ref_audio); tự chọn cửa sổ vàng <= 7.8s nếu mẫu dài hơn ngưỡng
        for it in items:
            ra = str(it.get('ref_audio') or '').strip()
            if ra and ra not in clone_map and os.path.isfile(ra):
                upload_ra = ra
                if _wav_duration_safe(ra) > 7.85:
                    fd_g, tmp_gold = tempfile.mkstemp(prefix='vina_gold_', suffix='.wav')
                    os.close(fd_g)
                    tmp_files.append(tmp_gold)
                    try:
                        select_golden_clone_window(ra, tmp_gold, ff=ff_bin)
                        upload_ra = tmp_gold
                    except Exception:
                        upload_ra = ra
                cid = 'studio_clone_' + hashlib.md5(ra.encode('utf-8')).hexdigest()[:10]
                try:
                    ref_sig = measure_voice_acoustic_signature(upload_ra)
                except Exception:
                    ref_sig = {}
                clone_ref_sigs[ra] = ref_sig
                use_denoise_off = float(ref_sig.get('snr_db') or 0.0) >= 34.0
                with open(upload_ra, 'rb') as fh:
                    raw_ref = fh.read()
                q_name = urllib.parse.quote(cid, safe='')
                denoise_q = '&denoise=false' if use_denoise_off else ''
                req = urllib.request.Request(
                    f'{srv_url}/v1/voices?name={q_name}{denoise_q}',
                    data=raw_ref,
                    headers={'Content-Type': 'audio/wav'},
                    method='POST',
                )
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    if resp.status >= 400:
                        raise RuntimeError(f'Không đăng ký được giọng clone lên vina-tts (HTTP {resp.status}).')
                clone_map[ra] = cid
                clone_ids.append(cid)

        def _synth_one(pos: int, defer_master: bool = False):
            import vocal_cues as VC
            it = items[pos]
            out_wav = it['out_wav']
            raw_text = str(it.get('text') or '').strip()
            inline_emo = extract_bracket_emotion(raw_text)
            raw_emo = str(it.get('emotion') or '').strip()
            explicit_emo = bool(inline_emo or (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')))
            if lock_tone:
                eff_emo_in = 'neutral'
            else:
                eff_emo_in = inline_emo if (inline_emo and (not raw_emo or raw_emo.lower() in ('neutral', 'bình thường', 'thuong'))) else (
                    raw_emo if (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')) else 'neutral'
                )
            emo_key = 'neutral' if lock_tone else chuan_cam_xuc(eff_emo_in)
            vina_mood, vina_speed, vina_temp, _, _, max_pause_s, target_pause_s, _, emo_gain = (
                VINA_EMOTION_ACTING.get(emo_key, VINA_EMOTION_ACTING['neutral'])
            )
            if lock_tone:
                vina_mood = None
                vina_speed = 1.0
                emo_gain = 0.0
                max_pause_s = 0.36
                target_pause_s = 0.16
            else:
                if not explicit_emo:
                    vina_mood = None
                    emo_gain = 0.0
                    vina_speed = round(max(0.97, min(1.04, vina_speed)), 3)
                max_pause_s = max(0.18, max_pause_s * p_scale)
                target_pause_s = max(0.08, target_pause_s * p_scale)

            ra = str(it.get('ref_audio') or '').strip()
            is_clone = ra in clone_map
            voice_name = clone_map[ra] if is_clone else (str(it.get('voice') or '').strip() or 'Hải Đăng')
            speaker_key = ra if is_clone else voice_name
            is_fem = voice_name.lower() in _VINA_FEMALE_VOICES
            user_speed = float(it.get('speed', 1.0) or 1.0)
            eff_speed = round(max(0.70, min(1.50, user_speed * (1.0 if lock_tone else vina_speed))), 3)
            # Khóa cố định seed theo TÊN GIỌNG để 100% các câu giữ nguyên âm sắc 1 người đọc
            voice_seed = 1000 + (int(hashlib.md5(voice_name.encode('utf-8')).hexdigest()[:6], 16) % 50000)
            # Cân bằng sampling tự nhiên cho giọng kể chuyện (không khóa quá thấp gây méo/sụp codec)
            eff_rep = 1.16
            if lock_tone:
                if is_clone:
                    base_temp = 0.36
                    req_top_k = 10
                    req_top_p = 0.78
                    eff_rep = 1.16
                else:
                    base_temp = 0.44
                    req_top_k = 12
                    req_top_p = 0.82
                    eff_rep = 1.16
            elif is_clone:
                base_temp = 0.40
                req_top_k = 10
                req_top_p = 0.76
            else:
                base_temp = 0.48
                req_top_k = 12
                req_top_p = 0.82

            segs = VC.parse_paralinguistic_segments(raw_text)
            has_cues = (not lock_tone) and any(sk in ('cue', 'stutter') for sk, _ in segs)

            def _call_vina_seg(seg_txt: str, seg_mood: str | None, seg_max_p: float, seg_tgt_p: float, seed_override=None):
                spoken = _clean_text_for_vina(seg_txt, allow_mood_tags=eff_allow_mood)
                if is_clone and spoken:
                    spoken = re.sub(r'(?:\.{2,}|…+)\s*$', '.', spoken)
                if not spoken:
                    return np.zeros(0, dtype=np.float32), sr, 0.0, 0.0
                pl = {
                    'input': spoken,
                    'voice': voice_name,
                    'speed': eff_speed,
                    'temperature': base_temp,
                    'repetition_penalty': eff_rep,
                    'seed': voice_seed if seed_override is None else int(seed_override),
                    'loudness': None,
                    'response_format': 'wav',
                    'sample_rate': 48000,
                }
                if req_top_k is not None:
                    pl['top_k'] = int(req_top_k)
                if req_top_p is not None:
                    pl['top_p'] = float(req_top_p)
                if eff_allow_mood and seg_mood and not _VINA_LEADING_MOOD_RE.match(spoken):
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
                if defer_master:
                    return {
                        'pos': pos,
                        'raw_wav': raw_wav,
                        'out_wav': out_wav,
                        'ok': True,
                        'skip_master': True,
                        'syl': 0.0,
                        'raw_sps': 0.0,
                        'eff_speed': eff_speed,
                        'user_speed': user_speed,
                        'cadence_tempo': 1.0,
                        'emo_key': 'neutral',
                        'emo_gain': 0.0,
                        'speaker_key': speaker_key,
                        'is_clone': is_clone,
                        'voice_seed': voice_seed,
                        'raw_text': raw_text,
                        'max_pause_s': max_pause_s,
                        'target_pause_s': target_pause_s,
                        'mood': 'normal',
                    }
                master_voice_wav(raw_wav, out_wav, speed=1.0, gain_db=0.0, ff=ff_bin, sr=sr, emotion='neutral', engine_mode='vina')
                return {'out_wav': out_wav, 'ok': True, 'syl': 0.0, 'raw_sps': 0.0, 'tempo': 1.0, 'mood': 'normal'}

            if has_cues:
                # Tổng hợp từng đoạn lời sạch & ghép âm thanh hơi thở/thở dài/cười thật đúng vị trí
                pieces = []
                total_syl = 0.0
                active_mood = vina_mood
                out_sr = 48000
                cue_idx = 0
                pending_stutter = False
                for sk, sv in segs:
                    if sk == 'pause':
                        pieces.append(np.zeros(int(float(sv) * out_sr * p_scale), dtype=np.float32))
                    elif sk == 'stutter':
                        pending_stutter = True
                        active_mood = VINA_EMOTION_ACTING.get('surprised', VINA_EMOTION_ACTING['neutral'])[0]
                    elif sk == 'cue':
                        ck = str(sv)
                        cue_rms = emotion_target_rms(emo_key) * cue_mix_ratio
                        cue_wav = _render_vocal_cue_pcm(ck, sr=out_sr, female=is_fem, target_rms=cue_rms, seed=pos * 31 + cue_idx)
                        pieces.append(cue_wav)
                        hint = VC.cue_mood_hint(ck)
                        if hint:
                            active_mood = VINA_EMOTION_ACTING.get(hint, VINA_EMOTION_ACTING['neutral'])[0]
                        cue_idx += 1
                    else:
                        t_seg = str(sv)
                        if pending_stutter:
                            t_seg = VC.apply_vietnamese_stutter(t_seg)
                            pending_stutter = False
                        sub_clauses = split_expressive_clauses(t_seg, emo_key) if use_clause_split else [(t_seg, emo_key, 0.0)]
                        for sc_txt, sc_emo, sc_pause in sub_clauses:
                            sc_mood = VINA_EMOTION_ACTING.get(sc_emo, VINA_EMOTION_ACTING['neutral'])[0] if len(sub_clauses) >= 2 else active_mood
                            a_seg, a_sr, syl_s, _ = _call_vina_seg(sc_txt, sc_mood, max_pause_s, target_pause_s)
                            if a_seg.size:
                                if a_sr != out_sr:
                                    out_sr = a_sr
                                pieces.append(a_seg)
                                total_syl += syl_s
                            if sc_pause > 0.01:
                                pieces.append(np.zeros(int(sc_pause * out_sr), dtype=np.float32))
                arr = _concat_crossfade(pieces, sr=out_sr, fade_ms=18.0) if pieces else np.zeros(int(0.4 * out_sr), dtype=np.float32)
                if arr.size == 0:
                    arr = np.zeros(int(0.4 * out_sr), dtype=np.float32)
                src_sr = out_sr
                syl = total_syl
                act_all = _measure_active_speech_sec(arr, src_sr)
                sps = syl / max(act_all, 0.05)
                used_mood = vina_mood or 'cue+auto'
                cadence_tempo = 1.0
            elif use_clause_split:
                clauses = split_expressive_clauses(raw_text, emo_key)
                if len(clauses) >= 2:
                    pieces = []
                    total_syl = 0.0
                    out_sr = 48000
                    for c_txt, c_emo, c_pause in clauses:
                        c_mood = VINA_EMOTION_ACTING.get(c_emo, VINA_EMOTION_ACTING['neutral'])[0]
                        a_seg, a_sr, syl_s, _ = _call_vina_seg(c_txt, c_mood, max_pause_s, target_pause_s)
                        if a_seg.size:
                            if a_sr != out_sr:
                                out_sr = a_sr
                            pieces.append(a_seg)
                            total_syl += syl_s
                        if c_pause > 0.01:
                            pieces.append(np.zeros(int(c_pause * out_sr), dtype=np.float32))
                    arr = _concat_crossfade(pieces, sr=out_sr, fade_ms=16.0) if pieces else np.zeros(int(0.4 * out_sr), dtype=np.float32)
                    src_sr = out_sr
                    syl = total_syl
                    act_all = _measure_active_speech_sec(arr, src_sr)
                    sps = syl / max(act_all, 0.05)
                    used_mood = f'{vina_mood or "auto"}+clause'
                    cadence_tempo = 1.0
                else:
                    target_sps = max(4.45, min(5.45, 4.70 * vina_speed * user_speed))
                    arr, src_sr, syl, sps = _call_vina_seg(raw_text, vina_mood, max_pause_s, target_pause_s)
                    if arr.size == 0:
                        arr = np.zeros(int(0.4 * sr), dtype=np.float32)
                        src_sr = sr
                    if syl >= 6.0 and (sps < 3.6 or sps > 6.4):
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
            else:
                target_sps = max(5.05 * user_speed, min(5.65 * user_speed, 5.25 * user_speed)) if lock_tone else max(4.45, min(5.45, 4.70 * vina_speed * user_speed))
                arr, src_sr, syl, sps = _call_vina_seg(raw_text, vina_mood, max_pause_s, target_pause_s)
                if arr.size == 0:
                    arr = np.zeros(int(0.4 * sr), dtype=np.float32)
                    src_sr = sr
                if not lock_tone and syl >= 6.0 and (sps < 3.6 or sps > 6.4):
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
                used_mood = vina_mood if (eff_allow_mood and vina_mood) else 'normal'

            fd, raw_wav = tempfile.mkstemp(prefix='vina_raw_', suffix='.wav')
            os.close(fd)
            tmp_files.append(raw_wav)
            _write_pcm16_wav(raw_wav, arr, src_sr)
            if defer_master:
                return {
                    'pos': pos,
                    'raw_wav': raw_wav,
                    'out_wav': out_wav,
                    'ok': True,
                    'skip_master': False,
                    'syl': syl,
                    'raw_sps': sps,
                    'eff_speed': eff_speed,
                    'user_speed': user_speed,
                    'cadence_tempo': cadence_tempo,
                    'emo_key': emo_key,
                    'emo_gain': emo_gain,
                    'speaker_key': speaker_key,
                    'is_clone': is_clone,
                    'voice_name': voice_name,
                    'voice_seed': voice_seed,
                    'base_temp': base_temp,
                    'eff_rep': eff_rep,
                    'req_top_k': req_top_k,
                    'req_top_p': req_top_p,
                    'raw_text': raw_text,
                    'max_pause_s': max_pause_s,
                    'target_pause_s': target_pause_s,
                    'mood': 'normal' if lock_tone else used_mood,
                }
            master_voice_wav(
                raw_wav, out_wav, speed=cadence_tempo, gain_db=(0.0 if lock_tone else emo_gain),
                ff=ff_bin, sr=sr, emotion=('neutral' if lock_tone else emo_key),
                apply_pitch=(not lock_tone and not is_clone),
                engine_mode='vina',
                acting_style=acting_style,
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
        # Pass 1: Tổng hợp toàn bộ raw PCM song song
        raw_results = [None] * len(items)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(_synth_one, pos, True): pos for pos in range(len(items))}
            for fut in futs:
                pos = futs[fut]
                raw_results[pos] = fut.result()

        if lock_tone:
            sigs = [
                measure_voice_acoustic_signature(r['raw_wav']) if (r and not r.get('skip_master'))
                else {'f0_hz': 0.0, 'hi_mi_db': float('nan'), 'low_db': float('nan'), 'mid_db': float('nan')}
                for r in raw_results
            ]
            # Gom nhóm theo speaker_key để hỗ trợ cả batch 1 hoặc nhiều giọng clone
            groups = {}
            for r in raw_results:
                if r and not r.get('skip_master'):
                    groups.setdefault(r['speaker_key'], []).append(r['pos'])

            # Pass 1.5: Best-of-5 Acoustic Outlier Re-Ranking (ưu tiên mạnh cho giọng clone vốn dễ trôi tông hơn giọng gốc)
            reroll_tasks = []
            for sk, pos_list in groups.items():
                grp_sigs = [sigs[p] for p in pos_list]
                grp_ref = clone_ref_sigs.get(sk)
                is_grp_clone = grp_ref is not None
                init_hms = compute_batch_voice_harmonization(
                    grp_sigs,
                    target_f0_deadband_st=1.2,
                    max_pitch_st=0.0,
                    f0_pull=0.0,
                    low_deadband_db=1.2,
                    max_low_db=1.2,
                    low_pull=0.45,
                    mid_deadband_db=1.2,
                    max_mid_db=1.2,
                    mid_pull=0.45,
                    tilt_deadband_db=1.2,
                    max_tilt_db=1.2,
                    tilt_pull=0.45,
                    ref_signature=grp_ref,
                    ref_weight=(0.22 if len(pos_list) >= 3 else (0.45 if is_grp_clone else 0.30)),
                )
                anchor = {
                    'anchor_f0': init_hms[0]['anchor_f0'],
                    'anchor_low': init_hms[0]['anchor_low'],
                    'anchor_mid': init_hms[0]['anchor_mid'],
                    'anchor_tilt': init_hms[0]['anchor_tilt'],
                }
                for p in pos_list:
                    r = raw_results[p]
                    if r['syl'] < 2.5:
                        continue
                    f0_e, sp_e, sc_e = voice_acoustic_drift(sigs[p], anchor)
                    f0_thr = 1.15
                    sp_thr = 1.75
                    if f0_e > f0_thr or sp_e > sp_thr:
                        reroll_tasks.append((p, anchor, sc_e))

            def _reroll_outlier(task):
                p, anchor, best_score = task
                r = raw_results[p]
                spoken = _clean_text_for_vina(r['raw_text'], allow_mood_tags=False)
                if r['is_clone'] and spoken:
                    spoken = re.sub(r'(?:\.{2,}|…+)\s*$', '.', spoken)
                if not spoken:
                    return None
                best_wav = None
                best_sr = 48000
                best_sps = r['raw_sps']
                best_sig = sigs[p]
                for k in (1, 2, 3, 4, 5):
                    cand_seed = int(r['voice_seed']) + 101 * k
                    pl = {
                        'input': spoken,
                        'voice': r['voice_name'],
                        'speed': r['eff_speed'],
                        'temperature': r['base_temp'],
                        'repetition_penalty': r.get('eff_rep', 1.22 if r['is_clone'] else 1.20),
                        'seed': cand_seed,
                        'loudness': None,
                        'response_format': 'wav',
                        'sample_rate': 48000,
                    }
                    if r['req_top_k'] is not None:
                        pl['top_k'] = int(r['req_top_k'])
                    if r['req_top_p'] is not None:
                        pl['top_p'] = float(r['req_top_p'])
                    try:
                        wb, st_code = _http_json(
                            f'{srv_url}/v1/audio/speech',
                            method='POST',
                            payload=pl,
                            timeout=120.0,
                        )
                        if st_code != 200 or len(wb) < 100:
                            continue
                        a_raw, a_sr = _decode_wav_bytes(wb)
                        if a_raw.size < int(a_sr * 0.08):
                            continue
                        a_comp = compress_long_internal_pauses(
                            a_raw, a_sr, max_pause_s=r['max_pause_s'], target_pause_s=r['target_pause_s']
                        )
                        c_sig = measure_voice_acoustic_signature(a_comp, sr=a_sr)
                        c_f0_e, c_sp_e, c_sc = voice_acoustic_drift(c_sig, anchor)
                        if c_sc < best_score:
                            best_score = c_sc
                            best_wav = a_comp
                            best_sr = a_sr
                            act_sec = _measure_active_speech_sec(a_comp, a_sr)
                            best_sps = r['syl'] / max(act_sec, 0.05)
                            best_sig = c_sig
                        if c_f0_e <= 0.35 and c_sp_e <= 0.80:
                            break
                    except Exception:
                        continue
                if best_wav is not None:
                    _write_pcm16_wav(r['raw_wav'], best_wav, best_sr)
                    return (p, best_sps, best_sig)
                return None

            if reroll_tasks:
                with ThreadPoolExecutor(max_workers=workers) as ex:
                    for rr in ex.map(_reroll_outlier, reroll_tasks):
                        if rr is not None:
                            rp, rsps, rsig = rr
                            raw_results[rp]['raw_sps'] = rsps
                            sigs[rp] = rsig

            # Pass 2: Tính trung vị tốc độ (anchor_sps) + harmonizer cuối (F0 + 3 dải phổ)
            valid_sps = sorted(
                r['raw_sps'] for r in raw_results
                if r and not r.get('skip_master') and r['syl'] >= 4.5 and math.isfinite(r['raw_sps']) and 2.5 <= r['raw_sps'] <= 8.5
            )
            u0 = float(items[0].get('speed', 1.0) or 1.0) if items else 1.0
            if valid_sps:
                mid = len(valid_sps) // 2
                med = valid_sps[mid] if len(valid_sps) % 2 == 1 else 0.5 * (valid_sps[mid - 1] + valid_sps[mid])
                anchor_sps = max(4.75 * u0, min(5.45 * u0, med))
            else:
                anchor_sps = 5.00 * u0

            harms = [None] * len(items)
            for sk, pos_list in groups.items():
                grp_ref = clone_ref_sigs.get(sk)
                is_grp_clone = grp_ref is not None
                grp_hms = compute_batch_voice_harmonization(
                    [sigs[p] for p in pos_list],
                    target_f0_deadband_st=1.2,
                    max_pitch_st=0.0,
                    f0_pull=0.0,
                    low_deadband_db=1.2,
                    max_low_db=1.2,
                    low_pull=0.45,
                    mid_deadband_db=1.2,
                    max_mid_db=1.2,
                    mid_pull=0.45,
                    tilt_deadband_db=1.2,
                    max_tilt_db=1.2,
                    tilt_pull=0.45,
                    ref_signature=grp_ref,
                    ref_weight=(0.22 if len(pos_list) >= 3 else (0.45 if is_grp_clone else 0.30)),
                )
                for p, hm in zip(pos_list, grp_hms):
                    harms[p] = hm

            # Pass 3: Master song song — KHÔNG dịch cao độ (tránh méo tiếng Việt), chỉ kéo atempo nhẹ khi tốc độ quá lệch
            def _master_locked(pair):
                r, hm = pair
                if r.get('skip_master') or hm is None:
                    master_voice_wav(r['raw_wav'], r['out_wav'], speed=1.0, gain_db=0.0, ff=ff_bin, sr=sr, emotion='neutral', engine_mode='vina')
                    return {'out_wav': r['out_wav'], 'ok': True, 'syl': 0.0, 'raw_sps': 0.0, 'tempo': 1.0, 'mood': 'normal'}
                use_ct = 1.0
                if r['syl'] >= 4.5 and math.isfinite(r['raw_sps']) and (r['raw_sps'] < 3.2 or r['raw_sps'] > 6.8):
                    use_ct = compute_human_cadence_tempo(
                        r['raw_sps'], anchor_sps=anchor_sps, syllables=r['syl'],
                        user_speed=1.0, deadband=0.12, max_shift=0.06,
                    )
                master_voice_wav(
                    r['raw_wav'], r['out_wav'], speed=use_ct, gain_db=0.0,
                    ff=ff_bin, sr=sr, emotion='neutral',
                    apply_pitch=False,
                    pitch_override_semitones=0.0,
                    low_eq_db=hm['low_eq_db'],
                    mid_eq_db=hm['mid_eq_db'],
                    tilt_eq_db=hm['tilt_db'],
                    engine_mode='vina',
                    acting_style=acting_style,
                )
                return {
                    'out_wav': r['out_wav'],
                    'ok': True,
                    'syl': r['syl'],
                    'raw_sps': round(r['raw_sps'], 2),
                    'tempo': round(r['eff_speed'] * use_ct, 3),
                    'mood': 'normal',
                }

            results = [None] * len(items)
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futs = {ex.submit(_master_locked, (raw_results[pos], harms[pos])): pos for pos in range(len(items))}
                done_n = 0
                for fut in futs:
                    pos = futs[fut]
                    results[pos] = fut.result()
                    done_n += 1
                    if progress_cb:
                        progress_cb(done_n, len(items), items[pos])

            # Khóa đều âm lượng chủ động (Active-RMS) giữa mọi câu cùng người nói khi độ lệch > 0.5 dB
            if len(results) >= 2:
                for sk, pos_list in groups.items():
                    if len(pos_list) < 2:
                        continue
                    rms_vals = {}
                    for p in pos_list:
                        ow = results[p]['out_wav']
                        if os.path.isfile(ow):
                            try:
                                with open(ow, 'rb') as fh:
                                    arr_m, sr_m = _decode_wav_bytes(fh.read())
                                rv = _active_speech_rms(arr_m, sr_m)
                                if rv > 0.01:
                                    rms_vals[p] = (rv, arr_m, sr_m)
                            except Exception:
                                pass
                    if len(rms_vals) >= 2:
                        rvs = [v[0] for v in rms_vals.values()]
                        spread_db = 20.0 * math.log10(max(rvs) / min(rvs))
                        if spread_db > 0.35:
                            tgt_rms = float(np.median(rvs))
                            for p, (rv, arr_m, sr_m) in rms_vals.items():
                                gain = max(0.65, min(1.55, tgt_rms / rv))
                                scaled = arr_m * gain
                                pk = float(np.max(np.abs(scaled))) if scaled.size else 0.0
                                if pk > 0.92:
                                    scaled = scaled * (0.92 / pk)
                                _write_pcm16_wav(results[p]['out_wav'], scaled.astype(np.float32), sr_m)
            return results

        # Nhánh lock_tone=False: đồng bộ chặt THEO TỪNG NHÂN VẬT/NGƯỜI DẪN (Best-of-4 + Harmonizer + Active-RMS lock)
        groups = {}
        for r in raw_results:
            if r and not r.get('skip_master'):
                groups.setdefault(r['speaker_key'], []).append(r['pos'])

        sigs_u = [
            measure_voice_acoustic_signature(r['raw_wav']) if (r and not r.get('skip_master'))
            else {'f0_hz': 0.0, 'hi_mi_db': float('nan'), 'low_db': float('nan'), 'mid_db': float('nan')}
            for r in raw_results
        ]
        reroll_u = []
        for sk, pos_list in groups.items():
            if len(pos_list) < 2:
                continue
            grp_sigs = [sigs_u[p] for p in pos_list]
            init_hms = compute_batch_voice_harmonization(
                grp_sigs,
                target_f0_deadband_st=1.2,
                max_pitch_st=0.0,
                f0_pull=0.0,
                low_deadband_db=1.2,
                max_low_db=1.2,
                low_pull=0.45,
                mid_deadband_db=1.2,
                max_mid_db=1.2,
                mid_pull=0.45,
                tilt_deadband_db=1.2,
                max_tilt_db=1.2,
                tilt_pull=0.45,
                ref_signature=clone_ref_sigs.get(sk),
            )
            anchor_u = {
                'anchor_f0': init_hms[0]['anchor_f0'],
                'anchor_low': init_hms[0]['anchor_low'],
                'anchor_mid': init_hms[0]['anchor_mid'],
                'anchor_tilt': init_hms[0]['anchor_tilt'],
            }
            for p in pos_list:
                r = raw_results[p]
                if r['syl'] < 2.5:
                    continue
                f0_e, sp_e, sc_e = voice_acoustic_drift(sigs_u[p], anchor_u)
                if f0_e > 1.15 or sp_e > 1.75:
                    reroll_u.append((p, anchor_u, sc_e))

        def _reroll_unlocked(task):
            p, anchor_u, best_score = task
            r = raw_results[p]
            spoken = _clean_text_for_vina(r['raw_text'], allow_mood_tags=False)
            if not spoken:
                return None
            best_wav = None
            best_sr = 48000
            best_sps = r['raw_sps']
            best_sig = sigs_u[p]
            for k in (1, 2, 3, 4):
                pl = {
                    'input': spoken,
                    'voice': r['voice_name'],
                    'speed': r['eff_speed'],
                    'temperature': r['base_temp'],
                    'repetition_penalty': r.get('eff_rep', 1.18),
                    'seed': int(r['voice_seed']) + 97 * k,
                    'loudness': None,
                    'response_format': 'wav',
                    'sample_rate': 48000,
                }
                if r['req_top_k'] is not None:
                    pl['top_k'] = int(r['req_top_k'])
                if r['req_top_p'] is not None:
                    pl['top_p'] = float(r['req_top_p'])
                try:
                    wb, st_code = _http_json(f'{srv_url}/v1/audio/speech', method='POST', payload=pl, timeout=120.0)
                    if st_code != 200 or len(wb) < 100:
                        continue
                    a_raw, a_sr = _decode_wav_bytes(wb)
                    if a_raw.size < int(a_sr * 0.08):
                        continue
                    a_comp = compress_long_internal_pauses(a_raw, a_sr, max_pause_s=r['max_pause_s'], target_pause_s=r['target_pause_s'])
                    c_sig = measure_voice_acoustic_signature(a_comp, sr=a_sr)
                    c_f0_e, c_sp_e, c_sc = voice_acoustic_drift(c_sig, anchor_u)
                    if c_sc < best_score:
                        best_score = c_sc
                        best_wav = a_comp
                        best_sr = a_sr
                        act_sec = _measure_active_speech_sec(a_comp, a_sr)
                        best_sps = r['syl'] / max(act_sec, 0.05)
                        best_sig = c_sig
                    if c_f0_e <= 0.40 and c_sp_e <= 0.90:
                        break
                except Exception:
                    continue
            if best_wav is not None:
                _write_pcm16_wav(r['raw_wav'], best_wav, best_sr)
                return (p, best_sps, best_sig)
            return None

        if reroll_u:
            with ThreadPoolExecutor(max_workers=workers) as ex:
                for rr in ex.map(_reroll_unlocked, reroll_u):
                    if rr is not None:
                        rp, rsps, rsig = rr
                        raw_results[rp]['raw_sps'] = rsps
                        sigs_u[rp] = rsig

        harms = [None] * len(items)
        for sk, pos_list in groups.items():
            if len(pos_list) < 2:
                continue
            grp_sigs = [sigs_u[p] for p in pos_list]
            grp_hms = compute_batch_voice_harmonization(
                grp_sigs,
                target_f0_deadband_st=1.2,
                max_pitch_st=0.0,
                f0_pull=0.0,
                low_deadband_db=1.2,
                max_low_db=1.2,
                low_pull=0.45,
                mid_deadband_db=1.2,
                max_mid_db=1.2,
                mid_pull=0.45,
                tilt_deadband_db=1.2,
                max_tilt_db=1.2,
                tilt_pull=0.45,
                ref_signature=clone_ref_sigs.get(sk),
            )
            for p, hm in zip(pos_list, grp_hms):
                harms[p] = hm

        def _master_unlocked(pair):
            r, hm = pair
            if r.get('skip_master'):
                master_voice_wav(r['raw_wav'], r['out_wav'], speed=1.0, gain_db=0.0, ff=ff_bin, sr=sr, emotion='neutral', engine_mode='vina')
                return {'out_wav': r['out_wav'], 'ok': True, 'syl': 0.0, 'raw_sps': 0.0, 'tempo': 1.0, 'mood': 'normal'}
            emo_key = r['emo_key']
            master_voice_wav(
                r['raw_wav'], r['out_wav'], speed=r['cadence_tempo'], gain_db=r['emo_gain'],
                ff=ff_bin, sr=sr, emotion=emo_key,
                apply_pitch=False,
                pitch_override_semitones=0.0,
                low_eq_db=(hm['low_eq_db'] if hm else 0.0),
                mid_eq_db=(hm['mid_eq_db'] if hm else 0.0),
                tilt_eq_db=(hm['tilt_db'] if hm else 0.0),
                engine_mode='vina',
                acting_style=acting_style,
            )
            return {
                'out_wav': r['out_wav'],
                'ok': True,
                'syl': r['syl'],
                'raw_sps': round(r['raw_sps'], 2),
                'tempo': round(r['eff_speed'] * r['cadence_tempo'], 3),
                'mood': r['mood'],
            }

        results = [None] * len(items)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(_master_unlocked, (raw_results[pos], harms[pos])): pos for pos in range(len(items))}
            done_n = 0
            for fut in futs:
                pos = futs[fut]
                results[pos] = fut.result()
                done_n += 1
                if progress_cb:
                    progress_cb(done_n, len(items), items[pos])

        # Khóa đều âm lượng chủ động (Active-RMS) theo từng nhân vật khi độ lệch > 0.35 dB
        if len(results) >= 2:
            for sk, pos_list in groups.items():
                if len(pos_list) < 2:
                    continue
                rms_vals = {}
                for p in pos_list:
                    ow = results[p]['out_wav']
                    if os.path.isfile(ow):
                        try:
                            with open(ow, 'rb') as fh:
                                arr_m, sr_m = _decode_wav_bytes(fh.read())
                            rv = _active_speech_rms(arr_m, sr_m)
                            if rv > 0.01:
                                rms_vals[p] = (rv, arr_m, sr_m)
                        except Exception:
                            pass
                if len(rms_vals) >= 2:
                    rvs = [v[0] for v in rms_vals.values()]
                    if 20.0 * math.log10(max(rvs) / min(rvs)) > 0.35:
                        tgt_rms = float(np.median(rvs))
                        for p, (rv, arr_m, sr_m) in rms_vals.items():
                            gain = max(0.55, min(1.70, tgt_rms / rv))
                            scaled = arr_m * gain
                            pk = float(np.max(np.abs(scaled))) if scaled.size else 0.0
                            if pk > 0.94:
                                scaled = scaled * (0.94 / pk)
                            _write_pcm16_wav(results[p]['out_wav'], scaled.astype(np.float32), sr_m)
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


def _norm_align_words(text: str) -> list:
    s = strip_vina_tags(str(text or '')).lower()
    s = re.sub(r'[^\w\s]', ' ', s)
    return [w for w in s.split() if w]


def _snap_to_silence_valley(pcm: np.ndarray, sr: int, t_sec: float, radius_s: float = 0.25) -> float:
    """Dịch nhẹ mốc cắt phụ đề về điểm năng lượng RMS thấp nhất gần nhất (±radius_s)."""
    arr = np.asarray(pcm, dtype=np.float32).flatten()
    if arr.size < max(64, sr // 10) or sr <= 0:
        return max(0.0, float(t_sec))
    dur = arr.size / float(sr)
    c_sec = max(0.0, min(dur, float(t_sec)))
    lo = max(0, int((c_sec - radius_s) * sr))
    hi = min(arr.size, int((c_sec + radius_s) * sr))
    win = max(1, int(0.025 * sr))
    hop = max(1, int(0.008 * sr))
    if hi - lo <= win * 2:
        return c_sec
    best_pos = int(c_sec * sr)
    best_rms = float('inf')
    for i in range(lo, hi - win, hop):
        r = float(np.sqrt(np.mean(arr[i : i + win] ** 2) + 1e-12))
        if r < best_rms:
            best_rms = r
            best_pos = i + win // 2
    return best_pos / float(sr)


def align_subtitled_segments_to_beats(
    segments: list,
    scene_beats_meta: list,
    full_pcm: np.ndarray,
    sr: int = 44100,
) -> tuple:
    """Căn chỉnh chính xác mốc thời gian `segments` từ `/v1/audio/subtitled` về từng nhịp phụ đề & ranh giới cảnh.
    Luôn bảo đảm `t0 < t1` đơn điệu, không vượt `total_dur`, và đặt mốc chuyển cảnh giữa khoảng nghỉ tự nhiên.
    """
    arr = np.asarray(full_pcm, dtype=np.float32).flatten()
    total_dur = max(0.5, arr.size / float(sr)) if sr > 0 else 1.0
    if not scene_beats_meta:
        return [], []

    clean_segs = []
    for sg in (segments or []):
        try:
            st = max(0.0, min(total_dur, float(sg.get('start', 0.0))))
            en = max(st, min(total_dur, float(sg.get('end', st))))
        except (TypeError, ValueError):
            continue
        if en - st >= 0.02:
            clean_segs.append({
                'text': str(sg.get('text') or '').strip(),
                'start': st,
                'end': en,
                'syl': max(1.0, _estimate_spoken_syllables(strip_vina_tags(str(sg.get('text') or '')))),
                'words': _norm_align_words(str(sg.get('text') or '')),
            })

    # Chuẩn bị trọng số âm tiết cho từng beat
    beat_weights = [
        max(1.0, _estimate_spoken_syllables(strip_vina_tags(str(bt[2] or ''))))
        for bt in scene_beats_meta
    ]
    n_beats = len(scene_beats_meta)
    beats_timed = []

    def _same_seg_beat_texts() -> bool:
        if len(clean_segs) != n_beats:
            return False
        for (_, _, raw_txt), sg in zip(scene_beats_meta, clean_segs):
            bw = set(_norm_align_words(raw_txt))
            sw = set(sg.get('words') or [])
            if not bw or not sw:
                return False
            ov = len(bw & sw) / float(max(len(bw), len(sw)))
            if ov < 0.70:
                return False
        return True

    if _same_seg_beat_texts():
        for (si, _, raw_txt), sg in zip(scene_beats_meta, clean_segs):
            t0 = max(0.0, min(total_dur - 0.05, sg['start']))
            t1 = max(t0 + 0.08, min(total_dur, sg['end']))
            beats_timed.append({
                'si': int(si),
                't0': round(t0, 3),
                't1': round(t1, 3),
                'clean_text': strip_vina_tags(raw_txt),
            })
    elif clean_segs:
        import difflib

        # Căn chỉnh cấp TỪ bằng SequenceMatcher trước khi fallback theo âm tiết
        seg_words = []
        for sg in clean_segs:
            wlist = sg.get('words') or []
            if not wlist:
                continue
            w_weights = [max(1.0, float(len(w))) for w in wlist]
            w_tot = max(1.0, sum(w_weights))
            span = max(0.0, sg['end'] - sg['start'])
            acc_w = 0.0
            for w_tok, ww in zip(wlist, w_weights):
                wt0 = sg['start'] + (acc_w / w_tot) * span
                acc_w += ww
                wt1 = sg['start'] + (acc_w / w_tot) * span
                seg_words.append((w_tok, wt0, wt1))

        beat_words = []
        beat_spans = []
        for _, _, raw_txt in scene_beats_meta:
            bw = _norm_align_words(raw_txt)
            s_idx = len(beat_words)
            beat_words.extend(bw)
            beat_spans.append((s_idx, len(beat_words)))

        t_min_seg = clean_segs[0]['start']
        t_max_seg = clean_segs[-1]['end']
        matched_count = 0
        word_t0 = [None] * len(beat_words)
        word_t1 = [None] * len(beat_words)
        if beat_words and seg_words:
            sm = difflib.SequenceMatcher(None, beat_words, [w[0] for w in seg_words], autojunk=False)
            for blk in sm.get_matching_blocks():
                if blk.size <= 0:
                    continue
                matched_count += blk.size
                for k in range(blk.size):
                    word_t0[blk.a + k] = seg_words[blk.b + k][1]
                    word_t1[blk.a + k] = seg_words[blk.b + k][2]

        coverage = (matched_count / float(len(beat_words))) if beat_words else 0.0
        if coverage >= 0.35 and beat_words:
            # Nội suy tuyến tính đơn điệu cho các từ không khớp giữa hai mốc neo trái/phải
            known_idx = [idx for idx, tv in enumerate(word_t0) if tv is not None]

            def _interp_word_time(idx: int, is_end: bool) -> float:
                arr_t = word_t1 if is_end else word_t0
                if 0 <= idx < len(arr_t) and arr_t[idx] is not None:
                    return float(arr_t[idx])
                left_i = None
                right_i = None
                for ki in known_idx:
                    if ki < idx:
                        left_i = ki
                    elif ki > idx and right_i is None:
                        right_i = ki
                        break
                if left_i is not None and right_i is not None:
                    tl = float(word_t1[left_i] if is_end else word_t0[left_i])
                    tr = float(word_t1[right_i] if is_end else word_t0[right_i])
                    frac = (idx - left_i) / float(max(1, right_i - left_i))
                    return tl + frac * (tr - tl)
                if right_i is not None:
                    tr = float(word_t0[right_i])
                    frac = idx / float(max(1, right_i))
                    return t_min_seg + frac * max(0.0, tr - t_min_seg)
                if left_i is not None:
                    tl = float(word_t1[left_i])
                    rem = max(1, len(beat_words) - 1 - left_i)
                    frac = min(1.0, max(0.0, (idx - left_i) / float(rem)))
                    return tl + frac * max(0.0, t_max_seg - tl)
                return t_min_seg if not is_end else t_max_seg

            prev_end = 0.0
            for i, ((si, _, raw_txt), (ws, we)) in enumerate(zip(scene_beats_meta, beat_spans)):
                if we > ws:
                    raw_t0 = t_min_seg if i == 0 else _interp_word_time(ws, False)
                    raw_t1 = t_max_seg if i == n_beats - 1 else _interp_word_time(we - 1, True)
                else:
                    raw_t0 = prev_end
                    raw_t1 = min(total_dur, prev_end + 0.12)
                raw_t0 = max(t_min_seg if i == 0 else 0.0, min(total_dur - 0.08, raw_t0))
                if i > 0 and i < n_beats:
                    # Chỉ dò đáy im lặng khi mốc cắt rơi ngay sát trong cùng 1 segment (tránh kéo lệch biên cảnh thật đã có khoảng nghỉ)
                    is_exact_onset = (we > ws and word_t0[ws] is not None)
                    prev_t1_est = beats_timed[-1]['t1']
                    if (not is_exact_onset) and abs(raw_t0 - prev_t1_est) < 0.04:
                        snapped = _snap_to_silence_valley(arr, sr, raw_t0, radius_s=0.18)
                        if snapped >= beats_timed[-1]['t0'] + 0.12 and snapped <= total_dur - 0.12:
                            beats_timed[-1]['t1'] = round(snapped, 3)
                            raw_t0 = snapped
                            prev_end = snapped
                if i == n_beats - 1:
                    raw_t1 = min(total_dur, max(raw_t0 + 0.12, raw_t1))
                else:
                    raw_t1 = max(raw_t0 + 0.12, min(total_dur - 0.04 * (n_beats - 1 - i), raw_t1))
                if i > 0 and raw_t0 < prev_end:
                    raw_t0 = prev_end
                if raw_t1 <= raw_t0:
                    raw_t1 = min(total_dur, raw_t0 + 0.12)
                beats_timed.append({
                    'si': int(si),
                    't0': round(raw_t0, 3),
                    't1': round(raw_t1, 3),
                    'clean_text': strip_vina_tags(raw_txt),
                })
                prev_end = raw_t1
        else:
            # Fallback nội suy mượt trên dòng thời gian speech tích lũy của clean_segs
            seg_cum = []
            acc_s = 0.0
            for sg in clean_segs:
                seg_cum.append((acc_s, acc_s + sg['syl'], sg['start'], sg['end']))
                acc_s += sg['syl']
            total_seg_syl = max(1.0, acc_s)
            total_beat_syl = max(1.0, sum(beat_weights))

            def _map_frac(frac: float, is_start: bool) -> float:
                target_syl = max(0.0, min(total_seg_syl, frac * total_seg_syl))
                for a_s, b_s, t_a, t_b in seg_cum:
                    if target_syl <= b_s + 1e-6 or (a_s, b_s, t_a, t_b) == seg_cum[-1]:
                        span_s = max(1e-6, b_s - a_s)
                        local_f = max(0.0, min(1.0, (target_syl - a_s) / span_s))
                        if is_start and local_f < 0.04:
                            return t_a
                        if not is_start and local_f > 0.96:
                            return t_b
                        return t_a + local_f * (t_b - t_a)
                return clean_segs[-1]['end']

            cum_b = 0.0
            prev_end = 0.0
            for i, ((si, _, raw_txt), w_b) in enumerate(zip(scene_beats_meta, beat_weights)):
                f0 = cum_b / total_beat_syl
                f1 = (cum_b + w_b) / total_beat_syl
                cum_b += w_b
                raw_t0 = clean_segs[0]['start'] if i == 0 else _map_frac(f0, True)
                raw_t1 = clean_segs[-1]['end'] if i == n_beats - 1 else _map_frac(f1, False)
                if i > 0 and i < n_beats:
                    snapped = _snap_to_silence_valley(arr, sr, raw_t0, radius_s=0.18)
                    if snapped >= beats_timed[-1]['t0'] + 0.12 and snapped <= total_dur - 0.12:
                        beats_timed[-1]['t1'] = round(snapped, 3)
                        raw_t0 = snapped
                        prev_end = snapped
                if i == n_beats - 1:
                    raw_t1 = min(total_dur, max(raw_t0 + 0.15, raw_t1))
                else:
                    raw_t1 = max(raw_t0 + 0.12, min(total_dur - 0.04 * (n_beats - 1 - i), raw_t1))
                if i > 0 and raw_t0 < prev_end:
                    raw_t0 = prev_end
                if raw_t1 <= raw_t0:
                    raw_t1 = min(total_dur, raw_t0 + 0.12)
                beats_timed.append({
                    'si': int(si),
                    't0': round(raw_t0, 3),
                    't1': round(raw_t1, 3),
                    'clean_text': strip_vina_tags(raw_txt),
                })
                prev_end = raw_t1
    else:
        # Fallback khi không có segments: chia tỷ lệ âm tiết trên toàn bộ audio
        total_w = max(1.0, sum(beat_weights))
        cur_t = 0.0
        for i, ((si, _, raw_txt), w_b) in enumerate(zip(scene_beats_meta, beat_weights)):
            dur_b = (w_b / total_w) * total_dur
            nxt_t = total_dur if i == n_beats - 1 else min(total_dur, cur_t + max(0.12, dur_b))
            beats_timed.append({
                'si': int(si),
                't0': round(cur_t, 3),
                't1': round(max(cur_t + 0.08, nxt_t), 3),
                'clean_text': strip_vina_tags(raw_txt),
            })
            cur_t = nxt_t

    # Khắc phục chặt tính đơn điệu trên toàn mảng beats_timed
    for i in range(1, len(beats_timed)):
        if beats_timed[i]['t0'] < beats_timed[i - 1]['t1']:
            mid = round(0.5 * (beats_timed[i]['t0'] + beats_timed[i - 1]['t1']), 3)
            beats_timed[i - 1]['t1'] = max(round(beats_timed[i - 1]['t0'] + 0.08, 3), mid)
            beats_timed[i]['t0'] = beats_timed[i - 1]['t1']
        if beats_timed[i]['t1'] <= beats_timed[i]['t0']:
            beats_timed[i]['t1'] = round(min(total_dur, beats_timed[i]['t0'] + 0.12), 3)

    # Tính ranh giới cảnh (chuyển cảnh đúng giữa khoảng nghỉ tự nhiên giữa cảnh i và cảnh i+1)
    scene_indices = sorted({int(b['si']) for b in beats_timed})
    by_scene = {si: [b for b in beats_timed if b['si'] == si] for si in scene_indices}
    scene_bounds = []
    for k, si in enumerate(scene_indices):
        sb = by_scene[si]
        if k == 0:
            sc_t0 = 0.0
        else:
            prev_last = by_scene[scene_indices[k - 1]][-1]['t1']
            sc_t0 = round(0.5 * (prev_last + sb[0]['t0']), 3)
        if k == len(scene_indices) - 1:
            sc_t1 = round(total_dur, 3)
        else:
            next_first = by_scene[scene_indices[k + 1]][0]['t0']
            sc_t1 = round(0.5 * (sb[-1]['t1'] + next_first), 3)
        scene_bounds.append({'si': si, 't0': sc_t0, 't1': max(round(sc_t0 + 0.2, 3), sc_t1)})
    for k in range(1, len(scene_bounds)):
        scene_bounds[k]['t0'] = scene_bounds[k - 1]['t1']
        if scene_bounds[k]['t1'] <= scene_bounds[k]['t0']:
            scene_bounds[k]['t1'] = round(scene_bounds[k]['t0'] + 0.2, 3)
    if scene_bounds:
        scene_bounds[-1]['t1'] = round(max(scene_bounds[-1]['t0'] + 0.2, total_dur), 3)
    return beats_timed, scene_bounds


def _active_speech_rms(pcm: np.ndarray, sr: int) -> float:
    """Đo mức âm lượng RMS đúng trên phần có tiếng nói (loại bỏ khoảng lặng)."""
    arr = np.asarray(pcm, dtype=np.float32).flatten()
    if arr.size < max(64, sr // 20) or sr <= 0:
        return 0.0
    win, active = _speech_activity_mask_float(arr, sr)
    n_win = active.size
    if n_win == 0 or not np.any(active):
        return float(np.sqrt(np.mean(arr * arr) + 1e-12))
    frames = arr[: n_win * win].reshape(n_win, win)
    voiced = frames[active]
    if voiced.size == 0:
        return float(np.sqrt(np.mean(arr * arr) + 1e-12))
    return float(np.sqrt(np.mean(voiced * voiced) + 1e-12))


def _apply_scene_harmonize_dsp(
    in_wav: str,
    out_wav: str,
    speed: float = 1.0,
    pitch_semitones: float = 0.0,
    low_eq_db: float = 0.0,
    mid_eq_db: float = 0.0,
    tilt_eq_db: float = 0.0,
    ff: str = None,
    sr: int = 48000,
) -> str:
    """Chỉnh đồng bộ thuần DSP (rubberband/atempo/EQ 3 dải) KHÔNG nén động & KHÔNG áp FFMPEG_FILTER_STUDIO.
    Tránh tuyệt đối lỗi nén/EQ 2 lần chồng nhau (double-mastering) trước bước Pass 3 (`midnight_essay`).
    """
    ff_bin = _ff(ff)
    parts = []
    eff_speed = float(speed or 1.0)
    use_semi = float(pitch_semitones or 0.0)
    if abs(use_semi) >= 0.05:
        if _has_rubberband(ff_bin):
            ratio = 2.0 ** (use_semi / 12.0)
            parts.append(f'rubberband=pitch={ratio:.6f}:formant=preserved:pitchq=quality')
        else:
            safe_semi = max(-1.10, min(1.10, use_semi))
            if abs(safe_semi) >= 0.05:
                in_sr = int(sr)
                try:
                    with wave.open(in_wav, 'rb') as wf_in:
                        in_sr = int(wf_in.getframerate() or sr)
                except Exception:
                    in_sr = int(sr)
                ratio = 2.0 ** (safe_semi / 12.0)
                parts.append(f'asetrate={int(round(in_sr * ratio))},aresample={sr}')
                eff_speed = eff_speed / ratio
    if abs(eff_speed - 1.0) >= 0.02:
        at = _atempo_chain(eff_speed)
        if at:
            parts.append(at.rstrip(','))
    if abs(float(low_eq_db or 0.0)) >= 0.25:
        parts.append(f'lowshelf=f=260:width_type=o:width=1.2:g={float(low_eq_db):+.2f}')
    if abs(float(mid_eq_db or 0.0)) >= 0.25:
        parts.append(f'equalizer=f=1450:width_type=o:width=1.3:g={float(mid_eq_db):+.2f}')
    if abs(float(tilt_eq_db or 0.0)) >= 0.25:
        parts.append(f'treble=f=2200:width_type=o:width=1.2:g={float(tilt_eq_db):+.2f}')
    parts.append('alimiter=limit=0.96')
    af = ','.join(parts)
    subprocess.run(
        [ff_bin, '-v', 'error', '-y', '-i', in_wav, '-af', af, '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16', out_wav],
        check=True,
    )
    return out_wav


def _trim_scene_edges_soft(
    pcm: np.ndarray,
    sr: int,
    lead_ms: float = 45.0,
    tail_ms: float = 110.0,
    fade_in_ms: float = 18.0,
    fade_out_ms: float = 45.0,
) -> np.ndarray:
    """Chỉ cắt khoảng lặng thừa ở 2 đầu cảnh và fade mượt; GIỮ NGUYÊN nhịp nghỉ dấu phẩy bên trong câu."""
    x = np.asarray(pcm, dtype=np.float32).flatten()
    if x.size < max(64, sr // 10) or sr <= 0:
        return x
    win, is_active = _speech_activity_mask_float(x, sr)
    active_idx = np.flatnonzero(is_active)
    if active_idx.size == 0:
        return x
    first_a, last_a = int(active_idx[0]), int(active_idx[-1])
    head_s = max(0, first_a * win - int(round(sr * (lead_ms / 1000.0))))
    tail_s = min(x.size, (last_a + 1) * win + int(round(sr * (tail_ms / 1000.0))))
    y = x[head_s:tail_s].copy() if tail_s > head_s else x.copy()
    fi = min(int(round(sr * (fade_in_ms / 1000.0))), max(1, y.size // 4))
    fo = min(int(round(sr * (fade_out_ms / 1000.0))), max(1, y.size // 3))
    if fi > 2:
        y[:fi] *= (0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi, dtype=np.float32))))
    if fo > 2:
        y[-fo:] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo, dtype=np.float32))))
    return y.astype(np.float32)


def _inter_scene_pause_s(para_text: str, eff_speed: float = 1.0, is_before_closing: bool = False) -> float:
    """Nhịp thở chuyển cảnh tự nhiên theo ngữ nghĩa (câu hỏi / ba chấm / trước câu chốt lắng đọng lâu hơn dấu chấm thường)."""
    t = str(para_text or '').strip()
    spd_div = max(0.85, min(1.35, float(eff_speed or 1.0)))
    base = 0.62 if t.endswith(('?', '...', '…')) else 0.50
    if is_before_closing:
        base += 0.10
    return round(base / spd_div, 3)


def doc_vina_continuous_essay(
    scene_paragraphs: list,
    scene_beats_meta: list,
    out_wav: str,
    voice: str = 'Đức Trí',
    ref_audio: str = None,
    speed: float = 1.0,
    ff: str = None,
    sr: int = 44100,
    phat_am_map=None,
    base_url: str = None,
    acting_style: str = 'midnight_essay',
    pause_scale: float = 0.94,
) -> dict:
    """Tổng hợp TOÀN BỘ bài luận Triết Lý trong **1 lượt gọi duy nhất** (`POST /v1/audio/subtitled`):
    - Giữ 100% một giọng, một hơi thở, một mạch cảm xúc liên tục từ đầu đến cuối video.
    - KHÔNG cắt ghép rời rạc, KHÔNG chạy `rubberband` / `atempo` làm rè tiếng.
    - Trả về PCM liền mạch (44.1kHz mono) cùng mốc thời gian `beats` & `scene_bounds` chuẩn từng khung hình.
    """
    import base64

    cleaned_paras = []
    for p in (scene_paragraphs or []):
        cp = _clean_text_for_vina(str(p or ''), allow_mood_tags=False)
        # Điểm khóa #1: xóa sạch thẻ [nghỉ ...]/[ngắt ...] giữa cảnh để giữ trọn 1 chunk KV-cache liên tục cho mỗi cảnh
        cp = _VINA_PAUSE_ONLY_RE.sub(', ', cp)
        cp = re.sub(r'([.!?])\s*,+', r'\1', cp)
        cp = re.sub(r',+\s*([.!?])', r'\1', cp)
        cp = re.sub(r'(\s*,\s*){2,}', ', ', cp)
        cp = re.sub(r'\s{2,}', ' ', cp).strip(' ,')
        if cp:
            cleaned_paras.append(cp)
    if not cleaned_paras:
        raise RuntimeError('Nội dung bài luận trống, không thể tổng hợp giọng đọc liền mạch.')

    # Ghép liền 1 mạch duy nhất (tránh \n\n làm vina-tts reset KV-cache giọng đọc giữa các cảnh!)
    flow_paras = [p if p.endswith(('.', '!', '?', '…')) else (p + '.') for p in cleaned_paras]
    full_script = ' '.join(flow_paras)
    ff_bin = _ff(ff)
    proc = None
    srv_url = (base_url or '').rstrip('/')
    clone_ids = []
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

        is_clone = False
        ref_sig = None
        voice_name = str(voice or '').strip() or 'Đức Trí'
        ra = str(ref_audio or '').strip()
        if ra and os.path.isfile(ra):
            upload_ra = ra
            if _wav_duration_safe(ra) > 7.85:
                fd_g, tmp_gold = tempfile.mkstemp(prefix='vina_essay_gold_', suffix='.wav')
                os.close(fd_g)
                tmp_files.append(tmp_gold)
                try:
                    select_golden_clone_window(ra, tmp_gold, ff=ff_bin)
                    upload_ra = tmp_gold
                except Exception:
                    upload_ra = ra
            cid = 'studio_clone_' + hashlib.md5(ra.encode('utf-8')).hexdigest()[:10]
            try:
                ref_sig = measure_voice_acoustic_signature(upload_ra)
            except Exception:
                ref_sig = {}
            denoise_q = '&denoise=false' if float(ref_sig.get('snr_db') or 0.0) >= 34.0 else ''
            with open(upload_ra, 'rb') as fh:
                raw_ref = fh.read()
            q_name = urllib.parse.quote(cid, safe='')
            req = urllib.request.Request(
                f'{srv_url}/v1/voices?name={q_name}{denoise_q}',
                data=raw_ref,
                headers={'Content-Type': 'audio/wav'},
                method='POST',
            )
            with urllib.request.urlopen(req, timeout=45.0) as resp:
                if resp.status >= 400:
                    raise RuntimeError(f'Không đăng ký được giọng clone lên vina-tts (HTTP {resp.status}).')
            voice_name = cid
            clone_ids.append(cid)
            is_clone = True

        voice_seed = 1000 + (int(hashlib.md5(voice_name.encode('utf-8')).hexdigest()[:6], 16) % 50000)
        eff_speed = round(max(0.75, min(1.45, float(speed or 1.0))), 3)
        # Sampling tự nhiên chuẩn nghe thử (tránh greedy temp quá thấp gây méo/sụp codec)
        eff_temp = 0.36 if is_clone else 0.44
        eff_top_k = 10 if is_clone else 12
        eff_top_p = 0.78 if is_clone else 0.82
        eff_rep = 1.16
        pl = {
            'input': full_script,
            'voice': voice_name,
            'speed': eff_speed,
            'temperature': eff_temp,
            'top_k': eff_top_k,
            'top_p': eff_top_p,
            'repetition_penalty': eff_rep,
            'pause': round(max(0.35, min(1.5, float(pause_scale or 0.94))), 3),
            'loudness': -16.0,
            'seed': voice_seed,
            'response_format': 'wav',
            'sample_rate': 48000,
        }
        raw_resp, st_code = _http_json(
            f'{srv_url}/v1/audio/subtitled',
            method='POST',
            payload=pl,
            timeout=180.0,
        )
        if st_code != 200 or not raw_resp:
            raise RuntimeError(f'vina-tts /v1/audio/subtitled lỗi HTTP {st_code}')
        data = json.loads(raw_resp.decode('utf-8'))
        audio_b64 = data.get('audio') or ''
        if not audio_b64:
            raise RuntimeError('vina-tts /v1/audio/subtitled không trả về dữ liệu audio.')
        wav_bytes = base64.b64decode(audio_b64)
        if len(wav_bytes) < 200:
            raise RuntimeError('vina-tts /v1/audio/subtitled trả về audio quá ngắn.')
        segs = list(data.get('segments') or [])

        fd, raw_wav = tempfile.mkstemp(prefix='vina_essay_', suffix='.wav')
        os.close(fd)
        tmp_files.append(raw_wav)
        with open(raw_wav, 'wb') as fh:
            fh.write(wav_bytes)

        # Pass 2: Khóa Đồng Nhất Tuyệt Đối 6 Lớp (Closed-Loop) cho MỌI giọng (cả clone lẫn preset)
        patched_scenes_count = 0
        custom_beats_timed = None
        custom_scene_bounds = None
        f0_spread_before_st = 0.0
        f0_spread_after_st = 0.0
        hi_mi_spread_after_db = 0.0
        if len(cleaned_paras) >= 2:
            raw_pcm, raw_sr = _decode_wav_bytes(wav_bytes)
            raw_dur_s = raw_pcm.size / float(raw_sr) if raw_sr > 0 else 0.0
            init_beats, init_bounds = align_subtitled_segments_to_beats(segs, scene_beats_meta, raw_pcm, sr=raw_sr)
            # Lớp 2: Fallback cắt biên cảnh theo tỉ lệ âm tiết + thung lũng lặng nếu số init_bounds lệch cleaned_paras
            if len(init_bounds) != len(cleaned_paras) and raw_dur_s > 0.4:
                p_weights = [max(1.0, _estimate_spoken_syllables(pt)) for pt in cleaned_paras]
                p_tot = max(1.0, sum(p_weights))
                fb_bounds = []
                acc_w = 0.0
                prev_t = 0.0
                for pi, pw in enumerate(p_weights):
                    acc_w += pw
                    if pi == len(p_weights) - 1:
                        end_t = raw_dur_s
                    else:
                        guess_t = (acc_w / p_tot) * raw_dur_s
                        sn = _snap_to_silence_valley(raw_pcm, raw_sr, guess_t, radius_s=0.65)
                        end_t = max(prev_t + 0.25, min(raw_dur_s - 0.25, sn))
                    fb_bounds.append({'si': pi, 't0': round(prev_t, 3), 't1': round(end_t, 3)})
                    prev_t = end_t
                init_bounds = fb_bounds

            if len(init_bounds) == len(cleaned_paras):
                # Neo mọi ranh giới cảnh nội bộ vào thung lũng lặng sâu nhất (không bao giờ cắt ngang âm tiết)
                if len(init_bounds) >= 2 and raw_pcm.size > raw_sr:
                    snapped_bounds = [dict(b) for b in init_bounds]
                    for bi_s in range(1, len(snapped_bounds)):
                        b_t = float(snapped_bounds[bi_s]['t0'])
                        min_t = float(snapped_bounds[bi_s - 1]['t0']) + 0.25
                        max_t = float(snapped_bounds[bi_s]['t1']) - 0.25
                        if max_t > min_t:
                            sn_t = float(_snap_to_silence_valley(raw_pcm, raw_sr, b_t, radius_s=0.35))
                            sn_t = max(min_t, min(max_t, sn_t))
                            snapped_bounds[bi_s - 1]['t1'] = round(sn_t, 3)
                            snapped_bounds[bi_s]['t0'] = round(sn_t, 3)
                    init_bounds = snapped_bounds

                sc_pcms = []
                sc_sigs = []
                for sb in init_bounds:
                    i0 = max(0, min(raw_pcm.size, int(round(float(sb['t0']) * raw_sr))))
                    i1 = max(i0, min(raw_pcm.size, int(round(float(sb['t1']) * raw_sr))))
                    sl = raw_pcm[i0:i1].copy()
                    sc_pcms.append(sl)
                    sc_sigs.append(measure_voice_acoustic_signature(sl, sr=raw_sr))

                init_f0s = [s['f0_hz'] for s in sc_sigs if s and math.isfinite(_finite_float(s.get('f0_hz'))) and 75.0 <= s['f0_hz'] <= 310.0]
                if len(init_f0s) >= 2:
                    f0_spread_before_st = round(12.0 * math.log2(max(init_f0s) / min(init_f0s)), 2)

                # Lớp 3: Neo giọng theo trung vị các cảnh (KHÔNG dịch cao độ để bảo toàn thanh điệu tiếng Việt)
                eff_ref_w = 0.22 if len(cleaned_paras) >= 3 else (0.45 if is_clone else 0.30)
                sc_hms = compute_batch_voice_harmonization(
                    sc_sigs,
                    target_f0_deadband_st=1.2,
                    max_pitch_st=0.0,
                    f0_pull=0.0,
                    low_deadband_db=1.2,
                    max_low_db=1.2,
                    low_pull=0.45,
                    mid_deadband_db=1.2,
                    max_mid_db=1.2,
                    mid_pull=0.45,
                    tilt_deadband_db=1.2,
                    max_tilt_db=1.2,
                    tilt_pull=0.45,
                    ref_signature=ref_sig,
                    ref_weight=eff_ref_w,
                )
                anchor = {
                    'anchor_f0': sc_hms[0]['anchor_f0'],
                    'anchor_low': sc_hms[0]['anchor_low'],
                    'anchor_mid': sc_hms[0]['anchor_mid'],
                    'anchor_tilt': sc_hms[0]['anchor_tilt'],
                }

                # Lớp 4: Vá cục bộ Best-of-5 bằng sampling tự nhiên (CHỈ khi lệch mạnh F0/âm sắc/embedding)
                patch_f0_thr = 1.25
                patch_sp_thr = 1.80
                patch_temp = eff_temp
                patch_top_k = eff_top_k
                patch_top_p = eff_top_p
                _vd_mod = None
                _sc_embs = None
                _emb_centroid = None
                try:
                    import voice_director as _vd_mod  # noqa: F811
                    _sc_embs = [_vd_mod.extract_speaker_embedding(sl_e, raw_sr) for sl_e in sc_pcms]
                    # Compare each scene against the program's own median voice (avoids re-rolling all scenes due to mic/room mismatch with ref_audio)
                    _emb_centroid = _vd_mod.compute_centroid_embedding(_sc_embs, ref_embedding=None)
                except Exception:
                    _vd_mod = None

                for idx_s, p_txt in enumerate(cleaned_paras):
                    f0_e, sp_e, best_sc = voice_acoustic_drift(sc_sigs[idx_s], anchor)
                    emb_sim = (
                        _vd_mod.cosine_similarity(_sc_embs[idx_s], _emb_centroid)
                        if (_vd_mod is not None and _sc_embs is not None and _emb_centroid is not None)
                        else 1.0
                    )
                    if f0_e <= patch_f0_thr and sp_e <= patch_sp_thr and emb_sim >= 0.82:
                        continue
                    best_pcm = None
                    best_sig = sc_sigs[idx_s]
                    best_sim = emb_sim
                    for k in (1, 2, 3, 4, 5):
                        cand_seed = voice_seed + 137 * k
                        pl_s = {
                            'input': p_txt,
                            'voice': voice_name,
                            'speed': eff_speed,
                            'temperature': patch_temp,
                            'top_k': patch_top_k,
                            'top_p': patch_top_p,
                            'repetition_penalty': eff_rep,
                            'loudness': -16.0,
                            'seed': cand_seed,
                            'response_format': 'wav',
                            'sample_rate': raw_sr,
                        }
                        try:
                            wb_s, st_s = _http_json(
                                f'{srv_url}/v1/audio/speech',
                                method='POST',
                                payload=pl_s,
                                timeout=120.0,
                            )
                            if st_s != 200 or len(wb_s) < 200:
                                continue
                            c_raw, c_sr = _decode_wav_bytes(wb_s)
                            if c_raw.size < int(c_sr * 0.15):
                                continue
                            if c_sr != raw_sr:
                                from scipy.signal import resample_poly
                                g_r = math.gcd(int(c_sr), int(raw_sr))
                                c_raw = resample_poly(c_raw, int(raw_sr) // g_r, int(c_sr) // g_r).astype(np.float32)
                            c_comp = compress_long_internal_pauses(c_raw, raw_sr, max_pause_s=0.45, target_pause_s=0.22)
                            c_sig = measure_voice_acoustic_signature(c_comp, sr=raw_sr)
                            cf0_e, csp_e, c_sc = voice_acoustic_drift(c_sig, anchor)
                            c_sim = best_sim
                            if _vd_mod is not None and _emb_centroid is not None:
                                c_emb = _vd_mod.extract_speaker_embedding(c_comp, raw_sr)
                                c_sim = _vd_mod.cosine_similarity(c_emb, _emb_centroid)
                                c_sc += max(0.0, 1.0 - c_sim) * 4.0
                            if c_sc < best_sc:
                                best_sc = c_sc
                                best_pcm = c_comp
                                best_sig = c_sig
                                best_sim = c_sim
                            if cf0_e <= 0.75 and csp_e <= 1.20 and c_sim >= 0.82:
                                break
                        except Exception:
                            continue
                    if best_pcm is not None:
                        sc_pcms[idx_s] = best_pcm
                        sc_sigs[idx_s] = best_sig
                        patched_scenes_count += 1

                # Lớp 5: EQ vi chỉnh siêu nhẹ — KHÔNG dịch cao độ (max_pitch_st=0), KHÔNG atempo, KHÔNG vòng warp thứ 2
                final_hms = compute_batch_voice_harmonization(
                    sc_sigs,
                    target_f0_deadband_st=1.2,
                    max_pitch_st=0.0,
                    f0_pull=0.0,
                    low_deadband_db=1.2,
                    max_low_db=1.2,
                    low_pull=0.45,
                    mid_deadband_db=1.2,
                    max_mid_db=1.2,
                    mid_pull=0.45,
                    tilt_deadband_db=1.2,
                    max_tilt_db=1.2,
                    tilt_pull=0.45,
                    ref_signature=ref_sig,
                    ref_weight=eff_ref_w,
                )
                # Lớp 6: Kiểm tra độ lệch âm lượng chủ động (RMS > 0.35 dB); giữ nguyên nhịp tự nhiên (không kéo atempo)
                sc_rms_raw = [_active_speech_rms(spcm, raw_sr) for spcm in sc_pcms]
                valid_rms = [rv for rv in sc_rms_raw if rv > 0.01]
                rms_spread_db = (20.0 * math.log10(max(valid_rms) / min(valid_rms))) if len(valid_rms) >= 2 else 0.0
                sc_cts = [1.0] * len(sc_pcms)
                needs_dsp = any(
                    abs(h['low_eq_db']) >= 0.25 or abs(h['mid_eq_db']) >= 0.25 or abs(h['tilt_db']) >= 0.25
                    for h in final_hms
                )
                needs_rms = rms_spread_db > 0.35

                if patched_scenes_count == 0:
                    # Trường hợp A (chuẩn liền mạch 100%): KHÔNG cắt ghép lại raw_pcm — giữ trọn hơi thở liên tục của Vina-TTS
                    if needs_rms and valid_rms:
                        target_rms = float(np.clip(float(np.median(valid_rms)), 0.10, 0.22))
                        sc_gains = [
                            max(0.70, min(1.45, target_rms / rv)) if rv > 0.01 else 1.0
                            for rv in sc_rms_raw
                        ]
                        gain_env = np.ones(raw_pcm.size, dtype=np.float32)
                        for idx_g, (sb_g, gv) in enumerate(zip(init_bounds, sc_gains)):
                            i0 = max(0, min(raw_pcm.size, int(round(float(sb_g['t0']) * raw_sr))))
                            i1 = max(i0, min(raw_pcm.size, int(round(float(sb_g['t1']) * raw_sr))))
                            gain_env[i0:i1] = float(gv)
                        half_ramp = int(round(0.125 * raw_sr))  # 0.25s cosine ramp across each scene boundary
                        for bi_g in range(1, len(init_bounds)):
                            center = max(0, min(raw_pcm.size, int(round(float(init_bounds[bi_g]['t0']) * raw_sr))))
                            g_l = float(sc_gains[bi_g - 1])
                            g_r = float(sc_gains[bi_g])
                            if abs(g_r - g_l) < 1e-3:
                                continue
                            r0 = max(0, center - half_ramp)
                            r1 = min(raw_pcm.size, center + half_ramp)
                            if r1 - r0 >= 4:
                                w_cos = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, r1 - r0, dtype=np.float32)))
                                gain_env[r0:r1] = g_l + (g_r - g_l) * w_cos
                        adj_full = (raw_pcm * gain_env).astype(np.float32)
                        pk_full = float(np.max(np.abs(adj_full))) if adj_full.size else 0.0
                        if pk_full > 0.92:
                            adj_full = adj_full * (0.92 / pk_full)
                        _write_pcm16_wav(raw_wav, adj_full, raw_sr)
                    f0_spread_after_st = f0_spread_before_st
                    init_his = [_finite_float(s.get('hi_mi_db')) for s in sc_sigs if s and math.isfinite(_finite_float(s.get('hi_mi_db')))]
                    if len(init_his) >= 2:
                        hi_mi_spread_after_db = round(max(init_his) - min(init_his), 2)
                else:
                    # Trường hợp B (hiếm: có cảnh lỗi phải vá lại): cắt viền mềm & khoảng thở ngắn tự nhiên (~0.26–0.32s)
                    adj_pcms = []
                    post_sigs = []
                    for idx_s, (spcm, hm, ct) in enumerate(zip(sc_pcms, final_hms, sc_cts)):
                        clean_sl = _trim_scene_edges_soft(spcm, raw_sr, lead_ms=55.0, tail_ms=90.0, fade_in_ms=12.0, fade_out_ms=28.0)
                        if (
                            abs(hm['low_eq_db']) >= 0.25
                            or abs(hm['mid_eq_db']) >= 0.25
                            or abs(hm['tilt_db']) >= 0.25
                        ):
                            fd_i, tmp_si = tempfile.mkstemp(prefix='vina_sc_i_', suffix='.wav')
                            os.close(fd_i)
                            fd_o, tmp_so = tempfile.mkstemp(prefix='vina_sc_o_', suffix='.wav')
                            os.close(fd_o)
                            tmp_files.extend([tmp_si, tmp_so])
                            _write_pcm16_wav(tmp_si, clean_sl, raw_sr)
                            _apply_scene_harmonize_dsp(
                                tmp_si, tmp_so, speed=1.0,
                                pitch_semitones=0.0,
                                low_eq_db=hm['low_eq_db'],
                                mid_eq_db=hm['mid_eq_db'],
                                tilt_eq_db=hm['tilt_db'],
                                ff=ff_bin, sr=raw_sr,
                            )
                            with open(tmp_so, 'rb') as fh:
                                clean_sl, _ = _decode_wav_bytes(fh.read())

                        post_sig = measure_voice_acoustic_signature(clean_sl, sr=raw_sr)
                        post_sigs.append(post_sig)
                        adj_pcms.append(clean_sl)

                    fin_f0s = [s['f0_hz'] for s in post_sigs if s and math.isfinite(_finite_float(s.get('f0_hz'))) and 75.0 <= s['f0_hz'] <= 310.0]
                    if len(fin_f0s) >= 2:
                        f0_spread_after_st = round(12.0 * math.log2(max(fin_f0s) / min(fin_f0s)), 2)
                    fin_his = [_finite_float(s.get('hi_mi_db')) for s in post_sigs if s and math.isfinite(_finite_float(s.get('hi_mi_db')))]
                    if len(fin_his) >= 2:
                        hi_mi_spread_after_db = round(max(fin_his) - min(fin_his), 2)

                    # Điểm khóa #6 (lượt chốt): Cân chuẩn Active-Speech RMS giữa mọi cảnh
                    adj_rms = [_active_speech_rms(sl_p, raw_sr) for sl_p in adj_pcms]
                    v_adj_rms = [rv for rv in adj_rms if rv > 0.01]
                    if v_adj_rms:
                        target_rms = float(np.clip(float(np.median(v_adj_rms)), 0.10, 0.22))
                        normed_pcms = []
                        for sl_p, rv in zip(adj_pcms, adj_rms):
                            if rv > 0.01:
                                gain = max(0.65, min(1.55, target_rms / rv))
                                scaled = sl_p * gain
                                pk = float(np.max(np.abs(scaled))) if scaled.size else 0.0
                                if pk > 0.92:
                                    scaled = scaled * (0.92 / pk)
                                normed_pcms.append(scaled.astype(np.float32))
                            else:
                                normed_pcms.append(sl_p)
                        adj_pcms = normed_pcms

                    # Ghép chính xác từng mẫu (0ms trôi đồng bộ — fade-in 12ms & fade-out 28ms mềm)
                    stitched_chunks = []
                    rebuilt_beats = []
                    rebuilt_bounds = []
                    cursor_samples = 0
                    by_si_meta = {}
                    for bt in (scene_beats_meta or []):
                        by_si_meta.setdefault(int(bt[0]), []).append(bt)

                    scene_gaps = [
                        round(
                            _inter_scene_pause_s(
                                cleaned_paras[idx_g],
                                eff_speed,
                                is_before_closing=(idx_g == len(adj_pcms) - 2 and len(adj_pcms) >= 3),
                            ) * 0.52,
                            3,
                        ) if idx_g < len(adj_pcms) - 1 else 0.0
                        for idx_g in range(len(adj_pcms))
                    ]
                    gap_samples_list = [int(round(g_s * raw_sr)) if g_s > 0 else 0 for g_s in scene_gaps]
                    for idx_s, (sb_orig, sl_pcm) in enumerate(zip(init_bounds, adj_pcms)):
                        sc_si = int(sb_orig['si'])
                        cursor_s = cursor_samples / float(raw_sr)
                        sc_dur = sl_pcm.size / float(raw_sr)
                        prev_g = (gap_samples_list[idx_s - 1] / float(raw_sr)) if idx_s > 0 else 0.0
                        next_gs = gap_samples_list[idx_s]
                        next_g = next_gs / float(raw_sr)
                        sc_t0 = 0.0 if idx_s == 0 else max(0.0, cursor_s - 0.5 * prev_g)
                        sc_t1 = cursor_s + sc_dur + (0.0 if idx_s == len(adj_pcms) - 1 else 0.5 * next_g)
                        rebuilt_bounds.append({'si': sc_si, 't0': round(sc_t0, 3), 't1': round(max(sc_t0 + 0.2, sc_t1), 3)})

                        s_metas = by_si_meta.get(sc_si, [])
                        if s_metas:
                            ws = [max(1.0, _estimate_spoken_syllables(strip_vina_tags(str(m[2] or '')))) for m in s_metas]
                            tw = max(1.0, sum(ws))
                            c_acc = 0.0
                            local_prev = cursor_s
                            for bi, (m_item, wb) in enumerate(zip(s_metas, ws)):
                                bt0 = cursor_s if bi == 0 else (cursor_s + (c_acc / tw) * sc_dur)
                                c_acc += wb
                                bt1 = (cursor_s + sc_dur) if bi == len(s_metas) - 1 else (cursor_s + (c_acc / tw) * sc_dur)
                                if bi > 0 and bi < len(s_metas):
                                    sn = _snap_to_silence_valley(sl_pcm, raw_sr, bt0 - cursor_s, radius_s=0.18) + cursor_s
                                    if sn >= rebuilt_beats[-1]['t0'] + 0.12 and sn <= cursor_s + sc_dur - 0.12:
                                        rebuilt_beats[-1]['t1'] = round(sn, 3)
                                        bt0 = sn
                                        local_prev = sn
                                bt0 = max(local_prev, bt0)
                                bt1 = max(bt0 + 0.10, min(cursor_s + sc_dur, bt1))
                                rebuilt_beats.append({
                                    'si': sc_si,
                                    't0': round(bt0, 3),
                                    't1': round(bt1, 3),
                                    'clean_text': strip_vina_tags(str(m_item[2] or '')),
                                })
                                local_prev = bt1

                        stitched_chunks.append(np.asarray(sl_pcm, dtype=np.float32).flatten())
                        cursor_samples += int(sl_pcm.size)
                        if idx_s < len(adj_pcms) - 1 and next_gs > 0:
                            # Chèn nền phòng siêu êm (-58 dBFS) thay vì 0 tuyệt đối để không bị cảm giác "đứt âm" chuyển cảnh
                            rt_rng = np.random.default_rng(1337 + idx_s)
                            rt_bed = rt_rng.standard_normal(next_gs).astype(np.float32) * 0.0012
                            if next_gs > 8:
                                rt_bed = np.convolve(rt_bed, np.ones(5, dtype=np.float32) / 5.0, mode='same').astype(np.float32)
                                rt_env = np.sin(np.linspace(0.0, math.pi, next_gs, dtype=np.float32))
                                rt_bed *= np.clip(rt_env * 2.5, 0.0, 1.0)
                            stitched_chunks.append(rt_bed)
                            cursor_samples += next_gs

                    for k_b in range(1, len(rebuilt_bounds)):
                        rebuilt_bounds[k_b]['t0'] = rebuilt_bounds[k_b - 1]['t1']

                    merged_pcm = np.concatenate(stitched_chunks).astype(np.float32) if stitched_chunks else np.zeros(0, dtype=np.float32)
                    if rebuilt_bounds:
                        rebuilt_bounds[-1]['t1'] = round(max(rebuilt_bounds[-1]['t0'] + 0.2, merged_pcm.size / float(raw_sr)), 3)
                    _write_pcm16_wav(raw_wav, merged_pcm, raw_sr)
                    custom_beats_timed = rebuilt_beats
                    custom_scene_bounds = rebuilt_bounds

        # Pass 3: Master 1 lần duy nhất (giữ nguyên chất giọng tự nhiên, ấm áp kiểu radio đêm khuya)
        master_voice_wav(
            raw_wav, out_wav, speed=1.0, gain_db=0.0,
            ff=ff_bin, sr=sr, emotion='neutral',
            apply_pitch=False,
            engine_mode='vina',
            acting_style=acting_style,
        )
        with open(out_wav, 'rb') as fh:
            pcm_arr, out_sr = _decode_wav_bytes(fh.read())
        dur_s = pcm_arr.size / float(out_sr) if out_sr > 0 else 0.0
        if custom_beats_timed is not None and custom_scene_bounds is not None:
            beats_timed, scene_bounds = custom_beats_timed, custom_scene_bounds
            if scene_bounds:
                scene_bounds[-1]['t1'] = round(max(scene_bounds[-1]['t0'] + 0.2, dur_s), 3)
        else:
            beats_timed, scene_bounds = align_subtitled_segments_to_beats(segs, scene_beats_meta, pcm_arr, sr=out_sr)
        return {
            'ok': True,
            'out_wav': out_wav,
            'pcm': pcm_arr,
            'sr': out_sr,
            'duration': dur_s,
            'beats': beats_timed,
            'scene_bounds': scene_bounds,
            'segments': segs,
            'voice': voice_name,
            'patched_scenes': patched_scenes_count,
            'f0_spread_before_st': f0_spread_before_st,
            'f0_spread_after_st': f0_spread_after_st,
            'hi_mi_spread_after_db': hi_mi_spread_after_db,
        }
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


# ==============================================================================
# ElevenLabs Expressive Engine (eleven_v3 + eleven_multilingual_v2 fallback)
# ==============================================================================

ELEVENLABS_PRESETS = {
    'storyteller': 'pNInz6obpgDQGcFmaJgB',  # Adam — kể chuyện ấm, chắc, giàu biểu cảm
    'narrator_f':  'EXAVITQu4vr4xnSDxMaL',  # Sarah — nữ kể chuyện ấm áp
    'drama_m':     'TxGEqnHWrfWFTfGW9XjX',  # Josh — nam kịch tính, năng động
    'drama_f':     '21m00Tcm4TlvDq8ikWAM',  # Rachel — nữ sắc sảo điện ảnh
    'deep_m':      'VR6AewLTigWG4xSOukaG',  # Arnold — nam trầm quyền lực
    'warm_f':      'MF3mGyEYCl7XYWbV9V6O',  # Elli — nữ dịu dàng giàu cảm xúc
}

# Đủ 16 sắc thái trong EMOTIONS: (v3_prefix_tag, stability, similarity_boost, style, speed_mul)
ELEVENLABS_EMOTION_SETTINGS = {
    'neutral':    ('',           0.50, 0.80, 0.35, 1.02),
    'funny':      ('[chuckles]', 0.34, 0.78, 0.65, 1.06),
    'excited':    ('[excited]',  0.30, 0.80, 0.72, 1.08),
    'curious':    ('',           0.42, 0.80, 0.48, 1.04),
    'serious':    ('',           0.52, 0.82, 0.42, 1.00),
    'warm':       ('',           0.45, 0.82, 0.52, 0.98),
    'surprised':  ('[gasps]',    0.28, 0.80, 0.75, 1.08),
    'sad':        ('[sad]',      0.36, 0.82, 0.68, 0.93),
    'calm':       ('',           0.54, 0.80, 0.30, 0.96),
    'dramatic':   ('[angry]',    0.28, 0.82, 0.78, 1.07),
    'whisper':    ('[whispers]', 0.35, 0.80, 0.60, 0.95),
    'fear':       ('[gasps]',    0.30, 0.80, 0.68, 1.05),
    'smug':       ('[chuckles]', 0.38, 0.80, 0.58, 1.02),
    'menacing':   ('[whispers]', 0.34, 0.82, 0.66, 0.94),
    'shy':        ('',           0.44, 0.80, 0.46, 0.96),
    'determined': ('[angry]',    0.34, 0.82, 0.70, 1.05),
}

_EL_VN_TO_V3_TAG = {
    'cười': '[laughs]', 'cuoi': '[laughs]', 'cười lớn': '[laughs]', 'cuoi lon': '[laughs]',
    'haha': '[laughs]', 'laugh': '[laughs]', 'laughter': '[laughs]',
    'cười nhẹ': '[chuckles]', 'cuoi nhe': '[chuckles]', 'cười mỉm': '[chuckles]', 'cuoi mim': '[chuckles]',
    'cười đểu': '[chuckles]', 'cuoi deu': '[chuckles]', 'khẩy': '[chuckles]', 'hihi': '[chuckles]', 'chuckle': '[chuckles]',
    'thở dài': '[sighs]', 'tho dai': '[sighs]', 'haizz': '[sighs]', 'sigh': '[sighs]', 'sighs': '[sighs]',
    'há hốc': '[gasps]', 'ha hoc': '[gasps]', 'giật mình': '[gasps]', 'giat minh': '[gasps]', 'gasp': '[gasps]', 'gasps': '[gasps]',
    'hắng giọng': '[clears throat]', 'hang giong': '[clears throat]', 'khụ': '[clears throat]', 'khu': '[clears throat]', 'ahem': '[clears throat]',
    'thì thầm': '[whispers]', 'thi tham': '[whispers]', 'whisper': '[whispers]', 'whispers': '[whispers]',
    'hào hứng': '[excited]', 'excited': '[excited]',
    'buồn': '[sad]', 'buồn bã': '[sad]', 'sad': '[sad]',
    'giận': '[angry]', 'giận dữ': '[angry]', 'tức giận': '[angry]', 'angry': '[angry]',
}

_EL_ALLOWED_V3_TAGS = {'[laughs]', '[chuckles]', '[sighs]', '[gasps]', '[clears throat]', '[whispers]', '[excited]', '[sad]', '[angry]'}


def resolve_elevenlabs_voice_id(voice_or_preset: str = '', default_preset: str = 'storyteller') -> str:
    raw = str(voice_or_preset or '').strip()
    if raw.startswith('elevenlabs:'):
        raw = raw[11:].strip()
    if not raw or raw.lower() in ('auto', 'auto:nam'):
        return ELEVENLABS_PRESETS[default_preset]
    if raw.lower() == 'auto:nu':
        return ELEVENLABS_PRESETS['narrator_f']
    if raw.lower() in ELEVENLABS_PRESETS:
        return ELEVENLABS_PRESETS[raw.lower()]
    return raw


def _format_text_for_elevenlabs(text: str, emotion: str = 'neutral', use_v3_tags: bool = True) -> str:
    s = str(text or '').strip()
    if not s:
        return ''
    saved_v3 = []

    def _replace_tag(m):
        inner = re.sub(r'\s+', ' ', m.group(1).strip().lower().replace('_', ' '))
        if re.match(r'^(?:nghỉ|nghi|ngắt|ngat|pause)(?:\s|$)', inner):
            return '... '
        mapped = _EL_VN_TO_V3_TAG.get(inner)
        if not mapped and f'[{inner}]' in _EL_ALLOWED_V3_TAGS:
            mapped = f'[{inner}]'
        if use_v3_tags and mapped:
            saved_v3.append(mapped)
            return f' \x03{len(saved_v3) - 1}\x04 '
        return ' '

    s = re.sub(r'\[([^\[\]\n]{1,48})\]', _replace_tag, s)
    s = re.sub(r'\s+', ' ', s).strip()
    if use_v3_tags:
        for i_t, tg in enumerate(saved_v3):
            s = s.replace(f'\x03{i_t}\x04', tg)
        s = normalize_vietnamese_speech(s, preserve_english=True)
        s = re.sub(r'\s+', ' ', s).strip()
        emo_key = chuan_cam_xuc(emotion)
        prefix_tag = ELEVENLABS_EMOTION_SETTINGS.get(emo_key, ELEVENLABS_EMOTION_SETTINGS['neutral'])[0]
        if prefix_tag and len(strip_vina_tags(s)) >= 12 and not s.startswith('['):
            s = f'{prefix_tag} {s}'
    else:
        s = normalize_vietnamese_speech(strip_vina_tags(s), preserve_english=True)
    return s


def doc_elevenlabs_batch(
    items,
    ff: str = None,
    sr: int = 44100,
    api_key: str = None,
    model_id: str = None,
    max_workers: int = 4,
    acting_style: str = 'storyteller_pro',
    base_url: str = None,
    progress_cb=None,
    lock_tone: bool = False,
):
    """Tổng hợp hàng loạt giọng đọc biểu cảm bằng ElevenLabs API (`eleven_v3`, tự rơi về `eleven_multilingual_v2` khi cần)."""
    if not items:
        return []
    key = str(api_key or os.environ.get('ELEVENLABS_API_KEY') or '').strip()
    if not key:
        raise RuntimeError('Chưa cấu hình ELEVENLABS_API_KEY')

    ff_bin = _ff(ff)
    api_root = (base_url or os.environ.get('ELEVENLABS_BASE_URL') or 'https://api.elevenlabs.io').rstrip('/')
    primary_model = str(model_id or os.environ.get('ELEVENLABS_MODEL_ID') or 'eleven_v3').strip()
    fallback_state = {'use_v2': primary_model == 'eleven_multilingual_v2'}
    profile = get_voice_style_profile(acting_style)
    p_scale = float(profile.get('pause_scale', 0.85))
    tmp_files = []

    def _call_el(voice_id: str, raw_text: str, emo_key: str, speed: float, active_model: str):
        use_v3 = active_model == 'eleven_v3'
        payload_text = _format_text_for_elevenlabs(raw_text, emotion=emo_key, use_v3_tags=use_v3)
        if not payload_text:
            return None, active_model
        _, stab, sim, style_v, spd_mul = ELEVENLABS_EMOTION_SETTINGS.get(
            emo_key, ELEVENLABS_EMOTION_SETTINGS['neutral']
        )
        eff_spd = max(0.75, min(1.20, float(speed or 1.0) * spd_mul))
        body = json.dumps({
            'text': payload_text,
            'model_id': active_model,
            'voice_settings': {
                'stability': round(stab, 2),
                'similarity_boost': round(sim, 2),
                'style': round(style_v, 2),
                'use_speaker_boost': True,
                'speed': round(eff_spd, 2),
            },
        }, ensure_ascii=False).encode('utf-8')
        url = f'{api_root}/v1/text-to-speech/{urllib.parse.quote(voice_id, safe="")}?output_format=mp3_44100_128'
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                'xi-api-key': key,
                'Accept': 'audio/mpeg',
                'Content-Type': 'application/json',
            },
            method='POST',
        )
        with urllib.request.urlopen(req, timeout=90.0) as resp:
            return resp.read(), active_model

    def _synth_one(pos: int):
        it = items[pos]
        out_wav = it['out_wav']
        raw_text = str(it.get('text') or '').strip()
        inline_emo = extract_bracket_emotion(raw_text)
        raw_emo = str(it.get('emotion') or '').strip()
        if lock_tone:
            eff_emo_in = 'neutral'
        else:
            eff_emo_in = inline_emo if (inline_emo and (not raw_emo or raw_emo.lower() in ('neutral', 'bình thường', 'thuong'))) else (
                raw_emo if (raw_emo and raw_emo.lower() not in ('neutral', 'bình thường', 'thuong')) else
                infer_vietnamese_emotion(raw_text, idx=pos, total=len(items), default='neutral')
            )
        emo_key = chuan_cam_xuc(eff_emo_in)
        voice_id = resolve_elevenlabs_voice_id(it.get('voice', 'storyteller'))
        speed = float(it.get('speed', 1.0) or 1.0)

        active_model = 'eleven_multilingual_v2' if fallback_state['use_v2'] else primary_model
        audio_bytes = None
        used_model = active_model
        last_err = None
        for attempt in range(3):
            try:
                audio_bytes, used_model = _call_el(voice_id, raw_text, emo_key, speed, active_model)
                break
            except urllib.error.HTTPError as he:
                last_err = he
                if active_model == 'eleven_v3' and he.code in (400, 403, 404, 422):
                    fallback_state['use_v2'] = True
                    active_model = 'eleven_multilingual_v2'
                    try:
                        audio_bytes, used_model = _call_el(voice_id, raw_text, emo_key, speed, active_model)
                        break
                    except Exception as e2:
                        last_err = e2
                        time.sleep(0.6 * (attempt + 1))
                elif he.code in (429, 500, 502, 503):
                    time.sleep(0.8 * (2 ** attempt))
                else:
                    raise
            except Exception as ex:
                last_err = ex
                if attempt < 2:
                    time.sleep(0.6 * (attempt + 1))

        if audio_bytes is None:
            if not strip_vina_tags(raw_text):
                audio_bytes = b''
            else:
                raise RuntimeError(f'ElevenLabs lỗi ở câu {pos + 1}: {last_err}')

        if not audio_bytes:
            _write_pcm16_wav(out_wav, np.zeros(int(0.4 * sr), dtype=np.float32), sr)
            return {'out_wav': out_wav, 'ok': True, 'engine': 'elevenlabs', 'model': used_model, 'voice_id': voice_id}

        fd_in, tmp_in = tempfile.mkstemp(prefix='el_in_', suffix='.bin')
        os.close(fd_in)
        fd_raw, tmp_raw = tempfile.mkstemp(prefix='el_raw_', suffix='.wav')
        os.close(fd_raw)
        tmp_files.extend([tmp_in, tmp_raw])
        with open(tmp_in, 'wb') as fh:
            fh.write(audio_bytes)
        subprocess.run(
            [ff_bin, '-v', 'error', '-y', '-i', tmp_in, '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16', tmp_raw],
            check=True,
        )
        with open(tmp_raw, 'rb') as fh:
            arr, a_sr = _decode_wav_bytes(fh.read())
        max_p = max(0.20, float(profile.get('target_max_pause_s', 0.30)) * (1.0 if acting_style == 'storyteller_pro' else p_scale))
        tgt_p = max(0.10, float(profile.get('target_pause_s', 0.14)))
        arr = compress_long_internal_pauses(arr, a_sr, max_pause_s=max_p, target_pause_s=tgt_p)
        _write_pcm16_wav(tmp_raw, arr, a_sr)
        master_voice_wav(
            tmp_raw, out_wav, speed=1.0, gain_db=0.0,
            ff=ff_bin, sr=sr, emotion=emo_key, apply_pitch=False,
            acting_style=acting_style,
        )
        return {'out_wav': out_wav, 'ok': True, 'engine': 'elevenlabs', 'model': used_model, 'voice_id': voice_id}

    try:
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
        for p in tmp_files:
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass
