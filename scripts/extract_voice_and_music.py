# -*- coding: utf-8 -*-
"""Tách giọng đọc mẫu sạch (Voice Clone WAV) & nhạc nền không lời (Instrumental M4A)
từ bất kỳ file video/audio nào bằng Meta HTDemucs (`htdemucs`) trên PyTorch (không cần torchaudio).

Tự động:
1) Giải mã stereo 44.1kHz bằng FFmpeg (tự dùng imageio_ffmpeg nếu máy chưa có ffmpeg trên PATH).
2) Tách 4 stem (`drums`, `bass`, `other`, `vocals`) qua HTDemucs (hoặc fallback Mid/Side + HPSS nếu offline).
3) Cắt đoạn giọng sạch 14 giây giàu năng lượng thoại nhất -> mono 24kHz PCM16 WAV (kèm khử nhiễu & loudnorm).
4) Gộp `drums + bass + other` -> nhạc nền không lời AAC 128k M4A (fade đầu/cuối + loudnorm -18 LUFS).
5) Đăng ký bài nhạc mới vào `engine/assets/nhac/_danh_sach.json`.

Ví dụ:
  python scripts/extract_voice_and_music.py --input snaptik.vn_7725110613055229192.mp4 \
    --voice-out engine/assets/giong/triet_ly_dem_khuya.wav \
    --music-out engine/assets/nhac/triet_ly_dem_khuya.m4a
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NHAC_LIST_JSON = ROOT / 'engine' / 'assets' / 'nhac' / '_danh_sach.json'


def find_ffmpeg() -> str:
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


def _decode_stereo_f32(input_path: str, sr: int = 44100) -> np.ndarray:
    ff = find_ffmpeg()
    with tempfile.TemporaryDirectory() as td:
        wav_p = os.path.join(td, 'in_st.wav')
        subprocess.run(
            [ff, '-v', 'error', '-y', '-i', input_path, '-vn', '-ac', '2', '-ar', str(sr), '-sample_fmt', 's16', wav_p],
            check=True,
        )
        with wave.open(wav_p, 'rb') as wf:
            raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
    return arr.T.copy()  # (2, N)


def _write_stereo_wav(path: str, audio_2n: np.ndarray, sr: int = 44100) -> None:
    arr = np.clip(audio_2n.T, -1.0, 1.0)
    pcm16 = (arr * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def separate_with_htdemucs(stereo_2n: np.ndarray, sr: int = 44100) -> Tuple[np.ndarray, np.ndarray, str]:
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    print('Đang nạp mô hình Meta HTDemucs để tách sạch giọng & nhạc nền...', flush=True)
    model = get_model('htdemucs')
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model.to(device)
    model.eval()

    wav = torch.from_numpy(stereo_2n).float().unsqueeze(0)  # (1, 2, N)
    # Chuẩn hóa nhẹ tránh tràn biên độ
    ref = wav.mean(0)
    wav_norm = (wav - ref.mean()) / (ref.std() + 1e-8)
    with torch.no_grad():
        sources = apply_model(model, wav_norm, device=device, shifts=1, split=True, overlap=0.25, progress=False)[0]
    sources = sources * (ref.std() + 1e-8) + ref.mean()

    src_names = list(model.sources)
    v_idx = src_names.index('vocals')
    vocals = sources[v_idx].cpu().numpy()
    no_vocals = np.zeros_like(vocals)
    for i, name in enumerate(src_names):
        if i != v_idx:
            no_vocals += sources[i].cpu().numpy()
    return vocals, no_vocals, 'htdemucs'


def separate_fallback_midside(stereo_2n: np.ndarray, sr: int = 44100) -> Tuple[np.ndarray, np.ndarray, str]:
    """Fallback cục bộ nếu không tải được HTDemucs: tách Mid-channel vocal band và Side+low/high instrumental."""
    from scipy.signal import butter, sosfiltfilt

    L, R = stereo_2n[0], stereo_2n[1]
    mid = 0.5 * (L + R)
    side = 0.5 * (L - R)
    sos_voc = butter(4, [130.0 / (sr * 0.5), 5200.0 / (sr * 0.5)], btype='band', output='sos')
    mid_voc = sosfiltfilt(sos_voc, mid).astype(np.float32)
    vocals = np.stack([mid_voc, mid_voc], axis=0)
    # Trừ phần mid dải thoại nhẹ khỏi tín hiệu gốc giữ lại bass, treble và stereo pad
    inst_L = (L - mid_voc * 0.85) + side * 0.35
    inst_R = (R - mid_voc * 0.85) - side * 0.35
    no_vocals = np.stack([inst_L, inst_R], axis=0).astype(np.float32)
    return vocals, no_vocals, 'midside_band_fallback'


def _pick_best_vocal_window(vocals_mono: np.ndarray, no_vocals_mono: np.ndarray, sr: int = 44100, clip_s: float = 14.0) -> Tuple[float, float]:
    win = int(clip_s * sr)
    if vocals_mono.size <= win:
        return 0.0, vocals_mono.size / float(sr)
    step = sr // 2
    best_score = -1e9
    best_start = 0
    for pos in range(0, vocals_mono.size - win + 1, step):
        v = vocals_mono[pos : pos + win]
        bg = no_vocals_mono[pos : pos + win]
        v_rms = float(np.sqrt(np.mean(v * v) + 1e-12))
        bg_rms = float(np.sqrt(np.mean(bg * bg) + 1e-12))
        # Đo mật độ thoại theo khung 40ms
        frm = max(1, int(0.04 * sr))
        n_f = v.size // frm
        f_rms = np.sqrt(np.mean(v[: n_f * frm].reshape(n_f, frm) ** 2, axis=1) + 1e-12)
        active = float(np.mean(f_rms > max(0.01, v_rms * 0.25)))
        snr_db = 20.0 * np.log10((v_rms + 1e-6) / (bg_rms + 1e-6))
        pk = float(np.max(np.abs(v)))
        score = active * 2.5 + np.clip(snr_db, -10.0, 30.0) * 0.12 - max(0.0, pk - 0.96) * 4.0
        if score > best_score:
            best_score = score
            best_start = pos
    return best_start / float(sr), clip_s


def main() -> int:
    ap = argparse.ArgumentParser(description='Tách giọng mẫu sạch & nhạc nền không lời từ video/audio')
    ap.add_argument('--input', required=True)
    ap.add_argument('--voice-out', required=True)
    ap.add_argument('--music-out', required=True)
    ap.add_argument('--music-key', default='triet_ly_dem_khuya')
    ap.add_argument('--music-title', default='Triết Lý Đêm Khuya (Nhạc nền chuyên dụng)')
    ap.add_argument('--music-desc', default='Piano & pad trầm lắng tách sạch chuẩn luận điểm đêm khuya.')
    ap.add_argument('--clip-sec', type=float, default=14.0)
    ap.add_argument('--no-demucs', action='store_true')
    args = ap.parse_args()

    inp = Path(args.input)
    if not inp.is_file():
        print(f'[LỖI] Không tìm thấy file: {inp}', file=sys.stderr)
        return 1

    sr = 44100
    stereo = _decode_stereo_f32(str(inp), sr=sr)
    dur_s = stereo.shape[1] / float(sr)
    print(f'Đã giải mã {inp.name}: {dur_s:.2f}s (stereo {sr}Hz)', flush=True)

    method = ''
    if not args.no_demucs:
        try:
            vocals, no_vocals, method = separate_with_htdemucs(stereo, sr=sr)
        except Exception as exc:
            print(f'[LƯU Ý] Không chạy được HTDemucs ({exc}), chuyển sang fallback Mid/Side.', flush=True)
            vocals, no_vocals, method = separate_fallback_midside(stereo, sr=sr)
    else:
        vocals, no_vocals, method = separate_fallback_midside(stereo, sr=sr)

    v_mono = vocals.mean(axis=0)
    bg_mono = no_vocals.mean(axis=0)
    start_s, clip_len = _pick_best_vocal_window(v_mono, bg_mono, sr=sr, clip_s=float(args.clip_sec))
    v_rms = float(np.sqrt(np.mean(v_mono * v_mono) + 1e-12))
    bg_rms = float(np.sqrt(np.mean(bg_mono * bg_mono) + 1e-12))
    print(f'Phương pháp tách: {method} | v_rms={v_rms:.4f} | bg_rms={bg_rms:.4f} | cửa sổ giọng: {start_s:.2f}s -> {start_s + clip_len:.2f}s', flush=True)

    ff = find_ffmpeg()
    voice_out = Path(args.voice_out)
    music_out = Path(args.music_out)
    voice_out.parent.mkdir(parents=True, exist_ok=True)
    music_out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        voc_raw = os.path.join(td, 'vocals.wav')
        bg_raw = os.path.join(td, 'no_vocals.wav')
        _write_stereo_wav(voc_raw, vocals, sr=sr)
        _write_stereo_wav(bg_raw, no_vocals, sr=sr)

        # Voice Clone WAV sạch (mono 24kHz PCM16, cắt đoạn 14s sạch nhất, khử nhiễu nhẹ & loudnorm -16 LUFS)
        subprocess.run([
            ff, '-v', 'error', '-y',
            '-ss', f'{start_s:.2f}', '-t', f'{clip_len:.2f}',
            '-i', voc_raw,
            '-ac', '1', '-ar', '24000', '-sample_fmt', 's16',
            '-af', 'highpass=f=70,afftdn=nf=-26,loudnorm=I=-16:TP=-1.5:LRA=10',
            str(voice_out),
        ], check=True)

        # Instrumental M4A không lời (AAC 128k stereo, fade mượt đầu/cuối & loudnorm -18 LUFS)
        fade_out_st = max(1.0, dur_s - 1.0)
        subprocess.run([
            ff, '-v', 'error', '-y',
            '-i', bg_raw,
            '-ac', '2', '-ar', str(sr),
            '-af', f'highpass=f=35,lowpass=f=15000,afade=t=in:st=0:d=0.6,afade=t=out:st={fade_out_st:.2f}:d=1.0,loudnorm=I=-18:TP=-1.5:LRA=11',
            '-c:a', 'aac', '-b:a', '128k',
            str(music_out),
        ], check=True)

    # Cập nhật engine/assets/nhac/_danh_sach.json
    if NHAC_LIST_JSON.is_file():
        meta = json.loads(NHAC_LIST_JSON.read_text(encoding='utf-8'))
    else:
        meta = {}
    meta[args.music_key] = {
        'ten': args.music_title,
        'mo_ta': args.music_desc,
        'giay': round(dur_s, 1),
        'tu_soan': False,
    }
    NHAC_LIST_JSON.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    print(f'[OK] Giọng mẫu: {voice_out} ({voice_out.stat().st_size:,} bytes)')
    print(f'[OK] Nhạc nền:  {music_out} ({music_out.stat().st_size:,} bytes)')
    print(f'[OK] Đã cập nhật {NHAC_LIST_JSON} -> key "{args.music_key}"')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
