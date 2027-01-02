# -*- coding: utf-8 -*-
"""Bộ tổng hợp hơi thở & âm thanh phi ngôn ngữ chuẩn âm học thanh quản người (Vocal Paralinguistic DSP).

Dùng cho Vina-TTS và Edge Neural TTS khi người dùng chèn:
- [thở dài] / [sigh] / [haizz]
- [cười nhẹ] / [cười mỉm] / [chuckle] / [hihi]
- [cười] / [cười lớn] / [haha] / [laugh]
- [há hốc] / [giật mình] / [gasp]
- [hắng giọng] / [khụ] / [ahem]
- [hít thở] / [lấy hơi] / [breath]

Đặc điểm:
- KHÔNG BAO GIỜ đọc chữ giả ("Haizz", "Ha ha", "Khụ") thành tiếng.
- Lọc cộng hưởng thanh quản (biquad bandpass/formant F1/F2/F3) + nguồn hơi mềm pink-shaped noise
  và xung thanh quản điều biến theo giới tính (nam/nữ) -> hòa trộn tự nhiên cùng giọng đọc phòng thu.
"""
from __future__ import annotations

import math
import re
from typing import List, Tuple

import numpy as np


_CUE_MAP = {
    'thở dài': 'sigh', 'tho dai': 'sigh', 'sigh': 'sigh', 'haizz': 'sigh', 'exhale': 'sigh',
    'cười nhẹ': 'chuckle', 'cuoi nhe': 'chuckle', 'cười mỉm': 'chuckle', 'cuoi mim': 'chuckle',
    'chuckle': 'chuckle', 'hihi': 'chuckle', 'cười đểu': 'chuckle', 'cuoi deu': 'chuckle',
    'cười khẩy': 'chuckle', 'cuoi khay': 'chuckle', 'khẩy': 'chuckle', 'khay': 'chuckle',
    'cười': 'laugh', 'cuoi': 'laugh', 'cười lớn': 'laugh', 'cuoi lon': 'laugh',
    'haha': 'laugh', 'laugh': 'laugh', 'laughter': 'laugh',
    'há hốc': 'gasp', 'ha hoc': 'gasp', 'giật mình': 'gasp', 'giat minh': 'gasp', 'gasp': 'gasp',
    'hắng giọng': 'throat_clear', 'hang giong': 'throat_clear',
    'ahem': 'throat_clear', 'khụ': 'throat_clear', 'khu': 'throat_clear',
    'clear throat': 'throat_clear', 'clear_throat': 'throat_clear',
    'hít thở': 'breath', 'hit tho': 'breath', 'lấy hơi': 'breath', 'lay hoi': 'breath',
    'breath': 'breath', 'inhale': 'breath',
    'hét': 'scream', 'het': 'scream', 'á': 'scream', 'áaa': 'scream', 'aaa': 'scream',
    'la lớn': 'scream', 'la lon': 'scream', 'scream': 'scream',
    'hắt xì': 'sneeze', 'hat xi': 'sneeze', 'ắt xì': 'sneeze', 'at xi': 'sneeze', 'sneeze': 'sneeze',
    'nức nở': 'sob', 'nuc no': 'sob', 'hức': 'sob', 'huc': 'sob',
    'khóc nhẹ': 'sob', 'khoc nhe': 'sob', 'sob': 'sob',
    'lắp bắp': 'stutter', 'lap bap': 'stutter', 'cà lăm': 'stutter', 'ca lam': 'stutter', 'stutter': 'stutter',
}

_CUE_MOOD_AFTER = {
    'sigh': 'sad',
    'chuckle': 'funny',
    'laugh': 'funny',
    'gasp': 'surprised',
    'throat_clear': 'serious',
    'breath': '',
    'scream': 'dramatic',
    'sneeze': 'funny',
    'sob': 'sad',
    'stutter': 'surprised',
}

_BRACKET_RX = re.compile(r'\[([^\[\]\n]{1,48})\]')
_PAUSE_RX = re.compile(r'^(?:nghỉ|nghi|ngắt|ngat|pause)(?:\s+([\d.,]+)\s*(ms|s)?)?$', re.I)


def cue_mood_hint(cue_kind: str) -> str:
    return _CUE_MOOD_AFTER.get(cue_kind, '')


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Tạo nhiễu hồng êm (1/f) không chói gắt như nhiễu trắng."""
    if n <= 0:
        return np.zeros(0, dtype=np.float32)
    white = rng.standard_normal(n).astype(np.float64)
    # 3-pole Voss-like smoothing via FFT 1/sqrt(f)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0)
    scale = np.ones_like(freqs)
    nz = freqs > 0
    scale[nz] = 1.0 / np.power(freqs[nz] * n, 0.42)
    scale[0] = 0.0
    pink = np.fft.irfft(spec * scale, n=n).astype(np.float32)
    pk = float(np.max(np.abs(pink))) if pink.size else 1.0
    return pink / (pk + 1e-8)


def _biquad_bp_tv(x: np.ndarray, sr: int, f_start: float, f_end: float, q: float = 4.0) -> np.ndarray:
    """Lọc thông dải formant quét tần số mượt theo khối 2ms."""
    if x.size == 0:
        return x
    y = np.zeros_like(x, dtype=np.float32)
    blk = max(32, sr // 500)
    n_blk = (x.size + blk - 1) // blk
    x1 = x2 = y1 = y2 = 0.0
    for bi in range(n_blk):
        i0 = bi * blk
        i1 = min(x.size, i0 + blk)
        u = bi / float(max(1, n_blk - 1))
        fc = max(80.0, min(sr * 0.42, f_start + (f_end - f_start) * u))
        w0 = 2.0 * math.pi * fc / sr
        cw = math.cos(w0)
        sw = math.sin(w0)
        alpha = sw / (2.0 * max(0.5, q))
        b0 = alpha
        b2 = -alpha
        a0 = 1.0 + alpha
        a1 = -2.0 * cw
        a2 = 1.0 - alpha
        ib0, ib2, ia1, ia2 = b0 / a0, b2 / a0, a1 / a0, a2 / a0
        for i in range(i0, i1):
            xi = float(x[i])
            yi = ib0 * xi + ib2 * x2 - ia1 * y1 - ia2 * y2
            x2, x1 = x1, xi
            y2, y1 = y1, yi
            y[i] = yi
    return y


def _glottal_pulse(t: np.ndarray, f0_curve: np.ndarray) -> np.ndarray:
    """Xung dây thanh mềm (Rosenberg-like) an toàn không NaN cho âm thanh phi ngôn ngữ nhẹ."""
    dt = max(1e-6, float(t[-1] - t[0])) if t.size > 1 else 1.0
    phase = np.cumsum(f0_curve / float(max(1.0, len(t) / dt))) % 1.0
    open_p = 0.62
    s_open = np.maximum(0.0, np.sin(math.pi * np.clip(phase / open_p, 0.0, 1.0))) ** 1.35
    s_close = -0.18 * np.sin(math.pi * np.clip((phase - open_p) / (1.0 - open_p), 0.0, 1.0))
    return np.where(phase < open_p, s_open, s_close).astype(np.float32)


def _norm_rms(sig: np.ndarray, target_rms: float, max_peak: float = 0.88) -> np.ndarray:
    x = np.asarray(sig, dtype=np.float32)
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    rms = float(np.sqrt(np.mean(x * x))) if x.size else 0.0
    if rms > 1e-6:
        x = x * (target_rms / rms)
    pk = float(np.max(np.abs(x))) if x.size else 0.0
    if pk > max_peak:
        x = x * (max_peak / pk)
    return x


def _fade_edges(x: np.ndarray, sr: int, fi_s: float = 0.018, fo_s: float = 0.032) -> np.ndarray:
    y = x.copy()
    fi = min(y.size // 3, max(4, int(fi_s * sr)))
    fo = min(y.size // 3, max(4, int(fo_s * sr)))
    if fi > 1:
        y[:fi] *= np.sin(np.linspace(0.0, math.pi * 0.5, fi, dtype=np.float32))
    if fo > 1:
        y[-fo:] *= np.cos(np.linspace(0.0, math.pi * 0.5, fo, dtype=np.float32))
    return y


def synth_vocal_cue(
    kind: str,
    sr: int = 44100,
    female: bool = False,
    target_rms: float = 0.075,
    seed: int = 0,
) -> np.ndarray:
    """Tổng hợp âm thanh phi ngôn ngữ tự nhiên, ấm áp khớp giới tính giọng đọc."""
    k = str(kind or '').strip().lower()
    rng = np.random.default_rng(int(seed) & 0xFFFFFFFF)
    shift = 1.18 if female else 1.0
    f0_base = 228.0 if female else 132.0

    if k == 'sigh':
        # Pha 1: hít nhẹ 0.14s -> nghỉ cực ngắn 0.03s -> Pha 2: thở dài thả lỏng 0.68s
        n1 = int(0.14 * sr)
        t1 = np.arange(n1, dtype=np.float32) / sr
        in_env = np.sin(np.pi * np.clip(t1 / 0.14, 0, 1)) ** 1.4
        inhale = (_biquad_bp_tv(_pink_noise(n1, rng), sr, 680 * shift, 960 * shift, q=2.6) * 0.55
                  + _biquad_bp_tv(_pink_noise(n1, rng), sr, 1850 * shift, 2350 * shift, q=3.8) * 0.25) * in_env * 0.36
        gap = np.zeros(int(0.03 * sr), dtype=np.float32)
        n2 = int(0.68 * sr)
        t2 = np.arange(n2, dtype=np.float32) / sr
        u = t2 / 0.68
        ex_env = np.power(np.clip(u / 0.14, 0, 1), 1.3) * np.exp(-3.1 * np.maximum(0.0, u - 0.10))
        noise2 = _pink_noise(n2, rng)
        f1 = _biquad_bp_tv(noise2, sr, 540 * shift, 290 * shift, q=3.4)
        f2 = _biquad_bp_tv(noise2, sr, 1420 * shift, 920 * shift, q=4.2)
        f3 = _biquad_bp_tv(noise2, sr, 2480 * shift, 1960 * shift, q=5.0)
        # Chút âm thanh quản mềm hạ dần đầu hơi thở dài
        f0_c = f0_base * (1.06 - 0.26 * u)
        voicing_env = np.exp(-6.5 * np.maximum(0.0, u - 0.04)) * np.clip(u / 0.05, 0, 1) * 0.22
        voiced = _biquad_bp_tv(_glottal_pulse(t2, f0_c), sr, 460 * shift, 310 * shift, q=3.0) * voicing_env
        exhale = (f1 * 0.68 + f2 * 0.42 + f3 * 0.18 + voiced) * ex_env
        sig = np.concatenate([inhale, gap, exhale])
        return _fade_edges(_norm_rms(sig, target_rms * 0.90), sr, 0.02, 0.05)

    if k in ('chuckle', 'laugh'):
        is_big = (k == 'laugh')
        n_pulses = 4 if is_big else 3
        step_s = 0.145 if is_big else 0.135
        dur_s = n_pulses * step_s + 0.16
        n = int(dur_s * sr)
        t = np.arange(n, dtype=np.float32) / sr
        env = np.zeros(n, dtype=np.float32)
        f0_c = np.full(n, f0_base * (1.22 if is_big else 1.06), dtype=np.float32)
        for pi in range(n_pulses):
            tc = 0.04 + pi * step_s
            amp = (0.95 if is_big else 0.72) * (0.82 ** pi)
            w_p = 0.040 if is_big else 0.036
            pulse = np.exp(-0.5 * ((t - tc) / w_p) ** 2) * amp
            env += pulse
            # Cao độ hơi nhích rồi rơi mỗi tiếng cười
            f0_c += (26.0 if female else 18.0) * pulse * (1.0 - 0.12 * pi)
        noise = _pink_noise(n, rng)
        breath_layer = (
            _biquad_bp_tv(noise, sr, 720 * shift, 560 * shift, q=3.0) * 0.55
            + _biquad_bp_tv(noise, sr, 1650 * shift, 1380 * shift, q=4.2) * 0.35
        ) * env
        glott = _glottal_pulse(t, f0_c)
        voiced_layer = (
            _biquad_bp_tv(glott, sr, 680 * shift, 540 * shift, q=3.6) * 0.65
            + _biquad_bp_tv(glott, sr, 1480 * shift, 1260 * shift, q=4.6) * 0.35
        ) * env
        sig = voiced_layer * (0.46 if is_big else 0.32) + breath_layer * (0.68 if is_big else 0.78)
        return _fade_edges(_norm_rms(sig, target_rms * (1.02 if is_big else 0.80)), sr, 0.012, 0.045)

    if k == 'gasp':
        n = int(0.24 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        u = t / 0.24
        env = np.power(np.clip(u / 0.28, 0, 1), 1.4) * np.exp(-5.0 * np.maximum(0.0, u - 0.32))
        noise = _pink_noise(n, rng)
        sig = (
            _biquad_bp_tv(noise, sr, 460 * shift, 780 * shift, q=2.8) * 0.65
            + _biquad_bp_tv(noise, sr, 1380 * shift, 2180 * shift, q=3.8) * 0.40
        ) * env
        return _fade_edges(_norm_rms(sig, target_rms * 0.92), sr, 0.012, 0.025)

    if k == 'throat_clear':
        n = int(0.32 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        env = (
            np.exp(-0.5 * ((t - 0.09) / 0.036) ** 2) * 0.95
            + np.exp(-0.5 * ((t - 0.20) / 0.042) ** 2) * 0.78
        )
        noise = _pink_noise(n, rng)
        glott = _glottal_pulse(t, np.full(n, f0_base * 0.82, dtype=np.float32))
        sig = (
            _biquad_bp_tv(glott * 0.55 + noise * 0.65, sr, 340 * shift, 420 * shift, q=2.6) * 0.70
            + _biquad_bp_tv(noise, sr, 1180 * shift, 1020 * shift, q=3.8) * 0.35
        ) * env
        return _fade_edges(_norm_rms(sig, target_rms * 0.82), sr, 0.015, 0.03)

    # Default: soft studio breath ('breath')
    n = int(0.20 * sr)
    t = np.arange(n, dtype=np.float32) / sr
    u = t / 0.20
    env = np.sin(math.pi * np.clip(u, 0, 1)) ** 1.6
    noise = _pink_noise(n, rng)
    sig = (
        _biquad_bp_tv(noise, sr, 580 * shift, 760 * shift, q=2.5) * 0.60
        + _biquad_bp_tv(noise, sr, 1650 * shift, 2050 * shift, q=3.8) * 0.28
    ) * env
    return _fade_edges(_norm_rms(sig, target_rms * 0.42), sr, 0.02, 0.03)


def apply_vietnamese_stutter(text: str) -> str:
    """Tạo hiệu ứng nói lắp tự nhiên ở đầu mệnh đề: 'tui bận' -> 'tui, tui... tui bận'."""
    s = str(text or '').strip()
    if not s:
        return s
    m = re.match(r'^([^\s,.;:!?]+)(.*)$', s, flags=re.S)
    if not m:
        return s
    first, rest = m.group(1), m.group(2)
    clean_first = first.strip('"\'“”()')
    if len(clean_first) < 1 or len(clean_first) > 12:
        return s
    return f'{first}, {clean_first.lower()}... {clean_first.lower()}{rest}'


def parse_paralinguistic_segments(text: str) -> List[Tuple[str, object]]:
    """Tách chuỗi chứa thẻ [...] thành danh sách [('cue', kind) | ('stutter', True) | ('pause', sec) | ('text', clean_str)].
    Tuyệt đối KHÔNG để lọt bất kỳ thẻ ngoặc vuông nào vào đoạn ('text', ...).
    """
    raw = str(text or '')
    if not raw.strip():
        return []
    segs: List[Tuple[str, object]] = []
    pos = 0
    for m in _BRACKET_RX.finditer(raw):
        if m.start() > pos:
            chunk = raw[pos:m.start()].strip()
            if chunk:
                segs.append(('text', chunk))
        inner = re.sub(r'\s+', ' ', m.group(1).strip().lower().replace('_', ' '))
        pm = _PAUSE_RX.match(inner)
        if pm:
            val_s = (pm.group(1) or '0.45').replace(',', '.')
            unit = (pm.group(2) or 's').lower()
            try:
                sec = float(val_s)
                if unit == 'ms':
                    sec /= 1000.0
            except ValueError:
                sec = 0.45
            sec = max(0.08, min(2.5, sec))
            segs.append(('pause', sec))
        elif inner in _CUE_MAP:
            mapped = _CUE_MAP[inner]
            if mapped == 'stutter':
                segs.append(('stutter', True))
            else:
                segs.append(('cue', mapped))
        # Mọi thẻ đạo diễn khác ([nghiêm túc], [trầm tư], [vui], [buồn]...) bị ẩn khỏi text đọc
        pos = m.end()
    if pos < len(raw):
        tail = raw[pos:].strip()
        if tail:
            segs.append(('text', tail))
    return segs
