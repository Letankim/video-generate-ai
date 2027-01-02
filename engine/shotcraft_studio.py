# -*- coding: utf-8 -*-
"""ShotCraft Motion Studio — Programmatic 124-shot Remotion-inspired HTML5/CSS3D/SVG/Canvas Video Engine.

Features:
- Parses structured Vietnamese ShotCraft scripts (header metadata + 124 shot recipe IDs across 10 archetypes).
- 100% 0đ Expressive Vietnamese Voiceover powered by `giong_tu_nhien.py` (`expressive_viral` default style,
  real human paralinguistic WAV cues, stutter support, Vietnamese-English pronunciation dictionary, and
  automatic alternating Male/Female dialogue voices when `Tên A:` / `Tên B:` lines are detected).
- Beat-synced BGM + subtle UI motion SFX + per-frame RMS audio envelope driving live waveform/pulse graphics.
- 10 dedicated visual archetype renderers (`opening_hero`, `camera_3d_stage`, `ui_card_deck`, `interaction_live`,
  `data_metrics`, `kinetic_typo`, `rhythm_grid`, `fx_hud_stage`, `dialogue_chat`, `outro_lockup`) + 5 crisp
  inter-scene ShotCraft transitions (`whip_pan`, `iris_circle`, `card_flip`, `mask_wipe`, `flash_cut`).
- Clean subtitles with ALL `[...]` emotion tags stripped from display text.
- Supports `--phan <work_dir> <start_f> <end_f>` parallel Chromium rendering & `_frames` proof capture.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path
from typing import Any

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import giong_tu_nhien as GTN  # noqa: E402
import io_standard as IO  # noqa: E402

SR = 44100
FPS = 30
CATALOG_PATH = os.path.join(HERE, "shotcraft_catalog.json")
NHAC_DIR = os.path.join(HERE, "assets", "nhac")
FONTS_DIR = os.path.join(HERE, "assets", "fonts")


def log(*args: Any) -> None:
    print(*args, flush=True)


def _find_ffmpeg() -> str:
    env_ff = os.environ.get("FFMPEG")
    if env_ff and os.path.isfile(env_ff):
        return env_ff
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    cand = (
        Path(HERE).parent.parent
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
    return "ffmpeg"


FF = _find_ffmpeg()


def load_catalog() -> dict[str, Any]:
    with open(CATALOG_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _read_wav_mono(path: str) -> tuple[np.ndarray, int]:
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    else:
        arr = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    if nch > 1:
        arr = arr.reshape(-1, nch).mean(axis=1)
    return arr, sr


def _write_wav_stereo(path: str, left: np.ndarray, right: np.ndarray, sr: int = SR) -> None:
    n = min(len(left), len(right))
    inter = np.empty(n * 2, dtype=np.float32)
    inter[0::2] = np.clip(np.nan_to_num(left[:n], nan=0.0, posinf=0.0, neginf=0.0), -0.97, 0.97)
    inter[1::2] = np.clip(np.nan_to_num(right[:n], nan=0.0, posinf=0.0, neginf=0.0), -0.97, 0.97)
    pcm = (inter * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _synth_ui_sfx(kind: str, sr: int = SR) -> np.ndarray:
    """Subtle clean procedural UI motion SFX (whoosh / pop / shutter)."""
    rng = np.random.default_rng(7 if kind == "whoosh" else 19)
    if kind == "whoosh":
        n = int(0.28 * sr)
        t = np.linspace(0, 1, n, dtype=np.float32)
        env = np.maximum(0.0, np.sin(math.pi * t)) ** 1.8
        noise = rng.standard_normal(n).astype(np.float32)
        # Soft silk low-pass whoosh
        kernel = np.ones(29, dtype=np.float32) / 29.0
        sig = np.convolve(noise, kernel, mode="same") * env * 0.08
        return sig
    if kind == "pop":
        n = int(0.09 * sr)
        t = np.arange(n, dtype=np.float32) / sr
        freq = 360.0 + 520.0 * np.exp(-32.0 * t)
        phase = 2.0 * math.pi * np.cumsum(freq) / sr
        env = np.exp(-30.0 * t) * np.clip(t / 0.004, 0, 1)
        return (np.sin(phase) * env * 0.13).astype(np.float32)
    # shutter
    n = int(0.11 * sr)
    t = np.arange(n, dtype=np.float32) / sr
    noise = rng.standard_normal(n).astype(np.float32)
    env = np.exp(-42.0 * t) + 0.55 * np.exp(-55.0 * np.maximum(0.0, t - 0.035)) * (t >= 0.035)
    return (noise * env * 0.09).astype(np.float32)


def parse_shotcraft_script(script: str, job: dict[str, Any] | None = None) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    job = job or {}
    cat = load_catalog()
    shots_map = {s["id"]: s for s in cat["shots"]}
    themes_map = {t["id"]: t for t in cat["themes"]}
    bgs_list = [b["id"] for b in cat.get("backgrounds", [])] or ["grid_drift"]
    bgs_set = set(bgs_list)
    motions_list = [m["id"] for m in cat.get("motions", [])] or ["spring_punch"]
    motions_set = set(motions_list)

    meta: dict[str, Any] = {
        "title": GTN.strip_vina_tags(str(job.get("title") or "Video ShotCraft Studio Pro")),
        "brand": GTN.strip_vina_tags(str(job.get("brand") or "")),
        "theme_id": str(job.get("theme_id") or "midnight_saas").strip(),
        "bg_id": str(job.get("bg_id") or "auto").strip(),
        "motion_id": str(job.get("motion_id") or "auto").strip(),
        "music": str(job.get("nhac") or "cong_nghe").strip(),
        "khung": "ngang" if str(job.get("khung") or "doc").strip() == "ngang" else "doc",
        "transition": str(job.get("transition") or "auto").strip(),
        "show_brand": job.get("show_brand", True) is not False,
    }
    scenes: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None

    def _flush() -> None:
        nonlocal cur
        if cur is None:
            return
        body = "\n".join(cur["_lines"]).strip()
        cur["raw_text"] = body
        turns = GTN.parse_dialogue_turns(body)
        if turns:
            cur["is_dialogue"] = True
            cur["turns"] = [
                {"speaker": sp, "text": txt, "clean": GTN.strip_vina_tags(txt)}
                for sp, txt in turns
            ]
            cur["clean_say"] = " ".join(f"{t['speaker']}: {t['clean']}" for t in cur["turns"])
        else:
            cur["is_dialogue"] = False
            cur["turns"] = [{"speaker": "", "text": body, "clean": GTN.strip_vina_tags(body)}]
            cur["clean_say"] = GTN.strip_vina_tags(body)
        cur.pop("_lines", None)
        if cur["clean_say"] or cur["headline"]:
            scenes.append(cur)
        cur = None

    for raw_ln in str(script or "").splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        up = ln.upper()
        if cur is None:
            if up.startswith(("TIÊU ĐỀ:", "TIEU DE:")):
                meta["title"] = GTN.strip_vina_tags(ln.split(":", 1)[1]) or meta["title"]
                continue
            if up.startswith(("THƯƠNG HIỆU:", "THUONG HIEU:", "KÊNH:", "KENH:")):
                meta["brand"] = GTN.strip_vina_tags(ln.split(":", 1)[1]) or meta["brand"]
                continue
            if up.startswith(("PHONG CÁCH:", "PHONG CACH:", "MÀU:", "MAU:", "THEME:")):
                tid = ln.split(":", 1)[1].strip().lower()
                if tid in themes_map:
                    meta["theme_id"] = tid
                continue
            if up.startswith(("NHẠC:", "NHAC:")):
                meta["music"] = ln.split(":", 1)[1].strip().lower() or meta["music"]
                continue
            if up.startswith("KHUNG:"):
                kv = ln.split(":", 1)[1].strip().lower()
                meta["khung"] = "ngang" if kv in ("ngang", "16:9", "landscape") else "doc"
                continue
            if up.startswith(("CHUYỂN CẢNH:", "CHUYEN CANH:")):
                meta["transition"] = ln.split(":", 1)[1].strip().lower() or "auto"
                continue

        if up.startswith(("CẢNH:", "CANH:")):
            _flush()
            spec_str = ln.split(":", 1)[1].strip()
            parts = [p.strip() for p in spec_str.split("|") if p.strip()]
            composite_raw = parts[0].lower() if parts else "spotlight-hero-card"
            segs = [x.strip() for x in composite_raw.split("__") if x.strip()]
            raw_shot_id = segs[0] if segs else "spotlight-hero-card"
            sc_bg_override = segs[1] if len(segs) >= 2 and segs[1] in bgs_set else ""
            sc_motion_override = segs[2] if len(segs) >= 3 and segs[2] in motions_set else ""
            sc_theme_override = segs[3] if len(segs) >= 4 and segs[3] in themes_map else ""
            shot_meta = shots_map.get(raw_shot_id) or next(
                (s for s in cat["shots"] if raw_shot_id in s["id"]),
                shots_map.get("spotlight-hero-card", cat["shots"][0]),
            )
            fields: dict[str, str] = {
                "badge": shot_meta["category_label"].split("(")[0].strip().upper(),
                "headline": shot_meta["title"],
                "metric": "",
                "tags": "",
                "subtext": "",
            }
            for kv in parts[1:]:
                if ":" not in kv:
                    continue
                k, v = kv.split(":", 1)
                kl = k.strip().lower()
                vv = v.strip()
                if kl in ("nhãn", "nhan", "badge", "tag"):
                    fields["badge"] = GTN.strip_vina_tags(vv)
                elif kl in ("tiêu đề", "tieu de", "headline", "title"):
                    fields["headline"] = GTN.strip_vina_tags(vv)
                elif kl in ("số liệu", "so lieu", "metric", "stat", "số", "so"):
                    fields["metric"] = GTN.strip_vina_tags(vv)
                elif kl in ("thẻ", "the", "tags", "chips", "điểm", "diem"):
                    fields["tags"] = "; ".join(GTN.strip_vina_tags(x) for x in vv.split(";") if GTN.strip_vina_tags(x))
                elif kl in ("phụ đề phụ", "subtext", "mô tả", "mo ta", "desc"):
                    fields["subtext"] = GTN.strip_vina_tags(vv)
                elif kl in ("nền", "nen", "bg") and vv.lower() in bgs_set:
                    sc_bg_override = vv.lower()
                elif kl in ("chuyển động", "chuyen dong", "motion") and vv.lower() in motions_set:
                    sc_motion_override = vv.lower()
                elif kl in ("màu", "mau", "theme") and vv.lower() in themes_map:
                    sc_theme_override = vv.lower()
            sc_idx_est = len(scenes)
            eff_bg = sc_bg_override or (meta["bg_id"] if meta["bg_id"] in bgs_set else bgs_list[sc_idx_est % len(bgs_list)])
            eff_motion = sc_motion_override or (meta["motion_id"] if meta["motion_id"] in motions_set else motions_list[sc_idx_est % len(motions_list)])
            eff_theme_id = sc_theme_override or meta["theme_id"]
            cur = {
                "shot_id": shot_meta["id"],
                "shot_title": shot_meta["title"],
                "category": shot_meta["category"],
                "archetype": shot_meta["archetype"],
                "transition": shot_meta["transition"] if meta["transition"] == "auto" else meta["transition"],
                "bg_id": eff_bg,
                "motion_id": eff_motion,
                "theme_id": eff_theme_id,
                "theme": themes_map.get(eff_theme_id, themes_map.get(meta["theme_id"], cat["themes"][0])),
                "badge": fields["badge"],
                "headline": fields["headline"],
                "metric": fields["metric"],
                "chips": [c.strip() for c in re.split(r"[;]", fields["tags"]) if c.strip()][:4],
                "subtext": fields["subtext"],
                "_lines": [],
            }
            continue

        if cur is None:
            # Implicit single scene if user typed plain lines
            shot_meta = shots_map.get("spotlight-hero-card", cat["shots"][0])
            cur = {
                "shot_id": shot_meta["id"],
                "shot_title": shot_meta["title"],
                "category": shot_meta["category"],
                "archetype": shot_meta["archetype"],
                "transition": shot_meta["transition"],
                "bg_id": bgs_list[0],
                "motion_id": motions_list[0],
                "theme_id": meta["theme_id"],
                "theme": themes_map.get(meta["theme_id"], cat["themes"][0]),
                "badge": "",
                "headline": meta["title"],
                "metric": "",
                "chips": [],
                "subtext": "",
                "_lines": [],
            }
        cur["_lines"].append(ln)

    _flush()
    meta["theme"] = themes_map.get(meta["theme_id"], cat["themes"][0])
    # Keep chips strictly content-driven (never inject generic tech/video boilerplate)
    for s in scenes:
        if not isinstance(s.get("chips"), list):
            s["chips"] = []
        if not s["subtext"]:
            s["subtext"] = s["clean_say"][:92] + ("…" if len(s["clean_say"]) > 92 else "")
    return meta, scenes


def _pick_speaker_voice(speaker: str, idx: int, base_voice: str) -> str:
    low = speaker.lower()
    is_fem = any(h in low for h in ("lan", "linh", "mai", "vy", "hà", "ha", "ngọc", "thảo", "cô", "chị", "nữ", "vợ", "em gái"))
    is_male = any(h in low for h in ("hùng", "minh", "nam", "tuấn", "anh", "sếp", "bố", "chồng", "hoàng", "khôi"))
    if base_voice.startswith("edge:"):
        if is_fem:
            return "vi-VN-HoaiMyNeural"
        if is_male:
            return "vi-VN-NamMinhNeural"
        return "vi-VN-HoaiMyNeural" if idx % 2 == 1 else "vi-VN-NamMinhNeural"
    if is_fem:
        return "vi-VN-HoaiMyNeural"
    if is_male:
        return "vi-VN-NamMinhNeural"
    return "vi-VN-HoaiMyNeural" if idx % 2 == 1 else "vi-VN-NamMinhNeural"


def _synth_scene_wavs(scenes: list[dict[str, Any]], job: dict[str, Any], work: str) -> tuple[list[str], list[float]]:
    """Synthesize expressive 0đ Vietnamese voiceover for each scene (silent stub supported for offline `_dry_audio`)."""
    os.makedirs(work, exist_ok=True)
    voice_raw = str(job.get("voice") or "edge:vi-VN-NamMinhNeural").strip()
    voice_style = str(job.get("voice_style") or "expressive_viral").strip()
    speed = float(job.get("toc_do") or 1.0)
    dry_audio = bool(job.get("_dry_audio", False))

    if dry_audio:
        wavs: list[str] = []
        durs: list[float] = []
        for i, sc in enumerate(scenes):
            dur = max(2.2, min(6.0, len(sc["clean_say"].split()) * 0.28 + 1.0))
            wp = os.path.join(work, f"sc_{i:02d}.wav")
            n = int(dur * SR)
            t = np.arange(n, dtype=np.float32) / SR
            env = np.clip(np.sin(2.0 * math.pi * 1.4 * t), 0.15, 1.0) * 0.05
            sig = np.sin(2.0 * math.pi * 220.0 * t) * env
            _write_wav_stereo(wp, sig, sig, SR)
            wavs.append(wp)
            durs.append(dur)
        return wavs, durs

    items: list[dict[str, Any]] = []
    turn_map: list[list[int]] = []
    speaker_order: list[str] = []

    for i, sc in enumerate(scenes):
        indices: list[int] = []
        for ti, turn in enumerate(sc["turns"]):
            sp = turn["speaker"] or "_narrator"
            if sp not in speaker_order:
                speaker_order.append(sp)
            sp_idx = speaker_order.index(sp)
            wp = os.path.join(work, f"sc_{i:02d}_t{ti:02d}.wav")
            v_id = (
                _pick_speaker_voice(turn["speaker"], sp_idx, voice_raw)
                if sc["is_dialogue"]
                else (
                    voice_raw[5:]
                    if voice_raw.startswith("edge:")
                    else ("vi-VN-HoaiMyNeural" if "HoaiMy" in voice_raw else "vi-VN-NamMinhNeural")
                )
            )
            items.append({
                "text": turn["text"],
                "out_wav": wp,
                "voice": v_id,
                "emotion": "neutral",
                "speed": speed,
                "style": voice_style,
            })
            indices.append(len(items) - 1)
        turn_map.append(indices)

    strict_lock = job.get("strict_voice_lock", True) is not False
    is_single_narrator = strict_lock and (not any(sc["is_dialogue"] for sc in scenes))
    used_vina = False
    if voice_raw.startswith(("vina:", "clone:")) and hasattr(GTN, "doc_vina_batch"):
        try:
            GTN.doc_vina_batch(items, ff=FF, sr=SR, acting_style=voice_style, lock_tone=is_single_narrator)
            used_vina = any(os.path.isfile(it["out_wav"]) and os.path.getsize(it["out_wav"]) > 256 for it in items)
        except Exception as v_exc:
            log("Vina-TTS không khả dụng, tự động chuyển sang Edge Neural 0đ:", v_exc)

    if not used_vina:
        try:
            GTN.doc_edge_tts_batch(items, ff=FF, sr=SR, concurrency=6, acting_style=voice_style, lock_tone=is_single_narrator)
        except Exception as exc:
            log("ERROR: Edge-TTS batch thất bại:", exc)
            raise

    scene_wavs: list[str] = []
    scene_durs: list[float] = []
    gap = np.zeros(int(0.16 * SR), dtype=np.float32)

    for i, indices in enumerate(turn_map):
        chunks: list[np.ndarray] = []
        for idx_it in indices:
            wp = items[idx_it]["out_wav"]
            if os.path.isfile(wp):
                arr, w_sr = _read_wav_mono(wp)
                if w_sr != SR and arr.size > 0:
                    from scipy.signal import resample_poly

                    g = math.gcd(int(w_sr), SR)
                    arr = resample_poly(arr, SR // g, int(w_sr) // g).astype(np.float32)
                if chunks:
                    chunks.append(gap)
                chunks.append(arr)
        full = np.concatenate(chunks) if chunks else np.zeros(int(2.2 * SR), dtype=np.float32)
        out_wp = os.path.join(work, f"scene_{i:02d}.wav")
        _write_wav_stereo(out_wp, full, full, SR)
        scene_wavs.append(out_wp)
        scene_durs.append(max(2.0, full.size / float(SR)))

    return scene_wavs, scene_durs


def _mix_audio(
    scenes: list[dict[str, Any]],
    wavs: list[str],
    total_sec: float,
    music_key: str,
    music_vol_pct: float,
    work: str,
) -> tuple[str, list[float]]:
    n_total = int(math.ceil(total_sec * SR))
    vo_buf = np.zeros(n_total, dtype=np.float32)
    sfx_buf = np.zeros(n_total, dtype=np.float32)
    whoosh = _synth_ui_sfx("whoosh", SR)
    pop = _synth_ui_sfx("pop", SR)

    for i, (sc, wp) in enumerate(zip(scenes, wavs)):
        if not os.path.isfile(wp):
            continue
        arr, w_sr = _read_wav_mono(wp)
        if w_sr != SR and arr.size > 0:
            from scipy.signal import resample_poly

            g = math.gcd(int(w_sr), SR)
            arr = resample_poly(arr, SR // g, int(w_sr) // g).astype(np.float32)
        p0 = int(sc["t0"] * SR)
        p1 = min(n_total, p0 + arr.size)
        if p1 > p0:
            vo_buf[p0:p1] += arr[: p1 - p0]
        # Subtle silk transition whoosh on scene cut
        if i > 0:
            s0 = max(0, p0 - int(0.10 * SR))
            s1 = min(n_total, s0 + whoosh.size)
            sfx_buf[s0:s1] += whoosh[: s1 - s0] * 0.42
        else:
            sh = _synth_ui_sfx("shutter", SR)
            s1 = min(n_total, p0 + sh.size)
            sfx_buf[p0:s1] += sh[: s1 - p0] * 0.38

    # Per-frame voice envelope (30 fps) for live waveform & pulse animations
    n_frames = max(1, int(math.ceil(total_sec * FPS)))
    hop = max(1, SR // FPS)
    env: list[float] = []
    for fi in range(n_frames):
        seg = vo_buf[fi * hop : (fi + 1) * hop]
        rms = float(np.sqrt(np.mean(seg * seg) + 1e-12)) if seg.size else 0.0
        env.append(round(min(1.0, rms * 5.2), 3))

    # Optional BGM track with sidechain ducking
    bgm_l = np.zeros(n_total, dtype=np.float32)
    bgm_r = np.zeros(n_total, dtype=np.float32)
    if music_key and music_key not in ("tat", "off", "none") and music_vol_pct > 0:
        cand = os.path.join(NHAC_DIR, f"{music_key}.m4a")
        if not os.path.isfile(cand):
            cand = os.path.join(NHAC_DIR, "cong_nghe.m4a")
        if os.path.isfile(cand):
            tmp_bgm = os.path.join(work, "_bgm.wav")
            subprocess.run(
                [FF, "-y", "-v", "error", "-stream_loop", "-1", "-i", cand, "-t", f"{total_sec + 0.5:.2f}",
                 "-ac", "2", "-ar", str(SR), tmp_bgm],
                check=False,
            )
            if os.path.isfile(tmp_bgm):
                with wave.open(tmp_bgm, "rb") as wf:
                    raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
                if raw.size >= 2:
                    bl = raw[0::2]
                    br = raw[1::2]
                    ln = min(n_total, bl.size)
                    vol = (float(music_vol_pct) / 100.0) * 0.24
                    # Smooth ducking envelope based on voice activity
                    vo_abs = np.abs(vo_buf[:ln])
                    win = max(64, SR // 12)
                    act = np.convolve(vo_abs, np.ones(win, np.float32) / win, mode="same")
                    duck = np.where(act > 0.02, 0.34, 1.0).astype(np.float32)
                    duck = np.convolve(duck, np.ones(win, np.float32) / win, mode="same")
                    bgm_l[:ln] = bl[:ln] * vol * duck
                    bgm_r[:ln] = br[:ln] * vol * duck

    out_l = np.tanh((vo_buf + sfx_buf + bgm_l) * 1.08) * 0.94
    out_r = np.tanh((vo_buf + sfx_buf + bgm_r) * 1.08) * 0.94
    mix_path = os.path.join(work, "mix.wav")
    _write_wav_stereo(mix_path, out_l, out_r, SR)
    return mix_path, env


def _build_html_doc(meta: dict[str, Any], scenes: list[dict[str, Any]], W: int, H: int, env: list[float]) -> str:
    import shotcraft_renderer as SCR

    return SCR.build_shotcraft_html(meta, scenes, W, H, env, fps=FPS)

def _render_chunk(work: str, a_i: int, b_i: int) -> None:
    from playwright.sync_api import sync_playwright

    cm = json.load(open(os.path.join(work, "chunk_meta.json"), encoding="utf-8"))
    out_c = os.path.join(work, f"chunk_{a_i:06d}_{b_i:06d}.mp4")
    tmp_c = out_c + ".t.mp4"
    extra_in, filter_args = IO.ffmpeg_wm_filter(cm["wm_info"], video_idx=0, wm_idx=1)

    with sync_playwright() as p:
        try:
            br = p.chromium.launch(args=["--allow-file-access-from-files"])
        except Exception:
            br = p.chromium.launch(args=["--allow-file-access-from-files"], channel="chrome")
        pg = br.new_page(viewport={"width": cm["W"], "height": cm["H"]})
        pg.goto(Path(cm["html_path"]).resolve().as_uri(), wait_until="load")
        ff = subprocess.Popen(
            [
                FF, "-v", "error", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(cm["FPS"]),
                "-i", "-", *extra_in, *filter_args,
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-preset", "veryfast", "-crf", "18",
                tmp_c,
            ],
            stdin=subprocess.PIPE,
        )
        for fi in range(a_i, b_i):
            pg.evaluate(f"window.renderAt({fi / float(cm['FPS']):.3f})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        rc = ff.wait()
        br.close()
    assert rc == 0, f"FFmpeg lỗi khi dựng chunk {a_i}-{b_i}"
    os.replace(tmp_c, out_c)


def render_shotcraft(job: dict[str, Any], outdir: str) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright

    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, "_sc_work")
    os.makedirs(work, exist_ok=True)

    meta, scenes = parse_shotcraft_script(job.get("script", ""), job)
    if not scenes:
        raise ValueError("Kịch bản ShotCraft chưa có cảnh hợp lệ (cần ít nhất 1 dòng CẢNH: ...).")

    W, H = (1920, 1080) if meta["khung"] == "ngang" else (1080, 1920)
    log(f"ShotCraft Studio: {meta['title']} | {len(scenes)} cảnh | {W}x{H} | theme={meta['theme_id']}")

    wavs, durs = _synth_scene_wavs(scenes, job, work)
    scene_gap = 0.25
    t_cur = 0.0
    for i, (sc, dur) in enumerate(zip(scenes, durs)):
        sc["idx"] = i
        sc["t0"] = round(t_cur, 3)
        sc["dur"] = round(max(2.2, dur), 3)
        sc["t1"] = round(t_cur + sc["dur"] + scene_gap, 3)
        t_cur = sc["t1"]

    total = max(2.5, t_cur + 0.5)
    mix_wav, voice_env = _mix_audio(scenes, wavs, total, meta["music"], float(job.get("nhac_vol", 45)), work)

    html_doc = _build_html_doc(meta, scenes, W, H, env=voice_env)
    html_path = os.path.join(work, "index.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html_doc)

    only = job.get("_frames")
    n_frames = int(total * FPS)

    with sync_playwright() as p:
        try:
            br = p.chromium.launch(args=["--allow-file-access-from-files"])
        except Exception:
            br = p.chromium.launch(args=["--allow-file-access-from-files"], channel="chrome")
        pg = br.new_page(viewport={"width": W, "height": H})
        errs: list[str] = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(Path(html_path).resolve().as_uri(), wait_until="load")
        pg.wait_for_timeout(120)
        if errs:
            raise RuntimeError(f"Lỗi render HTML ShotCraft: {errs[0][:300]}")

        if only:
            saved: list[str] = []
            for fi in only:
                tm = max(0.0, min(total - 0.05, float(fi) / float(FPS)))
                pg.evaluate(f"window.renderAt({tm:.3f})")
                fp = os.path.join(outdir, f"proof_{int(fi):04d}.jpg")
                pg.screenshot(path=fp, type="jpeg", quality=92)
                saved.append(fp)
            br.close()
            return {"ok": True, "loai": "shotcraft", "proofs": saved, "seconds": round(total, 2)}

        # Cover thumbnail
        t_bia = min(1.6, max(0.5, total * 0.12))
        pg.evaluate(f"window.renderAt({t_bia:.3f})")
        tmp_bia = os.path.join(work, "cover_raw.png")
        bia_out = os.path.join(outdir, "bia.jpg")
        pg.screenshot(path=tmp_bia, type="png")
        try:
            import thumbnail_pro as TH

            TH.generate_pro_thumbnail(
                tmp_bia,
                bia_out,
                engine="shotcraft",
                title=meta["title"],
                script=job.get("script", ""),
                width=W,
                height=H,
                show_brand=bool(meta.get("show_brand", True)),
                brand_label=meta["brand"],
                watermark=job.get("watermark"),
            )
        except Exception as _bia_err:
            log("Fallback thumbnail ShotCraft:", _bia_err)
            pg.screenshot(path=bia_out, type="jpeg", quality=92)

        wm_info = IO.prepare_watermark_overlay(job.get("watermark"), W, H, os.path.join(work, "wm_overlay.png"))
        vid_tmp = os.path.join(work, "vid.mp4")

        if n_frames <= 120:
            extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=1)
            ff = subprocess.Popen(
                [
                    FF, "-v", "error", "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS),
                    "-i", "-", *extra_in, *filter_args,
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-preset", "veryfast", "-crf", "18",
                    vid_tmp,
                ],
                stdin=subprocess.PIPE,
            )
            for fi in range(n_frames):
                pg.evaluate(f"window.renderAt({fi / float(FPS):.3f})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            assert ff.wait() == 0, "Lỗi FFmpeg khi đóng gói MP4 ShotCraft"
            br.close()
        else:
            br.close()
            json.dump(
                {"html_path": html_path, "W": W, "H": H, "FPS": FPS, "wm_info": wm_info},
                open(os.path.join(work, "chunk_meta.json"), "w", encoding="utf-8"),
                ensure_ascii=False,
            )
            may = max(2, min(4, os.cpu_count() or 2))
            khuc = max(120, -(-n_frames // (may * 2)))
            viec = [(a_i, min(n_frames, a_i + khuc)) for a_i in range(0, n_frames, khuc)]
            log(f"  Dựng song song {len(viec)} khúc ShotCraft trên {may} tiến trình Chromium...")
            chay: list[subprocess.Popen] = []
            t_par = time.time()
            while viec or chay:
                while viec and len(chay) < may:
                    a_i, b_i = viec.pop(0)
                    chay.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), "--phan", work, str(a_i), str(b_i)]))
                time.sleep(0.5)
                for proc in chay[:]:
                    if proc.poll() is not None:
                        chay.remove(proc)
                        if proc.returncode != 0:
                            for rem in chay:
                                rem.terminate()
                            raise RuntimeError("Lỗi khi dựng hình ShotCraft song song")
                        log(f"  còn {len(viec) + len(chay)} khúc ({time.time() - t_par:.0f}s)")
            chunks = sorted(f for f in os.listdir(work) if f.startswith("chunk_") and f.endswith(".mp4") and not f.endswith(".t.mp4"))
            list_f = os.path.join(work, "chunks.txt")
            with open(list_f, "w", encoding="utf-8") as fh:
                fh.write("".join(f"file '{fn}'\n" for fn in chunks))
            subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_f, "-c", "copy", vid_tmp], check=True)

    out_mp4 = os.path.join(outdir, "video.mp4")
    subprocess.run(
        [
            FF, "-y", "-v", "error",
            "-i", vid_tmp, "-i", mix_wav,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
            "-movflags", "+faststart",
            out_mp4,
        ],
        check=True,
    )
    voice_qa = None
    try:
        import voice_director as VD
        _sc_clips = [wp for wp in wavs if os.path.isfile(wp)]
        _sc_texts = [" ".join(t["text"] for t in sc.get("turns", [])) for sc in scenes]
        if _sc_clips:
            voice_qa = VD.audit_program_consistency({"narrator": _sc_clips}, {"narrator": _sc_texts}, sr=SR, style=str(job.get("voice_style") or "expressive_viral"))
            voice_qa["strict_lock"] = bool(job.get("strict_voice_lock", True) is not False)
            log(f"[ShotCraft QA] score={voice_qa['score']}/100 sim_min={voice_qa['min_similarity']:.3f} f0={voice_qa['f0_spread_st']:.2f}st rms={voice_qa['rms_spread_db']:.2f}dB")
    except Exception as _qa_err:
        log("[ShotCraft QA] bỏ qua:", _qa_err)

    info = {
        "ok": True,
        "loai": "shotcraft",
        "id": str(job.get("id") or ""),
        "title": meta["title"],
        "khung": meta["khung"],
        "theme_id": meta["theme_id"],
        "scenes": len(scenes),
        "seconds": round(total, 1),
        "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        **({"voice_qa": voice_qa} if voice_qa else {}),
    }
    with open(os.path.join(outdir, "info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=2)
    return info


def main() -> int:
    if len(sys.argv) >= 5 and sys.argv[1] == "--phan":
        _render_chunk(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
        return 0
    if len(sys.argv) < 3:
        print("Usage: python engine/shotcraft_studio.py job.json outdir", file=sys.stderr)
        return 2
    job_path, outdir = sys.argv[1], sys.argv[2]
    job = json.load(open(job_path, "r", encoding="utf-8"))
    try:
        info = render_shotcraft(job, outdir)
        log("SHOTCRAFT_DONE:", json.dumps(info, ensure_ascii=False))
        return 0
    except Exception as exc:
        os.makedirs(outdir, exist_ok=True)
        err_info = {"ok": False, "loai": "shotcraft", "error": str(exc)[:500]}
        with open(os.path.join(outdir, "info.json"), "w", encoding="utf-8") as fh:
            json.dump(err_info, fh, ensure_ascii=False, indent=2)
        log("SHOTCRAFT_ERR:", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
