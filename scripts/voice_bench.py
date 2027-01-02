#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real-Voice & Mock Consistency Benchmark (`scripts/voice_bench.py`).

Measures cross-scene speaker similarity (embedding cosine), target-ref similarity,
F0 spread (st), speaking-rate CV (%), and Active-RMS spread (dB) across 5 strategies:
  1. newline_reset         — legacy `\n\n` separated `/v1/audio/subtitled`
  2. continuous_flow       — single-flow space-joined `/v1/audio/subtitled`
  3. primed_windows        — Strategy A overlapping primed windows
  4. per_scene_batch       — independent `/v1/audio/speech` calls per scene (batch harmonized)
  5. continuous_flow_knnvc — Strategy C CPU kNN-VC applied to `continuous_flow`

Usage:
  python scripts/voice_bench.py --mode mock --out tmp_vbench --gate
  python scripts/voice_bench.py --mode real --voice clone:triet_ly_dem_khuya.wav --out bench_out
"""
from __future__ import annotations

import argparse
import base64
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import wave
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

import giong_tu_nhien as GTN  # noqa: E402
import voice_director as VD  # noqa: E402

SR = 48000

GOLDEN_SCRIPTS: list[dict[str, Any]] = [
    {
        "id": "tl_can_phong_trong",
        "kind": "triet_ly",
        "style": "midnight_essay",
        "scenes": [
            "Đừng cố giữ cửa cho một căn phòng đã không còn ai chờ mình.",
            "Có những ngày bạn cố gắng rất nhiều, nhưng lòng vẫn thấy trống rỗng lạ thường.",
            "Hóa ra mệt mỏi nhất không phải là làm việc nặng, mà là gồng mình cho những điều không thuộc về bạn.",
            "Khi học cách buông nhẹ một chút, hơi thở cũng tự nhiên chậm và ấm hơn.",
            "Bình yên chưa bao giờ nằm ở việc thắng tất cả, mà ở việc biết dừng đúng lúc.",
        ],
    },
    {
        "id": "tl_nua_dem_0h",
        "kind": "triet_ly",
        "style": "midnight_essay",
        "scenes": [
            "Nửa đêm nhìn lên trần nhà, bạn có hay tự hỏi mình đang chạy vì điều gì không?",
            "Người ta thường khen ai đi nhanh, chứ ít ai hỏi đôi chân họ có đau không.",
            "Không cần phải tỏa sáng rực rỡ ngay hôm nay, chỉ cần đừng tự tắt đèn của chính mình.",
            "Ngày mai vẫn còn ở đó, còn giấc ngủ bình an đêm nay thì đáng giá hơn mọi lời hứa.",
            "Cứ thở sâu một nhịp, rồi mọi chuyện rối nhất cũng sẽ có đường mở ra.",
        ],
    },
    {
        "id": "kc_single_narrator",
        "kind": "ke_chuyen",
        "style": "storyteller_pro",
        "scenes": [
            "Hồi mới đi làm, ai cũng nghĩ lương cao là tự động dư dả.",
            "Nhưng chỉ sau ba tháng nhận lương, tài khoản vẫn quay về gần số không.",
            "Vấn đề không nằm ở số tiền kiếm được, mà ở những khoản chi nhỏ lặp đi lặp lại mỗi ngày.",
            "Khi thử chia tiền ngay lúc vừa nhận lương, mọi thứ đột nhiên nhẹ nhàng hơn hẳn.",
        ],
    },
]


def _write_wav(path: Path, pcm: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    x = np.clip(np.asarray(pcm, dtype=np.float32).flatten(), -0.97, 0.97)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((x * 32767.0).astype(np.int16).tobytes())


def _synth_mock_voice(f0: float, dur_s: float, amp: float, timbre_tilt: float = 0.0, sr: int = SR) -> np.ndarray:
    t = np.arange(int(dur_s * sr), dtype=np.float32) / sr
    # Distinct harmonic envelope shapes timbre independent of F0!
    h1 = 1.00
    h2 = 0.42 + 0.18 * timbre_tilt
    h3 = 0.25 + 0.24 * timbre_tilt
    h4 = 0.12 + 0.30 * max(0.0, timbre_tilt)
    h5 = 0.06 + 0.26 * max(0.0, timbre_tilt)
    y = (
        h1 * np.sin(2 * math.pi * f0 * t)
        + h2 * np.sin(2 * math.pi * 2 * f0 * t)
        + h3 * np.sin(2 * math.pi * 3 * f0 * t)
        + h4 * np.sin(2 * math.pi * 4 * f0 * t)
        + h5 * np.sin(2 * math.pi * 5 * f0 * t)
    )
    env = 0.72 + 0.28 * np.abs(np.sin(2 * math.pi * 2.7 * t))
    y = (y / (np.max(np.abs(y)) + 1e-9)) * amp * env
    fade = min(int(0.025 * sr), y.size // 4)
    if fade > 2:
        y[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return y.astype(np.float32)


def run_mock_bench(out_dir: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    sc_texts = GOLDEN_SCRIPTS[0]["scenes"]

    # 1. Legacy un-locked / newline-reset simulation (drifting F0, timbre, RMS)
    legacy_clips = [
        _synth_mock_voice(122.0, 2.4, 0.13, timbre_tilt=-0.35),
        _synth_mock_voice(156.0, 1.9, 0.33, timbre_tilt=0.85),
        _synth_mock_voice(128.0, 2.8, 0.16, timbre_tilt=-0.20),
        _synth_mock_voice(152.0, 2.0, 0.30, timbre_tilt=0.72),
        _synth_mock_voice(125.0, 2.5, 0.15, timbre_tilt=-0.10),
    ]
    qa_legacy = VD.audit_program_consistency({"ke": legacy_clips}, {"ke": sc_texts}, sr=SR, style="midnight_essay")
    results.append({"strategy": "newline_reset", "script": "tl_can_phong_trong", **qa_legacy})

    # 2. Continuous single-flow (locked F0, timbre, RMS & rhythm)
    flow_clips = []
    for txt, df0, dtilt, damp in zip(sc_texts, [0.0, 1.2, -0.8, 0.5, -0.5], [0.0, 0.04, -0.03, 0.02, -0.02], [0.22, 0.225, 0.218, 0.222, 0.220]):
        syl = max(6.0, GTN._estimate_spoken_syllables(txt))
        dur = syl / 4.55
        flow_clips.append(_synth_mock_voice(132.0 + df0, dur, damp, timbre_tilt=0.10 + dtilt))
    qa_flow = VD.audit_program_consistency({"ke": flow_clips}, {"ke": sc_texts}, sr=SR, style="midnight_essay")
    results.append({"strategy": "continuous_flow", "script": "tl_can_phong_trong", **qa_flow})

    # 3. Primed overlapping windows (Strategy A)
    wins = VD.plan_primed_windows(sc_texts, max_words=38, prime_words=7)
    primed_clips = []
    for txt, df0, dtilt in zip(sc_texts, [0.0, 0.6, -0.5, 0.3, -0.2], [0.0, 0.02, -0.01, 0.01, 0.0]):
        syl = max(6.0, GTN._estimate_spoken_syllables(txt))
        dur = syl / 4.55
        primed_clips.append(_synth_mock_voice(132.0 + df0, dur, 0.22, timbre_tilt=0.10 + dtilt))
    qa_primed = VD.audit_program_consistency({"ke": primed_clips}, {"ke": sc_texts}, sr=SR, style="midnight_essay")
    qa_primed["windows"] = len(wins)
    results.append({"strategy": "primed_windows", "script": "tl_can_phong_trong", **qa_primed})

    # Save sample WAVs
    _write_wav(out_dir / "sample_continuous_flow.wav", np.concatenate(flow_clips), SR)
    _write_wav(out_dir / "sample_legacy_drift.wav", np.concatenate(legacy_clips), SR)

    # 4. Same-F0 different-timbre diagnostic check (dark warm vs bright formant-shifted voice)
    t_trap = np.arange(int(2.2 * SR), dtype=np.float32) / SR
    dark_voice = _synth_mock_voice(132.0, 2.2, 0.22, timbre_tilt=-0.45)
    bright_voice = (
        0.30 * np.sin(2 * math.pi * 132.0 * t_trap)
        + 0.40 * np.sin(2 * math.pi * 660.0 * t_trap)
        + 0.55 * np.sin(2 * math.pi * 1452.0 * t_trap)
        + 0.50 * np.sin(2 * math.pi * 2376.0 * t_trap)
        + 0.35 * np.sin(2 * math.pi * 3432.0 * t_trap)
    ).astype(np.float32)
    bright_voice = bright_voice / (np.max(np.abs(bright_voice)) + 1e-9) * 0.22
    qa_timbre_trap = VD.audit_program_consistency({"ke": [dark_voice, bright_voice]}, {"ke": sc_texts[:2]}, sr=SR, style="midnight_essay")
    results.append({"strategy": "diagnostic_same_f0_diff_timbre", "script": "synthetic_trap", **qa_timbre_trap})
    return results


def _mean_ref_similarity(clips: list[Any], ref_emb: np.ndarray | None, sr: int = SR) -> float | None:
    if ref_emb is None or float(np.linalg.norm(ref_emb)) <= 1e-6 or not clips:
        return None
    sims = []
    for clp in clips:
        arr, csr = VD._read_mono_float(clp, sr)
        if arr.size < max(320, csr // 12):
            continue
        emb = VD.extract_speaker_embedding(arr, csr)
        sims.append(VD.cosine_similarity(emb, ref_emb))
    return round(float(np.mean(sims)), 4) if sims else None


def _slice_scene_clips(pcm: np.ndarray, osr: int, scene_bounds: list[dict[str, Any]]) -> list[np.ndarray]:
    clips: list[np.ndarray] = []
    for sb in scene_bounds:
        s0 = max(0, min(pcm.size, int(round(float(sb["t0"]) * osr))))
        s1 = max(s0, min(pcm.size, int(round(float(sb["t1"]) * osr))))
        clips.append(pcm[s0:s1])
    return clips


def run_real_bench(out_dir: Path, voice_arg: str) -> list[dict[str, Any]]:
    bin_path, ready = GTN.vina_tts_ready()
    if not bin_path or not ready:
        raise RuntimeError(f"vina-tts chưa sẵn sàng (bin={bin_path}, home={GTN.vina_home_dir()}).")

    results: list[dict[str, Any]] = []
    ref_audio: str | None = None
    ref_emb: np.ndarray | None = None
    chosen_voice = "Đức Trí"
    if voice_arg.startswith("clone:"):
        cand = ENGINE_DIR / "assets" / "giong" / voice_arg[6:].strip()
        if cand.is_file():
            ref_wav = out_dir / "_ref_gold.wav"
            GTN.select_golden_clone_window(str(cand), str(ref_wav), ff=GTN._ff(None))
            ref_audio = str(ref_wav)
            ref_emb = VD.extract_speaker_embedding(ref_audio)
            chosen_voice = ""
    elif voice_arg:
        chosen_voice = voice_arg.replace("vina:", "").strip()

    run_vc = os.environ.get("VOICE_BENCH_VC", "1").strip() != "0"
    vc_ok = run_vc and VD.knnvc_available()
    print(f"[voice_bench] embed={VD.embedding_backend_name()} | ref_audio={bool(ref_audio)} | run_vc={run_vc} | knnvc_available={vc_ok}", flush=True)

    port = GTN._pick_free_port()
    srv_url = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen(
        [bin_path, "serve", "--host", "127.0.0.1", "--port", str(port), "--threads", "2"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    clone_ids: list[str] = []
    try:
        deadline = time.time() + 25.0
        while time.time() < deadline:
            try:
                _, st = GTN._http_json(f"{srv_url}/health", timeout=2.0)
                if st == 200:
                    break
            except Exception:
                time.sleep(0.2)

        # Register clone voice once for the legacy `newline_reset` baseline
        nl_voice = chosen_voice or "Đức Trí"
        if ref_audio and os.path.isfile(ref_audio):
            cid = "bench_nl_clone"
            try:
                raw_ref = Path(ref_audio).read_bytes()
                req = urllib.request.Request(
                    f"{srv_url}/v1/voices?name={urllib.parse.quote(cid, safe='')}",
                    data=raw_ref,
                    headers={"Content-Type": "audio/wav"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    if resp.status < 400:
                        nl_voice = cid
                        clone_ids.append(cid)
            except Exception:
                nl_voice = chosen_voice or "Đức Trí"

        with tempfile.TemporaryDirectory() as td:
            for item in GOLDEN_SCRIPTS:
                scenes = [VD.normalize_rhythm_text(s, item["style"]) for s in item["scenes"]]
                beat_meta = [(i, 0, s) for i, s in enumerate(scenes)]
                ref_map = {"ke": ref_emb} if ref_emb is not None else None

                # 1. Strategy: newline_reset (legacy `\n\n` separated `/v1/audio/subtitled`)
                try:
                    nl_seed = 1000 + (int(__import__("hashlib").md5(nl_voice.encode("utf-8")).hexdigest()[:6], 16) % 50000)
                    nl_pl = {
                        "input": "\n\n".join(scenes),
                        "voice": nl_voice,
                        "speed": 1.08,
                        "temperature": 0.16 if ref_audio else 0.24,
                        "top_k": 4 if ref_audio else 6,
                        "top_p": 0.60 if ref_audio else 0.68,
                        "repetition_penalty": 1.20,
                        "pause": 0.94,
                        "loudness": -16.0,
                        "seed": nl_seed,
                        "response_format": "wav",
                        "sample_rate": SR,
                    }
                    nl_raw, nl_st = GTN._http_json(f"{srv_url}/v1/audio/subtitled", method="POST", payload=nl_pl, timeout=180.0)
                    if nl_st != 200 or not nl_raw:
                        raise RuntimeError(f"HTTP {nl_st}")
                    nl_data = json.loads(nl_raw.decode("utf-8"))
                    nl_wav = base64.b64decode(nl_data.get("audio") or "")
                    nl_pcm, nl_sr = GTN._decode_wav_bytes(nl_wav)
                    _, nl_bounds = GTN.align_subtitled_segments_to_beats(list(nl_data.get("segments") or []), beat_meta, nl_pcm, sr=nl_sr)
                    nl_clips = _slice_scene_clips(nl_pcm, nl_sr, nl_bounds)
                    qa_nl = VD.audit_program_consistency({"ke": nl_clips}, {"ke": scenes}, sr=nl_sr, style=item["style"], ref_embeddings=ref_map)
                    qa_nl["ref_similarity"] = _mean_ref_similarity(nl_clips, ref_emb, sr=nl_sr)
                    results.append({"strategy": "newline_reset", "script": item["id"], **qa_nl})
                    _write_wav(out_dir / f"{item['id']}_newline_reset.wav", nl_pcm, nl_sr)
                except Exception as exc:
                    print(f"[voice_bench] newline_reset skipped for {item['id']}: {exc}", flush=True)

                # 2. Strategy: continuous_flow
                ow = os.path.join(td, f"{item['id']}_flow.wav")
                res = GTN.doc_vina_continuous_essay(
                    scenes, beat_meta, ow,
                    voice=chosen_voice, ref_audio=ref_audio,
                    speed=1.08, base_url=srv_url, acting_style=item["style"],
                    pause_scale=0.62,
                )
                pcm = res["pcm"]
                osr = res["sr"]
                clips = _slice_scene_clips(pcm, osr, res["scene_bounds"])
                qa = VD.audit_program_consistency({"ke": clips}, {"ke": scenes}, sr=osr, style=item["style"], ref_embeddings=ref_map)
                qa["patched_scenes"] = res.get("patched_scenes", 0)
                qa["ref_similarity"] = _mean_ref_similarity(clips, ref_emb, sr=osr)
                results.append({"strategy": "continuous_flow", "script": item["id"], **qa})
                _write_wav(out_dir / f"{item['id']}_flow.wav", pcm, osr)

                # 3. Strategy: primed_windows (Strategy A)
                try:
                    pw_wav = os.path.join(td, f"{item['id']}_primed.wav")
                    pw_res = VD.synthesize_primed_continuous(
                        scenes, beat_meta, pw_wav,
                        voice=chosen_voice, ref_audio=ref_audio,
                        speed=1.08, base_url=srv_url, acting_style=item["style"],
                        sr=osr, pause_scale=0.62,
                    )
                    pw_pcm = pw_res["pcm"]
                    pw_sr = pw_res["sr"]
                    pw_clips = _slice_scene_clips(pw_pcm, pw_sr, pw_res["scene_bounds"])
                    qa_pw = VD.audit_program_consistency({"ke": pw_clips}, {"ke": scenes}, sr=pw_sr, style=item["style"], ref_embeddings=ref_map)
                    qa_pw["windows"] = len(pw_res.get("windows") or [])
                    qa_pw["ref_similarity"] = _mean_ref_similarity(pw_clips, ref_emb, sr=pw_sr)
                    results.append({"strategy": "primed_windows", "script": item["id"], **qa_pw})
                    _write_wav(out_dir / f"{item['id']}_primed.wav", pw_pcm, pw_sr)
                except Exception as exc:
                    print(f"[voice_bench] primed_windows skipped for {item['id']}: {exc}", flush=True)

                # 4. Strategy: per_scene_batch
                b_items = [
                    {"text": s, "out_wav": os.path.join(td, f"{item['id']}_b{i}.wav"), "voice": chosen_voice or None, "ref_audio": ref_audio, "emotion": "neutral", "speed": 1.08}
                    for i, s in enumerate(scenes)
                ]
                GTN.doc_vina_batch(b_items, sr=SR, base_url=srv_url, max_workers=2, acting_style=item["style"], lock_tone=True)
                b_clips = [it["out_wav"] for it in b_items]
                qa_b = VD.audit_program_consistency({"ke": b_clips}, {"ke": scenes}, sr=SR, style=item["style"], ref_embeddings=ref_map)
                qa_b["ref_similarity"] = _mean_ref_similarity(b_clips, ref_emb, sr=SR)
                results.append({"strategy": "per_scene_batch", "script": item["id"], **qa_b})

                # 5. Strategy: continuous_flow_knnvc (Strategy C)
                if vc_ok:
                    vc_ref = ref_audio
                    tmp_vc_ref = None
                    if not vc_ref and b_clips and os.path.isfile(b_clips[0]):
                        vc_ref = b_clips[0]
                        tmp_vc_ref = VD.extract_speaker_embedding(vc_ref)
                    if vc_ref and os.path.isfile(vc_ref):
                        try:
                            vc_pcm = VD.convert_voice_knnvc(pcm, osr, vc_ref, topk=4, max_chunk_s=28.0)
                            vc_clips = _slice_scene_clips(vc_pcm, osr, res["scene_bounds"])
                            eff_ref_emb = ref_emb if ref_emb is not None else tmp_vc_ref
                            eff_ref_map = {"ke": eff_ref_emb} if eff_ref_emb is not None else None
                            qa_vc = VD.audit_program_consistency({"ke": vc_clips}, {"ke": scenes}, sr=osr, style=item["style"], ref_embeddings=eff_ref_map)
                            qa_vc["ref_similarity"] = _mean_ref_similarity(vc_clips, eff_ref_emb, sr=osr)
                            results.append({"strategy": "continuous_flow_knnvc", "script": item["id"], **qa_vc})
                            _write_wav(out_dir / f"{item['id']}_flow_knnvc.wav", vc_pcm, osr)
                        except Exception as exc:
                            print(f"[voice_bench] continuous_flow_knnvc failed for {item['id']}: {exc}", flush=True)
    finally:
        for cid in clone_ids:
            try:
                GTN._http_json(f"{srv_url}/v1/voices/{urllib.parse.quote(cid, safe='')}", method="DELETE", timeout=5.0)
            except Exception:
                pass
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
    return results


def write_report(out_dir: Path, mode: str, results: list[dict[str, Any]]) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = {"mode": mode, "backend": VD.embedding_backend_name(), "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "results": results}
    (out_dir / "report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        f"# Voice Consistency Benchmark (`mode={mode}`, `embed={summary['backend']}`)",
        "",
        "| Strategy | Script | Score | Min Sim | Mean Sim | Ref Sim | F0 Spread | SPS CV | RMS Spread | Status |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|:---:|",
    ]
    for r in results:
        st = "PASS" if r.get("passed") else "FAIL"
        rs = r.get("ref_similarity")
        rs_s = f"{rs:.4f}" if isinstance(rs, (int, float)) else "—"
        lines.append(
            f"| `{r['strategy']}` | `{r['script']}` | **{r['score']}** | {r['min_similarity']:.4f} | {r['mean_similarity']:.4f} | {rs_s} | {r['f0_spread_st']:.2f} st | {r['sps_cv_pct']:.1f}% | {r['rms_spread_db']:.2f} dB | {st} |"
        )
    (out_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("mock", "real"), default="mock")
    ap.add_argument("--voice", default="clone:triet_ly_dem_khuya.wav")
    ap.add_argument("--out", default="bench_out")
    ap.add_argument("--gate", action="store_true")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = run_real_bench(out_dir, args.voice) if args.mode == "real" else run_mock_bench(out_dir)
    summary = write_report(out_dir, args.mode, results)
    print((out_dir / "report.md").read_text(encoding="utf-8"))

    if args.gate:
        primary = [r for r in results if r["strategy"] in ("continuous_flow", "primed_windows")]
        failed = [r for r in primary if not r.get("passed")]
        if failed:
            print(f"VOICE_BENCH_GATE_FAILED: {len(failed)} run(s) below threshold", file=sys.stderr)
            sys.exit(1)
        print("VOICE_BENCH_GATE_OK")


if __name__ == "__main__":
    main()
