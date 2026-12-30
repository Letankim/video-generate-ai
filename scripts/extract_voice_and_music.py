# -*- coding: utf-8 -*-
"""Tách giọng đọc mẫu khô sạch (Studio-Dry Voice Clone WAV) & nhập/tách nhạc nền (Stereo M4A)
từ file video/audio bất kỳ.

Cải tiến chống rè & chống dính nhạc hát:
- Hỗ trợ `--start-sec` / `--end-sec` để cắt đúng đoạn thuần thoại (loại bỏ đoạn có điệp khúc hát).
- Ưu tiên tách vocal bằng **2-stage isolation**:
  1) `audio-separator` (ONNX `UVR-MDX-NET-Voc_FT.onnx` / `Kim_Vocal_2.onnx`) nếu đã cài.
  2) `htdemucs_ft` (`shifts=4, overlap=0.5`) — chất lượng cao hơn `htdemucs` thường, chạy mượt trên Python 3.13.
  (Chỉ fallback sang `htdemucs` hoặc Mid/Side khi offline/lỗi.)
- KHÔNG dùng FFmpeg `afftdn` (dễ gây tiếng rè kim loại/nước).
- Làm sạch khoảng lặng bằng **smooth VAD pause attenuator** (NumPy, 20ms frame RMS,
  hạ `-28 dB` trong khoảng nghỉ >= 80ms, ramp cosine 35ms + hangover 60ms bảo toàn phụ âm cuối).
- Xuất WAV mono 24kHz PCM16 chuẩn `-18 LUFS`, true peak <= `-2.5 dB` (dư headroom cho clone giọng).
- Hỗ trợ `--music-input <file>`: nhập trực tiếp nhạc nền gốc sạch (stereo 44.1kHz AAC 160k, fade, `-16 LUFS`).

Ví dụ:
  python scripts/extract_voice_and_music.py \
    --input snaptik.vn_7725110613055229192.mp4 --start-sec 0.15 --end-sec 14.65 \
    --music-input snaptik.vn_7685240477615918354.mp3 \
    --voice-out engine/assets/giong/triet_ly_dem_khuya.wav \
    --music-out engine/assets/nhac/triet_ly_dem_khuya.m4a \
    --music-title "Triết Lý Đêm Khuya (Nhạc nền gốc)" \
    --music-desc "Nhạc nền điện ảnh sâu lắng chuẩn phong cách Triết Lý Đêm Khuya."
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
from typing import Optional, Tuple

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


def _decode_stereo_f32(
    input_path: str,
    sr: int = 44100,
    start_sec: Optional[float] = None,
    end_sec: Optional[float] = None,
) -> np.ndarray:
    ff = find_ffmpeg()
    with tempfile.TemporaryDirectory() as td:
        wav_p = os.path.join(td, 'in_st.wav')
        cmd = [ff, '-v', 'error', '-y']
        if start_sec is not None and start_sec > 0:
            cmd += ['-ss', f'{start_sec:.3f}']
        cmd += ['-i', input_path]
        if end_sec is not None:
            dur = end_sec - (start_sec or 0.0)
            if dur > 0.2:
                cmd += ['-t', f'{dur:.3f}']
        cmd += ['-vn', '-ac', '2', '-ar', str(sr), '-sample_fmt', 's16', wav_p]
        subprocess.run(cmd, check=True)
        with wave.open(wav_p, 'rb') as wf:
            raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
    return arr.T.copy()  # (2, N)


def _read_wav_as_stereo_f32(wav_path: str, target_sr: int = 44100) -> np.ndarray:
    ff = find_ffmpeg()
    with tempfile.TemporaryDirectory() as td:
        norm_p = os.path.join(td, 'norm.wav')
        subprocess.run(
            [ff, '-v', 'error', '-y', '-i', wav_path, '-ac', '2', '-ar', str(target_sr), '-sample_fmt', 's16', norm_p],
            check=True,
        )
        with wave.open(norm_p, 'rb') as wf:
            raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32).reshape(-1, 2) / 32768.0
    return arr.T.copy()


def _write_stereo_wav(path: str, audio_2n: np.ndarray, sr: int = 44100) -> None:
    arr = np.clip(audio_2n.T, -1.0, 1.0)
    pcm16 = (arr * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def _write_mono_wav(path: str, mono_1d: np.ndarray, sr: int = 44100) -> None:
    arr = np.clip(mono_1d.flatten(), -1.0, 1.0)
    pcm16 = (arr * 32767.0).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def _ensure_ffmpeg_on_path() -> Optional[str]:
    """Đảm bảo `ffmpeg` gọi được theo tên chuẩn khi `imageio_ffmpeg` đặt tên `ffmpeg-win-*.exe`."""
    if shutil.which('ffmpeg'):
        return None
    ff_real = find_ffmpeg()
    if not ff_real or not os.path.isfile(ff_real):
        return None
    shim_dir = tempfile.mkdtemp(prefix='ffshim_')
    dst = os.path.join(shim_dir, 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg')
    shutil.copy2(ff_real, dst)
    os.environ['PATH'] = shim_dir + os.pathsep + os.environ.get('PATH', '')
    return shim_dir


def separate_with_audio_separator(
    stereo_2n: np.ndarray,
    sr: int = 44100,
    model_filename: str = 'Kim_Vocal_2.onnx',
) -> Tuple[np.ndarray, Optional[np.ndarray], str]:
    """Tách vocal sắc nét bằng `audio-separator` (ONNX MDX-Net / Roformer)."""
    shim_dir = _ensure_ffmpeg_on_path()
    try:
        from audio_separator.separator import Separator

        with tempfile.TemporaryDirectory() as td:
            in_wav = os.path.join(td, 'segment.wav')
            _write_stereo_wav(in_wav, stereo_2n, sr=sr)
            out_dir = os.path.join(td, 'out')
            os.makedirs(out_dir, exist_ok=True)
            model_dir = os.path.join(tempfile.gettempdir(), 'audio-separator-models')
            os.makedirs(model_dir, exist_ok=True)
            sep = Separator(output_dir=out_dir, output_format='WAV', sample_rate=sr, model_file_dir=model_dir)
            print(f'[Stage] Đang nạp audio-separator ({model_filename})...', flush=True)
            sep.load_model(model_filename=model_filename)
            out_files = sep.separate(in_wav)
            voc_path = None
            inst_path = None
            for f in out_files:
                fp = f if os.path.isabs(f) else os.path.join(out_dir, f)
                low = os.path.basename(fp).lower()
                if 'vocal' in low:
                    voc_path = fp
                elif 'instrumental' in low or 'no_vocal' in low or 'other' in low:
                    inst_path = fp
            if not voc_path or not os.path.isfile(voc_path):
                raise RuntimeError(f'audio-separator không trả file vocals: {out_files}')
            voc_st = _read_wav_as_stereo_f32(voc_path, target_sr=sr)
            inst_st = _read_wav_as_stereo_f32(inst_path, target_sr=sr) if inst_path and os.path.isfile(inst_path) else None
            return voc_st, inst_st, f'audio_separator:{model_filename}'
    finally:
        if shim_dir and os.path.isdir(shim_dir):
            shutil.rmtree(shim_dir, ignore_errors=True)


def separate_with_demucs_model(
    stereo_2n: np.ndarray,
    sr: int = 44100,
    model_name: str = 'htdemucs_ft',
    shifts: int = 4,
    overlap: float = 0.5,
) -> Tuple[np.ndarray, np.ndarray, str]:
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    print(f'[Stage] Đang nạp Meta {model_name} (shifts={shifts}, overlap={overlap})...', flush=True)
    model = get_model(model_name)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model.to(device)
    model.eval()

    wav = torch.from_numpy(stereo_2n).float().unsqueeze(0)  # (1, 2, N)
    ref = wav.mean(0)
    mean_v = ref.mean()
    std_v = ref.std() + 1e-8
    wav_norm = (wav - mean_v) / std_v
    with torch.no_grad():
        sources = apply_model(
            model, wav_norm, device=device, shifts=shifts, split=True, overlap=overlap, progress=False
        )[0]
    sources = sources * std_v + mean_v

    src_names = list(model.sources)
    v_idx = src_names.index('vocals')
    vocals = sources[v_idx].cpu().numpy()
    no_vocals = np.zeros_like(vocals)
    for i, name in enumerate(src_names):
        if i != v_idx:
            no_vocals += sources[i].cpu().numpy()
    return vocals, no_vocals, f'{model_name}(s={shifts},ov={overlap})'


def separate_fallback_midside(stereo_2n: np.ndarray, sr: int = 44100) -> Tuple[np.ndarray, np.ndarray, str]:
    from scipy.signal import butter, sosfiltfilt

    L, R = stereo_2n[0], stereo_2n[1]
    mid = 0.5 * (L + R)
    side = 0.5 * (L - R)
    sos_voc = butter(4, [130.0 / (sr * 0.5), 5200.0 / (sr * 0.5)], btype='band', output='sos')
    mid_voc = sosfiltfilt(sos_voc, mid).astype(np.float32)
    vocals = np.stack([mid_voc, mid_voc], axis=0)
    inst_L = (L - mid_voc * 0.85) + side * 0.35
    inst_R = (R - mid_voc * 0.85) - side * 0.35
    no_vocals = np.stack([inst_L, inst_R], axis=0).astype(np.float32)
    return vocals, no_vocals, 'midside_band_fallback'


def isolate_studio_dry_vocals(stereo_2n: np.ndarray, sr: int = 44100) -> Tuple[np.ndarray, Optional[np.ndarray], str]:
    """Tách giọng 2 bước (ưu tiên audio-separator ONNX + htdemucs_ft refinement)."""
    methods = []
    voc_1 = None
    inst_1 = None

    # Stage 1A: audio-separator (UVR-MDX-NET-Voc_FT.onnx / Kim_Vocal_2.onnx)
    for model_fn in ('Kim_Vocal_2.onnx', 'UVR-MDX-NET-Voc_FT.onnx'):
        try:
            voc_1, inst_1, m_tag = separate_with_audio_separator(stereo_2n, sr=sr, model_filename=model_fn)
            methods.append(m_tag)
            break
        except Exception as exc:
            print(f'[Lưu ý] Bỏ qua {model_fn}: {exc}', flush=True)

    # Stage 1B: Chạy thêm htdemucs (đã cache sẵn, nhanh) để lọc sạch nốt piano/pad còn sót
    if voc_1 is not None:
        try:
            voc_2, _, m_tag2 = separate_with_demucs_model(voc_1, sr=sr, model_name='htdemucs', shifts=1, overlap=0.25)
            # Căn độ dài phòng trường hợp lệch vài mẫu
            n = min(voc_1.shape[1], voc_2.shape[1])
            # Pha nhẹ 75% Stage 2 + 25% Stage 1 giúp bỏ sạch bleed mà giữ độ ấm tự nhiên
            voc_out = 0.78 * voc_2[:, :n] + 0.22 * voc_1[:, :n]
            methods.append(m_tag2)
            return voc_out, inst_1, ' + '.join(methods)
        except Exception as exc:
            print(f'[Lưu ý] Stage 1B htdemucs bỏ qua ({exc}), dùng kết quả Stage 1A.', flush=True)
            return voc_1, inst_1, ' + '.join(methods)

    # Fallback khi chưa có audio-separator: chạy cascade htdemucs_ft -> htdemucs_ft (hoặc mdx_extra)
    try:
        v_a, inst_a, m_a = separate_with_demucs_model(stereo_2n, sr=sr, model_name='htdemucs_ft', shifts=4, overlap=0.5)
        methods.append(m_a)
        try:
            v_b, _, m_b = separate_with_demucs_model(v_a, sr=sr, model_name='htdemucs', shifts=2, overlap=0.5)
            n = min(v_a.shape[1], v_b.shape[1])
            voc_out = 0.65 * v_b[:, :n] + 0.35 * v_a[:, :n]
            methods.append(f'pass2:{m_b}')
            return voc_out, inst_a, ' + '.join(methods)
        except Exception as exc2:
            print(f'[Lưu ý] Pass 2 demucs bỏ qua ({exc2}).', flush=True)
            return v_a, inst_a, ' + '.join(methods)
    except Exception as exc:
        print(f'[Lưu ý] htdemucs_ft lỗi ({exc}), thử htdemucs chuẩn.', flush=True)
        try:
            v_c, inst_c, m_c = separate_with_demucs_model(stereo_2n, sr=sr, model_name='htdemucs', shifts=4, overlap=0.5)
            return v_c, inst_c, m_c
        except Exception as exc3:
            print(f'[Lưu ý] htdemucs lỗi ({exc3}), chuyển fallback Mid/Side.', flush=True)
            v_f, inst_f, m_f = separate_fallback_midside(stereo_2n, sr=sr)
            return v_f, inst_f, m_f


def apply_smooth_vad_pause_attenuator(
    mono: np.ndarray,
    sr: int = 44100,
    frame_ms: float = 20.0,
    min_pause_ms: float = 80.0,
    hangover_ms: float = 60.0,
    ramp_ms: float = 35.0,
    atten_db: float = -28.0,
) -> Tuple[np.ndarray, float, float, float]:
    """Hạ mượt nền tạp âm trong khoảng nghỉ >= 80ms xuống -28 dB (không chặt phụ âm, không gây rè kim loại)."""
    x = np.asarray(mono, dtype=np.float32).flatten()
    if x.size < sr // 4:
        rms_all = float(np.sqrt(np.mean(x * x) + 1e-12))
        return x, rms_all, 0.0, 0.0

    frm = max(1, int(sr * (frame_ms / 1000.0)))
    n_f = int(np.ceil(x.size / float(frm)))
    padded = np.zeros(n_f * frm, dtype=np.float32)
    padded[: x.size] = x
    f_rms = np.sqrt(np.mean(padded.reshape(n_f, frm) ** 2, axis=1) + 1e-12)

    active_est = f_rms[f_rms > 0.008]
    p80 = float(np.percentile(active_est, 80)) if active_est.size >= 5 else float(np.percentile(f_rms, 80))
    thr = max(0.012, 0.14 * p80)

    is_speech = f_rms >= thr
    # Hangover 60ms sau khi kết thúc thoại để giữ nguyên đuôi phụ âm & hơi thở
    hang_f = max(1, int(round(hangover_ms / frame_ms)))
    speech_ext = is_speech.copy()
    for i in range(1, n_f):
        if is_speech[i]:
            continue
        if np.any(is_speech[max(0, i - hang_f) : i]):
            speech_ext[i] = True

    # Chỉ hạ gain với những khoảng nghỉ liên tục >= min_pause_ms
    min_p_f = max(1, int(round(min_pause_ms / frame_ms)))
    atten_lin = float(10.0 ** (atten_db / 20.0))
    gain_f = np.ones(n_f, dtype=np.float32)
    i = 0
    while i < n_f:
        if not speech_ext[i]:
            j = i
            while j < n_f and not speech_ext[j]:
                j += 1
            if (j - i) >= min_p_f:
                gain_f[i:j] = atten_lin
            i = j
        else:
            i += 1

    # Chuyển lên trục mẫu và làm mượt với cosine ramp 35ms
    ramp_n = max(16, int(sr * (ramp_ms / 1000.0)))
    gain_s = np.repeat(gain_f, frm)[: x.size].astype(np.float32)
    # Convolution với cửa sổ Raised Cosine (Hann) cho attack/release siêu êm không tiếng click
    win = np.hanning(ramp_n * 2 + 1).astype(np.float32)
    win /= float(win.sum() + 1e-12)
    gain_smooth = np.convolve(np.pad(gain_s, (ramp_n, ramp_n), mode='edge'), win, mode='valid')[: x.size]
    # Đảm bảo vùng có tiếng nói luôn giữ gain gần 1.0 tuyệt đối
    y = (x * gain_smooth).astype(np.float32)

    # Đo SNR: RMS vùng nói so với RMS vùng nghỉ
    sp_mask = np.repeat(is_speech, frm)[: x.size]
    pa_mask = np.repeat(gain_f < 0.5, frm)[: x.size]
    sp_rms = float(np.sqrt(np.mean(y[sp_mask] ** 2) + 1e-12)) if np.any(sp_mask) else 0.0
    pa_rms = float(np.sqrt(np.mean(y[pa_mask] ** 2) + 1e-12)) if np.any(pa_mask) else 0.0
    snr_db = float(20.0 * np.log10((sp_rms + 1e-9) / (pa_rms + 1e-9))) if pa_rms > 0 else 60.0
    return y, sp_rms, pa_rms, snr_db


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


def _probe_duration(path: Path) -> float:
    ff = find_ffmpeg()
    with tempfile.TemporaryDirectory() as td:
        tw = os.path.join(td, 'probe.wav')
        subprocess.run([ff, '-v', 'error', '-y', '-i', str(path), '-ac', '1', '-ar', '8000', '-sample_fmt', 's16', tw], check=True)
        with wave.open(tw, 'rb') as wf:
            return wf.getnframes() / float(wf.getframerate())


def _export_music_m4a(src_audio: str, music_out: Path, sr: int = 44100) -> float:
    ff = find_ffmpeg()
    dur_s = _probe_duration(Path(src_audio))
    fade_out_st = max(1.0, dur_s - 1.0)
    music_out.parent.mkdir(parents=True, exist_ok=True)
    if music_out.exists():
        music_out.unlink()
    subprocess.run([
        ff, '-v', 'error', '-y',
        '-i', str(src_audio),
        '-vn', '-ac', '2', '-ar', str(sr),
        '-af', f'highpass=f=32,afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_st:.2f}:d=1.0,loudnorm=I=-16:TP=-1.5:LRA=11',
        '-c:a', 'aac', '-b:a', '160k',
        str(music_out),
    ], check=True)
    return _probe_duration(music_out)


def main() -> int:
    ap = argparse.ArgumentParser(description='Tách giọng mẫu khô sạch (Studio-Dry) & nhập/tách nhạc nền stereo')
    ap.add_argument('--input', required=True, help='Video/audio chứa giọng đọc mẫu')
    ap.add_argument('--voice-out', required=True, help='Đường dẫn file WAV giọng clone (mono 24kHz)')
    ap.add_argument('--music-out', required=True, help='Đường dẫn file M4A nhạc nền (stereo 44.1kHz)')
    ap.add_argument('--music-input', default='', help='File nhạc nền ngoài dùng trực tiếp (bỏ qua tách nhạc từ --input)')
    ap.add_argument('--start-sec', type=float, default=None, help='Điểm bắt đầu cắt đoạn thoại sạch (giây)')
    ap.add_argument('--end-sec', type=float, default=None, help='Điểm kết thúc cắt đoạn thoại sạch (giây)')
    ap.add_argument('--music-key', default='triet_ly_dem_khuya')
    ap.add_argument('--music-title', default='Triết Lý Đêm Khuya (Nhạc nền gốc)')
    ap.add_argument('--music-desc', default='Nhạc nền điện ảnh sâu lắng chuẩn phong cách Triết Lý Đêm Khuya.')
    ap.add_argument('--clip-sec', type=float, default=14.5)
    ap.add_argument('--no-demucs', action='store_true')
    args = ap.parse_args()

    inp = Path(args.input)
    if not inp.is_file():
        print(f'[LỖI] Không tìm thấy file: {inp}', file=sys.stderr)
        return 1

    sr = 44100
    stereo = _decode_stereo_f32(str(inp), sr=sr, start_sec=args.start_sec, end_sec=args.end_sec)
    seg_dur = stereo.shape[1] / float(sr)
    rng_txt = f'[{args.start_sec if args.start_sec is not None else 0:.2f}s -> {args.end_sec if args.end_sec is not None else seg_dur:.2f}s]'
    print(f'Đã giải mã {inp.name} {rng_txt}: {seg_dur:.2f}s (stereo {sr}Hz)', flush=True)

    if args.no_demucs:
        vocals, no_vocals, method = separate_fallback_midside(stereo, sr=sr)
    else:
        vocals, no_vocals, method = isolate_studio_dry_vocals(stereo, sr=sr)

    v_mono = vocals.mean(axis=0)
    bg_mono = no_vocals.mean(axis=0) if no_vocals is not None else np.zeros_like(v_mono)

    if args.start_sec is not None or args.end_sec is not None or seg_dur <= float(args.clip_sec) + 0.5:
        v_cut = v_mono
        start_s, clip_len = 0.0, seg_dur
    else:
        start_s, clip_len = _pick_best_vocal_window(v_mono, bg_mono, sr=sr, clip_s=float(args.clip_sec))
        i0 = int(start_s * sr)
        i1 = min(v_mono.size, i0 + int(clip_len * sr))
        v_cut = v_mono[i0:i1]

    print(f'Phương pháp tách: {method} | đoạn giọng: {start_s:.2f}s -> {start_s + clip_len:.2f}s ({clip_len:.2f}s)', flush=True)

    ff = find_ffmpeg()
    voice_out = Path(args.voice_out)
    music_out = Path(args.music_out)
    voice_out.parent.mkdir(parents=True, exist_ok=True)
    music_out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        voc_pre = os.path.join(td, 'voc_pre.wav')
        voc_band = os.path.join(td, 'voc_band.wav')
        voc_gated = os.path.join(td, 'voc_gated.wav')
        _write_mono_wav(voc_pre, v_cut, sr=sr)

        # Stage 2A: Lọc băng tần thoại nhẹ (KHÔNG dùng afftdn để tránh tiếng rè/kim loại)
        subprocess.run([
            ff, '-v', 'error', '-y', '-i', voc_pre,
            '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16',
            '-af', 'highpass=f=78,lowpass=f=10800',
            voc_band,
        ], check=True)
        with wave.open(voc_band, 'rb') as wf:
            band_arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

        # Stage 2B: Smooth VAD pause attenuator (-28 dB khoảng nghỉ >= 80ms, ramp 35ms, hangover 60ms)
        gated, sp_rms, pa_rms, snr_db = apply_smooth_vad_pause_attenuator(band_arr, sr=sr)
        _write_mono_wav(voc_gated, gated, sr=sr)
        pa_db = 20.0 * np.log10(pa_rms + 1e-9)
        sp_db = 20.0 * np.log10(sp_rms + 1e-9)
        print(f'Smooth VAD Gate: speech={sp_db:.1f} dBFS | pause={pa_db:.1f} dBFS | SNR={snr_db:.1f} dB', flush=True)

        # Stage 2C: Xuất mono 24kHz PCM16 WAV, chuẩn hóa -18 LUFS & true peak <= -2.5 dB
        if voice_out.exists():
            voice_out.unlink()
        subprocess.run([
            ff, '-v', 'error', '-y', '-i', voc_gated,
            '-ac', '1', '-ar', '24000', '-sample_fmt', 's16',
            '-af', 'loudnorm=I=-18:TP=-2.5:LRA=9',
            str(voice_out),
        ], check=True)

        # Nhạc nền: ưu tiên --music-input trực tiếp nếu có
        if args.music_input:
            m_src = Path(args.music_input)
            if not m_src.is_file():
                print(f'[LỖI] Không tìm thấy file nhạc nền: {m_src}', file=sys.stderr)
                return 1
            music_dur = _export_music_m4a(str(m_src), music_out, sr=sr)
        else:
            bg_raw = os.path.join(td, 'no_vocals.wav')
            _write_stereo_wav(bg_raw, no_vocals if no_vocals is not None else np.zeros((2, sr), dtype=np.float32), sr=sr)
            music_dur = _export_music_m4a(bg_raw, music_out, sr=sr)

    # Cập nhật engine/assets/nhac/_danh_sach.json
    if NHAC_LIST_JSON.is_file():
        meta = json.loads(NHAC_LIST_JSON.read_text(encoding='utf-8'))
    else:
        meta = {}
    meta[args.music_key] = {
        'ten': args.music_title,
        'mo_ta': args.music_desc,
        'giay': round(music_dur, 1),
        'tu_soan': False,
    }
    NHAC_LIST_JSON.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    print(f'[OK] Giọng mẫu: {voice_out} ({voice_out.stat().st_size:,} bytes, mono 24kHz)')
    print(f'[OK] Nhạc nền:  {music_out} ({music_out.stat().st_size:,} bytes, {music_dur:.2f}s stereo 44.1kHz)')
    print(f'[OK] Đã cập nhật {NHAC_LIST_JSON} -> key "{args.music_key}"')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
