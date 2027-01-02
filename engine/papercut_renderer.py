# -*- coding: utf-8 -*-
"""Editorial Paper-Cutout HTML5 Canvas Renderer for Cắt Giấy Studio (cat_giay).

Inspired by vintage ink-crosshatched cutout storytelling:
  - 16 wavy radial sunburst / starry chalkboard moods + 16 ink-hatched interior scenes
  - 10 vintage paper color grades + procedural kraft paper grain & cellulose fibers
  - 12 handcrafted wooden counter desk themes with ink-hatched foreground props
  - 24 distinct ink-crosshatched characters × 12 expressions × 12 animated poses
  - 14 interactive cutout prop inserts (phone_app, social_post rolling counter,
    business_card with animated red-pen circle, buttons_stack, split_debate,
    calendar, book_cover, diagram_callout, metaphor_icon, etc.)
  - Dual-canvas jagged vertical paper-rip transitions (`paper_rip`)
  - Crisp Montserrat ExtraBold ink-outlined subtitles perched on the wooden counter ledge
  - Offline-safe local font embedding via @font-face (`Montserrat.ttf`, `PatrickHand-Regular.ttf`)
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


def _file_uri(path: str | Path) -> str:
    return Path(path).resolve().as_uri()


def build_papercut_html(
    payload: dict[str, Any],
    width: int = 1080,
    height: int = 1920,
    fonts_dir: str | None = None,
) -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    fdir = fonts_dir or os.path.join(here, "assets", "fonts")
    mont_uri = _file_uri(os.path.join(fdir, "Montserrat.ttf"))
    hand_path = os.path.join(fdir, "PatrickHand-Regular.ttf")
    has_hand = os.path.isfile(hand_path)
    hand_font_face = (
        f"""  @font-face {{
    font-family: 'PCHand';
    src: url('{_file_uri(hand_path)}') format('truetype');
    font-weight: 400 700;
    font-style: normal;
  }}"""
        if has_hand
        else ""
    )
    hand_stack = "'PCHand', 'PCDisplay', sans-serif" if has_hand else "'PCDisplay', 'Segoe UI', sans-serif"
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<title>Cắt Giấy Studio Renderer</title>
<style>
  @font-face {{
    font-family: 'PCDisplay';
    src: url('{mont_uri}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
{hand_font_face}
  html, body {{
    margin: 0;
    padding: 0;
    width: {width}px;
    height: {height}px;
    overflow: hidden;
    background: #1a1510;
  }}
  canvas {{
    display: block;
    width: {width}px;
    height: {height}px;
  }}
</style>
</head>
<body>
<canvas id="stage" width="{width}" height="{height}"></canvas>
<script>
(() => {{
  const DATA = {data_json};
  const W = {width};
  const H = {height};
  const IS_WIDE = W > H;
  const COUNTER_Y = IS_WIDE ? Math.round(H * 0.77) : Math.round(H * 0.745);
  const INK = '#1d1814';
  const CREAM = '#f6eedb';
  const WHITE_PAPER = '#fffaf0';
  const FONT = "'PCDisplay', 'Segoe UI', sans-serif";
  const HAND = "{hand_stack}";
  const cleanDisp = s => String(s || '').replace(/\\[[^\\]\\n]{{1,48}}\\]/g, ' ').replace(/\\s+([,.;:!?…])/g, '$1').replace(/\\s+/g, ' ').trim();

  const stage = document.getElementById('stage');
  const ctx = stage.getContext('2d', {{ alpha: false }});
  const prevCv = document.createElement('canvas');
  prevCv.width = W; prevCv.height = H;
  const prevCtx = prevCv.getContext('2d', {{ alpha: false }});
  const currCv = document.createElement('canvas');
  currCv.width = W; currCv.height = H;
  const currCtx = currCv.getContext('2d', {{ alpha: false }});

  const CAT = DATA.catalog || {{}};
  const BG_MAP = Object.fromEntries((CAT.backdrops || []).map(x => [x.id, x]));
  const GRADE_MAP = Object.fromEntries((CAT.paper_grades || []).map(x => [x.id, x]));
  const COUNTER_MAP = Object.fromEntries((CAT.counters || []).map(x => [x.id, x]));
  const CHAR_MAP = Object.fromEntries((CAT.characters || []).map(x => [x.id, x]));
  const RIBBON_MAP = Object.fromEntries((CAT.ribbon_styles || []).map(x => [x.id, x]));

  const SCENES = DATA.scenes || [];
  const ENV = DATA.env || [];
  const BRAND = DATA.show_brand ? (DATA.brand || '') : '';
  const DEFAULT_COUNTER = DATA.counter_id || 'quay_xuong_in';
  const DEFAULT_GRADE = DATA.grade_id || 'giay_kraft';
  const DEFAULT_TRANS = DATA.transition || 'auto';
  const COUNTER_Y_FULL = IS_WIDE ? Math.round(H * 0.77) : Math.round(H * 0.745);
  const COUNTER_Y_LOW = IS_WIDE ? Math.round(H * 0.86) : Math.round(H * 0.855);
  let activeFloorY = COUNTER_Y_FULL;

  // ---------------- Math & Seeded Random ----------------
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const eOut = u => 1 - Math.pow(1 - cl(u), 3);
  const eBack = u => {{
    const x = cl(u);
    const c1 = 1.70158, c3 = c1 + 1;
    return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
  }};
  const hashStr = s => {{
    let h = 2166136261 >>> 0;
    const str = String(s || '');
    for (let i = 0; i < str.length; i++) {{
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }}
    return h >>> 0;
  }};
  function makeRng(seed) {{
    let s = (seed >>> 0) || 1;
    return () => {{
      s = (Math.imul(1664525, s) + 1013904223) >>> 0;
      return s / 4294967296;
    }};
  }}
  function envAt(t) {{
    if (!ENV.length) return Math.abs(Math.sin(t * 11)) * 0.55;
    const i = Math.floor(t * 60);
    return i >= 0 && i < ENV.length ? ENV[i] : 0;
  }}

  // ---------------- Procedural Vintage Kraft Paper Grain ----------------
  const grainCv = document.createElement('canvas');
  grainCv.width = 512; grainCv.height = 512;
  (() => {{
    const g = grainCv.getContext('2d');
    const img = g.createImageData(512, 512);
    const rng = makeRng(982451);
    for (let i = 0; i < img.data.length; i += 4) {{
      const n = 218 + Math.floor((rng() - 0.5) * 56);
      img.data[i] = Math.min(255, n + 4);
      img.data[i + 1] = Math.min(255, n);
      img.data[i + 2] = Math.max(0, n - 8);
      img.data[i + 3] = 255;
    }}
    g.putImageData(img, 0, 0);
    // Tiny cellulose fibers & print speckles
    for (let k = 0; k < 260; k++) {{
      const x = rng() * 512, y = rng() * 512;
      const len = 3 + rng() * 14, ang = rng() * Math.PI * 2;
      g.strokeStyle = rng() > 0.45 ? 'rgba(60,42,26,0.16)' : 'rgba(255,248,228,0.22)';
      g.lineWidth = 0.7 + rng() * 0.8;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
      g.stroke();
    }}
    for (let k = 0; k < 180; k++) {{
      const x = rng() * 512, y = rng() * 512, r = 0.6 + rng() * 1.4;
      g.fillStyle = rng() > 0.5 ? 'rgba(42,30,18,0.13)' : 'rgba(255,250,235,0.18)';
      g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    }}
  }})();

  // ---------------- Ink-Craft Primitives ----------------
  function inkLine(c, x1, y1, x2, y2, lw = 4, col = INK, jitter = 1.4, seed = 1) {{
    const rng = makeRng(seed);
    c.save();
    c.strokeStyle = col;
    c.lineWidth = lw;
    c.lineCap = 'round';
    c.lineJoin = 'round';
    c.beginPath();
    c.moveTo(x1 + (rng() - 0.5) * jitter, y1 + (rng() - 0.5) * jitter);
    const mx = (x1 + x2) * 0.5 + (rng() - 0.5) * jitter * 1.5;
    const my = (y1 + y2) * 0.5 + (rng() - 0.5) * jitter * 1.5;
    c.quadraticCurveTo(mx, my, x2 + (rng() - 0.5) * jitter, y2 + (rng() - 0.5) * jitter);
    c.stroke();
    c.restore();
  }}

  function hatchRect(c, x, y, w, h, spacing = 10, angleDeg = -35, alpha = 0.22, col = INK) {{
    c.save();
    c.beginPath();
    c.rect(x, y, w, h);
    c.clip();
    c.strokeStyle = col;
    c.globalAlpha *= alpha;
    c.lineWidth = 1.6;
    const rad = angleDeg * Math.PI / 180;
    const dx = Math.cos(rad), dy = Math.sin(rad);
    const nx = -dy, ny = dx;
    const cx = x + w * 0.5, cy = y + h * 0.5;
    const diag = Math.hypot(w, h);
    for (let d = -diag; d <= diag; d += spacing) {{
      const px = cx + nx * d, py = cy + ny * d;
      c.beginPath();
      c.moveTo(px - dx * diag, py - dy * diag);
      c.lineTo(px + dx * diag, py + dy * diag);
      c.stroke();
    }}
    c.restore();
  }}

  function hatchCircle(c, cx, cy, r, spacing = 9, angleDeg = -38, alpha = 0.16) {{
    c.save();
    c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2); c.clip();
    hatchRect(c, cx - r, cy - r, r * 2, r * 2, spacing, angleDeg, alpha, INK);
    c.restore();
  }}

  function roundRectPath(c, x, y, w, h, r) {{
    const rr = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.roundRect(x, y, w, h, rr);
  }}

  function fitFont(c, text, startPx, maxW, weight = 900, fam = FONT) {{
    let z = startPx;
    while (z > 18) {{
      c.font = `${{weight}} ${{z}}px ${{fam}}`;
      if (c.measureText(text).width <= maxW) return z;
      z -= 2;
    }}
    return 18;
  }}

  function wrapLines(c, text, size, maxW, weight = 800, fam = FONT) {{
    c.font = `${{weight}} ${{size}}px ${{fam}}`;
    const words = String(text || '').split(/\\s+/).filter(Boolean);
    const out = [];
    let cur = '';
    for (const w of words) {{
      const nxt = cur ? cur + ' ' + w : w;
      if (c.measureText(nxt).width > maxW && cur) {{
        out.push(cur);
        cur = w;
      }} else {{
        cur = nxt;
      }}
    }}
    if (cur) out.push(cur);
    return out;
  }}

  function buildTornPoly(w, h, seed, jag = 7) {{
    const rng = makeRng(seed);
    const pts = [];
    const topSteps = Math.max(8, Math.round(w / 32));
    for (let i = 0; i <= topSteps; i++) {{
      pts.push([-w / 2 + w * i / topSteps, -h / 2 + (rng() - 0.5) * jag * 0.85]);
    }}
    const sideSteps = Math.max(4, Math.round(h / 20));
    for (let i = 1; i < sideSteps; i++) {{
      pts.push([w / 2 + (rng() - 0.5) * jag * 1.9, -h / 2 + h * i / sideSteps]);
    }}
    for (let i = topSteps; i >= 0; i--) {{
      pts.push([-w / 2 + w * i / topSteps, h / 2 + (rng() - 0.5) * jag * 0.85]);
    }}
    for (let i = sideSteps - 1; i > 0; i--) {{
      pts.push([-w / 2 + (rng() - 0.5) * jag * 1.9, -h / 2 + h * i / sideSteps]);
    }}
    return pts;
  }}

  function drawPoly(c, pts) {{
    c.beginPath();
    pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
    c.closePath();
  }}

  function drawTornRibbon(c, text, cx, cy, maxW, styleId, tiltDeg, pop, seed = 101, fontSizeBase = 0) {{
    text = cleanDisp(text);
    if (!text || pop <= 0.01) return;
    const sty = RIBBON_MAP[styleId] || RIBBON_MAP.do || {{ bg: '#c6392c', fg: '#fff8e8' }};
    const up = String(text).trim().toUpperCase();
    const base = fontSizeBase || (IS_WIDE ? 46 : 56);
    const fsz = fitFont(c, up, base, maxW - 76, 900, FONT);
    c.font = `900 ${{fsz}}px ${{FONT}}`;
    const tw = c.measureText(up).width;
    const rw = Math.min(maxW, Math.max(240, tw + 74));
    const rh = Math.round(fsz * 1.72);
    const sc = eBack(pop);
    const outer = buildTornPoly(rw + 10, rh + 10, seed, 9);
    const inner = buildTornPoly(rw, rh, seed + 17, 7);

    c.save();
    c.translate(cx, cy);
    c.rotate((tiltDeg * Math.PI) / 180);
    c.scale(sc, sc);
    // Drop shadow
    c.save();
    c.translate(6, 9);
    drawPoly(c, outer);
    c.fillStyle = 'rgba(18,12,8,0.42)';
    c.fill();
    c.restore();
    // White torn paper rim
    drawPoly(c, outer);
    c.fillStyle = 'rgba(255,250,238,0.88)';
    c.fill();
    // Colored strip
    drawPoly(c, inner);
    c.fillStyle = sty.bg;
    c.fill();
    // Subtle grain lines inside strip
    hatchRect(c, -rw / 2, -rh / 2, rw, rh, 14, -18, 0.06, '#000');
    // Text
    c.font = `900 ${{fsz}}px ${{FONT}}`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = 'rgba(0,0,0,0.22)';
    c.fillText(up, 2, 3, rw - 44);
    c.fillStyle = sty.fg;
    c.fillText(up, 0, 1, rw - 44);
    c.restore();
  }}

  // ---------------- Backdrops (16 Sunburst + 16 Interiors) ----------------
  function drawSunburst(c, pal, moodId, t, cx, cy, hLimit) {{
    const [c1, c2, c3] = pal || ['#dfa928', '#bf8b1d', '#f5d76e'];
    c.fillStyle = c2;
    c.fillRect(0, 0, W, hLimit + 10);
    const isStarry = moodId === 'dem_tri_tue' || moodId === 'tim_bi_an' || moodId === 'xanh_bien_sau';
    if (isStarry) {{
      const g = c.createRadialGradient(cx, cy * 0.8, 30, cx, cy * 0.8, Math.max(W, H) * 0.85);
      g.addColorStop(0, c3 + '33');
      g.addColorStop(0.45, c1);
      g.addColorStop(1, c2);
      c.fillStyle = g;
      c.fillRect(0, 0, W, hLimit + 10);
      const rng = makeRng(hashStr(moodId));
      for (let i = 0; i < 160; i++) {{
        const sx = rng() * W, sy = rng() * hLimit;
        const sr = 0.8 + rng() * 2.2;
        const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * (1.2 + rng() * 1.8) + i));
        c.fillStyle = `rgba(246,240,222,${{(tw * (0.3 + rng() * 0.55)).toFixed(2)}})`;
        c.beginPath(); c.arc(sx, sy, sr, 0, Math.PI * 2); c.fill();
      }}
      // Chalk dust smudge clouds
      for (let i = 0; i < 6; i++) {{
        const px = rng() * W, py = rng() * hLimit * 0.8, rad = 110 + rng() * 190;
        const mg = c.createRadialGradient(px, py, 10, px, py, rad);
        mg.addColorStop(0, 'rgba(255,250,240,0.06)');
        mg.addColorStop(1, 'rgba(255,250,240,0)');
        c.fillStyle = mg;
        c.fillRect(px - rad, py - rad, rad * 2, rad * 2);
      }}
      return;
    }}
    // Wavy vintage paper sunburst rays
    const rays = 16;
    const maxR = Math.hypot(W, hLimit) * 1.05;
    const rot = t * 0.045;
    c.save();
    c.translate(cx, cy);
    for (let i = 0; i < rays; i++) {{
      const a0 = rot + (i / rays) * Math.PI * 2;
      const a1 = rot + ((i + 0.52) / rays) * Math.PI * 2;
      c.beginPath();
      c.moveTo(0, 0);
      const segs = 12;
      for (let s = 1; s <= segs; s++) {{
        const r = (s / segs) * maxR;
        const wave = Math.sin(s * 0.85 + i * 1.7 + t * 0.5) * 0.028;
        c.lineTo(Math.cos(a0 + wave) * r, Math.sin(a0 + wave) * r);
      }}
      for (let s = segs; s >= 1; s--) {{
        const r = (s / segs) * maxR;
        const wave = Math.sin(s * 0.85 + i * 1.7 + t * 0.5) * 0.028;
        c.lineTo(Math.cos(a1 + wave) * r, Math.sin(a1 + wave) * r);
      }}
      c.closePath();
      c.fillStyle = i % 2 === 0 ? c1 : c3;
      c.globalAlpha = i % 2 === 0 ? 0.55 : 0.24;
      c.fill();
    }}
    c.globalAlpha = 1;
    const rg = c.createRadialGradient(0, -40, 20, 0, -40, maxR * 0.72);
    rg.addColorStop(0, 'rgba(255,244,205,0.22)');
    rg.addColorStop(0.55, 'rgba(0,0,0,0)');
    rg.addColorStop(1, 'rgba(18,10,4,0.34)');
    c.fillStyle = rg;
    c.fillRect(-W, -H, W * 2, H * 2);
    c.restore();
  }}

  function drawInteriorBase(c, wallCol, accentCol, yFloor, seed) {{
    c.fillStyle = wallCol;
    c.fillRect(0, 0, W, yFloor + 12);
    // Faint plaster brick speckles
    const rng = makeRng(seed);
    c.save();
    for (let i = 0; i < 8; i++) {{
      const bx = rng() * (W - 160), by = rng() * (yFloor * 0.55), bw = 70 + rng() * 90, bh = 28 + rng() * 20;
      c.fillStyle = 'rgba(120,90,60,0.09)';
      c.fillRect(bx, by, bw, bh);
      c.strokeStyle = 'rgba(80,55,35,0.14)';
      c.lineWidth = 2;
      c.strokeRect(bx, by, bw, bh);
    }}
    c.restore();
    // Subtle corner shadow hatching
    hatchRect(c, 0, 0, W * 0.16, yFloor, 13, -38, 0.08, accentCol);
    hatchRect(c, W * 0.84, 0, W * 0.16, yFloor, 13, 38, 0.08, accentCol);
  }}

  function drawWallShelf(c, x, y, w, wood = '#8b5e36') {{
    c.fillStyle = 'rgba(20,12,6,0.22)';
    c.fillRect(x + 6, y + 10, w, 24);
    c.fillStyle = wood;
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.fillRect(x, y, w, 24);
    c.strokeRect(x, y, w, 24);
    hatchRect(c, x, y + 12, w, 12, 8, -20, 0.25);
  }}

  function drawWindowGrid(c, x, y, w, h, sky = '#e9e2ca') {{
    c.save();
    c.fillStyle = sky;
    c.fillRect(x, y, w, h);
    c.strokeStyle = '#755032';
    c.lineWidth = 10;
    c.strokeRect(x, y, w, h);
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.strokeRect(x - 5, y - 5, w + 10, h + 10);
    // Mullions
    c.fillStyle = '#7d5536';
    c.fillRect(x + w * 0.33, y, 10, h);
    c.fillRect(x + w * 0.66, y, 10, h);
    c.fillRect(x, y + h * 0.5, w, 10);
    c.strokeStyle = INK;
    c.lineWidth = 3;
    c.strokeRect(x + w * 0.33, y, 10, h);
    c.strokeRect(x + w * 0.66, y, 10, h);
    c.strokeRect(x, y + h * 0.5, w, 10);
    c.restore();
  }}

  function drawPendantLamp(c, x, yTop, cordLen, shadeCol = '#47765c', t = 0) {{
    const sway = Math.sin(t * 1.4) * 3;
    c.save();
    c.strokeStyle = INK;
    c.lineWidth = 4;
    c.beginPath(); c.moveTo(x, yTop); c.lineTo(x + sway, yTop + cordLen); c.stroke();
    c.translate(x + sway, yTop + cordLen);
    // Warm glow cone
    const lg = c.createRadialGradient(0, 35, 10, 0, 120, 260);
    lg.addColorStop(0, 'rgba(255,236,160,0.45)');
    lg.addColorStop(1, 'rgba(255,236,160,0)');
    c.fillStyle = lg;
    c.beginPath(); c.arc(0, 60, 260, 0, Math.PI * 2); c.fill();
    // Shade
    c.fillStyle = shadeCol;
    c.strokeStyle = INK;
    c.lineWidth = 4.5;
    c.beginPath();
    c.moveTo(-22, 0);
    c.lineTo(22, 0);
    c.lineTo(66, 46);
    c.lineTo(-66, 46);
    c.closePath();
    c.fill(); c.stroke();
    // Bulb
    c.fillStyle = '#fff3b8';
    c.beginPath(); c.arc(0, 48, 16, 0, Math.PI); c.fill(); c.stroke();
    c.restore();
  }}

  function drawACUnit(c, x, y, w, h) {{
    c.save();
    c.fillStyle = '#eef2ee';
    c.strokeStyle = INK;
    c.lineWidth = 4;
    roundRectPath(c, x, y, w, h, 10); c.fill(); c.stroke();
    c.fillStyle = '#b9c6c4';
    c.fillRect(x + 12, y + h - 22, w - 24, 10);
    c.strokeRect(x + 12, y + h - 22, w - 24, 10);
    c.fillStyle = '#405359';
    c.fillRect(x + w - 42, y + 18, 22, 10);
    c.fillStyle = '#38a169';
    c.beginPath(); c.arc(x + w - 54, y + 23, 5, 0, Math.PI * 2); c.fill();
    c.font = `800 ${{Math.round(h * 0.25)}}px ${{FONT}}`;
    c.fillStyle = '#2d4048';
    c.textAlign = 'left'; c.textBaseline = 'middle';
    c.fillText('MÁY LẠNH', x + 16, y + h * 0.42);
    c.restore();
  }}

  function drawBackdrop(c, bgId, gradeId, t) {{
    const bg = BG_MAP[bgId] || BG_MAP.nang_am || {{ id: 'nang_am', kind: 'sunburst', palette: ['#dfa928', '#bf8b1d', '#f5d76e'] }};
    if (bg.kind === 'sunburst') {{
      drawSunburst(c, bg.palette, bg.id, t, W * 0.5, COUNTER_Y * 0.58, H);
      return;
    }}
    const id = bg.id;
    const pal = bg.palette || ['#e6dcc2', '#a5794d', '#4b6a58', '#8e887f'];
    drawInteriorBase(c, pal[0], pal[1], H, hashStr(id));
    // Warm shaded floor strip below COUNTER_Y so low_ledge/floating/no_desk never show stale frames
    c.fillStyle = pal[1];
    c.globalAlpha = 0.22;
    c.fillRect(0, COUNTER_Y, W, H - COUNTER_Y + 40);
    c.globalAlpha = 1;
    c.strokeStyle = INK; c.lineWidth = 4;
    c.beginPath(); c.moveTo(-40, COUNTER_Y); c.lineTo(W + 40, COUNTER_Y); c.stroke();

    if (id === 'xuong_in') {{
      // Window centered-right
      drawWindowGrid(c, W * 0.22, COUNTER_Y * 0.22, W * 0.56, COUNTER_Y * 0.42, '#f5ecd2');
      // Tall wooden cabinet left
      c.fillStyle = '#a06e41'; c.strokeStyle = INK; c.lineWidth = 4.5;
      c.fillRect(-10, COUNTER_Y * 0.36, W * 0.27, COUNTER_Y * 0.66);
      c.strokeRect(-10, COUNTER_Y * 0.36, W * 0.27, COUNTER_Y * 0.66);
      hatchRect(c, -10, COUNTER_Y * 0.36, W * 0.27, COUNTER_Y * 0.66, 12, -8, 0.14);
      c.strokeRect(18, COUNTER_Y * 0.42, W * 0.10, COUNTER_Y * 0.50);
      c.strokeRect(W * 0.125, COUNTER_Y * 0.42, W * 0.10, COUNTER_Y * 0.50);
      c.fillStyle = '#e5be67';
      c.beginPath(); c.arc(W * 0.10, COUNTER_Y * 0.64, 7, 0, Math.PI * 2); c.fill(); c.stroke();
      c.beginPath(); c.arc(W * 0.15, COUNTER_Y * 0.64, 7, 0, Math.PI * 2); c.fill(); c.stroke();
      // Printing press stack right
      const px = W * 0.60, pw = W * 0.42;
      c.fillStyle = '#8b8780';
      c.fillRect(px, COUNTER_Y * 0.50, pw, COUNTER_Y * 0.52);
      c.strokeRect(px, COUNTER_Y * 0.50, pw, COUNTER_Y * 0.52);
      for (let i = 0; i < 4; i++) {{
        const ry = COUNTER_Y * 0.53 + i * 54;
        c.fillStyle = i % 2 === 0 ? '#a8a39a' : '#736f69';
        roundRectPath(c, px + 18, ry, pw - 36, 36, 18); c.fill(); c.stroke();
        c.fillStyle = '#c84638';
        c.fillRect(px - 10, ry + 6, 34, 24); c.strokeRect(px - 10, ry + 6, 34, 24);
      }}
      c.fillStyle = '#b93f32';
      roundRectPath(c, px + 44, COUNTER_Y * 0.72, 178, 42, 6); c.fill(); c.stroke();
      c.font = `900 24px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('MÁY IN SỐ 1', px + 133, COUNTER_Y * 0.72 + 22);
      // Hanging green lamp
      drawPendantLamp(c, W * 0.78, 0, COUNTER_Y * 0.25, '#4c7a5f', t);
    }} else if (id === 'tiem_may_lanh') {{
      const s1 = COUNTER_Y * 0.30, s2 = COUNTER_Y * 0.56;
      drawWallShelf(c, W * 0.05, s1, W * 0.90, '#785a3a');
      drawWallShelf(c, W * 0.05, s2, W * 0.90, '#785a3a');
      drawACUnit(c, W * 0.10, s1 - 92, IS_WIDE ? 290 : 300, 92);
      drawACUnit(c, W * 0.54, s1 - 92, IS_WIDE ? 290 : 300, 92);
      drawACUnit(c, W * 0.08, s2 - 96, IS_WIDE ? 310 : 340, 96);
      // Gas canisters
      [['#c2463a', 'GAS'], ['#3a7da6', 'GAS'], ['#4a8a68', 'R32']].forEach(([col, lbl], idx) => {{
        const gx = W * 0.58 + idx * (IS_WIDE ? 115 : 108), gy = s2 - 118;
        c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 4;
        roundRectPath(c, gx, gy, 88, 118, 22); c.fill(); c.stroke();
        c.fillStyle = CREAM; c.font = `900 24px ${{FONT}}`; c.textAlign = 'center';
        c.fillText(lbl, gx + 44, gy + 64);
      }});
      // Floor fan outlines lower
      [W * 0.28, W * 0.72].forEach(fx => {{
        c.fillStyle = '#9aa8a6'; c.strokeStyle = INK; c.lineWidth = 4;
        roundRectPath(c, fx - 110, COUNTER_Y - 190, 220, 190, 16); c.fill(); c.stroke();
        c.fillStyle = '#738280';
        c.beginPath(); c.arc(fx, COUNTER_Y - 96, 70, 0, Math.PI * 2); c.fill(); c.stroke();
      }});
    }} else if (id === 'quan_nuoc') {{
      // Teal textured wall + striped red/cream awning
      drawSunburst(c, ['#2d7f8c', '#1e5b66', '#4ba3ad'], 'xanh_ngoc_diu', t, W * 0.5, COUNTER_Y * 0.5, COUNTER_Y);
      const ax = IS_WIDE ? W * 0.05 : 28, ay = COUNTER_Y * 0.50, aw = IS_WIDE ? 380 : 350;
      const stripes = 7;
      for (let i = 0; i < stripes; i++) {{
        c.fillStyle = i % 2 === 0 ? '#c44234' : '#f4ebd6';
        c.strokeStyle = INK; c.lineWidth = 3.5;
        c.beginPath();
        c.moveTo(ax + (aw / stripes) * i, ay);
        c.lineTo(ax + (aw / stripes) * (i + 1), ay);
        c.lineTo(ax + (aw / stripes) * (i + 1) + 10, ay + 64);
        c.lineTo(ax + (aw / stripes) * i - 10, ay + 64);
        c.closePath(); c.fill(); c.stroke();
      }}
      // Glass counter & sign
      c.fillStyle = '#c84234'; c.strokeStyle = INK; c.lineWidth = 4;
      c.fillRect(ax + 12, ay + 64, aw - 24, 150); c.strokeRect(ax + 12, ay + 64, aw - 24, 150);
      c.fillStyle = '#e8c456';
      for (let j = 0; j < 3; j++) {{
        roundRectPath(c, ax + 54 + j * 94, ay + 96, 46, 86, 8); c.fill(); c.stroke();
      }}
      c.fillStyle = CREAM; c.fillRect(ax + 18, ay + 190, aw - 36, 44); c.strokeRect(ax + 18, ay + 190, aw - 36, 44);
      c.font = `900 28px ${{FONT}}`; c.fillStyle = '#8f251b'; c.textAlign = 'center';
      c.fillText('NƯỚC MÍA', ax + aw / 2, ay + 214);
    }} else if (id === 'san_thuong_dem') {{
      drawSunburst(c, ['#1f303d', '#142029', '#4a6b7a'], 'dem_tri_tue', t, W * 0.5, COUNTER_Y * 0.4, COUNTER_Y);
      const rng = makeRng(4412);
      for (let i = 0; i < 14; i++) {{
        const bw = 60 + rng() * 90, bh = 140 + rng() * 300, bx = i * (W / 13) - 20;
        c.fillStyle = '#18242c'; c.strokeStyle = INK; c.lineWidth = 3.5;
        c.fillRect(bx, COUNTER_Y - bh, bw, bh + 10); c.strokeRect(bx, COUNTER_Y - bh, bw, bh + 10);
        for (let wy = COUNTER_Y - bh + 22; wy < COUNTER_Y - 26; wy += 32) {{
          for (let wx = bx + 12; wx < bx + bw - 20; wx += 24) {{
            if (rng() > 0.45) {{
              c.fillStyle = rng() > 0.2 ? '#f0c869' : '#7ec2c2';
              c.fillRect(wx, wy, 12, 16);
            }}
          }}
        }}
      }}
    }} else {{
      // Rich thematic interior composition for the other 12 interiors
      const winX = W * 0.20, winW = W * 0.60;
      if (id === 'lop_hoc') {{
        c.fillStyle = '#2d5946'; c.strokeStyle = '#7d5533'; c.lineWidth = 14;
        c.fillRect(W * 0.10, COUNTER_Y * 0.24, W * 0.80, COUNTER_Y * 0.44);
        c.strokeRect(W * 0.10, COUNTER_Y * 0.24, W * 0.80, COUNTER_Y * 0.44);
        c.strokeStyle = INK; c.lineWidth = 4; c.strokeRect(W * 0.10 - 7, COUNTER_Y * 0.24 - 7, W * 0.80 + 14, COUNTER_Y * 0.44 + 14);
        c.font = `700 38px ${{HAND}}`; c.fillStyle = 'rgba(245,240,224,0.68)'; c.textAlign = 'center';
        c.fillText('HỌC · HỎI · HIỂU · HÀNH', W * 0.5, COUNTER_Y * 0.42);
      }} else if (id === 'studio_podcast') {{
        // Acoustic foam diamond grid
        c.strokeStyle = 'rgba(18,22,26,0.45)'; c.lineWidth = 3;
        for (let y = 20; y < COUNTER_Y; y += 72) {{
          for (let x = 0; x < W; x += 72) {{
            c.fillStyle = (Math.floor(x / 72) + Math.floor(y / 72)) % 2 === 0 ? '#3e4852' : '#2a323a';
            c.fillRect(x, y, 70, 70);
          }}
        }}
        c.fillStyle = '#d94c38'; c.strokeStyle = INK; c.lineWidth = 5;
        roundRectPath(c, W * 0.5 - 140, COUNTER_Y * 0.24, 280, 74, 14); c.fill(); c.stroke();
        c.font = `900 36px ${{FONT}}`; c.fillStyle = '#fff8e0'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('ON AIR', W * 0.5, COUNTER_Y * 0.24 + 38);
      }} else if (id === 'quan_ca_phe') {{
        // Espresso machine, chalkboard menu & hanging mugs
        drawWallShelf(c, W * 0.06, COUNTER_Y * 0.28, W * 0.42, '#6f4e37');
        c.fillStyle = '#2b2927'; c.strokeStyle = '#8b6239'; c.lineWidth = 10;
        c.fillRect(W * 0.56, COUNTER_Y * 0.24, W * 0.36, COUNTER_Y * 0.34);
        c.strokeRect(W * 0.56, COUNTER_Y * 0.24, W * 0.36, COUNTER_Y * 0.34);
        c.font = `700 ${{IS_WIDE ? 28 : 34}}px ${{HAND}}`; c.fillStyle = '#f5e6c8'; c.textAlign = 'center';
        c.fillText('MENU CÀ PHÊ', W * 0.74, COUNTER_Y * 0.32);
        c.font = `700 ${{IS_WIDE ? 22 : 26}}px ${{HAND}}`; c.fillStyle = '#e8c456';
        c.fillText('Bạc xỉu · Nâu đá · Trà đào', W * 0.74, COUNTER_Y * 0.41);
        c.fillText('Rang xay mỗi sáng', W * 0.74, COUNTER_Y * 0.49);
        // Hanging warm cups on hooks
        for (let i = 0; i < 4; i++) {{
          const mx = W * 0.10 + i * W * 0.095, my = COUNTER_Y * 0.34;
          c.fillStyle = ['#efe5cc', '#c85a47', '#4c806c', '#d9a441'][i]; c.strokeStyle = INK; c.lineWidth = 3.5;
          roundRectPath(c, mx, my, 42, 48, 8); c.fill(); c.stroke();
        }}
        // Silver espresso machine silhouette
        c.fillStyle = '#b9c0c2'; c.strokeStyle = INK; c.lineWidth = 5;
        roundRectPath(c, W * 0.10, COUNTER_Y * 0.62, W * 0.30, COUNTER_Y * 0.38, 12); c.fill(); c.stroke();
        c.fillStyle = '#404648'; c.fillRect(W * 0.14, COUNTER_Y * 0.68, W * 0.22, 44); c.strokeRect(W * 0.14, COUNTER_Y * 0.68, W * 0.22, 44);
        c.fillStyle = '#c84638'; c.beginPath(); c.arc(W * 0.25, COUNTER_Y * 0.80, 14, 0, Math.PI * 2); c.fill(); c.stroke();
        drawPendantLamp(c, W * 0.26, 0, COUNTER_Y * 0.16, '#c87c3e', t);
      }} else if (id === 'nha_sach') {{
        // Arched wooden bookcases + rolling ladder
        const rng = makeRng(hashStr(id));
        [COUNTER_Y * 0.28, COUNTER_Y * 0.50, COUNTER_Y * 0.72].forEach(sy => {{
          drawWallShelf(c, W * 0.05, sy, W * 0.90, '#7c5233');
          let bx = W * 0.07;
          while (bx < W * 0.90) {{
            const bw = 22 + rng() * 26, bh = 86 + rng() * 48;
            c.fillStyle = ['#b94a3e', '#3d6e8f', '#d8a944', '#4a7d58', '#7d5a8a'][Math.floor(rng() * 5)];
            c.strokeStyle = INK; c.lineWidth = 3.2;
            c.fillRect(bx, sy - bh, bw, bh); c.strokeRect(bx, sy - bh, bw, bh);
            bx += bw + 5;
          }}
        }});
        // Leaning wooden ladder
        c.strokeStyle = '#6f4222'; c.lineWidth = 10;
        c.beginPath(); c.moveTo(W * 0.74, COUNTER_Y); c.lineTo(W * 0.82, COUNTER_Y * 0.18); c.stroke();
        c.beginPath(); c.moveTo(W * 0.82, COUNTER_Y); c.lineTo(W * 0.90, COUNTER_Y * 0.18); c.stroke();
        for (let r = 1; r <= 5; r++) {{
          const ry = COUNTER_Y - r * (COUNTER_Y * 0.14);
          const rx = W * 0.74 + r * (W * 0.014);
          c.beginPath(); c.moveTo(rx, ry); c.lineTo(rx + W * 0.08, ry); c.stroke();
        }}
        c.fillStyle = '#3d6e8f'; c.strokeStyle = INK; c.lineWidth = 4;
        roundRectPath(c, W * 0.31, COUNTER_Y * 0.08, W * 0.38, 56, 8); c.fill(); c.stroke();
        c.font = `900 28px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('GÓC ĐỌC SÁCH', W * 0.5, COUNTER_Y * 0.08 + 29);
      }} else if (id === 'phong_kham') {{
        // Red medical cross emblem, eye chart & medicine cabinet
        c.fillStyle = '#fffdf8'; c.strokeStyle = '#4a857e'; c.lineWidth = 5;
        c.fillRect(W * 0.08, COUNTER_Y * 0.18, W * 0.24, COUNTER_Y * 0.44);
        c.strokeRect(W * 0.08, COUNTER_Y * 0.18, W * 0.24, COUNTER_Y * 0.44);
        c.fillStyle = INK; c.textAlign = 'center';
        ['E', 'M C', 'H N T', 'O A S U'].forEach((row, ri) => {{
          c.font = `900 ${{Math.max(14, 38 - ri * 7)}}px ${{FONT}}`;
          c.fillText(row, W * 0.20, COUNTER_Y * 0.25 + ri * 46);
        }});
        c.fillStyle = '#fffdf8'; c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.arc(W * 0.50, COUNTER_Y * 0.30, 68, 0, Math.PI * 2); c.fill(); c.stroke();
        c.fillStyle = '#c84234';
        c.fillRect(W * 0.50 - 16, COUNTER_Y * 0.30 - 44, 32, 88);
        c.fillRect(W * 0.50 - 44, COUNTER_Y * 0.30 - 16, 88, 32);
        // Glass medicine cabinet right
        c.fillStyle = '#c8e4e0'; c.strokeStyle = INK; c.lineWidth = 5;
        c.fillRect(W * 0.68, COUNTER_Y * 0.20, W * 0.24, COUNTER_Y * 0.48);
        c.strokeRect(W * 0.68, COUNTER_Y * 0.20, W * 0.24, COUNTER_Y * 0.48);
        c.strokeRect(W * 0.68, COUNTER_Y * 0.44, W * 0.24, 6);
        drawPendantLamp(c, W * 0.80, 0, COUNTER_Y * 0.13, '#5ca39b', t);
      }} else if (id === 'quay_ngan_hang') {{
        // Marble pillars, circular steel vault door & rate board
        [W * 0.08, W * 0.86].forEach(px => {{
          c.fillStyle = '#cfd8df'; c.strokeStyle = INK; c.lineWidth = 5;
          c.fillRect(px, 0, W * 0.07, COUNTER_Y); c.strokeRect(px, 0, W * 0.07, COUNTER_Y);
          hatchRect(c, px, 0, W * 0.07, COUNTER_Y, 12, 0, 0.14);
        }});
        c.fillStyle = '#60707c'; c.strokeStyle = INK; c.lineWidth = 7;
        c.beginPath(); c.arc(W * 0.29, COUNTER_Y * 0.56, IS_WIDE ? 132 : 148, 0, Math.PI * 2); c.fill(); c.stroke();
        c.fillStyle = '#8b9aa6';
        c.beginPath(); c.arc(W * 0.29, COUNTER_Y * 0.56, IS_WIDE ? 96 : 108, 0, Math.PI * 2); c.fill(); c.stroke();
        for (let a = 0; a < 6; a++) {{
          const ang = a * Math.PI / 3;
          c.strokeStyle = '#e5b74a'; c.lineWidth = 8;
          c.beginPath(); c.moveTo(W * 0.29, COUNTER_Y * 0.56);
          c.lineTo(W * 0.29 + Math.cos(ang) * 74, COUNTER_Y * 0.56 + Math.sin(ang) * 74); c.stroke();
        }}
        c.fillStyle = '#1d364d'; c.strokeStyle = '#d3a13b'; c.lineWidth = 7;
        c.fillRect(W * 0.53, COUNTER_Y * 0.20, W * 0.29, COUNTER_Y * 0.34);
        c.strokeRect(W * 0.53, COUNTER_Y * 0.20, W * 0.29, COUNTER_Y * 0.34);
        c.font = `900 28px ${{FONT}}`; c.fillStyle = '#f2c95f'; c.textAlign = 'center';
        c.fillText('TÀI CHÍNH · LÃI SUẤT', W * 0.675, COUNTER_Y * 0.28);
        c.font = `800 26px ${{FONT}}`; c.fillStyle = '#7de0a6';
        c.fillText('TIẾT KIỆM  +6.2%', W * 0.675, COUNTER_Y * 0.39);
        c.fillStyle = '#f2e8cf'; c.fillText('ĐẦU TƯ  +11.5%', W * 0.675, COUNTER_Y * 0.47);
      }} else if (id === 'cua_hang_ban_le') {{
        // Clothing rack + price tags + standing mirror
        c.strokeStyle = '#3a3530'; c.lineWidth = 9;
        c.beginPath(); c.moveTo(W * 0.08, COUNTER_Y * 0.36); c.lineTo(W * 0.62, COUNTER_Y * 0.36); c.stroke();
        c.beginPath(); c.moveTo(W * 0.10, COUNTER_Y * 0.36); c.lineTo(W * 0.10, COUNTER_Y); c.stroke();
        c.beginPath(); c.moveTo(W * 0.60, COUNTER_Y * 0.36); c.lineTo(W * 0.60, COUNTER_Y); c.stroke();
        ['#c84b3b', '#3d6e8f', '#e0a938', '#4a8560', '#8d5b8c'].forEach((col, i) => {{
          const gx = W * 0.14 + i * W * 0.09;
          c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 4;
          roundRectPath(c, gx, COUNTER_Y * 0.40, 62, 165, 10); c.fill(); c.stroke();
          c.fillStyle = '#f2e8cf'; c.fillRect(gx + 14, COUNTER_Y * 0.42, 34, 24);
        }});
        c.fillStyle = '#d8e8ec'; c.strokeStyle = '#9f6b43'; c.lineWidth = 10;
        roundRectPath(c, W * 0.69, COUNTER_Y * 0.24, W * 0.21, COUNTER_Y * 0.62, 80); c.fill(); c.stroke();
        c.fillStyle = '#c83e2e'; c.strokeStyle = INK; c.lineWidth = 4;
        roundRectPath(c, W * 0.22, COUNTER_Y * 0.12, W * 0.46, 58, 10); c.fill(); c.stroke();
        c.font = `900 30px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('SALE -50% HÔM NAY', W * 0.45, COUNTER_Y * 0.12 + 30);
      }} else if (id === 'nha_bep') {{
        // Tile wall, hanging pans rack & warm range hood
        c.strokeStyle = 'rgba(130,100,70,0.22)'; c.lineWidth = 2.5;
        for (let y = 0; y < COUNTER_Y; y += 64) {{ c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }}
        for (let x = 0; x < W; x += 96) {{ c.beginPath(); c.moveTo(x, 0); c.lineTo(x, COUNTER_Y); c.stroke(); }}
        c.fillStyle = '#9aa3a6'; c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.moveTo(W * 0.34, 0); c.lineTo(W * 0.66, 0); c.lineTo(W * 0.74, COUNTER_Y * 0.28); c.lineTo(W * 0.26, COUNTER_Y * 0.28); c.closePath(); c.fill(); c.stroke();
        c.strokeStyle = INK; c.lineWidth = 6;
        c.beginPath(); c.moveTo(W * 0.08, COUNTER_Y * 0.40); c.lineTo(W * 0.42, COUNTER_Y * 0.40); c.stroke();
        [W * 0.14, W * 0.25, W * 0.35].forEach((px, i) => {{
          c.fillStyle = i === 1 ? '#b85038' : '#4a4e52'; c.lineWidth = 4.5;
          c.beginPath(); c.moveTo(px, COUNTER_Y * 0.40); c.lineTo(px, COUNTER_Y * 0.52); c.stroke();
          c.beginPath(); c.arc(px, COUNTER_Y * 0.58, 38 + i * 5, 0, Math.PI * 2); c.fill(); c.stroke();
        }});
        drawWindowGrid(c, W * 0.62, COUNTER_Y * 0.34, W * 0.28, COUNTER_Y * 0.32, '#f5ecd2');
      }} else if (id === 'phong_toa') {{
        // Wood columns, golden scales of justice & gavel emblem
        [W * 0.06, W * 0.22, W * 0.71, W * 0.87].forEach(px => {{
          c.fillStyle = '#734a2c'; c.strokeStyle = INK; c.lineWidth = 5;
          c.fillRect(px, 0, W * 0.07, COUNTER_Y); c.strokeRect(px, 0, W * 0.07, COUNTER_Y);
        }});
        c.fillStyle = '#4e311d'; c.strokeStyle = INK; c.lineWidth = 6;
        c.fillRect(W * 0.31, COUNTER_Y * 0.14, W * 0.38, COUNTER_Y * 0.54);
        c.strokeRect(W * 0.31, COUNTER_Y * 0.14, W * 0.38, COUNTER_Y * 0.54);
        // Scales of justice
        const sx = W * 0.50, sy = COUNTER_Y * 0.36;
        c.strokeStyle = '#e5b74a'; c.lineWidth = 9;
        c.beginPath(); c.moveTo(sx, sy - 90); c.lineTo(sx, sy + 90); c.stroke();
        c.beginPath(); c.moveTo(sx - 92, sy - 58); c.lineTo(sx + 92, sy - 58); c.stroke();
        [-92, 92].forEach(dx => {{
          c.fillStyle = '#e5b74a';
          c.beginPath(); c.moveTo(sx + dx, sy - 58); c.lineTo(sx + dx - 30, sy + 10); c.lineTo(sx + dx + 30, sy + 10); c.closePath(); c.fill();
        }});
        c.font = `900 28px ${{FONT}}`; c.fillStyle = '#f2e8cf'; c.textAlign = 'center';
        c.fillText('CÔNG LÝ & LẼ PHẢI', sx, COUNTER_Y * 0.62);
      }} else if (id === 'phong_gym') {{
        // Dumbbell rack, metal lockers & discipline poster
        for (let i = 0; i < 4; i++) {{
          const lx = W * 0.06 + i * (W * 0.085);
          c.fillStyle = '#53626e'; c.strokeStyle = INK; c.lineWidth = 4;
          c.fillRect(lx, COUNTER_Y * 0.22, W * 0.08, COUNTER_Y * 0.72);
          c.strokeRect(lx, COUNTER_Y * 0.22, W * 0.08, COUNTER_Y * 0.72);
          c.fillStyle = '#2d3740'; c.fillRect(lx + 10, COUNTER_Y * 0.26, W * 0.08 - 20, 26);
        }}
        c.fillStyle = '#d95d39'; c.strokeStyle = INK; c.lineWidth = 5;
        roundRectPath(c, W * 0.48, COUNTER_Y * 0.16, W * 0.42, COUNTER_Y * 0.26, 10); c.fill(); c.stroke();
        c.font = `900 32px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center';
        c.fillText('KỶ LUẬT · BỀN BỈ', W * 0.69, COUNTER_Y * 0.29);
        // Dumbbell rack
        c.fillStyle = '#2a2e33'; c.fillRect(W * 0.46, COUNTER_Y * 0.68, W * 0.46, 20);
        for (let d = 0; d < 4; d++) {{
          const dx = W * 0.52 + d * W * 0.105;
          c.fillStyle = '#1b1d20'; c.beginPath(); c.arc(dx, COUNTER_Y * 0.64, 24 + d * 4, 0, Math.PI * 2); c.fill(); c.stroke();
        }}
      }} else if (id === 'cho_viet') {{
        // Striped Vietnamese market awning, warm lantern bulbs & bamboo baskets
        const stripes = 10;
        for (let i = 0; i < stripes; i++) {{
          c.fillStyle = i % 2 === 0 ? '#c44234' : '#f4ebd6';
          c.strokeStyle = INK; c.lineWidth = 3.5;
          const x0 = (W / stripes) * i, x1 = (W / stripes) * (i + 1);
          c.beginPath(); c.moveTo(x0, 0); c.lineTo(x1, 0); c.lineTo(x1 + 8, COUNTER_Y * 0.22); c.lineTo(x0 - 8, COUNTER_Y * 0.22); c.closePath();
          c.fill(); c.stroke();
        }}
        // Hanging round lanterns
        [W * 0.18, W * 0.50, W * 0.82].forEach((lx, i) => {{
          c.strokeStyle = INK; c.lineWidth = 4;
          c.beginPath(); c.moveTo(lx, COUNTER_Y * 0.22); c.lineTo(lx, COUNTER_Y * 0.30); c.stroke();
          c.fillStyle = i === 1 ? '#f2c14e' : '#d84e3c';
          c.beginPath(); c.ellipse(lx, COUNTER_Y * 0.35, 36, 42, 0, 0, Math.PI * 2); c.fill(); c.stroke();
        }});
        drawWallShelf(c, W * 0.06, COUNTER_Y * 0.72, W * 0.88, '#9f6b43');
        ['#5c9e54', '#e07a38', '#d9b441', '#c84b3b', '#4d8f68'].forEach((col, i) => {{
          const bx = W * 0.14 + i * W * 0.17;
          c.fillStyle = '#cca268'; c.strokeStyle = INK; c.lineWidth = 4;
          c.beginPath(); c.ellipse(bx, COUNTER_Y * 0.70, 56, 28, 0, 0, Math.PI * 2); c.fill(); c.stroke();
          c.fillStyle = col;
          for (let k = -1; k <= 1; k++) {{
            c.beginPath(); c.arc(bx + k * 20, COUNTER_Y * 0.66, 18, 0, Math.PI * 2); c.fill(); c.stroke();
          }}
        }});
      }} else if (id === 'van_phong_dev') {{
        drawWindowGrid(c, winX, COUNTER_Y * 0.16, winW, COUNTER_Y * 0.34, '#d9eef5');
        // Whiteboard left
        c.fillStyle = '#f8f5ec'; c.strokeStyle = '#6f7e8a'; c.lineWidth = 8;
        c.fillRect(W * 0.06, COUNTER_Y * 0.54, W * 0.34, COUNTER_Y * 0.28);
        c.strokeRect(W * 0.06, COUNTER_Y * 0.54, W * 0.34, COUNTER_Y * 0.28);
        c.strokeStyle = '#c84638'; c.lineWidth = 4;
        c.beginPath(); c.moveTo(W * 0.10, COUNTER_Y * 0.72); c.lineTo(W * 0.22, COUNTER_Y * 0.62); c.lineTo(W * 0.34, COUNTER_Y * 0.59); c.stroke();
        // Big monitor right
        c.fillStyle = '#25323b'; c.strokeStyle = INK; c.lineWidth = 5;
        roundRectPath(c, W * 0.52, COUNTER_Y * 0.54, W * 0.40, COUNTER_Y * 0.30, 12); c.fill(); c.stroke();
        for (let l = 0; l < 5; l++) {{
          c.fillStyle = l % 2 === 0 ? '#5ec2a6' : '#f0b956';
          c.fillRect(W * 0.55, COUNTER_Y * 0.58 + l * 28, (W * 0.16) + (l % 3) * 48, 12);
        }}
      }} else {{
        // Generic tasteful architectural framing (cua_hang_ban_le, nha_bep, phong_toa, phong_gym, cho_viet)
        drawWindowGrid(c, W * 0.14, COUNTER_Y * 0.18, W * 0.72, COUNTER_Y * 0.34, '#f5edd6');
        drawWallShelf(c, W * 0.08, COUNTER_Y * 0.62, W * 0.84, pal[1]);
        const signMap = {{
          cua_hang_ban_le: 'KHUYẾN MÃI HÔM NAY',
          nha_bep: 'GÓC BẾP ẤM ÁP',
          phong_toa: 'CÔNG LÝ & LẼ PHẢI',
          phong_gym: 'KỶ LUẬT · SỨC KHỎE',
          cho_viet: 'CHỢ QUÊ TƯƠI NGON',
        }};
        c.fillStyle = pal[2]; c.strokeStyle = INK; c.lineWidth = 4.5;
        roundRectPath(c, W * 0.22, COUNTER_Y * 0.54, W * 0.56, 66, 10); c.fill(); c.stroke();
        c.font = `900 30px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(signMap[id] || bg.label.toUpperCase(), W * 0.5, COUNTER_Y * 0.54 + 34);
      }}
      drawPendantLamp(c, W * 0.80, 0, COUNTER_Y * 0.18, pal[2], t);
    }}
  }}

  // ---------------- Handcrafted Wooden Counter & Props ----------------
  function drawCounter(c, counterId, deskMode = 'full_counter') {{
    const cf = COUNTER_MAP[counterId] || COUNTER_MAP.quay_xuong_in || {{ wood: '#84552f', woodDark: '#5f3b1f', left: 'boxes', right: 'stool' }};
    if (deskMode === 'spotlight_no_desk') {{
      return;
    }}
    if (deskMode === 'floating_collage') {{
      // Torn kraft paper ribbon along the bottom ledge instead of full wooden desk
      const stripY = COUNTER_Y_LOW + (H - COUNTER_Y_LOW) * 0.45;
      const sh = H - COUNTER_Y_LOW + 30;
      const pts = buildTornPoly(W + 40, sh, hashStr(counterId) + 404, 14);
      c.save();
      c.translate(W * 0.5, stripY + 10);
      drawPoly(c, pts);
      c.fillStyle = 'rgba(18,12,8,0.28)';
      c.fill();
      c.translate(0, -10);
      drawPoly(c, pts);
      c.fillStyle = '#e7d7b5';
      c.fill();
      c.strokeStyle = INK; c.lineWidth = 5; c.stroke();
      hatchRect(c, -W * 0.5, -sh * 0.5, W, sh, 16, -24, 0.08, '#5a3d20');
      c.restore();
      return;
    }}
    if (deskMode === 'low_ledge') {{
      const ly = COUNTER_Y_LOW;
      const ch = H - ly;
      c.fillStyle = cf.wood; c.fillRect(0, ly, W, 30);
      c.strokeStyle = INK; c.lineWidth = 5;
      c.beginPath(); c.moveTo(0, ly); c.lineTo(W, ly); c.stroke();
      c.beginPath(); c.moveTo(0, ly + 30); c.lineTo(W, ly + 30); c.stroke();
      c.fillStyle = cf.woodDark; c.fillRect(0, ly + 30, W, ch - 30);
      hatchRect(c, 0, ly + 30, W, 24, 10, -25, 0.24, '#000');
      return;
    }}
    const ch = H - COUNTER_Y;
    // Counter top plank
    c.fillStyle = cf.wood;
    c.fillRect(0, COUNTER_Y, W, 38);
    c.strokeStyle = INK; c.lineWidth = 5;
    c.beginPath(); c.moveTo(0, COUNTER_Y); c.lineTo(W, COUNTER_Y); c.stroke();
    c.beginPath(); c.moveTo(0, COUNTER_Y + 38); c.lineTo(W, COUNTER_Y + 38); c.stroke();
    // Main front cabinet wood
    c.fillStyle = cf.woodDark;
    c.fillRect(0, COUNTER_Y + 38, W, ch - 38);
    // Plank lines & grain
    c.strokeStyle = 'rgba(22,14,8,0.45)'; c.lineWidth = 3;
    for (let y = COUNTER_Y + 95; y < H; y += 64) {{
      c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke();
    }}
    hatchRect(c, 0, COUNTER_Y + 38, W, 34, 9, -28, 0.28, '#000');
    hatchRect(c, 0, COUNTER_Y + 38, W, ch - 38, 18, 0, 0.08, '#1a0e06');
    // Subtle wood scratches
    const rng = makeRng(hashStr(counterId) + 77);
    for (let i = 0; i < 45; i++) {{
      const sx = rng() * W, sy = COUNTER_Y + 48 + rng() * (ch - 60);
      c.strokeStyle = rng() > 0.5 ? 'rgba(255,220,180,0.09)' : 'rgba(20,10,4,0.22)';
      c.lineWidth = 2;
      c.beginPath(); c.moveTo(sx, sy); c.lineTo(sx + 30 + rng() * 90, sy + (rng() - 0.5) * 4); c.stroke();
    }}
    // Brass knob on lower front
    const kx = W * 0.5, ky = COUNTER_Y + (IS_WIDE ? ch * 0.60 : ch * 0.58);
    c.fillStyle = '#e5b74a'; c.strokeStyle = INK; c.lineWidth = 4.5;
    c.beginPath(); c.arc(kx, ky, IS_WIDE ? 18 : 26, 0, Math.PI * 2); c.fill(); c.stroke();
    c.fillStyle = 'rgba(255,248,210,0.65)';
    c.beginPath(); c.arc(kx - 6, ky - 6, IS_WIDE ? 5 : 7, 0, Math.PI * 2); c.fill();

    // Left foreground prop
    const sc = IS_WIDE ? 0.72 : 1.0;
    c.save();
    c.translate(IS_WIDE ? 160 : 120, H - 18);
    c.scale(sc, sc);
    if (cf.left === 'boxes' || cf.left === 'paper_bags') {{
      const drawBox = (x, y, w, h, col) => {{
        c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 4.5;
        c.fillRect(x, y, w, h); c.strokeRect(x, y, w, h);
        c.fillStyle = '#e8cf9b'; c.fillRect(x + w * 0.42, y, w * 0.16, h * 0.55);
        c.strokeRect(x + w * 0.42, y, w * 0.16, h * 0.55);
      }};
      drawBox(-110, -145, 165, 145, '#cfa66b');
      drawBox(58, -145, 155, 145, '#c4985a');
      drawBox(-32, -268, 170, 124, '#dfb87c');
    }} else if (cf.left === 'toolbox') {{
      c.fillStyle = '#b93f32'; c.strokeStyle = INK; c.lineWidth = 5;
      roundRectPath(c, -85, -135, 220, 135, 10); c.fill(); c.stroke();
      c.fillStyle = '#82271d'; c.fillRect(-85, -72, 220, 18); c.strokeRect(-85, -72, 220, 18);
      c.fillStyle = '#e8d9bd'; c.fillRect(-20, -162, 90, 28); c.strokeRect(-20, -162, 90, 28);
    }} else if (cf.left === 'books') {{
      [['#3b6f8f', 0], ['#c84b3b', -44], ['#d8a944', -86], ['#4a7d58', -126]].forEach(([col, yy], i) => {{
        c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 4;
        c.fillRect(-75 + i * 8, yy - 42, 220 - i * 12, 42); c.strokeRect(-75 + i * 8, yy - 42, 220 - i * 12, 42);
      }});
    }} else {{
      // Jars / cashbox / folders clean stack
      [['#e8c456', -60], ['#5ea8a2', 35]].forEach(([col, xx]) => {{
        c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 4.5;
        roundRectPath(c, xx, -160, 82, 160, 18); c.fill(); c.stroke();
        c.fillStyle = '#a83c32'; c.fillRect(xx - 6, -182, 94, 24); c.strokeRect(xx - 6, -182, 94, 24);
      }});
    }}
    c.restore();

    // Right foreground prop
    c.save();
    c.translate(W - (IS_WIDE ? 180 : 195), H);
    c.scale(sc, sc);
    if (cf.right === 'stool' || !cf.right) {{
      c.fillStyle = '#4e7e67'; c.strokeStyle = INK; c.lineWidth = 5;
      // Legs
      [[-95, -245, -125, 0], [95, -245, 125, 0], [-52, -245, -62, 0], [52, -245, 62, 0]].forEach(([x1, y1, x2, y2]) => {{
        c.beginPath(); c.moveTo(x1 - 12, y1); c.lineTo(x2 - 12, y2); c.lineTo(x2 + 12, y2); c.lineTo(x1 + 12, y1); c.closePath();
        c.fill(); c.stroke();
      }});
      c.fillRect(-102, -135, 204, 18); c.strokeRect(-102, -135, 204, 18);
      c.fillStyle = '#5c9178';
      roundRectPath(c, -124, -278, 248, 38, 10); c.fill(); c.stroke();
    }} else if (cf.right === 'lamp') {{
      c.fillStyle = '#3c454d'; c.strokeStyle = INK; c.lineWidth = 5;
      c.fillRect(-70, -24, 140, 24); c.strokeRect(-70, -24, 140, 24);
      c.beginPath(); c.moveTo(0, -24); c.lineTo(-22, -165); c.lineTo(35, -240); c.stroke();
      c.fillStyle = '#4e7d62';
      c.beginPath(); c.moveTo(10, -255); c.lineTo(95, -205); c.lineTo(25, -175); c.closePath(); c.fill(); c.stroke();
    }} else {{
      // Mug / Globe / Cashbox clean prop
      c.fillStyle = '#3d7da6'; c.strokeStyle = INK; c.lineWidth = 5;
      c.beginPath(); c.arc(0, -145, 92, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#6ba368';
      c.beginPath(); c.ellipse(-25, -155, 36, 22, -0.4, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#705136';
      c.fillRect(-50, -34, 100, 34); c.strokeRect(-50, -34, 100, 34);
    }}
    c.restore();
  }}

  // ---------------- Ink-Crosshatched Cutout Characters ----------------
  function drawCharacter(c, charId, expr, pose, cx, baseY, sc, mouthOpen, t, facing = 1) {{
    const ch = CHAR_MAP[charId] || CHAR_MAP.dev_tre;
    const boil = Math.floor(t * 7);
    const breath = Math.sin(t * 2.8 + hashStr(charId) * 0.01) * 4;
    const bob = pose === 'om_dau' ? Math.sin(t * 14) * 3 : 0;

    c.save();
    c.translate(cx + bob, baseY + breath);
    c.scale(sc * facing, sc);
    c.strokeStyle = INK;
    c.lineWidth = 6;
    c.lineJoin = 'round';
    c.lineCap = 'round';

    // Clip gently above counterY
    c.save();
    c.beginPath(); c.rect(-480, -820, 960, 822); c.clip();

    // Torso / Shoulders
    c.fillStyle = ch.shirtCol;
    c.beginPath();
    c.moveTo(-210, 14);
    c.quadraticCurveTo(-200, -175, -90, -210);
    c.lineTo(90, -210);
    c.quadraticCurveTo(200, -175, 210, 14);
    c.closePath();
    c.fill(); c.stroke();

    // Cross-hatching shade on shoulders & sides
    c.save();
    c.beginPath();
    c.moveTo(-210, 14); c.quadraticCurveTo(-200, -175, -90, -210); c.lineTo(90, -210); c.quadraticCurveTo(200, -175, 210, 14); c.closePath();
    c.clip();
    hatchRect(c, -210, -210, 125, 224, 11, -35, 0.16);
    hatchRect(c, 85, -210, 125, 224, 11, 35, 0.16);
    c.restore();

    // Outfit details
    if (ch.outfit === 'cardigan' || ch.outfit === 'suit' || ch.outfit === 'blazer' || ch.outfit === 'lab_coat') {{
      c.fillStyle = ch.accentCol || '#f2e8d5';
      c.beginPath(); c.moveTo(-66, -210); c.lineTo(0, -12); c.lineTo(66, -210); c.closePath(); c.fill(); c.stroke();
      // Lapels
      c.fillStyle = ch.shirtCol;
      c.beginPath(); c.moveTo(-78, -210); c.lineTo(-10, -10); c.lineTo(-42, -10); c.lineTo(-110, -165); c.closePath(); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(78, -210); c.lineTo(10, -10); c.lineTo(42, -10); c.lineTo(110, -165); c.closePath(); c.fill(); c.stroke();
      if (ch.accessory === 'tie') {{
        c.fillStyle = ch.accentCol || '#b8382c';
        c.beginPath(); c.moveTo(-18, -196); c.lineTo(18, -196); c.lineTo(24, -10); c.lineTo(0, -2); c.lineTo(-24, -10); c.closePath(); c.fill(); c.stroke();
      }}
    }} else if (ch.outfit === 'work_shirt') {{
      c.fillStyle = ch.accentCol || '#235370';
      c.fillRect(-108, -110, 74, 80); c.strokeRect(-108, -110, 74, 80);
      c.fillRect(34, -110, 74, 80); c.strokeRect(34, -110, 74, 80);
      c.beginPath(); c.moveTo(0, -210); c.lineTo(0, 12); c.stroke();
    }} else if (ch.outfit === 'hoodie') {{
      c.beginPath(); c.moveTo(-88, -195); c.quadraticCurveTo(0, -145, 88, -195); c.stroke();
      c.beginPath(); c.moveTo(-26, -165); c.lineTo(-32, -88); c.stroke();
      c.beginPath(); c.moveTo(26, -165); c.lineTo(32, -88); c.stroke();
    }} else if (ch.outfit === 'ao_ba_ba' || ch.outfit === 'ao_dai') {{
      c.fillStyle = ch.accentCol || '#f4ebd4';
      c.beginPath(); c.moveTo(-58, -210); c.lineTo(0, -145); c.lineTo(58, -210); c.closePath(); c.fill(); c.stroke();
    }}

    // Stethoscope / Lanyard
    if (ch.accessory === 'stethoscope') {{
      c.strokeStyle = '#2d3a3a'; c.lineWidth = 8;
      c.beginPath(); c.arc(0, -185, 68, 0.25, Math.PI - 0.25); c.stroke();
      c.fillStyle = '#c8d0d0'; c.strokeStyle = INK; c.lineWidth = 4;
      c.beginPath(); c.arc(62, -135, 16, 0, Math.PI * 2); c.fill(); c.stroke();
    }} else if (ch.accessory === 'lanyard') {{
      c.strokeStyle = ch.accentCol || '#c84638'; c.lineWidth = 10;
      c.beginPath(); c.moveTo(-55, -205); c.lineTo(0, -85); c.lineTo(55, -205); c.stroke();
    }}

    // Neck headphones (like dev_tre in video_template_moi.mp4)
    if (ch.accessory === 'headphones') {{
      c.strokeStyle = '#2f383b'; c.lineWidth = 24;
      c.beginPath(); c.arc(0, -238, 108, 0.45, Math.PI - 0.45); c.stroke();
      c.strokeStyle = INK; c.lineWidth = 5;
      [-76, 76].forEach(hx => {{
        c.fillStyle = '#475257';
        roundRectPath(c, hx - 30, -208, 60, 78, 18); c.fill(); c.stroke();
        c.fillStyle = '#2c3438';
        roundRectPath(c, hx - 16, -192, 32, 46, 10); c.fill();
      }});
    }}

    // Neck
    c.fillStyle = ch.skin; c.strokeStyle = INK; c.lineWidth = 5.5;
    c.fillRect(-38, -258, 76, 74); c.strokeRect(-38, -258, 76, 74);
    hatchRect(c, -38, -252, 76, 26, 8, -25, 0.22);

    // Arms & Poses (behind/in front of head)
    const drawArm = (sx, sy, ex, ey, hx, hy, openHand = false) => {{
      c.fillStyle = ch.shirtCol; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath();
      c.moveTo(sx - 28, sy); c.lineTo(ex - 26, ey); c.lineTo(hx - 20, hy);
      c.lineTo(hx + 20, hy); c.lineTo(ex + 26, ey); c.lineTo(sx + 28, sy);
      c.closePath(); c.fill(); c.stroke();
      // Hand
      c.fillStyle = ch.skin;
      if (openHand) {{
        c.beginPath(); c.ellipse(hx, hy - 14, 30, 34, 0, 0, Math.PI * 2); c.fill(); c.stroke();
        for (let f = -2; f <= 2; f++) {{
          c.beginPath(); c.moveTo(hx + f * 9, hy - 32); c.lineTo(hx + f * 12, hy - 58); c.stroke();
        }}
      }} else {{
        c.beginPath(); c.arc(hx, hy, 26, 0, Math.PI * 2); c.fill(); c.stroke();
      }}
    }};

    if (pose === 'nhun_vai') {{
      drawArm(-165, -135, -245, -140, -268, -245, true);
      drawArm(165, -135, 245, -140, 268, -245, true);
    }} else if (pose === 'chi_tay') {{
      drawArm(-145, -120, -175, -205, -132, -265, false);
      c.fillStyle = ch.skin; c.strokeStyle = INK; c.lineWidth = 5;
      roundRectPath(c, -142, -322, 20, 62, 10); c.fill(); c.stroke();
    }} else if (pose === 'xua_tay') {{
      drawArm(145, -110, 215, -190, 235, -260, true);
    }} else if (pose === 'chong_cam') {{
      drawArm(-120, -100, -125, -210, -45, -240, false);
    }}

    // Head base
    const hy = -382;
    // Hair back layer
    if (ch.hairStyle === 'long_wave' || ch.hairStyle === 'ponytail') {{
      c.fillStyle = ch.hairCol; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath(); c.ellipse(0, hy + 24, 152, 185, 0, 0, Math.PI * 2); c.fill(); c.stroke();
    }}
    // Ears
    c.fillStyle = ch.skin; c.strokeStyle = INK; c.lineWidth = 5.5;
    c.beginPath(); c.ellipse(-118, hy + 16, 22, 32, -0.15, 0, Math.PI * 2); c.fill(); c.stroke();
    c.beginPath(); c.ellipse(118, hy + 16, 22, 32, 0.15, 0, Math.PI * 2); c.fill(); c.stroke();

    // Red pencil tucked behind mentor's ear (signature from video_template_moi.mp4!)
    if (ch.accessory === 'red_pencil') {{
      c.save();
      c.translate(-118, hy - 14);
      c.rotate(0.45);
      c.fillStyle = '#c83e2e'; c.strokeStyle = INK; c.lineWidth = 4;
      c.fillRect(-10, -118, 20, 148); c.strokeRect(-10, -118, 20, 148);
      c.fillStyle = '#f0d8b0';
      c.beginPath(); c.moveTo(-10, 30); c.lineTo(0, 58); c.lineTo(10, 30); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#e5a49a'; c.fillRect(-10, -134, 20, 18); c.strokeRect(-10, -134, 20, 18);
      c.restore();
    }}

    // Face shape
    c.fillStyle = ch.skin; c.strokeStyle = INK; c.lineWidth = 6;
    c.beginPath();
    c.moveTo(-112, hy - 34);
    c.quadraticCurveTo(-116, hy + 115, 0, hy + 146);
    c.quadraticCurveTo(116, hy + 115, 112, hy - 34);
    c.quadraticCurveTo(112, hy - 142, 0, hy - 142);
    c.quadraticCurveTo(-112, hy - 142, -112, hy - 34);
    c.closePath();
    c.fill(); c.stroke();

    // Cheek cross-hatching
    hatchCircle(c, -82, hy + 68, 42, 9, -40, 0.14);
    hatchCircle(c, 82, hy + 68, 42, 9, 40, 0.14);

    // Hair top
    if (ch.hairStyle === 'curly_messy') {{
      const rng = makeRng(420 + (boil % 2));
      c.fillStyle = ch.hairCol; c.strokeStyle = INK; c.lineWidth = 6;
      const blobs = [[-96,-110,56],[-45,-148,66],[22,-154,68],[86,-122,58],[114,-66,46],[-116,-56,46],[-10,-108,74],[52,-102,60],[-68,-98,54]];
      blobs.forEach(([bx, by, br]) => {{
        c.beginPath(); c.arc(bx + (rng() - 0.5) * 4, hy + by + (rng() - 0.5) * 4, br, 0, Math.PI * 2); c.fill(); c.stroke();
      }});
      c.fillStyle = ch.hairCol;
      blobs.forEach(([bx, by, br]) => {{
        c.beginPath(); c.arc(bx, hy + by, br - 4, 0, Math.PI * 2); c.fill();
      }});
    }} else if (ch.hairStyle === 'silver_combed') {{
      c.fillStyle = ch.hairCol; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath();
      c.moveTo(-118, hy - 35);
      c.quadraticCurveTo(-128, hy - 165, 0, hy - 168);
      c.quadraticCurveTo(128, hy - 165, 118, hy - 35);
      c.quadraticCurveTo(85, hy - 86, 0, hy - 90);
      c.quadraticCurveTo(-85, hy - 86, -118, hy - 35);
      c.closePath(); c.fill(); c.stroke();
      for (let i = -80; i <= 80; i += 20) {{
        c.strokeStyle = 'rgba(255,255,255,0.4)'; c.lineWidth = 2.5;
        c.beginPath(); c.moveTo(i, hy - 150); c.lineTo(i + 12, hy - 92); c.stroke();
      }}
      c.strokeStyle = INK; c.lineWidth = 6;
    }} else if (ch.hairStyle === 'bob') {{
      c.fillStyle = ch.hairCol; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath(); c.arc(0, hy - 42, 128, Math.PI * 0.9, Math.PI * 2.1); c.fill(); c.stroke();
      c.beginPath(); c.ellipse(-108, hy + 20, 34, 86, 0.1, 0, Math.PI * 2); c.fill(); c.stroke();
      c.beginPath(); c.ellipse(108, hy + 20, 34, 86, -0.1, 0, Math.PI * 2); c.fill(); c.stroke();
    }} else {{
      c.fillStyle = ch.hairCol; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath();
      c.moveTo(-116, hy - 30);
      c.quadraticCurveTo(-112, hy - 158, 0, hy - 158);
      c.quadraticCurveTo(112, hy - 158, 116, hy - 30);
      c.quadraticCurveTo(50, hy - 95, -116, hy - 52);
      c.closePath(); c.fill(); c.stroke();
    }}

    // Hats (Nón lá, Cap, Chef, Hardhat, Beret)
    if (ch.hat === 'non_la') {{
      c.fillStyle = '#dec282'; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath();
      c.moveTo(0, hy - 265);
      c.lineTo(-278, hy - 48);
      c.quadraticCurveTo(0, hy - 22, 278, hy - 48);
      c.closePath();
      c.fill(); c.stroke();
      for (let i = 1; i <= 7; i++) {{
        const yy = hy - 265 + i * 28;
        const hw = i * 35;
        c.strokeStyle = 'rgba(130,92,42,0.55)'; c.lineWidth = 2.5;
        c.beginPath(); c.moveTo(-hw, yy); c.quadraticCurveTo(0, yy + 14, hw, yy); c.stroke();
      }}
    }} else if (ch.hat === 'cap') {{
      c.fillStyle = ch.accentCol || '#2c5a7a'; c.strokeStyle = INK; c.lineWidth = 5;
      c.beginPath(); c.arc(0, hy - 86, 118, Math.PI, Math.PI * 2); c.fill(); c.stroke();
      c.beginPath(); c.ellipse(38, hy - 86, 128, 22, 0.06, 0, Math.PI * 2); c.fill(); c.stroke();
    }} else if (ch.hat === 'hardhat') {{
      c.fillStyle = '#f0be38'; c.strokeStyle = INK; c.lineWidth = 5.5;
      c.beginPath(); c.arc(0, hy - 88, 122, Math.PI, Math.PI * 2); c.fill(); c.stroke();
      c.fillRect(-132, hy - 94, 264, 22); c.strokeRect(-132, hy - 94, 264, 22);
    }} else if (ch.hat === 'chef') {{
      c.fillStyle = '#fbf8ef'; c.strokeStyle = INK; c.lineWidth = 5;
      [[-58, -165, 58], [0, -192, 68], [58, -165, 58]].forEach(([bx, by, br]) => {{
        c.beginPath(); c.arc(bx, hy + by, br, 0, Math.PI * 2); c.fill(); c.stroke();
      }});
      c.fillRect(-98, hy - 125, 196, 42); c.strokeRect(-98, hy - 125, 196, 42);
    }} else if (ch.hat === 'beret') {{
      c.fillStyle = '#b94436'; c.strokeStyle = INK; c.lineWidth = 5;
      c.beginPath(); c.ellipse(-12, hy - 130, 128, 42, -0.18, 0, Math.PI * 2); c.fill(); c.stroke();
    }}

    // Eyes, brows, glasses
    const blink = (t % 3.8) > 3.68;
    const wide = expr === 'hoang_loan' || expr === 'soc' || expr === 'ngac_nhien';
    const exOff = 44, ey = hy - 12;
    [-exOff, exOff].forEach((ex, i) => {{
      const sgn = i === 0 ? -1 : 1;
      // Eyebrows
      c.strokeStyle = ch.hairStyle === 'silver_combed' ? '#5e5d59' : INK;
      c.lineWidth = 7;
      let bY1 = ey - 44, bY2 = ey - 44;
      if (expr === 'hoang_loan' || expr === 'buon') {{ bY1 = ey - 56; bY2 = ey - 38; }}
      else if (expr === 'gian' || expr === 'nghi_ngo') {{ bY1 = ey - 32; bY2 = ey - 50; }}
      else if (expr === 'soc' || expr === 'ngac_nhien') {{ bY1 = ey - 60; bY2 = ey - 58; }}
      c.beginPath();
      c.moveTo(ex - sgn * 24, bY1);
      c.lineTo(ex + sgn * 24, bY2);
      c.stroke();

      // Eye socket / iris
      if (blink) {{
        c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.moveTo(ex - 16, ey); c.lineTo(ex + 16, ey); c.stroke();
      }} else {{
        c.fillStyle = '#fffdf8'; c.strokeStyle = INK; c.lineWidth = 4.5;
        c.beginPath(); c.ellipse(ex, ey, wide ? 22 : 17, wide ? 24 : 16, 0, 0, Math.PI * 2); c.fill(); c.stroke();
        c.fillStyle = INK;
        const lookX = expr === 'nghi_ngo' ? 5 : 0;
        const lookY = expr === 'suy_ngam' ? 4 : 0;
        c.beginPath(); c.arc(ex + lookX, ey + lookY, wide ? 7 : 8.5, 0, Math.PI * 2); c.fill();
      }}
    }});

    // Glasses
    if (ch.glasses === 'round') {{
      c.strokeStyle = INK; c.lineWidth = 5.5;
      c.beginPath(); c.arc(-exOff, ey, 36, 0, Math.PI * 2); c.stroke();
      c.beginPath(); c.arc(exOff, ey, 36, 0, Math.PI * 2); c.stroke();
      c.beginPath(); c.moveTo(-8, ey); c.lineTo(8, ey); c.stroke();
    }} else if (ch.glasses === 'square') {{
      c.strokeStyle = INK; c.lineWidth = 5.5;
      roundRectPath(c, -exOff - 38, ey - 26, 76, 52, 8); c.stroke();
      roundRectPath(c, exOff - 38, ey - 26, 76, 52, 8); c.stroke();
      c.beginPath(); c.moveTo(-6, ey); c.lineTo(6, ey); c.stroke();
    }}

    // Nose
    c.strokeStyle = INK; c.lineWidth = 4.5;
    c.beginPath(); c.moveTo(0, hy + 2); c.lineTo(-8, hy + 42); c.lineTo(12, hy + 46); c.stroke();

    // Mustache / Goatee
    if (ch.facialHair === 'mustache') {{
      c.fillStyle = ch.hairCol; c.strokeStyle = INK; c.lineWidth = 4;
      c.beginPath();
      c.moveTo(0, hy + 56);
      c.quadraticCurveTo(-36, hy + 52, -52, hy + 84);
      c.quadraticCurveTo(-24, hy + 78, 0, hy + 72);
      c.quadraticCurveTo(24, hy + 78, 52, hy + 84);
      c.quadraticCurveTo(36, hy + 52, 0, hy + 56);
      c.closePath(); c.fill(); c.stroke();
    }} else if (ch.facialHair === 'goatee') {{
      c.fillStyle = ch.hairCol;
      c.beginPath(); c.ellipse(0, hy + 128, 22, 16, 0, 0, Math.PI * 2); c.fill();
    }}

    // Animated Mouth (driven by audio RMS `mouthOpen`)
    const my = hy + (ch.facialHair === 'mustache' ? 92 : 84);
    const mAmt = cl(mouthOpen * 1.45, 0, 1);
    c.strokeStyle = INK; c.lineWidth = 5;
    if (expr === 'hoang_loan' || expr === 'soc') {{
      c.fillStyle = '#7c2b22';
      c.beginPath(); c.ellipse(0, my, 26, 22 + mAmt * 18, 0, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#f8f5ec'; c.fillRect(-16, my - 18, 32, 9);
    }} else if (mAmt > 0.18 || expr === 'giai_thich') {{
      const oh = 8 + mAmt * 22;
      c.fillStyle = '#8b2f26';
      c.beginPath(); c.ellipse(0, my, 28, oh, 0, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#fff9ee'; c.fillRect(-18, my - oh + 3, 36, 7);
    }} else if (expr === 'vui' || expr === 'tu_tin') {{
      c.beginPath(); c.arc(0, my - 10, 30, 0.25, Math.PI - 0.25); c.stroke();
    }} else if (expr === 'buon' || expr === 'gian' || expr === 'do_mo_hoi') {{
      c.beginPath(); c.arc(0, my + 18, 24, Math.PI + 0.35, -0.35); c.stroke();
    }} else {{
      c.beginPath(); c.moveTo(-22, my); c.quadraticCurveTo(0, my + 5, 22, my - 2); c.stroke();
    }}

    // Panic hands clutching head (`om_dau` — signature hero pose!)
    if (pose === 'om_dau') {{
      const drawClutch = (sx, side) => {{
        c.fillStyle = ch.shirtCol; c.strokeStyle = INK; c.lineWidth = 6;
        c.beginPath();
        c.moveTo(side * 165, -130);
        c.quadraticCurveTo(side * 265, -240, side * 195, hy - 56);
        c.lineTo(side * 145, hy - 42);
        c.quadraticCurveTo(side * 190, -230, side * 112, -130);
        c.closePath(); c.fill(); c.stroke();
        // Hand gripping hair
        c.fillStyle = ch.skin;
        c.beginPath(); c.ellipse(side * 142, hy - 78, 34, 44, side * 0.35, 0, Math.PI * 2); c.fill(); c.stroke();
      }};
      drawClutch(-1, -1);
      drawClutch(1, 1);
    }}

    // Held props for specific poses
    if (pose === 'cam_but_do') {{
      c.save(); c.translate(155, -180); c.rotate(-0.4);
      c.fillStyle = '#c83e2e'; c.strokeStyle = INK; c.lineWidth = 4.5;
      c.fillRect(-10, -90, 20, 145); c.strokeRect(-10, -90, 20, 145);
      c.restore();
    }} else if (pose === 'cam_danh_thiep') {{
      c.save(); c.translate(-140, -145); c.rotate(-0.12);
      c.fillStyle = WHITE_PAPER; c.strokeStyle = INK; c.lineWidth = 4.5;
      c.fillRect(-62, -38, 124, 76); c.strokeRect(-62, -38, 124, 76);
      c.fillStyle = '#c83e2e'; c.fillRect(-48, -22, 68, 10);
      c.fillStyle = '#2d4048'; c.fillRect(-48, 0, 96, 8);
      c.restore();
    }} else if (pose === 'cam_vi_tien') {{
      c.save(); c.translate(-115, -110); c.rotate(-0.15);
      c.fillStyle = '#8b5732'; c.strokeStyle = INK; c.lineWidth = 5;
      roundRectPath(c, -62, -48, 124, 88, 10); c.fill(); c.stroke();
      c.fillStyle = '#7bb07e'; c.fillRect(-48, -68, 92, 24); c.strokeRect(-48, -68, 92, 24);
      c.restore();
    }} else if (pose === 'cam_dien_thoai') {{
      c.save(); c.translate(-150, -150); c.rotate(-0.12);
      c.fillStyle = '#26292c'; c.strokeStyle = INK; c.lineWidth = 5;
      roundRectPath(c, -40, -76, 80, 144, 12); c.fill(); c.stroke();
      c.fillStyle = '#e8dfc2'; c.fillRect(-30, -58, 60, 102);
      c.restore();
    }} else if (pose === 'cam_ly_ca_phe') {{
      c.save(); c.translate(-145, -135);
      c.fillStyle = CREAM; c.strokeStyle = INK; c.lineWidth = 4.5;
      c.fillRect(-26, -34, 52, 62); c.strokeRect(-26, -34, 52, 62);
      c.fillStyle = '#6f4e37'; c.fillRect(-20, -24, 40, 26);
      c.restore();
    }} else if (pose === 'cam_sach') {{
      c.save(); c.translate(-145, -110); c.rotate(-0.12);
      c.fillStyle = '#c84b38'; c.strokeStyle = INK; c.lineWidth = 5;
      c.fillRect(-52, -72, 104, 134); c.strokeRect(-52, -72, 104, 134);
      c.fillStyle = '#f2c84b'; c.fillRect(-38, -48, 76, 18);
      c.restore();
    }}

    c.restore(); // unclip counterY

    // Flying sweat drops (hoang_loan / do_mo_hoi)
    if (expr === 'do_mo_hoi' || expr === 'hoang_loan') {{
      [[-195, hy - 55, 0], [-165, hy + 40, 0.45], [185, hy - 35, 0.25], [205, hy + 55, 0.7]].forEach(([dx, dy, ph]) => {{
        const drop = ((t * 0.9 + ph) % 1) * 26;
        c.fillStyle = '#6bc0de'; c.strokeStyle = INK; c.lineWidth = 3.5;
        c.beginPath();
        c.moveTo(dx, dy + drop - 22);
        c.quadraticCurveTo(dx + 16, dy + drop + 6, dx, dy + drop + 18);
        c.quadraticCurveTo(dx - 16, dy + drop + 6, dx, dy + drop - 22);
        c.closePath(); c.fill(); c.stroke();
      }});
    }}

    c.restore();
  }}

  // ---------------- Speech Bubble ----------------
  function drawSpeechBubble(c, text, cx, cy, maxW, tipX, tipY, pop) {{
    text = cleanDisp(text);
    if (!text || pop <= 0.01) return;
    const fsz = IS_WIDE ? 38 : 44;
    const lines = wrapLines(c, text.toUpperCase(), fsz, maxW - 76, 900, FONT).slice(0, 3);
    const lineW = Math.max(0, ...lines.map(l => {{ c.font = `900 ${{fsz}}px ${{FONT}}`; return c.measureText(l).width; }}));
    const bw = Math.min(maxW, Math.max(240, lineW + 76));
    const bh = lines.length * (fsz * 1.24) + 52;
    const sc = eBack(pop);

    c.save();
    c.translate(tipX, tipY);
    c.scale(sc, sc);
    c.translate(-tipX, -tipY);
    // Shadow
    c.fillStyle = 'rgba(18,12,8,0.28)';
    roundRectPath(c, cx - bw / 2 + 8, cy - bh / 2 + 10, bw, bh, 26); c.fill();
    // Bubble + tail
    c.fillStyle = WHITE_PAPER;
    c.strokeStyle = INK;
    c.lineWidth = 6;
    roundRectPath(c, cx - bw / 2, cy - bh / 2, bw, bh, 26); c.fill(); c.stroke();
    c.beginPath();
    c.moveTo(tipX - 24, cy + bh / 2 - 4);
    c.lineTo(tipX, tipY);
    c.lineTo(tipX + 24, cy + bh / 2 - 4);
    c.fillStyle = WHITE_PAPER; c.fill();
    c.beginPath();
    c.moveTo(tipX - 24, cy + bh / 2);
    c.lineTo(tipX, tipY);
    c.lineTo(tipX + 24, cy + bh / 2);
    c.stroke();

    c.font = `900 ${{fsz}}px ${{FONT}}`;
    c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
    lines.forEach((ln, i) => {{
      c.fillText(ln, cx, cy + (i - (lines.length - 1) / 2) * (fsz * 1.24), bw - 48);
    }});
    c.restore();
  }}

  // ---------------- Interactive Cutout Prop Inserts (14) ----------------
  function drawPhoneFrame(c, x, y, w, h, screenCol = '#f2e8cf') {{
    c.save();
    c.fillStyle = 'rgba(15,10,6,0.34)';
    roundRectPath(c, x + 12, y + 14, w, h, 36); c.fill();
    c.fillStyle = '#252627'; c.strokeStyle = INK; c.lineWidth = 7;
    roundRectPath(c, x, y, w, h, 34); c.fill(); c.stroke();
    c.fillStyle = screenCol;
    roundRectPath(c, x + 18, y + 44, w - 36, h - 78, 18); c.fill(); c.stroke();
    c.fillStyle = '#151515';
    roundRectPath(c, x + w / 2 - 46, y + 16, 92, 16, 8); c.fill();
    c.restore();
  }}

  function drawMetaphorIcon(c, iconId, cx, cy, sc, t) {{
    c.save();
    c.translate(cx, cy + Math.sin(t * 2.5) * 6);
    c.scale(sc, sc);
    c.strokeStyle = INK; c.lineWidth = 6;
    if (iconId === 'doi_mat') {{
      [-135, 135].forEach(ox => {{
        c.fillStyle = '#ffffff';
        c.beginPath(); c.ellipse(ox, 0, 108, 66, 0, 0, Math.PI * 2); c.fill(); c.stroke();
        const lx = Math.sin(t * 1.5) * 14;
        c.fillStyle = '#3b7ea6';
        c.beginPath(); c.arc(ox + lx, 0, 42, 0, Math.PI * 2); c.fill(); c.stroke();
        c.fillStyle = INK;
        c.beginPath(); c.arc(ox + lx, 0, 20, 0, Math.PI * 2); c.fill();
        c.fillStyle = '#fff';
        c.beginPath(); c.arc(ox + lx - 10, -10, 8, 0, Math.PI * 2); c.fill();
      }});
    }} else if (iconId === 'bong_den') {{
      c.fillStyle = '#f2c64b';
      c.beginPath(); c.arc(0, -35, 92, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#8b9496';
      c.fillRect(-36, 46, 72, 48); c.strokeRect(-36, 46, 72, 48);
    }} else if (iconId === 'to_tien') {{
      c.rotate(-0.12);
      c.fillStyle = '#82b687';
      c.fillRect(-130, -64, 260, 128); c.strokeRect(-130, -64, 260, 128);
      c.fillStyle = '#e7f2e4'; c.beginPath(); c.arc(0, 0, 40, 0, Math.PI * 2); c.fill(); c.stroke();
      c.font = `900 44px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('Đ', 0, 2);
    }} else if (iconId === 'kinh_lup') {{
      c.fillStyle = 'rgba(180,225,235,0.65)';
      c.beginPath(); c.arc(-20, -25, 86, 0, Math.PI * 2); c.fill(); c.stroke();
      c.strokeStyle = '#754e2c'; c.lineWidth = 22;
      c.beginPath(); c.moveTo(42, 36); c.lineTo(126, 122); c.stroke();
      c.strokeStyle = INK; c.lineWidth = 6; c.beginPath(); c.arc(-20, -25, 86, 0, Math.PI * 2); c.stroke();
    }} else if (iconId === 'dong_ho_cat') {{
      c.fillStyle = '#8b5e36'; c.fillRect(-86, -116, 172, 24); c.strokeRect(-86, -116, 172, 24);
      c.fillRect(-86, 92, 172, 24); c.strokeRect(-86, 92, 172, 24);
      c.fillStyle = 'rgba(220,242,245,0.85)';
      c.beginPath(); c.moveTo(-64, -92); c.lineTo(64, -92); c.lineTo(14, 0); c.lineTo(64, 92); c.lineTo(-64, 92); c.lineTo(-14, 0); c.closePath(); c.fill(); c.stroke();
      const sandP = (t * 0.35) % 1;
      c.fillStyle = '#e5b74a';
      c.beginPath(); c.moveTo(-48 * (1 - sandP * 0.6), -76 + sandP * 38); c.lineTo(48 * (1 - sandP * 0.6), -76 + sandP * 38); c.lineTo(0, -10); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(-54, 88); c.lineTo(54, 88); c.lineTo(0, 88 - 22 - sandP * 40); c.closePath(); c.fill();
      c.strokeStyle = '#e5b74a'; c.lineWidth = 4; c.beginPath(); c.moveTo(0, -8); c.lineTo(0, 74); c.stroke();
    }} else if (iconId === 'banh_rang') {{
      const drawGear = (gx, gy, gr, teeth, ang, col) => {{
        c.save(); c.translate(gx, gy); c.rotate(ang); c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath();
        for (let i = 0; i < teeth; i++) {{
          const a0 = (i / teeth) * Math.PI * 2, a1 = ((i + 0.35) / teeth) * Math.PI * 2, a2 = ((i + 0.6) / teeth) * Math.PI * 2;
          c.lineTo(Math.cos(a0) * gr, Math.sin(a0) * gr);
          c.lineTo(Math.cos(a1) * (gr + 20), Math.sin(a1) * (gr + 20));
          c.lineTo(Math.cos(a2) * (gr + 20), Math.sin(a2) * (gr + 20));
        }}
        c.closePath(); c.fill(); c.stroke();
        c.fillStyle = '#f8f3e4'; c.beginPath(); c.arc(0, 0, gr * 0.38, 0, Math.PI * 2); c.fill(); c.stroke();
        c.restore();
      }};
      drawGear(-44, -18, 62, 8, t * 0.9, '#e0a938');
      drawGear(58, 42, 44, 6, -t * 1.2 + 0.3, '#548fa3');
    }} else if (iconId === 'ten_lua') {{
      c.rotate(0.45);
      // Flame flicker
      const fl = 22 + Math.abs(Math.sin(t * 22)) * 28;
      c.fillStyle = '#f59e0b'; c.beginPath(); c.moveTo(-26, 76); c.lineTo(0, 76 + fl + 28); c.lineTo(26, 76); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#fef08a'; c.beginPath(); c.moveTo(-14, 76); c.lineTo(0, 76 + fl); c.lineTo(14, 76); c.closePath(); c.fill();
      // Rocket fins & body
      c.fillStyle = '#c84234';
      c.beginPath(); c.moveTo(-42, 22); c.lineTo(-82, 74); c.lineTo(-34, 68); c.closePath(); c.fill(); c.stroke();
      c.beginPath(); c.moveTo(42, 22); c.lineTo(82, 74); c.lineTo(34, 68); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#f8f3e4';
      c.beginPath(); c.moveTo(0, -118); c.quadraticCurveTo(56, -42, 44, 74); c.lineTo(-44, 74); c.quadraticCurveTo(-56, -42, 0, -118); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#c84234'; c.beginPath(); c.moveTo(0, -118); c.quadraticCurveTo(28, -74, 34, -52); c.lineTo(-34, -52); c.quadraticCurveTo(-28, -74, 0, -118); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#38bdf8'; c.beginPath(); c.arc(0, -4, 22, 0, Math.PI * 2); c.fill(); c.stroke();
    }} else if (iconId === 'nao_bo') {{
      c.fillStyle = '#f2a2a8';
      [[-46, -24, 52], [-56, 22, 44], [-20, 42, 42], [46, -24, 52], [56, 22, 44], [20, 42, 42], [0, -52, 46]].forEach(([bx, by, br]) => {{
        c.beginPath(); c.arc(bx, by, br, 0, Math.PI * 2); c.fill(); c.stroke();
      }});
      c.fillStyle = '#f2a2a8';
      c.beginPath(); c.ellipse(0, 6, 86, 62, 0, 0, Math.PI * 2); c.fill();
      c.strokeStyle = '#993a45'; c.lineWidth = 5;
      c.beginPath(); c.moveTo(0, -82); c.lineTo(0, 74); c.stroke();
      c.beginPath(); c.arc(-34, -18, 22, 0.3, Math.PI - 0.3); c.stroke();
      c.beginPath(); c.arc(34, -10, 22, Math.PI + 0.3, -0.3); c.stroke();
      // Spark lines
      c.strokeStyle = '#facc15'; c.lineWidth = 6;
      for (let i = -1; i <= 1; i++) {{
        c.beginPath(); c.moveTo(i * 42, -106); c.lineTo(i * 58, -138); c.stroke();
      }}
    }} else if (iconId === 'loa') {{
      c.rotate(-0.14);
      c.fillStyle = '#c84234';
      c.beginPath(); c.moveTo(-72, -24); c.lineTo(66, -78); c.lineTo(66, 78); c.lineTo(-72, 24); c.closePath(); c.fill(); c.stroke();
      c.fillStyle = '#e5b74a'; c.fillRect(-98, -30, 32, 60); c.strokeRect(-98, -30, 32, 60);
      c.fillStyle = '#2d3740'; c.fillRect(-58, 26, 26, 64); c.strokeRect(-58, 26, 26, 64);
      c.strokeStyle = '#facc15'; c.lineWidth = 7;
      for (let w = 1; w <= 3; w++) {{
        const wu = (t * 2 + w * 0.33) % 1;
        c.globalAlpha = 1 - wu;
        c.beginPath(); c.arc(76, 0, 22 + wu * 90, -0.6, 0.6); c.stroke();
      }}
      c.globalAlpha = 1;
    }} else if (iconId === 'khien') {{
      c.fillStyle = '#2d749c';
      c.beginPath(); c.moveTo(0, -116); c.lineTo(96, -74); c.lineTo(82, 32); c.quadraticCurveTo(50, 96, 0, 122); c.quadraticCurveTo(-50, 96, -82, 32); c.lineTo(-96, -74); c.closePath(); c.fill(); c.stroke();
      c.strokeStyle = '#e5b74a'; c.lineWidth = 10;
      c.beginPath(); c.moveTo(-42, 4); c.lineTo(-10, 38); c.lineTo(48, -34); c.stroke();
    }} else if (iconId === 'chia_khoa') {{
      c.rotate(-0.35);
      c.fillStyle = '#e5b74a';
      c.beginPath(); c.arc(-58, 0, 56, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#f8f3e4';
      c.beginPath(); c.arc(-58, 0, 24, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#e5b74a';
      c.fillRect(-4, -14, 128, 28); c.strokeRect(-4, -14, 128, 28);
      c.fillRect(68, 14, 22, 38); c.strokeRect(68, 14, 22, 38);
      c.fillRect(100, 14, 22, 26); c.strokeRect(100, 14, 22, 26);
    }} else {{
      // mui_ten: bold breakthrough arrow
      c.rotate(-0.22);
      c.strokeStyle = INK; c.setLineDash([12, 10]); c.lineWidth = 5;
      c.beginPath(); c.moveTo(-120, 48); c.lineTo(120, 48); c.stroke();
      c.setLineDash([]);
      c.fillStyle = '#c84234'; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath(); c.moveTo(-108, 24); c.lineTo(44, -26); c.lineTo(32, -62); c.lineTo(122, -26); c.lineTo(68, 46); c.lineTo(56, 12); c.lineTo(-96, 62); c.closePath(); c.fill(); c.stroke();
    }}
    c.restore();
  }}

  function drawSceneContent(c, sIdx, localT) {{
    const sc = SCENES[sIdx];
    if (!sc) return;
    const dur = Math.max(1.2, sc.t1 - sc.t0);
    const prog = cl(localT / dur);
    const insert = sc.dao_cu || 'none';
    const parts = (sc.noi_dung || '').split(';').map(x => cleanDisp(x)).filter(Boolean);
    const gradeId = sc.grade_id || DEFAULT_GRADE;
    const counterId = sc.counter_id || DEFAULT_COUNTER;
    const deskMode = sc.ban || 'full_counter';
    const framing = sc.bo_cuc || 'hero_center';
    const camMode = sc.goc_may || 'ken_in';
    const stickerKind = sc.sticker || 'none';
    const mouth = envAt(sc.t0 + localT);
    activeFloorY = (deskMode === 'full_counter') ? COUNTER_Y_FULL : COUNTER_Y_LOW;
    const floorY = activeFloorY;

    // Hard clear full canvas before rendering so no previous frame/subtitle ever bleeds through
    c.fillStyle = '#1a1510';
    c.fillRect(0, 0, W, H);

    // Camera transform on world layer (subtitles & brand stay crisp & locked)
    c.save();
    let camZ = 1.0, camX = 0, camY = 0;
    if (camMode === 'ken_in') {{ camZ = lerp(1.0, 1.055, prog); }}
    else if (camMode === 'ken_out') {{ camZ = lerp(1.06, 1.0, prog); }}
    else if (camMode === 'pan_left') {{ camZ = 1.04; camX = lerp(W * 0.018, -W * 0.018, prog); }}
    else if (camMode === 'pan_right') {{ camZ = 1.04; camX = lerp(-W * 0.018, W * 0.018, prog); }}
    else if (camMode === 'punch_zoom') {{ camZ = 1.01 + 0.08 * Math.exp(-localT * 6.5); }}
    else if (camMode === 'gentle_float') {{ camZ = 1.025; camX = Math.sin(localT * 1.4) * 8; camY = Math.cos(localT * 1.1) * 5; }}
    c.translate(W * 0.5 + camX, H * 0.45 + camY);
    c.scale(camZ, camZ);
    c.translate(-W * 0.5, -H * 0.45);

    // 1. Backdrop
    drawBackdrop(c, sc.bg_id, gradeId, localT);

    // Helper: semantic floating icon for split_debate
    const drawDebateIcon = (label, ix, iy, side) => {{
      const l = String(label || '').toLowerCase();
      c.save(); c.translate(ix, iy + Math.sin(localT * 3 + side) * 8);
      if (/tiền|lương|giá|chi|mua|ví|bán|đồng/.test(l)) {{
        c.rotate(side < 0 ? -0.18 : 0.16);
        c.fillStyle = '#85b98b'; c.strokeStyle = INK; c.lineWidth = 4.5;
        c.fillRect(-66, -34, 132, 68); c.strokeRect(-66, -34, 132, 68);
        c.font = `900 32px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('Đ', 0, 2);
      }} else if (/tim|giúp|yêu|thích|miễn|thương|chân thành/.test(l)) {{
        c.fillStyle = '#d84638'; c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.moveTo(0, 32); c.bezierCurveTo(-54, -6, -52, -52, 0, -22); c.bezierCurveTo(52, -52, 54, -6, 0, 32); c.fill(); c.stroke();
      }} else if (/giờ|nhanh|chậm|thời gian|ngay|sau/.test(l)) {{
        c.fillStyle = '#f2e8cf'; c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.arc(0, 0, 42, 0, Math.PI * 2); c.fill(); c.stroke();
        c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -26); c.moveTo(0, 0); c.lineTo(20, 8); c.stroke();
      }} else if (/sai|không|tránh|dừng|lỗ|bỏ/.test(l)) {{
        c.strokeStyle = '#fef08a'; c.lineWidth = 14; c.lineCap = 'round';
        c.beginPath(); c.moveTo(-28, -28); c.lineTo(28, 28); c.moveTo(28, -28); c.lineTo(-28, 28); c.stroke();
      }} else {{
        c.fillStyle = '#facc15'; c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.arc(0, 0, 38, 0, Math.PI * 2); c.fill(); c.stroke();
        c.font = `900 40px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(side < 0 ? 'A' : 'B', 0, 2);
      }}
      c.restore();
    }};

    // 2. Special Split Debate Layout
    if (insert === 'split_debate') {{
      const splitX = W * 0.5;
      // Left crimson panel
      const leftChar = (sc.char_id && sc.char_id !== sc.char2_id) ? sc.char_id : 'chu_tho_in';
      const rightChar = (sc.char2_id && sc.char2_id !== leftChar) ? sc.char2_id : (leftChar === 'dev_tre' ? 'chu_tho_in' : 'dev_tre');
      c.save();
      c.beginPath(); c.rect(0, 0, splitX + 12, floorY + 4); c.clip();
      drawSunburst(c, ['#be3328', '#8c2018', '#e05a47'], 'do_khung_hoang', localT, splitX * 0.5, floorY * 0.55, floorY);
      drawCharacter(c, leftChar, 'nghi_ngo', 'mac_dinh', W * 0.25, floorY + 6, IS_WIDE ? 0.62 : 0.68, mouth, localT, 1);
      drawDebateIcon(parts[0] || 'CHỌN A?', W * 0.23, floorY * 0.52, -1);
      c.restore();

      // Right forest green panel
      c.save();
      c.beginPath(); c.rect(splitX - 12, 0, W - splitX + 12, floorY + 4); c.clip();
      drawSunburst(c, ['#437d53', '#2d5c3b', '#6ea67a'], 'xanh_giai_phap', localT, splitX * 1.5, floorY * 0.55, floorY);
      drawCharacter(c, rightChar, 'vui', 'mac_dinh', W * 0.75, floorY + 6, IS_WIDE ? 0.62 : 0.68, 0, localT, -1);
      drawDebateIcon(parts[1] || 'CHỌN B?', W * 0.77, floorY * 0.52, 1);
      c.restore();

      // Jagged white paper tear seam down middle
      const rng = makeRng(hashStr(sc.nhan || 'debate'));
      const tearPts = [];
      const steps = 28;
      for (let i = 0; i <= steps; i++) {{
        tearPts.push([splitX + (rng() - 0.5) * 28, (floorY / steps) * i]);
      }}
      c.save();
      c.strokeStyle = WHITE_PAPER; c.lineWidth = 24; c.lineJoin = 'round';
      c.beginPath(); tearPts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.stroke();
      c.strokeStyle = '#c84638'; c.lineWidth = 6;
      c.beginPath(); tearPts.forEach((p, i) => (i ? c.lineTo(p[0] - 8, p[1]) : c.moveTo(p[0] - 8, p[1]))); c.stroke();
      c.restore();

      // Option ribbons
      drawTornRibbon(c, parts[0] || 'CHỌN A?', W * 0.25, floorY * 0.36, W * 0.40, 'vang', -4, cl((localT - 0.15) / 0.3), 31, IS_WIDE ? 38 : 42);
      drawTornRibbon(c, parts[1] || 'CHỌN B?', W * 0.75, floorY * 0.36, W * 0.40, 'kem', 3.5, cl((localT - 0.4) / 0.3), 39, IS_WIDE ? 38 : 42);
    }} else if (insert === 'cta_outro') {{
      // Dual smiling characters side by side
      const sDual = IS_WIDE ? 0.74 : 0.88;
      drawCharacter(c, sc.char_id || 'dev_tre', 'vui', 'mac_dinh', W * 0.32, COUNTER_Y + 8, sDual, mouth, localT, 1);
      drawCharacter(c, sc.char2_id || 'chu_tho_in', 'vui', 'mac_dinh', W * 0.69, COUNTER_Y + 8, sDual, 0, localT, -1);
    }} else if (insert === 'phone_app') {{
      const px = IS_WIDE ? W * 0.20 : W * 0.08, py = COUNTER_Y * 0.31, pw = IS_WIDE ? 340 : 380, ph = IS_WIDE ? 470 : 620;
      const pop = eBack(cl(localT / 0.35));
      drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'hoang_loan', sc.pose || 'om_dau', IS_WIDE ? W * 0.72 : W * 0.66, COUNTER_Y + 8, IS_WIDE ? 0.78 : 0.90, mouth, localT, -1);
      c.save(); c.translate(px + pw / 2, py + ph / 2); c.scale(pop, pop); c.translate(-(px + pw / 2), -(py + ph / 2));
      drawPhoneFrame(c, px, py, pw, ph);
      c.font = `900 ${{IS_WIDE ? 30 : 36}}px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center';
      c.fillText((parts[0] || 'APP TỰ LÀM').toUpperCase(), px + pw / 2, py + 95, pw - 56);
      c.fillStyle = '#fffaf0'; c.strokeStyle = INK; c.lineWidth = 4;
      roundRectPath(c, px + 34, py + 135, pw - 68, ph * 0.20, 12); c.fill(); c.stroke();
      c.fillStyle = '#b93f32'; c.font = `900 ${{IS_WIDE ? 34 : 42}}px ${{FONT}}`;
      c.fillText((parts[1] || '1 TỐI LÀ XONG').toUpperCase(), px + pw / 2, py + ph * 0.56, pw - 64);
      // Green CTA pill button
      c.fillStyle = '#477d56'; c.strokeStyle = INK; c.lineWidth = 4.5;
      roundRectPath(c, px + 42, py + ph * 0.70, pw - 84, 72, 16); c.fill(); c.stroke();
      c.fillStyle = '#fff8e8'; c.font = `900 32px ${{FONT}}`;
      c.fillText((parts[2] || 'CHẠY NGON').toUpperCase(), px + pw / 2, py + ph * 0.70 + 38, pw - 104);
      c.restore();
    }} else if (insert === 'social_post') {{
      const cw = IS_WIDE ? 780 : 840, ch = IS_WIDE ? 360 : 450;
      const cx = W * 0.5, cy = COUNTER_Y * 0.54;
      const pop = eBack(cl(localT / 0.32));
      c.save(); c.translate(cx, cy); c.scale(pop, pop); c.rotate(-0.01);
      c.fillStyle = 'rgba(15,10,6,0.34)';
      roundRectPath(c, -cw / 2 + 10, -ch / 2 + 12, cw, ch, 22); c.fill();
      c.fillStyle = '#f2e8cf'; c.strokeStyle = INK; c.lineWidth = 6;
      roundRectPath(c, -cw / 2, -ch / 2, cw, ch, 22); c.fill(); c.stroke();
      // Avatar + Name
      c.fillStyle = '#4c8fa6';
      c.beginPath(); c.arc(-cw / 2 + 66, -ch / 2 + 66, 36, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = CREAM;
      c.beginPath(); c.arc(-cw / 2 + 66, -ch / 2 + 56, 13, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(-cw / 2 + 66, -ch / 2 + 86, 20, Math.PI, Math.PI * 2); c.fill();
      c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillStyle = INK; c.font = `900 32px ${{FONT}}`;
      c.fillText((parts[0] || 'TOÀN ĐIỆN LẠNH').toUpperCase(), -cw / 2 + 120, -ch / 2 + 56);
      c.fillStyle = '#736c62'; c.font = `700 22px ${{FONT}}`;
      c.fillText('VỪA XONG', -cw / 2 + 120, -ch / 2 + 90);
      // Post Headline
      c.textAlign = 'center';
      const pTxt = (parts[1] || 'TỰ LÀM APP BẰNG AI!').toUpperCase();
      const lines = wrapLines(c, pTxt, IS_WIDE ? 44 : 52, cw - 88, 900, FONT).slice(0, 2);
      c.font = `900 ${{IS_WIDE ? 44 : 52}}px ${{FONT}}`;
      lines.forEach((ln, i) => {{
        c.fillStyle = i === 0 ? '#1f4e78' : '#b83c2c';
        c.fillText(ln, 0, -24 + i * 62, cw - 80);
      }});
      // Heart + Live Rolling Counter (`0->200 NGƯỜI`)
      c.strokeStyle = '#c4bba5'; c.lineWidth = 3;
      c.beginPath(); c.moveTo(-cw / 2 + 34, ch / 2 - 120); c.lineTo(cw / 2 - 34, ch / 2 - 120); c.stroke();
      c.fillStyle = '#c84234'; c.strokeStyle = INK; c.lineWidth = 4;
      c.beginPath(); c.moveTo(-cw / 2 + 66, ch / 2 - 52); c.bezierCurveTo(-cw / 2 + 34, ch / 2 - 78, -cw / 2 + 38, ch / 2 - 102, -cw / 2 + 66, ch / 2 - 82); c.bezierCurveTo(-cw / 2 + 94, ch / 2 - 102, -cw / 2 + 98, ch / 2 - 78, -cw / 2 + 66, ch / 2 - 52); c.fill(); c.stroke();
      c.textAlign = 'left'; c.fillStyle = INK; c.font = `900 38px ${{FONT}}`;
      c.fillText(parts[2] || '512', -cw / 2 + 108, ch / 2 - 70);
      const rawCnt = parts[3] || '0->200 NGƯỜI';
      const cm = rawCnt.match(/(\\d+)\\s*->\\s*(\\d+)\\s*(.*)/);
      let cntStr = rawCnt;
      if (cm) {{
        const a = parseInt(cm[1], 10), b = parseInt(cm[2], 10);
        const cur = Math.round(lerp(a, b, eOut(cl(localT / (dur * 0.72)))));
        cntStr = `${{cur}} ${{cm[3] || ''}}`.trim();
      }}
      c.fillStyle = '#eed9bf'; c.strokeStyle = '#b93f32'; c.lineWidth = 5;
      roundRectPath(c, 40, ch / 2 - 102, cw / 2 - 74, 68, 12); c.fill(); c.stroke();
      c.textAlign = 'center'; c.fillStyle = '#b93f32'; c.font = `900 38px ${{FONT}}`;
      c.fillText(cntStr.toUpperCase(), 40 + (cw / 2 - 74) / 2, ch / 2 - 66, cw / 2 - 94);
      c.restore();
    }} else if (insert === 'business_card') {{
      const cw = IS_WIDE ? 760 : 880, ch = IS_WIDE ? 360 : 450;
      const cx = W * 0.5, cy = COUNTER_Y * 0.51;
      const pop = eBack(cl(localT / 0.35));
      c.save(); c.translate(cx, cy); c.scale(pop, pop);
      c.fillStyle = 'rgba(15,10,6,0.34)';
      c.fillRect(-cw / 2 + 12, -ch / 2 + 14, cw, ch);
      c.fillStyle = '#f2ead4'; c.strokeStyle = INK; c.lineWidth = 6;
      c.fillRect(-cw / 2, -ch / 2, cw, ch); c.strokeRect(-cw / 2, -ch / 2, cw, ch);
      // Green header band
      c.fillStyle = '#4c8064'; c.fillRect(-cw / 2, -ch / 2, cw, ch * 0.30);
      c.strokeRect(-cw / 2, -ch / 2, cw, ch * 0.30);
      c.font = `900 48px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText((parts[0] || 'DANH THIẾP').toUpperCase(), -cw / 2 + 40, -ch / 2 + ch * 0.15, cw * 0.48);
      c.font = `900 26px ${{FONT}}`; c.textAlign = 'right';
      const rightTag = (parts[3] && !/thiếu|lỗi|sai/i.test(parts[3])) ? parts[3].toUpperCase() : 'LIÊN HỆ';
      c.fillText(rightTag, cw / 2 - 40, -ch / 2 + ch * 0.15, cw * 0.40);
      c.textAlign = 'left'; c.fillStyle = INK; c.font = `900 ${{IS_WIDE ? 36 : 44}}px ${{FONT}}`;
      c.fillText((parts[1] || 'DỊCH VỤ CHẤT LƯỢNG').toUpperCase(), -cw / 2 + 40, -14, cw - 80);
      c.font = `700 24px ${{FONT}}`; c.fillStyle = '#6d655a';
      c.fillText(parts[3] ? parts[3].toUpperCase() : 'THÔNG TIN XÁC THỰC', -cw / 2 + 40, 32, cw - 80);
      // Phone line + Animated Red Pen Circle!
      c.fillStyle = INK; c.font = `900 ${{IS_WIDE ? 46 : 56}}px ${{FONT}}`;
      c.fillText('ĐT:', -cw / 2 + 40, ch / 2 - 84);
      const numStr = parts[2] || '0900 123 456';
      c.fillStyle = '#c43a2b';
      c.fillText(numStr, -cw / 2 + 150, ch / 2 - 84);
      const penP = cl((localT - 0.55) / 0.72);
      if (penP > 0) {{
        const ex = -cw / 2 + 408, ey = ch / 2 - 84, rx = 236, ry = 54;
        c.strokeStyle = '#c83428'; c.lineWidth = 8; c.lineCap = 'round';
        c.beginPath();
        c.ellipse(ex, ey, rx, ry, -0.03, -Math.PI * 0.9, -Math.PI * 0.9 + Math.PI * 2.1 * eOut(penP));
        c.stroke();
        // Moving Red Pencil
        const ang = -Math.PI * 0.9 + Math.PI * 2.1 * eOut(penP);
        if (penP < 0.96) {{
          const px = ex + Math.cos(ang) * rx, py = ey + Math.sin(ang) * ry;
          c.save(); c.translate(px, py); c.rotate(0.65);
          c.fillStyle = '#c83e2e'; c.strokeStyle = INK; c.lineWidth = 4;
          c.fillRect(-10, 0, 20, 140); c.strokeRect(-10, 0, 20, 140);
          c.fillStyle = '#f2d9b1'; c.beginPath(); c.moveTo(-10, 0); c.lineTo(0, -28); c.lineTo(10, 0); c.closePath(); c.fill(); c.stroke();
          c.restore();
        }}
        // Yellow `?` stamp only when parts[3] hints missing/error
        if (penP > 0.75 && /thiếu|lỗi|sai/i.test(parts[3] || '')) {{
          const qPop = eBack(cl((penP - 0.75) / 0.25));
          c.save(); c.translate(ex + rx - 16, ey); c.scale(qPop, qPop);
          c.fillStyle = '#f0be38'; c.strokeStyle = INK; c.lineWidth = 5;
          roundRectPath(c, -28, -34, 56, 68, 10); c.fill(); c.stroke();
          c.font = `900 46px ${{FONT}}`; c.fillStyle = '#b93528'; c.textAlign = 'center'; c.textBaseline = 'middle';
          c.fillText('?', 0, 2);
          c.restore();
        }}
      }}
      c.restore();
    }} else if (insert === 'buttons_stack') {{
      const pw = IS_WIDE ? 380 : 480, ph = IS_WIDE ? 480 : 720;
      const cx = W * 0.5, cy = COUNTER_Y * 0.54;
      drawPhoneFrame(c, cx - pw / 2, cy - ph / 2, pw, ph, '#eadec3');
      c.fillStyle = '#477d56';
      roundRectPath(c, cx - pw / 2 + 22, cy - ph / 2 + 48, pw - 44, 128, 14); c.fill();
      c.font = `900 ${{IS_WIDE ? 28 : 34}}px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
      const headLines = wrapLines(c, (parts[0] || 'MÁY LẠNH BỊ LÀM SAO?').toUpperCase(), IS_WIDE ? 26 : 32, pw - 84, 900, FONT).slice(0, 2);
      headLines.forEach((ln, i) => c.fillText(ln, cx, cy - ph / 2 + 112 + (i - (headLines.length - 1) / 2) * 38));
      const btns = [
        [parts[1] || 'KHÔNG MÁT', '#c43e31'],
        [parts[2] || 'CHẢY NƯỚC', '#2f729c'],
        [parts[3] || 'KÊU TO', '#d9a42e'],
      ];
      btns.forEach(([txt, col], i) => {{
        const bp = eBack(cl((localT - 0.35 - i * 0.42) / 0.32));
        if (bp <= 0.01) return;
        const by = cy - ph / 2 + 255 + i * (IS_WIDE ? 86 : 122);
        c.save(); c.translate(cx, by); c.scale(bp, bp);
        c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 5;
        roundRectPath(c, -pw * 0.38, -42, pw * 0.76, 84, 16); c.fill(); c.stroke();
        c.font = `900 ${{IS_WIDE ? 30 : 38}}px ${{FONT}}`; c.fillStyle = i === 2 ? INK : '#fffaf0';
        c.fillText(txt.toUpperCase(), 0, 2, pw * 0.68);
        c.restore();
      }});
    }} else if (insert === 'calendar') {{
      const cw = IS_WIDE ? 430 : 470, ch = IS_WIDE ? 420 : 530;
      const cx = IS_WIDE ? W * 0.30 : W * 0.28, cy = COUNTER_Y * 0.56;
      drawCharacter(c, sc.char_id || 'tho_may_lanh', 'suy_ngam', 'mac_dinh', IS_WIDE ? W * 0.72 : W * 0.74, COUNTER_Y + 8, IS_WIDE ? 0.78 : 0.88, mouth, localT, -1);
      const pop = eBack(cl(localT / 0.32));
      c.save(); c.translate(cx, cy); c.scale(pop, pop); c.rotate(-0.02);
      c.fillStyle = 'rgba(15,10,6,0.34)'; c.fillRect(-cw / 2 + 10, -ch / 2 + 12, cw, ch);
      c.fillStyle = '#f4ebd4'; c.strokeStyle = INK; c.lineWidth = 6;
      c.fillRect(-cw / 2, -ch / 2, cw, ch); c.strokeRect(-cw / 2, -ch / 2, cw, ch);
      c.fillStyle = '#2d729c'; c.fillRect(-cw / 2, -ch / 2, cw, 82); c.strokeRect(-cw / 2, -ch / 2, cw, 82);
      c.font = `900 32px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText((parts[0] || 'LỊCH HẸN TUẦN NÀY').toUpperCase(), 0, -ch / 2 + 42, cw - 36);
      ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN'].forEach((d, idx) => {{
        const col = idx % 4, row = Math.floor(idx / 4);
        const dx = -cw / 2 + 34 + col * 102, dy = -ch / 2 + 114 + row * 94;
        c.fillStyle = WHITE_PAPER; c.strokeStyle = INK; c.lineWidth = 4;
        c.fillRect(dx, dy, 84, 72); c.strokeRect(dx, dy, 84, 72);
        c.fillStyle = INK; c.font = `900 28px ${{FONT}}`;
        c.fillText(d, dx + 42, dy + 38);
      }});
      c.font = `900 ${{IS_WIDE ? 64 : 76}}px ${{FONT}}`; c.fillStyle = '#b93f32';
      c.fillText((parts[1] || '0 KHÁCH').toUpperCase(), 0, ch / 2 - 78, cw - 48);
      c.restore();
    }} else if (insert === 'book_cover') {{
      const bx = IS_WIDE ? W * 0.28 : W * 0.29, by = COUNTER_Y * 0.54;
      const bw = IS_WIDE ? 330 : 390, bh = IS_WIDE ? 460 : 560;
      drawCharacter(c, sc.char_id || 'chu_tho_in', 'giai_thich', 'mac_dinh', IS_WIDE ? W * 0.72 : W * 0.75, COUNTER_Y + 8, IS_WIDE ? 0.80 : 0.90, mouth, localT, -1);
      const pop = eBack(cl(localT / 0.32));
      c.save(); c.translate(bx, by); c.scale(pop, pop); c.rotate(-0.04);
      c.fillStyle = 'rgba(15,10,6,0.38)'; c.fillRect(-bw / 2 + 18, -bh / 2 + 18, bw, bh);
      c.fillStyle = '#edb83b'; c.strokeStyle = INK; c.lineWidth = 6.5;
      c.fillRect(-bw / 2, -bh / 2, bw, bh); c.strokeRect(-bw / 2, -bh / 2, bw, bh);
      c.fillStyle = '#c43e2e';
      c.fillRect(-bw / 2 + 28, -bh / 2 + 78, bw - 56, 175); c.strokeRect(-bw / 2 + 28, -bh / 2 + 78, bw - 56, 175);
      const lines = wrapLines(c, (parts[0] || 'LỜI NGUYỀN KIẾN THỨC').toUpperCase(), 42, bw - 92, 900, FONT).slice(0, 3);
      c.fillStyle = '#fff9eb'; c.font = `900 42px ${{FONT}}`; c.textAlign = 'center'; c.textBaseline = 'middle';
      lines.forEach((ln, i) => c.fillText(ln, 0, -bh / 2 + 166 + (i - (lines.length - 1) / 2) * 46));
      c.fillStyle = INK; c.font = `900 32px ${{FONT}}`;
      c.fillText((parts[1] || 'TÁC GIẢ').toUpperCase(), 0, bh / 2 - 84, bw - 60);
      c.restore();
    }} else if (insert === 'metaphor_icon') {{
      drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'vui', sc.pose || 'mac_dinh', W * 0.5, COUNTER_Y + 8, IS_WIDE ? 0.65 : 0.72, mouth, localT, 1);
      drawMetaphorIcon(c, parts[0] || 'doi_mat', W * 0.5, COUNTER_Y * 0.36, IS_WIDE ? 0.85 : 1.0, localT);
    }} else if (insert === 'stat_counter') {{
      drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'ngac_nhien', sc.pose || 'mac_dinh', IS_WIDE ? W * 0.72 : W * 0.74, COUNTER_Y + 8, IS_WIDE ? 0.76 : 0.86, mouth, localT, -1);
      const pop = eBack(cl(localT / 0.35));
      c.save(); c.translate(IS_WIDE ? W * 0.34 : W * 0.35, COUNTER_Y * 0.52); c.scale(pop, pop); c.rotate(-0.03);
      c.fillStyle = 'rgba(15,10,6,0.36)'; roundRectPath(c, -230, -140, 480, 290, 20); c.fill();
      c.fillStyle = '#f2e8cf'; c.strokeStyle = INK; c.lineWidth = 7;
      roundRectPath(c, -240, -150, 480, 290, 20); c.fill(); c.stroke();
      c.fillStyle = '#c43e31'; c.font = `900 108px ${{FONT}}`; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(parts[0] || '10X', 0, -28, 420);
      c.fillStyle = INK; c.font = `900 34px ${{FONT}}`;
      c.fillText((parts[1] || 'KẾT QUẢ').toUpperCase(), 0, 74, 420);
      c.restore();
    }} else if (insert === 'ribbon_stack') {{
      const rows = parts.length ? parts.slice(0, 3) : ['BƯỚC 1', 'BƯỚC 2', 'BƯỚC 3'];
      const styles = ['do', 'vang', 'xanh_la'];
      rows.forEach((txt, i) => {{
        drawTornRibbon(c, txt, W * 0.5, COUNTER_Y * (0.34 + i * 0.16), W * 0.84, styles[i % 3], i % 2 === 0 ? -1.8 : 1.6, cl((localT - 0.15 - i * 0.38) / 0.32), 200 + i * 19, IS_WIDE ? 40 : 48);
      }});
    }} else if (insert === 'diagram_callout') {{
      drawCharacter(c, sc.char_id || 'co_ban_nuoc', sc.expr || 'ngac_nhien', 'mac_dinh', W * 0.5, floorY + 8, IS_WIDE ? 0.62 : 0.68, mouth, localT, 1);
      const subj = (parts[0] || 'CHỦ ĐỀ').toLowerCase();
      if (/máy lạnh|điều hòa/.test(subj)) {{
        drawACUnit(c, W * 0.5 - 240, floorY * 0.27, 480, 128);
      }} else if (/điện thoại|app|ứng dụng/.test(subj)) {{
        drawPhoneFrame(c, W * 0.5 - 120, floorY * 0.20, 240, 240);
      }} else if (/tiền|lương|ví|giá/.test(subj)) {{
        drawMetaphorIcon(c, 'to_tien', W * 0.5, floorY * 0.30, 0.9, localT);
      }} else if (/cà phê|trà|nước/.test(subj)) {{
        c.fillStyle = '#f5ead2'; c.strokeStyle = INK; c.lineWidth = 6;
        roundRectPath(c, W * 0.5 - 70, floorY * 0.22, 140, 150, 16); c.fill(); c.stroke();
        c.fillStyle = '#6f4e37'; c.fillRect(W * 0.5 - 54, floorY * 0.25, 108, 60);
      }} else if (/sách|học|não/.test(subj)) {{
        drawMetaphorIcon(c, 'nao_bo', W * 0.5, floorY * 0.30, 0.85, localT);
      }} else {{
        c.fillStyle = '#f4ebd4'; c.strokeStyle = INK; c.lineWidth = 6;
        roundRectPath(c, W * 0.5 - 220, floorY * 0.25, 440, 130, 14); c.fill(); c.stroke();
        c.font = `900 34px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText((parts[0] || 'ĐIỂM CHÍNH').toUpperCase(), W * 0.5, floorY * 0.25 + 65, 390);
      }}
      c.fillStyle = '#edb83b'; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath(); c.arc(W * 0.5 + 240, floorY * 0.44, 92, 0, Math.PI * 2); c.fill(); c.stroke();
      c.font = `900 22px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
      const zoomLines = wrapLines(c, (parts[1] || 'CHI TIẾT').toUpperCase(), 22, 150, 900, FONT).slice(0, 2);
      zoomLines.forEach((ln, li) => c.fillText(ln, W * 0.5 + 240, floorY * 0.44 + (li - (zoomLines.length - 1) / 2) * 26));
      c.strokeStyle = '#c83e2e'; c.lineWidth = 9;
      c.beginPath(); c.moveTo(W * 0.18, floorY * 0.64); c.lineTo(W * 0.18, floorY * 0.39); c.stroke();
      c.beginPath(); c.moveTo(W * 0.18 - 18, floorY * 0.42); c.lineTo(W * 0.18, floorY * 0.38); c.lineTo(W * 0.18 + 18, floorY * 0.42); c.stroke();
    }} else if (insert === 'newspaper_clip') {{
      const nw = IS_WIDE ? 980 : 880, nh = IS_WIDE ? 520 : 760;
      const cx = W * 0.5, cy = floorY * 0.56;
      const pop = eBack(cl(localT / 0.36));
      c.save(); c.translate(cx, cy); c.rotate(-0.018); c.scale(pop, pop);
      const pts = buildTornPoly(nw, nh, hashStr(parts[0] || 'news') + 9, 10);
      c.save(); c.translate(12, 14); drawPoly(c, pts); c.fillStyle = 'rgba(18,12,8,0.34)'; c.fill(); c.restore();
      drawPoly(c, pts); c.fillStyle = '#efe6cf'; c.fill(); c.strokeStyle = INK; c.lineWidth = 5; c.stroke();
      // Masthead
      c.fillStyle = INK; c.fillRect(-nw / 2 + 34, -nh / 2 + 28, nw - 68, 56);
      c.font = `900 28px ${{FONT}}`; c.fillStyle = '#f6eedb'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('BẢN TIN ĐẶC BIỆT · HỒ SƠ THỰC TẾ', 0, -nh / 2 + 57);
      // Headline with yellow highlighter sweep
      const hlTxt = (parts[0] || 'TIÊU ĐỀ BÁO CHÍ GÂY SỐC').toUpperCase();
      const hlLines = wrapLines(c, hlTxt, IS_WIDE ? 46 : 52, nw - 96, 900, FONT).slice(0, 3);
      const hlSweep = eOut(cl((localT - 0.32) / 0.55));
      hlLines.forEach((ln, i) => {{
        const yy = -nh / 2 + 148 + i * 62;
        if (i === hlLines.length - 1 && hlSweep > 0.02) {{
          c.fillStyle = 'rgba(250,204,21,0.72)';
          c.fillRect(-nw / 2 + 52, yy - 24, (nw - 104) * hlSweep, 48);
        }}
        c.font = `900 ${{IS_WIDE ? 46 : 52}}px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center';
        c.fillText(ln, 0, yy, nw - 90);
      }});
      // Faux newspaper columns + retro editorial photo illustration
      const colTop = -nh / 2 + 148 + hlLines.length * 62 + 26;
      const boxH = Math.max(120, nh / 2 - colTop - 48);
      const bx0 = -nw / 2 + 44, bw0 = nw * 0.42;
      c.fillStyle = '#d8cfb8'; c.strokeStyle = INK; c.lineWidth = 4;
      c.fillRect(bx0, colTop, bw0, boxH); c.strokeRect(bx0, colTop, bw0, boxH);
      hatchRect(c, bx0, colTop, bw0, boxH, 10, -35, 0.16);
      // Editorial mini-bars + magnifying lens inside newspaper photo
      const barBase = colTop + boxH - 42;
      [0.34, 0.52, 0.80].forEach((frac, bi) => {{
        const rx = bx0 + bw0 * (0.20 + bi * 0.22);
        const rh = Math.max(24, (boxH - 86) * frac);
        c.fillStyle = bi === 2 ? '#c83e2e' : (bi === 1 ? '#d9a441' : '#586e78');
        c.fillRect(rx, barBase - rh, bw0 * 0.15, rh);
        c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(rx, barBase - rh, bw0 * 0.15, rh);
      }});
      c.strokeStyle = INK; c.lineWidth = 3.5;
      c.beginPath(); c.moveTo(bx0 + 26, barBase); c.lineTo(bx0 + bw0 - 26, barBase); c.stroke();
      c.fillStyle = '#40362e'; c.font = `800 17px ${{FONT}}`; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('ẢNH MINH HỌA', bx0 + bw0 * 0.5, colTop + boxH - 19);
      for (let l = 0; l < Math.floor(boxH / 28); l++) {{
        c.fillStyle = 'rgba(40,32,26,0.42)';
        c.fillRect(nw * 0.0, colTop + 8 + l * 28, nw * 0.42 - (l % 3 === 2 ? 70 : 0), 12);
      }}
      // Red truth stamp slamming down
      const stU = cl((localT - 0.55) / 0.24);
      if (stU > 0) {{
        const stTxt = (parts[1] || 'SỰ THẬT').toUpperCase();
        c.save(); c.translate(nw * 0.22, colTop + boxH * 0.5); c.rotate(-0.14);
        const sSc = lerp(2.2, 1.0, eOut(stU));
        c.scale(sSc, sSc);
        c.fillStyle = 'rgba(255,250,238,0.92)'; c.strokeStyle = '#c83428'; c.lineWidth = 8;
        c.fillRect(-150, -48, 300, 96); c.strokeRect(-150, -48, 300, 96);
        c.font = `900 40px ${{FONT}}`; c.fillStyle = '#c83428'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(stTxt, 0, 2, 270);
        c.restore();
      }}
      c.restore();
    }} else if (insert === 'sticky_board') {{
      const notes = (parts.length ? parts : ['Ý chính 1', 'Ý chính 2', 'Áp dụng ngay']).slice(0, 4);
      const colors = ['#fde68a', '#fbcfe8', '#a7f3d0', '#fed7aa'];
      const bw = IS_WIDE ? 1180 : 900, bh = IS_WIDE ? 520 : 760;
      const cx = W * 0.5, cy = floorY * 0.56;
      c.save(); c.translate(cx, cy);
      c.fillStyle = '#c49d68'; c.strokeStyle = INK; c.lineWidth = 7;
      roundRectPath(c, -bw / 2, -bh / 2, bw, bh, 22); c.fill(); c.stroke();
      hatchRect(c, -bw / 2, -bh / 2, bw, bh, 18, 25, 0.09, '#5e3d1e');
      notes.forEach((txt, i) => {{
        const pop = eBack(cl((localT - 0.14 - i * 0.24) / 0.30));
        if (pop <= 0.01) return;
        const cols = IS_WIDE ? notes.length : 2;
        const row = IS_WIDE ? 0 : Math.floor(i / 2);
        const col = IS_WIDE ? i : (i % 2);
        const nw = IS_WIDE ? (bw - 120) / cols - 28 : (bw - 120) / 2;
        const nh = IS_WIDE ? 310 : 280;
        const isLastOdd = !IS_WIDE && notes.length === 3 && i === 2;
        const nx = IS_WIDE
          ? (-bw / 2 + 60 + (col + 0.5) * ((bw - 120) / cols))
          : (isLastOdd ? 0 : (-bw / 2 + 44 + col * (nw + 32) + nw / 2));
        const ny = IS_WIDE ? 10 : (-bh / 2 + 195 + row * (nh + 48));
        c.save(); c.translate(nx, ny); c.rotate((i % 2 === 0 ? -0.05 : 0.05)); c.scale(pop, pop);
        c.fillStyle = 'rgba(18,12,8,0.28)'; c.fillRect(-nw / 2 + 8, -nh / 2 + 10, nw, nh);
        c.fillStyle = colors[i % colors.length]; c.strokeStyle = INK; c.lineWidth = 5;
        c.fillRect(-nw / 2, -nh / 2, nw, nh); c.strokeRect(-nw / 2, -nh / 2, nw, nh);
        // Red thumbtack pin
        c.fillStyle = '#dc2626'; c.beginPath(); c.arc(0, -nh / 2 + 16, 14, 0, Math.PI * 2); c.fill(); c.stroke();
        const ls = wrapLines(c, txt, IS_WIDE ? 30 : 34, nw - 44, 800, HAND).slice(0, 4);
        c.font = `700 ${{IS_WIDE ? 30 : 34}}px ${{HAND}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
        ls.forEach((ln, li) => c.fillText(ln, 0, 12 + (li - (ls.length - 1) / 2) * 40, nw - 32));
        c.restore();
      }});
      c.restore();
    }} else if (insert === 'before_after') {{
      const cw = IS_WIDE ? 520 : 410, ch = IS_WIDE ? 440 : 540;
      const gap = IS_WIDE ? 130 : 76, cy = floorY * 0.56;
      const drawCard = (x, label, body, bg, fg, delay, rot) => {{
        const p = eBack(cl((localT - delay) / 0.34));
        if (p <= 0.01) return;
        c.save(); c.translate(x, cy); c.rotate(rot); c.scale(p, p);
        const pts = buildTornPoly(cw, ch, hashStr(label) + 12, 8);
        c.save(); c.translate(10, 12); drawPoly(c, pts); c.fillStyle = 'rgba(18,12,8,0.34)'; c.fill(); c.restore();
        drawPoly(c, pts); c.fillStyle = '#f8f3e4'; c.fill(); c.strokeStyle = INK; c.lineWidth = 6; c.stroke();
        c.fillStyle = bg; c.fillRect(-cw / 2 + 16, -ch / 2 + 18, cw - 32, 78); c.strokeRect(-cw / 2 + 16, -ch / 2 + 18, cw - 32, 78);
        c.font = `900 38px ${{FONT}}`; c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(label, 0, -ch / 2 + 57);
        const ls = wrapLines(c, body, IS_WIDE ? 42 : 38, cw - 68, 900, FONT).slice(0, 4);
        c.font = `900 ${{IS_WIDE ? 42 : 38}}px ${{FONT}}`; c.fillStyle = INK;
        ls.forEach((ln, li) => c.fillText(ln, 0, 32 + (li - (ls.length - 1) / 2) * 52, cw - 52));
        c.restore();
      }};
      drawCard(W * 0.5 - cw / 2 - gap / 2, '✗ TRƯỚC', (parts[0] || 'CÁCH CŨ').toUpperCase(), '#c43e31', '#fff8e8', 0.05, -0.025);
      drawCard(W * 0.5 + cw / 2 + gap / 2, '✓ SAU', (parts[1] || 'CÁCH MỚI').toUpperCase(), '#3c7c52', '#fff8e8', 0.35, 0.025);
      // Bold arrow center
      const ap = eOut(cl((localT - 0.25) / 0.3));
      if (ap > 0.05) {{
        c.save(); c.translate(W * 0.5, cy); c.scale(ap, ap);
        c.fillStyle = '#facc15'; c.strokeStyle = INK; c.lineWidth = 6;
        c.beginPath(); c.arc(0, 0, 46, 0, Math.PI * 2); c.fill(); c.stroke();
        c.font = `900 44px ${{FONT}}`; c.fillStyle = '#b91c1c'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('→', 0, 2);
        c.restore();
      }}
    }} else if (insert === 'bar_chart') {{
      const rows = (parts.length ? parts : ['Cũ: 25', 'Thử: 55', 'Mới: 90']).slice(0, 5);
      const parsed = rows.map((r, i) => {{
        const m = r.match(/^(.*?)[:=]\\s*(\\d+(?:[.,]\\d+)?)(.*)$/);
        if (m) return {{ lbl: m[1].trim(), val: parseFloat(m[2].replace(',', '.')), suf: m[3].trim() }};
        return {{ lbl: r.slice(0, 14), val: 25 + i * 28, suf: '' }};
      }});
      const maxV = Math.max(1, ...parsed.map(x => x.val));
      const bw = IS_WIDE ? 980 : 880, bh = IS_WIDE ? 500 : 680;
      const cx = W * 0.5, cy = floorY * 0.56;
      c.save(); c.translate(cx, cy);
      c.fillStyle = 'rgba(18,12,8,0.34)'; c.fillRect(-bw / 2 + 12, -bh / 2 + 14, bw, bh);
      c.fillStyle = '#f7f1e1'; c.strokeStyle = INK; c.lineWidth = 7;
      c.fillRect(-bw / 2, -bh / 2, bw, bh); c.strokeRect(-bw / 2, -bh / 2, bw, bh);
      // Grid lines
      c.strokeStyle = 'rgba(100,90,75,0.22)'; c.lineWidth = 2;
      for (let g = 1; g <= 4; g++) {{
        const gy = bh / 2 - 110 - g * ((bh - 200) / 4);
        c.beginPath(); c.moveTo(-bw / 2 + 56, gy); c.lineTo(bw / 2 - 56, gy); c.stroke();
      }}
      const baseLineY = bh / 2 - 110;
      c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath(); c.moveTo(-bw / 2 + 52, baseLineY); c.lineTo(bw / 2 - 52, baseLineY); c.stroke();
      const slot = (bw - 140) / parsed.length;
      const cols = ['#4e7f91', '#d9a441', '#4a7f56', '#c83e2e', '#7b583d'];
      parsed.forEach((d, i) => {{
        const grow = eOut(cl((localT - 0.14 - i * 0.18) / 0.55));
        const barH = Math.max(12, ((d.val / maxV) * (bh - 240)) * grow);
        const barW = Math.min(130, slot * 0.62);
        const bx = -bw / 2 + 70 + (i + 0.5) * slot;
        c.fillStyle = (d.val === maxV) ? '#c83e2e' : cols[i % cols.length];
        c.strokeStyle = INK; c.lineWidth = 5;
        c.fillRect(bx - barW / 2, baseLineY - barH, barW, barH);
        c.strokeRect(bx - barW / 2, baseLineY - barH, barW, barH);
        c.font = `900 32px ${{FONT}}`; c.fillStyle = (d.val === maxV) ? '#c83e2e' : INK; c.textAlign = 'center';
        c.fillText(`${{Math.round(d.val * grow)}}${{d.suf}}`, bx, baseLineY - barH - 26);
        c.font = `800 24px ${{FONT}}`; c.fillStyle = INK;
        c.fillText(d.lbl.toUpperCase(), bx, baseLineY + 42, slot - 12);
      }});
      c.restore();
    }} else if (insert === 'timeline_steps') {{
      const items = (parts.length ? parts : ['Khởi động', 'Thực hành', 'Tối ưu']).slice(0, 4);
      const topY = IS_WIDE ? floorY * 0.30 : floorY * 0.28;
      const botY = floorY - (IS_WIDE ? 88 : 138);
      const span = Math.max(120, botY - topY);
      const lineP = eOut(cl(localT / 0.7));
      c.save(); c.strokeStyle = INK; c.setLineDash([16, 12]); c.lineWidth = 7;
      c.beginPath(); c.moveTo(W * 0.5, topY); c.lineTo(W * 0.5, topY + span * lineP); c.stroke();
      c.setLineDash([]);
      items.forEach((txt, i) => {{
        const pop = eBack(cl((localT - 0.14 - i * 0.24) / 0.3));
        if (pop <= 0.01) return;
        const yy = items.length === 1 ? (topY + botY) / 2 : (topY + (i / (items.length - 1)) * span);
        const side = i % 2 === 0 ? -1 : 1;
        const cw = IS_WIDE ? 520 : 380;
        const cx = W * 0.5 + side * (cw / 2 + 56);
        c.save(); c.translate(cx, yy); c.scale(pop, pop);
        c.fillStyle = 'rgba(18,12,8,0.28)'; c.fillRect(-cw / 2 + 6, -40 + 8, cw, 80);
        c.fillStyle = '#fff9ec'; c.strokeStyle = INK; c.lineWidth = 5;
        roundRectPath(c, -cw / 2, -42, cw, 84, 14); c.fill(); c.stroke();
        c.font = `900 ${{IS_WIDE ? 30 : 28}}px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(txt.toUpperCase(), 0, 2, cw - 36);
        c.restore();
        // Wax seal number badge
        c.save(); c.translate(W * 0.5, yy); c.scale(pop, pop);
        c.fillStyle = ['#c83e2e', '#d9a441', '#3c7c52', '#2d749c'][i % 4];
        c.strokeStyle = INK; c.lineWidth = 5;
        c.beginPath(); c.arc(0, 0, 34, 0, Math.PI * 2); c.fill(); c.stroke();
        c.font = `900 34px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('' + (i + 1), 0, 2);
        c.restore();
      }});
      c.restore();
    }} else if (insert === 'receipt_bill') {{
      const rows = (parts.length ? parts : ['Mục 1 = 45K', 'Mục 2 = 60K', 'TỔNG = 105K']).slice(0, 5);
      const rw = IS_WIDE ? 640 : 720, rh = Math.min(floorY * 0.68, 220 + rows.length * 82);
      const cx = W * 0.5, cy = floorY * 0.56;
      const drop = eOut(cl(localT / 0.42));
      c.save(); c.translate(cx, cy - (1 - drop) * 90); c.rotate(0.015);
      const pts = buildTornPoly(rw, rh, 712, 12);
      c.save(); c.translate(10, 12); drawPoly(c, pts); c.fillStyle = 'rgba(18,12,8,0.34)'; c.fill(); c.restore();
      drawPoly(c, pts); c.fillStyle = '#fffdf6'; c.fill(); c.strokeStyle = INK; c.lineWidth = 5.5; c.stroke();
      c.font = `900 34px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center';
      c.fillText('HÓA ĐƠN CHI TIẾT', 0, -rh / 2 + 58);
      c.setLineDash([10, 8]); c.strokeStyle = '#7c7468'; c.lineWidth = 3;
      c.beginPath(); c.moveTo(-rw / 2 + 36, -rh / 2 + 92); c.lineTo(rw / 2 - 36, -rh / 2 + 92); c.stroke(); c.setLineDash([]);
      rows.forEach((raw, i) => {{
        const rp = eOut(cl((localT - 0.18 - i * 0.22) / 0.28));
        if (rp <= 0.01) return;
        const yy = -rh / 2 + 148 + i * 78;
        const isLast = i === rows.length - 1;
        const [k, v] = raw.includes('=') ? raw.split('=', 2).map(s => s.trim()) : [raw, ''];
        c.globalAlpha = rp;
        if (isLast) {{
          c.fillStyle = '#fde68a'; c.fillRect(-rw / 2 + 30, yy - 32, rw - 60, 64);
          c.strokeStyle = '#c83e2e'; c.lineWidth = 4; c.strokeRect(-rw / 2 + 30, yy - 32, rw - 60, 64);
        }}
        c.font = `${{isLast ? 900 : 700}} ${{isLast ? 34 : 30}}px ${{FONT}}`;
        c.fillStyle = isLast ? '#b91c1c' : INK;
        c.textAlign = v ? 'left' : 'center';
        c.fillText(k, v ? (-rw / 2 + 48) : 0, yy + 2, rw - 240);
        if (v) {{
          c.textAlign = 'right';
          c.fillText(v.toUpperCase(), rw / 2 - 48, yy + 2, 200);
        }}
        c.globalAlpha = 1;
      }});
      c.restore();
    }} else if (insert === 'polaroid_collage') {{
      const items = (parts.length ? parts : ['Bối cảnh ban đầu', 'Bước ngoặt lớn', 'Kết quả thật']).slice(0, 3);
      const pw = IS_WIDE ? 320 : 310, ph = IS_WIDE ? 360 : 370;
      const posesP = items.length === 2
        ? [[-pw * 0.62, 0, -0.07], [pw * 0.62, 16, 0.06]]
        : IS_WIDE
        ? [[-pw * 1.15, 16, -0.07], [0, -18, 0.02], [pw * 1.15, 22, 0.07]]
        : [[-pw * 0.66, -210, -0.07], [pw * 0.66, -195, 0.06], [0, 195, -0.02]];
      c.save(); c.translate(W * 0.5, floorY * 0.56);
      // Connecting red string
      if (items.length > 1) {{
        c.strokeStyle = '#c83e2e'; c.lineWidth = 4;
        c.beginPath();
        posesP.forEach(([px, py], i) => (i ? c.lineTo(px, py - ph / 2 + 22) : c.moveTo(px, py - ph / 2 + 22)));
        c.stroke();
      }}
      items.forEach((cap, i) => {{
        const pop = eBack(cl((localT - 0.12 - i * 0.25) / 0.34));
        if (pop <= 0.01) return;
        const [px, py, rot] = posesP[i];
        c.save(); c.translate(px, py); c.rotate(rot); c.scale(pop, pop);
        c.fillStyle = 'rgba(18,12,8,0.34)'; c.fillRect(-pw / 2 + 10, -ph / 2 + 12, pw, ph);
        c.fillStyle = '#fffdf8'; c.strokeStyle = INK; c.lineWidth = 5;
        c.fillRect(-pw / 2, -ph / 2, pw, ph); c.strokeRect(-pw / 2, -ph / 2, pw, ph);
        const colors = ['#4e7f91', '#c87c3e', '#4a7f56'];
        c.fillStyle = colors[i % 3]; c.fillRect(-pw / 2 + 22, -ph / 2 + 24, pw - 44, ph - 122);
        c.strokeRect(-pw / 2 + 22, -ph / 2 + 24, pw - 44, ph - 122);
        hatchRect(c, -pw / 2 + 22, -ph / 2 + 24, pw - 44, ph - 122, 12, -32, 0.18, '#000');
        c.fillStyle = 'rgba(255,255,255,0.22)'; c.beginPath(); c.arc(0, -48, 54, 0, Math.PI * 2); c.fill();
        c.font = `900 56px ${{FONT}}`; c.fillStyle = CREAM; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('0' + (i + 1), 0, -46);
        // Washi tape
        c.save(); c.rotate(-rot * 1.4); c.fillStyle = 'rgba(245,215,110,0.78)';
        c.fillRect(-48, -ph / 2 - 14, 96, 26); c.restore();
        // Handwritten caption
        c.font = `700 28px ${{HAND}}`; c.fillStyle = INK;
        c.fillText(cap, 0, ph / 2 - 48, pw - 36);
        c.restore();
      }});
      c.restore();
    }} else if (insert === 'checklist_pad') {{
      const items = (parts.length ? parts : ['Thói quen 1', 'Thói quen 2', 'Thói quen 3']).slice(0, 4);
      const cw = IS_WIDE ? 780 : 800, ch = Math.min(floorY * 0.68, 175 + items.length * 102);
      const cx = W * 0.5, cy = floorY * 0.56;
      const pop = eBack(cl(localT / 0.34));
      c.save(); c.translate(cx, cy); c.scale(pop, pop);
      c.fillStyle = 'rgba(18,12,8,0.34)'; roundRectPath(c, -cw / 2 + 12, -ch / 2 + 14, cw, ch, 22); c.fill();
      c.fillStyle = '#9b6e44'; c.strokeStyle = INK; c.lineWidth = 7;
      roundRectPath(c, -cw / 2, -ch / 2, cw, ch, 22); c.fill(); c.stroke();
      c.fillStyle = '#faf4e6';
      c.fillRect(-cw / 2 + 28, -ch / 2 + 44, cw - 56, ch - 72); c.strokeRect(-cw / 2 + 28, -ch / 2 + 44, cw - 56, ch - 72);
      // Metal clipboard clip
      c.fillStyle = '#7c878c'; roundRectPath(c, -110, -ch / 2 - 22, 220, 62, 12); c.fill(); c.stroke();
      items.forEach((raw, i) => {{
        const rp = eBack(cl((localT - 0.16 - i * 0.28) / 0.28));
        if (rp <= 0.01) return;
        const isBad = /^(x|✗|×|khong|không)\\s+/i.test(raw.trim());
        const txt = raw.replace(/^(x|✗|×|✓)\\s+/i, '').trim();
        const yy = -ch / 2 + 126 + i * 96;
        c.save(); c.translate(-cw / 2 + 86, yy); c.scale(rp, rp);
        c.fillStyle = isBad ? '#fee2e2' : '#dcfce7'; c.strokeStyle = isBad ? '#dc2626' : '#16a34a'; c.lineWidth = 5;
        roundRectPath(c, -28, -28, 56, 56, 10); c.fill(); c.stroke();
        c.font = `900 38px ${{FONT}}`; c.fillStyle = isBad ? '#dc2626' : '#16a34a'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText(isBad ? '✗' : '✓', 0, 2);
        c.restore();
        c.font = `800 ${{IS_WIDE ? 32 : 34}}px ${{FONT}}`; c.fillStyle = isBad ? '#7f1d1d' : INK;
        c.textAlign = 'left'; c.textBaseline = 'middle';
        c.fillText(txt, -cw / 2 + 138, yy + 2, cw - 190);
        c.strokeStyle = 'rgba(120,110,95,0.22)'; c.lineWidth = 2;
        c.beginPath(); c.moveTo(-cw / 2 + 58, yy + 46); c.lineTo(cw / 2 - 58, yy + 46); c.stroke();
      }});
      c.restore();
    }} else {{
      // Standard single or dual hero character staging with framing variety (`bo_cuc`)
      if (sc.char2_id && sc.char2_id !== sc.char_id) {{
        const sDual = IS_WIDE ? 0.78 : 0.88;
        drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.31, floorY + 8, sDual, mouth, localT, 1);
        drawCharacter(c, sc.char2_id, 'binh_thuong', 'mac_dinh', W * 0.70, floorY + 8, sDual, 0, localT, -1);
      }} else {{
        const baseS = IS_WIDE ? 0.88 : 1.02;
        if (framing === 'left_spotlight') {{
          drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.33, floorY + 8, baseS, mouth, localT, 1);
        }} else if (framing === 'right_spotlight') {{
          drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.67, floorY + 8, baseS, mouth, localT, -1);
        }} else if (framing === 'closeup_dramatic') {{
          drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.5, floorY + 62, baseS * 1.24, mouth, localT, 1);
        }} else if (framing === 'bottom_peek') {{
          drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.5, floorY + 125, baseS * 0.94, mouth, localT, 1);
        }} else if (framing === 'tilted_zine') {{
          c.save(); c.translate(W * 0.5, floorY * 0.58); c.rotate(-0.025);
          c.fillStyle = 'rgba(255,250,238,0.88)'; c.strokeStyle = INK; c.lineWidth = 6;
          const zw = IS_WIDE ? 760 : 720, zh = IS_WIDE ? 520 : 660;
          c.fillRect(-zw / 2, -zh / 2, zw, zh); c.strokeRect(-zw / 2, -zh / 2, zw, zh);
          c.fillStyle = 'rgba(245,215,110,0.78)';
          c.fillRect(-zw / 2 - 22, -zh / 2 + 12, 86, 26); c.fillRect(zw / 2 - 64, -zh / 2 + 12, 86, 26);
          c.restore();
          drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.5, floorY + 8, baseS * 0.94, mouth, localT, 1);
        }} else {{
          drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.5, floorY + 8, baseS, mouth, localT, 1);
        }}
      }}
    }}

    // 2.5 Handcrafted corner stickers (`sticker`)
    if (stickerKind !== 'none') {{
      const sPop = eBack(cl((localT - 0.18) / 0.28));
      c.save();
      if (stickerKind === 'tape') {{
        c.translate(W * 0.14, floorY * 0.22); c.rotate(-0.26); c.scale(sPop, sPop);
        c.fillStyle = 'rgba(245,215,110,0.75)'; c.fillRect(-62, -18, 124, 36);
      }} else if (stickerKind === 'starburst') {{
        c.translate(W * 0.86, floorY * 0.26); c.rotate(Math.sin(localT * 3) * 0.08); c.scale(sPop, sPop);
        c.fillStyle = '#facc15'; c.strokeStyle = INK; c.lineWidth = 4;
        c.beginPath();
        for (let i = 0; i < 16; i++) {{
          const r = i % 2 === 0 ? 44 : 22, a = (i / 16) * Math.PI * 2;
          i ? c.lineTo(Math.cos(a) * r, Math.sin(a) * r) : c.moveTo(Math.cos(a) * r, Math.sin(a) * r);
        }}
        c.closePath(); c.fill(); c.stroke();
        c.font = `900 32px ${{FONT}}`; c.fillStyle = '#c83428'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('!', 0, 2);
      }} else if (stickerKind === 'question') {{
        c.translate(W * 0.84, floorY * 0.28 + Math.sin(localT * 4) * 6); c.rotate(0.14); c.scale(sPop, sPop);
        c.font = `900 84px ${{FONT}}`; c.lineWidth = 12; c.strokeStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.strokeText('?', 0, 0); c.fillStyle = '#facc15'; c.fillText('?', 0, 0);
      }} else if (stickerKind === 'spark') {{
        c.translate(W * 0.14, floorY * 0.32); c.scale(sPop, sPop);
        c.strokeStyle = '#facc15'; c.lineWidth = 6; c.lineCap = 'round';
        for (let k = -1; k <= 1; k++) {{
          const a = -Math.PI * 0.5 + k * 0.55;
          c.beginPath(); c.moveTo(Math.cos(a) * 18, Math.sin(a) * 18); c.lineTo(Math.cos(a) * 44, Math.sin(a) * 44); c.stroke();
        }}
      }}
      c.restore();
    }}

    // 3. Comic Speech Bubble if present
    if (sc.bong_bong) {{
      drawSpeechBubble(c, sc.bong_bong, W * 0.5, COUNTER_Y * 0.27, W * 0.80, W * 0.5, COUNTER_Y * 0.39, cl((localT - 0.12) / 0.28));
    }}

    // 4. Torn-Paper Headline Ribbons (`nhan` + stacked `nhan2`)
    const rTop = IS_WIDE ? 96 : 215;
    if (sc.nhan) {{
      drawTornRibbon(c, sc.nhan, W * 0.5, rTop, W * 0.86, sc.mau_nhan || 'do', -1.6, cl((localT - 0.05) / 0.28), hashStr(sc.nhan) + 7);
    }}
    if (sc.nhan2) {{
      const s2 = (sc.mau_nhan === 'den') ? 'do' : (sc.mau_nhan === 'do' ? 'vang' : 'kem');
      drawTornRibbon(c, sc.nhan2, W * 0.5, rTop + (IS_WIDE ? 78 : 96), W * 0.84, s2, 1.3, cl((localT - 0.35) / 0.28), hashStr(sc.nhan2) + 31, IS_WIDE ? 40 : 48);
    }}

    // Restore camera transform before foreground desk & crisp UI overlays
    c.restore();

    // 5. Handcrafted Wooden Counter & Props (adapts to `deskMode`)
    drawCounter(c, counterId, deskMode);

    // 6. Active Subtitle perched cleanly on ledge / floating bar
    const absT = sc.t0 + localT;
    const sub = (sc.subs || []).find(b => absT >= b.t0 && absT < b.t1) || (sc.subs && sc.subs.length && localT >= 0 && absT >= sc.subs[0].t0 && absT <= sc.t1 ? sc.subs[sc.subs.length - 1] : null);
    const subText = sub ? cleanDisp(sub.text) : '';
    if (subText) {{
      const fsz = IS_WIDE ? 38 : 44;
      const lines = wrapLines(c, subText.toUpperCase(), fsz, W * 0.86, 900, FONT).slice(0, 2);
      const baseY = (deskMode === 'full_counter' ? COUNTER_Y_FULL : COUNTER_Y_LOW) + (IS_WIDE ? 52 : 66);
      c.save();
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = `900 ${{fsz}}px ${{FONT}}`;
      c.lineJoin = 'round';
      lines.forEach((ln, i) => {{
        const yy = baseY + i * (fsz * 1.18);
        c.lineWidth = 11;
        c.strokeStyle = 'rgba(18,12,8,0.92)';
        c.strokeText(ln, W * 0.5, yy);
        c.fillStyle = i === 1 && lines.length > 1 ? '#ffe48a' : '#fffdf6';
        c.fillText(ln, W * 0.5, yy);
      }});
      c.restore();
    }}

    // 7. Subtle brand pill (top-left, optional)
    if (BRAND) {{
      c.save();
      c.font = `800 22px ${{FONT}}`;
      const bw = c.measureText(BRAND.toUpperCase()).width + 34;
      c.fillStyle = 'rgba(26,20,16,0.68)';
      roundRectPath(c, 28, 28, bw, 42, 21); c.fill();
      c.fillStyle = '#f5d76e'; c.textAlign = 'left'; c.textBaseline = 'middle';
      c.fillText(BRAND.toUpperCase(), 45, 50);
      c.restore();
    }}

    // 8. Vintage Paper Grain & Color Grade Overlay
    const gr = GRADE_MAP[gradeId] || GRADE_MAP.giay_kraft || {{ tint: 'rgba(182,135,76,0.10)', grain: 0.17, vignette: 0.24 }};
    c.save();
    c.globalCompositeOperation = 'multiply';
    c.globalAlpha = gr.grain;
    const pat = c.createPattern(grainCv, 'repeat');
    c.fillStyle = pat;
    c.fillRect(0, 0, W, H);
    c.restore();

    if (gr.tint) {{
      c.save();
      c.fillStyle = gr.tint;
      c.fillRect(0, 0, W, H);
      c.restore();
    }}
    // Soft editorial vignette
    const vg = c.createRadialGradient(W * 0.5, H * 0.48, Math.min(W, H) * 0.36, W * 0.5, H * 0.5, Math.hypot(W, H) * 0.62);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, `rgba(18,12,6,${{gr.vignette}})`);
    c.fillStyle = vg;
    c.fillRect(0, 0, W, H);
  }}

  // ---------------- Jagged Vertical Paper-Rip Transition ----------------
  function drawPaperRip(out, pCv, nCv, u, seed) {{
    const p = eOut(u);
    out.drawImage(nCv, 0, 0);
    const rng = makeRng(seed);
    const steps = 30;
    const tearX = [];
    for (let i = 0; i <= steps; i++) {{
      tearX.push(W * 0.5 + (rng() - 0.5) * 64);
    }}
    const shift = p * (W * 0.58);
    // Left half tearing left
    out.save();
    out.translate(-shift, -p * 24);
    out.rotate(-p * 0.045);
    out.beginPath();
    out.moveTo(-40, -40);
    for (let i = 0; i <= steps; i++) out.lineTo(tearX[i], (H / steps) * i);
    out.lineTo(-40, H + 40);
    out.closePath();
    out.save(); out.clip(); out.drawImage(pCv, 0, 0); out.restore();
    // White fibrous torn edge
    out.strokeStyle = WHITE_PAPER; out.lineWidth = 22; out.lineJoin = 'round';
    out.beginPath(); tearX.forEach((tx, i) => (i ? out.lineTo(tx, (H / steps) * i) : out.moveTo(tx, 0))); out.stroke();
    out.restore();

    // Right half tearing right
    out.save();
    out.translate(shift, p * 20);
    out.rotate(p * 0.045);
    out.beginPath();
    out.moveTo(W + 40, -40);
    for (let i = 0; i <= steps; i++) out.lineTo(tearX[i], (H / steps) * i);
    out.lineTo(W + 40, H + 40);
    out.closePath();
    out.save(); out.clip(); out.drawImage(pCv, 0, 0); out.restore();
    out.strokeStyle = WHITE_PAPER; out.lineWidth = 22; out.lineJoin = 'round';
    out.beginPath(); tearX.forEach((tx, i) => (i ? out.lineTo(tx, (H / steps) * i) : out.moveTo(tx, 0))); out.stroke();
    out.restore();
  }}

  // ---------------- Main Entry: window.renderAt(t) ----------------
  function renderAt(t) {{
    if (!SCENES.length) {{
      ctx.fillStyle = '#241e18'; ctx.fillRect(0, 0, W, H); return;
    }}
    let idx = SCENES.length - 1;
    while (idx > 0 && SCENES[idx].t0 > t) idx--;
    const sc = SCENES[idx];
    const localT = Math.max(0, t - sc.t0);
    const transDur = 0.42;
    const transType = sc.chuyen || DEFAULT_TRANS;

    if (idx > 0 && localT < transDur && transType !== 'snap_cut') {{
      const prev = SCENES[idx - 1];
      drawSceneContent(prevCtx, idx - 1, Math.max(0, prev.t1 - prev.t0));
      drawSceneContent(currCtx, idx, localT);
      if (transType === 'paper_slide') {{
        const p = eOut(localT / transDur);
        ctx.drawImage(prevCv, -W * p, 0);
        ctx.drawImage(currCv, W * (1 - p), 0);
      }} else if (transType === 'paper_rip_diag') {{
        const p = eOut(localT / transDur);
        ctx.drawImage(currCv, 0, 0);
        const shift = p * Math.hypot(W, H) * 0.55;
        ctx.save(); ctx.translate(-shift * 0.72, -shift * 0.62);
        ctx.beginPath(); ctx.moveTo(-40, -40); ctx.lineTo(W + 40, -40); ctx.lineTo(-40, H + 40); ctx.closePath();
        ctx.save(); ctx.clip(); ctx.drawImage(prevCv, 0, 0); ctx.restore();
        ctx.strokeStyle = WHITE_PAPER; ctx.lineWidth = 24; ctx.beginPath(); ctx.moveTo(W + 20, -20); ctx.lineTo(-20, H + 20); ctx.stroke();
        ctx.restore();
        ctx.save(); ctx.translate(shift * 0.72, shift * 0.62);
        ctx.beginPath(); ctx.moveTo(W + 40, -40); ctx.lineTo(W + 40, H + 40); ctx.lineTo(-40, H + 40); ctx.closePath();
        ctx.save(); ctx.clip(); ctx.drawImage(prevCv, 0, 0); ctx.restore();
        ctx.strokeStyle = WHITE_PAPER; ctx.lineWidth = 24; ctx.beginPath(); ctx.moveTo(W + 20, -20); ctx.lineTo(-20, H + 20); ctx.stroke();
        ctx.restore();
      }} else if (transType === 'page_curl') {{
        const p = eOut(localT / transDur);
        ctx.drawImage(currCv, 0, 0);
        const foldX = W * (1 - p);
        if (foldX > 2) {{
          ctx.save(); ctx.beginPath(); ctx.rect(0, 0, foldX, H); ctx.clip(); ctx.drawImage(prevCv, 0, 0); ctx.restore();
          const cg = ctx.createLinearGradient(foldX - 75, 0, foldX + 42, 0);
          cg.addColorStop(0, 'rgba(20,12,6,0)');
          cg.addColorStop(0.62, 'rgba(246,238,219,0.92)');
          cg.addColorStop(0.70, 'rgba(20,12,6,0.45)');
          cg.addColorStop(1, 'rgba(20,12,6,0)');
          ctx.fillStyle = cg; ctx.fillRect(foldX - 75, 0, 120, H);
        }}
      }} else if (transType === 'paper_drop') {{
        const p = eBack(localT / transDur);
        ctx.drawImage(prevCv, 0, 0);
        ctx.save();
        ctx.translate(W * 0.5, lerp(-H * 0.6, H * 0.5, p));
        ctx.rotate((1 - cl(localT / transDur)) * 0.08);
        ctx.fillStyle = 'rgba(18,12,8,0.34)'; ctx.fillRect(-W / 2 + 18, -H / 2 + 22, W, H);
        ctx.drawImage(currCv, -W / 2, -H / 2);
        ctx.restore();
      }} else if (transType === 'zoom_rip') {{
        const p = eOut(localT / transDur);
        ctx.drawImage(currCv, 0, 0);
        const r = p * Math.hypot(W, H) * 0.68;
        ctx.save();
        ctx.beginPath(); ctx.rect(0, 0, W, H);
        for (let i = 0; i <= 24; i++) {{
          const a = (i / 24) * Math.PI * 2;
          const jag = 1 + ((i % 2 === 0 ? 0.08 : -0.06));
          const px = W * 0.5 + Math.cos(a) * r * jag, py = H * 0.5 + Math.sin(a) * r * jag;
          i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
        }}
        ctx.closePath();
        ctx.clip('evenodd');
        ctx.drawImage(prevCv, 0, 0);
        ctx.restore();
        ctx.save();
        ctx.strokeStyle = WHITE_PAPER; ctx.lineWidth = 22;
        ctx.beginPath();
        for (let i = 0; i <= 24; i++) {{
          const a = (i / 24) * Math.PI * 2;
          const jag = 1 + ((i % 2 === 0 ? 0.08 : -0.06));
          const px = W * 0.5 + Math.cos(a) * r * jag, py = H * 0.5 + Math.sin(a) * r * jag;
          i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
        }}
        ctx.closePath(); ctx.stroke();
        ctx.restore();
      }} else {{
        drawPaperRip(ctx, prevCv, currCv, localT / transDur, 900 + idx * 73);
      }}
      return;
    }}
    drawSceneContent(ctx, idx, localT);
  }}

  window.renderAt = renderAt;
  window.PAPERCUT_META = {{ width: W, height: H, scenes: SCENES.length, duration: DATA.duration || 0 }};
  renderAt(0);
}})();
</script>
</body>
</html>
"""
