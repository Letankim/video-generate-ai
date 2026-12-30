# -*- coding: utf-8 -*-
"""Engine Bản Tin Truyền Hình Hiện Đại (`news/broadcast-modern`) &
Bản Tin Tài Liệu Báo Chí (`news/editorial-press-doc`) — port từ VideoPaint Studio.

Chạy: python engine/news_broadcast.py job.json out/
job.json = {
  "id": "...",
  "script": "...",
  "template_id": "news/broadcast-modern" | "news/editorial-press-doc",
  "color_theme": "navy_crimson" | "obsidian_amber" | "emerald_slate" | "indigo_cyan" | "burgundy_gold" | "royal_violet",
  "khung": "doc" | "ngang",
  "nhac": "tin_tuc",
  "nhac_vol": 45,
  "voice": "vina:Hải Đăng",
  "toc_do": 1.0,
  "auto_media": true,
  "show_brand": true,
  "_frames": [0, 30]   # tùy chọn test nhanh ảnh tĩnh
}
"""
from __future__ import annotations

import base64
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOC, 'ke_chuyen'))

import giong_tu_nhien as GTN  # noqa: E402
import media_fetcher as MF  # noqa: E402
import sketch_components as SC  # noqa: E402
import studio_sfx as SFX  # noqa: E402

SR = 44100
FPS = 24


def _find_ff() -> str:
    import shutil
    e = os.environ.get('FFMPEG')
    if e:
        return e
    if shutil.which('ffmpeg'):
        return 'ffmpeg'
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


FF = _find_ff()


def log(*a):
    print(*a, flush=True)


# 6 bảng màu bản quyền sạch cho Modern TV Breaking News (`news/broadcast-modern`)
BROADCAST_THEMES: dict[str, dict[str, str]] = {
    'navy_crimson': {
        'name': 'Broadcast Navy & Đỏ',
        'bg1': '#0a1f5c', 'bg2': '#040c24', 'spot': 'rgba(37,99,235,0.30)',
        'accent': '#e51923', 'accent_fg': '#ffffff', 'gold': '#f5b82e',
        'card_bg': '#ffffff', 'card_ink': '#0b1437', 'subbox_bg': 'rgba(6,20,56,0.92)',
        'globe': 'rgba(147,197,253,0.16)', 'sub_bg': 'rgba(6,16,44,0.92)',
    },
    'obsidian_amber': {
        'name': 'Tài Chính Đen & Vàng',
        'bg1': '#151a24', 'bg2': '#07090e', 'spot': 'rgba(245,158,11,0.20)',
        'accent': '#f59e0b', 'accent_fg': '#0b0f19', 'gold': '#fcd34d',
        'card_bg': '#ffffff', 'card_ink': '#0f172a', 'subbox_bg': 'rgba(17,24,39,0.94)',
        'globe': 'rgba(252,211,77,0.13)', 'sub_bg': 'rgba(12,16,24,0.94)',
    },
    'emerald_slate': {
        'name': 'Kinh Tế Xanh Ngọc',
        'bg1': '#072c26', 'bg2': '#03110f', 'spot': 'rgba(16,185,129,0.26)',
        'accent': '#059669', 'accent_fg': '#ffffff', 'gold': '#34d399',
        'card_bg': '#ffffff', 'card_ink': '#05241e', 'subbox_bg': 'rgba(5,30,26,0.92)',
        'globe': 'rgba(52,211,153,0.15)', 'sub_bg': 'rgba(4,24,20,0.92)',
    },
    'indigo_cyan': {
        'name': 'Công Nghệ Indigo & Cyan',
        'bg1': '#0e174a', 'bg2': '#05081d', 'spot': 'rgba(14,165,233,0.28)',
        'accent': '#0284c7', 'accent_fg': '#ffffff', 'gold': '#facc15',
        'card_bg': '#ffffff', 'card_ink': '#0b1437', 'subbox_bg': 'rgba(8,16,54,0.92)',
        'globe': 'rgba(56,189,248,0.16)', 'sub_bg': 'rgba(7,13,42,0.92)',
    },
    'burgundy_gold': {
        'name': 'Quốc Tế Đỏ Đô & Vàng',
        'bg1': '#2e0a18', 'bg2': '#100309', 'spot': 'rgba(220,38,38,0.24)',
        'accent': '#dc2626', 'accent_fg': '#ffffff', 'gold': '#f5b82e',
        'card_bg': '#ffffff', 'card_ink': '#260a14', 'subbox_bg': 'rgba(29,7,16,0.92)',
        'globe': 'rgba(245,184,46,0.14)', 'sub_bg': 'rgba(24,6,14,0.92)',
    },
    'royal_violet': {
        'name': 'Truyền Thông Tím & Hồng',
        'bg1': '#1c1045', 'bg2': '#09051a', 'spot': 'rgba(124,58,237,0.30)',
        'accent': '#7c3aed', 'accent_fg': '#ffffff', 'gold': '#f472b6',
        'card_bg': '#ffffff', 'card_ink': '#180e38', 'subbox_bg': 'rgba(19,10,48,0.92)',
        'globe': 'rgba(196,181,253,0.15)', 'sub_bg': 'rgba(15,8,38,0.92)',
    },
    'graphite_coral': {
        'name': 'Khởi Nghiệp Xám & San Hô',
        'bg1': '#1e2430', 'bg2': '#0b0e14', 'spot': 'rgba(249,115,22,0.22)',
        'accent': '#f97316', 'accent_fg': '#ffffff', 'gold': '#fdba74',
        'card_bg': '#ffffff', 'card_ink': '#111827', 'subbox_bg': 'rgba(17,24,39,0.92)',
        'globe': 'rgba(253,186,116,0.14)', 'sub_bg': 'rgba(12,16,24,0.94)',
    },
    'sapphire_gold': {
        'name': 'Thời Sự Xanh Sapphire & Vàng',
        'bg1': '#0c2d5e', 'bg2': '#041229', 'spot': 'rgba(59,130,246,0.28)',
        'accent': '#eab308', 'accent_fg': '#0b1437', 'gold': '#fde047',
        'card_bg': '#ffffff', 'card_ink': '#0b1437', 'subbox_bg': 'rgba(8,28,62,0.92)',
        'globe': 'rgba(253,224,71,0.14)', 'sub_bg': 'rgba(5,18,44,0.92)',
    },
}

# 4 bảng màu báo chí luân phiên cho Editorial Press Documentary (`news/editorial-press-doc`)
EDITORIAL_PALETTES = [
    {'bg': '#b61c22', 'bg2': '#7f1116', 'fg': '#ffffff', 'muted': 'rgba(255,255,255,0.82)', 'bar_bg': '#f6f2ea', 'bar_fg': '#b61c22', 'pill': '#111318', 'pill_fg': '#f1f5f9', 'accent': '#facc15', 'light': False},
    {'bg': '#0f172a', 'bg2': '#080e1c', 'fg': '#f8fafc', 'muted': 'rgba(226,232,240,0.80)', 'bar_bg': '#dc2626', 'bar_fg': '#ffffff', 'pill': '#dc2626', 'pill_fg': '#ffffff', 'accent': '#facc15', 'light': False},
    {'bg': '#f2ede3', 'bg2': '#e5ddd0', 'fg': '#14161c', 'muted': '#4b5563', 'bar_bg': '#b91c1c', 'bar_fg': '#ffffff', 'pill': '#14161c', 'pill_fg': '#f8fafc', 'accent': '#b91c1c', 'light': True},
    {'bg': '#171b24', 'bg2': '#0e1118', 'fg': '#f8fafc', 'muted': 'rgba(203,213,225,0.82)', 'bar_bg': '#e11d48', 'bar_fg': '#ffffff', 'pill': '#e11d48', 'pill_fg': '#ffffff', 'accent': '#facc15', 'light': False},
]

EDITORIAL_LAYOUTS = (
    'hero_crimson_split',
    'full_bleed_chyron',
    'paper_dossier_collage',
    'dual_evidence_split',
    'stat_headline_impact',
    'press_quote_wire',
    'chronicle_timeline',
    'broadcast_focus_frame',
)

BROADCAST_LAYOUTS = (
    'headline_desk',
    'media_desk',
    'bullet_brief',
    'stat_flash',
    'quote_wire',
    'cta_alert',
)


def parse_news_script(script: str, default_template: str = 'news/broadcast-modern') -> dict:
    meta = {
        'title': 'Bản Tin Tiêu Điểm 24H',
        'template_id': default_template,
        'color_theme': 'navy_crimson',
        'live_label': 'TRỰC TIẾP',
        'ticker_label': 'TIN NHANH',
        'music': 'tin_tuc',
    }
    scenes = []
    cur = None

    for raw_ln in str(script or '').splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        m_meta = re.match(r'^(TÊN|TEN|TIÊU ĐỀ|TIEU DE|TITLE|NGUỒN|NGUON|SOURCE|DATELINE|ĐỊA ĐIỂM|TICKER|MẪU|MAU|TEMPLATE|CHỦ ĐỀ MÀU|MÀU|THEME|NHÃN|NHAN|NHẠC|NHAC)\s*:\s*(.+)$', ln, re.I)
        if m_meta and cur is None:
            k = m_meta.group(1).upper()
            v = m_meta.group(2).strip()
            if k in ('TÊN', 'TEN', 'TIÊU ĐỀ', 'TIEU DE', 'TITLE'):
                meta['title'] = v
            elif k in ('NGUỒN', 'NGUON', 'SOURCE'):
                meta['source'] = v
            elif k in ('DATELINE', 'ĐỊA ĐIỂM'):
                meta['dateline'] = v
            elif k == 'TICKER':
                meta['ticker_items'] = [p.strip() for p in v.split('|') if p.strip()]
            elif k in ('MẪU', 'MAU', 'TEMPLATE'):
                meta['template_id'] = 'news/editorial-press-doc' if 'editorial' in v.lower() or 'bao_chi' in v.lower() or 'press' in v.lower() else 'news/broadcast-modern'
            elif k in ('CHỦ ĐỀ MÀU', 'MÀU', 'THEME'):
                meta['color_theme'] = v.lower().replace('-', '_').replace(' ', '_')
            elif k in ('NHÃN', 'NHAN'):
                parts = [p.strip() for p in v.split('|') if p.strip()]
                if parts:
                    meta['live_label'] = parts[0].upper()
                if len(parts) > 1:
                    meta['ticker_label'] = parts[1].upper()
            elif k in ('NHẠC', 'NHAC'):
                meta['music'] = re.sub(r'[^a-z0-9_]', '', v.lower()) or 'tin_tuc'
            continue

        m_sc = re.match(r'^(CẢNH|CANH|SCENE)\s*:\s*(.+)$', ln, re.I)
        if m_sc:
            raw_parts = [p.strip() for p in m_sc.group(2).split('|')]
            kw = ''
            parts = []
            for p in raw_parts:
                mk = re.match(r'^(?:keyword|ảnh|anh|media)\s*:\s*(.+)$', p, re.I)
                if mk:
                    kw = mk.group(1).strip()
                elif p:
                    parts.append(p)
            cur = {
                'kicker': parts[0] if parts else 'TIN NÓNG',
                'heading': parts[1] if len(parts) > 1 else (parts[0] if parts else meta['title']),
                'dateline': meta.get('dateline', ''),
                'points': [],
                'image_query': kw,
                'stat': '',
                'stat_label': '',
                'quote': '',
                'quote_by': '',
                'layout': '',
                'say': '',
            }
            scenes.append(cur)
            continue

        if cur is None:
            cur = {
                'kicker': 'TIN NÓNG', 'heading': meta['title'], 'dateline': '',
                'points': [], 'image_query': '', 'stat': '', 'stat_label': '',
                'quote': '', 'quote_by': '', 'layout': '', 'say': '',
            }
            scenes.append(cur)

        m_kv = re.match(r'^(ĐIỂM|DIEM|Ý|Y|BULLET|ẢNH|ANH|MEDIA|SỐ LIỆU|SO LIEU|STAT|TRÍCH DẪN|TRICH DAN|QUOTE|NGÀY|NGAY|ĐỊA ĐIỂM|DIA DIEM|DATELINE|BỐ CỤC|BO CUC|LAYOUT|LỜI|LOI|THOẠI|THOAI|KỂ|KE)\s*:\s*(.+)$', ln, re.I)
        if m_kv:
            k = m_kv.group(1).upper()
            v = m_kv.group(2).strip()
            if k in ('ĐIỂM', 'DIEM', 'Ý', 'Y', 'BULLET'):
                ps = [p.strip() for p in v.split('|')]
                cur['points'].append({'num': ps[0] if len(ps) > 1 else f'{len(cur["points"]) + 1:02d}', 'title': ps[1] if len(ps) > 1 else ps[0], 'sub': ps[2] if len(ps) > 2 else ''})
            elif k in ('ẢNH', 'ANH', 'MEDIA'):
                cur['image_query'] = v
            elif k in ('SỐ LIỆU', 'SO LIEU', 'STAT'):
                ps = [p.strip() for p in v.split('|')]
                cur['stat'] = ps[0]
                cur['stat_label'] = ps[1] if len(ps) > 1 else ''
            elif k in ('TRÍCH DẪN', 'TRICH DAN', 'QUOTE'):
                ps = [p.strip() for p in v.split('|')]
                cur['quote'] = ps[0]
                cur['quote_by'] = ps[1] if len(ps) > 1 else ''
            elif k in ('NGÀY', 'NGAY', 'ĐỊA ĐIỂM', 'DIA DIEM', 'DATELINE'):
                cur['dateline'] = v
            elif k in ('BỐ CỤC', 'BO CUC', 'LAYOUT'):
                cur['layout'] = v.lower().strip()
            else:
                cur['say'] = (cur['say'] + ' ' + v).strip()
        else:
            cur['say'] = (cur['say'] + ' ' + ln).strip()

    scenes = [s for s in scenes if s['say'] or s['heading']]
    return {'meta': meta, 'scenes': scenes}


def _img_data_uri(path: str | None) -> str:
    if not path or not os.path.isfile(path):
        return ''
    b = base64.b64encode(open(path, 'rb').read()).decode('ascii')
    return f'data:image/jpeg;base64,{b}'


def _font_data_uri(rel: str) -> str:
    p = os.path.join(GOC, rel)
    if not os.path.isfile(p):
        return ''
    ext = 'ttf' if p.endswith('.ttf') else 'otf'
    b = base64.b64encode(open(p, 'rb').read()).decode('ascii')
    return f'data:font/{ext};base64,{b}'


def _split_headline(heading: str):
    words = (heading or 'TIN NÓNG 24H').upper().split()
    if len(words) <= 2:
        return [words[0]], words[-1] if len(words) > 1 else words[0]
    take = 2 if len(words) >= 4 else 1
    hl = ' '.join(words[-take:])
    rest = words[:-take]
    lines, cur = [], []
    for w in rest:
        if cur and (len(' '.join(cur + [w])) > 12 or len(cur) >= 2):
            lines.append(' '.join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(' '.join(cur))
    return lines or [heading.upper()], hl


def _build_html_doc(template_id: str, meta: dict, scenes_data: list[dict], W: int, H: int) -> str:
    font_css = ''
    mt_uri = _font_data_uri('engine/assets/fonts/Montserrat.ttf')
    if mt_uri:
        font_css += f"@font-face{{font-family:'BN';src:url('{mt_uri}');font-weight:100 900;}}"
    pal = BROADCAST_THEMES.get(meta.get('color_theme', 'navy_crimson'), BROADCAST_THEMES['navy_crimson'])
    ed_map = {'crimson_press': 0, 'slate_news': 1, 'ivory_times': 2, 'noir_ink': 3}
    ed_shift = ed_map.get(str(meta.get('editorial_palette') or 'crimson_press'), 0)
    ed_palettes = EDITORIAL_PALETTES[ed_shift:] + EDITORIAL_PALETTES[:ed_shift]
    ticker_parts: list[str] = []
    seen_tk: set[str] = set()
    for p in ([meta['title']] + list(meta.get('ticker_items') or []) + [s['heading'] for s in scenes_data if s['heading']]):
        pt = str(p or '').strip()
        kl = pt.lower()
        if pt and kl not in seen_tk:
            seen_tk.add(kl)
            ticker_parts.append(pt)
    ticker_txt = '   ●   '.join(p.upper() for p in ticker_parts)
    ticker_loop = f'{ticker_txt}   ●   {ticker_txt}   ●   {ticker_txt}'
    payload = json.dumps({
        'template_id': template_id,
        'meta': meta,
        'pal': pal,
        'editorial_palettes': ed_palettes,
        'editorial_layouts': list(EDITORIAL_LAYOUTS),
        'broadcast_layouts': list(BROADCAST_LAYOUTS),
        'ticker_loop': ticker_loop,
        'scenes': scenes_data,
        'W': W,
        'H': H,
    }, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<style>
{font_css}
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;font-family:'BN','Be Vietnam Pro',system-ui,sans-serif;background:#040c24;}}
#stage{{position:relative;width:{W}px;height:{H}px;overflow:hidden;}}
.esc-sub{{position:fixed;left:50%;transform:translateX(-50%);max-width:{int(W * 0.90)}px;padding:12px 26px;border-radius:18px;font-weight:800;font-size:{40 if H > W else 34}px;line-height:1.25;text-align:center;z-index:80;box-shadow:0 12px 32px rgba(0,0,0,0.45);}}
.hl-word{{color:#facc15;}}
@keyframes pulseDot{{0%,100%{{opacity:1;}}50%{{opacity:.35;}}}}
.ticker-bar{{position:fixed;left:0;right:0;bottom:0;height:{66 if H > W else 58}px;background:#ffffff;color:#0b1437;display:flex;align-items:center;z-index:90;border-top:4px solid #e51923;overflow:hidden;}}
.ticker-label{{flex:none;height:100%;padding:0 28px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:{26 if H > W else 24}px;letter-spacing:.06em;color:#fff;white-space:nowrap;}}
.ticker-track{{flex:1;overflow:hidden;white-space:nowrap;font-weight:800;font-size:{26 if H > W else 24}px;color:#0b1437;padding-left:20px;}}
</style>
</head>
<body>
<div id="stage"></div>
<script>
const DATA = {payload};
const W = DATA.W, H = DATA.H, PORT = H > W;
const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

function trimWords(s, maxLen) {{
  const t = String(s || '').replace(/\\s+/g, ' ').trim();
  if (t.length <= maxLen) return t;
  const sub = t.slice(0, maxLen + 1);
  const sp = sub.lastIndexOf(' ');
  const cut = (sp > Math.floor(maxLen * 0.45) ? sub.slice(0, sp) : t.slice(0, maxLen)).replace(/[\\s,;:\\-–—|]+$/, '');
  return cut + '…';
}}

function fitFont(text, basePx, softLen, minPx) {{
  const len = String(text || '').trim().length;
  if (len <= softLen) return basePx;
  const ratio = softLen / Math.max(len, softLen);
  return Math.max(minPx, Math.round(basePx * (0.38 + 0.62 * Math.sqrt(ratio))));
}}

function splitHeadline(h) {{
  const words = String(h || 'TIN NÓNG').toUpperCase().split(/\\s+/).filter(Boolean);
  if (words.length <= 2) return [words.slice(0, 1), words[1] || words[0]];
  const take = words.length >= 6 ? 2 : (words.length >= 4 ? 2 : 1);
  const hl = words.slice(-take).join(' ');
  const rest = words.slice(0, -take);
  const maxPerLine = rest.join(' ').length > 26 ? 20 : 14;
  const lines = []; let cur = [];
  for (const w of rest) {{
    if (cur.length && (cur.join(' ').length + 1 + w.length > maxPerLine)) {{ lines.push(cur.join(' ')); cur = [w]; }}
    else cur.push(w);
  }}
  if (cur.length) lines.push(cur.join(' '));
  return [lines, hl];
}}

function globeSvg(color) {{
  const r = Math.round(Math.min(W, H) * (PORT ? 0.45 : 0.56));
  const cx = Math.round(W/2), cy = Math.round(H * (PORT ? 0.46 : 0.50));
  return `<svg viewBox="0 0 ${{W}} ${{H}}" style="position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:0">
    <g fill="none" stroke="${{color}}" stroke-width="1.6">
      <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}"/>
      <circle cx="${{cx}}" cy="${{cy}}" r="${{Math.round(r*0.76)}}" stroke-dasharray="7 9"/>
      <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{r}}" ry="${{Math.round(r*0.33)}}"/>
      <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{r}}" ry="${{Math.round(r*0.66)}}"/>
      <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{Math.round(r*0.40)}}" ry="${{r}}"/>
      <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{Math.round(r*0.74)}}" ry="${{r}}"/>
      <line x1="${{cx-r}}" y1="${{cy}}" x2="${{cx+r}}" y2="${{cy}}"/>
      <line x1="${{cx}}" y1="${{cy-r}}" x2="${{cx}}" y2="${{cy+r}}"/>
    </g></svg>`;
}}

function subHtml(sc, tRel, bg, border, fg, accent, bottomPx) {{
  const words = (sc.clean_say || '').split(/\\s+/).filter(Boolean);
  if (!words.length) return '';
  const chunks = [];
  for (let i = 0; i < words.length; i += 6) chunks.push(words.slice(i, i + 6));
  const tot = Math.max(0.1, sc.dur);
  const p = Math.max(0, Math.min(0.999, tRel / tot));
  const ci = Math.min(chunks.length - 1, Math.floor(p * chunks.length));
  const c = chunks[ci];
  const cp = (p * chunks.length) - ci;
  const wi = Math.min(c.length - 1, Math.floor(cp * c.length));
  const inner = c.map((w, idx) => idx === wi ? `<span style="color:${{accent}}">${{esc(w)}}</span>` : esc(w)).join(' ');
  return `<div class="esc-sub" style="bottom:${{bottomPx}}px;background:${{bg}};border:2px solid ${{border}};color:${{fg}};">${{inner}}</div>`;
}}

function renderBroadcast(sc, idx, tRel, tAbs) {{
  const p = DATA.pal;
  const enter = Math.min(1, tRel / 0.35);
  const ease = 1 - Math.pow(1 - enter, 3);
  const padX = PORT ? 54 : 96;
  const topY = PORT ? 380 : 128;
  const slideY = Math.round((1 - ease) * 32);
  const dotOp = (0.45 + 0.55 * Math.abs(Math.sin(tAbs * 4.5))).toFixed(2);
  const mode = sc.layout || (sc.quote ? 'quote_wire' : sc.img_uri ? 'media_desk' : sc.stat ? 'stat_flash' : sc.points.length >= 2 ? 'bullet_brief' : 'headline_desk');

  let bodyHtml = '';
  const pt = sc.points[0] || {{ num: String(idx + 1).padStart(2, '0'), title: sc.heading, sub: 'Đang cập nhật chi tiết' }};
  if (mode === 'media_desk' && sc.img_uri) {{
    const z = (1 + 0.06 * (tRel / Math.max(1, sc.dur))).toFixed(3);
    bodyHtml = `<div style="margin-top:26px;border-radius:16px;overflow:hidden;border:4px solid ${{p.gold}};height:${{PORT ? 500 : 350}}px;position:relative;box-shadow:0 18px 46px rgba(0,0,0,0.45);">
      <img src="${{sc.img_uri}}" style="width:100%;height:100%;object-fit:cover;transform:scale(${{z}});" />
      ${{sc.credit ? `<div style="position:absolute;right:14px;bottom:14px;background:rgba(0,0,0,0.68);color:#f8fafc;padding:4px 12px;border-radius:8px;font-size:18px;">${{esc(sc.credit)}}</div>` : ''}}
    </div>`;
  }} else if (mode === 'stat_flash' && sc.stat) {{
    bodyHtml = `<div style="margin-top:28px;background:${{p.subbox_bg}};border:2px solid rgba(255,255,255,0.20);border-left:8px solid ${{p.gold}};border-radius:12px;padding:34px 36px;display:flex;align-items:center;gap:28px;">
      <div style="font-size:${{PORT ? 94 : 84}}px;font-weight:900;color:${{p.gold}};line-height:1;">${{esc(sc.stat)}}</div>
      <div style="font-size:${{PORT ? 34 : 30}}px;font-weight:700;color:#ffffff;line-height:1.3;">${{esc(sc.stat_label || pt.title)}}</div>
    </div>`;
  }} else if (mode === 'quote_wire' && sc.quote) {{
    bodyHtml = `<div style="margin-top:28px;background:${{p.subbox_bg}};border:2px solid rgba(255,255,255,0.20);border-left:8px solid ${{p.accent}};border-radius:12px;padding:32px 36px;">
      <div style="font-size:${{PORT ? 36 : 32}}px;font-style:italic;font-weight:600;color:#f8fafc;line-height:1.38;">“${{esc(sc.quote)}}”</div>
      <div style="margin-top:16px;font-size:24px;font-weight:800;color:${{p.gold}};letter-spacing:.04em;">— ${{esc(sc.quote_by || 'Nguồn tin')}}</div>
    </div>`;
  }} else if (mode === 'bullet_brief' && sc.points.length) {{
    bodyHtml = sc.points.slice(0, 3).map(item => `
      <div style="margin-top:18px;background:${{p.subbox_bg}};border:1.5px solid rgba(255,255,255,0.18);border-left:7px solid ${{p.gold}};border-radius:10px;padding:20px 26px;display:flex;gap:18px;align-items:flex-start;">
        <div style="flex:none;background:${{p.accent}};color:${{p.accent_fg}};font-weight:900;font-size:26px;padding:8px 14px;border-radius:8px;">${{esc(item.num)}}</div>
        <div>
          <div style="font-size:${{PORT ? 34 : 28}}px;font-weight:800;color:#fff;line-height:1.25;">${{esc(item.title)}}</div>
          ${{item.sub ? `<div style="margin-top:6px;font-size:${{PORT ? 24 : 22}}px;font-weight:600;color:${{p.gold}};">${{esc(item.sub)}}</div>` : ''}}
        </div>
      </div>`).join('');
  }} else {{
    const graphicCard = sc.comp_uri
      ? `<div style="flex:none;width:${{PORT ? 240 : 220}}px;height:${{PORT ? 240 : 220}}px;background:#fcf8ec;border-radius:16px;padding:12px;border:3px solid ${{p.gold}};box-shadow:0 10px 26px rgba(0,0,0,0.32);display:flex;align-items:center;justify-content:center;">
          <img src="${{sc.comp_uri}}" style="width:100%;height:100%;object-fit:contain;" />
        </div>`
      : '';
    bodyHtml = `<div style="margin-top:26px;background:${{p.subbox_bg}};border:1.5px solid rgba(255,255,255,0.18);border-left:7px solid ${{p.gold}};border-radius:14px;padding:24px 28px;display:flex;gap:24px;align-items:center;">
      <div style="flex:1;">
        <div style="display:inline-block;background:${{p.accent}};color:${{p.accent_fg}};font-weight:900;font-size:24px;padding:6px 14px;border-radius:8px;margin-bottom:14px;">${{esc(pt.num)}}</div>
        <div style="font-size:${{PORT ? 36 : 30}}px;font-weight:800;color:#fff;line-height:1.28;">${{esc(pt.title)}}</div>
        <div style="margin-top:10px;font-size:${{PORT ? 24 : 22}}px;font-weight:700;color:${{p.gold}};">${{esc(pt.sub || sc.comp_name || 'Đang cập nhật chi tiết')}}</div>
      </div>
      ${{graphicCard}}
    </div>`;
  }}

  const tickOff = -Math.round((tAbs * 145) % 2400);
  return `
    <div style="position:fixed;inset:0;background:linear-gradient(165deg,${{p.bg1}} 0%,${{p.bg2}} 100%);z-index:0;"></div>
    <div style="position:fixed;inset:0;background:radial-gradient(circle at 50% 42%,${{p.spot}},transparent 62%);z-index:0;"></div>
    ${{globeSvg(p.globe)}}
    <div style="position:relative;z-index:5;padding:${{topY}}px ${{padX}}px 0;transform:translateY(${{slideY}}px);opacity:${{ease.toFixed(3)}};">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:22px;">
        <div style="display:inline-flex;align-items:center;gap:12px;background:${{p.accent}};color:${{p.accent_fg}};padding:10px 22px;border-radius:10px;font-weight:900;font-size:${{PORT ? 28 : 24}}px;letter-spacing:.05em;box-shadow:0 8px 24px rgba(0,0,0,0.35);">
          <span style="width:12px;height:12px;border-radius:50%;background:#fff;opacity:${{dotOp}};display:inline-block;"></span>
          ${{esc(DATA.meta.live_label || 'TRỰC TIẾP')}}
        </div>
        <div style="background:rgba(255,255,255,0.10);border:1.5px solid rgba(255,255,255,0.22);color:#e2e8f0;padding:10px 20px;border-radius:10px;font-weight:800;font-size:${{PORT ? 24 : 22}}px;letter-spacing:.08em;">
          BẢN TIN #${{String(idx + 1).padStart(2, '0')}}
        </div>
      </div>
      <div style="background:${{p.accent}};color:${{p.accent_fg}};padding:16px 28px;border-radius:12px 12px 0 0;font-weight:900;font-size:${{PORT ? 36 : 30}}px;letter-spacing:.04em;text-transform:uppercase;">
        ${{esc(sc.kicker || 'TIN NÓNG')}}
      </div>
      <div style="background:${{p.card_bg}};color:${{p.card_ink}};padding:${{PORT ? '24px 28px' : '22px 34px'}};border-radius:0 0 12px 12px;font-weight:900;font-size:${{fitFont(sc.heading, PORT ? 46 : 48, 34, PORT ? 30 : 32)}}px;line-height:1.18;text-transform:uppercase;overflow-wrap:break-word;word-break:normal;box-shadow:0 16px 40px rgba(0,0,0,0.38);">
        ${{esc(sc.heading)}}
      </div>
      ${{bodyHtml}}
    </div>
    ${{subHtml(sc, tRel, p.sub_bg, p.gold, '#ffffff', p.gold, PORT ? 116 : 92)}}
    <div class="ticker-bar" style="border-top-color:${{p.accent}};">
      <div class="ticker-label" style="background:${{p.accent}};color:${{p.accent_fg}};">${{esc(DATA.meta.ticker_label || 'TIN NHANH')}}</div>
      <div class="ticker-track"><span style="display:inline-block;transform:translateX(${{tickOff}}px);">${{esc(DATA.ticker_loop)}}</span></div>
    </div>`;
}}

function renderEditorial(sc, idx, tRel, tAbs) {{
  const ep = DATA.editorial_palettes[idx % DATA.editorial_palettes.length];
  const layout = sc.layout || DATA.editorial_layouts[idx % DATA.editorial_layouts.length];
  const [topLines, hlBar] = splitHeadline(sc.heading);
  const enter = Math.min(1, tRel / 0.35);
  const ease = 1 - Math.pow(1 - enter, 3);
  const z = (1 + 0.07 * (tRel / Math.max(1, sc.dur))).toFixed(3);
  const mediaFilter = (idx % 2 === 0) ? 'filter:grayscale(100%) contrast(1.18) brightness(1.02);' : 'filter:contrast(1.08) saturate(1.05);';
  const compCard = sc.comp_uri
    ? `<div style="width:100%;height:100%;background:radial-gradient(circle at 50% 42%,#fffdf7,#f0e8d6);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:28px;">
        <img src="${{sc.comp_uri}}" style="width:82%;height:78%;object-fit:contain;transform:scale(${{z}});" />
        <div style="margin-top:12px;background:#1e1b18;color:#facc15;padding:6px 18px;border-radius:999px;font-size:19px;font-weight:800;letter-spacing:.03em;max-width:94%;text-align:center;line-height:1.25;">${{esc(trimWords(sc.comp_name || sc.kicker || 'MINH HỌA', 42).toUpperCase())}}</div>
      </div>`
    : `<div style="width:100%;height:100%;background:radial-gradient(circle at 30% 30%,#334155,#0f172a);display:flex;align-items:center;justify-content:center;color:rgba(255,255,255,0.45);font-size:26px;font-weight:800;letter-spacing:.12em;">HỒ SƠ TƯ LIỆU</div>`;
  const mediaBlock = sc.img_uri
    ? `<img src="${{sc.img_uri}}" style="width:100%;height:100%;object-fit:cover;transform:scale(${{z}});${{mediaFilter}}" />`
    : compCard;
  const dateline = sc.dateline || `${{sc.kicker || 'TIÊU ĐIỂM'}} • 2026`;
  const autoStat = sc.stat || ((sc.heading + ' ' + (sc.clean_say || '')).match(/(\d+(?:[.,]\d+)?\s*(?:%|tỷ|triệu|nghìn|đô|năm|giờ|ngày)?)/i)?.[1] || `#${{String(idx + 1).padStart(2, '0')}}`);
  const summaryTxt = trimWords((sc.clean_say || sc.heading || '').split(/[.!?]/)[0], 130);

  let content = '';
  if (layout === 'full_bleed_chyron') {{
    content = `
      <div style="position:fixed;inset:0;z-index:1;">${{mediaBlock}}</div>
      <div style="position:fixed;inset:0;background:linear-gradient(180deg,rgba(8,10,16,0.38) 0%,rgba(8,10,16,0.16) 40%,rgba(8,10,16,0.90) 88%);z-index:2;"></div>
      <div style="position:fixed;left:${{PORT ? 56 : 96}}px;right:${{PORT ? 56 : 96}}px;bottom:${{PORT ? 250 : 148}}px;z-index:5;opacity:${{ease.toFixed(3)}};">
        <div style="display:inline-flex;align-items:center;gap:10px;background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:8px 18px;font-weight:900;font-size:24px;letter-spacing:.08em;margin-bottom:18px;">● ${{esc(dateline)}}</div>
        <div style="font-size:${{fitFont(sc.heading, PORT ? 70 : 80, 28, PORT ? 44 : 48)}}px;font-weight:900;color:#fff;line-height:1.08;text-transform:uppercase;overflow-wrap:break-word;word-break:normal;text-shadow:0 8px 28px rgba(0,0,0,0.6);">${{esc(sc.heading)}}</div>
      </div>`;
  }} else if (layout === 'paper_dossier_collage') {{
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(160deg,#f5efe2 0%,#e6dcc8 100%);z-index:0;"></div>
      <div style="position:fixed;top:40px;left:40px;right:40px;bottom:40px;border:2px dashed rgba(68,54,38,0.28);z-index:1;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;padding:${{PORT ? '110px 64px 250px' : '70px 100px 120px'}};gap:28px;opacity:${{ease.toFixed(3)}};">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div style="background:#b91c1c;color:#fff;padding:8px 20px;font-size:22px;font-weight:900;letter-spacing:.10em;transform:rotate(-2deg);">HỒ SƠ #${{String(idx + 1).padStart(2, '0')}}</div>
          <div style="font-size:22px;font-weight:800;color:#574837;letter-spacing:.08em;">${{esc(dateline)}}</div>
        </div>
        <div style="font-size:${{fitFont(sc.heading, PORT ? 60 : 64, 30, PORT ? 38 : 42)}}px;font-weight:900;color:#1c1917;line-height:1.12;overflow-wrap:break-word;word-break:normal;">${{esc(sc.heading)}}</div>
        <div style="width:100%;height:${{PORT ? 560 : 410}}px;background:#fff;padding:18px;box-shadow:0 22px 48px rgba(42,30,18,0.26);transform:rotate(-1.5deg);position:relative;overflow:hidden;">
          ${{mediaBlock}}
          <div style="position:absolute;top:16px;right:22px;background:rgba(250,204,21,0.92);color:#1c1917;padding:6px 14px;font-size:18px;font-weight:900;transform:rotate(3deg);">${{esc(sc.kicker || 'TƯ LIỆU')}}</div>
        </div>
        <div style="background:#1c1917;color:#f8fafc;padding:18px 26px;font-size:${{PORT ? 28 : 24}}px;font-weight:600;border-left:8px solid #b91c1c;line-height:1.35;">${{esc(summaryTxt)}}</div>
      </div>`;
  }} else if (layout === 'dual_evidence_split') {{
    const leftEvidence = sc.img_uri
      ? mediaBlock
      : `<div style="width:100%;height:100%;background:linear-gradient(155deg,#181c26 0%,#0f131a 100%);display:flex;flex-direction:column;justify-content:center;padding:42px;gap:20px;">
          <div style="font-size:20px;font-weight:900;color:#facc15;letter-spacing:.12em;">${{esc(sc.kicker || 'DỮ LIỆU CHÍNH')}}</div>
          <div style="font-size:${{PORT ? 38 : 34}}px;font-weight:800;color:#ffffff;line-height:1.3;">${{esc(summaryTxt)}}</div>
          <div style="height:5px;width:96px;background:${{ep.bar_bg}};"></div>
          <div style="font-size:21px;font-weight:700;color:#94a3b8;line-height:1.3;">${{esc(dateline)}} · ${{esc(trimWords(DATA.meta.source || DATA.meta.title, 42))}}</div>
        </div>`;
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(145deg,${{ep.bg}} 0%,${{ep.bg2}} 100%);z-index:0;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;padding:${{PORT ? '100px 52px 240px' : '64px 86px 115px'}};gap:28px;opacity:${{ease.toFixed(3)}};">
        <div style="display:flex;align-items:center;gap:14px;">
          <span style="background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:6px 16px;font-size:20px;font-weight:900;letter-spacing:.08em;">ĐỐI CHIẾU</span>
          <span style="font-size:22px;font-weight:800;color:${{ep.muted}};">${{esc(dateline)}}</span>
        </div>
        <div style="font-size:${{fitFont(sc.heading, PORT ? 54 : 56, 34, PORT ? 36 : 38)}}px;font-weight:900;color:${{ep.fg}};line-height:1.12;overflow-wrap:break-word;word-break:normal;">${{esc(sc.heading)}}</div>
        <div style="display:flex;flex-direction:${{PORT ? 'column' : 'row'}};gap:24px;width:100%;height:${{PORT ? 780 : 470}}px;">
          <div style="flex:1.15;border:10px solid #f6f2ea;box-shadow:0 18px 42px rgba(0,0,0,0.4);overflow:hidden;position:relative;">
            ${{leftEvidence}}
            <div style="position:absolute;left:12px;top:12px;background:rgba(15,23,42,0.82);color:#fff;padding:4px 12px;font-size:18px;font-weight:800;">BẰNG CHỨNG 01</div>
          </div>
          <div style="flex:0.85;border:10px solid #f6f2ea;box-shadow:0 18px 42px rgba(0,0,0,0.4);overflow:hidden;position:relative;">
            ${{compCard}}
            <div style="position:absolute;left:12px;top:12px;background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:4px 12px;font-size:18px;font-weight:800;">PHÂN TÍCH</div>
          </div>
        </div>
      </div>`;
  }} else if (layout === 'stat_headline_impact') {{
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(145deg,${{ep.bg}} 0%,${{ep.bg2}} 100%);z-index:0;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:${{PORT ? 'column' : 'row'}};align-items:center;justify-content:center;padding:${{PORT ? '130px 64px 250px' : '84px 100px 130px'}};gap:48px;opacity:${{ease.toFixed(3)}};">
        <div style="flex:1;text-align:${{PORT ? 'center' : 'left'}};">
          <div style="font-size:24px;font-weight:800;color:${{ep.muted}};letter-spacing:.12em;margin-bottom:16px;">${{esc(dateline)}}</div>
          <div style="font-size:${{PORT ? 142 : 156}}px;font-weight:900;color:${{ep.accent}};line-height:.95;">${{esc(autoStat)}}</div>
          <div style="margin-top:20px;display:inline-block;background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:12px 24px;font-size:30px;font-weight:900;">${{esc(sc.stat_label || sc.heading)}}</div>
        </div>
        <div style="flex:1;width:100%;height:${{PORT ? 560 : 520}}px;border:12px solid #f6f2ea;box-shadow:0 24px 60px rgba(0,0,0,0.45);overflow:hidden;">${{mediaBlock}}</div>
      </div>`;
  }} else if (layout === 'press_quote_wire') {{
    const qText = sc.quote || summaryTxt || sc.heading;
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(145deg,${{ep.bg}} 0%,${{ep.bg2}} 100%);z-index:0;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;padding:${{PORT ? '150px 64px 260px' : '100px 110px 130px'}};gap:36px;opacity:${{ease.toFixed(3)}};">
        <div style="font-size:24px;font-weight:800;color:${{ep.muted}};letter-spacing:.12em;">${{esc(dateline)}}</div>
        <div style="border-left:12px solid ${{ep.accent}};padding-left:38px;">
          <div style="font-size:${{PORT ? 50 : 54}}px;font-weight:800;font-style:italic;color:${{ep.fg}};line-height:1.25;">“${{esc(qText)}}”</div>
          <div style="margin-top:26px;display:inline-block;background:${{ep.pill}};color:${{ep.pill_fg}};padding:10px 22px;font-size:24px;font-weight:800;">— ${{esc(sc.quote_by || sc.kicker || 'BẢN TIN')}}</div>
        </div>
        <div style="display:flex;align-items:center;gap:24px;margin-top:10px;">
          <div style="width:${{PORT ? 260 : 280}}px;height:${{PORT ? 180 : 180}}px;border:8px solid #f6f2ea;overflow:hidden;box-shadow:0 16px 36px rgba(0,0,0,0.4);flex:none;">${{mediaBlock}}</div>
          <div style="font-size:24px;font-weight:700;color:${{ep.muted}};line-height:1.35;">${{esc(sc.heading)}}</div>
        </div>
      </div>`;
  }} else if (layout === 'chronicle_timeline') {{
    const pts = [
      `MỐC 0${{Math.max(1, idx)}} — ${{sc.kicker || 'BỐI CẢNH'}}`,
      sc.heading,
      summaryTxt || 'Diễn biến đang được cập nhật',
    ];
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(155deg,#111827 0%,#1f2937 100%);z-index:0;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;padding:${{PORT ? '110px 58px 250px' : '72px 96px 120px'}};gap:26px;opacity:${{ease.toFixed(3)}};">
        <div style="display:inline-block;align-self:flex-start;background:#facc15;color:#111827;padding:8px 20px;font-size:22px;font-weight:900;letter-spacing:.1em;">DÒNG THỜI GIAN · ${{esc(dateline)}}</div>
        <div style="display:flex;flex-direction:${{PORT ? 'column' : 'row'}};gap:34px;align-items:stretch;">
          <div style="flex:1;border-left:5px solid #facc15;padding-left:28px;display:flex;flex-direction:column;gap:24px;justify-content:center;">
            ${{pts.map((pt, pi) => `
              <div style="position:relative;">
                <div style="position:absolute;left:-40px;top:8px;width:20px;height:20px;border-radius:50%;background:${{pi === 1 ? '#ef4444' : '#facc15'}};border:4px solid #111827;"></div>
                <div style="font-size:${{pi === 1 ? (PORT ? 44 : 42) : 26}}px;font-weight:${{pi === 1 ? 900 : 700}};color:${{pi === 1 ? '#ffffff' : '#cbd5e1'}};line-height:1.25;">${{esc(pt)}}</div>
              </div>`).join('')}}
          </div>
          <div style="width:${{PORT ? '100%' : '44%'}};height:${{PORT ? 500 : 480}}px;border:10px solid #f6f2ea;overflow:hidden;box-shadow:0 22px 50px rgba(0,0,0,0.45);flex:none;">${{mediaBlock}}</div>
        </div>
      </div>`;
  }} else if (layout === 'broadcast_focus_frame') {{
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(180deg,${{ep.bg}} 0%,${{ep.bg2}} 100%);z-index:0;"></div>
      <div style="position:fixed;inset:28px;border:4px solid ${{ep.bar_bg}};pointer-events:none;z-index:1;"></div>
      <div style="position:fixed;inset:42px;border:1.5px solid rgba(255,255,255,0.28);pointer-events:none;z-index:1;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:${{PORT ? '100px 68px 250px' : '70px 110px 125px'}};gap:28px;opacity:${{ease.toFixed(3)}};">
        <div style="background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:8px 26px;font-size:24px;font-weight:900;letter-spacing:.16em;">${{esc((sc.kicker || 'PHÓNG SỰ ĐẶC BIỆT').toUpperCase())}}</div>
        <div style="font-size:${{PORT ? 62 : 66}}px;font-weight:900;color:${{ep.fg}};line-height:1.06;max-width:94%;">${{esc(sc.heading)}}</div>
        <div style="width:${{PORT ? '96%' : '76%'}};height:${{PORT ? 600 : 440}}px;border:12px solid #f6f2ea;box-shadow:0 24px 60px rgba(0,0,0,0.48);overflow:hidden;">${{mediaBlock}}</div>
        <div style="font-size:22px;font-weight:700;color:${{ep.muted}};letter-spacing:.08em;">${{esc(dateline)}} · ${{esc((DATA.meta.source || DATA.meta.title).toUpperCase())}}</div>
      </div>`;
  }} else {{
    // hero_crimson_split (khớp chính xác mẫu tpl_news_editorial-press-doc.png)
    const imgW = PORT ? '100%' : '56%';
    const imgH = PORT ? '640px' : '640px';
    const heroTopSz = fitFont(topLines.join(' '), PORT ? 72 : 80, 22, PORT ? 46 : 50);
    const heroHlSz = fitFont(hlBar, PORT ? 60 : 66, 16, PORT ? 40 : 44);
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(145deg,${{ep.bg}} 0%,${{ep.bg2}} 100%);z-index:0;"></div>
      <div style="position:fixed;top:24px;left:24px;right:24px;bottom:24px;border:1.5px solid rgba(255,255,255,0.22);pointer-events:none;z-index:1;"></div>
      <div style="position:fixed;top:48px;left:${{PORT ? 56 : 96}}px;right:${{PORT ? 56 : 96}}px;font-size:${{fitFont((sc.kicker || '') + ' ' + (DATA.meta.source || DATA.meta.title), 22, 42, 16)}}px;font-weight:800;color:${{ep.muted}};letter-spacing:.10em;line-height:1.25;z-index:5;">${{esc(sc.kicker)}} / ${{esc(trimWords(DATA.meta.source || DATA.meta.title, 54).toUpperCase())}}</div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:${{PORT ? 'column' : 'row'}};align-items:center;justify-content:space-between;padding:${{PORT ? '120px 56px 260px' : '90px 80px 120px 96px'}};gap:${{PORT ? 42 : 48}}px;opacity:${{ease.toFixed(3)}};">
        <div style="flex:${{PORT ? 'none' : '1'}};width:${{PORT ? '100%' : 'auto'}};">
          ${{topLines.map(ln => `<div style="font-size:${{heroTopSz}}px;font-weight:900;color:${{ep.fg}};line-height:1.06;letter-spacing:-.02em;overflow-wrap:break-word;word-break:normal;">${{esc(ln)}}</div>`).join('')}}
          <div style="display:inline-block;margin-top:14px;background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:8px 22px;font-size:${{heroHlSz}}px;font-weight:900;line-height:1.10;max-width:100%;box-shadow:0 10px 28px rgba(0,0,0,0.28);">${{esc(hlBar)}}</div>
          <div style="margin-top:36px;">
            <span style="display:inline-flex;align-items:center;gap:10px;background:${{ep.pill}};color:${{ep.pill_fg}};padding:10px 20px;border-radius:8px;font-size:24px;font-weight:800;">
              <span style="width:10px;height:10px;border-radius:50%;background:${{ep.accent}};display:inline-block;"></span>
              ${{esc(dateline)}}
            </span>
          </div>
        </div>
        <div style="width:${{imgW}};height:${{imgH}};flex:none;border:12px solid #f6f2ea;box-shadow:0 24px 60px rgba(0,0,0,0.48);overflow:hidden;position:relative;transform:translateX(${{Math.round((1-ease)*36)}}px);">
          ${{mediaBlock}}
          ${{sc.credit ? `<div style="position:absolute;right:12px;bottom:12px;background:rgba(10,12,18,0.72);color:#fff;padding:4px 10px;font-size:16px;font-weight:600;">${{esc(sc.credit)}}</div>` : ''}}
        </div>
      </div>`;
  }}

  return `${{content}}${{subHtml(sc, tRel, 'rgba(12,15,22,0.92)', 'rgba(255,255,255,0.20)', '#f8fafc', '#facc15', PORT ? 120 : 42)}}`;
}}

window.renderAt = function(t) {{
  let idx = DATA.scenes.findIndex(s => t >= s.t0 && t < s.t1);
  if (idx < 0) idx = DATA.scenes.length - 1;
  const sc = DATA.scenes[idx];
  const tRel = Math.max(0, t - sc.t0);
  const st = document.getElementById('stage');
  st.innerHTML = DATA.template_id === 'news/editorial-press-doc'
    ? renderEditorial(sc, idx, tRel, t)
    : renderBroadcast(sc, idx, tRel, t);
}};
window.renderAt(0);
</script>
</body>
</html>"""


def _mix_audio(scenes: list[dict], wavs: list[str], total: float, music_key: str, music_vol: float, work: str) -> str:
    import dung_phim as DP
    N = int(total * SR) + SR
    vo = np.zeros(N, dtype=np.float32)
    fx = np.zeros(N, dtype=np.float32)
    for sc, wp in zip(scenes, wavs):
        x = DP.doc_wav(wp, target_rms=0.18)
        i = int(sc['t0'] * SR)
        m = min(len(x), N - i)
        if m > 0:
            vo[i:i + m] += x[:m]
        sfx_name = 'tin_tuc' if sc['idx'] == 0 else ('shutter' if sc['idx'] % 2 == 1 else 'paper_flip')
        sx = DP.tieng(sfx_name)
        m2 = min(len(sx), N - i)
        if m2 > 0:
            fx[i:i + m2] += sx[:m2].astype(np.float32) * 0.45

    mu = np.zeros(N, dtype=np.float32)
    nhac_f = next(
        (os.path.join(GOC, 'engine', 'assets', 'nhac', music_key + ext)
         for ext in ('.m4a', '.mp3', '.wav')
         if os.path.exists(os.path.join(GOC, 'engine', 'assets', 'nhac', music_key + ext))),
        None,
    )
    if nhac_f and music_key != 'tat':
        raw = subprocess.run([FF, '-v', 'error', '-i', nhac_f, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
        if raw:
            m_arr = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
            m_arr = m_arr / (np.sqrt(np.mean(m_arr ** 2)) + 1e-9) * 0.14 * (10.0 ** ((-12.0 + (music_vol - 50) * 0.22) / 20.0))
            v_env = np.convolve((np.abs(vo) > 0.015).astype(np.float32)[::441], np.ones(45, dtype=np.float32) / 45, mode='same')
            t_arr = np.arange(N, dtype=np.float32) / SR
            duck = np.clip(np.interp(t_arr, np.arange(len(v_env), dtype=np.float32) * 0.01, v_env) * 1.5, 0, 1)
            mu = np.tile(m_arr, N // len(m_arr) + 1)[:N] * (1.0 - 0.52 * duck)

    out_n = int(total * SR)
    y = (vo * 1.45 + fx * 0.7 + mu)[:out_n]
    fade = min(int(0.8 * SR), out_n // 4)
    if fade > 1:
        y[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    y = np.tanh(y)
    pk = float(np.max(np.abs(y))) if len(y) else 1.0
    if pk > 0.92:
        y = y * (0.92 / pk)
    out_wav = os.path.join(work, 'news_mix.wav')
    GTN._write_pcm16_wav(out_wav, y, SR)
    return out_wav


def make(job: dict, outdir: str) -> dict:
    from playwright.sync_api import sync_playwright
    outdir = os.path.abspath(outdir)
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, '_tmp')
    os.makedirs(work, exist_ok=True)

    parsed = parse_news_script(job.get('script', ''), default_template=str(job.get('template_id') or 'news/broadcast-modern'))
    meta = parsed['meta']
    if job.get('template_id'):
        meta['template_id'] = str(job['template_id'])
    if job.get('color_theme'):
        meta['color_theme'] = str(job['color_theme'])
    if job.get('nhac'):
        meta['music'] = str(job['nhac'])
    meta['editorial_palette'] = str(job.get('editorial_palette') or meta.get('editorial_palette') or 'crimson_press')
    meta['show_brand'] = job.get('show_brand', True) is not False
    if meta['show_brand'] and job.get('brand'):
        meta['brand'] = str(job['brand']).strip()[:40]
        if not meta.get('source'):
            meta['source'] = meta['brand']
    elif not meta['show_brand']:
        meta['brand'] = ''
    scenes = parsed['scenes']
    if not scenes:
        raise RuntimeError('Kịch bản bản tin trống.')

    portrait = str(job.get('khung') or 'doc') != 'ngang'
    W, H = (1080, 1920) if portrait else (1920, 1080)
    auto_media = job.get('auto_media', True) is not False

    # Tìm ảnh tư liệu thực tế + ghép thành phần vẽ tay từ kho 5.000+ hình
    seen_urls: set[str] = set()
    used_comps: list[str] = []
    comp_cat = SC.load_catalog()
    for i, sc in enumerate(scenes):
        if sc.get('image_query') or (auto_media and meta['template_id'] == 'news/editorial-press-doc'):
            q = sc.get('image_query') or sc['heading'] or meta['title']
            res = MF.fetch_scene_media(q, work, i, seen_urls=seen_urls)
            sc['img_uri'] = _img_data_uri(res.get('image_path'))
            sc['credit'] = res.get('credit') or ''
        else:
            sc['img_uri'] = ''
            sc['credit'] = ''
        cid, _ = SC.match_component(f"{sc['heading']} {sc['kicker']}", sc['say'], used=used_comps)
        if cid and cid in comp_cat:
            used_comps.append(cid)
            try:
                sc['comp_uri'] = SC.render_component_data_uri(cid, size=480)
                sc['comp_name'] = comp_cat[cid].get('name', '').split(' · ')[0]
            except Exception:
                sc['comp_uri'] = ''
                sc['comp_name'] = ''
        else:
            sc['comp_uri'] = ''
            sc['comp_name'] = ''

    # Tổng hợp giọng đọc
    import dung_phim as DP
    voice = str(job.get('voice') or 'vina:Hải Đăng').strip()
    speed = float(job.get('toc_do') or 1.0)
    loi = [
        {
            'loi': sc['say'] or sc['heading'],
            'ai': 'mc',
            'cam': GTN.infer_vietnamese_emotion(
                sc['say'] or sc['heading'],
                idx=i,
                total=len(scenes),
                default='serious' if meta['template_id'] == 'news/editorial-press-doc' else ('curious' if i == 0 else 'neutral'),
            ),
        }
        for i, sc in enumerate(scenes)
    ]
    giong, _ = DP.doc_giong(loi, work, engine='vina' if voice.startswith('vina:') else ('edge' if voice.startswith('edge:') else 'vieneu'), speed=speed, voice=voice)
    wavs = []
    t_cur = 0.0
    for i, (sc, arr) in enumerate(zip(scenes, giong)):
        wp = os.path.join(work, f'sc_{i:02d}.wav')
        GTN._write_pcm16_wav(wp, arr, SR)
        wavs.append(wp)
        dur = max(2.2, len(arr) / float(SR))
        sc['idx'] = i
        sc['t0'] = round(t_cur, 3)
        sc['dur'] = round(dur, 3)
        sc['t1'] = round(t_cur + dur + 0.34, 3)
        sc['clean_say'] = GTN.strip_vina_tags(sc['say'] or sc['heading'])
        t_cur = sc['t1']

    total = max(2.5, t_cur + 0.6)
    mix_wav = _mix_audio(scenes, wavs, total, meta['music'], float(job.get('nhac_vol', 45)), work)

    html_doc = _build_html_doc(meta['template_id'], meta, scenes, W, H)
    html_path = os.path.join(work, 'index.html')
    with open(html_path, 'w', encoding='utf-8') as fh:
        fh.write(html_doc)

    only = job.get('_frames')
    out_mp4 = os.path.join(outdir, 'video.mp4')
    n_frames = int(total * FPS)

    with sync_playwright() as p:
        try:
            br = p.chromium.launch(args=['--allow-file-access-from-files'])
        except Exception:
            br = p.chromium.launch(args=['--allow-file-access-from-files'], channel='chrome')
        pg = br.new_page(viewport={'width': W, 'height': H})
        page_errors: list[str] = []
        pg.on('pageerror', lambda e: page_errors.append(str(e)))
        pg.goto(Path(html_path).resolve().as_uri(), wait_until='load')
        pg.wait_for_timeout(120)
        if page_errors:
            raise RuntimeError(f'Lỗi render HTML bản tin: {page_errors[0][:300]}')

        if only:
            for fi in only:
                tm = max(0.0, min(total - 0.05, fi / float(FPS)))
                pg.evaluate(f'window.renderAt({tm:.3f})')
                pg.screenshot(path=os.path.join(outdir, f'proof_{fi:04d}.jpg'), type='jpeg', quality=90)
            br.close()
            return {'ok': True, 'proofs': len(only)}

        # Ảnh bìa
        pg.evaluate('window.renderAt(0.8)')
        pg.screenshot(path=os.path.join(outdir, 'bia.jpg'), type='jpeg', quality=92)

        ff = subprocess.Popen(
            [FF, '-v', 'error', '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', str(FPS),
             '-i', '-', '-i', mix_wav, '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '21',
             '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
             '-shortest', '-movflags', '+faststart', out_mp4],
            stdin=subprocess.PIPE,
        )
        for fi in range(n_frames):
            pg.evaluate(f'window.renderAt({fi / float(FPS):.3f})')
            shot = pg.screenshot(type='jpeg', quality=86)
            ff.stdin.write(shot)
            if fi % 120 == 0:
                log(f'  Khung {fi}/{n_frames}')
        ff.stdin.close()
        assert ff.wait() == 0, 'Lỗi FFmpeg khi đóng gói MP4 bản tin'
        br.close()

    slug = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', meta['title'].lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('-')[:60] or 'ban-tin'
    final_name = f'{slug}.mp4'
    os.replace(out_mp4, os.path.join(outdir, final_name))
    info = {
        'ok': True,
        'loai': 'ban_tin',
        'template_id': meta['template_id'],
        'title': meta['title'],
        'seconds': round(total, 1),
        'file': final_name,
        'script': job.get('script', '')[:60000],
    }
    json.dump(info, open(os.path.join(outdir, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('Xong bản tin:', info['title'], f'{info["seconds"]}s')
    return info


if __name__ == '__main__':
    job_data = json.load(open(sys.argv[1], encoding='utf-8'))
    out_d = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'out')
    try:
        make(job_data, out_d)
    except Exception as e:
        import traceback
        traceback.print_exc()
        os.makedirs(out_d, exist_ok=True)
        json.dump({'ok': False, 'loai': 'ban_tin', 'error': str(e)[:1200], 'job': job_data}, open(os.path.join(out_d, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        sys.exit(1)
