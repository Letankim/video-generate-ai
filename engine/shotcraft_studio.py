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
        # Soft moving low-pass feel
        kernel = np.ones(19, dtype=np.float32) / 19.0
        sig = np.convolve(noise, kernel, mode="same") * env * 0.14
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
        "title": str(job.get("title") or "Video ShotCraft Studio Pro").strip(),
        "brand": str(job.get("brand") or "STUDIO PRO").strip(),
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
                meta["title"] = ln.split(":", 1)[1].strip() or meta["title"]
                continue
            if up.startswith(("THƯƠNG HIỆU:", "THUONG HIEU:", "KÊNH:", "KENH:")):
                meta["brand"] = ln.split(":", 1)[1].strip() or meta["brand"]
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
                    fields["badge"] = vv
                elif kl in ("tiêu đề", "tieu de", "headline", "title"):
                    fields["headline"] = vv
                elif kl in ("số liệu", "so lieu", "metric", "stat", "số", "so"):
                    fields["metric"] = vv
                elif kl in ("thẻ", "the", "tags", "chips", "điểm", "diem"):
                    fields["tags"] = vv
                elif kl in ("phụ đề phụ", "subtext", "mô tả", "mo ta", "desc"):
                    fields["subtext"] = vv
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
                "badge": "STUDIO PRO",
                "headline": meta["title"],
                "metric": "",
                "chips": [],
                "subtext": "",
                "_lines": [],
            }
        cur["_lines"].append(ln)

    _flush()
    meta["theme"] = themes_map.get(meta["theme_id"], cat["themes"][0])
    # Fallback default chips if omitted
    for s in scenes:
        if not s["chips"]:
            s["chips"] = ["30 FPS", s["category"].upper().replace("_", " "), "STUDIO PRO"]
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
            sp = turn["speaker"] or f"_narr_{i}"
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

    used_vina = False
    if voice_raw.startswith(("vina:", "clone:")) and hasattr(GTN, "doc_vina_batch"):
        try:
            GTN.doc_vina_batch(items, ff=FF, sr=SR, acting_style=voice_style, lock_tone=False)
            used_vina = any(os.path.isfile(it["out_wav"]) and os.path.getsize(it["out_wav"]) > 256 for it in items)
        except Exception as v_exc:
            log("Vina-TTS không khả dụng, tự động chuyển sang Edge Neural 0đ:", v_exc)

    if not used_vina:
        try:
            GTN.doc_edge_tts_batch(items, ff=FF, sr=SR, concurrency=6, acting_style=voice_style, lock_tone=False)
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
        # Subtle transition whoosh on scene cut
        if i > 0:
            s0 = max(0, p0 - int(0.10 * SR))
            s1 = min(n_total, s0 + whoosh.size)
            sfx_buf[s0:s1] += whoosh[: s1 - s0] * 0.65
        else:
            s1 = min(n_total, p0 + pop.size)
            sfx_buf[p0:s1] += pop[: s1 - p0] * 0.70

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
    theme = meta["theme"]
    font_uri = ""
    mont_fp = os.path.join(FONTS_DIR, "Montserrat.ttf")
    if os.path.isfile(mont_fp):
        font_uri = Path(mont_fp).resolve().as_uri()
    is_vert = H > W
    data_json = json.dumps({"meta": meta, "scenes": scenes, "W": W, "H": H, "isVert": is_vert, "env": env, "fps": FPS}, ensure_ascii=False)

    font_face = (
        f"@font-face {{ font-family: 'SCFont'; src: url('{font_uri}') format('truetype'); font-weight: 100 900; }}"
        if font_uri
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<style>
{font_face}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {W}px; height: {H}px; overflow: hidden;
  font-family: 'SCFont', 'Segoe UI', Arial, sans-serif;
  background: {theme['bg']}; color: {theme['fg']};
}}
#stage {{
  position: relative; width: {W}px; height: {H}px; overflow: hidden;
  background:
    radial-gradient(1200px 900px at 18% 12%, {theme['accent']}22, transparent 58%),
    radial-gradient(1000px 800px at 85% 88%, {theme['accent2']}20, transparent 56%),
    linear-gradient(155deg, {theme['bg']}, {theme['bg2']});
}}
.grid-bg {{
  position: absolute; inset: 0; pointer-events: none; opacity: {0.16 if theme['light'] else 0.14};
  background-image:
    linear-gradient(to right, {theme['border']} 1px, transparent 1px),
    linear-gradient(to bottom, {theme['border']} 1px, transparent 1px);
  background-size: 64px 64px;
}}
#brand-bar {{
  position: absolute; top: {44 if is_vert else 32}px; left: {52 if is_vert else 64}px; right: {52 if is_vert else 64}px;
  display: flex; justify-content: space-between; align-items: center; z-index: 40;
}}
.brand-pill {{
  display: inline-flex; align-items: center; gap: 10px;
  padding: 10px 18px; border-radius: 999px;
  background: {theme['surface']}E8; border: 1.5px solid {theme['border']};
  font-size: {22 if is_vert else 18}px; font-weight: 800; letter-spacing: 0.8px; color: {theme['fg']};
  box-shadow: 0 10px 30px rgba(0,0,0,{0.06 if theme['light'] else 0.35});
}}
.dot-live {{
  width: 11px; height: 11px; border-radius: 999px; background: {theme['accent']};
  box-shadow: 0 0 14px {theme['accent']};
}}
.prog-dots {{ display: flex; gap: 8px; align-items: center; }}
.p-dot {{ height: 8px; border-radius: 999px; background: {theme['border']}; transition: none; }}
#scene-wrap {{
  position: absolute; inset: 0; perspective: 1400px; transform-style: preserve-3d;
  display: flex; align-items: center; justify-content: center;
}}
.card-surface {{
  background: {theme['surface']}; border: 2px solid {theme['border']};
  border-radius: 28px;
  box-shadow: 0 32px 80px rgba(0,0,0,{0.11 if theme['light'] else 0.52});
}}
#subtitle-box {{
  position: absolute; left: {48 if is_vert else 120}px; right: {48 if is_vert else 120}px;
  bottom: {160 if is_vert else 46}px; z-index: 50;
  display: flex; justify-content: center; pointer-events: none;
}}
.sub-pill {{
  max-width: 100%; padding: {16 if is_vert else 12}px {28 if is_vert else 26}px; border-radius: 20px;
  background: {'rgba(15,23,42,0.88)' if theme['light'] else 'rgba(9,13,22,0.86)'};
  border: 1.5px solid {theme['accent']}66;
  color: #F8FAFC; font-size: {34 if is_vert else 28}px; font-weight: 700; line-height: 1.38;
  text-align: center; box-shadow: 0 18px 46px rgba(0,0,0,0.40);
}}
.sp-tag {{
  display: inline-block; padding: 2px 12px; margin-right: 10px; border-radius: 8px;
  background: {theme['accent']}; color: #FFFFFF; font-size: {24 if is_vert else 20}px; font-weight: 800;
}}
#flash {{
  position: absolute; inset: 0; background: #FFFFFF; opacity: 0; pointer-events: none; z-index: 60;
}}
</style>
</head>
<body>
<div id="stage">
  <div class="grid-bg" id="grid"></div>
  <div id="brand-bar">
    <div class="brand-pill" id="brand-pill"><span class="dot-live"></span><span id="brand-txt"></span></div>
    <div class="prog-dots" id="prog-dots"></div>
  </div>
  <div id="scene-wrap"></div>
  <div id="subtitle-box"><div class="sub-pill" id="sub-pill"></div></div>
  <div id="flash"></div>
</div>
<script>
const D = {data_json};
const T = D.meta.theme;
const V = D.isVert;
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const easeOut = (x) => 1 - Math.pow(1 - clamp01(x), 3);
const spring = (x) => {{
  const u = clamp01(x);
  return 1 - Math.exp(-6.2 * u) * Math.cos(8.4 * u);
}};

document.getElementById('brand-txt').textContent = D.meta.brand || 'STUDIO PRO';
document.getElementById('brand-pill').style.visibility = D.meta.show_brand ? 'visible' : 'hidden';

const dotsEl = document.getElementById('prog-dots');
dotsEl.innerHTML = D.scenes.map((_, i) => `<div class="p-dot" id="pd-${{i}}" style="width:18px;"></div>`).join('');

const wrapEl = document.getElementById('scene-wrap');
const subEl = document.getElementById('sub-pill');
const flashEl = document.getElementById('flash');
const gridEl = document.getElementById('grid');

function buildArchetypeHtml(sc, u, sp, pulse) {{
  const T = sc.theme || D.meta.theme;
  const padW = V ? 920 : 1480;
  const chips = (sc.chips || []).slice(0, 4);
  const chipHtml = chips.map((c, idx) => {{
    const cu = spring((u * 2.4) - idx * 0.14);
    const ty = (1 - cu) * 26;
    return `<span style="display:inline-block;padding:${{V?12:10}}px ${{V?24:20}}px;border-radius:999px;` +
      `background:${{idx===0 ? T.accent : T.surface}};color:${{idx===0 ? '#fff' : T.fg}};` +
      `border:1.5px solid ${{idx===0 ? T.accent : T.border}};font-size:${{V?26:21}}px;font-weight:700;` +
      `transform:translateY(${{ty.toFixed(1)}}px);opacity:${{clamp01(cu*1.4).toFixed(2)}};">${{esc(c)}}</span>`;
  }}).join('');

  const metricBlock = sc.metric ? `
    <div style="display:inline-flex;align-items:baseline;gap:14px;padding:12px 26px;border-radius:18px;
      background:${{T.accent}}1E;border:2px solid ${{T.accent}}66;transform:scale(${{(0.92 + 0.08*sp + pulse*0.03).toFixed(3)}});">
      <span style="font-size:${{V?68:60}}px;font-weight:900;letter-spacing:-1.5px;color:${{T.accent}};">${{esc(sc.metric)}}</span>
    </div>` : '';

  const badge = `<div style="display:inline-flex;align-items:center;gap:10px;padding:8px 18px;border-radius:999px;
    background:${{T.accent2}}22;border:1.5px solid ${{T.accent2}}77;color:${{T.accent2}};
    font-size:${{V?22:18}}px;font-weight:800;letter-spacing:1px;">✦ ${{esc(sc.badge)}}</div>`;

  const hSize = V ? 66 : 62;
  const head = `<div style="font-size:${{hSize}}px;font-weight:900;line-height:1.14;letter-spacing:-1.2px;color:${{T.fg}};">${{esc(sc.headline)}}</div>`;
  const sub = `<div style="font-size:${{V?30:24}}px;line-height:1.45;color:${{T.muted}};font-weight:500;">${{esc(sc.subtext)}}</div>`;

  const arch = sc.archetype;

  if (arch === 'camera_3d_stage') {{
    const rotY = (-16 + easeOut(u) * 24).toFixed(2);
    const rotX = (12 - easeOut(u) * 9).toFixed(2);
    return `
      <div style="width:${{padW}}px;transform:rotateY(${{rotY}}deg) rotateX(${{rotX}}deg) scale(${{(0.90 + 0.12*sp).toFixed(3)}});">
        <div class="card-surface" style="padding:${{V?60:54}}px;position:relative;overflow:hidden;">
          <div style="position:absolute;top:-60px;right:-60px;width:260px;height:260px;border-radius:999px;
            background:radial-gradient(circle,${{T.accent}}44,transparent 70%);"></div>
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:28px;">
            ${{badge}}
            <div style="display:flex;gap:8px;">
              <span style="width:14px;height:14px;border-radius:999px;background:#EF4444;"></span>
              <span style="width:14px;height:14px;border-radius:999px;background:#F59E0B;"></span>
              <span style="width:14px;height:14px;border-radius:999px;background:#10B981;"></span>
            </div>
          </div>
          ${{head}}
          <div style="margin:26px 0;">${{metricBlock}}</div>
          ${{sub}}
          <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:34px;">${{chipHtml}}</div>
        </div>
      </div>`;
  }}

  if (arch === 'ui_card_deck') {{
    const cards = (chips.length >= 2 ? chips : ['Tính năng 1', 'Tính năng 2', 'Tính năng 3']).slice(0, 3);
    const deck = cards.map((c, idx) => {{
      const du = spring(u * 2.2 - idx * 0.18);
      const offX = (idx - 1) * (V ? 26 : 310) * du;
      const offY = (idx * 26) - (1 - du) * 140;
      const rot = (idx - 1) * (V ? 4.5 : 3.2) * du;
      return `<div class="card-surface" style="padding:32px 34px;margin-top:${{V?(idx===0?0:-14):0}}px;
        width:${{V?'100%':'30%'}};transform:translate(${{V?0:offX*0.1}}px,${{offY*0.3}}px) rotate(${{rot.toFixed(2)}}deg);
        opacity:${{clamp01(du*1.5).toFixed(2)}};border-color:${{idx===0?T.accent:T.border}};">
        <div style="font-size:20px;font-weight:800;color:${{T.accent}};margin-bottom:8px;">0${{idx+1}}</div>
        <div style="font-size:${{V?32:26}}px;font-weight:800;color:${{T.fg}};">${{esc(c)}}</div>
      </div>`;
    }}).join('');
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;gap:28px;">
        <div style="display:flex;flex-direction:column;gap:16px;align-items:${{V?'center':'flex-start'}};text-align:${{V?'center':'left'}};">
          ${{badge}}${{head}}${{metricBlock}}
        </div>
        <div style="display:flex;flex-direction:${{V?'column':'row'}};justify-content:space-between;gap:22px;">${{deck}}</div>
      </div>`;
  }}

  if (arch === 'data_metrics') {{
    const bars = [0.42, 0.61, 0.78, 0.94, 0.85, 1.0].map((val, idx) => {{
      const bu = easeOut(u * 2.0 - idx * 0.08);
      const h = Math.round((V ? 260 : 240) * val * bu);
      return `<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:${{V?290:260}}px;gap:10px;">
        <div style="width:100%;height:${{h}}px;border-radius:14px 14px 6px 6px;
          background:linear-gradient(180deg,${{idx>=4?T.accent2:T.accent}},${{T.accent}}55);"></div>
        <span style="font-size:18px;font-weight:700;color:${{T.muted}};">T${{idx+1}}</span>
      </div>`;
    }}).join('');
    return `
      <div class="card-surface" style="width:${{padW}}px;padding:${{V?52:48}}px;display:flex;flex-direction:column;gap:26px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${{badge}}${{metricBlock}}</div>
        ${{head}}
        <div style="display:flex;gap:18px;padding:24px;border-radius:20px;background:${{T.bg}}88;border:1px solid ${{T.border}};">${{bars}}</div>
        <div style="display:flex;flex-wrap:wrap;gap:12px;">${{chipHtml}}</div>
      </div>`;
  }}

  if (arch === 'interaction_live') {{
    const bars = Array.from({{length: 18}}, (_, idx) => {{
      const wave = Math.abs(Math.sin((u * 12) + idx * 0.65));
      const h = Math.round(28 + (pulse * 125 + wave * 65));
      return `<div style="flex:1;height:${{Math.min(180, h)}}px;border-radius:999px;
        background:linear-gradient(180deg,${{T.accent}},${{T.accent2}});"></div>`;
    }}).join('');
    return `
      <div class="card-surface" style="width:${{padW}}px;padding:${{V?56:52}}px;display:flex;flex-direction:column;gap:28px;align-items:center;text-align:center;">
        ${{badge}}${{head}}${{metricBlock}}
        <div style="width:100%;height:200px;display:flex;align-items:center;gap:10px;padding:0 24px;
          border-radius:24px;background:${{T.bg}}99;border:1.5px solid ${{T.border}};">${{bars}}</div>
        <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:12px;">${{chipHtml}}</div>
      </div>`;
  }}

  if (arch === 'kinetic_typo') {{
    const lineW = Math.round(easeOut(u * 1.9) * 100);
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;gap:26px;align-items:flex-start;">
        ${{badge}}
        <div style="font-size:${{V?82:78}}px;font-weight:900;line-height:1.08;letter-spacing:-2px;color:${{T.fg}};
          transform:translateY(${{((1-sp)*42).toFixed(1)}}px);">${{esc(sc.headline)}}</div>
        <div style="width:${{lineW}}%;height:14px;border-radius:999px;background:linear-gradient(90deg,${{T.accent}},${{T.accent2}});"></div>
        ${{metricBlock}}${{sub}}
        <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:8px;">${{chipHtml}}</div>
      </div>`;
  }}

  if (arch === 'rhythm_grid') {{
    const cells = [sc.metric || '01', ...(chips.length ? chips : ['NHANH', 'RÕ', 'CHUẨN'])].slice(0, 4);
    const grid = cells.map((txt, idx) => {{
      const gu = spring(u * 2.5 - idx * 0.14);
      return `<div class="card-surface" style="padding:36px 26px;display:flex;flex-direction:column;justify-content:center;align-items:center;
        text-align:center;min-height:${{V?220:200}}px;transform:scale(${{(0.84+0.16*gu).toFixed(3)}});
        border-color:${{idx%2===0?T.accent:T.accent2}};">
        <div style="font-size:${{V?42:36}}px;font-weight:900;color:${{idx%2===0?T.accent:T.fg}};">${{esc(txt)}}</div>
      </div>`;
    }}).join('');
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;gap:26px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${{badge}}</div>
        ${{head}}
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;">${{grid}}</div>
      </div>`;
  }}

  if (arch === 'dialogue_chat' && sc.turns && sc.turns.length >= 1) {{
    const bubbles = sc.turns.slice(0, 3).map((tr, idx) => {{
      const bu = spring(u * 2.6 - idx * 0.25);
      const isR = idx % 2 === 1;
      return `<div style="display:flex;justify-content:${{isR?'flex-end':'flex-start'}};transform:translateX(${{((isR?1:-1)*(1-bu)*50).toFixed(1)}}px);opacity:${{clamp01(bu*1.6).toFixed(2)}};">
        <div class="card-surface" style="max-width:86%;padding:24px 30px;border-color:${{isR?T.accent2:T.accent}};">
          ${{tr.speaker ? `<div style="font-size:22px;font-weight:800;color:${{isR?T.accent2:T.accent}};margin-bottom:8px;">${{esc(tr.speaker)}}</div>` : ''}}
          <div style="font-size:${{V?34:28}}px;font-weight:600;line-height:1.35;color:${{T.fg}};">${{esc(tr.clean)}}</div>
        </div>
      </div>`;
    }}).join('');
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;gap:22px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${{badge}}${{metricBlock}}</div>
        ${{head}}
        <div style="display:flex;flex-direction:column;gap:18px;margin-top:8px;">${{bubbles}}</div>
      </div>`;
  }}

  if (arch === 'before_after') {{
    const splitPct = Math.round(18 + easeOut(u * 1.45) * 64);
    const leftTxt = chips[0] || 'CÁCH CŨ · 4 GIỜ';
    const rightTxt = chips[1] || 'SHOTCRAFT · 5 PHÚT';
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;gap:24px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${{badge}}${{metricBlock}}</div>
        ${{head}}
        <div class="card-surface" style="position:relative;height:${{V?420:340}}px;overflow:hidden;background:${{T.surface}};border-color:${{T.accent}};">
          <div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:flex-end;
            background:linear-gradient(135deg,${{T.accent}}28,${{T.accent2}}22);padding:40px 56px;text-align:right;">
            <div style="font-size:${{V?24:20}}px;font-weight:800;color:${{T.accent2}};margin-bottom:10px;">SAU KHI TỐI ƯU</div>
            <div style="font-size:${{V?42:38}}px;font-weight:900;color:${{T.fg}};">${{esc(rightTxt)}}</div>
          </div>
          <div style="position:absolute;inset:0;clip-path:inset(0 ${{100 - splitPct}}% 0 0);
            display:flex;flex-direction:column;justify-content:center;align-items:flex-start;
            background:${{T.bg2}};padding:40px 56px;text-align:left;">
            <div style="font-size:${{V?24:20}}px;font-weight:800;color:${{T.muted}};margin-bottom:10px;">TRƯỚC ĐÂY</div>
            <div style="font-size:${{V?42:38}}px;font-weight:900;color:${{T.muted}};">${{esc(leftTxt)}}</div>
          </div>
          <div style="position:absolute;top:0;bottom:0;left:${{splitPct}}%;width:5px;background:${{T.accent}};
            box-shadow:0 0 24px ${{T.accent}};transform:translateX(-2.5px);">
            <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
              width:52px;height:52px;border-radius:999px;background:${{T.accent}};color:#fff;
              display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:900;">↔</div>
          </div>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:12px;">${{chipHtml}}</div>
      </div>`;
  }}

  if (arch === 'gauge_ring') {{
    const mMatch = String(sc.metric || '78').match(/(\\d+(?:\\.\\d+)?)/);
    const pctTarget = mMatch ? Math.min(100, Math.max(8, parseFloat(mMatch[1]))) : 78;
    const curPct = pctTarget * easeOut(u * 1.5);
    const circ = 2 * Math.PI * 116;
    const offset = circ * (1 - curPct / 100);
    return `
      <div class="card-surface" style="width:${{padW}}px;padding:${{V?56:48}}px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:24px;background:${{T.surface}};border-color:${{T.border}};">
        ${{badge}}${{head}}
        <div style="position:relative;width:280px;height:280px;display:flex;align-items:center;justify-content:center;">
          <svg width="280" height="280" style="transform:rotate(-90deg);">
            <circle cx="140" cy="140" r="116" fill="none" stroke="${{T.border}}" stroke-width="22" />
            <circle cx="140" cy="140" r="116" fill="none" stroke="${{T.accent}}" stroke-width="22"
              stroke-linecap="round" stroke-dasharray="${{circ.toFixed(1)}}" stroke-dashoffset="${{offset.toFixed(1)}}" />
          </svg>
          <div style="position:absolute;font-size:66px;font-weight:900;color:${{T.accent}};">${{Math.round(curPct)}}%</div>
        </div>
        ${{sub}}
        <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:12px;">${{chipHtml}}</div>
      </div>`;
  }}

  if (arch === 'timeline_track') {{
    const items = (chips.length ? chips : ['Giai đoạn 1', 'Giai đoạn 2', 'Giai đoạn 3']).slice(0, 4);
    const nodes = items.map((txt, idx) => {{
      const nu = spring(u * 2.2 - idx * 0.22);
      return `<div style="display:flex;align-items:center;gap:20px;transform:translateX(${{((1-nu)*-40).toFixed(1)}}px);opacity:${{clamp01(nu*1.5).toFixed(2)}};">
        <div style="width:48px;height:48px;border-radius:999px;background:${{idx===items.length-1?T.accent2:T.accent}};
          color:#fff;font-weight:900;font-size:22px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">0${{idx+1}}</div>
        <div class="card-surface" style="flex:1;padding:22px 28px;font-size:${{V?32:26}}px;font-weight:700;color:${{T.fg}};">${{esc(txt)}}</div>
      </div>`;
    }}).join('');
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;gap:22px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${{badge}}${{metricBlock}}</div>
        ${{head}}
        <div style="display:flex;flex-direction:column;gap:16px;margin-top:8px;">${{nodes}}</div>
      </div>`;
  }}

  if (arch === 'terminal_code') {{
    const rawCmd = `$ studio render --shot ${{sc.shot_id}} --theme ${{sc.theme_id}} --fps 30`;
    const showLen = Math.max(4, Math.round(easeOut(u * 1.6) * rawCmd.length));
    return `
      <div style="width:${{padW}}px;transform:rotateY(-8deg) rotateX(6deg) scale(${{(0.92 + 0.08*sp).toFixed(3)}});">
        <div class="card-surface" style="padding:36px 40px;background:#090D16;border-color:${{T.accent}};color:#E2E8F0;">
          <div style="display:flex;gap:10px;margin-bottom:22px;align-items:center;">
            <span style="width:14px;height:14px;border-radius:999px;background:#EF4444;"></span>
            <span style="width:14px;height:14px;border-radius:999px;background:#F59E0B;"></span>
            <span style="width:14px;height:14px;border-radius:999px;background:#10B981;"></span>
            <span style="margin-left:14px;font-size:18px;color:#94A3B8;font-family:monospace;">shotcraft-cli</span>
          </div>
          <div style="font-family:Consolas,monospace;font-size:${{V?28:24}}px;color:#38BDF8;margin-bottom:20px;">${{esc(rawCmd.slice(0, showLen))}}▋</div>
          <div style="font-size:${{V?44:40}}px;font-weight:900;color:#F8FAFC;margin-bottom:14px;">${{esc(sc.headline)}}</div>
          <div style="font-size:${{V?26:22}}px;color:#94A3B8;">${{esc(sc.subtext)}}</div>
        </div>
      </div>`;
  }}

  if (arch === 'fx_hud_stage') {{
    const scanY = Math.round(u * 100);
    return `
      <div class="card-surface" style="width:${{padW}}px;padding:${{V?60:52}}px;position:relative;overflow:hidden;border-color:${{T.accent}};">
        <div style="position:absolute;left:0;right:0;top:${{scanY}}%;height:4px;background:${{T.accent}};box-shadow:0 0 24px ${{T.accent}};"></div>
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">${{badge}}${{metricBlock}}</div>
        ${{head}}
        <div style="margin-top:20px;">${{sub}}</div>
        <div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:32px;">${{chipHtml}}</div>
      </div>`;
  }}

  if (arch === 'outro_lockup') {{
    const scVal = (0.86 + 0.14 * sp + pulse * 0.02).toFixed(3);
    return `
      <div style="width:${{padW}}px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:28px;transform:scale(${{scVal}});">
        <div style="width:128px;height:128px;border-radius:36px;background:linear-gradient(135deg,${{T.accent}},${{T.accent2}});
          display:flex;align-items:center;justify-content:center;font-size:58px;font-weight:900;color:#fff;
          box-shadow:0 24px 60px ${{T.accent}}66;">★</div>
        ${{badge}}${{head}}${{metricBlock}}${{sub}}
        <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:14px;margin-top:12px;">${{chipHtml}}</div>
      </div>`;
  }}

  // Default: opening_hero
  return `
    <div style="width:${{padW}}px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:28px;">
      ${{badge}}
      <div style="font-size:${{V?78:74}}px;font-weight:900;line-height:1.1;letter-spacing:-1.8px;color:${{T.fg}};
        transform:translateY(${{((1-sp)*44).toFixed(1)}}px);">${{esc(sc.headline)}}</div>
      ${{metricBlock}}
      <div style="max-width:92%;">${{sub}}</div>
      <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:12px;margin-top:10px;">${{chipHtml}}</div>
    </div>`;
}}

window.renderAt = function(t) {{
  const scenes = D.scenes;
  let si = scenes.length - 1;
  for (let i = 0; i < scenes.length; i++) {{
    if (t < scenes[i].t1) {{ si = i; break; }}
  }}
  const sc = scenes[si];
  const th = sc.theme || D.meta.theme;
  const local = Math.max(0, t - sc.t0);
  const u = clamp01(local / Math.max(0.2, sc.dur));
  const sp = spring(local / 0.72);
  const fIdx = Math.min(D.env.length - 1, Math.max(0, Math.floor(t * D.fps)));
  const pulse = D.env[fIdx] || 0;

  // Apply 1 of 10 backgrounds + per-scene theme colors
  const stageEl = document.getElementById('stage');
  const bg = sc.bg_id || 'grid_drift';
  stageEl.style.background = `radial-gradient(1200px 900px at 18% 12%, ${{th.accent}}24, transparent 58%), radial-gradient(1000px 800px at 85% 88%, ${{th.accent2}}22, transparent 56%), linear-gradient(155deg, ${{th.bg}}, ${{th.bg2}})`;
  gridEl.style.opacity = th.light ? '0.20' : '0.18';
  if (bg === 'dot_matrix') {{
    gridEl.style.backgroundImage = `radial-gradient(${{th.accent}}88 2px, transparent 2px)`;
    gridEl.style.backgroundSize = '42px 42px';
    gridEl.style.backgroundPosition = `${{(t * 10).toFixed(1)}}px ${{(t * 10).toFixed(1)}}px`;
  }} else if (bg === 'diagonal_stripes') {{
    gridEl.style.backgroundImage = `repeating-linear-gradient(-45deg, ${{th.border}} 0px, ${{th.border}} 2px, transparent 2px, transparent 36px)`;
    gridEl.style.backgroundSize = '100% 100%';
    gridEl.style.backgroundPosition = `${{(t * 18).toFixed(1)}}px 0px`;
  }} else if (bg === 'aurora_mesh') {{
    const ax = (20 + Math.sin(t * 0.7) * 18).toFixed(1);
    const ay = (25 + Math.cos(t * 0.5) * 14).toFixed(1);
    gridEl.style.opacity = '0.55';
    gridEl.style.backgroundImage = `radial-gradient(700px 520px at ${{ax}}% ${{ay}}%, ${{th.accent}}44, transparent 65%), radial-gradient(620px 520px at ${{100-parseFloat(ax)}}% ${{100-parseFloat(ay)}}%, ${{th.accent2}}40, transparent 65%)`;
    gridEl.style.backgroundSize = '100% 100%';
  }} else if (bg === 'radial_spotlight') {{
    gridEl.style.opacity = '0.45';
    gridEl.style.backgroundImage = `radial-gradient(circle at 50% 42%, ${{th.accent}}33 0%, transparent 55%)`;
    gridEl.style.backgroundSize = '100% 100%';
  }} else if (bg === 'floating_orbs') {{
    const ox = (18 + u * 64).toFixed(1);
    gridEl.style.opacity = '0.42';
    gridEl.style.backgroundImage = `radial-gradient(280px 280px at ${{ox}}% 28%, ${{th.accent}}55, transparent 70%), radial-gradient(240px 240px at ${{100-parseFloat(ox)}}% 72%, ${{th.accent2}}44, transparent 70%)`;
    gridEl.style.backgroundSize = '100% 100%';
  }} else if (bg === 'blueprint_cad') {{
    gridEl.style.backgroundImage = `linear-gradient(to right, ${{th.accent}}44 1px, transparent 1px), linear-gradient(to bottom, ${{th.accent}}44 1px, transparent 1px)`;
    gridEl.style.backgroundSize = '48px 48px';
    gridEl.style.backgroundPosition = `${{(t * 12).toFixed(1)}}px ${{(t * 6).toFixed(1)}}px`;
  }} else if (bg === 'halftone_riso') {{
    gridEl.style.backgroundImage = `radial-gradient(${{th.accent2}}66 3.5px, transparent 3.5px)`;
    gridEl.style.backgroundSize = '28px 28px';
  }} else if (bg === 'cinema_vignette') {{
    gridEl.style.opacity = '0.65';
    gridEl.style.backgroundImage = `radial-gradient(circle at 50% 50%, transparent 45%, rgba(0,0,0,0.55) 100%)`;
    gridEl.style.backgroundSize = '100% 100%';
  }} else if (bg === 'clean_studio') {{
    gridEl.style.opacity = '0';
  }} else {{
    gridEl.style.backgroundImage = `linear-gradient(to right, ${{th.border}} 1px, transparent 1px), linear-gradient(to bottom, ${{th.border}} 1px, transparent 1px)`;
    gridEl.style.backgroundSize = '64px 64px';
    gridEl.style.backgroundPosition = `${{(t * 14).toFixed(1)}}px ${{(t * 9).toFixed(1)}}px`;
  }}

  // Update progress dots
  scenes.forEach((_, i) => {{
    const el = document.getElementById('pd-' + i);
    if (!el) return;
    el.style.width = i === si ? '38px' : '12px';
    el.style.background = i <= si ? th.accent : th.border;
  }});

  // Inter-scene ShotCraft transition effect (first 0.34s)
  const trU = clamp01(local / 0.34);
  const trType = sc.transition || 'whip_pan';
  let wrapTx = '';
  let clip = 'none';
  let op = 1;
  flashEl.style.opacity = '0';

  if (si > 0 && trU < 1) {{
    if (trType === 'whip_pan') {{
      wrapTx = `translateX(${{((1 - easeOut(trU)) * (V ? 260 : 420)).toFixed(1)}}px) `;
      op = 0.25 + 0.75 * easeOut(trU);
    }} else if (trType === 'iris_circle') {{
      const pct = (18 + easeOut(trU) * 110).toFixed(1);
      clip = `circle(${{pct}}% at 50% 50%)`;
    }} else if (trType === 'card_flip') {{
      wrapTx = `perspective(1200px) rotateY(${{((1 - easeOut(trU)) * 75).toFixed(1)}}deg) `;
      op = 0.3 + 0.7 * easeOut(trU);
    }} else if (trType === 'mask_wipe') {{
      const rightPct = ((1 - easeOut(trU)) * 100).toFixed(1);
      clip = `inset(0 ${{rightPct}}% 0 0)`;
    }} else if (trType === 'flash_cut') {{
      flashEl.style.opacity = String(((1 - trU) * 0.65).toFixed(3));
    }}
  }}

  // Apply 1 of 10 camera/motion styles
  const mot = sc.motion_id || 'spring_punch';
  if (mot === 'smooth_glide') wrapTx += `translateY(${{((1-easeOut(u*1.8))*34).toFixed(1)}}px)`;
  else if (mot === 'tilt_3d_left') wrapTx += `perspective(1200px) rotateY(${{(-10 + u*14).toFixed(2)}}deg)`;
  else if (mot === 'tilt_3d_right') wrapTx += `perspective(1200px) rotateY(${{(10 - u*14).toFixed(2)}}deg)`;
  else if (mot === 'zoom_push') wrapTx += `scale(${{(0.94 + easeOut(u)*0.09).toFixed(3)}})`;
  else if (mot === 'zoom_pull') wrapTx += `scale(${{(1.06 - easeOut(u)*0.06).toFixed(3)}})`;
  else if (mot === 'orbit_float') wrapTx += `translateY(${{(Math.sin(t*1.8)*12).toFixed(1)}}px) rotate(${{(Math.sin(t*0.9)*1.2).toFixed(2)}}deg)`;
  else if (mot === 'snap_elastic') wrapTx += `scale(${{(0.92 + 0.08*sp + pulse*0.02).toFixed(3)}})`;
  else if (mot === 'ken_burns') wrapTx += `scale(${{(1.0 + u*0.07).toFixed(3)}}) translate(${{(u*-14).toFixed(1)}}px, ${{(u*-8).toFixed(1)}}px)`;
  else if (mot === 'spring_punch') wrapTx += `scale(${{(0.95 + 0.05*sp).toFixed(3)}})`;

  wrapEl.style.transform = wrapTx.trim() || 'none';
  wrapEl.style.clipPath = clip;
  wrapEl.style.opacity = String(op.toFixed(3));
  wrapEl.innerHTML = buildArchetypeHtml(sc, u, sp, pulse);
  wrapEl.querySelectorAll('.card-surface').forEach((el) => {{
    if (!el.style.background) el.style.background = th.surface;
    if (!el.style.borderColor) el.style.borderColor = th.border;
  }});

  // Clean subtitle synced to turn progress (zero [...] tags!)
  const turns = sc.turns || [];
  let activeTurn = turns[0] || {{ speaker: '', clean: sc.clean_say }};
  if (turns.length >= 2) {{
    const idx = Math.min(turns.length - 1, Math.floor(u * turns.length));
    activeTurn = turns[idx];
  }}
  const subText = String(activeTurn.clean || '').trim();
  if (subText) {{
    subEl.style.display = 'inline-block';
    subEl.style.borderColor = th.accent + '66';
    const prefix = activeTurn.speaker ? `<span class="sp-tag" style="background:${{th.accent}};">${{esc(activeTurn.speaker)}}</span>` : '';
    subEl.innerHTML = prefix + esc(subText);
  }} else {{
    subEl.style.display = 'none';
  }}
}};
window.renderAt(0);
</script>
</body>
</html>"""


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
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-preset", "ultrafast", "-crf", "21",
                tmp_c,
            ],
            stdin=subprocess.PIPE,
        )
        for fi in range(a_i, b_i):
            pg.evaluate(f"window.renderAt({fi / float(cm['FPS']):.3f})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=86))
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
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1", "-preset", "ultrafast", "-crf", "21",
                    vid_tmp,
                ],
                stdin=subprocess.PIPE,
            )
            for fi in range(n_frames):
                pg.evaluate(f"window.renderAt({fi / float(FPS):.3f})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=86))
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
