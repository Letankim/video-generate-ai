# -*- coding: utf-8 -*-
"""Hiệu chuẩn & "huấn luyện" phong cách âm học (Voice Style Profile) từ video/audio mẫu.

Đo đạc trực tiếp các chỉ số âm học thực tế của người kể chuyện:
- Tỷ lệ giọng nói hoạt động (`speech_ratio`)
- Nhịp nghỉ (`pause_count`, `median_pause_s`, `p90_pause_s`, `max_pause_s`)
- Dải động biên độ (`rms_p20_db`, `rms_p85_db`, `dynamic_span_db`)
- Cân bằng phổ phòng thu (`low_80_300_db`, `mid_300_2500_db`, `pres_2500_6500_db`, `air_6500_12000_db`)

Xuất hồ sơ dùng chung vào `engine/voice_style_profiles.json` để Vina-TTS / VieNeu-TTS /
Edge Neural / ElevenLabs tự căn nhịp nghỉ, EQ ấm, độ nảy và tỷ lệ trộn hơi thở đúng chuẩn mẫu.

Tùy chọn `--extract-ref <out.wav>` chọn cửa sổ vàng đơn thanh khu (6.0–7.8s, mono 24kHz) để nhân bản giọng
Zero-Shot ổn định nhất trên bản thu của chính bạn.
Tùy chọn `--audit-ref <wav>` chấm điểm chất lượng mẫu giọng clone.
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
from typing import Any, Dict, List

import numpy as np


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / 'engine' / 'voice_style_profiles.json'
sys.path.insert(0, str(ROOT / 'engine'))
AUDIO_EXTS = {'.mp4', '.mov', '.mkv', '.wav', '.mp3', '.m4a', '.flac', '.ogg'}

DEFAULT_PROFILES: Dict[str, Dict[str, Any]] = {
    'storyteller_pro': {
        'label': 'Kể chuyện biểu cảm Pro',
        'target_max_pause_s': 0.28,
        'target_pause_s': 0.12,
        'inter_line_gap_s': 0.13,
        'speed_bias': 1.03,
        'pause_scale': 0.78,
        'clause_split': True,
        'cue_mix_ratio': 0.48,
        'eq_low_db': 2.2,
        'eq_pres_db': 1.8,
        'deess_db': -2.0,
        'comp_threshold_db': -18.0,
        'comp_ratio': 2.8,
        'comp_makeup': 1.55,
        'measured': {},
    },
    'cinematic_drama': {
        'label': 'Điện ảnh kịch tính',
        'target_max_pause_s': 0.36,
        'target_pause_s': 0.17,
        'inter_line_gap_s': 0.19,
        'speed_bias': 1.00,
        'pause_scale': 0.90,
        'clause_split': True,
        'cue_mix_ratio': 0.52,
        'eq_low_db': 2.5,
        'eq_pres_db': 2.0,
        'deess_db': -2.2,
        'comp_threshold_db': -19.0,
        'comp_ratio': 2.6,
        'comp_makeup': 1.48,
        'measured': {},
    },
    'news_anchor': {
        'label': 'Phát thanh viên sắc nét',
        'target_max_pause_s': 0.30,
        'target_pause_s': 0.14,
        'inter_line_gap_s': 0.20,
        'speed_bias': 1.02,
        'pause_scale': 0.85,
        'clause_split': False,
        'cue_mix_ratio': 0.25,
        'eq_low_db': 1.4,
        'eq_pres_db': 2.2,
        'deess_db': -2.4,
        'comp_threshold_db': -17.0,
        'comp_ratio': 3.0,
        'comp_makeup': 1.50,
        'measured': {},
    },
    'natural': {
        'label': 'Tự nhiên chuẩn phòng thu',
        'target_max_pause_s': 0.42,
        'target_pause_s': 0.18,
        'inter_line_gap_s': 0.22,
        'speed_bias': 1.00,
        'pause_scale': 1.00,
        'clause_split': False,
        'cue_mix_ratio': 0.42,
        'eq_low_db': 1.2,
        'eq_pres_db': 1.2,
        'deess_db': -1.8,
        'comp_threshold_db': -18.0,
        'comp_ratio': 2.0,
        'comp_makeup': 1.20,
        'measured': {},
    },
    'midnight_essay': {
        'label': 'Radio Đêm Khuya · Trầm Ấm Tự Nhiên',
        'target_max_pause_s': 0.42,
        'target_pause_s': 0.14,
        'inter_line_gap_s': 0.28,
        'speed_bias': 1.0,
        'pause_scale': 0.94,
        'clause_split': False,
        'cue_mix_ratio': 0.0,
        'eq_low_db': 2.8,
        'eq_pres_db': 2.3,
        'deess_db': -1.3,
        'comp_threshold_db': -18.5,
        'comp_ratio': 1.95,
        'comp_makeup': 1.32,
        'measured': {},
    },
}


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


def _clamp(v: float, lo: float, hi: float) -> float:
    return float(max(lo, min(hi, v)))


def _decode_mono_wav(input_path: str, out_wav: str, sr: int = 44100) -> np.ndarray:
    ff = find_ffmpeg()
    cmd = [
        ff, '-v', 'error', '-y', '-i', input_path,
        '-vn', '-ac', '1', '-ar', str(sr), '-sample_fmt', 's16',
        out_wav,
    ]
    subprocess.run(cmd, check=True)
    with wave.open(out_wav, 'rb') as wf:
        raw = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return np.nan_to_num(pcm, nan=0.0, posinf=0.0, neginf=0.0)


def _band_db(freqs: np.ndarray, pwr: np.ndarray, f_lo: float, f_hi: float) -> float:
    mask = (freqs >= f_lo) & (freqs < f_hi)
    if not np.any(mask):
        return -90.0
    val = float(np.mean(pwr[mask]))
    return float(10.0 * np.log10(max(val, 1e-12)))


def analyze_audio_dna(samples: np.ndarray, sr: int = 44100) -> Dict[str, Any]:
    if samples.size < sr // 5:
        raise ValueError('Audio quá ngắn (< 0.2s) để phân tích phong cách.')

    duration_s = float(samples.size) / float(sr)
    win = max(1, int(0.02 * sr))  # 20ms frame
    n_frames = samples.size // win
    trimmed = samples[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1) + 1e-12)
    rms_db = 20.0 * np.log10(np.maximum(rms, 1e-6))

    peak_rms_db = float(np.percentile(rms_db, 98))
    floor_rms_db = float(np.percentile(rms_db, 12))
    # Video có nhạc nền: đặt ngưỡng động theo cả floor và peak để không bị nhạc nền lấp mất khoảng nghỉ thoại
    if (peak_rms_db - floor_rms_db) < 28.0:
        thr_db = max(floor_rms_db + 5.0, peak_rms_db - 20.0)
    else:
        thr_db = peak_rms_db - 34.0
    active = rms_db > thr_db
    speech_ratio = float(np.mean(active))

    # Đo các quãng lặng giữa lời (>= 80ms) bên trong vùng có thoại
    pauses_s: List[float] = []
    idx_active = np.flatnonzero(active)
    if idx_active.size >= 2:
        i0, i1 = int(idx_active[0]), int(idx_active[-1])
        run = 0
        for i in range(i0, i1 + 1):
            if not active[i]:
                run += 1
            else:
                if run >= 4:  # >= 80ms
                    p_s = run * 0.02
                    if p_s <= 1.8:
                        pauses_s.append(round(p_s, 3))
                run = 0

    if pauses_s:
        median_pause = float(np.median(pauses_s))
        p90_pause = float(np.percentile(pauses_s, 90))
        max_pause = float(np.max(pauses_s))
    else:
        median_pause, p90_pause, max_pause = 0.12, 0.24, 0.30

    # Dải động trên các khung thoại hoạt động
    act_db = rms_db[active] if np.any(active) else rms_db
    rms_p20 = float(np.percentile(act_db, 20))
    rms_p85 = float(np.percentile(act_db, 85))
    dynamic_span = float(max(0.0, rms_p85 - rms_p20))

    # Phân tích phổ trung bình trên các đoạn thoại hoạt động
    active_samples = trimmed[active].reshape(-1) if np.any(active) else samples
    seg_len = min(active_samples.size, sr * 40)
    spec_in = active_samples[:seg_len]
    # Welch-style averaged power spectrum over 4096-sample Hann windows
    fft_n = 4096
    if spec_in.size < fft_n:
        pad = np.zeros(fft_n, dtype=np.float32)
        pad[: spec_in.size] = spec_in
        chunks = pad[None, :]
    else:
        hop = fft_n // 2
        starts = range(0, spec_in.size - fft_n + 1, hop)
        chunks = np.stack([spec_in[s : s + fft_n] for s in starts], axis=0)
    window = np.hanning(fft_n).astype(np.float32)[None, :]
    spec = np.fft.rfft(chunks * window, axis=1)
    pwr = np.mean(np.abs(spec) ** 2, axis=0)
    freqs = np.fft.rfftfreq(fft_n, d=1.0 / sr)

    low_db = _band_db(freqs, pwr, 80.0, 300.0)
    mid_db = _band_db(freqs, pwr, 300.0, 2500.0)
    pres_db = _band_db(freqs, pwr, 2500.0, 6500.0)
    air_db = _band_db(freqs, pwr, 6500.0, 12000.0)

    # Quy đổi sang độ lệch tương đối so với mid để không phụ thuộc âm lượng gốc
    rel_low = low_db - mid_db
    rel_pres = pres_db - mid_db

    return {
        'duration_s': round(duration_s, 2),
        'speech_ratio': round(speech_ratio, 3),
        'pause_count': len(pauses_s),
        'median_pause_s': round(median_pause, 3),
        'p90_pause_s': round(p90_pause, 3),
        'max_pause_s': round(max_pause, 3),
        'rms_p20_db': round(rms_p20, 2),
        'rms_p85_db': round(rms_p85, 2),
        'dynamic_span_db': round(dynamic_span, 2),
        'low_80_300_db': round(low_db, 2),
        'mid_300_2500_db': round(mid_db, 2),
        'pres_2500_6500_db': round(pres_db, 2),
        'air_6500_12000_db': round(air_db, 2),
        'low_vs_mid_db': round(rel_low, 2),
        'pres_vs_mid_db': round(rel_pres, 2),
    }


def analyze_audio_dna_multi(paths: List[Path]) -> Dict[str, Any]:
    """Đo đạc DNA âm học trên nhiều file audio/video và lấy trung vị từng chỉ số để ổn định profile."""
    if not paths:
        raise ValueError('Không có file audio/video nào để phân tích.')
    import giong_tu_nhien as GTN
    dnas: List[Dict[str, Any]] = []
    f0s: List[float] = []
    snrs: List[float] = []
    with tempfile.TemporaryDirectory() as td:
        for i, p in enumerate(paths):
            tmp_wav = os.path.join(td, f'dec_{i}.wav')
            samples = _decode_mono_wav(str(p), tmp_wav, sr=44100)
            if samples.size < 44100 // 5:
                continue
            dnas.append(analyze_audio_dna(samples, sr=44100))
            try:
                sig = GTN.measure_voice_acoustic_signature(samples, sr=44100)
                f0_v = float(sig.get('f0_hz') or 0.0)
                if 75.0 <= f0_v <= 310.0:
                    f0s.append(f0_v)
                snr_v = float(sig.get('snr_db') or 0.0)
                if np.isfinite(snr_v):
                    snrs.append(snr_v)
            except Exception:
                pass
    if not dnas:
        raise ValueError('Không có file nào đủ dài (>= 0.2s) để phân tích DNA âm học.')
    if len(dnas) == 1:
        out = dict(dnas[0])
    else:
        out = {}
        for k in dnas[0].keys():
            vals = [float(d[k]) for d in dnas if isinstance(d.get(k), (int, float))]
            if vals:
                med = float(np.median(vals))
                out[k] = int(round(med)) if k == 'pause_count' else round(med, 3 if k in ('speech_ratio', 'median_pause_s', 'p90_pause_s', 'max_pause_s') else 2)
    out['file_count'] = len(dnas)
    if f0s:
        out['f0_hz'] = round(float(np.median(f0s)), 1)
    if snrs:
        out['snr_db'] = round(float(np.median(snrs)), 1)
    return out


def derive_profile(profile_name: str, dna: Dict[str, Any], source_label: str = '') -> Dict[str, Any]:
    base = dict(DEFAULT_PROFILES.get(profile_name, DEFAULT_PROFILES['storyteller_pro']))

    target_pause = _clamp(dna['median_pause_s'], 0.09, 0.16)
    target_max_pause = _clamp(max(dna['p90_pause_s'] * 1.15, dna['median_pause_s'] * 2.1), 0.20, 0.34)
    inter_line_gap = _clamp(dna['median_pause_s'] * 1.10, 0.11, 0.18)

    # Nhịp nói càng dày (speech_ratio cao) -> giảm pause_scale & tăng nhẹ speed_bias
    sr_val = float(dna['speech_ratio'])
    speed_bias = _clamp(1.00 + max(0.0, sr_val - 0.70) * 0.25, 1.00, 1.06)
    pause_scale = _clamp(0.95 - max(0.0, sr_val - 0.65) * 0.90, 0.72, 0.88)

    # EQ cân bằng dựa theo độ ấm ngực (low_vs_mid) và độ sáng kể chuyện (pres_vs_mid)
    low_rel = float(dna['low_vs_mid_db'])
    pres_rel = float(dna['pres_vs_mid_db'])
    eq_low_db = _clamp(1.6 + max(0.0, low_rel + 2.0) * 0.14, 1.2, 2.8)
    eq_pres_db = _clamp(1.5 + max(0.0, pres_rel + 18.0) * 0.12, 1.2, 2.4)

    # Nếu dải động giàu cảm xúc -> đặt compressor vừa phải để giữ tương phản quát/thì thầm
    dyn = float(dna['dynamic_span_db'])
    comp_ratio = _clamp(2.4 + max(0.0, dyn - 10.0) * 0.05, 2.5, 3.0)

    measured = dict(dna)
    if source_label:
        measured['calibrated_from'] = source_label

    if profile_name == 'midnight_essay':
        base.update({
            'target_max_pause_s': round(_clamp(max(dna['p90_pause_s'] * 1.05, 0.36), 0.36, 0.46), 3),
            'target_pause_s': round(_clamp(dna['median_pause_s'], 0.12, 0.18), 3),
            'inter_line_gap_s': round(_clamp(dna['median_pause_s'] * 1.9, 0.24, 0.34), 3),
            'speed_bias': 1.0,
            'pause_scale': round(_clamp(0.98 - max(0.0, sr_val - 0.62) * 0.35, 0.88, 0.98), 3),
            'clause_split': False,
            'cue_mix_ratio': 0.0,
            'eq_low_db': round(_clamp(2.2 + max(0.0, low_rel + 2.0) * 0.08, 2.2, 3.0), 2),
            'eq_pres_db': round(_clamp(1.9 + max(0.0, pres_rel + 19.0) * 0.10, 1.8, 2.5), 2),
            'deess_db': -1.3,
            'comp_threshold_db': -18.5,
            'comp_ratio': round(_clamp(1.85 + max(0.0, dyn - 6.0) * 0.05, 1.85, 2.25), 2),
            'comp_makeup': 1.32,
            'measured': measured,
        })
    elif profile_name == 'news_anchor':
        base.update({
            'target_max_pause_s': round(target_max_pause, 3),
            'target_pause_s': round(target_pause, 3),
            'inter_line_gap_s': round(inter_line_gap, 3),
            'speed_bias': round(speed_bias, 3),
            'pause_scale': round(pause_scale, 3),
            'clause_split': False,
            'cue_mix_ratio': 0.25,
            'eq_low_db': round(_clamp(eq_low_db, 1.2, 2.0), 2),
            'eq_pres_db': round(_clamp(eq_pres_db, 1.8, 2.5), 2),
            'deess_db': -2.4,
            'comp_threshold_db': -17.0,
            'comp_ratio': round(_clamp(2.6 + max(0.0, dyn - 8.0) * 0.05, 2.6, 3.1), 2),
            'comp_makeup': 1.50,
            'measured': measured,
        })
    elif profile_name == 'natural':
        base.update({
            'target_max_pause_s': round(_clamp(target_max_pause, 0.30, 0.44), 3),
            'target_pause_s': round(_clamp(target_pause, 0.14, 0.20), 3),
            'inter_line_gap_s': round(_clamp(inter_line_gap, 0.16, 0.24), 3),
            'speed_bias': round(_clamp(speed_bias, 0.98, 1.02), 3),
            'pause_scale': round(_clamp(pause_scale, 0.88, 1.02), 3),
            'clause_split': False,
            'cue_mix_ratio': 0.42,
            'eq_low_db': round(_clamp(eq_low_db, 1.0, 1.8), 2),
            'eq_pres_db': round(_clamp(eq_pres_db, 1.0, 1.6), 2),
            'deess_db': -1.8,
            'comp_threshold_db': -18.0,
            'comp_ratio': round(_clamp(1.9 + max(0.0, dyn - 8.0) * 0.05, 1.9, 2.3), 2),
            'comp_makeup': 1.20,
            'measured': measured,
        })
    else:
        base.update({
            'target_max_pause_s': round(target_max_pause, 3),
            'target_pause_s': round(target_pause, 3),
            'inter_line_gap_s': round(inter_line_gap, 3),
            'speed_bias': round(speed_bias, 3),
            'pause_scale': round(pause_scale, 3),
            'clause_split': True,
            'cue_mix_ratio': 0.48,
            'eq_low_db': round(eq_low_db, 2),
            'eq_pres_db': round(eq_pres_db, 2),
            'deess_db': -2.0,
            'comp_threshold_db': -18.0,
            'comp_ratio': round(comp_ratio, 2),
            'comp_makeup': 1.55,
            'measured': measured,
        })
    return base


def extract_clean_reference(input_path: str, out_wav: str, clip_seconds: float = 7.5) -> Dict[str, Any]:
    """Chọn tự động cửa sổ vàng đơn thanh khu (mono 24kHz <= 7.8s) làm mẫu clone Zero-Shot ổn định nhất."""
    import giong_tu_nhien as GTN
    ff = find_ffmpeg()
    max_s = min(7.8, max(float(clip_seconds) + 0.3, 7.8))
    return GTN.select_golden_clone_window(
        input_path,
        out_wav,
        target_s=float(clip_seconds),
        max_s=max_s,
        ff=ff,
    )


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='Hiệu chuẩn phong cách giọng đọc từ video/audio mẫu')
    ap.add_argument('--input', default='', help='Đường dẫn file hoặc thư mục chứa video/audio mẫu (mp4, wav, mp3, m4a...)')
    ap.add_argument('--profile', default='storyteller_pro', help='Tên profile cần cập nhật trong JSON')
    ap.add_argument('--out', default=str(DEFAULT_OUT), help='Đường dẫn file voice_style_profiles.json')
    ap.add_argument('--extract-ref', default='', help='(Tùy chọn) Xuất cửa sổ vàng giọng mẫu sạch <= 7.8s (mono 24kHz)')
    ap.add_argument('--audit-ref', default='', help='(Tùy chọn) Chấm điểm chất lượng file giọng mẫu clone')
    args = ap.parse_args(argv)

    if args.audit_ref:
        import giong_tu_nhien as GTN
        ref_p = Path(args.audit_ref)
        if not ref_p.is_file():
            print(f'[LỖI] Không tìm thấy file giọng mẫu: {ref_p}', file=sys.stderr)
            return 1
        report = GTN.audit_clone_reference(str(ref_p), ff=find_ffmpeg())
        print(
            f'[AUDIT] {ref_p.name}: {report["verdict"]} ({report["score"]}/100) | '
            f'dur={report["duration_s"]}s | active={report["active_ratio"]*100:.0f}% | '
            f'F0={report["f0_hz"]}Hz (spread={report["f0_spread_st"]}st) | SNR={report["snr_db"]}dB | peak={report["peak"]}'
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if not args.input:
            return 0

    if not args.input:
        print('[LỖI] Cần truyền --input <file|thư_mục> hoặc --audit-ref <wav>.', file=sys.stderr)
        return 1

    inp = Path(args.input)
    if inp.is_dir():
        inputs = sorted(p for p in inp.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTS)
        if not inputs:
            print(f'[LỖI] Không có file audio/video hợp lệ trong thư mục: {inp}', file=sys.stderr)
            return 1
        dna = analyze_audio_dna_multi(inputs)
        source_label = f'{inp.name}/ ({dna.get("file_count", len(inputs))} files)'
        extract_src = inputs[0]
    elif inp.is_file():
        dna = analyze_audio_dna_multi([inp])
        source_label = inp.name
        extract_src = inp
    else:
        print(f'[LỖI] Không tìm thấy file hoặc thư mục đầu vào: {inp}', file=sys.stderr)
        return 1

    out_path = Path(args.out)
    existing: Dict[str, Any] = {}
    if out_path.is_file():
        try:
            existing = json.loads(out_path.read_text(encoding='utf-8'))
        except Exception:
            existing = {}

    merged: Dict[str, Any] = {}
    for k, v in DEFAULT_PROFILES.items():
        merged[k] = dict(v)
    if isinstance(existing, dict):
        for k, v in existing.items():
            if isinstance(v, dict):
                merged[k] = v

    profile_name = str(args.profile).strip() or 'storyteller_pro'
    derived = derive_profile(profile_name, dna, source_label=source_label)
    merged[profile_name] = derived

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    if args.extract_ref:
        ref_rep = extract_clean_reference(str(extract_src), args.extract_ref, clip_seconds=7.5)
        print(
            f'[OK] Đã trích xuất cửa sổ vàng: {args.extract_ref} '
            f'({ref_rep["duration_s"]}s, start={ref_rep.get("selected_start_s", 0)}s, '
            f'F0={ref_rep["f0_hz"]}Hz, spread={ref_rep["f0_spread_st"]}st, '
            f'SNR={ref_rep["snr_db"]}dB, {ref_rep["verdict"]} {ref_rep["score"]}/100)'
        )

    print(f'[OK] Đã hiệu chuẩn profile "{profile_name}" -> {out_path}')
    print(json.dumps(derived, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
