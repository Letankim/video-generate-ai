# -*- coding: utf-8 -*-
"""Broadcast-Grade Procedural Sound Effects (SFX) Engine for AI Video Studio Pro.

Ported from D:/FPT/Work/Sass/VideoPaint_Studio/videopaint/sfx.py:
  - Warm, vocal-safe, copyright-free studio foley & transitions (pure numpy DSP)
  - Multi-pass boxcar smoothing + gentle analog tanh soft-clip + cosine edge fades
  - Deterministic RNG seeds for reproducible renders across all 3 engines
"""
from __future__ import annotations

import numpy as np

BASE_SR = 44100


def _smooth_lp(x: np.ndarray, width: int, passes: int = 2) -> np.ndarray:
    w = max(2, int(width))
    ker = np.ones(w, dtype=np.float64) / float(w)
    y = x.astype(np.float64, copy=False)
    for _ in range(max(1, passes)):
        y = np.convolve(y, ker, mode="same")
    return y


def _bandpass(x: np.ndarray, low_w: int, high_w: int) -> np.ndarray:
    return _smooth_lp(x, low_w, passes=2) - _smooth_lp(x, high_w, passes=2)


def _edge_fade(sig: np.ndarray, sr: int = BASE_SR, fade_ms: float = 6.0) -> np.ndarray:
    nf = min(len(sig) // 4, max(8, int(sr * fade_ms / 1000.0)))
    if nf <= 0:
        return sig
    ramp = 0.5 * (1.0 - np.cos(np.pi * np.linspace(0.0, 1.0, nf)))
    out = sig.copy()
    out[:nf] *= ramp
    out[-nf:] *= ramp[::-1]
    return out


def _warm_master(sig: np.ndarray, peak: float = 0.78, sr: int = BASE_SR) -> np.ndarray:
    s = np.tanh(sig * 1.15) / 1.15
    mx = float(np.max(np.abs(s))) if len(s) else 0.0
    if mx > 1e-6:
        s = s * (peak / mx)
    return _edge_fade(s, sr=sr, fade_ms=5.0).astype(np.float32)


def _resample(sig: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    if src_sr == dst_sr or len(sig) == 0:
        return sig.astype(np.float32, copy=False)
    new_len = max(1, int(round(len(sig) * float(dst_sr) / float(src_sr))))
    xp = np.linspace(0.0, 1.0, len(sig), endpoint=False)
    x = np.linspace(0.0, 1.0, new_len, endpoint=False)
    return np.interp(x, xp, sig).astype(np.float32)


STUDIO_SFX_KINDS = (
    "cinema_whoosh",
    "whip_snap",
    "shutter_click_whoosh",
    "curtain_swell",
    "paper_crisp_flip",
    "film_burn_warm",
    "deep_doc_boom",
    "kpi_chime_soft",
    "marker_swipe",
    "card_settle",
    "press_stamp",
    "ui_glass_tick",
)


def synth(kind: str, sr: int = BASE_SR) -> np.ndarray:
    """Synthesize a warm, broadcast-grade studio SFX mono float32 array at `sr` Hz."""
    k = str(kind or "cinema_whoosh").strip().lower()
    aliases = {
        "soft_whoosh": "cinema_whoosh",
        "air_swish": "whip_snap",
        "sub_rise": "curtain_swell",
        "brush_sweep": "marker_swipe",
        "ui_tick": "ui_glass_tick",
        "page_turn": "paper_crisp_flip",
        "shutter": "shutter_click_whoosh",
        "paper_flip": "paper_crisp_flip",
        "film_burn": "film_burn_warm",
        "stamp": "press_stamp",
        "marker": "marker_swipe",
    }
    k = aliases.get(k, k)
    S = BASE_SR

    if k == "cinema_whoosh":
        dur = 0.30
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(401)
        air = _bandpass(rng.normal(0, 1, n), 18, 86) * 2.8
        chest = np.sin(2 * np.pi * np.cumsum(78.0 + 54.0 * np.sin(np.pi * t / dur)) / S) * 0.28
        env = np.sin(np.pi * (t / dur) ** 0.85) ** 1.55
        sig = _warm_master((air + chest) * env, peak=0.72, sr=S)

    elif k == "whip_snap":
        dur = 0.21
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(409)
        air_hi = _bandpass(rng.normal(0, 1, n), 9, 44) * 2.5
        air_lo = _bandpass(rng.normal(0, 1, n), 34, 120) * 1.9
        sweep = np.sin(2 * np.pi * np.cumsum(155.0 + 310.0 * (t / dur) ** 1.2) / S) * 0.16
        env = np.sin(np.pi * (t / dur) ** 0.72) ** 1.45
        sig = _warm_master((air_hi * (t / dur) + air_lo + sweep) * env, peak=0.74, sr=S)

    elif k == "shutter_click_whoosh":
        dur = 0.24
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(419)
        sw = _bandpass(rng.normal(0, 1, n), 12, 62) * 2.4 * (np.sin(np.pi * t / dur) ** 1.4)
        cl_env = np.exp(-((t - 0.045) ** 2) / 0.00009)
        click = (np.sin(2 * np.pi * 1420 * t) * 0.35 + _bandpass(rng.normal(0, 1, n), 4, 16) * 1.6) * cl_env
        sig = _warm_master(sw * 0.72 + click * 0.55, peak=0.72, sr=S)

    elif k == "curtain_swell":
        dur = 0.42
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(421)
        f_sw = 58.0 + 36.0 * (t / dur) ** 1.15
        body = (
            np.sin(2 * np.pi * np.cumsum(f_sw) / S) * 0.55
            + np.sin(2 * np.pi * np.cumsum(f_sw * 1.5) / S) * 0.18
        )
        air = _bandpass(rng.normal(0, 1, n), 24, 110) * 1.8
        env = np.sin(np.pi * (t / dur) ** 0.9) ** 1.6
        sig = _warm_master((body + air) * env, peak=0.68, sr=S)

    elif k == "paper_crisp_flip":
        dur = 0.27
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(431)
        rustle = _bandpass(rng.normal(0, 1, n), 6, 36) * 2.6
        body = _bandpass(rng.normal(0, 1, n), 22, 90) * 1.2
        env = (
            np.sin(np.pi * np.clip(t / 0.16, 0.0, 1.0)) ** 1.35 * 0.85
            + np.exp(-((t - 0.19) ** 2) / 0.0014) * 0.60
        )
        sig = _warm_master((rustle + body) * env, peak=0.68, sr=S)

    elif k == "film_burn_warm":
        dur = 0.36
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(443)
        warm_air = _smooth_lp(rng.normal(0, 1, n), 44, passes=3) * 3.0
        tone = np.sin(2 * np.pi * np.cumsum(110.0 + 70.0 * np.sin(np.pi * t / dur)) / S) * 0.28
        hiss = _bandpass(rng.normal(0, 1, n), 14, 52) * 0.65
        env = np.sin(np.pi * (t / dur) ** 0.8) ** 1.4
        sig = _warm_master((warm_air + tone + hiss) * env, peak=0.70, sr=S)

    elif k == "deep_doc_boom":
        dur = 0.55
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(457)
        f = 46.0 + 52.0 * np.exp(-t * 14.0)
        sub = np.sin(2 * np.pi * np.cumsum(f) / S) * np.exp(-t * 5.2)
        punch = _smooth_lp(rng.normal(0, 1, n), 18, passes=2) * np.exp(-t * 28.0) * 1.15
        tail = _bandpass(rng.normal(0, 1, n), 24, 96) * np.exp(-t * 7.0) * 0.45
        att = np.minimum(1.0, t / 0.008)
        sig = _warm_master((sub * 0.90 + punch * 0.55 + tail) * att, peak=0.80, sr=S)

    elif k == "kpi_chime_soft":
        dur = 0.52
        n = int(S * dur)
        t = np.arange(n) / S
        c1 = np.sin(2 * np.pi * 659.25 * t) * np.exp(-t * 6.5)
        c2 = np.sin(2 * np.pi * 987.77 * np.maximum(0.0, t - 0.055)) * np.exp(-np.maximum(0.0, t - 0.055) * 6.0) * (t >= 0.055)
        c3 = np.sin(2 * np.pi * 1318.51 * np.maximum(0.0, t - 0.11)) * np.exp(-np.maximum(0.0, t - 0.11) * 5.2) * (t >= 0.11) * 0.55
        att = np.minimum(1.0, t / 0.007)
        sig = _warm_master((c1 * 0.65 + c2 * 0.60 + c3) * att, peak=0.66, sr=S)

    elif k == "marker_swipe":
        dur = 0.26
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(463)
        felt = _bandpass(rng.normal(0, 1, n), 7, 28) * 2.2
        texture = 0.78 + 0.22 * np.sin(2 * np.pi * 24.0 * t)
        env = np.sin(np.pi * (t / dur) ** 0.75) ** 1.15
        sig = _warm_master(felt * texture * env, peak=0.62, sr=S)

    elif k == "card_settle":
        dur = 0.18
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(479)
        thud = np.sin(2 * np.pi * np.cumsum(130.0 * np.exp(-t * 18.0) + 54.0) / S) * np.exp(-t * 24.0)
        tap = _bandpass(rng.normal(0, 1, n), 12, 54) * np.exp(-t * 36.0) * 0.9
        sig = _warm_master(thud * 0.8 + tap * 0.45, peak=0.66, sr=S)

    elif k == "press_stamp":
        dur = 0.22
        n = int(S * dur)
        t = np.arange(n) / S
        rng = np.random.default_rng(487)
        impact = np.sin(2 * np.pi * np.cumsum(155.0 * np.exp(-t * 22.0) + 60.0) / S) * np.exp(-t * 19.0)
        snap = _bandpass(rng.normal(0, 1, n), 6, 26) * np.exp(-t * 42.0) * 1.4
        body = _bandpass(rng.normal(0, 1, n), 20, 80) * np.exp(-t * 14.0) * 0.6
        sig = _warm_master((impact * 0.85 + snap * 0.65 + body * 0.4), peak=0.78, sr=S)

    elif k == "ui_glass_tick":
        dur = 0.14
        n = int(S * dur)
        t = np.arange(n) / S
        f = 880.0 + 420.0 * np.exp(-t * 32.0)
        bell = np.sin(2 * np.pi * np.cumsum(f) / S) * np.exp(-t * 28.0)
        harm = np.sin(2 * np.pi * 1760.0 * t) * np.exp(-t * 36.0) * 0.35
        att = np.minimum(1.0, t / 0.003)
        sig = _warm_master((bell + harm) * att, peak=0.64, sr=S)

    else:
        return synth("cinema_whoosh", sr=sr)

    return _resample(sig, S, int(sr))
