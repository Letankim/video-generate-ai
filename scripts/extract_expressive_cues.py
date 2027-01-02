# -*- coding: utf-8 -*-
"""Extract clean human paralinguistic WAV cues & reference voice from sound_train_cam_xuc.mp3.

Outputs:
  engine/assets/cues/{scream,sneeze,chuckle,sigh,laugh,sob,gasp,breath,throat_clear}_{m,f}.wav
  engine/assets/giong/cam_xuc_tu_nhien.wav  (24kHz mono normalized reference clip)
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC_MP3 = ROOT / "sound_train_cam_xuc.mp3"
CUES_DIR = ROOT / "engine" / "assets" / "cues"
GIONG_DIR = ROOT / "engine" / "assets" / "giong"


def _find_ffmpeg() -> str:
    env_ff = os.environ.get("FFMPEG")
    if env_ff and Path(env_ff).is_file():
        return env_ff
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return exe
    except Exception:
        pass
    # Known local fallback inside workspace
    cand = (
        ROOT.parent
        / "muse-studio-macos"
        / ".venv"
        / "Lib"
        / "site-packages"
        / "imageio_ffmpeg"
        / "binaries"
        / "ffmpeg-win-x86_64-v9.0.2.exe"
    )
    if cand.is_file():
        return str(cand)
    raise FileNotFoundError("Không tìm thấy FFmpeg để cắt WAV cảm xúc.")


def _run_ff(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"FFmpeg lỗi ({proc.returncode}): {' '.join(cmd[:6])} | {proc.stderr.decode('utf-8', 'ignore')[-400:]}"
        )


def _read_wav_mono(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width {sw}")
    if nch > 1:
        data = data.reshape(-1, nch).mean(axis=1)
    return data, sr


def _write_wav_mono(path: Path, data: np.ndarray, sr: int) -> None:
    clipped = np.clip(data, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _trim_and_polish(
    wav: np.ndarray,
    sr: int,
    *,
    target_rms: float = 0.14,
    max_peak: float = 0.85,
    fade_ms: float = 15.0,
    thresh_ratio: float = 0.04,
) -> np.ndarray:
    if wav.size == 0:
        return wav
    wav = wav - float(np.mean(wav))
    abs_w = np.abs(wav)
    pk = float(np.max(abs_w))
    if pk < 1e-5:
        return wav
    # Smooth envelope with 10ms window to find active vocal bounds
    win = max(16, int(sr * 0.010))
    env = np.convolve(abs_w, np.ones(win, dtype=np.float32) / win, mode="same")
    active = np.where(env >= pk * thresh_ratio)[0]
    if active.size > 0:
        pad = int(sr * 0.025)
        i0 = max(0, int(active[0]) - pad)
        i1 = min(wav.size, int(active[-1]) + pad)
        if i1 - i0 >= int(sr * 0.08):
            wav = wav[i0:i1]
    rms = float(np.sqrt(np.mean(wav * wav) + 1e-12))
    if rms > 1e-5:
        wav = wav * (target_rms / rms)
    pk2 = float(np.max(np.abs(wav)))
    if pk2 > max_peak:
        wav = wav * (max_peak / pk2)
    f = min(wav.size // 4, max(4, int(sr * (fade_ms / 1000.0))))
    if f > 1:
        ramp = np.sin(np.linspace(0.0, math.pi * 0.5, f, dtype=np.float32))
        wav = wav.copy()
        wav[:f] *= ramp
        wav[-f:] *= ramp[::-1]
    return wav.astype(np.float32)


def main() -> int:
    if not SRC_MP3.is_file():
        print(f"ERROR: Missing source audio {SRC_MP3}", file=sys.stderr)
        return 1
    ff = _find_ffmpeg()
    print(f"FFMPEG={ff}")
    CUES_DIR.mkdir(parents=True, exist_ok=True)
    GIONG_DIR.mkdir(parents=True, exist_ok=True)

    # (cue_name, start_s, dur_s, target_rms, thresh_ratio)
    cue_specs = [
        ("scream", 0.00, 1.35, 0.16, 0.03),
        ("sneeze", 3.15, 1.00, 0.15, 0.03),
        ("chuckle", 7.30, 1.45, 0.13, 0.035),
        ("sigh", 12.60, 1.25, 0.12, 0.025),
        ("laugh", 15.10, 1.85, 0.15, 0.035),
        ("sob", 35.95, 1.85, 0.13, 0.02),
        ("gasp", 22.90, 0.70, 0.13, 0.03),
        ("breath", 12.50, 0.35, 0.06, 0.02),
        ("throat_clear", 69.90, 0.70, 0.11, 0.03),
    ]

    sr = 44100
    for name, start_s, dur_s, t_rms, th in cue_specs:
        raw_m = CUES_DIR / f"_{name}_raw.wav"
        out_m = CUES_DIR / f"{name}_m.wav"
        out_f = CUES_DIR / f"{name}_f.wav"
        _run_ff([
            ff, "-y", "-v", "error",
            "-ss", f"{start_s:.3f}", "-t", f"{dur_s:.3f}",
            "-i", str(SRC_MP3),
            "-af", "highpass=f=75,lowpass=f=12000",
            "-ac", "1", "-ar", str(sr),
            str(raw_m),
        ])
        arr, got_sr = _read_wav_mono(raw_m)
        raw_m.unlink(missing_ok=True)
        # Keep gasp concise & sharp
        if name == "gasp" and arr.size > int(got_sr * 0.42):
            arr = arr[: int(got_sr * 0.42)]
        polished_m = _trim_and_polish(arr, got_sr, target_rms=t_rms, max_peak=0.85, fade_ms=15.0, thresh_ratio=th)
        _write_wav_mono(out_m, polished_m, got_sr)

        # Female-pitched companion (gentle +24% formant/pitch shift without chipmunk distortion)
        raw_f = CUES_DIR / f"_{name}_f_raw.wav"
        _run_ff([
            ff, "-y", "-v", "error",
            "-i", str(out_m),
            "-af", f"asetrate={int(got_sr * 1.24)},aresample={got_sr},atempo=0.8065,highpass=f=95",
            "-ac", "1", "-ar", str(got_sr),
            str(raw_f),
        ])
        arr_f, _ = _read_wav_mono(raw_f)
        raw_f.unlink(missing_ok=True)
        polished_f = _trim_and_polish(arr_f, got_sr, target_rms=t_rms, max_peak=0.85, fade_ms=15.0, thresh_ratio=0.025)
        _write_wav_mono(out_f, polished_f, got_sr)

        rms_m = float(np.sqrt(np.mean(polished_m * polished_m) + 1e-12))
        rms_f = float(np.sqrt(np.mean(polished_f * polished_f) + 1e-12))
        print(f"CUE {name:13s} | M: {polished_m.size/got_sr:.2f}s rms={rms_m:.4f} | F: {polished_f.size/got_sr:.2f}s rms={rms_f:.4f}")

    # Extract clean 11.6s reference narrator clip (24kHz mono, normalized)
    ref_1 = GIONG_DIR / "_ref1.wav"
    ref_2 = GIONG_DIR / "_ref2.wav"
    ref_out = GIONG_DIR / "cam_xuc_tu_nhien.wav"
    _run_ff([ff, "-y", "-v", "error", "-ss", "17.20", "-t", "5.30", "-i", str(SRC_MP3), "-ac", "1", "-ar", "24000", str(ref_1)])
    _run_ff([ff, "-y", "-v", "error", "-ss", "38.20", "-t", "6.30", "-i", str(SRC_MP3), "-ac", "1", "-ar", "24000", str(ref_2)])
    a1, r_sr = _read_wav_mono(ref_1)
    a2, _ = _read_wav_mono(ref_2)
    ref_1.unlink(missing_ok=True)
    ref_2.unlink(missing_ok=True)
    gap = np.zeros(int(r_sr * 0.22), dtype=np.float32)
    ref_all = np.concatenate([
        _trim_and_polish(a1, r_sr, target_rms=0.14, max_peak=0.85, fade_ms=20.0),
        gap,
        _trim_and_polish(a2, r_sr, target_rms=0.14, max_peak=0.85, fade_ms=20.0),
    ])
    _write_wav_mono(ref_out, ref_all, r_sr)
    ref_rms = float(np.sqrt(np.mean(ref_all * ref_all) + 1e-12))
    print(f"REF cam_xuc_tu_nhien.wav | {ref_all.size/r_sr:.2f}s sr={r_sr} rms={ref_rms:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
