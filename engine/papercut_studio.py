# -*- coding: utf-8 -*-
"""Cắt Giấy Studio (cat_giay) — Editorial Vintage Ink-Crosshatched Paper-Cutout Video Engine.

Usage:
  python engine/papercut_studio.py job.json out
  python engine/papercut_studio.py job.json out --preview-frames out_frames
"""
from __future__ import annotations

import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import wave
from pathlib import Path
from typing import Any

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
KC_DIR = os.path.join(os.path.dirname(HERE), "ke_chuyen")
if KC_DIR not in sys.path:
    sys.path.insert(0, KC_DIR)

import giong_tu_nhien as GTN  # noqa: E402
import io_standard as IO  # noqa: E402
import papercut_renderer as PCR  # noqa: E402

SR = 44100
FPS = 30
CATALOG_PATH = os.path.join(HERE, "papercut_catalog.json")
NHAC_DIR = os.path.join(HERE, "assets", "nhac")
FONTS_DIR = os.path.join(HERE, "assets", "fonts")
_TAG_RE = re.compile(r"\[[^\]\n]{1,48}\]")


def log(*args: Any) -> None:
    print(*args, flush=True)


def _strip_accents(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or "").lower())
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn").replace("đ", "d")


def _clean_subtitle(text: str) -> str:
    return re.sub(r"\s+", " ", _TAG_RE.sub("", str(text or ""))).strip()


def _split_subtitle_chunks(text: str, max_words: int = 9) -> list[str]:
    clean = _clean_subtitle(text)
    if not clean:
        return []
    words = clean.split()
    if len(words) <= max_words:
        return [clean]
    # Split preferentially on sentence punctuation first
    sentences = [s.strip() for s in re.split(r"(?<=[.!?…;])\s+", clean) if s.strip()]
    chunks: list[str] = []
    for sent in sentences:
        sw = sent.split()
        if len(sw) <= max_words:
            chunks.append(sent)
        else:
            for i in range(0, len(sw), max_words):
                chunks.append(" ".join(sw[i : i + max_words]))
    return chunks or [clean]


def load_catalog() -> dict[str, Any]:
    with open(CATALOG_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _match_item(raw: str, items: list[dict[str, Any]], fallback_id: str) -> str:
    q = _strip_accents(raw).strip()
    if not q:
        return fallback_id
    for it in items:
        if it["id"] == raw or _strip_accents(it["id"]) == q or _strip_accents(it.get("label", "")) == q:
            return it["id"]
    for it in items:
        if q in _strip_accents(it.get("label", "")) or _strip_accents(it["id"]).replace("_", " ") in q:
            return it["id"]
        for kw in it.get("keywords", []) or []:
            kwn = _strip_accents(kw)
            if kwn and (kwn in q or q in kwn):
                return it["id"]
    return fallback_id


def parse_papercut_script(
    script: str,
    catalog: dict[str, Any],
    defaults: dict[str, Any] | None = None,
) -> dict[str, Any]:
    defaults = defaults or {}
    backdrops = catalog.get("backdrops", [])
    chars = catalog.get("characters", [])
    exprs = catalog.get("expressions", [])
    poses = catalog.get("poses", [])
    counters = catalog.get("counters", [])
    grades = catalog.get("paper_grades", [])
    ribbons = catalog.get("ribbon_styles", [])
    inserts = catalog.get("inserts", [])
    valid_insert_ids = {x["id"] for x in inserts}
    valid_ribbon_ids = {x["id"] for x in ribbons}

    meta = {
        "title": str(defaults.get("title") or "Video Cắt Giấy Studio").strip(),
        "counter_id": _match_item(str(defaults.get("counter_id") or "quay_xuong_in"), counters, "quay_xuong_in"),
        "grade_id": _match_item(str(defaults.get("grade_id") or "giay_kraft"), grades, "giay_kraft"),
        "music": str(defaults.get("nhac") or "hai_huoc").strip(),
        "transition": str(defaults.get("transition") or "paper_rip").strip(),
    }
    roles: dict[str, str] = {}
    scenes: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None

    def ensure_scene() -> dict[str, Any]:
        nonlocal cur
        if cur is None:
            cur = {
                "bg_id": "nang_am",
                "nhan": "",
                "nhan2": "",
                "mau_nhan": "do",
                "chuyen": meta["transition"],
                "dao_cu": "none",
                "noi_dung": "",
                "bong_bong": "",
                "char_id": "dev_tre",
                "char2_id": "",
                "expr": "binh_thuong",
                "pose": "mac_dinh",
                "counter_id": meta["counter_id"],
                "grade_id": meta["grade_id"],
                "lines": [],
            }
            scenes.append(cur)
        return cur

    for raw in str(script or "").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m_title = re.match(r"^(?:TIÊU\s*ĐỀ|TÊN)\s*:\s*(.+)$", line, re.I)
        if m_title:
            meta["title"] = m_title.group(1).strip()
            continue
        m_ctr = re.match(r"^BÀN\s*QUẦY\s*:\s*(.+)$", line, re.I)
        if m_ctr:
            meta["counter_id"] = _match_item(m_ctr.group(1).strip(), counters, meta["counter_id"])
            continue
        m_grd = re.match(r"^BẢNG\s*MÀU\s*:\s*(.+)$", line, re.I)
        if m_grd:
            meta["grade_id"] = _match_item(m_grd.group(1).strip(), grades, meta["grade_id"])
            continue
        m_mus = re.match(r"^NHẠC\s*:\s*(.+)$", line, re.I)
        if m_mus:
            meta["music"] = IO.resolve_music_key(m_mus.group(1).strip(), default_key="hai_huoc")
            continue
        m_vai = re.match(r"^VAI\s*:\s*(.+)$", line, re.I)
        if m_vai:
            for pair in re.split(r"[;|]", m_vai.group(1)):
                if "=" not in pair:
                    continue
                k, v = pair.split("=", 1)
                kn = k.strip()
                if kn:
                    roles[kn] = _match_item(v.strip(), chars, "dev_tre")
            continue
        m_sc = re.match(r"^CẢNH\s*:\s*(.+)$", line, re.I)
        if m_sc:
            segs = [s.strip() for s in m_sc.group(1).split("|") if s.strip()]
            bg_raw = segs[0] if segs else "nang_am"
            sc: dict[str, Any] = {
                "bg_id": _match_item(bg_raw, backdrops, "nang_am"),
                "nhan": "",
                "nhan2": "",
                "mau_nhan": "do",
                "chuyen": meta["transition"],
                "dao_cu": "none",
                "noi_dung": "",
                "bong_bong": "",
                "char_id": next(iter(roles.values()), "dev_tre"),
                "char2_id": "",
                "expr": "binh_thuong",
                "pose": "mac_dinh",
                "counter_id": meta["counter_id"],
                "grade_id": meta["grade_id"],
                "lines": [],
            }
            for seg in segs[1:]:
                if ":" in seg:
                    k, v = seg.split(":", 1)
                    kn = _strip_accents(k).strip()
                    vv = v.strip()
                    if kn in ("nhan", "tieu de", "header"):
                        sc["nhan"] = vv
                    elif kn in ("nhan2", "nhan 2", "sub"):
                        sc["nhan2"] = vv
                    elif kn in ("mau_nhan", "mau"):
                        cid = _match_item(vv, ribbons, "do")
                        sc["mau_nhan"] = cid if cid in valid_ribbon_ids else "do"
                    elif kn in ("chuyen", "transition"):
                        sc["chuyen"] = vv if vv in ("paper_rip", "paper_slide", "snap_cut") else meta["transition"]
                    elif kn in ("dao_cu", "insert", "layout"):
                        sc["dao_cu"] = vv if vv in valid_insert_ids else "none"
                    elif kn in ("noi_dung", "data"):
                        sc["noi_dung"] = vv
                    elif kn in ("bong_bong", "thoai_noi"):
                        sc["bong_bong"] = vv
                    elif kn in ("doi", "char2", "vai2"):
                        sc["char2_id"] = roles.get(vv) or _match_item(vv, chars, "")
                    elif kn in ("ban_quay", "counter"):
                        sc["counter_id"] = _match_item(vv, counters, meta["counter_id"])
                    elif kn in ("bang_mau", "grade"):
                        sc["grade_id"] = _match_item(vv, grades, meta["grade_id"])
            scenes.append(sc)
            cur = sc
            continue

        # Dialogue / narration line
        sc = ensure_scene()
        m_dl = re.match(r"^([^:()]{1,28}?)(?:\s*\(([^)]*)\))?\s*:\s*(.+)$", line)
        if m_dl:
            who = m_dl.group(1).strip()
            mods = (m_dl.group(2) or "").strip()
            txt = m_dl.group(3).strip()
            is_narr = _strip_accents(who) in ("ke", "dan", "loi ke", "nguoi ke")
            if not is_narr:
                cid = roles.get(who) or _match_item(who, chars, sc["char_id"])
                if not sc["lines"]:
                    sc["char_id"] = cid
                elif cid != sc["char_id"] and not sc["char2_id"]:
                    sc["char2_id"] = cid
            if mods:
                for tok in re.split(r"[,;]", mods):
                    tk = tok.strip()
                    ex = _match_item(tk, exprs, "")
                    if ex:
                        sc["expr"] = ex
                    ps = _match_item(tk, poses, "")
                    if ps:
                        sc["pose"] = ps
            sc["lines"].append({"who": "ke" if is_narr else who, "text": txt, "clean": _clean_subtitle(txt)})
        else:
            sc["lines"].append({"who": "ke", "text": line, "clean": _clean_subtitle(line)})

    if not scenes:
        ensure_scene()["lines"].append({"who": "ke", "text": meta["title"], "clean": _clean_subtitle(meta["title"])})
    for sc in scenes:
        if not sc["lines"]:
            fallback = sc["nhan"] or sc["bong_bong"] or "Cùng xem chi tiết nhé!"
            sc["lines"].append({"who": "ke", "text": fallback, "clean": _clean_subtitle(fallback)})
    return {"meta": meta, "roles": roles, "scenes": scenes}


def _synth_sfx(kind: str, sr: int = SR) -> np.ndarray:
    rng = np.random.default_rng(hash(kind) & 0xFFFF)
    if kind == "paper_rip":
        n = int(0.38 * sr)
        t = np.linspace(0, 1, n, dtype=np.float32)
        noise = rng.standard_normal(n).astype(np.float32)
        # Rough tearing bursts (clamp sin >= 0 so float -1e-16 at t=1.0 never produces NaN)
        mod = (0.45 + 0.55 * np.abs(np.sin(2 * math.pi * (14.0 * t + 3.0 * t * t)))) * np.maximum(0.0, np.sin(math.pi * t)) ** 0.7
        sig = np.diff(np.concatenate([[0.0], noise])) * mod * 0.48
        return sig.astype(np.float32)
    if kind == "paper_slap":
        n = int(0.14 * sr)
        t = np.linspace(0, 1, n, dtype=np.float32)
        env = np.exp(-t * 28.0)
        sig = (rng.standard_normal(n).astype(np.float32) * 0.35 + np.sin(2 * math.pi * 170 * t) * 0.4) * env
        return sig.astype(np.float32)
    if kind == "pop":
        n = int(0.11 * sr)
        t = np.linspace(0, 1, n, dtype=np.float32)
        freq = 320.0 + 480.0 * t
        return (np.sin(2 * math.pi * np.cumsum(freq) / sr) * np.exp(-t * 22.0) * 0.35).astype(np.float32)
    n = int(0.22 * sr)
    t = np.linspace(0, 1, n, dtype=np.float32)
    return (np.sin(2 * math.pi * 880.0 * t) * np.exp(-t * 14.0) * 0.25).astype(np.float32)


def _write_wav_stereo(path: str, left: np.ndarray, right: np.ndarray, sr: int = SR) -> None:
    n = min(len(left), len(right))
    inter = np.empty(n * 2, dtype=np.float32)
    inter[0::2] = np.clip(np.nan_to_num(left[:n]), -0.97, 0.97)
    inter[1::2] = np.clip(np.nan_to_num(right[:n]), -0.97, 0.97)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((inter * 32767.0).astype(np.int16).tobytes())


def _load_music_loop(key: str, total_samples: int, sr: int = SR) -> np.ndarray:
    resolved = IO.resolve_music_key(key, default_key="hai_huoc")
    mpath = None
    for ext in (".m4a", ".mp3", ".wav"):
        cand = os.path.join(NHAC_DIR, f"{resolved}{ext}")
        if os.path.isfile(cand):
            mpath = cand
            break
    if not mpath:
        return np.zeros((total_samples, 2), dtype=np.float32)
    ff = IO.find_ffmpeg()
    raw = subprocess.run(
        [ff, "-v", "error", "-i", mpath, "-f", "f32le", "-ac", "2", "-ar", str(sr), "pipe:1"],
        capture_output=True,
    ).stdout
    if not raw:
        return np.zeros((total_samples, 2), dtype=np.float32)
    arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    if len(arr) == 0:
        return np.zeros((total_samples, 2), dtype=np.float32)
    reps = int(math.ceil(total_samples / len(arr)))
    return np.tile(arr, (reps, 1))[:total_samples].copy()


def _estimate_duration(text: str) -> float:
    words = len(str(text or "").split())
    return max(1.6, words / 3.4)


def _compute_env(mono: np.ndarray, sr: int = SR, fps: int = 60) -> list[float]:
    hop = max(1, sr // fps)
    n_frames = max(1, len(mono) // hop)
    out = []
    for i in range(n_frames):
        seg = mono[i * hop : (i + 1) * hop]
        rms = float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0
        out.append(round(min(1.0, rms * 5.2), 3))
    return out


def render_papercut(job_path: str, out_dir: str, preview_frames_dir: str | None = None) -> dict[str, Any]:
    t0 = time.time()
    os.makedirs(out_dir, exist_ok=True)
    work = os.path.join(out_dir, "_work_cg")
    os.makedirs(work, exist_ok=True)

    with open(job_path, "r", encoding="utf-8") as fh:
        raw_job = json.load(fh)
    job = IO.normalize_job(raw_job, engine="cat_giay")
    catalog = load_catalog()
    parsed = parse_papercut_script(job.get("script", ""), catalog, defaults=job)
    meta = parsed["meta"]
    scenes = parsed["scenes"]

    khung = "ngang" if job.get("khung") == "ngang" else "doc"
    W, H = (1920, 1080) if khung == "ngang" else (1080, 1920)
    show_brand = job.get("show_brand", True) is not False
    brand = str(job.get("brand") or "").strip() if show_brand else ""

    # Voice synthesis (skipped in --preview-frames fast QA mode)
    loi_items = []
    for sc in scenes:
        for ln in sc["lines"]:
            loi_items.append({"loi": ln["text"], "ai": ln["who"], "cam": sc["expr"]})

    giong_chunks: list[np.ndarray] = []
    if not preview_frames_dir:
        import dung_phim as DP

        voice = str(job.get("voice") or "vina:auto").strip()
        v_eng = (
            "elevenlabs"
            if voice.startswith("elevenlabs:")
            else ("vina" if voice.startswith("vina:") else ("edge" if voice.startswith("edge:") else "vieneu"))
        )
        speed = float(job.get("toc_do") or 1.08)
        style = str(job.get("voice_style") or "storyteller_pro")
        unique_roles = {str(x.get("ai") or "ke").strip().lower() for x in loi_items}
        strict_lock = job.get("strict_voice_lock", True) is not False
        giong_chunks, _ = DP.doc_giong(
            loi_items,
            work,
            engine=v_eng,
            speed=speed,
            voice=voice,
            acting_style=style,
            lock_tone=(strict_lock and len(unique_roles) <= 1),
        )

    # Assemble timeline (sample-exact timing)
    cursor = 0.16
    li_idx = 0
    voice_events: list[tuple[int, np.ndarray]] = []
    sfx_events: list[tuple[float, str]] = []
    for si, sc in enumerate(scenes):
        sc_t0 = cursor
        sc_subs = []
        if si > 0:
            sfx_events.append((sc_t0, "paper_rip" if sc["chuyen"] == "paper_rip" else "paper_slap"))
        if sc["nhan"]:
            sfx_events.append((sc_t0 + 0.08, "paper_slap"))
        if sc["bong_bong"]:
            sfx_events.append((sc_t0 + 0.14, "pop"))
        for ln in sc["lines"]:
            if giong_chunks and li_idx < len(giong_chunks):
                pcm = np.asarray(giong_chunks[li_idx], dtype=np.float32).flatten()
                dur = len(pcm) / SR
                voice_events.append((int(cursor * SR), pcm))
            else:
                dur = _estimate_duration(ln["clean"])
            chunks = _split_subtitle_chunks(ln["clean"], max_words=9)
            total_w = max(1, sum(len(ch.split()) for ch in chunks))
            sub_cur = cursor
            for ci_sub, ch in enumerate(chunks):
                cdur = dur * (len(ch.split()) / total_w)
                end_t = cursor + dur + (0.18 if ci_sub == len(chunks) - 1 else 0.0) if ci_sub == len(chunks) - 1 else sub_cur + cdur
                sc_subs.append({"t0": round(sub_cur, 3), "t1": round(end_t, 3), "text": ch})
                sub_cur += cdur
            cursor += dur + 0.16
            li_idx += 1
        sc_min = 2.0 if sc["dao_cu"] in ("social_post", "business_card", "buttons_stack", "split_debate") else 1.4
        if cursor - sc_t0 < sc_min:
            cursor = sc_t0 + sc_min
        sc["t0"] = round(sc_t0, 3)
        sc["t1"] = round(cursor, 3)
        sc["subs"] = sc_subs
    total_dur = round(cursor + 0.45, 3)
    total_samples = int(math.ceil(total_dur * SR))

    mono_voice = np.zeros(total_samples, dtype=np.float32)
    for start_s, pcm in voice_events:
        end_s = min(total_samples, start_s + len(pcm))
        if end_s > start_s:
            mono_voice[start_s:end_s] += pcm[: end_s - start_s]
    env = _compute_env(mono_voice, SR, 60)

    payload = {
        "duration": total_dur,
        "show_brand": show_brand,
        "brand": brand,
        "counter_id": meta["counter_id"],
        "grade_id": meta["grade_id"],
        "transition": meta["transition"],
        "catalog": catalog,
        "scenes": scenes,
        "env": env,
    }
    html = PCR.build_papercut_html(payload, width=W, height=H, fonts_dir=FONTS_DIR)
    html_path = os.path.join(work, "scene.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html)

    # Preview-frames fast QA path
    if preview_frames_dir:
        os.makedirs(preview_frames_dir, exist_ok=True)
        from playwright.sync_api import sync_playwright

        errors: list[str] = []
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": W, "height": H})
            pg.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
            pg.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
            pg.goto(Path(html_path).resolve().as_uri(), wait_until="load")
            pg.wait_for_timeout(120)
            captured = []
            for idx, sc in enumerate(scenes):
                mid = sc["t0"] + (sc["t1"] - sc["t0"]) * 0.72
                uri = pg.evaluate(
                    "t => { window.renderAt(t); return document.getElementById('stage').toDataURL('image/jpeg', 0.88); }",
                    mid,
                )
                fp = os.path.join(preview_frames_dir, f"scene_{idx:02d}_{sc['bg_id']}.jpg")
                Path(fp).write_bytes(base64.b64decode(uri.split(",", 1)[1]))
                captured.append(fp)
            b.close()
        return {"ok": len(errors) == 0, "errors": errors, "frames": captured, "duration": total_dur, "scenes": len(scenes)}

    # Mix master audio (voice + ducked music + paper-craft SFX)
    music_vol = float(job.get("nhac_vol", 42)) / 100.0
    bgm = _load_music_loop(meta["music"], total_samples, SR) * (0.24 * music_vol)
    sfx_mix = np.zeros(total_samples, dtype=np.float32)
    sfx_cache = {k: _synth_sfx(k, SR) for k in ("paper_rip", "paper_slap", "pop", "ding")}
    for ts, kind in sfx_events:
        arr = sfx_cache.get(kind, sfx_cache["pop"])
        s0 = max(0, int(ts * SR))
        s1 = min(total_samples, s0 + len(arr))
        if s1 > s0:
            sfx_mix[s0:s1] += arr[: s1 - s0] * 0.45

    left = mono_voice + bgm[:, 0] + sfx_mix
    right = mono_voice + bgm[:, 1] + sfx_mix
    raw_wav = os.path.join(work, "mix_raw.wav")
    _write_wav_stereo(raw_wav, left, right, SR)
    ff = IO.find_ffmpeg()
    master_m4a = os.path.join(work, "mix_master.m4a")
    IO.master_audio_to_m4a(raw_wav, master_m4a, ff=ff)

    # Render frames via Playwright JPEG pipe -> FFmpeg H.264 yuv420p
    from playwright.sync_api import sync_playwright

    n_frames = max(1, int(math.ceil(total_dur * FPS)))
    video_out = os.path.join(out_dir, "video.mp4")
    wm_info = IO.prepare_watermark_overlay(job.get("watermark"), W, H, os.path.join(work, "wm_overlay.png"))
    extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=2, audio_idx=1)

    ff_cmd = [ff, "-y", "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "pipe:0", "-i", master_m4a, *extra_in]
    if wm_info and extra_in:
        ff_cmd += [*filter_args]
    else:
        ff_cmd += [*filter_args, "-map", "0:v", "-map", "1:a"]
    ff_cmd += [
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "copy", "-movflags", "+faststart", "-shortest", video_out,
    ]
    ff_err_path = os.path.join(work, "ffmpeg_err.log")
    bia_raw = os.path.join(work, "bia_raw.png")
    hero_frame = min(n_frames - 1, max(4, int(FPS * 0.9)))

    with open(ff_err_path, "wb") as ff_err_fh:
        proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stderr=ff_err_fh)
        try:
            with sync_playwright() as p:
                b = p.chromium.launch()
                pg = b.new_page(viewport={"width": W, "height": H})
                pg.goto(Path(html_path).resolve().as_uri(), wait_until="load")
                pg.wait_for_timeout(120)
                for fi in range(n_frames):
                    ts = fi / FPS
                    uri = pg.evaluate(
                        "t => { window.renderAt(t); return document.getElementById('stage').toDataURL('image/jpeg', 0.92); }",
                        ts,
                    )
                    jpg = base64.b64decode(uri.split(",", 1)[1])
                    if proc.stdin and not proc.stdin.closed:
                        proc.stdin.write(jpg)
                    if fi == hero_frame:
                        Path(bia_raw).write_bytes(jpg)
                    if fi % (FPS * 5) == 0:
                        log(f"Cắt Giấy frame {fi}/{n_frames} ({ts:.1f}s)")
                b.close()
        finally:
            if proc.stdin and not proc.stdin.closed:
                proc.stdin.close()
        rc = proc.wait()

    if rc != 0:
        err_tail = ""
        if os.path.isfile(ff_err_path):
            err_tail = Path(ff_err_path).read_text(encoding="utf-8", errors="ignore")[-800:]
        raise RuntimeError(f"FFmpeg failed (rc={rc}): {err_tail}")

    # Pro Cover Poster
    bia_out = os.path.join(out_dir, "bia.jpg")
    try:
        import thumbnail_pro as TH

        TH.generate_pro_thumbnail(
            bia_raw,
            bia_out,
            engine="cat_giay",
            title=meta["title"],
            script=job.get("script", ""),
            width=W,
            height=H,
            show_brand=show_brand,
            brand_label=brand,
            watermark=job.get("watermark"),
        )
    except Exception as ex:
        log("Fallback thumbnail:", ex)
        if os.path.isfile(bia_raw):
            shutil.copyfile(bia_raw, bia_out)

    voice_qa = None
    if giong_chunks:
        try:
            import voice_director as VD
            _by_sc, _by_tx = {}, {}
            for _it, _pcm in zip(loi_items, giong_chunks):
                _sk = str(_it.get("ai") or "ke").strip().lower()
                _by_sc.setdefault(_sk, []).append(_pcm)
                _by_tx.setdefault(_sk, []).append(str(_it.get("loi") or ""))
            voice_qa = VD.audit_program_consistency(_by_sc, _by_tx, sr=SR, style=str(job.get("voice_style") or "storyteller_pro"))
            voice_qa["strict_lock"] = bool(job.get("strict_voice_lock", True) is not False)
            log(f"[Cắt Giấy QA] score={voice_qa['score']}/100 sim_min={voice_qa['min_similarity']:.3f} f0={voice_qa['f0_spread_st']:.2f}st rms={voice_qa['rms_spread_db']:.2f}dB")
        except Exception as _qa_err:
            log("[Cắt Giấy QA] bỏ qua:", _qa_err)

    render_s = round(time.time() - t0, 1)
    info = IO.build_standard_info(
        {
            "ok": True,
            "loai": "cat_giay",
            "id": str(job.get("id", "")),
            "title": meta["title"],
            "ten": meta["title"],
            "file": "video.mp4",
            "seconds": total_dur,
            "giay": total_dur,
            "khung": khung,
            "scenes": len(scenes),
            "canh": len(scenes),
            "toc_do": float(job.get("toc_do") or 1.08),
            "render_s": render_s,
            "phut_dung": round(render_s / 60.0, 2),
            "script": job.get("script", ""),
            **({"voice_qa": voice_qa} if voice_qa else {}),
        },
        engine="cat_giay",
        job=job,
        out_mp4_path=video_out,
        expected_w=W,
        expected_h=H,
    )
    with open(os.path.join(out_dir, "info.json"), "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=2)
    log(f"DONE cat_giay {meta['title']} ({total_dur:.1f}s) in {time.time() - t0:.1f}s")
    return info


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python engine/papercut_studio.py job.json out [--preview-frames dir]")
        sys.exit(1)
    pf_dir = None
    if "--preview-frames" in sys.argv:
        i = sys.argv.index("--preview-frames")
        if i + 1 < len(sys.argv):
            pf_dir = sys.argv[i + 1]
    res = render_papercut(sys.argv[1], sys.argv[2], preview_frames_dir=pf_dir)
    if pf_dir:
        print(json.dumps(res, ensure_ascii=False, indent=2))
