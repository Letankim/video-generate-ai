# -*- coding: utf-8 -*-
"""Publication-grade Editorial HTML5/SVG/CSS3D Renderer for ShotCraft Motion Studio.

Crafted with authentic editorial motion-design principles:
- 70/20/10 Ink Press & Studio Dark color discipline (no muddy AI neon glows or toy macOS dots).
- Minimal Frame-Chisel masthead, corner registration ticks, 3px timeline progress bar & subtle SVG film grain.
- 14 distinct multi-zone archetype renderers with continuous 3-phase choreography (enter -> interact/draw -> hold).
- Word-chunked active-word subtitles (6-8 words/chunk, clean readable scrim, safe TikTok bottom clearance).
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
}
#grain {
  position: absolute; inset: 0; pointer-events: none; z-index: 4; opacity: 0.045;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E");
}
#timeline-bar {
  position: absolute; top: 0; left: 0; height: 5px; width: 0%; z-index: 70;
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
#scene-wrap {
  position: absolute;
  top: __STAGE_TOP__px; bottom: __STAGE_BOT__px;
  left: __PAD_X__px; right: __PAD_X__px;
  display: flex; align-items: center; justify-content: center;
  perspective: 1500px; transform-style: preserve-3d; z-index: 15;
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
  border-radius: 20px; border: 2px solid transparent;
}
.tabular { font-variant-numeric: tabular-nums; }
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
  <div id="scene-wrap"></div>
  <div id="caption-wrap"><div id="caption-box"></div></div>
  <div id="flash"></div>
</div>

<script>
const D = __DATA_JSON__;
const V = D.isVert;
const TOTAL_DUR = D.scenes.length ? D.scenes[D.scenes.length - 1].t1 : 1;

const esc = (s) => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);
const c01 = (x) => Math.max(0, Math.min(1, x));
const eOut = (x) => 1 - Math.pow(1 - c01(x), 3);
const eIO = (x) => { const u = c01(x); return u < 0.5 ? 4*u*u*u : 1 - Math.pow(-2*u+2, 3)/2; };
const spring = (x) => { const u = c01(x); return 1 - Math.exp(-6.5 * u) * Math.cos(8.2 * u); };

const stageEl = document.getElementById('stage');
const bgEl = document.getElementById('bg-layer');
const tlBar = document.getElementById('timeline-bar');
const mastBrand = document.getElementById('mast-brand');
const brandTxt = document.getElementById('brand-txt');
const mastCounter = document.getElementById('mast-counter');
const mastRule = document.getElementById('mast-rule');
const chiselCut = document.getElementById('cl-cut');
const chiselFrame = document.getElementById('cl-frame');
const wrapEl = document.getElementById('scene-wrap');
const capBox = document.getElementById('caption-box');
const flashEl = document.getElementById('flash');

brandTxt.textContent = D.meta.brand || 'STUDIO PRO';
mastBrand.style.visibility = D.meta.show_brand ? 'visible' : 'hidden';

function hexA(hex, alpha) {
  const h = String(hex || '#141311').replace('#','');
  if (h.length !== 6) return hex;
  const r = parseInt(h.slice(0,2),16), g = parseInt(h.slice(2,4),16), b = parseInt(h.slice(4,6),16);
  return `rgba(${r},${g},${b},${alpha})`;
}

function shadowOf(th) {
  return th.light
    ? '0 24px 60px rgba(20,19,17,0.09), 0 4px 12px rgba(20,19,17,0.05)'
    : '0 28px 72px rgba(0,0,0,0.48), 0 4px 16px rgba(0,0,0,0.28)';
}

function splitHeadline(raw, accentColor, u) {
  const words = String(raw || '').trim().split(/\s+/).filter(Boolean);
  if (!words.length) return '';
  const accentFrom = Math.max(1, words.length - (words.length >= 5 ? 2 : 1));
  return words.map((w, i) => {
    const wu = eOut((u * 3.1) - i * 0.085);
    const ty = ((1 - wu) * 34).toFixed(1);
    const isAcc = i >= accentFrom;
    const style = `display:inline-block;margin-right:0.24em;transform:translateY(${ty}px);opacity:${c01(wu*1.45).toFixed(2)};` +
      (isAcc ? `color:${accentColor};font-style:italic;` : '');
    return `<span style="${style}">${esc(w)}</span>`;
  }).join('');
}

function rollMetric(raw, p) {
  const s = String(raw || '').trim();
  if (!s) return '';
  const m = s.match(/^([^0-9]*)([0-9]+(?:\.[0-9]+)?)(.*)$/);
  if (!m) return esc(s);
  const pre = m[1], numStr = m[2], suf = m[3];
  const val = parseFloat(numStr);
  const hasDec = numStr.includes('.');
  const cur = val * eOut(p);
  const formatted = hasDec ? cur.toFixed(1) : String(Math.round(cur));
  return esc(pre) + formatted + esc(suf);
}

function applyBackground(th, bgId, t, u) {
  stageEl.style.background = `linear-gradient(162deg, ${th.bg} 0%, ${th.bg2} 100%)`;
  bgEl.style.opacity = th.light ? '0.52' : '0.42';
  bgEl.style.backgroundSize = '100% 100%';
  bgEl.style.backgroundPosition = '0px 0px';

  if (bgId === 'aurora_mesh') {
    const ax = (18 + Math.sin(t * 0.55) * 16).toFixed(1);
    const ay = (24 + Math.cos(t * 0.45) * 12).toFixed(1);
    bgEl.style.opacity = th.light ? '0.32' : '0.38';
    bgEl.style.backgroundImage =
      `radial-gradient(640px 460px at ${ax}% ${ay}%, ${hexA(th.accent, 0.34)}, transparent 70%),` +
      `radial-gradient(560px 440px at ${(100 - parseFloat(ax)).toFixed(1)}% ${(100 - parseFloat(ay)).toFixed(1)}%, ${hexA(th.accent2, 0.24)}, transparent 70%)`;
  } else if (bgId === 'dot_matrix') {
    bgEl.style.opacity = th.light ? '0.38' : '0.28';
    bgEl.style.backgroundImage = `radial-gradient(${hexA(th.fg, 0.16)} 2px, transparent 2px)`;
    bgEl.style.backgroundSize = '38px 38px';
    bgEl.style.backgroundPosition = `${(t * 6).toFixed(1)}px ${(t * 6).toFixed(1)}px`;
  } else if (bgId === 'diagonal_stripes') {
    bgEl.style.opacity = th.light ? '0.24' : '0.20';
    bgEl.style.backgroundImage = `repeating-linear-gradient(-45deg, ${hexA(th.border, 0.65)} 0px, ${hexA(th.border, 0.65)} 1.5px, transparent 1.5px, transparent 40px)`;
  } else if (bgId === 'radial_spotlight') {
    bgEl.style.opacity = '0.62';
    bgEl.style.backgroundImage = `radial-gradient(ellipse at 50% 38%, ${hexA(th.accent, th.light ? 0.14 : 0.20)} 0%, transparent 62%)`;
  } else if (bgId === 'floating_orbs') {
    const ox = (16 + u * 68).toFixed(1);
    bgEl.style.opacity = th.light ? '0.26' : '0.32';
    bgEl.style.backgroundImage =
      `radial-gradient(320px 320px at ${ox}% 26%, ${hexA(th.accent, 0.30)}, transparent 72%),` +
      `radial-gradient(280px 280px at ${(100 - parseFloat(ox)).toFixed(1)}% 72%, ${hexA(th.accent2, 0.22)}, transparent 72%)`;
  } else if (bgId === 'blueprint_cad') {
    bgEl.style.opacity = th.light ? '0.32' : '0.26';
    bgEl.style.backgroundImage =
      `linear-gradient(to right, ${hexA(th.accent, 0.20)} 1px, transparent 1px),` +
      `linear-gradient(to bottom, ${hexA(th.accent, 0.20)} 1px, transparent 1px)`;
    bgEl.style.backgroundSize = '56px 56px';
  } else if (bgId === 'halftone_riso') {
    bgEl.style.opacity = th.light ? '0.28' : '0.22';
    bgEl.style.backgroundImage = `radial-gradient(${hexA(th.accent, 0.24)} 2.8px, transparent 2.8px)`;
    bgEl.style.backgroundSize = '24px 24px';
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
    bgEl.style.backgroundPosition = `${(t * 9).toFixed(1)}px ${(t * 5).toFixed(1)}px`;
  }
}

function renderArch(sc, th, u, sp, pulse, t) {
  const chips = (sc.chips && sc.chips.length ? sc.chips : ['Quy trình tự động', 'Chất lượng 1080p', 'Sẵn sàng đăng']).slice(0, 4);
  const sh = shadowOf(th);
  const arch = sc.archetype || 'opening_hero';
  const eyebrow = `
    <div style="display:inline-flex;align-items:center;gap:12px;font-size:${V?23:19}px;font-weight:800;letter-spacing:2.2px;color:${th.accent};text-transform:uppercase;">
      <span style="display:inline-block;width:28px;height:3.5px;background:${th.accent};"></span>
      <span>${esc(sc.badge || 'STUDIO PRO')}</span>
    </div>`;

  const chipStrip = (align = 'flex-start') => `
    <div style="display:flex;flex-wrap:wrap;justify-content:${align};gap:12px;">
      ${chips.map((c, idx) => {
        const cu = eOut(u * 2.5 - idx * 0.12);
        return `<div style="display:inline-flex;align-items:center;gap:9px;padding:${V?'11px 22px':'9px 18px'};border-radius:8px;
          background:${idx===0 ? th.accent : th.surface};color:${idx===0 ? '#fff' : th.fg};
          border:1.5px solid ${idx===0 ? th.accent : th.border};font-size:${V?24:20}px;font-weight:700;
          transform:translateY(${((1-cu)*18).toFixed(1)}px);opacity:${c01(cu*1.4).toFixed(2)};">
          <span style="font-size:${V?18:15}px;opacity:0.7;">0${idx+1}</span><span>${esc(c)}</span>
        </div>`;
      }).join('')}
    </div>`;

  // 1. OPENING HERO — Editorial Magazine Cover + Architectural Preview Panel
  if (arch === 'opening_hero') {
    const barW = Math.round(eOut(u * 1.9) * 100);
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?34:24}px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          ${eyebrow}
          ${sc.metric ? `<div class="tabular" style="font-size:${V?30:26}px;font-weight:900;color:${th.fg};border-bottom:3.5px solid ${th.accent};padding-bottom:4px;">${rollMetric(sc.metric, u*1.9)}</div>` : ''}
        </div>
        <div style="font-size:${V?78:74}px;font-weight:900;line-height:1.08;letter-spacing:-2px;color:${th.fg};">
          ${splitHeadline(sc.headline, th.accent, u)}
        </div>
        <div style="width:${barW}%;height:5px;background:linear-gradient(90deg,${th.accent},${hexA(th.accent,0.15)});"></div>
        <!-- Architectural mini studio frame fills 9:16 composition cleanly -->
        <div class="paper-card" style="width:100%;padding:${V?34:28}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
          display:flex;flex-direction:column;gap:${V?24:18}px;transform:translateY(${((1-sp)*28).toFixed(1)}px);">
          <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1.5px solid ${th.border};padding-bottom:14px;">
            <span style="font-size:${V?22:18}px;font-weight:800;letter-spacing:1.2px;color:${th.muted};">BẢN DỰNG CHUYỂN ĐỘNG · 30 FPS</span>
            <span style="font-size:${V?22:18}px;font-weight:800;color:${th.accent2};">● SẴN SÀNG</span>
          </div>
          <div style="display:grid;grid-template-columns:1.25fr 1fr;gap:18px;align-items:stretch;">
            <div style="border-radius:14px;padding:24px;background:${th.bg};border:1.5px solid ${th.border};display:flex;flex-direction:column;justify-content:space-between;min-height:${V?230:170}px;">
              <div style="font-size:${V?20:17}px;font-weight:700;color:${th.muted};letter-spacing:1px;">HIỆU NĂNG XUẤT</div>
              <div class="tabular" style="font-size:${V?68:56}px;font-weight:900;color:${th.accent};line-height:1;">${rollMetric(sc.metric || '150K', u*1.7)}</div>
              <div style="height:8px;border-radius:99px;background:${th.border};overflow:hidden;">
                <div style="height:100%;width:${Math.round(eOut(u*1.6)*88)}%;background:${th.accent};"></div>
              </div>
            </div>
            <div style="display:flex;flex-direction:column;gap:12px;">
              ${chips.slice(0,3).map((c, idx) => {
                const cu = eOut(u*2.4 - idx*0.18);
                return `<div style="flex:1;border-radius:12px;padding:14px 18px;background:${th.bg};border:1.5px solid ${idx===0?th.accent:th.border};
                  display:flex;align-items:center;gap:12px;opacity:${c01(cu*1.4).toFixed(2)};transform:translateX(${((1-cu)*20).toFixed(1)}px);">
                  <span style="width:10px;height:10px;border-radius:2px;background:${idx===0?th.accent:th.accent2};flex-shrink:0;"></span>
                  <span style="font-size:${V?23:19}px;font-weight:700;color:${th.fg};">${esc(c)}</span>
                </div>`;
              }).join('')}
            </div>
          </div>
          <!-- Mini timeline track -->
          <div style="display:flex;gap:8px;align-items:center;">
            ${[0.24,0.18,0.28,0.16,0.14].map((w, idx) => {
              const active = u * 5 > idx;
              return `<div style="flex:${w};height:16px;border-radius:4px;background:${active ? (idx===0||idx===2?th.accent:th.accent2) : th.border};opacity:${active?'0.9':'0.45'};"></div>`;
            }).join('')}
          </div>
        </div>
      </div>`;
  }

  // 2. CAMERA 3D STAGE — 2.5D Product Dashboard + Animated Vector Cursor & Click Ripple
  if (arch === 'camera_3d_stage') {
    const rotY = (-9 + eOut(u) * 14).toFixed(2);
    const rotX = (9 - eOut(u) * 7).toFixed(2);
    const curX = (22 + eIO(c01((u - 0.12) / 0.52)) * 52).toFixed(1);
    const curY = (68 - eIO(c01((u - 0.12) / 0.52)) * 28).toFixed(1);
    const clickP = c01((u - 0.64) / 0.24);
    const activeCard = u > 0.62 ? 1 : 0;
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;flex-direction:column;gap:14px;">
          ${eyebrow}
          <div style="font-size:${V?62:56}px;font-weight:900;line-height:1.1;letter-spacing:-1.4px;color:${th.fg};">
            ${splitHeadline(sc.headline, th.accent, u)}
          </div>
        </div>
        <div style="transform:rotateY(${rotY}deg) rotateX(${rotX}deg);transform-style:preserve-3d;">
          <div class="paper-card" style="position:relative;overflow:hidden;background:${th.surface};border-color:${th.border};box-shadow:${sh};padding:${V?26:22}px;">
            <div style="display:flex;justify-content:space-between;align-items:center;padding-bottom:14px;margin-bottom:18px;border-bottom:1.5px solid ${th.border};">
              <div style="display:flex;align-items:center;gap:10px;">
                <span style="width:12px;height:12px;border-radius:2px;background:${th.accent};"></span>
                <span style="font-size:${V?21:18}px;font-weight:800;color:${th.fg};letter-spacing:0.6px;">${esc(D.meta.brand || 'STUDIO PRO')} WORKSPACE</span>
              </div>
              <span class="tabular" style="font-size:${V?22:18}px;font-weight:800;color:${th.accent};">${rollMetric(sc.metric || '30 FPS', u*1.8)}</span>
            </div>
            <div style="display:grid;grid-template-columns:${V?'1fr':'170px 1fr'};gap:18px;">
              ${V ? '' : `<div style="display:flex;flex-direction:column;gap:10px;border-right:1.5px solid ${th.border};padding-right:14px;">
                ${['Tổng quan','Phân cảnh','Giọng đọc','Xuất 1080p'].map((nm,i)=>`<div style="padding:10px 12px;border-radius:8px;font-size:16px;font-weight:700;background:${i===1?hexA(th.accent,0.16):'transparent'};color:${i===1?th.accent:th.muted};">${nm}</div>`).join('')}
              </div>`}
              <div style="display:flex;flex-direction:column;gap:16px;">
                <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;">
                  ${[['CẢNH','150K'],['TỐC ĐỘ','10×'],['XUẤT','1080p']].map(([lbl,val],idx)=>`
                    <div style="padding:${V?'16px 14px':'12px 14px'};border-radius:12px;background:${th.bg};border:1.5px solid ${idx===activeCard?th.accent:th.border};">
                      <div style="font-size:${V?17:14}px;font-weight:700;color:${th.muted};">${lbl}</div>
                      <div class="tabular" style="font-size:${V?34:28}px;font-weight:900;color:${idx===activeCard?th.accent:th.fg};margin-top:4px;">${val}</div>
                    </div>`).join('')}
                </div>
                <div style="display:flex;flex-direction:column;gap:10px;">
                  ${chips.slice(0,3).map((c,idx)=>`
                    <div style="padding:${V?'16px 20px':'13px 18px'};border-radius:12px;background:${idx===activeCard?hexA(th.accent,0.12):th.bg};
                      border:1.5px solid ${idx===activeCard?th.accent:th.border};display:flex;justify-content:space-between;align-items:center;">
                      <span style="font-size:${V?25:20}px;font-weight:700;color:${th.fg};">${esc(c)}</span>
                      <span style="width:92px;height:8px;border-radius:99px;background:${th.border};overflow:hidden;">
                        <span style="display:block;height:100%;width:${Math.round(eOut(u*1.8-idx*0.1)*95)}%;background:${idx===activeCard?th.accent:th.accent2};"></span>
                      </span>
                    </div>`).join('')}
                </div>
              </div>
            </div>
            <!-- Vector animated cursor & click ring -->
            <div style="position:absolute;left:${curX}%;top:${curY}%;pointer-events:none;z-index:5;">
              ${clickP > 0 ? `<div style="position:absolute;left:-28px;top:-28px;width:56px;height:56px;border-radius:999px;border:3px solid ${th.accent};transform:scale(${(0.3+clickP*1.4).toFixed(2)});opacity:${(1-clickP).toFixed(2)};"></div>` : ''}
              <svg width="38" height="44" viewBox="0 0 28 34" fill="none" style="filter:drop-shadow(0 6px 10px rgba(0,0,0,0.35));">
                <path d="M3 2L24 17L14 19L10 31L3 2Z" fill="${th.fg}" stroke="${th.surface}" stroke-width="2.2"/>
              </svg>
            </div>
          </div>
        </div>
      </div>`;
  }

  // 3. UI CARD DECK — Deck-Deal Accelerating Stacked Feature Cards
  if (arch === 'ui_card_deck') {
    const cards = chips.slice(0, 4);
    const listHtml = cards.map((c, idx) => {
      const start = idx * 0.11;
      const du = spring((u - start) / 0.44);
      const tx = (idx % 2 === 0 ? -1 : 1) * (1 - du) * 90;
      const ty = (1 - du) * 60;
      const rot = (idx % 2 === 0 ? -2.2 : 2.2) * (1 - du);
      return `
        <div class="paper-card" style="background:${th.surface};border-color:${idx===0?th.accent:th.border};box-shadow:${sh};
          padding:${V?'28px 30px':'22px 26px'};display:flex;align-items:center;gap:22px;
          transform:translate(${tx.toFixed(1)}px,${ty.toFixed(1)}px) rotate(${rot.toFixed(2)}deg);
          opacity:${c01(du*1.5).toFixed(2)};">
          <div class="tabular" style="width:${V?68:58}px;height:${V?68:58}px;border-radius:14px;flex-shrink:0;
            background:${idx===0?th.accent:hexA(th.accent2,0.16)};color:${idx===0?'#fff':th.accent2};
            display:flex;align-items:center;justify-content:center;font-size:${V?30:24}px;font-weight:900;">0${idx+1}</div>
          <div style="flex:1;">
            <div style="font-size:${V?32:26}px;font-weight:800;color:${th.fg};">${esc(c)}</div>
            <div style="margin-top:8px;height:6px;width:100%;border-radius:99px;background:${th.border};overflow:hidden;">
              <div style="height:100%;width:${Math.round(eOut(u*1.8-idx*0.14)*(92-idx*10))}%;background:${idx===0?th.accent:th.accent2};"></div>
            </div>
          </div>
          <div style="font-size:${V?24:20}px;font-weight:800;color:${th.accent};">→</div>
        </div>`;
    }).join('');
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;">
          <div style="display:flex;flex-direction:column;gap:14px;flex:1;">
            ${eyebrow}
            <div style="font-size:${V?60:54}px;font-weight:900;line-height:1.1;letter-spacing:-1.4px;color:${th.fg};">
              ${splitHeadline(sc.headline, th.accent, u)}
            </div>
          </div>
          ${sc.metric ? `<div class="tabular" style="font-size:${V?48:42}px;font-weight:900;color:${th.accent};white-space:nowrap;">${rollMetric(sc.metric, u*1.8)}</div>` : ''}
        </div>
        <div style="display:flex;flex-direction:column;gap:${V?18:14}px;">${listHtml}</div>
      </div>`;
  }

  // 4. DATA METRICS — Publication-Grade Animated SVG Area + Line Chart
  if (arch === 'data_metrics') {
    const cw = 820, ch = V ? 390 : 300;
    const pts = [[0,0.82],[0.16,0.74],[0.34,0.58],[0.52,0.44],[0.70,0.28],[0.86,0.22],[1.0,0.10]];
    const toXY = ([px,py]) => [36 + px*(cw-72), 26 + py*(ch-66)];
    const coords = pts.map(toXY);
    const lineD = coords.map((c,i) => (i===0?'M':'L') + c[0].toFixed(1) + ' ' + c[1].toFixed(1)).join(' ');
    const areaD = lineD + ` L${coords[coords.length-1][0].toFixed(1)} ${ch-36} L${coords[0][0].toFixed(1)} ${ch-36} Z`;
    const drawP = eOut(u * 1.45);
    const segLen = 1250;
    const dashOff = (segLen * (1 - drawP)).toFixed(1);
    const focusIdx = Math.min(coords.length - 1, Math.floor(drawP * (coords.length - 0.01)));
    const fx = coords[focusIdx][0].toFixed(1), fy = coords[focusIdx][1].toFixed(1);
    return `
      <div class="paper-card" style="width:100%;padding:${V?44:38}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
        display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;">
          <div style="display:flex;flex-direction:column;gap:10px;flex:1;">
            ${eyebrow}
            <div style="font-size:${V?54:48}px;font-weight:900;line-height:1.12;letter-spacing:-1.2px;color:${th.fg};">${esc(sc.headline)}</div>
          </div>
          <div style="text-align:right;flex-shrink:0;">
            <div class="tabular" style="font-size:${V?68:60}px;font-weight:900;color:${th.accent};line-height:1;">${rollMetric(sc.metric || '+184%', u*1.5)}</div>
            <div style="font-size:${V?20:17}px;font-weight:800;color:${th.accent2};margin-top:6px;">▲ TĂNG TRƯỞNG</div>
          </div>
        </div>
        <div style="width:100%;border-radius:16px;background:${th.bg};border:1.5px solid ${th.border};padding:18px 14px 8px;">
          <svg viewBox="0 0 ${cw} ${ch}" width="100%" style="display:block;overflow:visible;">
            <defs>
              <linearGradient id="ag" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="${th.accent}" stop-opacity="0.34"/>
                <stop offset="100%" stop-color="${th.accent}" stop-opacity="0.02"/>
              </linearGradient>
            </defs>
            ${[0.2,0.4,0.6,0.8].map(r=>`<line x1="36" y1="${(26+r*(ch-66)).toFixed(1)}" x2="${cw-36}" y2="${(26+r*(ch-66)).toFixed(1)}" stroke="${th.border}" stroke-dasharray="6 8" stroke-width="1.5"/>`).join('')}
            <path d="${areaD}" fill="url(#ag)" opacity="${drawP.toFixed(2)}"/>
            <path d="${lineD}" fill="none" stroke="${th.accent}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"
              stroke-dasharray="${segLen}" stroke-dashoffset="${dashOff}"/>
            <line x1="${fx}" y1="${fy}" x2="${fx}" y2="${ch-36}" stroke="${th.accent2}" stroke-dasharray="5 5" stroke-width="2"/>
            <circle cx="${fx}" cy="${fy}" r="12" fill="${th.surface}" stroke="${th.accent}" stroke-width="5"/>
            ${['T1','T2','T3','T4','T5','T6','T7'].map((lb,i)=>`<text x="${coords[i][0].toFixed(1)}" y="${ch-10}" text-anchor="middle" fill="${th.muted}" font-size="20" font-weight="700">${lb}</text>`).join('')}
          </svg>
        </div>
        ${chipStrip('flex-start')}
      </div>`;
  }

  // 5. BEFORE / AFTER — Architectural Split Curtain Comparison (sweeps cleanly & settles at 50/50)
  if (arch === 'before_after') {
    const splitPct = Math.round(eIO(c01((u - 0.05) / 0.50)) * 28 + 22);
    const leftLabel = chips[0] || 'Cắt ghép thủ công · 4 giờ';
    const rightLabel = chips[1] || 'ShotCraft tự động · 5 phút';
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?28:22}px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          ${eyebrow}
          ${sc.metric ? `<div class="tabular" style="font-size:${V?42:36}px;font-weight:900;color:${th.accent};">${esc(sc.metric)}</div>` : ''}
        </div>
        <div style="font-size:${V?60:54}px;font-weight:900;line-height:1.1;letter-spacing:-1.4px;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div class="paper-card" style="position:relative;height:${V?500:360}px;overflow:hidden;background:${th.surface};border-color:${th.border};box-shadow:${sh};">
          <!-- RIGHT (AFTER) -->
          <div style="position:absolute;inset:0;padding:38px 36px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-end;text-align:right;
            background:linear-gradient(135deg, ${th.surface} 0%, ${hexA(th.accent2, 0.14)} 100%);">
            <div style="padding:8px 16px;border-radius:6px;background:${th.accent2};color:#fff;font-size:${V?20:17}px;font-weight:800;letter-spacing:1.1px;">SAU KHI TỐI ƯU</div>
            <div style="font-size:${V?34:30}px;font-weight:900;color:${th.fg};max-width:41%;line-height:1.22;">${esc(rightLabel)}</div>
            <div style="height:98px;display:grid;grid-template-columns:repeat(3,76px);align-content:end;gap:10px;">
              ${[1,2,3,4,5,6].map(()=>`<div style="height:44px;border-radius:8px;background:${hexA(th.accent2,0.28)};border:1.5px solid ${th.accent2};"></div>`).join('')}
            </div>
          </div>
          <!-- LEFT (BEFORE) -->
          <div style="position:absolute;inset:0;clip-path:inset(0 ${100-splitPct}% 0 0);padding:38px 36px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;text-align:left;
            background:${th.bg2};">
            <div style="padding:8px 16px;border-radius:6px;background:${th.border};color:${th.muted};font-size:${V?20:17}px;font-weight:800;letter-spacing:1.1px;">TRƯỚC ĐÂY</div>
            <div style="font-size:${V?34:30}px;font-weight:900;color:${th.muted};max-width:41%;line-height:1.22;">${esc(leftLabel)}</div>
            <div style="height:98px;display:flex;gap:12px;align-items:flex-end;">
              <div style="width:82px;height:66px;border-radius:8px;background:${hexA(th.fg,0.12)};transform:rotate(-8deg);"></div>
              <div style="width:70px;height:40px;border-radius:8px;background:${hexA(th.fg,0.10)};transform:rotate(12deg);"></div>
              <div style="width:90px;height:52px;border-radius:8px;background:${hexA(th.fg,0.14)};transform:rotate(-5deg);"></div>
            </div>
          </div>
          <!-- Divider handle -->
          <div style="position:absolute;top:0;bottom:0;left:${splitPct}%;width:5px;background:${th.accent};transform:translateX(-2.5px);">
            <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:60px;height:60px;border-radius:999px;
              background:${th.accent};color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:900;box-shadow:0 10px 28px rgba(0,0,0,0.3);">↔</div>
          </div>
        </div>
        ${chips.length > 2 ? `<div style="display:flex;flex-wrap:wrap;gap:12px;">${chips.slice(2).map((c, idx) => `<div style="display:inline-flex;align-items:center;gap:9px;padding:${V?'11px 22px':'9px 18px'};border-radius:8px;background:${th.surface};color:${th.fg};border:1.5px solid ${th.border};font-size:${V?24:20}px;font-weight:700;"><span style="font-size:${V?18:15}px;opacity:0.7;">0${idx+3}</span><span>${esc(c)}</span></div>`).join('')}</div>` : ''}
      </div>`;
  }

  // 6. GAUGE RING — Precision SVG Radial Dial + Graduation Ticks
  if (arch === 'gauge_ring') {
    const mMatch = String(sc.metric || '84').match(/(\d+(?:\.\d+)?)/);
    const pctTarget = mMatch ? Math.min(100, Math.max(8, parseFloat(mMatch[1]))) : 84;
    const curPct = pctTarget * eOut(u * 1.5);
    const circ = 2 * Math.PI * 134;
    const off = circ * (1 - curPct / 100);
    const ticks = Array.from({length: 24}, (_, i) => {
      const ang = (i * 15) * Math.PI / 180;
      const x1 = 170 + Math.cos(ang)*156, y1 = 170 + Math.sin(ang)*156;
      const x2 = 170 + Math.cos(ang)*(i%3===0?144:149), y2 = 170 + Math.sin(ang)*(i%3===0?144:149);
      return `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${th.muted}" stroke-width="${i%3===0?3:1.5}" opacity="0.5"/>`;
    }).join('');
    return `
      <div class="paper-card" style="width:100%;padding:${V?52:44}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
        display:flex;flex-direction:column;align-items:center;text-align:center;gap:${V?28:20}px;">
        ${eyebrow}
        <div style="font-size:${V?56:48}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div style="position:relative;width:340px;height:340px;display:flex;align-items:center;justify-content:center;">
          <svg width="340" height="340">
            ${ticks}
            <circle cx="170" cy="170" r="134" fill="none" stroke="${th.border}" stroke-width="20"/>
            <circle cx="170" cy="170" r="134" fill="none" stroke="${th.accent}" stroke-width="20" stroke-linecap="round"
              stroke-dasharray="${circ.toFixed(1)}" stroke-dashoffset="${off.toFixed(1)}" transform="rotate(-90 170 170)"/>
          </svg>
          <div style="position:absolute;text-align:center;">
            <div class="tabular" style="font-size:80px;font-weight:900;color:${th.fg};line-height:1;">${Math.round(curPct)}%</div>
            <div style="font-size:19px;font-weight:800;letter-spacing:1.4px;color:${th.accent};margin-top:8px;">CHỈ SỐ ĐO</div>
          </div>
        </div>
        ${chipStrip('center')}
      </div>`;
  }

  // 7. TIMELINE TRACK — Continuous Animated Spine + Milestone Cards
  if (arch === 'timeline_track') {
    const items = chips.slice(0, 4);
    const spineP = eOut(u * 1.45);
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${eyebrow}${sc.metric?`<span class="tabular" style="font-size:${V?34:28}px;font-weight:900;color:${th.accent};">${esc(sc.metric)}</span>`:''}</div>
        <div style="font-size:${V?58:52}px;font-weight:900;line-height:1.1;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div style="position:relative;display:flex;flex-direction:column;gap:${V?22:16}px;padding-left:66px;">
          <div style="position:absolute;left:22px;top:14px;bottom:14px;width:4px;background:${th.border};border-radius:99px;"></div>
          <div style="position:absolute;left:22px;top:14px;height:${Math.round(spineP*92)}%;width:4px;background:${th.accent};border-radius:99px;"></div>
          ${items.map((txt, idx) => {
            const on = spineP >= (idx / Math.max(1, items.length)) * 0.85;
            const nu = spring((u * 2.2) - idx * 0.16);
            return `<div style="position:relative;transform:translateX(${((1-nu)*28).toFixed(1)}px);opacity:${c01(nu*1.5).toFixed(2)};">
              <div style="position:absolute;left:-58px;top:50%;transform:translateY(-50%);width:30px;height:30px;border-radius:999px;
                background:${on?th.accent:th.surface};border:3px solid ${on?th.accent:th.border};"></div>
              <div class="paper-card" style="padding:${V?'24px 28px':'18px 24px'};background:${th.surface};border-color:${on?th.accent:th.border};box-shadow:${sh};
                display:flex;justify-content:space-between;align-items:center;">
                <span style="font-size:${V?30:25}px;font-weight:800;color:${th.fg};">${esc(txt)}</span>
                <span class="tabular" style="font-size:${V?22:18}px;font-weight:800;color:${on?th.accent:th.muted};">BƯỚC 0${idx+1}</span>
              </div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
  }

  // 8. INTERACTION LIVE — 36-Bar Symmetric Audio Waveform + Live Dictation Bar
  if (arch === 'interaction_live') {
    const bars = Array.from({length: 36}, (_, idx) => {
      const center = 1 - Math.abs(idx - 17.5) / 18;
      const w = Math.abs(Math.sin(t * 9.5 + idx * 0.55));
      const h = Math.round(18 + (pulse * 130 + w * 70) * (0.35 + center * 0.65));
      return `<div style="flex:1;height:${Math.min(200, h)}px;border-radius:99px;background:${idx%2===0?th.accent:th.fg};opacity:${(0.45 + center*0.55).toFixed(2)};"></div>`;
    }).join('');
    return `
      <div class="paper-card" style="width:100%;padding:${V?52:44}px;background:${th.surface};border-color:${th.border};box-shadow:${sh};
        display:flex;flex-direction:column;align-items:center;text-align:center;gap:${V?28:22}px;">
        ${eyebrow}
        <div style="font-size:${V?58:52}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div style="width:100%;height:${V?240:190}px;display:flex;align-items:center;gap:6px;padding:0 26px;border-radius:16px;background:${th.bg};border:1.5px solid ${th.border};">${bars}</div>
        <div style="width:100%;padding:16px 24px;border-radius:999px;background:${th.bg};border:1.5px solid ${th.accent};
          display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:${V?24:20}px;font-weight:700;color:${th.fg};">● Đang đồng bộ ngữ điệu & cảm xúc...</span>
          <span class="tabular" style="font-size:${V?22:18}px;font-weight:800;color:${th.accent};">${esc(sc.metric || '100% 0Đ')}</span>
        </div>
        ${chipStrip('center')}
      </div>`;
  }

  // 9. KINETIC TYPO — Signature Ink Press Paper Title Card
  if (arch === 'kinetic_typo') {
    const brushW = Math.round(eOut(c01((u - 0.16) / 0.55)) * 100);
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?30:22}px;align-items:flex-start;padding:${V?'20px 8px':'12px 24px'};">
        <div style="width:100%;height:2px;background:${th.border};"></div>
        ${eyebrow}
        <div style="font-size:${V?84:76}px;font-weight:900;line-height:1.06;letter-spacing:-2.4px;color:${th.fg};">
          ${splitHeadline(sc.headline, th.accent, u)}
        </div>
        <svg width="100%" height="26" viewBox="0 0 800 26" preserveAspectRatio="none">
          <path d="M4 16 Q220 4 440 16 T796 12" fill="none" stroke="${th.accent}" stroke-width="10" stroke-linecap="round"
            stroke-dasharray="840" stroke-dashoffset="${Math.round(840*(1-brushW/100))}"/>
        </svg>
        <div style="display:flex;align-items:center;gap:24px;">
          ${sc.metric ? `<div class="tabular" style="font-size:${V?56:48}px;font-weight:900;color:${th.accent};">${rollMetric(sc.metric, u*1.7)}</div>` : ''}
          <div style="flex:1;">${chipStrip('flex-start')}</div>
        </div>
        <div style="width:100%;height:2px;background:${th.border};"></div>
      </div>`;
  }

  // 10. RHYTHM GRID — Swiss 2x2 Bento Showcase
  if (arch === 'rhythm_grid') {
    const tiles = [
      { k: 'CHỈ SỐ', v: sc.metric || '4×', bg: th.accent, fg: '#fff', sub: 'Hiệu suất vượt trội' },
      { k: 'BỐ CỤC 01', v: chips[0] || 'Nhịp nhanh', bg: th.surface, fg: th.fg, sub: 'Chuyển cảnh dứt khoát' },
      { k: 'BỐ CỤC 02', v: chips[1] || 'Chữ rõ nét', bg: th.surface, fg: th.fg, sub: 'Tối ưu màn hình nhỏ' },
      { k: 'BỐ CỤC 03', v: chips[2] || 'Đồng bộ nhạc', bg: th.bg2, fg: th.accent2, sub: 'Khớp từng điểm rơi' },
    ];
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?26:20}px;">
        ${eyebrow}
        <div style="font-size:${V?58:52}px;font-weight:900;line-height:1.1;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:${V?20:16}px;">
          ${tiles.map((tl, idx) => {
            const gu = spring((u - idx * 0.08) / 0.42);
            return `<div class="paper-card" style="background:${tl.bg};border-color:${idx===0?th.accent:th.border};box-shadow:${sh};
              padding:${V?'36px 28px':'28px 24px'};min-height:${V?240:185}px;display:flex;flex-direction:column;justify-content:space-between;
              transform:scale(${(0.88+0.12*gu).toFixed(3)});opacity:${c01(gu*1.5).toFixed(2)};">
              <div style="font-size:${V?19:16}px;font-weight:800;letter-spacing:1.4px;color:${idx===0?'rgba(255,255,255,0.8)':th.muted};">${tl.k}</div>
              <div class="tabular" style="font-size:${V?(idx===0?64:36):(idx===0?56:32)}px;font-weight:900;color:${tl.fg};line-height:1.12;">${esc(tl.v)}</div>
              <div style="font-size:${V?21:18}px;font-weight:600;color:${idx===0?'rgba(255,255,255,0.86)':th.muted};">${tl.sub}</div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
  }

  // 11. TERMINAL CODE — Authentic Multi-Line Render Pipeline Console
  if (arch === 'terminal_code') {
    const lines = [
      `$ studio render --shot ${sc.shot_id} --fps 30`,
      `✓ Đang nạp bảng màu: ${sc.theme_id}`,
      `✓ Tách nhịp giọng đọc & chuẩn hóa phát âm`,
      `✓ Xuất video 1080p H.264 yuv420p (bt709)`,
    ];
    const vis = Math.max(1, Math.min(lines.length, Math.ceil(eOut(u * 1.6) * lines.length)));
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?24:18}px;">
        ${eyebrow}
        <div style="font-size:${V?56:50}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div class="paper-card" style="background:#141413;border:2px solid #3A3832;box-shadow:${sh};padding:${V?36:30}px;font-family:Consolas,monospace;">
          <div style="font-size:18px;color:#A39E93;margin-bottom:18px;padding-bottom:12px;border-bottom:1px solid #2E2C27;display:flex;justify-content:space-between;">
            <span>STUDIO CLI · BUILD</span><span style="color:${th.accent};">RUNNING</span>
          </div>
          <div style="display:flex;flex-direction:column;gap:14px;">
            ${lines.slice(0, vis).map((ln, idx) => `<div style="font-size:${V?24:21}px;color:${idx===0?'#F4F1EA':'#4ADE80'};line-height:1.45;">${esc(ln)}</div>`).join('')}
          </div>
          <div style="margin-top:24px;height:10px;border-radius:99px;background:#262420;overflow:hidden;">
            <div style="height:100%;width:${Math.round(eOut(u*1.4)*100)}%;background:${th.accent};"></div>
          </div>
        </div>
      </div>`;
  }

  // 12. FX HUD STAGE — Architectural Viewfinder Spec Sheet
  if (arch === 'fx_hud_stage') {
    const scanY = Math.round(eIO(u) * 92);
    return `
      <div class="paper-card" style="width:100%;padding:${V?54:44}px;background:${th.surface};border-color:${th.accent};box-shadow:${sh};position:relative;overflow:hidden;
        display:flex;flex-direction:column;gap:${V?28:22}px;">
        <div style="position:absolute;left:0;right:0;top:${scanY}%;height:3px;background:${th.accent};opacity:0.75;"></div>
        <div style="display:flex;justify-content:space-between;align-items:center;">
          ${eyebrow}
          <span class="tabular" style="font-size:${V?20:17}px;font-weight:700;color:${th.muted};">REC · 30.00 FPS</span>
        </div>
        <div style="font-size:${V?62:56}px;font-weight:900;line-height:1.1;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        ${sc.metric ? `<div class="tabular" style="font-size:${V?72:64}px;font-weight:900;color:${th.accent};">${rollMetric(sc.metric, u*1.6)}</div>` : ''}
        ${chipStrip('flex-start')}
      </div>`;
  }

  // 13. DIALOGUE CHAT — Editorial 2-Speaker Stage with Monogram Avatars & Live Bars
  if (arch === 'dialogue_chat') {
    const turns = (sc.turns && sc.turns.length ? sc.turns : [{speaker:'A',clean:sc.clean_say}]).slice(0, 3);
    const activeTurnIdx = turns.length >= 2 ? Math.min(turns.length - 1, Math.floor(u * turns.length)) : 0;
    return `
      <div style="width:100%;display:flex;flex-direction:column;gap:${V?24:18}px;">
        <div style="display:flex;justify-content:space-between;align-items:center;">${eyebrow}${sc.metric?`<span class="tabular" style="font-size:${V?30:26}px;font-weight:900;color:${th.accent};">${esc(sc.metric)}</span>`:''}</div>
        <div style="font-size:${V?54:48}px;font-weight:900;line-height:1.12;color:${th.fg};">${splitHeadline(sc.headline, th.accent, u)}</div>
        <div style="display:flex;flex-direction:column;gap:16px;">
          ${turns.map((tr, idx) => {
            const isR = idx % 2 === 1;
            const act = idx === activeTurnIdx;
            const bu = spring((u * 2.4) - idx * 0.22);
            const init = (tr.speaker || 'S').slice(0, 1).toUpperCase();
            return `<div style="display:flex;flex-direction:${isR?'row-reverse':'row'};align-items:flex-start;gap:14px;
              transform:translateY(${((1-bu)*28).toFixed(1)}px);opacity:${c01(bu*1.5).toFixed(2)};">
              <div style="width:58px;height:58px;border-radius:999px;flex-shrink:0;background:${isR?th.accent2:th.accent};color:#fff;
                display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:900;">${esc(init)}</div>
              <div class="paper-card" style="flex:1;padding:20px 26px;background:${th.surface};border-color:${act?(isR?th.accent2:th.accent):th.border};box-shadow:${sh};">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                  <span style="font-size:21px;font-weight:800;color:${isR?th.accent2:th.accent};">${esc(tr.speaker || 'Người dẫn')}</span>
                  ${act ? `<span style="display:inline-flex;gap:3px;align-items:flex-end;height:18px;">
                    ${[0.5,0.9,0.6,1.0].map((m,k)=>`<span style="width:4px;height:${Math.round(5+pulse*13*m+Math.abs(Math.sin(t*12+k))*6)}px;background:${isR?th.accent2:th.accent};border-radius:2px;"></span>`).join('')}
                  </span>` : ''}
                </div>
                <div style="font-size:${V?29:24}px;font-weight:600;line-height:1.38;color:${th.fg};">${esc(tr.clean)}</div>
              </div>
            </div>`;
          }).join('')}
        </div>
      </div>`;
  }

  // 14. OUTRO LOCKUP — Frame-Chisel SVG Mark Stroke Draw + Wordmark Hold
  const logoDraw = Math.round(110 * (1 - eOut(u * 2.2)));
  return `
    <div style="width:100%;display:flex;flex-direction:column;align-items:center;text-align:center;gap:${V?32:24}px;">
      <svg width="118" height="118" viewBox="0 0 36 36" fill="none">
        <path d="M6 14V6H24M30 22V30H12" stroke="${th.fg}" stroke-width="2.6" stroke-linecap="square"
          stroke-dasharray="110" stroke-dashoffset="${logoDraw}"/>
        <path d="M24 6L30 12V19L19 30H12L24 6Z" fill="${th.accent}" opacity="${eOut(u*2.4).toFixed(2)}"/>
      </svg>
      <div style="font-size:${V?28:24}px;font-weight:800;letter-spacing:4px;color:${th.muted};text-transform:uppercase;">${esc(D.meta.brand || 'STUDIO PRO')}</div>
      <div style="font-size:${V?72:66}px;font-weight:900;line-height:1.1;letter-spacing:-1.8px;color:${th.fg};max-width:94%;">
        ${splitHeadline(sc.headline, th.accent, u)}
      </div>
      <div style="padding:${V?'20px 44px':'16px 38px'};border-radius:10px;background:${th.accent};color:#fff;
        font-size:${V?30:26}px;font-weight:800;letter-spacing:0.6px;transform:scale(${(0.92+0.08*sp).toFixed(3)});">
        ${esc(sc.metric || 'TRẢI NGHIỆM NGAY')} →
      </div>
      ${chipStrip('center')}
    </div>`;
}

function buildChunkedCaption(turn, localU, th) {
  const words = String(turn.clean || '').trim().split(/\s+/).filter(Boolean);
  if (!words.length) return '';
  const chunkSize = V ? 7 : 10;
  const totalWords = words.length;
  const curWordIdx = Math.min(totalWords - 1, Math.floor(c01(localU) * totalWords));
  const cIdx = Math.floor(curWordIdx / chunkSize);
  const start = cIdx * chunkSize;
  const slice = words.slice(start, start + chunkSize);
  const prefix = turn.speaker ? `<span class="cap-speaker" style="background:${th.accent};">${esc(turn.speaker)}</span>` : '';
  return prefix + slice.map((w, j) => {
    const abs = start + j;
    const isAct = abs === curWordIdx;
    return `<span style="color:${isAct ? th.accent : '#FAF8F3'};">${esc(w)}</span>`;
  }).join(' ');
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
  const sp = spring(local / 0.78);
  const fIdx = Math.min(D.env.length - 1, Math.max(0, Math.floor(t * D.fps)));
  const pulse = D.env[fIdx] || 0;

  // Timeline progress bar & editorial chrome colors
  tlBar.style.width = `${(c01(t / Math.max(0.1, TOTAL_DUR)) * 100).toFixed(2)}%`;
  tlBar.style.background = th.accent;
  mastBrand.style.color = th.fg;
  mastCounter.style.color = th.muted;
  mastCounter.textContent = `${String(si + 1).padStart(2, '0')} / ${String(scenes.length).padStart(2, '0')}`;
  mastRule.style.background = th.border;
  chiselFrame.setAttribute('stroke', th.fg);
  chiselCut.setAttribute('fill', th.accent);
  document.querySelectorAll('.reg-tick').forEach(el => { el.style.borderColor = th.fg; });

  applyBackground(th, sc.bg_id || 'grid_drift', t, u);

  // Smooth inter-scene transition (first 0.30s)
  const trU = c01(local / 0.30);
  const trType = sc.transition || 'whip_pan';
  let wrapTx = '';
  let clip = 'none';
  let op = 1;
  flashEl.style.opacity = '0';

  if (si > 0 && trU < 1) {
    if (trType === 'whip_pan') {
      wrapTx = `translateX(${((1 - eOut(trU)) * (V ? 220 : 360)).toFixed(1)}px) `;
      op = 0.25 + 0.75 * eOut(trU);
    } else if (trType === 'iris_circle') {
      clip = `circle(${(22 + eOut(trU) * 108).toFixed(1)}% at 50% 50%)`;
    } else if (trType === 'card_flip') {
      wrapTx = `perspective(1400px) rotateY(${((1 - eOut(trU)) * 62).toFixed(1)}deg) `;
      op = 0.35 + 0.65 * eOut(trU);
    } else if (trType === 'mask_wipe') {
      clip = `inset(0 ${((1 - eOut(trU)) * 100).toFixed(1)}% 0 0)`;
    } else if (trType === 'flash_cut') {
      flashEl.style.opacity = String(((1 - trU) * 0.58).toFixed(3));
    }
  }

  // Subtle camera motion (10 styles)
  const mot = sc.motion_id || 'steady_editorial';
  if (mot === 'smooth_glide') wrapTx += `translateY(${((1 - eOut(u*1.8)) * 26).toFixed(1)}px)`;
  else if (mot === 'tilt_3d_left') wrapTx += `perspective(1500px) rotateY(${(-6 + u*9).toFixed(2)}deg)`;
  else if (mot === 'tilt_3d_right') wrapTx += `perspective(1500px) rotateY(${(6 - u*9).toFixed(2)}deg)`;
  else if (mot === 'zoom_push') wrapTx += `scale(${(0.97 + eOut(u)*0.05).toFixed(3)})`;
  else if (mot === 'zoom_pull') wrapTx += `scale(${(1.04 - eOut(u)*0.04).toFixed(3)})`;
  else if (mot === 'orbit_float') wrapTx += `translateY(${(Math.sin(t*1.6)*8).toFixed(1)}px)`;
  else if (mot === 'snap_elastic') wrapTx += `scale(${(0.96 + 0.04*sp).toFixed(3)})`;
  else if (mot === 'ken_burns') wrapTx += `scale(${(1.0 + u*0.045).toFixed(3)})`;
  else if (mot === 'spring_punch') wrapTx += `scale(${(0.97 + 0.03*sp).toFixed(3)})`;

  wrapEl.style.transform = wrapTx.trim() || 'none';
  wrapEl.style.clipPath = clip;
  wrapEl.style.opacity = op.toFixed(3);
  wrapEl.innerHTML = renderArch(sc, th, u, sp, pulse, t);

  // Word-chunked active-word caption (clean soft scrim, zero harsh borders)
  const turns = sc.turns || [];
  let activeTurn = turns[0] || { speaker: '', clean: sc.clean_say };
  let turnU = u;
  if (turns.length >= 2) {
    const idx = Math.min(turns.length - 1, Math.floor(u * turns.length));
    activeTurn = turns[idx];
    turnU = (u * turns.length) - idx;
  }
  const htmlCap = buildChunkedCaption(activeTurn, turnU, th);
  if (htmlCap) {
    capBox.style.display = 'inline-block';
    capBox.style.background = th.light ? 'rgba(20,19,17,0.88)' : 'rgba(12,12,10,0.82)';
    capBox.innerHTML = htmlCap;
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
