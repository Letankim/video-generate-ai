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
    hand_uri = _file_uri(os.path.join(fdir, "PatrickHand-Regular.ttf"))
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
  @font-face {{
    font-family: 'PCHand';
    src: url('{hand_uri}') format('truetype');
    font-weight: 400 700;
    font-style: normal;
  }}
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
  const HAND = "'PCHand', 'PCDisplay', sans-serif";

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
  const DEFAULT_TRANS = DATA.transition || 'paper_rip';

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
      drawSunburst(c, bg.palette, bg.id, t, W * 0.5, COUNTER_Y * 0.58, COUNTER_Y);
      return;
    }}
    const id = bg.id;
    const pal = bg.palette || ['#e6dcc2', '#a5794d', '#4b6a58', '#8e887f'];
    drawInteriorBase(c, pal[0], pal[1], COUNTER_Y, hashStr(id));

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
      }} else if (id === 'nha_sach' || id === 'quay_ngan_hang' || id === 'phong_kham' || id === 'quan_ca_phe') {{
        const shelves = [COUNTER_Y * 0.26, COUNTER_Y * 0.48, COUNTER_Y * 0.70];
        const rng = makeRng(hashStr(id));
        shelves.forEach((sy, si) => {{
          drawWallShelf(c, W * 0.06, sy, W * 0.88, pal[1]);
          let bx = W * 0.09;
          while (bx < W * 0.88) {{
            const bw = id === 'nha_sach' ? 24 + rng() * 26 : 48 + rng() * 34;
            const bh = id === 'nha_sach' ? 88 + rng() * 44 : 64 + rng() * 40;
            const col = [pal[2], pal[3], '#c85a47', '#d8a944', '#4e7f91'][Math.floor(rng() * 5)];
            c.fillStyle = col; c.strokeStyle = INK; c.lineWidth = 3.5;
            if (id === 'quan_ca_phe' && si === 1) {{
              roundRectPath(c, bx, sy - bh * 0.75, bw * 0.78, bh * 0.75, 10);
            }} else {{
              c.rect(bx, sy - bh, bw, bh);
            }}
            c.fill(); c.stroke();
            bx += bw + (id === 'nha_sach' ? 6 : 26);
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
  function drawCounter(c, counterId) {{
    const cf = COUNTER_MAP[counterId] || COUNTER_MAP.quay_xuong_in || {{ wood: '#84552f', woodDark: '#5f3b1f', left: 'boxes', right: 'stool' }};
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
    }} else {{
      // Clean symbolic cutout emblem for remaining icons
      c.fillStyle = '#e6b332';
      c.beginPath(); c.arc(0, 0, 96, 0, Math.PI * 2); c.fill(); c.stroke();
      c.fillStyle = '#f8f3e4';
      c.beginPath(); c.arc(0, 0, 68, 0, Math.PI * 2); c.fill(); c.stroke();
      c.font = `900 34px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
      const labelMap = {{ dong_ho_cat: 'TIME', banh_rang: 'HỆ THỐNG', ten_lua: 'TĂNG TỐC', nao_bo: 'TƯ DUY', loa: 'TIN MỚI', khien: 'BẢO VỆ', chia_khoa: 'CHÌA KHÓA', mui_ten: 'BỨT PHÁ' }};
      c.fillText(labelMap[iconId] || 'Ý TƯỞNG', 0, 2);
    }}
    c.restore();
  }}

  function drawSceneContent(c, sIdx, localT) {{
    const sc = SCENES[sIdx];
    if (!sc) return;
    const dur = Math.max(1.2, sc.t1 - sc.t0);
    const prog = cl(localT / dur);
    const insert = sc.dao_cu || 'none';
    const parts = (sc.noi_dung || '').split(';').map(x => x.trim()).filter(Boolean);
    const gradeId = sc.grade_id || DEFAULT_GRADE;
    const counterId = sc.counter_id || DEFAULT_COUNTER;
    const mouth = envAt(sc.t0 + localT);

    // 1. Backdrop
    drawBackdrop(c, sc.bg_id, gradeId, localT);

    // 2. Special Split Debate Layout
    if (insert === 'split_debate') {{
      const splitX = W * 0.5;
      // Left crimson panel
      const leftChar = (sc.char_id && sc.char_id !== sc.char2_id) ? sc.char_id : 'chu_tho_in';
      const rightChar = (sc.char2_id && sc.char2_id !== leftChar) ? sc.char2_id : (leftChar === 'dev_tre' ? 'chu_tho_in' : 'dev_tre');
      c.save();
      c.beginPath(); c.rect(0, 0, splitX + 12, COUNTER_Y + 4); c.clip();
      drawSunburst(c, ['#be3328', '#8c2018', '#e05a47'], 'do_khung_hoang', localT, splitX * 0.5, COUNTER_Y * 0.55, COUNTER_Y);
      drawCharacter(c, leftChar, 'nghi_ngo', 'mac_dinh', W * 0.25, COUNTER_Y + 6, IS_WIDE ? 0.62 : 0.68, mouth, localT, 1);
      // Floating banknote
      c.save(); c.translate(W * 0.23, COUNTER_Y * 0.52 + Math.sin(localT * 3) * 8); c.rotate(-0.18);
      c.fillStyle = '#85b98b'; c.strokeStyle = INK; c.lineWidth = 4.5;
      c.fillRect(-72, -36, 144, 72); c.strokeRect(-72, -36, 144, 72);
      c.font = `900 32px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('Đ', 0, 2);
      c.restore();
      c.restore();

      // Right forest green panel
      c.save();
      c.beginPath(); c.rect(splitX - 12, 0, W - splitX + 12, COUNTER_Y + 4); c.clip();
      drawSunburst(c, ['#437d53', '#2d5c3b', '#6ea67a'], 'xanh_giai_phap', localT, splitX * 1.5, COUNTER_Y * 0.55, COUNTER_Y);
      drawCharacter(c, rightChar, 'vui', 'mac_dinh', W * 0.75, COUNTER_Y + 6, IS_WIDE ? 0.62 : 0.68, 0, localT, -1);
      // Floating heart
      c.save(); c.translate(W * 0.77, COUNTER_Y * 0.52 + Math.cos(localT * 3) * 8); c.scale(0.95, 0.95);
      c.fillStyle = '#d84638'; c.strokeStyle = INK; c.lineWidth = 5;
      c.beginPath(); c.moveTo(0, 32); c.bezierCurveTo(-56, -6, -54, -54, 0, -24); c.bezierCurveTo(54, -54, 56, -6, 0, 32); c.fill(); c.stroke();
      c.restore();
      c.restore();

      // Jagged white paper tear seam down middle
      const rng = makeRng(hashStr(sc.nhan || 'debate'));
      const tearPts = [];
      const steps = 28;
      for (let i = 0; i <= steps; i++) {{
        tearPts.push([splitX + (rng() - 0.5) * 28, (COUNTER_Y / steps) * i]);
      }}
      c.save();
      c.strokeStyle = WHITE_PAPER; c.lineWidth = 24; c.lineJoin = 'round';
      c.beginPath(); tearPts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.stroke();
      c.strokeStyle = '#c84638'; c.lineWidth = 6;
      c.beginPath(); tearPts.forEach((p, i) => (i ? c.lineTo(p[0] - 8, p[1]) : c.moveTo(p[0] - 8, p[1]))); c.stroke();
      c.restore();

      // Option ribbons
      drawTornRibbon(c, parts[0] || 'LẤY TIỀN?', W * 0.25, COUNTER_Y * 0.38, W * 0.40, 'vang', -4, cl((localT - 0.15) / 0.3), 31, IS_WIDE ? 38 : 42);
      drawTornRibbon(c, parts[1] || 'LÀM GIÚP?', W * 0.75, COUNTER_Y * 0.38, W * 0.40, 'kem', 3.5, cl((localT - 0.4) / 0.3), 39, IS_WIDE ? 38 : 42);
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
      c.fillText((parts[0] || 'BÌNH').toUpperCase(), -cw / 2 + 40, -ch / 2 + ch * 0.15);
      c.font = `900 28px ${{FONT}}`; c.textAlign = 'right';
      c.fillText('NHẬN LÀM APP', cw / 2 - 40, -ch / 2 + ch * 0.15);
      c.textAlign = 'left'; c.fillStyle = INK; c.font = `900 ${{IS_WIDE ? 36 : 44}}px ${{FONT}}`;
      c.fillText((parts[1] || 'LÀM APP CHO TIỆM NHỎ').toUpperCase(), -cw / 2 + 40, -14, cw - 80);
      c.font = `700 24px ${{FONT}}`; c.fillStyle = '#6d655a';
      c.fillText('NHANH, GỌN, CÓ BẢO HÀNH', -cw / 2 + 40, 32);
      // Phone line + Animated Red Pen Circle!
      c.fillStyle = INK; c.font = `900 ${{IS_WIDE ? 46 : 56}}px ${{FONT}}`;
      c.fillText('ĐT:', -cw / 2 + 40, ch / 2 - 84);
      const numStr = parts[2] || '0900 123 45';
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
        // Yellow `?` missing-digit stamp
        if (penP > 0.75) {{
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
      drawCharacter(c, sc.char_id || 'co_ban_nuoc', sc.expr || 'ngac_nhien', 'mac_dinh', W * 0.5, COUNTER_Y + 8, IS_WIDE ? 0.62 : 0.68, mouth, localT, 1);
      drawACUnit(c, W * 0.5 - 240, COUNTER_Y * 0.27, 480, 128);
      c.fillStyle = '#edb83b'; c.strokeStyle = INK; c.lineWidth = 6;
      c.beginPath(); c.arc(W * 0.5 + 240, COUNTER_Y * 0.44, 88, 0, Math.PI * 2); c.fill(); c.stroke();
      c.font = `900 24px ${{FONT}}`; c.fillStyle = INK; c.textAlign = 'center';
      c.fillText((parts[1] || 'MÃ MÁY').toUpperCase(), W * 0.5 + 240, COUNTER_Y * 0.44, 152);
      // Red arrow up
      c.strokeStyle = '#c83e2e'; c.lineWidth = 9;
      c.beginPath(); c.moveTo(W * 0.18, COUNTER_Y * 0.64); c.lineTo(W * 0.18, COUNTER_Y * 0.39); c.stroke();
      c.beginPath(); c.moveTo(W * 0.18 - 18, COUNTER_Y * 0.42); c.lineTo(W * 0.18, COUNTER_Y * 0.38); c.lineTo(W * 0.18 + 18, COUNTER_Y * 0.42); c.stroke();
    }} else {{
      // Standard single or dual hero character staging
      if (sc.char2_id && sc.char2_id !== sc.char_id) {{
        const sDual = IS_WIDE ? 0.78 : 0.88;
        drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.31, COUNTER_Y + 8, sDual, mouth, localT, 1);
        drawCharacter(c, sc.char2_id, 'binh_thuong', 'mac_dinh', W * 0.70, COUNTER_Y + 8, sDual, 0, localT, -1);
      }} else {{
        const scale = IS_WIDE ? 0.88 : 1.02;
        drawCharacter(c, sc.char_id || 'dev_tre', sc.expr || 'binh_thuong', sc.pose || 'mac_dinh', W * 0.5, COUNTER_Y + 8, scale, mouth, localT, 1);
      }}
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

    // 5. Handcrafted Wooden Counter & Props (ALWAYS in foreground!)
    drawCounter(c, counterId);

    // 6. Active Subtitle on top wooden ledge of the counter
    const absT = sc.t0 + localT;
    const sub = (sc.subs || []).find(b => absT >= b.t0 && absT < b.t1) || (sc.subs && sc.subs.length && localT >= 0 && absT >= sc.subs[0].t0 && absT <= sc.t1 ? sc.subs[sc.subs.length - 1] : null);
    if (sub && sub.text) {{
      const fsz = IS_WIDE ? 38 : 44;
      const lines = wrapLines(c, sub.text.toUpperCase(), fsz, W * 0.86, 900, FONT).slice(0, 2);
      const baseY = COUNTER_Y + (IS_WIDE ? 56 : 74);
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
