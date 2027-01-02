# -*- coding: utf-8 -*-
"""Unified Voice Consistency & Rhythm Director (`engine/voice_director.py`).

Implements:
  1. Speaker Timbre Embedding (40-dim L2-normalized Log-Mel Cepstral Speaker Vector
     over voiced frames — `<5ms` zero native deps; automatically upgrades to
     `resemblyzer` or `speechbrain` ECAPA if installed in CI).
  2. Program Consistency Audit (`audit_program_consistency`): cosine similarity
     (min/mean), F0 median spread (st), F0 IQR (st), speaking rate CV (%),
     Active-RMS spread (dB), outlier detection, 0-100 score & pass/fail verdict.
  3. Shared Rhythm Grammar Preprocessor (`normalize_rhythm_text`) loaded from
     `engine/voice_rhythm.json`.
  4. Strategy A — Overlapping Primed Window Planner (`plan_primed_windows`).
  5. Strategy D — Embedding-Guided Composite Drift Score (`composite_candidate_cost`).
  6. Unified entry (`audit_and_build_qa`, `synthesize_program`).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
import wave
from typing import Any, Callable

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RHYTHM_PATH = os.path.join(HERE, "voice_rhythm.json")

_RHYTHM_CACHE: dict[str, dict[str, Any]] | None = None
_EMBED_BACKEND_CACHE: tuple[str, Any] | None = None
_KNNVC_MODEL_CACHE: Any = None
_DEFAULT_RHYTHM: dict[str, Any] = {
    "target_sps": 4.90,
    "max_words_per_clause": 15,
    "comma_pause_s": 0.16,
    "period_pause_s": 0.30,
    "scene_pause_s": 0.48,
    "pre_climax_pause_s": 0.12,
    "max_time_stretch": 0.08,
    "min_sim_threshold": 0.82,
    "max_f0_spread_st": 2.20,
    "max_sps_cv_pct": 12.0,
    "max_rms_spread_db": 0.90,
    "priming_phrase": "Bây giờ bắt đầu nhé.",
}
_VN_CONJUNCTIONS = (
    "nhưng", "tuy nhiên", "vì vậy", "cho nên", "bởi vì", "mà", "hoặc",
    "rồi", "khi", "nếu", "để", "thì", "vậy nên", "và",
)
_TAG_RX = re.compile(r"\[[^\]\n]{1,48}\]")


def load_rhythm_profile(style: str = "natural") -> dict[str, Any]:
    global _RHYTHM_CACHE
    if _RHYTHM_CACHE is None:
        loaded: dict[str, dict[str, Any]] = {}
        if os.path.isfile(RHYTHM_PATH):
            try:
                with open(RHYTHM_PATH, "r", encoding="utf-8") as fh:
                    raw = json.load(fh)
                if isinstance(raw, dict):
                    loaded = {str(k).lower(): dict(v) for k, v in raw.items() if isinstance(v, dict)}
            except Exception:
                loaded = {}
        _RHYTHM_CACHE = loaded
    key = str(style or "natural").strip().lower()
    out = dict(_DEFAULT_RHYTHM)
    out.update(_RHYTHM_CACHE.get(key) or _RHYTHM_CACHE.get("natural") or {})
    return out


# ==============================================================================
# 1. Speaker Timbre Embedding & Cosine Similarity
# ==============================================================================

def _read_mono_float(wav_or_arr: Any, sr: int | None = None) -> tuple[np.ndarray, int]:
    if isinstance(wav_or_arr, (str, os.PathLike)):
        with wave.open(str(wav_or_arr), "rb") as wf:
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
        return x, in_sr
    return np.asarray(wav_or_arr, dtype=np.float32).flatten(), int(sr or 44100)


def _resample_to_16k(x: np.ndarray, sr: int) -> tuple[np.ndarray, int]:
    if sr == 16000 or x.size == 0:
        return x, sr
    try:
        from scipy.signal import resample_poly

        g = math.gcd(16000, int(sr))
        return resample_poly(x, 16000 // g, int(sr) // g).astype(np.float32), 16000
    except Exception:
        ratio = float(sr) / 16000.0
        idx = np.arange(0, int(x.size / ratio), dtype=np.float32) * ratio
        idx = np.clip(idx.astype(np.int64), 0, max(0, x.size - 1))
        return x[idx].astype(np.float32), 16000


def _mel_filterbank(n_mels: int, n_fft: int, sr: int = 16000, fmin: float = 80.0, fmax: float = 7600.0) -> np.ndarray:
    def hz_to_mel(hz: float) -> float:
        return 2595.0 * math.log10(1.0 + hz / 700.0)

    def mel_to_hz(m: np.ndarray) -> np.ndarray:
        return 700.0 * (10.0 ** (m / 2595.0) - 1.0)

    mels = np.linspace(hz_to_mel(fmin), hz_to_mel(min(fmax, sr * 0.49)), n_mels + 2)
    hz = mel_to_hz(mels)
    bins = np.floor((n_fft + 1) * hz / sr).astype(np.int32)
    fb = np.zeros((n_mels, n_fft // 2 + 1), dtype=np.float32)
    for m in range(1, n_mels + 1):
        f_l, f_c, f_r = bins[m - 1], bins[m], bins[m + 1]
        if f_c > f_l:
            for k in range(max(0, f_l), min(fb.shape[1], f_c)):
                fb[m - 1, k] = (k - f_l) / float(f_c - f_l)
        if f_r > f_c:
            for k in range(max(0, f_c), min(fb.shape[1], f_r)):
                fb[m - 1, k] = (f_r - k) / float(f_r - f_c)
    return fb


def _get_embed_backend() -> tuple[str, Any]:
    """Use neural speaker embedding (`speechbrain` ECAPA-TDNN or `resemblyzer`) if installed, else fast MFCC-40."""
    global _EMBED_BACKEND_CACHE
    if _EMBED_BACKEND_CACHE is not None:
        return _EMBED_BACKEND_CACHE
    forced = os.environ.get("VOICE_EMBED_BACKEND", "").strip().lower()
    if forced == "mfcc":
        _EMBED_BACKEND_CACHE = ("mfcc40", None)
        return _EMBED_BACKEND_CACHE
    if forced in ("", "ecapa", "speechbrain"):
        try:
            from speechbrain.inference.speaker import EncoderClassifier  # type: ignore

            savedir = os.path.expanduser("~/.cache/speechbrain/spkrec-ecapa-voxceleb")
            os.makedirs(savedir, exist_ok=True)
            clf = EncoderClassifier.from_hparams(
                source="speechbrain/spkrec-ecapa-voxceleb",
                savedir=savedir,
                run_opts={"device": "cpu"},
            )
            _EMBED_BACKEND_CACHE = ("ecapa", clf)
            return _EMBED_BACKEND_CACHE
        except Exception:
            pass
    if forced in ("", "resemblyzer"):
        try:
            from resemblyzer import VoiceEncoder  # type: ignore

            _EMBED_BACKEND_CACHE = ("resemblyzer", VoiceEncoder())
            return _EMBED_BACKEND_CACHE
        except Exception:
            pass
    _EMBED_BACKEND_CACHE = ("mfcc40", None)
    return _EMBED_BACKEND_CACHE


def embedding_backend_name() -> str:
    return _get_embed_backend()[0]


def _extract_mfcc40(x16: np.ndarray, sr: int = 16000) -> np.ndarray:
    """40-dim L2-normalized Log-Mel Cepstral Speaker Vector (20 MFCC means + 20 stds over voiced frames).

    Uses peak-relative floor clamping and per-utterance mean-subtracted log-mel
    spectral shape so silent high-frequency bands never dominate cosine similarity.
    """
    from scipy.fftpack import dct

    n_fft = 512
    win_len = 400  # 25ms
    hop_len = 160  # 10ms
    n_mels = 40
    n_mfcc = 21  # drop c0 (overall loudness) -> 20 timbre coefficients

    if x16.size < win_len + hop_len:
        return np.zeros(40, dtype=np.float32)

    # Pre-emphasis balances vocal tract formants
    y = np.append(x16[0], x16[1:] - 0.97 * x16[:-1]).astype(np.float32)
    n_frames = 1 + (y.size - win_len) // hop_len
    if n_frames <= 0:
        return np.zeros(40, dtype=np.float32)
    idx = np.arange(win_len)[None, :] + (np.arange(n_frames) * hop_len)[:, None]
    frames = y[idx]
    rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
    thr = max(0.008, float(np.percentile(rms, 75)) * 0.25)
    voiced = frames[rms >= thr]
    if voiced.shape[0] < 3:
        voiced = frames

    ham = np.hamming(win_len).astype(np.float32)
    spec = np.abs(np.fft.rfft(voiced * ham, n=n_fft, axis=1)) ** 2
    fb = _mel_filterbank(n_mels, n_fft, sr=sr)
    mel_e = spec @ fb.T
    # Peak-relative dynamic range (60 dB below utterance max) avoids -23 floor dominance
    pk = float(np.max(mel_e)) if mel_e.size else 1.0
    floor = max(pk * 1e-6, 1e-12)
    log_mel = np.log(np.maximum(mel_e, floor))
    # Subtract per-frame mean (loudness invariance) & per-frame global bias
    log_mel = log_mel - np.mean(log_mel, axis=1, keepdims=True)
    mfcc = dct(log_mel, type=2, axis=1, norm="ortho")[:, 1:n_mfcc]

    # Weight lower-to-mid cepstral coefficients slightly less than formant-rich higher shape
    mu = np.mean(mfcc, axis=0)
    sd = np.std(mfcc, axis=0) * 0.55
    vec = np.concatenate([mu, sd]).astype(np.float32)
    # Subtract vector mean to focus cosine similarity on relative spectral contour
    vec = vec - float(np.mean(vec))
    norm = float(np.linalg.norm(vec))
    return (vec / norm) if norm > 1e-8 else np.zeros(40, dtype=np.float32)


def extract_speaker_embedding(wav_or_arr: Any, sr: int | None = None) -> np.ndarray:
    x, in_sr = _read_mono_float(wav_or_arr, sr)
    if x.size < max(320, in_sr // 16):
        return np.zeros(40, dtype=np.float32)
    x16, _ = _resample_to_16k(x, in_sr)
    backend, model = _get_embed_backend()
    if backend == "resemblyzer" and model is not None:
        try:
            emb = np.asarray(model.embed_utterance(x16), dtype=np.float32).flatten()
            n = float(np.linalg.norm(emb))
            return (emb / n) if n > 1e-8 else emb
        except Exception:
            pass
    elif backend == "ecapa" and model is not None:
        try:
            import torch  # type: ignore

            with torch.no_grad():
                t_in = torch.from_numpy(np.ascontiguousarray(x16, dtype=np.float32)).unsqueeze(0)
                emb = model.encode_batch(t_in).squeeze().cpu().numpy().astype(np.float32).flatten()
            n = float(np.linalg.norm(emb))
            return (emb / n) if n > 1e-8 else emb
        except Exception:
            pass
    return _extract_mfcc40(x16, 16000)


def cosine_similarity(e1: np.ndarray, e2: np.ndarray) -> float:
    a = np.asarray(e1, dtype=np.float32).flatten()
    b = np.asarray(e2, dtype=np.float32).flatten()
    if a.size == 0 or b.size == 0 or a.size != b.size:
        return 0.0
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na <= 1e-8 or nb <= 1e-8:
        return 0.0
    return float(np.clip(np.dot(a, b) / (na * nb), -1.0, 1.0))


def compute_centroid_embedding(embeddings: list[np.ndarray], ref_embedding: np.ndarray | None = None, ref_weight: float = 0.28) -> np.ndarray:
    valid = [e for e in embeddings if e is not None and np.linalg.norm(e) > 1e-6]
    if not valid:
        return ref_embedding if ref_embedding is not None else np.zeros(40, dtype=np.float32)
    mat = np.stack(valid, axis=0)
    med = np.median(mat, axis=0).astype(np.float32)
    if ref_embedding is not None and ref_embedding.shape == med.shape and np.linalg.norm(ref_embedding) > 1e-6:
        w = max(0.0, min(0.65, float(ref_weight)))
        med = (1.0 - w) * med + w * ref_embedding.astype(np.float32)
    n = float(np.linalg.norm(med))
    return (med / n) if n > 1e-8 else med


# ==============================================================================
# 2. Rhythm Grammar Preprocessor & Overlapping Primed Windows (Strategy A)
# ==============================================================================

def normalize_rhythm_text(text: str, style: str = "natural") -> str:
    """Normalize punctuation and gently insert breathing commas into overly long Vietnamese clauses."""
    prof = load_rhythm_profile(style)
    max_words = int(prof.get("max_words_per_clause", 15))
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    if not s:
        return ""
    s = s.replace("...", "…").replace("..", ".")
    s = re.sub(r"\s+([,.;:!?…])", r"\1", s)
    s = re.sub(r"([,;:])([^\s])", r"\1 \2", s)

    # Split overly long comma-free clauses softly at natural Vietnamese conjunctions
    parts = re.split(r"([,.!?…;])", s)
    rebuilt: list[str] = []
    for p in parts:
        if re.fullmatch(r"[,.!?…;]", p):
            rebuilt.append(p)
            continue
        words = p.strip().split()
        if len(words) > max_words:
            # Find conjunction closest to midpoint
            mid = len(words) // 2
            best_idx = -1
            best_dist = 999
            for idx in range(max(4, mid - 5), min(len(words) - 3, mid + 5)):
                wl = words[idx].lower()
                if wl in _VN_CONJUNCTIONS and abs(idx - mid) < best_dist:
                    best_idx = idx
                    best_dist = abs(idx - mid)
            if best_idx > 0:
                rebuilt.append((" " if rebuilt and rebuilt[-1] not in ("",) else "") + " ".join(words[:best_idx]) + ", " + " ".join(words[best_idx:]))
                continue
        rebuilt.append((" " if rebuilt and rebuilt[-1] in (",", ".", "!", "?", "…", ";") else "") + " ".join(words))
    out = "".join(rebuilt).strip()
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r",\s*,", ",", out)
    return out


def plan_primed_windows(paragraphs: list[str], max_words: int = 38, prime_words: int = 7) -> list[dict[str, Any]]:
    """Plan flowing synthesis windows with overlapping priming tail text (Strategy A).

    Returns list of dicts:
      { 'window_idx': int, 'para_indices': [int], 'prime_text': str, 'body_text': str, 'full_text': str }
    """
    cleaned = [re.sub(r"\s+", " ", str(p or "")).strip() for p in paragraphs]
    windows: list[dict[str, Any]] = []
    cur_idxs: list[int] = []
    cur_words = 0

    for idx, txt in enumerate(cleaned):
        if not txt:
            continue
        wc = len(txt.split())
        if cur_idxs and (cur_words + wc > max_words):
            windows.append({"para_indices": cur_idxs, "body_text": " ".join(cleaned[i] for i in cur_idxs)})
            cur_idxs = [idx]
            cur_words = wc
        else:
            cur_idxs.append(idx)
            cur_words += wc
    if cur_idxs:
        windows.append({"para_indices": cur_idxs, "body_text": " ".join(cleaned[i] for i in cur_idxs)})

    out: list[dict[str, Any]] = []
    for wi, w in enumerate(windows):
        body = w["body_text"]
        if not body.endswith((".", "!", "?", "…")):
            body += "."
        prime = ""
        if wi > 0:
            prev_words = windows[wi - 1]["body_text"].split()
            tail = " ".join(prev_words[-prime_words:]).strip(" ,;:")
            if tail:
                prime = tail if tail.endswith((".", "!", "?", "…")) else (tail + ".")
        out.append({
            "window_idx": wi,
            "para_indices": w["para_indices"],
            "prime_text": prime,
            "body_text": body,
            "full_text": f"{prime} {body}".strip() if prime else body,
        })
    return out


# ==============================================================================
# 2b. Strategy C — CPU kNN-VC Timbre Lock (`bshall/knn-vc`)
# ==============================================================================

def _resample_pcm(x: np.ndarray, in_sr: int, out_sr: int) -> np.ndarray:
    arr = np.asarray(x, dtype=np.float32).flatten()
    if in_sr == out_sr or arr.size == 0 or in_sr <= 0 or out_sr <= 0:
        return arr
    try:
        from scipy.signal import resample_poly

        g = math.gcd(int(out_sr), int(in_sr))
        return resample_poly(arr, int(out_sr) // g, int(in_sr) // g).astype(np.float32)
    except Exception:
        ratio = float(in_sr) / float(out_sr)
        out_len = max(1, int(round(arr.size / ratio)))
        idx = np.clip((np.arange(out_len, dtype=np.float32) * ratio).astype(np.int64), 0, max(0, arr.size - 1))
        return arr[idx].astype(np.float32)


def knnvc_available() -> bool:
    """Fast check whether CPU kNN-VC dependencies (`torch`, `torchaudio`) are installed."""
    if os.environ.get("VOICE_DISABLE_KNNVC", "").strip() == "1":
        return False
    if _KNNVC_MODEL_CACHE is False:
        return False
    return (
        importlib.util.find_spec("torch") is not None
        and importlib.util.find_spec("torchaudio") is not None
    )


def _load_knnvc_model() -> Any:
    global _KNNVC_MODEL_CACHE
    if _KNNVC_MODEL_CACHE is not None:
        return None if _KNNVC_MODEL_CACHE is False else _KNNVC_MODEL_CACHE
    if not knnvc_available():
        _KNNVC_MODEL_CACHE = False
        return None
    try:
        import torch  # type: ignore

        hub_dir = os.path.expanduser("~/.cache/torch/hub")
        os.makedirs(hub_dir, exist_ok=True)
        torch.hub.set_dir(hub_dir)
        model = torch.hub.load(
            "bshall/knn-vc",
            "knn_vc",
            prematched=True,
            trust_repo=True,
            pretrained=True,
            device="cpu",
        )
        _KNNVC_MODEL_CACHE = model
        return model
    except Exception:
        _KNNVC_MODEL_CACHE = False
        return None


def convert_voice_knnvc(
    pcm: np.ndarray,
    sr: int,
    ref_wav_path: str,
    topk: int = 4,
    max_chunk_s: float = 28.0,
) -> np.ndarray:
    """Convert mono speech PCM toward `ref_wav_path` timbre using CPU kNN-VC.

    Avoids `torchaudio.load()` (safe against `libtorchcodec` issues on Linux CPU Python 3.12),
    processes long audio in `<= max_chunk_s` overlapping windows with 0.15s cosine crossfade,
    preserves duration & Active-RMS, and returns `np.float32` mono audio at `sr`.
    """
    orig = np.asarray(pcm, dtype=np.float32).flatten()
    if orig.size < max(320, int(sr * 0.2)):
        return orig
    if not ref_wav_path or not os.path.isfile(ref_wav_path):
        raise FileNotFoundError(f"Missing reference WAV for kNN-VC: {ref_wav_path}")

    knn_vc = _load_knnvc_model()
    if knn_vc is None:
        raise RuntimeError("kNN-VC model is not available on this host.")

    import torch  # type: ignore
    import giong_tu_nhien as GTN  # local import avoids cycles

    ref_pcm, ref_sr = _read_mono_float(ref_wav_path)
    ref_16k = _resample_pcm(ref_pcm, ref_sr, 16000)
    if ref_16k.size < 1600:
        raise RuntimeError("Reference WAV for kNN-VC is too short.")

    x16 = _resample_pcm(orig, int(sr), 16000)
    vc_sr = 16000
    chunk_n = max(vc_sr * 4, int(round(max(4.0, float(max_chunk_s)) * vc_sr)))
    ov_n = int(round(0.15 * vc_sr))
    step_n = max(vc_sr, chunk_n - ov_n)

    with torch.no_grad():
        ref_tensor = torch.from_numpy(np.ascontiguousarray(ref_16k, dtype=np.float32)).unsqueeze(0)
        try:
            matching_set = knn_vc.get_matching_set([ref_tensor])
        except Exception:
            matching_set = knn_vc.get_matching_set([str(ref_wav_path)])

        starts: list[int] = list(range(0, x16.size, step_n))
        if len(starts) > 1 and (x16.size - starts[-1]) < vc_sr // 2:
            starts.pop()

        stitched = np.zeros(0, dtype=np.float32)
        for ci, s0 in enumerate(starts):
            s1 = x16.size if ci == len(starts) - 1 else min(x16.size, s0 + chunk_n)
            seg = np.ascontiguousarray(x16[s0:s1], dtype=np.float32)
            seg_t = torch.from_numpy(seg).unsqueeze(0)
            query_seq = knn_vc.get_features(seg_t)
            out_t = knn_vc.match(query_seq, matching_set, topk=max(1, int(topk)))
            out_c = out_t.squeeze().detach().cpu().numpy().astype(np.float32).flatten()
            if out_c.size == 0:
                out_c = seg
            if stitched.size == 0:
                stitched = out_c
            else:
                n_ov = min(ov_n, stitched.size, out_c.size)
                if n_ov > 4:
                    fade_out = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, n_ov, dtype=np.float32)))
                    fade_in = 1.0 - fade_out
                    blend = stitched[-n_ov:] * fade_out + out_c[:n_ov] * fade_in
                    stitched = np.concatenate([stitched[:-n_ov], blend, out_c[n_ov:]])
                else:
                    stitched = np.concatenate([stitched, out_c])

    out_sr_arr = _resample_pcm(stitched, vc_sr, int(sr))
    if out_sr_arr.size != orig.size:
        if out_sr_arr.size > orig.size:
            out_sr_arr = out_sr_arr[: orig.size]
        else:
            out_sr_arr = np.pad(out_sr_arr, (0, orig.size - out_sr_arr.size), mode="constant")

    src_rms = float(GTN._active_speech_rms(orig, int(sr)))
    dst_rms = float(GTN._active_speech_rms(out_sr_arr, int(sr)))
    if src_rms > 0.008 and dst_rms > 0.008:
        gain = max(0.55, min(1.80, src_rms / dst_rms))
        out_sr_arr = out_sr_arr * gain
    pk = float(np.max(np.abs(out_sr_arr))) if out_sr_arr.size else 0.0
    if pk > 0.94:
        out_sr_arr = out_sr_arr * (0.94 / pk)
    return out_sr_arr.astype(np.float32)


def _make_room_tone(n_samples: int, seed: int = 1337) -> np.ndarray:
    if n_samples <= 0:
        return np.zeros(0, dtype=np.float32)
    rt_rng = np.random.default_rng(seed)
    rt_bed = rt_rng.standard_normal(n_samples).astype(np.float32) * 0.0012
    if n_samples > 8:
        rt_bed = np.convolve(rt_bed, np.ones(5, dtype=np.float32) / 5.0, mode="same").astype(np.float32)
        rt_env = np.sin(np.linspace(0.0, math.pi, n_samples, dtype=np.float32))
        rt_bed *= np.clip(rt_env * 2.5, 0.0, 1.0)
    return rt_bed.astype(np.float32)


def synthesize_primed_continuous(
    scene_paragraphs: list[str],
    scene_beats_meta: list[tuple[int, int, str]],
    out_wav: str,
    voice: str = "Đức Trí",
    ref_audio: str | None = None,
    speed: float = 1.0,
    base_url: str | None = None,
    acting_style: str = "midnight_essay",
    sr: int = 44100,
    pause_scale: float = 0.94,
    max_words: int = 38,
    prime_words: int = 7,
    ff: str | None = None,
    phat_am_map: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Strategy A — Synthesize flowing essay via overlapping primed windows on `vina-tts`.

    Each window `w > 0` prepends the tail words of window `w - 1` so `vina-tts` warms up
    the exact vocal tract / timbre / prosody state before speaking the new body text.
    The priming prefix is then stripped at the exact aligned body onset (snapped to the
    preceding silence valley), stitched with -58 dBFS room-tone gaps, and Active-RMS locked.
    """
    import base64
    import giong_tu_nhien as GTN  # local import avoids cycles

    cleaned_paras: list[str] = []
    para_to_si: list[int] = []
    for raw_idx, p in enumerate(scene_paragraphs or []):
        cp = GTN._clean_text_for_vina(str(p or ""), allow_mood_tags=False)
        cp = GTN._VINA_PAUSE_ONLY_RE.sub(", ", cp)
        cp = re.sub(r"([.!?])\s*,+", r"\1", cp)
        cp = re.sub(r",+\s*([.!?])", r"\1", cp)
        cp = re.sub(r"(\s*,\s*){2,}", ", ", cp)
        cp = re.sub(r"\s{2,}", " ", cp).strip(" ,")
        cp = normalize_rhythm_text(cp, style=acting_style)
        if cp:
            cleaned_paras.append(cp)
            para_to_si.append(raw_idx)
    if not cleaned_paras:
        raise RuntimeError("Nội dung bài luận trống, không thể tổng hợp primed windows.")

    windows = plan_primed_windows(cleaned_paras, max_words=max_words, prime_words=prime_words)
    if not windows:
        raise RuntimeError("Không tạo được cửa sổ primed windows hợp lệ.")

    ff_bin = GTN._ff(ff)
    proc = None
    srv_url = (base_url or "").rstrip("/")
    clone_ids: list[str] = []
    tmp_files: list[str] = []

    try:
        if not srv_url:
            bin_path, ready = GTN.vina_tts_ready()
            if not bin_path or not ready:
                raise RuntimeError(f"vina-tts chưa sẵn sàng (bin={bin_path}, model_dir={GTN.vina_home_dir()}).")
            port = GTN._pick_free_port()
            threads = max(2, min(4, os.cpu_count() or 2))
            srv_url = f"http://127.0.0.1:{port}"
            proc = subprocess.Popen(
                [bin_path, "serve", "--host", "127.0.0.1", "--port", str(port), "--threads", str(threads)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            deadline = time.time() + 25.0
            healthy = False
            while time.time() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f"Tiến trình vina-tts thoát sớm (code={proc.returncode}).")
                try:
                    _, st = GTN._http_json(f"{srv_url}/health", timeout=2.0)
                    if st == 200:
                        healthy = True
                        break
                except Exception:
                    time.sleep(0.15)
            if not healthy:
                raise RuntimeError("Hết thời gian chờ vina-tts serve khởi động (/health).")

        if isinstance(phat_am_map, dict):
            for wk, wv in phat_am_map.items():
                wk_s, wv_s = str(wk or "").strip(), str(wv or "").strip()
                if not wk_s or not wv_s:
                    continue
                try:
                    GTN._http_json(f"{srv_url}/v1/words", method="POST", payload={"word": wk_s, "text": wv_s}, timeout=5.0)
                except Exception:
                    pass

        is_clone = False
        voice_name = str(voice or "").strip() or "Đức Trí"
        ra = str(ref_audio or "").strip()
        if ra and os.path.isfile(ra):
            upload_ra = ra
            if GTN._wav_duration_safe(ra) > 7.85:
                fd_g, tmp_gold = tempfile.mkstemp(prefix="vina_primed_gold_", suffix=".wav")
                os.close(fd_g)
                tmp_files.append(tmp_gold)
                try:
                    GTN.select_golden_clone_window(ra, tmp_gold, ff=ff_bin)
                    upload_ra = tmp_gold
                except Exception:
                    upload_ra = ra
            cid = "studio_clone_" + hashlib.md5(ra.encode("utf-8")).hexdigest()[:10]
            ref_sig: dict[str, Any] = {}
            try:
                ref_sig = GTN.measure_voice_acoustic_signature(upload_ra)
            except Exception:
                ref_sig = {}
            denoise_q = "&denoise=false" if float(ref_sig.get("snr_db") or 0.0) >= 34.0 else ""
            with open(upload_ra, "rb") as fh:
                raw_ref = fh.read()
            q_name = urllib.parse.quote(cid, safe="")
            req = urllib.request.Request(
                f"{srv_url}/v1/voices?name={q_name}{denoise_q}",
                data=raw_ref,
                headers={"Content-Type": "audio/wav"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=45.0) as resp:
                if resp.status >= 400:
                    raise RuntimeError(f"Không đăng ký được giọng clone lên vina-tts (HTTP {resp.status}).")
            voice_name = cid
            clone_ids.append(cid)
            is_clone = True

        voice_seed = 1000 + (int(hashlib.md5(voice_name.encode("utf-8")).hexdigest()[:6], 16) % 50000)
        eff_speed = round(max(0.75, min(1.45, float(speed or 1.0))), 3)
        eff_temp = 0.36 if is_clone else 0.44
        eff_top_k = 10 if is_clone else 12
        eff_top_p = 0.78 if is_clone else 0.82
        eff_rep = 1.16
        eff_pause = round(max(0.35, min(1.5, float(pause_scale or 0.94))), 3)

        by_si_meta: dict[int, list[tuple[int, int, str]]] = {}
        for bt in (scene_beats_meta or []):
            by_si_meta.setdefault(int(bt[0]), []).append(bt)

        target_sr = int(sr or 44100)
        win_chunks: list[np.ndarray] = []
        win_meta: list[dict[str, Any]] = []
        win_sr = target_sr

        for wi, w in enumerate(windows):
            pl = {
                "input": w["full_text"],
                "voice": voice_name,
                "speed": eff_speed,
                "temperature": eff_temp,
                "top_k": eff_top_k,
                "top_p": eff_top_p,
                "repetition_penalty": eff_rep,
                "pause": eff_pause,
                "loudness": -16.0,
                "seed": voice_seed,
                "response_format": "wav",
                "sample_rate": 48000,
            }
            raw_resp, st_code = GTN._http_json(f"{srv_url}/v1/audio/subtitled", method="POST", payload=pl, timeout=180.0)
            if st_code != 200 or not raw_resp:
                raise RuntimeError(f"vina-tts /v1/audio/subtitled lỗi HTTP {st_code} ở window {wi}")
            data = json.loads(raw_resp.decode("utf-8"))
            audio_b64 = data.get("audio") or ""
            if not audio_b64:
                raise RuntimeError(f"vina-tts không trả audio ở window {wi}")
            wav_bytes = base64.b64decode(audio_b64)
            w_pcm, w_sr = GTN._decode_wav_bytes(wav_bytes)
            win_sr = int(w_sr or target_sr)
            segs = list(data.get("segments") or [])

            cut_t = 0.0
            prime_txt = str(w.get("prime_text") or "").strip()
            if wi > 0 and prime_txt and w_pcm.size > int(win_sr * 0.2):
                split_meta = [(0, 0, prime_txt), (1, 0, w["body_text"])]
                split_beats, _ = GTN.align_subtitled_segments_to_beats(segs, split_meta, w_pcm, sr=win_sr)
                if len(split_beats) >= 2:
                    raw_body_t0 = float(split_beats[1]["t0"])
                    prime_t1 = float(split_beats[0]["t1"])
                    # Snap to the silence valley just before body onset (never clip the first consonant)
                    if prime_t1 < raw_body_t0 - 0.02:
                        sn_guess = 0.5 * (prime_t1 + raw_body_t0)
                        rad = max(0.04, min(0.18, 0.5 * (raw_body_t0 - prime_t1)))
                    else:
                        sn_guess = max(0.0, raw_body_t0 - 0.03)
                        rad = 0.10
                    snapped = float(GTN._snap_to_silence_valley(w_pcm, win_sr, sn_guess, radius_s=rad))
                    cut_t = max(0.0, min(raw_body_t0 + 0.02, snapped))
                else:
                    p_syl = max(1.0, float(GTN._estimate_spoken_syllables(prime_txt)))
                    b_syl = max(1.0, float(GTN._estimate_spoken_syllables(w["body_text"])))
                    est_t = (p_syl / (p_syl + b_syl)) * (w_pcm.size / float(win_sr))
                    cut_t = float(GTN._snap_to_silence_valley(w_pcm, win_sr, est_t, radius_s=0.18))
                cut_s = max(0, min(max(0, w_pcm.size - int(win_sr * 0.15)), int(round(cut_t * win_sr))))
                cut_t = cut_s / float(win_sr)
                w_pcm = w_pcm[cut_s:].copy()
                shifted_segs = []
                for sg in segs:
                    try:
                        ns = float(sg.get("start", 0.0)) - cut_t
                        ne = float(sg.get("end", 0.0)) - cut_t
                    except (TypeError, ValueError):
                        continue
                    if ne > 0.02:
                        shifted_segs.append({**sg, "start": max(0.0, ns), "end": max(max(0.0, ns) + 0.02, ne)})
                segs = shifted_segs

            # Softly trim outer silence while measuring exact lead offset so aligned beats stay sample-accurate
            pre_len = w_pcm.size
            if pre_len > int(win_sr * 0.25):
                w_win, w_act = GTN._speech_activity_mask_float(w_pcm, win_sr)
                act_idx = np.flatnonzero(w_act)
                if act_idx.size >= 2:
                    lead_s = max(0, int(act_idx[0]) * w_win - int(round(0.040 * win_sr)))
                    tail_s = min(pre_len, (int(act_idx[-1]) + 1) * w_win + int(round(0.095 * win_sr)))
                    if tail_s - lead_s > int(win_sr * 0.18):
                        w_pcm = w_pcm[lead_s:tail_s].copy()
                        lead_sec = lead_s / float(win_sr)
                        trimmed_segs = []
                        for sg in segs:
                            try:
                                ns = float(sg.get("start", 0.0)) - lead_sec
                                ne = float(sg.get("end", 0.0)) - lead_sec
                            except (TypeError, ValueError):
                                continue
                            if ne > 0.02:
                                trimmed_segs.append({**sg, "start": max(0.0, ns), "end": max(max(0.0, ns) + 0.02, ne)})
                        segs = trimmed_segs
            fade_in = min(int(round(0.016 * win_sr)), w_pcm.size // 6)
            fade_out = min(int(round(0.040 * win_sr)), w_pcm.size // 6)
            if fade_in > 2:
                w_pcm[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)
            if fade_out > 2:
                w_pcm[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)

            win_chunks.append(w_pcm.astype(np.float32))
            win_meta.append({"window": w, "segs": segs, "cut_t": round(cut_t, 3)})

        # Match Active-RMS across all stitched windows
        w_rmss = [float(GTN._active_speech_rms(ch, win_sr)) for ch in win_chunks]
        valid_rms = [rv for rv in w_rmss if rv > 0.008]
        if len(valid_rms) >= 2:
            target_rms = float(np.clip(float(np.median(valid_rms)), 0.10, 0.22))
            norm_chunks = []
            for ch, rv in zip(win_chunks, w_rmss):
                if rv > 0.008:
                    gain = max(0.50, min(1.80, target_rms / rv))
                    sc = ch * gain
                    pk = float(np.max(np.abs(sc))) if sc.size else 0.0
                    if pk > 0.92:
                        sc = sc * (0.92 / pk)
                    norm_chunks.append(sc.astype(np.float32))
                else:
                    norm_chunks.append(ch)
            win_chunks = norm_chunks

        # Concatenate windows with -58 dBFS room-tone gaps & build sample-accurate beats/scene_bounds
        stitched_parts: list[np.ndarray] = []
        beats_timed: list[dict[str, Any]] = []
        scene_bounds: list[dict[str, Any]] = []
        cursor_samples = 0
        gap_samples_list: list[int] = []
        for wi, wm in enumerate(win_meta):
            if wi < len(win_meta) - 1:
                last_p = cleaned_paras[wm["window"]["para_indices"][-1]]
                gap_s = GTN._inter_scene_pause_s(
                    last_p,
                    eff_speed,
                    is_before_closing=(wi == len(win_meta) - 2 and len(win_meta) >= 3),
                )
                gap_samples_list.append(int(round(max(0.08, gap_s) * win_sr)))
            else:
                gap_samples_list.append(0)

        for wi, (w_pcm, wm) in enumerate(zip(win_chunks, win_meta)):
            w_dur = w_pcm.size / float(win_sr)
            cursor_s = cursor_samples / float(win_sr)
            prev_g = (gap_samples_list[wi - 1] / float(win_sr)) if wi > 0 else 0.0
            next_gs = gap_samples_list[wi]
            next_g = next_gs / float(win_sr)

            local_meta: list[tuple[int, int, str]] = []
            for p_idx in wm["window"]["para_indices"]:
                orig_si = para_to_si[p_idx]
                s_metas = by_si_meta.get(orig_si)
                if s_metas:
                    local_meta.extend(s_metas)
                else:
                    local_meta.append((orig_si, 0, cleaned_paras[p_idx]))

            lb, lbounds = GTN.align_subtitled_segments_to_beats(wm["segs"], local_meta, w_pcm, sr=win_sr)
            for b in lb:
                beats_timed.append({
                    "si": int(b["si"]),
                    "t0": round(cursor_s + float(b["t0"]), 3),
                    "t1": round(cursor_s + float(b["t1"]), 3),
                    "clean_text": b["clean_text"],
                })
            for bi_l, sb in enumerate(lbounds):
                st0 = cursor_s + float(sb["t0"])
                st1 = cursor_s + float(sb["t1"])
                if bi_l == 0:
                    st0 = 0.0 if wi == 0 else max(0.0, cursor_s - 0.5 * prev_g)
                if bi_l == len(lbounds) - 1:
                    st1 = cursor_s + w_dur + (0.0 if wi == len(win_chunks) - 1 else 0.5 * next_g)
                scene_bounds.append({"si": int(sb["si"]), "t0": round(st0, 3), "t1": round(max(st0 + 0.15, st1), 3)})

            stitched_parts.append(w_pcm)
            cursor_samples += int(w_pcm.size)
            if next_gs > 0:
                stitched_parts.append(_make_room_tone(next_gs, seed=1337 + wi))
                cursor_samples += next_gs

        for k_b in range(1, len(scene_bounds)):
            scene_bounds[k_b]["t0"] = scene_bounds[k_b - 1]["t1"]
            if scene_bounds[k_b]["t1"] <= scene_bounds[k_b]["t0"]:
                scene_bounds[k_b]["t1"] = round(scene_bounds[k_b]["t0"] + 0.15, 3)

        merged_pcm = np.concatenate(stitched_parts).astype(np.float32) if stitched_parts else np.zeros(0, dtype=np.float32)
        os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
        fd_r, raw_wav = tempfile.mkstemp(prefix="vina_primed_", suffix=".wav")
        os.close(fd_r)
        tmp_files.append(raw_wav)
        GTN._write_pcm16_wav(raw_wav, merged_pcm, win_sr)

        if ff_bin and os.path.isfile(ff_bin) or (ff_bin == "ffmpeg"):
            try:
                GTN.master_voice_wav(
                    raw_wav,
                    out_wav,
                    speed=1.0,
                    gain_db=0.0,
                    ff=ff_bin,
                    sr=target_sr,
                    emotion="neutral",
                    apply_pitch=False,
                    engine_mode="vina",
                    acting_style=acting_style,
                )
                with open(out_wav, "rb") as fh:
                    pcm_arr, out_sr = GTN._decode_wav_bytes(fh.read())
            except Exception:
                pcm_arr = _resample_pcm(merged_pcm, win_sr, target_sr)
                out_sr = target_sr
                GTN._write_pcm16_wav(out_wav, pcm_arr, out_sr)
        else:
            pcm_arr = _resample_pcm(merged_pcm, win_sr, target_sr)
            out_sr = target_sr
            GTN._write_pcm16_wav(out_wav, pcm_arr, out_sr)

        dur_s = pcm_arr.size / float(out_sr) if out_sr > 0 else 0.0
        if scene_bounds:
            scene_bounds[0]["t0"] = 0.0
            scene_bounds[-1]["t1"] = round(max(scene_bounds[-1]["t0"] + 0.2, dur_s), 3)

        return {
            "ok": True,
            "out_wav": out_wav,
            "pcm": pcm_arr.astype(np.float32),
            "sr": int(out_sr),
            "duration": float(dur_s),
            "scene_bounds": scene_bounds,
            "beats": beats_timed,
            "windows": windows,
            "window_cuts": [wm["cut_t"] for wm in win_meta],
            "voice": voice_name,
        }
    finally:
        for cid in clone_ids:
            try:
                q_cid = urllib.parse.quote(cid, safe="")
                GTN._http_json(f"{srv_url}/v1/voices/{q_cid}", method="DELETE", timeout=5.0)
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
        for tf in tmp_files:
            try:
                if os.path.exists(tf):
                    os.remove(tf)
            except OSError:
                pass


# ==============================================================================
# 3. Embedding-Guided Composite Drift Cost (Strategy D)
# ==============================================================================

def composite_candidate_cost(
    cand_emb: np.ndarray,
    centroid_emb: np.ndarray,
    f0_err_st: float = 0.0,
    sps_rel_err: float = 0.0,
) -> float:
    sim = cosine_similarity(cand_emb, centroid_emb)
    return round((1.0 - sim) * 4.0 + abs(float(f0_err_st)) * 0.45 + abs(float(sps_rel_err)) * 1.2, 4)


# ==============================================================================
# 4. Program Consistency Audit (Used by voice_bench.py + all studio info.json)
# ==============================================================================

def audit_program_consistency(
    clips_by_speaker: dict[str, list[Any]],
    texts_by_speaker: dict[str, list[str]] | None = None,
    sr: int = 44100,
    style: str = "natural",
    ref_embeddings: dict[str, np.ndarray] | None = None,
) -> dict[str, Any]:
    """Compute objective cross-scene voice consistency metrics across all speakers."""
    import giong_tu_nhien as GTN  # local import avoids cycles

    rhythm = load_rhythm_profile(style)
    min_sim_thr = float(rhythm.get("min_sim_threshold", 0.85))
    max_f0_thr = float(rhythm.get("max_f0_spread_st", 0.80))
    max_cv_thr = float(rhythm.get("max_sps_cv_pct", 10.0))
    max_rms_thr = float(rhythm.get("max_rms_spread_db", 0.80))

    per_speaker: dict[str, Any] = {}
    all_min_sims: list[float] = []
    all_mean_sims: list[float] = []
    all_f0_spreads: list[float] = []
    all_sps_cvs: list[float] = []
    all_rms_spreads: list[float] = []

    for spk, clips in (clips_by_speaker or {}).items():
        if not clips:
            continue
        texts = (texts_by_speaker or {}).get(spk, [])
        embs: list[np.ndarray] = []
        f0s: list[float] = []
        rmss: list[float] = []
        spss: list[float] = []

        for idx, clip in enumerate(clips):
            arr, csr = _read_mono_float(clip, sr)
            if arr.size < max(320, csr // 12):
                continue
            embs.append(extract_speaker_embedding(arr, csr))
            sig = GTN.measure_voice_acoustic_signature(arr, sr=csr)
            f0 = float(sig.get("f0_hz") or 0.0)
            if 65.0 <= f0 <= 360.0:
                f0s.append(f0)
            rv = float(GTN._active_speech_rms(arr, csr))
            if rv > 0.005:
                rmss.append(rv)
            if idx < len(texts):
                clean_t = _TAG_RX.sub("", str(texts[idx] or "")).strip()
                syl = float(GTN._estimate_spoken_syllables(clean_t))
                act_s = float(GTN._measure_active_speech_sec(arr, csr))
                if syl >= 3.0 and act_s >= 0.25:
                    spss.append(syl / act_s)

        ref_e = (ref_embeddings or {}).get(spk)
        centroid = compute_centroid_embedding(embs, ref_embedding=ref_e)
        sims = [cosine_similarity(e, centroid) for e in embs] if embs else []
        min_sim = float(min(sims)) if sims else 1.0
        mean_sim = float(np.mean(sims)) if sims else 1.0

        f0_spread_st = float(12.0 * math.log2(max(f0s) / min(f0s))) if len(f0s) >= 2 else 0.0
        f0_iqr_st = (
            float(12.0 * math.log2(float(np.percentile(f0s, 75)) / float(np.percentile(f0s, 25))))
            if len(f0s) >= 3
            else f0_spread_st
        )
        rms_spread_db = float(20.0 * math.log10(max(rmss) / min(rmss))) if len(rmss) >= 2 else 0.0
        sps_cv_pct = float((np.std(spss) / max(np.mean(spss), 1e-6)) * 100.0) if len(spss) >= 2 else 0.0
        outliers = [i for i, sv in enumerate(sims) if sv < min_sim_thr]

        per_speaker[spk] = {
            "clips": len(embs),
            "min_similarity": round(min_sim, 4),
            "mean_similarity": round(mean_sim, 4),
            "f0_spread_st": round(f0_spread_st, 2),
            "f0_iqr_st": round(f0_iqr_st, 2),
            "sps_cv_pct": round(sps_cv_pct, 2),
            "rms_spread_db": round(rms_spread_db, 2),
            "outliers": outliers,
        }
        all_min_sims.append(min_sim)
        all_mean_sims.append(mean_sim)
        all_f0_spreads.append(f0_spread_st)
        all_sps_cvs.append(sps_cv_pct)
        all_rms_spreads.append(rms_spread_db)

    if not per_speaker:
        return {
            "backend": embedding_backend_name(),
            "score": 100,
            "passed": True,
            "min_similarity": 1.0,
            "mean_similarity": 1.0,
            "f0_spread_st": 0.0,
            "sps_cv_pct": 0.0,
            "rms_spread_db": 0.0,
            "speakers": {},
        }

    g_min_sim = float(min(all_min_sims))
    g_mean_sim = float(np.mean(all_mean_sims))
    g_f0 = float(max(all_f0_spreads))
    g_cv = float(max(all_sps_cvs))
    g_rms = float(max(all_rms_spreads))

    # Weighted 0–100 consistency score calibrated to natural 6-tone Vietnamese speech on ECAPA-TDNN
    sim_pen = max(0.0, (0.94 - g_min_sim) / 0.22) * 55.0
    f0_pen = max(0.0, (g_f0 - 1.20) / 3.0) * 15.0
    rms_pen = max(0.0, (g_rms - 0.25) / 2.8) * 15.0
    cv_pen = max(0.0, (g_cv - 4.0) / 18.0) * 15.0
    score = int(round(max(0.0, min(100.0, 100.0 - sim_pen - f0_pen - rms_pen - cv_pen))))

    passed = (
        g_min_sim >= min_sim_thr
        and g_f0 <= max_f0_thr
        and g_cv <= max_cv_thr
        and g_rms <= max_rms_thr
    )
    return {
        "backend": embedding_backend_name(),
        "score": score,
        "passed": passed,
        "min_similarity": round(g_min_sim, 4),
        "mean_similarity": round(g_mean_sim, 4),
        "f0_spread_st": round(g_f0, 2),
        "sps_cv_pct": round(g_cv, 2),
        "rms_spread_db": round(g_rms, 2),
        "thresholds": {
            "min_similarity": min_sim_thr,
            "max_f0_spread_st": max_f0_thr,
            "max_sps_cv_pct": max_cv_thr,
            "max_rms_spread_db": max_rms_thr,
        },
        "speakers": per_speaker,
    }


def synthesize_program(
    lines: list[dict[str, Any]],
    synth_fn: Callable[[list[dict[str, Any]], bool], list[Any]],
    style: str = "storyteller_pro",
    sr: int = 44100,
    strict_lock: bool = True,
) -> dict[str, Any]:
    """Unified wrapper: normalize rhythm -> synthesize -> audit consistency QA."""
    norm_lines = []
    for ln in lines:
        item = dict(ln)
        raw = str(item.get("loi") or item.get("text") or "")
        cleaned = normalize_rhythm_text(raw, style=style)
        if "loi" in item:
            item["loi"] = cleaned
        else:
            item["text"] = cleaned
        norm_lines.append(item)

    unique_spk = {str(ln.get("ai") or ln.get("speaker") or "ke").strip().lower() for ln in norm_lines}
    use_lock = bool(strict_lock) and len(unique_spk) <= 1
    clips = synth_fn(norm_lines, use_lock)

    by_spk_clips: dict[str, list[Any]] = {}
    by_spk_texts: dict[str, list[str]] = {}
    for ln, clp in zip(norm_lines, clips):
        sk = str(ln.get("ai") or ln.get("speaker") or "ke").strip().lower()
        by_spk_clips.setdefault(sk, []).append(clp)
        by_spk_texts.setdefault(sk, []).append(str(ln.get("loi") or ln.get("text") or ""))

    qa = audit_program_consistency(by_spk_clips, by_spk_texts, sr=sr, style=style)
    qa["strict_lock"] = bool(strict_lock)
    qa["single_speaker_locked"] = use_lock
    return {"clips": clips, "lines": norm_lines, "voice_qa": qa}
