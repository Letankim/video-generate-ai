# -*- coding: utf-8 -*-
"""Publication-grade Editorial HTML5/SVG/CSS3D Renderer for ShotCraft Motion Studio.

Crafted with agency-grade motion-design principles:
- Dual-layer seamless cross-scene compositor (#scene-prev + #scene-curr) with quintic/quartic easing.
- Time-based (local seconds) critically-damped entrances & masked word-by-word headline reveals.
- Subpixel float interpolation (.toFixed(3)) & GPU-friendly transform/scaleX/translate3d (zero integer stepping).
- 3-layer depth parallax, sweeping diagonal specular sheen on cards, and active beat focus cycling.
- 14 distinct multi-zone archetype renderers driven 100% by scene content (zero hardcoded tech/editor boilerplate).
- High-contrast word-chunked active-word subtitles with smooth chunk fade-in.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS_DIR = os.path.join(HERE, "assets", "fonts")


_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<style>
__FONT_FACE__
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: __W__px; height: __H__px; overflow: hidden;
  font-family: 'SCFont', 'Segoe UI', Arial, sans-serif;
  background: #121210; color: #F4F1EA;
  -webkit-font-smoothing: antialiased;
}
#stage {
  position: relative; width: __W__px; height: __H__px; overflow: hidden;
}
#bg-layer {
  position: absolute; inset: 0; pointer-events: none; z-index: 1;
  will-change: background-position, transform;
}
#grain {
  position: absolute; inset: 0; pointer-events: none; z-index: 4; opacity: 0.045;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E");
}
#timeline-bar {
  position: absolute; top: 0; left: 0; height: 5px; width: 100%; z-index: 70;
  transform-origin: left center; will-change: transform;
}
.reg-tick {
  position: absolute; width: 22px; height: 22px; pointer-events: none; z-index: 30; opacity: 0.34;
}
#masthead {
  position: absolute; top: __TOP_Y__px; left: __PAD_X__px; right: __PAD_X__px; z-index: 40;
  display: flex; flex-direction: column; gap: 14px;
}
.mast-row {
  display: flex; justify-content: space-between; align-items: center;
}
.mast-brand {
  display: inline-flex; align-items: center; gap: 14px;
  font-size: __BRAND_SZ__px; font-weight: 800; letter-spacing: 2.2px; text-transform: uppercase;
}
.mast-counter {
  font-size: __BRAND_SZ__px; font-weight: 700; letter-spacing: 1.5px;
  font-variant-numeric: tabular-nums;
}
.mast-rule {
  width: 100%; height: 1.5px; opacity: 0.72;
}
.scene-layer {
  position: absolute;
  top: __STAGE_TOP__px; bottom: __STAGE_BOT__px;
  left: __PAD_X__px; right: __PAD_X__px;
  display: flex; align-items: center; justify-content: center;
  perspective: 1500px; transform-style: preserve-3d;
  will-change: transform, opacity, clip-path;
}
#scene-prev { z-index: 14; display: none; pointer-events: none; }
#scene-curr { z-index: 16; }
#wipe-edge {
  position: absolute; top: __STAGE_TOP__px; bottom: __STAGE_BOT__px;
  width: 3px; z-index: 18; opacity: 0; pointer-events: none;
  box-shadow: 0 0 18px rgba(255,255,255,0.45);
}
#caption-wrap {
  position: absolute; left: __CAP_X__px; right: __CAP_X__px;
  bottom: __CAP_BOT__px; z-index: 50;
  display: flex; justify-content: center; align-items: flex-end; pointer-events: none;
}
#caption-box {
  max-width: 100%; padding: __CAP_PY__px __CAP_PX__px; border-radius: 16px;
  text-align: center; line-height: 1.32;
  font-size: __CAP_SZ__px; font-weight: 800; letter-spacing: -0.4px;
  will-change: transform, opacity;
}
.cap-speaker {
  display: inline-block; padding: 3px 14px; margin-right: 12px; border-radius: 6px;
  font-size: __CAP_SP_SZ__px; font-weight: 800; letter-spacing: 0.8px; text-transform: uppercase;
  vertical-align: middle; color: #fff;
}
#flash {
  position: absolute; inset: 0; background: #FAF7F0; opacity: 0; pointer-events: none; z-index: 65;
}
.paper-card {
  position: relative; border-radius: 20px; border: 2px solid transparent; overflow: hidden;
}
.card-sheen {
  position: absolute; inset: -25%; pointer-events: none; z-index: 6;
  background: linear-gradient(112deg, transparent 40%, rgba(255,255,255,0.16) 50%, transparent 60%);
  will-change: transform, opacity;
}
.tabular { font-variant-numeric: tabular-nums; }
.word-mask {
  display: inline-block; overflow: hidden; vertical-align: bottom;
  padding-bottom: 0.09em; margin-bottom: -0.09em; margin-right: 0.22em;
}
</style>
</head>
<body>
<div id="stage">
  <div id="bg-layer"></div>
  <div id="grain"></div>
  <div id="timeline-bar"></div>
  <div class="reg-tick" id="rt-tl" style="top:18px;left:18px;border-top:2px solid;border-left:2px solid;"></div>
  <div class="reg-tick" id="rt-tr" style="top:18px;right:18px;border-top:2px solid;border-right:2px solid;"></div>
  <div class="reg-tick" id="rt-bl" style="bottom:18px;left:18px;border-bottom:2px solid;border-left:2px solid;"></div>
  <div class="reg-tick" id="rt-br" style="bottom:18px;right:18px;border-bottom:2px solid;border-right:2px solid;"></div>
  <div id="masthead">
    <div class="mast-row">
      <div class="mast-brand" id="mast-brand">
        <svg id="chisel-logo" width="32" height="32" viewBox="0 0 36 36" fill="none">
          <path id="cl-frame" d="M6 12V6H24M30 24V30H12" stroke="currentColor" stroke-width="3.2" stroke-linecap="square"/>
          <path id="cl-cut" d="M24 6L30 12V19L19 30H12L24 6Z" fill="#C87D20"/>
        </svg>
        <span id="brand-txt"></span>
      </div>
      <div class="mast-counter" id="mast-counter">01 / 06</div>
    </div>
    <div class="mast-rule" id="mast-rule"></div>
  </div>
  <div id="scene-prev" class="scene-layer"></div>
  <div id="scene-curr" class="scene-layer"></div>
  <div id="wipe-edge"></div>
  <div id="caption-wrap"><div id="caption-box"></div></div>
  <div id="flash"></div>
</div>

<script>
const D = __DATA_JSON__;
const V = D.isVert;
const TOTAL_DUR = D.scenes.length ? D.scenes[D.scenes.length - 1].t1 : 1;
const TRANS_DUR = 0.42;

const stripTags = (s) => String(s ?? '').replace(/\[[^\]\n]{1,48}\]/g, ' ').replace(/\s+([,.;:!?…])/g, '$1').replace(/\s+/g, ' ').trim();
const esc = (s) => stripTags(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const c01 = (x) => Math.max(0, Math.min(1, x));
const eOut = (x) => 1 - Math.pow(1 - c01(x), 3);
const eOut5 = (x) => 1 - Math.pow(1 - c01(x), 5);
const eIO = (x) => { const u = c01(x); return u < 0.5 ? 4*u*u*u : 1 - Math.pow(-2*u+2, 3)/2; };
const eIO4 = (x) => { const u = c01(x); return u < 0.5 ? 8*u*u*u*u : 1 - Math.pow(-2*u+2, 4)/2; };
// Critically damped spring — zero jittery overshoot, silky agency settle
const dampedSpring = (sec, w = 7.2) => {
  const t = Math.max(0, sec);
  return 1 - (1 + w * t) * Math.exp(-w * t);
};
// Gentle underdamped spring for small cards/badges
const softSpring = (sec) => {
  const t = Math.max(0, sec);
  return 1 - Math.exp(-7.5 * t) * Math.cos(6.4 * t);
};

const stageEl = document.getElementById('stage');
const bgEl = document.getElementById('bg-layer');
const tlBar = document.getElementById('timeline-bar');
const mastBrand = document.getElementById('mast-brand');
const brandTxt = document.getElementById('brand-txt');
const mastCounter = document.getElementById('mast-counter');
const mastRule = document.getElementById('mast-rule');
const chiselCut = document.getElementById('cl-cut');
const chiselFrame = document.getElementById('cl-frame');
const prevEl = document.getElementById('scene-prev');
const currEl = document.getElementById('scene-curr');
const wipeEdge = document.getElementById('wipe-edge');
const capBox = document.getElementById('caption-box');
const flashEl = document.getElementById('flash');

const BRAND_NAME = stripTags(D.meta.brand || '');
const SHOW_BRAND = Boolean(D.meta.show_brand && BRAND_NAME);
brandTxt.textContent = BRAND_NAME;
mastBrand.style.visibility = SHOW_BRAND ? 'visible' : 'hidden';

function parseHexRgb(hex) {
  const h = String(hex || '#141311').replace('#','').trim();
  if (h.length !== 6) return null;
  const r = parseInt(h.slice(0,2), 16), g = parseInt(h.slice(2,4), 16), b = parseInt(h.slice(4,6), 16);
  if ([r,g,b].some(Number.isNaN)) return null;
  return [r, g, b];
}

function hexA(hex, alpha) {
  const rgb = parseHexRgb(hex);
  if (!rgb) return hex;
  return `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${alpha})`;
}

// Guarantee bright, readable active-word highlight on the dark caption pill for ALL themes
function capAccent(hex) {
  const rgb = parseHexRgb(hex);
  if (!rgb) return '#FBBF24';
  const [r, g, b] = rgb;
  const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
  if (lum >= 0.48) return hex;
  const t = 0.52;
  const nr = Math.round(r + (255 - r) * t);
  const ng = Math.round(g + (255 - g) * t);
  const nb = Math.round(b + (255 - b) * t);
  return `rgb(${nr},${ng},${nb})`;
}

function shadowOf(th) {
  return th.light
    ? '0 24px 60px rgba(20,19,17,0.09), 0 4px 14px rgba(20,19,17,0.05)'
    : '0 28px 72px rgba(0,0,0,0.48), 0 4px 18px rgba(0,0,0,0.28)';
}

function cardSheen(local, th) {
  const p = c01((local - 0.65) / 1.60);
  if (p <= 0 || p >= 1) return '';
  const tx = (-75 + eIO4(p) * 195).toFixed(3);
  const op = (Math.sin(p * Math.PI) * (th.light ? 0.85 : 0.55)).toFixed(3);
  return `<div class="card-sheen" style="transform:translate3d(${tx}%,0,0);opacity:${op};"></div>`;
}

function getChips(sc) {
  if (!Array.isArray(sc.chips)) return [];
  return sc.chips.map(x => String(x || '').trim()).filter(Boolean).slice(0, 4);
}

function shortExcerpt(text, maxLen = 110) {
  const s = String(text || '').replace(/\s+/g, ' ').trim();
  if (s.length <= maxLen) return s;
  const cut = s.slice(0, maxLen).replace(/\s+\S*$/, '');
  return (cut || s.slice(0, maxLen)) + '…';
}

function splitClauses(text, maxN = 4) {
  const s = String(text || '').replace(/\s+/g, ' ').trim();
  if (!s) return [];
  const parts = s.split(/(?:[.!?;]+|\s+[—–-]\s+|,\s+)/).map(p => p.trim()).filter(p => p.length >= 6);
  return parts.slice(0, maxN).map(p => shortExcerpt(p, 56));
}

function parseComparison(metric) {
  const s = String(metric || '').trim();
  if (!s) return null;
  const m = s.match(/^(.+?)\s+(vs\.?|→|->|\/)\s+(.+)$/i);
  if (!m) {
    const m2 = s.match(/^(.+?)\s*(→|->)\s*(.+)$/);
    if (!m2) return null;
    const l2 = m2[1].trim(), r2 = m2[3].trim();
    if (!l2 || !r2 || l2.length > 18 || r2.length > 18) return null;
    return { left: l2, right: r2, sep: '→' };
  }
  const left = m[1].trim(), right = m[3].trim();
  if (!left || !right || left.length > 18 || right.length > 18) return null;
  return { left, right, sep: m[2].replace('.', '').toUpperCase() };
}

function extractNumberSeries(chips) {
  const items = [];
  for (const raw of chips || []) {
    const s = String(raw || '').trim();
    const m = s.match(/([+-]?\d+(?:[.,]\d+)?)\s*(k|tr|m|b|%|đ|d|x|h|p|giờ|phút)?\s*$/i)
      || s.match(/([+-]?\d+(?:[.,]\d+)?)\s*(k|tr|m|b|%|đ|d|x)/i);
    if (!m) continue;
    const rawNum = parseFloat(m[1].replace(',', '.'));
    if (!Number.isFinite(rawNum)) continue;
    const unit = (m[2] || '').toUpperCase();
    let mult = 1;
    if (unit === 'K') mult = 1e3;
    else if (unit === 'TR' || unit === 'M') mult = 1e6;
    else if (unit === 'B') mult = 1e9;
    let label = s.replace(m[0], '').replace(/[:·\-–—]+$/, '').trim();
    if (!label) label = s;
    items.push({ label: shortExcerpt(label, 20), valText: (m[1] + (m[2] || '')).trim(), num: Math.abs(rawNum * mult) });
  }
  return items.length >= 2 ? items : [];
}

function topicIconSvg(text, color, size = 26) {
  const low = String(text || '').toLowerCase();
  const st = `stroke="${color}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"`;
  if (/(giá|tiền|k\b|vnd|chênh|lời|lãi|doanh thu|chi phí|tài chính|đầu tư|lương|vốn)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><path ${st} d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>`;
  }
  if (/(ly|cà phê|cafe|trà|quán|món|ẩm thực|uống|bán hàng|size)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><path ${st} d="M17 8h1a4 4 0 1 1 0 8h-1M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><path ${st} d="M6 2v3M10 2v3M14 2v3"/></svg>`;
  }
  if (/(biểu đồ|tăng|giảm|số liệu|tỉ lệ|%|kpi|thống kê|thị trường)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><path ${st} d="M3 3v18h18"/><path ${st} d="m19 9-5 5-4-4-3 3"/></svg>`;
  }
  if (/(tâm lý|não|bẫy|ảo giác|hiệu ứng|chim mồi|cảm xúc|tư duy|thói quen|quyết định)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><circle ${st} cx="12" cy="12" r="9"/><path ${st} d="M9 10h.01M15 10h.01M8.5 15a4 4 0 0 0 7 0"/></svg>`;
  }
  if (/(thời gian|giờ|phút|ngày|năm|nhanh|chậm|lịch|bước|tiến độ)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><circle ${st} cx="12" cy="12" r="9"/><path ${st} d="M12 7v5l3 2"/></svg>`;
  }
  if (/(mục tiêu|chiến lược|tập trung|chính xác|trọng tâm|điểm nhấn)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><circle ${st} cx="12" cy="12" r="9"/><circle ${st} cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.8" fill="${color}"/></svg>`;
  }
  if (/(cảnh báo|sai lầm|lỗi|rủi ro|cấm|bẫy|đừng|nguy)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><path ${st} d="M12 9v4M12 17h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/></svg>`;
  }
  if (/(nói|hội thoại|bình luận|chia sẻ|góp ý|câu chuyện|khách)/.test(low)) {
    return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><path ${st} d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2Z"/></svg>`;
  }
  return `<svg width="${size}" height="${size}" viewBox="0 0 24 24"><path ${st} d="m12 3 2.4 5.6L20 11l-5.6 2.4L12 19l-2.4-5.6L4 11l5.6-2.4Z"/></svg>`;
}

// Time-based masked word-by-word headline reveal (silky slide out of clip mask)
function splitHeadline(raw, accentColor, local) {
  const words = String(raw || '').trim().split(/\s+/).filter(Boolean);
  if (!words.length) return '';
  const accentFrom = Math.max(1, words.length - (words.length >= 5 ? 2 : 1));
  return words.map((w, i) => {
    const start = 0.04 + i * 0.055;
    const wu = eOut5((local - start) / 0.54);
    const ty = ((1 - wu) * 115).toFixed(3);
    const op = c01(wu * 2.1).toFixed(3);
    const isAcc = i >= accentFrom;
    const innerStyle = `display:inline-block;transform:translate3d(0,${ty}%,0);opacity:${op};` +
      (isAcc ? `color:${accentColor};font-style:italic;` : '');
    return `<span class="word-mask"><span style="${innerStyle}">${esc(w)}</span></span>`;
  }).join('');
}

function rollMetric(raw, p) {
  const s = String(raw || '').trim();
  if (!s) return '';
  if (parseComparison(s)) return esc(s);
  const m = s.match(/^([^0-9]*)([0-9]+(?:\.[0-9]+)?)(.*)$/);
  if (!m) return esc(s);
  const pre = m[1], numStr = m[2], suf = m[3];
  const val = parseFloat(numStr);
  const hasDec = numStr.includes('.');
  const cur = val * eOut5(p);
  const formatted = hasDec ? cur.toFixed(1) : String(Math.round(cur));
  return esc(pre) + formatted + esc(suf);
}

function applyBackground(th, bgId, t, u) {
  stageEl.style.background = `linear-gradient(162deg, ${th.bg} 0%, ${th.bg2} 100%)`;
  bgEl.style.opacity = th.light ? '0.52' : '0.42';
  bgEl.style.backgroundSize = '100% 100%';
  bgEl.style.backgroundPosition = '0px 0px';

  if (bgId === 'aurora_mesh') {
    const ax = (18 + Math.sin(t * 0.55) * 16).toFixed(2);
    const ay = (24 + Math.cos(t * 0.45) * 12).toFixed(2);
    bgEl.style.opacity = th.light ? '0.32' : '0.38';
    bgEl.style.backgroundImage =
      `radial-gradient(640px 460px at ${ax}% ${ay}%, ${hexA(th.accent, 0.34)}, transparent 70%),` +
      `radial-gradient(560px 440px at ${(100 - parseFloat(ax)).toFixed(2)}% ${(100 - parseFloat(ay)).toFixed(2)}%, ${hexA(th.accent2, 0.24)}, transparent 70%)`;
  } else if (bgId === 'dot_matrix') {
    bgEl.style.opacity = th.light ? '0.38' : '0.28';
    bgEl.style.backgroundImage = `radial-gradient(${hexA(th.fg, 0.16)} 2px, transparent 2px)`;
    bgEl.style.backgroundSize = '38px 38px';
    bgEl.style.backgroundPosition = `${(t * 10).toFixed(2)}px ${(t * 8).toFixed(2)}px`;
  } else if (bgId === 'diagonal_stripes') {
    bgEl.style.opacity = th.light ? '0.24' : '0.20';
    bgEl.style.backgroundImage = `repeating-linear-gradient(-45deg, ${hexA(th.border, 0.65)} 0px, ${hexA(th.border, 0.65)} 1.5px, transparent 1.5px, transparent 40px)`;
    bgEl.style.backgroundPosition = `${(t * 12).toFixed(2)}px 0px`;
  } else if (bgId === 'radial_spotlight') {
    bgEl.style.opacity = '0.62';
    bgEl.style.backgroundImage = `radial-gradient(ellipse at ${(50 + Math.sin(t * 0.6) * 5).toFixed(2)}% 38%, ${hexA(th.accent, th.light ? 0.14 : 0.20)} 0%, transparent 62%)`;
  } else if (bgId === 'floating_orbs') {
    const ox = (16 + eIO4(u) * 68).toFixed(2);
    bgEl.style.opacity = th.light ? '0.26' : '0.32';
    bgEl.style.backgroundImage =
      `radial-gradient(320px 320px at ${ox}% 26%, ${hexA(th.accent, 0.30)}, transparent 72%),` +
      `radial-gradient(280px 280px at ${(100 - parseFloat(ox)).toFixed(2)}% 72%, ${hexA(th.accent2, 0.22)}, transparent 72%)`;
  } else if (bgId === 'blueprint_cad') {
    bgEl.style.opacity = th.light ? '0.32' : '0.26';
    bgEl.style.backgroundImage =
      `linear-gradient(to right, ${hexA(th.accent, 0.20)} 1px, transparent 1px),` +
      `linear-gradient(to bottom, ${hexA(th.accent, 0.20)} 1px, transparent 1px)`;
    bgEl.style.backgroundSize = '56px 56px';
    bgEl.style.backgroundPosition = `${(t * 8).toFixed(2)}px ${(t * 6).toFixed(2)}px`;
  } else if (bgId === 'halftone_riso') {
    bgEl.style.opacity = th.light ? '0.28' : '0.22';
    bgEl.style.backgroundImage = `radial-gradient(${hexA(th.accent, 0.24)} 2.8px, transparent 2.8px)`;
    bgEl.style.backgroundSize = '24px 24px';
    bgEl.style.backgroundPosition = `${(t * 6).toFixed(2)}px ${(t * 4).toFixed(2)}px`;
  } else if (bgId === 'cinema_vignette') {
    bgEl.style.opacity = '0.78';
    bgEl.style.backgroundImage = `radial-gradient(circle at 50% 48%, transparent 48%, rgba(0,0,0,${th.light ? '0.14' : '0.52'}) 100%)`;
  } else if (bgId === 'clean_studio') {
    bgEl.style.opacity = '0';
  } else {
    bgEl.style.opacity = th.light ? '0.36' : '0.24';
    bgEl.style.backgroundImage =
      `linear-gradient(to right, ${hexA(th.fg, 0.08)} 1px, transparent 1px),` +
      `linear-gradient(to bottom, ${hexA(th.fg, 0.08)} 1px, transparent 1px)`;
    bgEl.style.backgroundSize = '72px 72px';
    bgEl.style.backgroundPosition = `${(t * 14).toFixed(2)}px ${(t * 8).toFixed(2)}px`;
  }
}

function renderArch(sc, si, totalScenes, th, local, u, pulse, t) {
  const chips = getChips(sc);
  const sh = shadowOf(th);
  const arch = sc.archetype || 'opening_hero';
  const badgeText = String(sc.badge || '').trim();
  const metricText = String(sc.metric || '').trim();
  const topicCtx = `${badgeText} ${sc.headline || ''} ${chips.join(' ')} ${sc.clean_say || ''}`;

  // Gentle 3-layer parallax & continuous card micro-dolly
  const driftY = (Math.sin(u * Math.PI) * -5.0 - u * 4.0);
  const headTx = `translate3d(0,${(driftY * 0.55).toFixed(3)}px,0)`;
  const cardDolly = (1.0 + eOut(u) * 0.022).toFixed(4);
  const cardEnterY = ((1 - dampedSpring(local - 0.10, 6.8)) * 34).toFixed(3);
  const cardOp = c01((local - 0.05) / 0.36).toFixed(3);

  const eyeEnter = eOut5(local / 0.42);
  const eyebrow = badgeText ? `
    <div style="display:inline-flex;align-items:center;gap:12px;font-size:${V?23:19}px;font-weight:800;letter-spacing:2.2px;color:${th.accent};text-transform:uppercase;
      transform:translate3d(${((1-eyeEnter)*-18).toFixed(3)}px,0,0);opacity:${eyeEnter.toFixed(3)};">
      <span style="display:inline-block;width:28px;height:3.5px;background:${th.accent};transform-origin:left;transform:scaleX(${eyeEnter.toFixed(3)});"></span>
      <span>${esc(badgeText)}</span>
    </div>` : '';

  const chipStrip = (items, align = 'flex-start') => {
    const list = (items || []).filter(Boolean);
    if (!list.length) return '';
    return `
      <div style="display:flex;flex-wrap:wrap;justify-content:${align};gap:12px;">
        ${list.map((c, idx) => {
          const cu = eOut5((local - 0.34 - idx * 0.085) / 0.48);
          return `<div style="display:inline-flex;align-items:center;gap:9px;padding:${V?'11px 22px':'9px 18px'};border-radius:8px;
            background:${idx===0 ? th.accent : th.surface};color:${idx===0 ? '#fff' : th.fg};
            border:1.5px solid ${idx===0 ? th.accent : th.border};font-size:${V?24:20}px;font-weight:700;
            transform:translate3d(0,${((1-cu)*22).toFixed(3)}px,0);opacity:${c01(cu*1.4).toFixed(3)};">
            <span style="font-size:${V?18:15}px;opacity:0.75;">0${idx+1}</span><span>${esc(c)}</span>
          </div>`;
        }).join('')}
      </div>`;
  };

  const sceneDots = () => `
    <div style="display:flex;gap:8px;align-items:center;">
      ${Array.from({length: Math.max(1, totalScenes)}, (_, idx) => {
        const active = idx <= si;
        const isCur = idx === si;
        return `<div style="flex:${isCur ? 1.8 : 1};height:10px;border-radius:99px;background:${isCur ? th.accent : (active ? th.accent2 : th.border)};opacity:${active?'0.92':'0.42'};"></div>`;
      }).join('')}
    </div>`;

  // 1. OPENING HERO — Editorial Magazine Cover + Content Spotlight Card
  if (arch === 'opening_hero') {
    const ruleScale = eOut5((local - 0.14) / 0.62);
    const hasMetric = Boolean(metricText);
    const hasChips = chips.length > 0;
    const excerpt = shortExcerpt(sc.clean_say, 118);
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?34:24}px;">
        <div style="display:flex;flex-direction:column;gap:${V?26:18}px;transform:${headTx};">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:16px;">
            ${eyebrow || '<span></span>'}
            ${hasMetric ? `<div class="tabular" style="font-size:${V?30:26}px;font-weight:900;color:${th.fg};border-bottom:3.5px solid ${th.accent};padding-bottom:4px;white-space:nowrap;opacity:${c01(local/0.45).toFixed(3)};">${rollMetric(metricText, local/0.95)}</div>` : ''}
          </div>
          <div style="font-size:${V?78:74}px;font-weight:900;line-height:1.08;letter-spacing:-2px;color:${th.fg};">
            ${splitHeadline(sc.headline, th.accent, local)}
          </div>
          <div style="width:100%;height:5px;transform-origin:left center;transform:scaleX(${ruleScale.toFixed(4)});background:linear-gradient(90deg,${th.accent},${hexA(th.accent,0.18)});"></div>
        </div>
        <div class="paper-card" style="width:100%;padding:${V?34:28}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
          display:flex;flex-direction:column;gap:${V?24:18}px;opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
          ${cardSheen(local, th)}
          <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid ${th.border};padding-bottom:14px;">
            <span style="display:inline-flex;align-items:center;gap:10px;font-size:${V?22:18}px;font-weight:800;letter-spacing:1.2px;color:${th.muted};text-transform:uppercase;">
              ${topicIconSvg(topicCtx, th.accent, V?26:22)}
              <span>${esc(badgeText || 'TỔNG QUAN')}</span>
            </span>
            <span class="tabular" style="font-size:${V?21:17}px;font-weight:800;color:${th.accent};">${String(si+1).padStart(2,'0')} / ${String(totalScenes).padStart(2,'0')}</span>
          </div>
          ${hasMetric ? `
            <div style="display:grid;grid-template-columns:${hasChips ? '1.15fr 1fr' : '1fr'};gap:18px;align-items:stretch;">
              <div style="border-radius:14px;padding:26px;background:${th.bg};border:1.5px solid ${th.border};display:flex;flex-direction:column;justify-content:space-between;min-height:${V?220:160}px;">
                <div style="font-size:${V?20:17}px;font-weight:700;color:${th.muted};letter-spacing:1px;text-transform:uppercase;">${esc(badgeText || 'ĐIỂM NHẤN')}</div>
                <div class="tabular" style="font-size:${V?64:54}px;font-weight:900;color:${th.accent};line-height:1.08;">${rollMetric(metricText, (local - 0.18)/0.85)}</div>
                <div style="height:8px;border-radius:99px;background:${th.border};overflow:hidden;">
                  <div style="height:100%;width:100%;transform-origin:left center;transform:scaleX(${(eOut5((local-0.25)/0.95)*0.88).toFixed(4)});background:${th.accent};"></div>
                </div>
              </div>
              ${hasChips ? `<div style="display:flex;flex-direction:column;gap:12px;">
                ${chips.slice(0,3).map((c, idx) => {
                  const cu = eOut5((local - 0.28 - idx*0.10)/0.50);
                  return `<div style="flex:1;border-radius:12px;padding:14px 18px;background:${th.bg};border:1.5px solid ${idx===0?th.accent:th.border};
                    display:flex;align-items:center;gap:12px;opacity:${c01(cu*1.5).toFixed(3)};transform:translate3d(${((1-cu)*22).toFixed(3)}px,0,0);">
                    <span style="width:10px;height:10px;border-radius:2px;background:${idx===0?th.accent:th.accent2};flex-shrink:0;"></span>
                    <span style="font-size:${V?23:19}px;font-weight:700;color:${th.fg};">${esc(c)}</span>
                  </div>`;
                }).join('')}
              </div>` : ''}
            </div>
          ` : hasChips ? `
            <div style="display:flex;flex-direction:column;gap:12px;">
              ${chips.slice(0,3).map((c, idx) => {
                const cu = eOut5((local - 0.26 - idx*0.10)/0.50);
                return `<div style="border-radius:12px;padding:18px 22px;background:${th.bg};border:1.5px solid ${idx===0?th.accent:th.border};
                  display:flex;align-items:center;gap:14px;opacity:${c01(cu*1.5).toFixed(3)};transform:translate3d(${((1-cu)*24).toFixed(3)}px,0,0);">
                  <span class="tabular" style="font-size:${V?24:20}px;font-weight:900;color:${th.accent};">0${idx+1}</span>
                  <span style="font-size:${V?28:22}px;font-weight:800;color:${th.fg};">${esc(c)}</span>
                </div>`;
              }).join('')}
            </div>
          ` : `
            <div style="padding:18px 22px;border-left:4px solid ${th.accent};background:${th.bg};border-radius:0 12px 12px 0;
              font-size:${V?29:24}px;font-weight:600;line-height:1.45;color:${th.fg};">
              ${esc(excerpt)}
            </div>
          `}
          ${sceneDots()}
        </div>
      </div>`;
  }

  // 2. CAMERA 3D STAGE — 2.5D Smooth Tilting Content Card + Gliding Vector Cursor
  if (arch === 'camera_3d_stage') {
    const smoothU = eIO4(u);
    const rotY = (-6.5 + smoothU * 11.0).toFixed(3);
    const rotX = (5.5 - smoothU * 4.5).toFixed(3);
    const cmp = parseComparison(metricText);
    const rows = chips.length ? chips.slice(0, 4) : splitClauses(sc.clean_say, 3);
    const rCount = Math.max(1, rows.length);
    const activeRow = rows.length ? Math.min(rows.length - 1, Math.floor(eIO(c01((u - 0.12) / 0.72)) * rCount)) : 0;
    const rowStepPct = cmp ? 13.5 : 14.5;
    const targetCurY = (cmp ? 49 : 36) + activeRow * rowStepPct;
    const prevCurY = (cmp ? 49 : 36);
    const glideP = eIO4(c01((u - 0.10) / 0.68));
    const curX = (28 + Math.sin(glideP * Math.PI) * 34 + glideP * 14).toFixed(3);
    const curY = (prevCurY + (targetCurY - prevCurY) * glideP).toFixed(3);
    const localBeat = (u * rCount) % 1;
    const clickP = c01((localBeat - 0.58) / 0.28);
    const curScale = (clickP > 0 && clickP < 0.35) ? '0.86' : '1.0';
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;flex-direction:column;gap:14px;transform:${headTx};">
          ${eyebrow}
          <div style="font-size:${V?62:56}px;font-weight:900;line-height:1.1;letter-spacing:-1.4px;color:${th.fg};">
            ${splitHeadline(sc.headline, th.accent, local)}
          </div>
        </div>
        <div style="opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) rotateY(${rotY}deg) rotateX(${rotX}deg) scale(${cardDolly});transform-style:preserve-3d;">
          <div class="paper-card" style="background:${th.surface};border-color:${th.border};box-shadow:${sh};padding:${V?30:24}px;">
            ${cardSheen(local, th)}
            <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:14px;margin-bottom:20px;border-bottom:1.5px solid ${th.border};">
              <div style="display:flex;align-items:center;gap:10px;">
                ${topicIconSvg(topicCtx, th.accent, V?26:22)}
                <span style="font-size:${V?22:18}px;font-weight:800;color:${th.fg};letter-spacing:1px;text-transform:uppercase;">${esc(badgeText || 'PHÂN TÍCH')}</span>
              </div>
              ${metricText ? `<span class="tabular" style="font-size:${V?24:19}px;font-weight:900;color:${th.accent};">${esc(metricText)}</span>` : ''}
            </div>
            ${cmp ? `
              <div style="display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:center;margin-bottom:20px;">
                <div style="padding:${V?'20px 18px':'14px 16px'};border-radius:14px;background:${th.bg};border:1.5px solid ${th.border};text-align:center;">
                  <div style="font-size:${V?17:14}px;font-weight:700;color:${th.muted};letter-spacing:1px;">MỐC A</div>
                  <div class="tabular" style="font-size:${V?42:34}px;font-weight:900;color:${th.fg};margin-top:4px;">${esc(cmp.left)}</div>
                </div>
                <div style="font-size:${V?22:18}px;font-weight:900;color:${th.muted};padding:0 4px;">${esc(cmp.sep)}</div>
                <div style="padding:${V?'20px 18px':'14px 16px'};border-radius:14px;background:${hexA(th.accent,0.14)};border:2px solid ${th.accent};text-align:center;
                  transform:scale(${(1 + Math.sin(u * Math.PI) * 0.025).toFixed(4)});">
                  <div style="font-size:${V?17:14}px;font-weight:800;color:${th.accent};letter-spacing:1px;">MỐC B</div>
                  <div class="tabular" style="font-size:${V?42:34}px;font-weight:900;color:${th.accent};margin-top:4px;">${esc(cmp.right)}</div>
                </div>
              </div>
            ` : (metricText ? `
              <div style="margin-bottom:20px;padding:${V?'18px 22px':'14px 18px'};border-radius:14px;background:${hexA(th.accent,0.12)};border:1.5px solid ${th.accent};display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:${V?21:18}px;font-weight:800;color:${th.muted};text-transform:uppercase;">${esc(badgeText || 'TRỌNG TÂM')}</span>
                <span class="tabular" style="font-size:${V?44:36}px;font-weight:900;color:${th.accent};">${rollMetric(metricText, local/0.9)}</span>
              </div>
            ` : '')}
            ${rows.length ? `
              <div style="display:flex;flex-direction:column;gap:12px;">
                ${rows.map((rTxt, idx) => {
                  const isAct = idx === activeRow;
                  const ru = eOut5((local - 0.18 - idx * 0.09) / 0.50);
                  const barSc = (eOut5((local - 0.24 - idx * 0.09) / 0.72) * (isAct ? 1.0 : 0.62)).toFixed(4);
                  return `<div style="padding:${V?'18px 22px':'14px 18px'};border-radius:12px;background:${isAct?hexA(th.accent,0.13):th.bg};
                    border:1.5px solid ${isAct?th.accent:th.border};display:flex;justify-content:space-between;align-items:center;gap:16px;
                    opacity:${c01(ru*1.5).toFixed(3)};transform:translate3d(${((1-ru)*20).toFixed(3)}px,0,0) scale(${isAct?'1.012':'1.000'});">
                    <div style="display:flex;align-items:center;gap:14px;min-width:0;">
                      <span class="tabular" style="font-size:${V?22:18}px;font-weight:900;color:${isAct?th.accent:th.muted};flex-shrink:0;">0${idx+1}</span>
                      <span style="font-size:${V?26:21}px;font-weight:800;color:${th.fg};line-height:1.25;">${esc(rTxt)}</span>
                    </div>
                    <span style="width:${V?84:76}px;height:8px;border-radius:99px;background:${th.border};overflow:hidden;flex-shrink:0;">
                      <span style="display:block;width:100%;height:100%;transform-origin:left center;transform:scaleX(${barSc});background:${isAct?th.accent:th.accent2};"></span>
                    </span>
                  </div>`;
                }).join('')}
              </div>
            ` : `
              <div style="padding:20px 22px;border-left:4px solid ${th.accent};background:${th.bg};border-radius:0 12px 12px 0;
                font-size:${V?28:23}px;font-weight:600;line-height:1.45;color:${th.fg};">
                ${esc(shortExcerpt(sc.clean_say, 130))}
              </div>
            `}
            <div style="position:absolute;left:${curX}%;top:${Math.min(84, Math.max(24, parseFloat(curY))).toFixed(3)}%;pointer-events:none;z-index:8;transform:scale(${curScale});transform-origin:3px 2px;">
              ${clickP > 0 ? `<div style="position:absolute;left:-26px;top:-26px;width:54px;height:54px;border-radius:999px;border:3px solid ${th.accent};transform:scale(${(0.3+clickP*1.45).toFixed(3)});opacity:${(1-clickP).toFixed(3)};"></div>` : ''}
              <svg width="36" height="42" viewBox="0 0 28 34" fill="none" style="filter:drop-shadow(0 6px 12px rgba(0,0,0,0.34));">
                <path d="M3 2L24 17L14 19L10 31L3 2Z" fill="${th.fg}" stroke="${th.surface}" stroke-width="2.2"/>
              </svg>
            </div>
          </div>
        </div>
      </div>`;
  }

  // 3. UI CARD DECK — Time-Based Deck-Deal Cards + Active Focus Progression
  if (arch === 'ui_card_deck') {
    const cards = chips.length ? chips : splitClauses(sc.clean_say, 3);
    const activeIdx = cards.length ? Math.min(cards.length - 1, Math.floor(c01((u - 0.14) / 0.72) * cards.length)) : 0;
    const listHtml = cards.map((c, idx) => {
      const du = softSpring(local - 0.14 - idx * 0.10);
      const tx = ((idx % 2 === 0 ? -1 : 1) * (1 - du) * 78).toFixed(3);
      const ty = ((1 - du) * 42).toFixed(3);
      const rot = ((idx % 2 === 0 ? -1.8 : 1.8) * (1 - du)).toFixed(3);
      const isAct = idx === activeIdx;
      const barSc = (eOut5((local - 0.25 - idx * 0.10) / 0.78) * (0.94 - idx * 0.08)).toFixed(4);
      return `
        <div class="paper-card" style="background:${th.surface};border-color:${isAct?th.accent:th.border};box-shadow:${sh};
          padding:${V?'28px 30px':'22px 26px'};display:flex;align-items:center;gap:22px;
          transform:translate3d(${tx}px,${ty}px,0) rotate(${rot}deg) scale(${isAct?'1.015':'1.000'});
          opacity:${c01(du*1.8).toFixed(3)};">
          ${idx === 0 ? cardSheen(local, th) : ''}
          <div class="tabular" style="width:${V?68:58}px;height:${V?68:58}px;border-radius:14px;flex-shrink:0;
            background:${isAct?th.accent:hexA(th.accent2,0.16)};color:${isAct?'#fff':th.accent2};
            display:flex;align-items:center;justify-content:center;font-size:${V?30:24}px;font-weight:900;">0${idx+1}</div>
          <div style="flex:1;">
            <div style="font-size:${V?32:26}px;font-weight:800;color:${th.fg};line-height:1.25;">${esc(c)}</div>
            <div style="margin-top:10px;height:6px;width:100%;border-radius:99px;background:${th.border};overflow:hidden;">
              <div style="width:100%;height:100%;transform-origin:left center;transform:scaleX(${barSc});background:${isAct?th.accent:th.accent2};"></div>
            </div>
          </div>
          <div style="font-size:${V?24:20}px;font-weight:800;color:${isAct?th.accent:th.muted};">→</div>
        </div>`;
    }).join('');
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;transform:${headTx};">
          <div style="display:flex;flex-direction:column;gap:14px;flex:1;">
            ${eyebrow}
            <div style="font-size:${V?60:54}px;font-weight:900;line-height:1.1;letter-spacing:-1.4px;color:${th.fg};">
              ${splitHeadline(sc.headline, th.accent, local)}
            </div>
          </div>
          ${metricText ? `<div class="tabular" style="font-size:${V?48:42}px;font-weight:900;color:${th.accent};white-space:nowrap;">${rollMetric(metricText, local/0.9)}</div>` : ''}
        </div>
        <div style="display:flex;flex-direction:column;gap:${V?18:14}px;">${listHtml}</div>
      </div>`;
  }

  // 4. DATA METRICS — Staggered eOut5 Labeled Bar+Trend Chart OR Smooth Area Curve
  if (arch === 'data_metrics') {
    const series = extractNumberSeries(chips);
    const cw = 820, ch = V ? 390 : 300;
    const drawP = eOut5((local - 0.16) / 1.15);
    let chartSvg = '';
    if (series.length >= 2) {
      const maxVal = Math.max(1e-6, ...series.map(s => s.num));
      const padX = 54, usableW = cw - padX * 2;
      const slotW = usableW / series.length;
      const barW = Math.min(130, slotW * 0.56);
      const baseY = ch - 56;
      const maxBarH = ch - 118;
      const peaks = series.map((s, idx) => {
        const cx = padX + slotW * idx + slotW / 2;
        const barEase = eOut5((local - 0.18 - idx * 0.12) / 0.72);
        const h = Math.max(6, (s.num / maxVal) * maxBarH * barEase);
        return { cx, y: baseY - h, h, ...s, isMax: s.num === maxVal, op: c01(barEase * 2.2) };
      });
      const trendD = peaks.map((p, i) => (i === 0 ? 'M' : 'L') + p.cx.toFixed(3) + ' ' + p.y.toFixed(3)).join(' ');
      const peakGlow = (1 + Math.sin(t * 3.0) * 0.04).toFixed(3);
      chartSvg = `
        <svg viewBox="0 0 ${cw} ${ch}" width="100%" style="display:block;overflow:visible;">
          ${[0.25,0.5,0.75,1].map(r=>`<line x1="28" y1="${(baseY-r*maxBarH).toFixed(2)}" x2="${cw-28}" y2="${(baseY-r*maxBarH).toFixed(2)}" stroke="${th.border}" stroke-dasharray="6 8" stroke-width="1.5"/>`).join('')}
          <path d="${trendD}" fill="none" stroke="${th.fg}" stroke-width="3" stroke-dasharray="8 8" opacity="${(drawP*0.32).toFixed(3)}"/>
          ${peaks.map((p) => `
            <rect x="${(p.cx - barW/2).toFixed(3)}" y="${p.y.toFixed(3)}" width="${barW.toFixed(3)}" height="${p.h.toFixed(3)}" rx="12"
              fill="${p.isMax ? th.accent : hexA(th.accent2, 0.74)}" opacity="${(p.isMax ? 0.96 : 0.88).toFixed(3)}"/>
            <text x="${p.cx.toFixed(3)}" y="${(p.y - 16).toFixed(3)}" text-anchor="middle" fill="${p.isMax ? th.accent : th.fg}"
              font-size="${p.isMax ? (28 * parseFloat(peakGlow)).toFixed(2) : '27'}" font-weight="900" opacity="${p.op.toFixed(3)}">${esc(p.valText)}</text>
            <text x="${p.cx.toFixed(3)}" y="${ch - 18}" text-anchor="middle" fill="${th.muted}" font-size="22" font-weight="800">${esc(p.label)}</text>
          `).join('')}
          <line x1="28" y1="${baseY}" x2="${cw-28}" y2="${baseY}" stroke="${th.border}" stroke-width="2.5"/>
        </svg>`;
    } else {
      const pts = [[0,0.82],[0.2,0.70],[0.4,0.54],[0.6,0.40],[0.8,0.25],[1.0,0.12]];
      const toXY = ([px,py]) => [36 + px*(cw-72), 26 + py*(ch-72)];
      const coords = pts.map(toXY);
      const lineD = coords.map((c,i) => (i===0?'M':'L') + c[0].toFixed(3) + ' ' + c[1].toFixed(3)).join(' ');
      const areaD = lineD + ` L${coords[coords.length-1][0].toFixed(3)} ${ch-44} L${coords[0][0].toFixed(3)} ${ch-44} Z`;
      const segLen = 1250;
      const dashOff = (segLen * (1 - drawP)).toFixed(3);
      const focusF = drawP * (coords.length - 1);
      const f0 = Math.floor(focusF), f1 = Math.min(coords.length - 1, f0 + 1);
      const ff = focusF - f0;
      const fx = (coords[f0][0] + (coords[f1][0] - coords[f0][0]) * ff).toFixed(3);
      const fy = (coords[f0][1] + (coords[f1][1] - coords[f0][1]) * ff).toFixed(3);
      const labels = chips.length ? chips.slice(0, coords.length) : [];
      chartSvg = `
        <svg viewBox="0 0 ${cw} ${ch}" width="100%" style="display:block;overflow:visible;">
          <defs>
            <linearGradient id="ag" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="${th.accent}" stop-opacity="0.34"/>
              <stop offset="100%" stop-color="${th.accent}" stop-opacity="0.02"/>
            </linearGradient>
          </defs>
          ${[0.2,0.4,0.6,0.8].map(r=>`<line x1="36" y1="${(26+r*(ch-72)).toFixed(2)}" x2="${cw-36}" y2="${(26+r*(ch-72)).toFixed(2)}" stroke="${th.border}" stroke-dasharray="6 8" stroke-width="1.5"/>`).join('')}
          <path d="${areaD}" fill="url(#ag)" opacity="${drawP.toFixed(3)}"/>
          <path d="${lineD}" fill="none" stroke="${th.accent}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"
            stroke-dasharray="${segLen}" stroke-dashoffset="${dashOff}"/>
          <line x1="${fx}" y1="${fy}" x2="${fx}" y2="${ch-44}" stroke="${th.accent2}" stroke-dasharray="5 5" stroke-width="2"/>
          <circle cx="${fx}" cy="${fy}" r="12" fill="${th.surface}" stroke="${th.accent}" stroke-width="5"/>
          ${labels.map((lb,i)=>{
            const xi = labels.length === 1 ? cw/2 : 36 + (i/(labels.length-1))*(cw-72);
            return `<text x="${xi.toFixed(2)}" y="${ch-12}" text-anchor="middle" fill="${th.muted}" font-size="20" font-weight="700">${esc(shortExcerpt(lb,16))}</text>`;
          }).join('')}
        </svg>`;
    }
    return `
      <div class="paper-card" style="width:100%;padding:${V?44:38}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
        display:flex;flex-direction:column;gap:${V?26:20}px;opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
        ${cardSheen(local, th)}
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;">
          <div style="display:flex;flex-direction:column;gap:10px;flex:1;">
            ${eyebrow}
            <div style="font-size:${V?54:48}px;font-weight:900;line-height:1.12;letter-spacing:-1.2px;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
          </div>
          ${metricText ? `<div style="text-align:right;flex-shrink:0;">
            <div class="tabular" style="font-size:${V?60:52}px;font-weight:900;color:${th.accent};line-height:1;">${rollMetric(metricText, local/0.95)}</div>
            <div style="font-size:${V?19:16}px;font-weight:800;color:${th.accent2};margin-top:6px;text-transform:uppercase;">${esc(badgeText || 'SỐ LIỆU')}</div>
          </div>` : ''}
        </div>
        <div style="width:100%;border-radius:16px;background:${th.bg};border:1.5px solid ${th.border};padding:20px 14px 10px;">
          ${chartSvg}
        </div>
        ${series.length >= 2 ? '' : chipStrip(chips, 'flex-start')}
      </div>`;
  }

  // 5. BEFORE / AFTER — 2-Phase Silky Float Split Curtain (18% -> 74% -> settles cleanly at 50.000%)
  if (arch === 'before_after') {
    let splitF = 50.0;
    if (local < 0.35) {
      splitF = 18.0;
    } else if (local < 1.35) {
      splitF = 18.0 + eIO4((local - 0.35) / 1.00) * 56.0;
    } else if (local < 2.35) {
      splitF = 74.0 - eIO4((local - 1.35) / 1.00) * 24.0;
    } else {
      splitF = 50.0 + Math.sin((local - 2.35) * 1.8) * 0.45;
    }
    const splitStr = splitF.toFixed(3);
    const clipRightStr = (100 - splitF).toFixed(3);
    const cmp = parseComparison(metricText);
    const leftTag = cmp ? cmp.left : 'TRƯỚC';
    const rightTag = cmp ? cmp.right : 'SAU';
    const leftLabel = chips[0] || 'Góc nhìn cũ';
    const rightLabel = chips[1] || 'Góc nhìn mới';
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?28:22}px;">
        <div style="display:flex;flex-direction:column;gap:${V?22:16}px;transform:${headTx};">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            ${eyebrow || '<span></span>'}
            ${metricText ? `<div class="tabular" style="font-size:${V?42:36}px;font-weight:900;color:${th.accent};">${esc(metricText)}</div>` : ''}
          </div>
          <div style="font-size:${V?60:54}px;font-weight:900;line-height:1.1;letter-spacing:-1.4px;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        </div>
        <div class="paper-card" style="height:${V?500:360}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
          opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
          ${cardSheen(local, th)}
          <div style="position:absolute;inset:0;padding:38px 36px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-end;text-align:right;
            background:linear-gradient(135deg, ${th.surface} 0%, ${hexA(th.accent2, 0.14)} 100%);">
            <div style="padding:8px 16px;border-radius:6px;background:${th.accent2};color:#fff;font-size:${V?20:17}px;font-weight:800;letter-spacing:1.1px;">${esc(rightTag)}</div>
            <div style="font-size:${V?34:30}px;font-weight:900;color:${th.fg};max-width:41%;line-height:1.22;">${esc(rightLabel)}</div>
            <div style="height:98px;display:grid;grid-template-columns:repeat(3,76px);align-content:end;gap:10px;">
              ${[1,2,3,4,5,6].map(()=>`<div style="height:44px;border-radius:8px;background:${hexA(th.accent2,0.28)};border:1.5px solid ${th.accent2};"></div>`).join('')}
            </div>
          </div>
          <div style="position:absolute;inset:0;clip-path:inset(0 ${clipRightStr}% 0 0);padding:38px 36px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;text-align:left;
            background:${th.bg2};">
            <div style="padding:8px 16px;border-radius:6px;background:${th.border};color:${th.muted};font-size:${V?20:17}px;font-weight:800;letter-spacing:1.1px;">${esc(leftTag)}</div>
            <div style="font-size:${V?34:30}px;font-weight:900;color:${th.muted};max-width:41%;line-height:1.22;">${esc(leftLabel)}</div>
            <div style="height:98px;display:flex;gap:12px;align-items:flex-end;">
              <div style="width:82px;height:66px;border-radius:8px;background:${hexA(th.fg,0.12)};transform:rotate(-8deg);"></div>
              <div style="width:70px;height:40px;border-radius:8px;background:${hexA(th.fg,0.10)};transform:rotate(12deg);"></div>
              <div style="width:90px;height:52px;border-radius:8px;background:${hexA(th.fg,0.14)};transform:rotate(-5deg);"></div>
            </div>
          </div>
          <div style="position:absolute;top:0;bottom:0;left:${splitStr}%;width:5px;background:${th.accent};transform:translate3d(-2.5px,0,0);z-index:7;">
            <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:60px;height:60px;border-radius:999px;
              background:${th.accent};color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:900;box-shadow:0 10px 28px rgba(0,0,0,0.3);">↔</div>
          </div>
        </div>
        ${chipStrip(chips.slice(2), 'flex-start')}
      </div>`;
  }

  // 6. GAUGE RING — Silky Float SVG Radial Dial
  if (arch === 'gauge_ring') {
    const mMatch = metricText.match(/(\d+(?:\.\d+)?)/);
    const pctTarget = mMatch ? Math.min(100, Math.max(8, parseFloat(mMatch[1]))) : 80;
    const curPct = pctTarget * eOut5((local - 0.14) / 1.15);
    const circ = 2 * Math.PI * 134;
    const off = (circ * (1 - curPct / 100)).toFixed(3);
    const showVerbatim = metricText && metricText.length <= 8;
    const centerReadout = showVerbatim ? rollMetric(metricText, (local - 0.12) / 1.05) : `${Math.round(curPct)}%`;
    const ticks = Array.from({length: 24}, (_, i) => {
      const ang = (i * 15) * Math.PI / 180;
      const x1 = 170 + Math.cos(ang)*156, y1 = 170 + Math.sin(ang)*156;
      const x2 = 170 + Math.cos(ang)*(i%3===0?144:149), y2 = 170 + Math.sin(ang)*(i%3===0?144:149);
      return `<line x1="${x1.toFixed(2)}" y1="${y1.toFixed(2)}" x2="${x2.toFixed(2)}" y2="${y2.toFixed(2)}" stroke="${th.muted}" stroke-width="${i%3===0?3:1.5}" opacity="0.5"/>`;
    }).join('');
    return `
      <div class="paper-card" style="width:100%;padding:${V?52:44}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
        display:flex;flex-direction:column;align-items:center;text-align:center;gap:${V?28:20}px;
        opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
        ${cardSheen(local, th)}
        ${eyebrow}
        <div style="font-size:${V?56:48}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        <div style="position:relative;width:340px;height:340px;display:flex;align-items:center;justify-content:center;">
          <svg width="340" height="340">
            ${ticks}
            <circle cx="170" cy="170" r="134" fill="none" stroke="${th.border}" stroke-width="20"/>
            <circle cx="170" cy="170" r="134" fill="none" stroke="${th.accent}" stroke-width="20" stroke-linecap="round"
              stroke-dasharray="${circ.toFixed(3)}" stroke-dashoffset="${off}" transform="rotate(-90 170 170)"/>
          </svg>
          <div style="position:absolute;text-align:center;">
            <div class="tabular" style="font-size:74px;font-weight:900;color:${th.fg};line-height:1;">${centerReadout}</div>
            <div style="font-size:19px;font-weight:800;letter-spacing:1.4px;color:${th.accent};margin-top:8px;text-transform:uppercase;">${esc(badgeText || 'MỨC ĐỘ')}</div>
          </div>
        </div>
        ${chipStrip(chips, 'center')}
      </div>`;
  }

  // 7. TIMELINE TRACK — Continuous Animated Spine + Active Step Cycling
  if (arch === 'timeline_track') {
    const items = chips.length ? chips.slice(0, 4) : splitClauses(sc.clean_say, 3);
    const spineP = eOut5((local - 0.16) / Math.max(0.9, sc.dur * 0.65));
    const activeIdx = items.length ? Math.min(items.length - 1, Math.floor(spineP * items.length * 0.999)) : 0;
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;flex-direction:column;gap:${V?20:14}px;transform:${headTx};">
          <div style="display:flex;justify-content:space-between;align-items:center;">${eyebrow || '<span></span>'}${metricText?`<span class="tabular" style="font-size:${V?34:28}px;font-weight:900;color:${th.accent};">${esc(metricText)}</span>`:''}</div>
          <div style="font-size:${V?58:52}px;font-weight:900;line-height:1.1;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        </div>
        <div style="position:relative;display:flex;flex-direction:column;gap:${V?22:16}px;padding-left:66px;">
          <div style="position:absolute;left:22px;top:14px;bottom:14px;width:4px;background:${th.border};border-radius:99px;"></div>
          <div style="position:absolute;left:22px;top:14px;bottom:14px;width:4px;background:${th.accent};border-radius:99px;transform-origin:top center;transform:scaleY(${spineP.toFixed(4)});"></div>
          ${items.map((txt, idx) => {
            const on = spineP >= (idx / Math.max(1, items.length)) * 0.85;
            const isAct = idx === activeIdx;
            const nu = dampedSpring(local - 0.18 - idx * 0.12, 7.0);
            return `<div style="position:relative;transform:translate3d(${((1-nu)*28).toFixed(3)}px,0,0);opacity:${c01(nu*1.6).toFixed(3)};">
              <div style="position:absolute;left:-58px;top:50%;transform:translateY(-50%) scale(${isAct?'1.18':'1.00'});width:30px;height:30px;border-radius:999px;
                background:${on?th.accent:th.surface};border:3px solid ${on?th.accent:th.border};"></div>
              <div class="paper-card" style="padding:${V?'24px 28px':'18px 24px'};background:${th.surface};border-color:${isAct?th.accent:th.border};box-shadow:${sh};
                display:flex;justify-content:space-between;align-items:center;gap:14px;">
                <span style="font-size:${V?30:25}px;font-weight:800;color:${th.fg};line-height:1.25;">${esc(txt)}</span>
                <span class="tabular" style="font-size:${V?22:18}px;font-weight:800;color:${on?th.accent:th.muted};white-space:nowrap;">BƯỚC 0${idx+1}</span>
              </div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
  }

  // 8. INTERACTION LIVE — 36-Bar Smooth Audio-Reactive Waveform + Highlight Pill
  if (arch === 'interaction_live') {
    const bars = Array.from({length: 36}, (_, idx) => {
      const center = 1 - Math.abs(idx - 17.5) / 18;
      const w = Math.abs(Math.sin(t * 7.8 + idx * 0.52));
      const h = Math.min(200, 18 + (pulse * 126 + w * 66) * (0.35 + center * 0.65));
      return `<div style="flex:1;height:${h.toFixed(2)}px;border-radius:99px;background:${idx%2===0?th.accent:th.fg};opacity:${(0.45 + center*0.55).toFixed(3)};"></div>`;
    }).join('');
    const pillLeft = chips[0] || shortExcerpt(sc.headline, 44);
    return `
      <div class="paper-card" style="width:100%;padding:${V?52:44}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
        display:flex;flex-direction:column;align-items:center;text-align:center;gap:${V?28:22}px;
        opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
        ${cardSheen(local, th)}
        ${eyebrow}
        <div style="font-size:${V?58:52}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        <div style="width:100%;height:${V?240:190}px;display:flex;align-items:center;gap:6px;padding:0 26px;border-radius:16px;background:${th.bg};border:1.5px solid ${th.border};">${bars}</div>
        <div style="width:100%;padding:16px 24px;border-radius:999px;background:${th.bg};border:1.5px solid ${th.accent};
          display:flex;justify-content:space-between;align-items:center;gap:14px;">
          <span style="display:inline-flex;align-items:center;gap:10px;font-size:${V?24:20}px;font-weight:700;color:${th.fg};text-align:left;">
            <span style="color:${th.accent};">●</span><span>${esc(pillLeft)}</span>
          </span>
          ${metricText ? `<span class="tabular" style="font-size:${V?22:18}px;font-weight:900;color:${th.accent};white-space:nowrap;">${esc(metricText)}</span>` : ''}
        </div>
        ${chipStrip(chips.slice(1), 'center')}
      </div>`;
  }

  // 9. KINETIC TYPO — Signature Ink Press Paper Title Card
  if (arch === 'kinetic_typo') {
    const brushP = eOut5((local - 0.24) / 0.72);
    const ruleScale = eOut5(local / 0.55);
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?30:22}px;align-items:flex-start;padding:${V?'20px 8px':'12px 24px'};transform:${headTx};">
        <div style="width:100%;height:2px;background:${th.border};transform-origin:left;transform:scaleX(${ruleScale.toFixed(4)});"></div>
        ${eyebrow}
        <div style="font-size:${V?84:76}px;font-weight:900;line-height:1.06;letter-spacing:-2.4px;color:${th.fg};">
          ${splitHeadline(sc.headline, th.accent, local)}
        </div>
        <svg width="100%" height="26" viewBox="0 0 800 26" preserveAspectRatio="none">
          <path d="M4 16 Q220 4 440 16 T796 12" fill="none" stroke="${th.accent}" stroke-width="10" stroke-linecap="round"
            stroke-dasharray="840" stroke-dashoffset="${(840*(1-brushP)).toFixed(3)}"/>
        </svg>
        ${(metricText || chips.length) ? `<div style="display:flex;align-items:center;gap:24px;flex-wrap:wrap;">
          ${metricText ? `<div class="tabular" style="font-size:${V?56:48}px;font-weight:900;color:${th.accent};">${rollMetric(metricText, local/0.9)}</div>` : ''}
          <div style="flex:1;min-width:240px;">${chipStrip(chips, 'flex-start')}</div>
        </div>` : ''}
        <div style="width:100%;height:2px;background:${th.border};transform-origin:right;transform:scaleX(${ruleScale.toFixed(4)});"></div>
      </div>`;
  }

  // 10. RHYTHM GRID — Swiss Bento + Smooth Focus Progression
  if (arch === 'rhythm_grid') {
    const tiles = [];
    if (metricText) {
      tiles.push({ k: badgeText || 'TRỌNG TÂM', v: metricText, bg: th.accent, fg: '#fff' });
    }
    const srcChips = chips.length ? chips : splitClauses(sc.clean_say, metricText ? 3 : 4);
    srcChips.slice(0, metricText ? 3 : 4).forEach((c, idx) => {
      tiles.push({
        k: `Ý 0${idx + 1}`,
        v: c,
        bg: (!metricText && idx === 0) ? th.accent : (idx === srcChips.length - 1 ? th.bg2 : th.surface),
        fg: (!metricText && idx === 0) ? '#fff' : th.fg,
      });
    });
    const cols = tiles.length === 1 ? '1fr' : '1fr 1fr';
    const actTile = tiles.length ? Math.min(tiles.length - 1, Math.floor(c01((u - 0.14) / 0.72) * tiles.length)) : 0;
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;flex-direction:column;gap:14px;transform:${headTx};">
          ${eyebrow}
          <div style="font-size:${V?58:52}px;font-weight:900;line-height:1.1;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        </div>
        <div style="display:grid;grid-template-columns:${cols};gap:${V?20:16}px;">
          ${tiles.map((tl, idx) => {
            const gu = dampedSpring(local - 0.14 - idx * 0.085, 7.5);
            const isHeroTile = tl.bg === th.accent;
            const isAct = idx === actTile;
            const scVal = (0.91 + 0.09 * gu + (isAct ? 0.018 : 0)).toFixed(4);
            return `<div class="paper-card" style="background:${tl.bg};border-color:${(isHeroTile || isAct)?th.accent:th.border};box-shadow:${sh};
              padding:${V?'36px 28px':'28px 24px'};min-height:${V?220:175}px;display:flex;flex-direction:column;justify-content:space-between;
              transform:scale(${scVal});opacity:${c01(gu*1.7).toFixed(3)};">
              <div style="font-size:${V?19:16}px;font-weight:800;letter-spacing:1.4px;color:${isHeroTile?'rgba(255,255,255,0.82)':th.muted};text-transform:uppercase;">${esc(tl.k)}</div>
              <div class="tabular" style="font-size:${V?(isHeroTile?54:34):(isHeroTile?46:30)}px;font-weight:900;color:${tl.fg};line-height:1.18;">${esc(tl.v)}</div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
  }

  // 11. TERMINAL CODE — Dark-Slate Key-Points Reveal Card
  if (arch === 'terminal_code') {
    const lines = chips.length ? chips : splitClauses(sc.clean_say, 4);
    const revF = eOut5((local - 0.16) / Math.max(0.8, sc.dur * 0.62)) * lines.length;
    const actLn = lines.length ? Math.min(lines.length - 1, Math.floor(revF * 0.999)) : 0;
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?24:18}px;">
        <div style="display:flex;flex-direction:column;gap:14px;transform:${headTx};">
          ${eyebrow}
          <div style="font-size:${V?56:50}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        </div>
        <div class="paper-card" style="background:#141413;border:2px solid #3A3832;box-shadow:${sh};padding:${V?36:30}px;
          opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
          ${cardSheen(local, th)}
          <div style="font-size:${V?20:17}px;color:#A39E93;margin-bottom:20px;padding-bottom:14px;border-bottom:1px solid #2E2C27;display:flex;justify-content:space-between;align-items:center;font-weight:800;letter-spacing:1.2px;text-transform:uppercase;">
            <span>${esc(badgeText || 'TÓM TẮT NHANH')}</span>
            <span class="tabular" style="color:${th.accent};">${String(si+1).padStart(2,'0')} / ${String(totalScenes).padStart(2,'0')}</span>
          </div>
          <div style="display:flex;flex-direction:column;gap:16px;">
            ${lines.map((ln, idx) => {
              const lu = c01(revF - idx * 0.85);
              if (lu <= 0.01) return '';
              const isAct = idx === actLn;
              return `<div style="display:flex;align-items:flex-start;gap:14px;font-size:${V?28:23}px;color:${isAct?'#FFFFFF':'#C9C4B8'};line-height:1.38;font-weight:700;
                opacity:${eOut5(lu).toFixed(3)};transform:translate3d(${((1-eOut5(lu))*18).toFixed(3)}px,0,0);">
                <span style="color:${th.accent};flex-shrink:0;">▸</span>
                <span>${esc(ln)}</span>
              </div>`;
            }).join('')}
          </div>
          ${metricText ? `<div style="margin-top:24px;padding-top:16px;border-top:1px solid #2E2C27;display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:${V?19:16}px;color:#A39E93;font-weight:700;">ĐIỂM CHỐT</span>
            <span class="tabular" style="font-size:${V?34:28}px;font-weight:900;color:${th.accent};">${esc(metricText)}</span>
          </div>` : ''}
        </div>
      </div>`;
  }

  // 12. FX HUD STAGE — Architectural Focus Card with Silky Scanline
  if (arch === 'fx_hud_stage') {
    const scanY = (eIO4(u) * 94).toFixed(3);
    return `
      <div class="paper-card" style="width:100%;padding:${V?54:44}px;background:${th.surface};border-color:${th.accent};box-shadow:${sh};
        display:flex;flex-direction:column;gap:${V?28:22}px;opacity:${cardOp};transform:translate3d(0,${cardEnterY}px,0) scale(${cardDolly});">
        ${cardSheen(local, th)}
        <div style="position:absolute;left:0;right:0;top:${scanY}%;height:3px;background:${th.accent};opacity:0.72;"></div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          ${eyebrow || '<span></span>'}
          <span class="tabular" style="font-size:${V?21:18}px;font-weight:800;color:${th.muted};">${esc(metricText || `${String(si+1).padStart(2,'0')} / ${String(totalScenes).padStart(2,'0')}`)}</span>
        </div>
        <div style="font-size:${V?62:56}px;font-weight:900;line-height:1.1;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        ${metricText ? `<div class="tabular" style="font-size:${V?72:64}px;font-weight:900;color:${th.accent};">${rollMetric(metricText, local/0.9)}</div>` : ''}
        ${chipStrip(chips, 'flex-start')}
      </div>`;
  }

  // 13. DIALOGUE CHAT — Editorial 2-Speaker Stage with Live Audio Bars
  if (arch === 'dialogue_chat') {
    const turns = (sc.turns && sc.turns.length ? sc.turns : [{speaker:'',clean:sc.clean_say}]).slice(0, 3);
    const activeTurnIdx = turns.length >= 2 ? Math.min(turns.length - 1, Math.floor(u * turns.length)) : 0;
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?24:18}px;">
        <div style="display:flex;flex-direction:column;gap:14px;transform:${headTx};">
          <div style="display:flex;justify-content:space-between;align-items:center;">${eyebrow || '<span></span>'}${metricText?`<span class="tabular" style="font-size:${V?30:26}px;font-weight:900;color:${th.accent};">${esc(metricText)}</span>`:''}</div>
          <div style="font-size:${V?54:48}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, local)}</div>
        </div>
        <div style="display:flex;flex-direction:column;gap:16px;">
          ${turns.map((tr, idx) => {
            const isR = idx % 2 === 1;
            const act = idx === activeTurnIdx;
            const bu = dampedSpring(local - 0.16 - idx * 0.22, 6.8);
            const spName = String(tr.speaker || '').trim() || 'Người dẫn';
            const init = spName.slice(0, 1).toUpperCase();
            return `<div style="display:flex;flex-direction:${isR?'row-reverse':'row'};align-items:flex-start;gap:14px;
              transform:translate3d(0,${((1-bu)*32).toFixed(3)}px,0);opacity:${c01(bu*1.7).toFixed(3)};">
              <div style="width:58px;height:58px;border-radius:999px;flex-shrink:0;background:${isR?th.accent2:th.accent};color:#fff;
                display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:900;">${esc(init)}</div>
              <div class="paper-card" style="flex:1;padding:20px 26px;background:${th.surface};border-color:${act?(isR?th.accent2:th.accent):th.border};box-shadow:${sh};">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                  <span style="font-size:21px;font-weight:800;color:${isR?th.accent2:th.accent};">${esc(spName)}</span>
                  ${act ? `<span style="display:inline-flex;gap:3px;align-items:flex-end;height:18px;">
                    ${[0.5,0.9,0.6,1.0].map((m,k)=>`<span style="width:4px;height:${(5+pulse*13*m+Math.abs(Math.sin(t*10+k))*5.5).toFixed(2)}px;background:${isR?th.accent2:th.accent};border-radius:2px;"></span>`).join('')}
                  </span>` : ''}
                </div>
                <div style="font-size:${V?29:24}px;font-weight:600;line-height:1.38;color:${th.fg};">${esc(tr.clean)}</div>
              </div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
  }

  // 14. OUTRO LOCKUP — Optional Brand Mark + Content Headline + Optional Real CTA
  const logoDraw = (110 * (1 - eOut5(local / 0.72))).toFixed(3);
  const ctaText = metricText || (chips.length ? chips[0] : '');
  const remChips = metricText ? chips : chips.slice(1);
  const ctaScale = (0.90 + 0.10 * dampedSpring(local - 0.30, 7.0) + Math.sin(t * 2.6) * 0.014).toFixed(4);
  return `
    <div style="width:100%;display:flex;flex-direction:column;align-items:center;text-align:center;gap:${V?32:24}px;transform:${headTx};">
      ${SHOW_BRAND ? `
        <svg width="110" height="110" viewBox="0 0 36 36" fill="none">
          <path d="M6 14V6H24M30 22V30H12" stroke="${th.fg}" stroke-width="2.6" stroke-linecap="square"
            stroke-dasharray="110" stroke-dashoffset="${logoDraw}"/>
          <path d="M24 6L30 12V19L19 30H12L24 6Z" fill="${th.accent}" opacity="${eOut5(local/0.75).toFixed(3)}"/>
        </svg>
        <div style="font-size:${V?26:22}px;font-weight:800;letter-spacing:4px;color:${th.muted};text-transform:uppercase;">${esc(BRAND_NAME)}</div>
      ` : eyebrow}
      <div style="font-size:${V?72:66}px;font-weight:900;line-height:1.1;letter-spacing:-1.8px;color:${th.fg};max-width:94%;">
        ${splitHeadline(sc.headline, th.accent, local)}
      </div>
      ${ctaText ? `<div style="padding:${V?'20px 44px':'16px 38px'};border-radius:10px;background:${th.accent};color:#fff;
        font-size:${V?30:26}px;font-weight:800;letter-spacing:0.6px;transform:scale(${ctaScale});opacity:${c01((local-0.24)/0.38).toFixed(3)};">
        ${esc(ctaText)} →
      </div>` : ''}
      ${chipStrip(remChips, 'center')}
    </div>`;
}

function buildChunkedCaption(turn, localU, turnDur, th) {
  const words = String(turn.clean || '').trim().split(/\s+/).filter(Boolean);
  if (!words.length) return { html: '', chunkElapsed: 1 };
  const chunkSize = V ? 7 : 10;
  const totalWords = words.length;
  const curWordIdx = Math.min(totalWords - 1, Math.floor(c01(localU) * totalWords));
  const cIdx = Math.floor(curWordIdx / chunkSize);
  const start = cIdx * chunkSize;
  const slice = words.slice(start, start + chunkSize);
  const chunkStartU = start / Math.max(1, totalWords);
  const chunkElapsed = Math.max(0, (localU - chunkStartU) * turnDur);
  const hiColor = capAccent(th.accent);
  const prefix = turn.speaker ? `<span class="cap-speaker" style="background:${th.accent};">${esc(turn.speaker)}</span>` : '';
  const html = prefix + slice.map((w, j) => {
    const abs = start + j;
    const isAct = abs === curWordIdx;
    return `<span style="color:${isAct ? hiColor : '#FAF8F3'};">${esc(w)}</span>`;
  }).join(' ');
  return { html, chunkElapsed };
}

window.renderAt = function(t) {
  const scenes = D.scenes;
  let si = scenes.length - 1;
  for (let i = 0; i < scenes.length; i++) {
    if (t < scenes[i].t1) { si = i; break; }
  }
  const sc = scenes[si];
  const th = sc.theme || D.meta.theme;
  const local = Math.max(0, t - sc.t0);
  const u = c01(local / Math.max(0.2, sc.dur));
  const fIdx = Math.min(D.env.length - 1, Math.max(0, Math.floor(t * D.fps)));
  const pulse = D.env[fIdx] || 0;

  // Timeline progress bar (GPU scaleX, zero layout thrash) & editorial chrome
  tlBar.style.transform = `scaleX(${c01(t / Math.max(0.1, TOTAL_DUR)).toFixed(4)})`;
  tlBar.style.background = th.accent;
  mastBrand.style.color = th.fg;
  mastCounter.style.color = th.muted;
  mastCounter.textContent = `${String(si + 1).padStart(2, '0')} / ${String(scenes.length).padStart(2, '0')}`;
  mastRule.style.background = th.border;
  chiselFrame.setAttribute('stroke', th.fg);
  chiselCut.setAttribute('fill', th.accent);
  document.querySelectorAll('.reg-tick').forEach(el => { el.style.borderColor = th.fg; });

  applyBackground(th, sc.bg_id || 'grid_drift', t, u);

  // Dual-layer seamless cross-scene transition (0 -> 0.42s)
  const inTrans = si > 0 && local < TRANS_DUR;
  const trU = inTrans ? c01(local / TRANS_DUR) : 1;
  const p = eOut5(trU);
  const trType = sc.transition || 'whip_pan';
  let currTx = '';
  let currClip = 'none';
  let currOp = 1;
  flashEl.style.opacity = '0';
  wipeEdge.style.opacity = '0';

  if (inTrans) {
    const pSc = scenes[si - 1];
    const pTh = pSc.theme || D.meta.theme;
    prevEl.style.display = 'flex';
    prevEl.innerHTML = renderArch(pSc, si - 1, scenes.length, pTh, pSc.dur, 1.0, 0.0, t);
    if (trType === 'whip_pan') {
      const wp = eIO4(trU);
      const slide = V ? 116 : 112;
      prevEl.style.transform = `translate3d(${(-wp * slide).toFixed(3)}%,0,0) scale(${(1 - wp * 0.04).toFixed(4)})`;
      prevEl.style.clipPath = 'none';
      prevEl.style.opacity = (1 - wp * 0.15).toFixed(3);
      currTx = `translate3d(${((1 - wp) * slide).toFixed(3)}%,0,0) scale(${(0.96 + wp * 0.04).toFixed(4)}) `;
      currOp = 0.85 + 0.15 * wp;
    } else if (trType === 'iris_circle') {
      const ip = eIO4(trU);
      prevEl.style.transform = `scale(${(1 - ip * 0.04).toFixed(4)})`;
      prevEl.style.clipPath = 'none';
      prevEl.style.opacity = '1.000';
      currClip = `circle(${(ip * 135).toFixed(3)}% at 50% 50%)`;
      currOp = 1;
    } else if (trType === 'card_flip') {
      const half = eIO4(trU);
      if (half < 0.5) {
        const ang = -(half * 2) * 88;
        prevEl.style.transform = `perspective(1600px) rotateY(${ang.toFixed(3)}deg)`;
        prevEl.style.clipPath = 'none';
        prevEl.style.opacity = '1';
        currOp = 0;
      } else {
        prevEl.style.display = 'none';
        const ang = (1 - (half - 0.5) * 2) * 88;
        currTx = `perspective(1600px) rotateY(${ang.toFixed(3)}deg) `;
        currOp = 1;
      }
    } else if (trType === 'mask_wipe') {
      const mp = eIO4(trU);
      prevEl.style.transform = `translate3d(${(-mp * 42).toFixed(3)}px,0,0)`;
      prevEl.style.clipPath = 'none';
      prevEl.style.opacity = '1';
      const remPct = ((1 - mp) * 100).toFixed(3);
      currClip = `inset(0 ${remPct}% 0 0)`;
      currOp = 1;
      wipeEdge.style.background = th.accent;
      wipeEdge.style.left = `${(mp * 100).toFixed(3)}%`;
      wipeEdge.style.opacity = (Math.sin(trU * Math.PI) * 0.92).toFixed(3);
    } else if (trType === 'flash_cut') {
      const fp = eIO4(trU);
      if (trU < 0.45) {
        prevEl.style.transform = `scale(${(1 + trU * 0.04).toFixed(4)})`;
        prevEl.style.clipPath = 'none';
        prevEl.style.opacity = '1';
        currOp = 0;
      } else {
        prevEl.style.display = 'none';
        currTx = `scale(${(1.03 - fp * 0.03).toFixed(4)}) `;
        currOp = 1;
      }
      const fl = trU < 0.45 ? trU / 0.45 : 1 - (trU - 0.45) / 0.55;
      flashEl.style.opacity = (Math.max(0, fl) * 0.55).toFixed(3);
    } else {
      prevEl.style.display = 'none';
    }
  } else {
    prevEl.style.display = 'none';
  }

  // Subtle living camera motion (10 styles, all subpixel float)
  const mot = sc.motion_id || 'steady_editorial';
  const su = eIO4(u);
  if (mot === 'smooth_glide') currTx += `translate3d(0,${((1 - eOut5(local/0.8)) * 22).toFixed(3)}px,0)`;
  else if (mot === 'tilt_3d_left') currTx += `perspective(1500px) rotateY(${(-4.5 + su * 7.5).toFixed(3)}deg)`;
  else if (mot === 'tilt_3d_right') currTx += `perspective(1500px) rotateY(${(4.5 - su * 7.5).toFixed(3)}deg)`;
  else if (mot === 'zoom_push') currTx += `scale(${(0.975 + su * 0.045).toFixed(4)})`;
  else if (mot === 'zoom_pull') currTx += `scale(${(1.035 - su * 0.035).toFixed(4)})`;
  else if (mot === 'orbit_float') currTx += `translate3d(0,${(Math.sin(t * 1.45) * 6.5).toFixed(3)}px,0)`;
  else if (mot === 'snap_elastic') currTx += `scale(${(0.96 + 0.04 * dampedSpring(local, 6.8)).toFixed(4)})`;
  else if (mot === 'ken_burns') currTx += `scale(${(1.0 + u * 0.042).toFixed(4)})`;
  else if (mot === 'spring_punch') currTx += `scale(${(0.965 + 0.035 * softSpring(local)).toFixed(4)})`;

  currEl.style.transform = currTx.trim() || 'none';
  currEl.style.clipPath = currClip;
  currEl.style.opacity = currOp.toFixed(3);
  currEl.innerHTML = renderArch(sc, si, scenes.length, th, local, u, pulse, t);

  // Word-chunked active-word caption with smooth chunk entrance fade
  const turns = sc.turns || [];
  let activeTurn = turns[0] || { speaker: '', clean: sc.clean_say };
  let turnU = u;
  let turnDur = sc.dur;
  if (turns.length >= 2) {
    const idx = Math.min(turns.length - 1, Math.floor(u * turns.length));
    activeTurn = turns[idx];
    turnU = (u * turns.length) - idx;
    turnDur = sc.dur / turns.length;
  }
  const cap = buildChunkedCaption(activeTurn, turnU, turnDur, th);
  if (cap.html) {
    const cf = eOut5(cap.chunkElapsed / 0.14);
    capBox.style.display = 'inline-block';
    capBox.style.background = th.light ? 'rgba(20,19,17,0.90)' : 'rgba(12,12,10,0.84)';
    capBox.style.opacity = c01(cf * 1.25).toFixed(3);
    capBox.style.transform = `translate3d(0,${((1 - cf) * 8).toFixed(3)}px,0)`;
    capBox.innerHTML = cap.html;
  } else {
    capBox.style.display = 'none';
  }
};
window.renderAt(0);
</script>
</body>
</html>"""


def build_shotcraft_html(
    meta: dict[str, Any],
    scenes: list[dict[str, Any]],
    W: int,
    H: int,
    env: list[float],
    fps: int = 30,
) -> str:
    is_vert = H > W
    mont_fp = os.path.join(FONTS_DIR, "Montserrat.ttf")
    font_uri = Path(mont_fp).resolve().as_uri() if os.path.isfile(mont_fp) else ""
    font_face = (
        f"@font-face {{ font-family: 'SCFont'; src: url('{font_uri}') format('truetype'); font-weight: 100 900; }}"
        if font_uri
        else ""
    )
    data_json = json.dumps(
        {"meta": meta, "scenes": scenes, "W": W, "H": H, "isVert": is_vert, "env": env, "fps": fps},
        ensure_ascii=False,
    )
    repl = {
        "__FONT_FACE__": font_face,
        "__W__": str(W),
        "__H__": str(H),
        "__TOP_Y__": "52" if is_vert else "34",
        "__PAD_X__": "56" if is_vert else "84",
        "__BRAND_SZ__": "23" if is_vert else "19",
        "__STAGE_TOP__": "136" if is_vert else "108",
        "__STAGE_BOT__": "320" if is_vert else "148",
        "__CAP_X__": "52" if is_vert else "140",
        "__CAP_BOT__": "178" if is_vert else "44",
        "__CAP_PY__": "16" if is_vert else "12",
        "__CAP_PX__": "28" if is_vert else "28",
        "__CAP_SZ__": "44" if is_vert else "36",
        "__CAP_SP_SZ__": "24" if is_vert else "20",
        "__DATA_JSON__": data_json,
    }
    html = _HTML_TEMPLATE
    for k, v in repl.items():
        html = html.replace(k, v)
    return html
