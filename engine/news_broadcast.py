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
import time
import unicodedata
from pathlib import Path

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOC, 'ke_chuyen'))

import giong_tu_nhien as GTN  # noqa: E402
import io_standard as IO  # noqa: E402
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


def _split_scene_beats(text: str, dur: float) -> list[dict]:
    """Chia lời thoại dài của 1 cảnh thành các nhịp (beat) ~2.6–6.0s để đổi minh họa & chuyển động liên tục."""
    clean = re.sub(r'\s+', ' ', str(text or '')).strip()
    dur = max(1.0, float(dur or 1.0))
    if not clean:
        return [{'idx': 0, 'text': '', 'caption': '', 'stat': '', 'bt0': 0.0, 'bt1': round(dur, 3)}]

    raw_parts = [p.strip() for p in re.split(r'(?<=[.!?…])\s+', clean) if p.strip()]
    parts: list[str] = []
    for p in raw_parts:
        wc = len(p.split())
        if wc >= 24 and dur >= 6.5:
            clauses = [c.strip() for c in re.split(r'(?<=[,;:])\s+', p) if c.strip()]
            if len(clauses) >= 2:
                mid = len(clauses) // 2
                left = ' '.join(clauses[:mid]).strip()
                right = ' '.join(clauses[mid:]).strip()
                if len(left.split()) >= 6 and len(right.split()) >= 6:
                    parts.extend([left, right])
                    continue
        parts.append(p)

    # Gộp các câu quá ngắn (< 6 từ) để nhịp chuyển không giật cục
    merged: list[str] = []
    for p in parts:
        if merged and len(p.split()) < 6:
            merged[-1] = (merged[-1] + ' ' + p).strip()
        elif merged and len(merged[-1].split()) < 6:
            merged[-1] = (merged[-1] + ' ' + p).strip()
        else:
            merged.append(p)
    parts = merged or [clean]

    # Giới hạn tối đa 6 nhịp / cảnh
    while len(parts) > 6:
        parts[-2] = (parts[-2] + ' ' + parts[-1]).strip()
        parts.pop()

    weights = [max(8, len(p)) for p in parts]
    tot_w = float(sum(weights)) or 1.0
    t_cur = 0.0
    beats: list[dict] = []
    for i, (txt, w) in enumerate(zip(parts, weights)):
        span = dur * (w / tot_w)
        bt1 = dur if i == len(parts) - 1 else round(t_cur + span, 3)
        st_m = re.search(r'(\d+(?:[.,]\d+)?\s*(?:%|tỷ|triệu|nghìn|đô|năm|giờ|ngày|USD)?)', txt, re.I)
        cap_words = txt.strip().rstrip('.!?…').split()
        cap = ' '.join(cap_words)
        if len(cap) > 84:
            sub = cap[:85]
            sp = sub.rfind(' ')
            cap = (sub[:sp] if sp > 36 else cap[:84]).rstrip(' ,;:-–—|') + '…'
        beats.append({
            'idx': i,
            'text': txt,
            'caption': cap,
            'stat': (st_m.group(1).strip() if st_m else ''),
            'bt0': round(t_cur, 3),
            'bt1': bt1,
        })
        t_cur = bt1
    return beats


def _build_html_doc(template_id: str, meta: dict, scenes_data: list[dict], W: int, H: int, env: list[float] | None = None) -> str:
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
        'env': env or [],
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
#stage{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:#040c24;}}
.nb-layer{{position:absolute;inset:0;width:{W}px;height:{H}px;overflow:hidden;transform:translateZ(0);will-change:transform,opacity,clip-path;}}
.nb-stinger{{position:absolute;top:-15%;bottom:-15%;width:120px;pointer-events:none;z-index:200;transform:skewX(-18deg);}}
.nb-vignette{{position:absolute;inset:0;pointer-events:none;z-index:180;background:radial-gradient(ellipse at 50% 48%,rgba(0,0,0,0) 58%,rgba(4,6,14,0.30) 100%);}}
.nb-global-prog{{position:absolute;left:0;right:0;bottom:0;height:4px;z-index:210;background:rgba(255,255,255,0.16);pointer-events:none;}}
.nb-global-prog>i{{display:block;height:100%;background:linear-gradient(90deg,#38bdf8,#facc15,#ef4444);}}
.esc-sub{{position:fixed;left:50%;transform:translateX(-50%);max-width:{int(W * 0.90)}px;padding:12px 26px;border-radius:18px;font-weight:800;font-size:{40 if H > W else 34}px;line-height:1.25;text-align:center;z-index:80;box-shadow:0 12px 32px rgba(0,0,0,0.45);}}
.hl-word{{color:#facc15;}}
@keyframes pulseDot{{0%,100%{{opacity:1;}}50%{{opacity:.35;}}}}
.ticker-bar{{position:fixed;left:0;right:0;bottom:0;height:{66 if H > W else 58}px;background:#ffffff;color:#0b1437;display:flex;align-items:center;z-index:90;border-top:4px solid #e51923;overflow:hidden;}}
.ticker-label{{flex:none;height:100%;padding:0 28px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:{26 if H > W else 24}px;letter-spacing:.06em;color:#fff;white-space:nowrap;}}
.ticker-track{{flex:1;overflow:hidden;white-space:nowrap;font-weight:800;font-size:{26 if H > W else 24}px;color:#0b1437;padding-left:20px;}}
</style>
</head>
<body>
<div id="stage"><div id="nb-prev" class="nb-layer" style="display:none;z-index:1;"></div><div id="nb-cur" class="nb-layer" style="z-index:2;"></div><div id="nb-stinger" class="nb-stinger" style="display:none;"></div><div class="nb-vignette"></div><div class="nb-global-prog"><i id="nb-prog-bar" style="width:0%"></i></div></div>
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

function globeSvg(color, tAbs) {{
  const r = Math.round(Math.min(W, H) * (PORT ? 0.45 : 0.56));
  const cx = Math.round(W/2), cy = Math.round(H * (PORT ? 0.46 : 0.50));
  const rot = ((tAbs * 5.5) % 360).toFixed(2);
  const pulse = (1 + 0.035 * Math.sin(tAbs * 1.4)).toFixed(3);
  const nodes = [0, 1, 2].map(i => {{
    const ang = tAbs * (0.55 + i * 0.18) + i * 2.09;
    const rx = r * (0.74 + (i % 2) * 0.26);
    const ry = r * (0.33 + i * 0.14);
    const nx = (cx + Math.cos(ang) * rx).toFixed(1);
    const ny = (cy + Math.sin(ang) * ry).toFixed(1);
    return `<circle cx="${{nx}}" cy="${{ny}}" r="${{6 + (i % 2) * 2}}" fill="${{color}}" fill-opacity="0.95"/><circle cx="${{nx}}" cy="${{ny}}" r="${{14 + Math.sin(tAbs * 3 + i) * 4}}" fill="none" stroke="${{color}}" stroke-width="1.5" stroke-opacity="0.5"/>`;
  }}).join('');
  return `<svg viewBox="0 0 ${{W}} ${{H}}" style="position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:0">
    <g fill="none" stroke="${{color}}" stroke-width="1.6" transform="translate(${{cx}},${{cy}}) scale(${{pulse}}) translate(${{-cx}},${{-cy}})">
      <circle cx="${{cx}}" cy="${{cy}}" r="${{r}}"/>
      <circle cx="${{cx}}" cy="${{cy}}" r="${{Math.round(r*0.76)}}" stroke-dasharray="7 9" transform="rotate(${{rot}} ${{cx}} ${{cy}})"/>
      <circle cx="${{cx}}" cy="${{cy}}" r="${{Math.round(r*1.12)}}" stroke-dasharray="3 18" stroke-opacity="0.55" transform="rotate(${{(-rot * 0.6).toFixed(2)}} ${{cx}} ${{cy}})"/>
      <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{r}}" ry="${{Math.round(r*0.33)}}"/>
      <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{r}}" ry="${{Math.round(r*0.66)}}"/>
      <g transform="rotate(${{(rot * 0.35).toFixed(2)}} ${{cx}} ${{cy}})">
        <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{Math.round(r*0.40)}}" ry="${{r}}"/>
        <ellipse cx="${{cx}}" cy="${{cy}}" rx="${{Math.round(r*0.74)}}" ry="${{r}}"/>
      </g>
      <line x1="${{cx-r}}" y1="${{cy}}" x2="${{cx+r}}" y2="${{cy}}"/>
      <line x1="${{cx}}" y1="${{cy-r}}" x2="${{cx}}" y2="${{cy+r}}"/>
    </g>
    ${{nodes}}
  </svg>`;
}}

function eqBarsHtml(tAbs, color, accent, nBars) {{
  const count = nBars || 10;
  const fi = Math.min(Math.max(0, Math.floor(tAbs * 24)), Math.max(0, (DATA.env || []).length - 1));
  const amp = (DATA.env && DATA.env.length) ? (DATA.env[fi] || 0.08) : (0.35 + 0.3 * Math.abs(Math.sin(tAbs * 6.5)));
  const bars = [];
  for (let i = 0; i < count; i++) {{
    const wave = 0.42 + 0.58 * Math.abs(Math.sin(tAbs * (7.2 + i * 0.7) + i * 0.9));
    const h = Math.max(6, Math.round(6 + 26 * Math.min(1, amp * 1.15 + 0.14) * wave));
    const fill = (i % 3 === 0) ? accent : color;
    bars.push(`<span style="width:4px;height:${{h}}px;border-radius:3px;background:${{fill}};display:inline-block;"></span>`);
  }}
  return `<div style="display:inline-flex;align-items:center;gap:3px;height:34px;padding:0 6px;">${{bars.join('')}}</div>`;
}}

function ambientStudioHtml(pal, tAbs, isLight) {{
  const sweepX = -35 + ((tAbs * 18) % 170);
  const gridShift = Math.round((tAbs * 22) % 64);
  const dots = [];
  for (let i = 0; i < 8; i++) {{
    const px = (12 + ((i * 13 + Math.sin(tAbs * (0.4 + i * 0.08) + i) * 6) % 86)).toFixed(1);
    const py = (10 + ((i * 17 + Math.cos(tAbs * (0.35 + i * 0.06) + i * 1.7) * 5) % 80)).toFixed(1);
    const sz = 8 + (i % 3) * 6;
    const op = (isLight ? 0.08 : 0.10 + 0.07 * Math.sin(tAbs * 1.6 + i)).toFixed(2);
    dots.push(`<div style="position:fixed;left:${{px}}%;top:${{py}}%;width:${{sz}}px;height:${{sz}}px;border-radius:50%;background:${{i % 2 === 0 ? pal : '#ffffff'}};opacity:${{op}};pointer-events:none;z-index:1;"></div>`);
  }}
  const lineCol = isLight ? 'rgba(20,22,28,0.045)' : 'rgba(255,255,255,0.045)';
  return `<div style="position:fixed;inset:0;background-image:linear-gradient(${{lineCol}} 1px,transparent 1px),linear-gradient(90deg,${{lineCol}} 1px,transparent 1px);background-size:64px 64px;background-position:${{gridShift}}px ${{Math.round(gridShift * 0.6)}}px;pointer-events:none;z-index:1;"></div>
    <div style="position:fixed;top:-20%;bottom:-20%;left:${{sweepX.toFixed(1)}}%;width:26%;transform:skewX(-18deg);background:linear-gradient(90deg,transparent,${{isLight ? 'rgba(255,255,255,0.16)' : 'rgba(255,255,255,0.065)'}},transparent);pointer-events:none;z-index:1;"></div>
    ${{dots.join('')}}`;
}}

function activeBeatInfo(sc, tRel) {{
  const beats = (sc.beats && sc.beats.length) ? sc.beats : [];
  if (!beats.length) return {{ bi: 0, total: 1, beat: null, bRel: tRel, bEase: 1 }};
  let bi = beats.findIndex(b => tRel >= b.bt0 && tRel < b.bt1);
  if (bi < 0) bi = beats.length - 1;
  const bt = beats[bi];
  const bRel = Math.max(0, tRel - bt.bt0);
  const bEnt = Math.min(1, bRel / 0.38);
  const bEase = 1 - Math.pow(1 - bEnt, 3);
  return {{ bi, total: beats.length, beat: bt, bRel, bEase }};
}}

function timecodeStr(tAbs) {{
  const tot = Math.max(0, tAbs);
  const mm = String(Math.floor(tot / 60)).padStart(2, '0');
  const ss = String(Math.floor(tot % 60)).padStart(2, '0');
  const ff = String(Math.floor((tot % 1) * 24)).padStart(2, '0');
  return `${{mm}}:${{ss}}:${{ff}}`;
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
  const enter = Math.min(1, tRel / 0.40);
  const ease = 1 - Math.pow(1 - enter, 3);
  const settle = (tRel > sc.dur - 0.18) ? Math.max(0.88, 1 - ((tRel - (sc.dur - 0.18)) / 0.18) * 0.12) : 1;
  const padX = PORT ? 54 : 96;
  const topY = PORT ? 245 : 104;
  const slideY = Math.round((1 - ease) * 34);
  const dotOp = (0.42 + 0.58 * Math.abs(Math.sin(tAbs * 4.8))).toFixed(2);
  const mode = sc.layout || (sc.quote ? 'quote_wire' : sc.img_uri ? 'media_desk' : sc.stat ? 'stat_flash' : sc.points.length >= 2 ? 'bullet_brief' : 'headline_desk');
  const biInfo = activeBeatInfo(sc, tRel);
  const bt = biInfo.beat;
  const floatY = (Math.sin(tAbs * 2.1) * 6).toFixed(1);
  const breathe = (1 + 0.025 * Math.sin(tAbs * 1.45)).toFixed(3);
  const activeCompUri = (bt && bt.comp_uri) ? bt.comp_uri : sc.comp_uri;
  const activeCompName = (bt && bt.comp_name) ? bt.comp_name : sc.comp_name;
  const scenePct = Math.min(100, Math.max(0, (tRel / Math.max(0.1, sc.dur)) * 100)).toFixed(2);
  const beatSlideY = Math.round((1 - biInfo.bEase) * 26);

  const beatDots = biInfo.total >= 2
    ? `<div style="display:flex;gap:8px;align-items:center;margin-top:16px;">${{Array.from({{length: biInfo.total}}, (_, k) => `<span style="height:6px;width:${{k === biInfo.bi ? 38 : 14}}px;border-radius:999px;background:${{k === biInfo.bi ? p.gold : 'rgba(255,255,255,0.28)'}};display:inline-block;"></span>`).join('')}}</div>`
    : '';

  const beatGraphicCard = activeCompUri
    ? `<div style="flex:none;width:${{PORT ? 256 : 230}}px;height:${{PORT ? 256 : 230}}px;background:#fcf8ec;border-radius:18px;padding:12px;border:3.5px solid ${{p.gold}};box-shadow:0 14px 32px rgba(0,0,0,0.36);display:flex;align-items:center;justify-content:center;transform:translateY(${{floatY}}px) scale(${{breathe}});">
        <img src="${{activeCompUri}}" style="width:100%;height:100%;object-fit:contain;" />
      </div>`
    : '';

  let bodyHtml = '';
  const pt = sc.points[0] || {{ num: String(idx + 1).padStart(2, '0'), title: sc.heading, sub: 'Đang cập nhật chi tiết' }};
  if (mode === 'media_desk' && sc.img_uri && biInfo.bi === 0) {{
    const z = (1 + 0.08 * (tRel / Math.max(1, sc.dur))).toFixed(3);
    const px = (Math.sin(tAbs * 0.55) * 14).toFixed(1);
    bodyHtml = `<div style="margin-top:24px;border-radius:16px;overflow:hidden;border:4px solid ${{p.gold}};height:${{PORT ? 500 : 350}}px;position:relative;box-shadow:0 18px 46px rgba(0,0,0,0.45);">
      <img src="${{sc.img_uri}}" style="width:100%;height:100%;object-fit:cover;transform:scale(${{z}}) translateX(${{px}}px);" />
      ${{sc.credit ? `<div style="position:absolute;right:14px;bottom:14px;background:rgba(0,0,0,0.68);color:#f8fafc;padding:4px 12px;border-radius:8px;font-size:18px;">${{esc(sc.credit)}}</div>` : ''}}
    </div>${{beatDots}}`;
  }} else if (mode === 'stat_flash' && sc.stat && biInfo.bi === 0) {{
    bodyHtml = `<div style="margin-top:24px;background:${{p.subbox_bg}};border:2px solid rgba(255,255,255,0.20);border-left:8px solid ${{p.gold}};border-radius:14px;padding:30px 34px;display:flex;align-items:center;gap:26px;transform:translateY(${{beatSlideY}}px);opacity:${{biInfo.bEase.toFixed(3)}};">
      <div style="font-size:${{PORT ? 94 : 84}}px;font-weight:900;color:${{p.gold}};line-height:1;">${{esc(sc.stat)}}</div>
      <div style="flex:1;font-size:${{PORT ? 34 : 30}}px;font-weight:700;color:#ffffff;line-height:1.3;">${{esc(sc.stat_label || pt.title)}}</div>
      ${{beatGraphicCard}}
    </div>${{beatDots}}`;
  }} else if (mode === 'quote_wire' && sc.quote && biInfo.bi === 0) {{
    bodyHtml = `<div style="margin-top:24px;background:${{p.subbox_bg}};border:2px solid rgba(255,255,255,0.20);border-left:8px solid ${{p.accent}};border-radius:14px;padding:30px 34px;transform:translateY(${{beatSlideY}}px);opacity:${{biInfo.bEase.toFixed(3)}};">
      <div style="font-size:${{PORT ? 36 : 32}}px;font-style:italic;font-weight:600;color:#f8fafc;line-height:1.38;">“${{esc(sc.quote)}}”</div>
      <div style="margin-top:16px;font-size:24px;font-weight:800;color:${{p.gold}};letter-spacing:.04em;">— ${{esc(sc.quote_by || 'Nguồn tin')}}</div>
    </div>${{beatDots}}`;
  }} else if (mode === 'bullet_brief' && sc.points.length) {{
    const activePt = Math.min(sc.points.length - 1, biInfo.bi);
    bodyHtml = sc.points.slice(0, 3).map((item, ki) => {{
      const isAct = ki === activePt;
      return `<div style="margin-top:16px;background:${{p.subbox_bg}};border:${{isAct ? '2.5px' : '1.5px'}} solid ${{isAct ? p.gold : 'rgba(255,255,255,0.16)'}};border-left:8px solid ${{isAct ? p.accent : p.gold}};border-radius:12px;padding:18px 24px;display:flex;gap:18px;align-items:center;opacity:${{isAct ? 1 : 0.72}};transform:translateX(${{isAct ? Math.round((1 - biInfo.bEase) * 18) : 0}}px);">
        <div style="flex:none;background:${{isAct ? p.accent : 'rgba(255,255,255,0.16)'}};color:${{p.accent_fg}};font-weight:900;font-size:26px;padding:8px 14px;border-radius:8px;">${{esc(item.num)}}</div>
        <div style="flex:1;">
          <div style="font-size:${{PORT ? 33 : 27}}px;font-weight:800;color:#fff;line-height:1.25;">${{esc(item.title)}}</div>
          ${{item.sub ? `<div style="margin-top:5px;font-size:${{PORT ? 23 : 21}}px;font-weight:600;color:${{p.gold}};">${{esc(item.sub)}}</div>` : ''}}
        </div>
      </div>`;
    }}).join('') + beatDots;
  }} else {{
    const showBeatBox = biInfo.total >= 2 && bt && bt.caption;
    const badgeTxt = showBeatBox
      ? `Ý ${{String(biInfo.bi + 1).padStart(2, '0')}} / ${{String(biInfo.total).padStart(2, '0')}}`
      : esc(pt.num);
    const mainTxt = showBeatBox ? bt.caption : pt.title;
    const subTxt = (showBeatBox && bt.stat)
      ? `Số liệu: ${{bt.stat}} · ${{activeCompName || 'Phân tích'}}`
      : (activeCompName || pt.sub || 'Đang cập nhật chi tiết');
    bodyHtml = `<div style="margin-top:26px;background:${{p.subbox_bg}};border:2px solid rgba(255,255,255,0.22);border-left:8px solid ${{p.gold}};border-radius:16px;padding:26px 28px;display:flex;gap:24px;align-items:center;box-shadow:0 18px 42px rgba(0,0,0,0.34);transform:translateY(${{beatSlideY}}px);opacity:${{(0.15 + 0.85 * biInfo.bEase).toFixed(3)}};">
      <div style="flex:1;min-width:0;">
        <div style="display:inline-flex;align-items:center;gap:10px;background:${{p.accent}};color:${{p.accent_fg}};font-weight:900;font-size:23px;padding:6px 15px;border-radius:8px;margin-bottom:14px;">
          <span>${{badgeTxt}}</span>
        </div>
        <div style="font-size:${{fitFont(mainTxt, PORT ? 36 : 31, 48, PORT ? 26 : 24)}}px;font-weight:800;color:#fff;line-height:1.30;overflow-wrap:break-word;">${{esc(mainTxt)}}</div>
        <div style="margin-top:12px;font-size:${{PORT ? 23 : 21}}px;font-weight:700;color:${{p.gold}};">${{esc(subTxt)}}</div>
        ${{beatDots}}
      </div>
      ${{beatGraphicCard}}
    </div>`;
  }}

  const tickOff = -Math.round((tAbs * 155) % 2400);
  const beatPill = biInfo.total >= 2 ? `<span style="margin-left:10px;color:${{p.gold}};">• ${{String(biInfo.bi + 1).padStart(2, '0')}}/${{String(biInfo.total).padStart(2, '0')}}</span>` : '';
  return `
    <div style="position:fixed;inset:0;background:linear-gradient(165deg,${{p.bg1}} 0%,${{p.bg2}} 100%);z-index:0;"></div>
    <div style="position:fixed;inset:0;background:radial-gradient(circle at ${{(50 + Math.sin(tAbs * 0.4) * 14).toFixed(1)}}% ${{(40 + Math.cos(tAbs * 0.35) * 8).toFixed(1)}}%,${{p.spot}},transparent 62%);z-index:0;"></div>
    ${{globeSvg(p.globe, tAbs)}}
    ${{ambientStudioHtml(p.gold, tAbs, false)}}
    <div style="position:fixed;top:0;left:0;height:6px;width:${{scenePct}}%;background:linear-gradient(90deg,${{p.accent}},${{p.gold}});z-index:95;"></div>
    <div style="position:relative;z-index:5;padding:${{topY}}px ${{padX}}px 0;transform:translateY(${{slideY}}px);opacity:${{(ease * settle).toFixed(3)}};">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;gap:14px;">
        <div style="display:inline-flex;align-items:center;gap:10px;background:${{p.accent}};color:${{p.accent_fg}};padding:9px 20px;border-radius:10px;font-weight:900;font-size:${{PORT ? 26 : 23}}px;letter-spacing:.05em;box-shadow:0 8px 24px rgba(0,0,0,0.35);">
          <span style="width:12px;height:12px;border-radius:50%;background:#fff;opacity:${{dotOp}};display:inline-block;"></span>
          ${{esc(DATA.meta.live_label || 'TRỰC TIẾP')}}
          ${{eqBarsHtml(tAbs, '#ffffff', p.gold, 8)}}
        </div>
        <div style="background:rgba(255,255,255,0.10);border:1.5px solid rgba(255,255,255,0.22);color:#e2e8f0;padding:9px 18px;border-radius:10px;font-weight:800;font-size:${{PORT ? 22 : 20}}px;letter-spacing:.06em;white-space:nowrap;">
          BẢN TIN #${{String(idx + 1).padStart(2, '0')}}${{beatPill}}
        </div>
      </div>
      <div style="background:${{p.accent}};color:${{p.accent_fg}};padding:15px 26px;border-radius:12px 12px 0 0;font-weight:900;font-size:${{PORT ? 34 : 28}}px;letter-spacing:.04em;text-transform:uppercase;display:flex;justify-content:space-between;align-items:center;">
        <span>${{esc(sc.kicker || 'TIN NÓNG')}}</span>
        <span style="font-size:20px;opacity:0.88;font-variant-numeric:tabular-nums;">${{timecodeStr(tAbs)}}</span>
      </div>
      <div style="background:${{p.card_bg}};color:${{p.card_ink}};padding:${{PORT ? '22px 26px' : '20px 32px'}};border-radius:0 0 12px 12px;font-weight:900;font-size:${{fitFont(sc.heading, PORT ? 44 : 46, 34, PORT ? 28 : 30)}}px;line-height:1.18;text-transform:uppercase;overflow-wrap:break-word;word-break:normal;box-shadow:0 16px 40px rgba(0,0,0,0.38);">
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
  const enter = Math.min(1, tRel / 0.38);
  const ease = 1 - Math.pow(1 - enter, 3);
  const biInfo = activeBeatInfo(sc, tRel);
  const bt = biInfo.beat;
  const z = (1 + 0.08 * (tRel / Math.max(1, sc.dur))).toFixed(3);
  const panX = (Math.sin(tAbs * 0.45 + idx) * 14).toFixed(1);
  const panY = (Math.cos(tAbs * 0.35 + idx) * 8).toFixed(1);
  const floatY = (Math.sin(tAbs * 2.0) * 6).toFixed(1);
  const mediaFilter = (idx % 2 === 0) ? 'filter:grayscale(100%) contrast(1.18) brightness(1.02);' : 'filter:contrast(1.08) saturate(1.05);';
  const activeCompUri = (bt && bt.comp_uri) ? bt.comp_uri : sc.comp_uri;
  const activeCompName = (bt && bt.comp_name) ? bt.comp_name : sc.comp_name;
  const scenePct = Math.min(100, Math.max(0, (tRel / Math.max(0.1, sc.dur)) * 100)).toFixed(2);
  const beatCallout = (biInfo.total >= 2 && bt && bt.caption)
    ? `<div style="margin-top:16px;display:inline-flex;align-items:center;gap:12px;background:rgba(15,23,42,0.88);border-left:5px solid ${{ep.accent}};color:#f8fafc;padding:10px 18px;border-radius:8px;font-size:${{PORT ? 22 : 20}}px;font-weight:700;max-width:100%;transform:translateY(${{Math.round((1 - biInfo.bEase) * 14)}}px);opacity:${{(0.25 + 0.75 * biInfo.bEase).toFixed(3)}};">
        <span style="color:${{ep.accent}};font-weight:900;white-space:nowrap;">ĐIỂM ${{biInfo.bi + 1}}/${{biInfo.total}}</span>
        <span style="line-height:1.25;">${{esc(trimWords(bt.caption, 66))}}</span>
      </div>`
    : '';

  const compCard = activeCompUri
    ? `<div style="width:100%;height:100%;background:radial-gradient(circle at 50% 42%,#fffdf7,#f0e8d6);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:28px;transform:translateY(${{Math.round((1 - biInfo.bEase) * 18)}}px);opacity:${{(0.3 + 0.7 * biInfo.bEase).toFixed(3)}};">
        <img src="${{activeCompUri}}" style="width:82%;height:78%;object-fit:contain;transform:scale(${{z}}) translateY(${{floatY}}px);" />
        <div style="margin-top:12px;background:#1e1b18;color:#facc15;padding:6px 18px;border-radius:999px;font-size:19px;font-weight:800;letter-spacing:.03em;max-width:94%;text-align:center;line-height:1.25;">${{esc(trimWords(activeCompName || sc.kicker || 'MINH HỌA', 42).toUpperCase())}}</div>
      </div>`
    : `<div style="width:100%;height:100%;background:radial-gradient(circle at 30% 30%,#334155,#0f172a);display:flex;align-items:center;justify-content:center;color:rgba(255,255,255,0.45);font-size:26px;font-weight:800;letter-spacing:.12em;">HỒ SƠ TƯ LIỆU</div>`;
  // Từ nhịp 2 trở đi: luân phiên hiển thị minh họa thành phần vẽ tay mới của đúng câu đó
  const mediaBlock = (sc.img_uri && (biInfo.bi === 0 || !activeCompUri))
    ? `<img src="${{sc.img_uri}}" style="width:100%;height:100%;object-fit:cover;transform:scale(${{z}}) translate(${{panX}}px,${{panY}}px);${{mediaFilter}}" />`
    : compCard;
  const dateline = sc.dateline || `${{sc.kicker || 'TIÊU ĐIỂM'}} • 2026`;
  const autoStat = (bt && bt.stat) || sc.stat || ((sc.heading + ' ' + (sc.clean_say || '')).match(/(\\d+(?:[.,]\\d+)?\\s*(?:%|tỷ|triệu|nghìn|đô|năm|giờ|ngày)?)/i)?.[1] || `#${{String(idx + 1).padStart(2, '0')}}`);
  const summaryTxt = (biInfo.total >= 2 && bt && bt.caption) ? bt.caption : trimWords((sc.clean_say || sc.heading || '').split(/[.!?]/)[0], 130);
  const edOverlay = `
    <div style="position:fixed;top:0;left:0;height:6px;width:${{scenePct}}%;background:${{ep.accent}};z-index:95;"></div>
    <div style="position:fixed;top:18px;right:${{PORT ? 36 : 48}}px;display:inline-flex;align-items:center;gap:10px;background:rgba(12,15,22,0.72);color:#f8fafc;padding:5px 14px;border-radius:999px;font-size:17px;font-weight:800;font-variant-numeric:tabular-nums;z-index:92;border:1px solid rgba(255,255,255,0.18);">
      ${{eqBarsHtml(tAbs, '#f8fafc', ep.accent, 6)}}
      <span>${{timecodeStr(tAbs)}}</span>
    </div>
    ${{ambientStudioHtml(ep.accent, tAbs, ep.light)}}`;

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
    const pts = (biInfo.total >= 2 && sc.beats && sc.beats.length)
      ? sc.beats.slice(0, 4).map((b, pi) => `MỐC 0${{pi + 1}} — ${{b.caption}}`)
      : [
          `MỐC 0${{Math.max(1, idx)}} — ${{sc.kicker || 'BỐI CẢNH'}}`,
          sc.heading,
          summaryTxt || 'Diễn biến đang được cập nhật',
        ];
    const actNode = Math.min(pts.length - 1, biInfo.bi);
    content = `
      <div style="position:fixed;inset:0;background:linear-gradient(155deg,#111827 0%,#1f2937 100%);z-index:0;"></div>
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;padding:${{PORT ? '110px 58px 250px' : '72px 96px 120px'}};gap:26px;opacity:${{ease.toFixed(3)}};">
        <div style="display:inline-block;align-self:flex-start;background:#facc15;color:#111827;padding:8px 20px;font-size:22px;font-weight:900;letter-spacing:.1em;">DÒNG THỜI GIAN · ${{esc(dateline)}}</div>
        <div style="display:flex;flex-direction:${{PORT ? 'column' : 'row'}};gap:34px;align-items:stretch;">
          <div style="flex:1;border-left:5px solid #facc15;padding-left:28px;display:flex;flex-direction:column;gap:24px;justify-content:center;">
            ${{pts.map((pt, pi) => `
              <div style="position:relative;opacity:${{pi === actNode ? 1 : 0.65}};transform:translateX(${{pi === actNode ? Math.round((1 - biInfo.bEase) * 16) : 0}}px);">
                <div style="position:absolute;left:-40px;top:8px;width:20px;height:20px;border-radius:50%;background:${{pi === actNode ? '#ef4444' : '#facc15'}};border:4px solid #111827;box-shadow:${{pi === actNode ? '0 0 0 6px rgba(239,68,68,0.35)' : 'none'}};"></div>
                <div style="font-size:${{pi === actNode ? (PORT ? 36 : 34) : 25}}px;font-weight:${{pi === actNode ? 900 : 700}};color:${{pi === actNode ? '#ffffff' : '#cbd5e1'}};line-height:1.25;">${{esc(pt)}}</div>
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
      <div style="position:relative;z-index:5;width:100%;height:100%;display:flex;flex-direction:${{PORT ? 'column' : 'row'}};align-items:center;justify-content:${{PORT ? 'center' : 'space-between'}};padding:${{PORT ? '110px 56px 250px' : '90px 80px 120px 96px'}};gap:${{PORT ? 52 : 48}}px;opacity:${{ease.toFixed(3)}};">
        <div style="flex:${{PORT ? 'none' : '1'}};width:${{PORT ? '100%' : 'auto'}};">
          ${{topLines.map(ln => `<div style="font-size:${{heroTopSz}}px;font-weight:900;color:${{ep.fg}};line-height:1.06;letter-spacing:-.02em;overflow-wrap:break-word;word-break:normal;">${{esc(ln)}}</div>`).join('')}}
          <div style="display:inline-block;margin-top:14px;background:${{ep.bar_bg}};color:${{ep.bar_fg}};padding:8px 22px;font-size:${{heroHlSz}}px;font-weight:900;line-height:1.10;max-width:100%;box-shadow:0 10px 28px rgba(0,0,0,0.28);">${{esc(hlBar)}}</div>
          <div style="margin-top:36px;">
            <span style="display:inline-flex;align-items:center;gap:10px;background:${{ep.pill}};color:${{ep.pill_fg}};padding:10px 20px;border-radius:8px;font-size:24px;font-weight:800;">
              <span style="width:10px;height:10px;border-radius:50%;background:${{ep.accent}};display:inline-block;"></span>
              ${{esc(dateline)}}
            </span>
          </div>
          ${{beatCallout}}
        </div>
        <div style="width:${{imgW}};height:${{imgH}};flex:none;border:12px solid #f6f2ea;box-shadow:0 24px 60px rgba(0,0,0,0.48);overflow:hidden;position:relative;transform:translateX(${{Math.round((1-ease)*36)}}px);">
          ${{mediaBlock}}
          ${{sc.credit ? `<div style="position:absolute;right:12px;bottom:12px;background:rgba(10,12,18,0.72);color:#fff;padding:4px 10px;font-size:16px;font-weight:600;">${{esc(sc.credit)}}</div>` : ''}}
        </div>
      </div>`;
  }}

  return `${{content}}${{edOverlay}}${{subHtml(sc, tRel, 'rgba(12,15,22,0.92)', 'rgba(255,255,255,0.20)', '#f8fafc', '#facc15', PORT ? 120 : 42)}}`;
}}

const _PREV_CV = document.getElementById('nb-prev');
const _CUR_CV = document.getElementById('nb-cur');
const _STINGER = document.getElementById('nb-stinger');
const _PROG_BAR = document.getElementById('nb-prog-bar');
const TRANS_DUR = 0.38;

function _renderSceneHtml(sc, idx, tRel, tAbs) {{
  return DATA.template_id === 'news/editorial-press-doc'
    ? renderEditorial(sc, idx, tRel, tAbs)
    : renderBroadcast(sc, idx, tRel, tAbs);
}}

window.renderAt = function(t) {{
  let idx = DATA.scenes.findIndex(s => t >= s.t0 && t < s.t1);
  if (idx < 0) idx = DATA.scenes.length - 1;
  const sc = DATA.scenes[idx];
  const tRel = Math.max(0, t - sc.t0);
  const totDur = Math.max(0.1, (DATA.scenes[DATA.scenes.length - 1]?.t1 || 1));
  if (_PROG_BAR) _PROG_BAR.style.width = `${{Math.min(100, Math.max(0, (t / totDur) * 100)).toFixed(2)}}%`;

  if (idx > 0 && tRel < TRANS_DUR) {{
    const prevSc = DATA.scenes[idx - 1];
    const u = Math.max(0, Math.min(1, tRel / TRANS_DUR));
    const eo = 1 - Math.pow(1 - u, 3);
    const e = u * u * (3 - 2 * u);
    const mid = Math.sin(Math.PI * u);
    _PREV_CV.style.display = 'block';
    _PREV_CV.innerHTML = _renderSceneHtml(prevSc, idx - 1, Math.max(0, prevSc.dur), Math.max(prevSc.t0, prevSc.t1 - 0.01));
    _CUR_CV.innerHTML = _renderSceneHtml(sc, idx, tRel, t);

    if (DATA.template_id === 'news/broadcast-modern') {{
      // Broadcast Stinger Wipe: smooth cubic diagonal reveal + accent light-sweep bar
      const pct = (-18 + eo * 136).toFixed(2);
      _PREV_CV.style.transform = `translate3d(${{(-eo * 3.5).toFixed(2)}}%,0,0) scale(1)`;
      _PREV_CV.style.opacity = '1';
      _PREV_CV.style.clipPath = 'none';
      _CUR_CV.style.clipPath = `polygon(-10% 0, ${{pct}}% 0, ${{(parseFloat(pct) - 14).toFixed(2)}}% 100%, -25% 100%)`;
      _CUR_CV.style.transform = `translate3d(0,0,0) scale(${{(1 + (1 - eo) * 0.024).toFixed(4)}})`;
      _CUR_CV.style.opacity = '1';
      if (_STINGER) {{
        _STINGER.style.display = 'block';
        _STINGER.style.left = `calc(${{pct}}% - 60px)`;
        _STINGER.style.background = `linear-gradient(90deg,transparent,${{DATA.pal.accent}},${{DATA.pal.gold}},#ffffff,transparent)`;
        _STINGER.style.opacity = (0.9 * mid).toFixed(3);
      }}
    }} else {{
      // Editorial Press Doc: rotating Slide-Push / Feathered Shutter Reveal / Cross-Dissolve
      const mode = idx % 3;
      if (_STINGER) _STINGER.style.display = 'none';
      if (mode === 0) {{
        _PREV_CV.style.clipPath = 'none';
        _PREV_CV.style.opacity = (1 - e * 0.35).toFixed(3);
        _PREV_CV.style.transform = `translate3d(${{(-eo * 28).toFixed(2)}}%,0,0) scale(1)`;
        _CUR_CV.style.clipPath = 'none';
        _CUR_CV.style.opacity = '1';
        _CUR_CV.style.transform = `translate3d(${{((1 - eo) * 100).toFixed(2)}}%,0,0) scale(1)`;
        _CUR_CV.style.boxShadow = '-28px 0 64px rgba(0,0,0,0.48)';
      }} else if (mode === 1) {{
        const pct = (-12 + eo * 124).toFixed(2);
        _PREV_CV.style.clipPath = 'none';
        _PREV_CV.style.opacity = '1';
        _PREV_CV.style.transform = 'translate3d(0,0,0) scale(1)';
        _CUR_CV.style.clipPath = `polygon(-10% 0, ${{pct}}% 0, ${{(parseFloat(pct) - 10).toFixed(2)}}% 100%, -20% 100%)`;
        _CUR_CV.style.transform = `translate3d(0,0,0) scale(${{(1 + (1 - eo) * 0.025).toFixed(4)}})`;
        _CUR_CV.style.opacity = '1';
        _CUR_CV.style.boxShadow = 'none';
      }} else {{
        _PREV_CV.style.clipPath = 'none';
        _PREV_CV.style.opacity = '1';
        _PREV_CV.style.transform = `translate3d(0,0,0) scale(${{(1 + e * 0.022).toFixed(4)}})`;
        _CUR_CV.style.clipPath = 'none';
        _CUR_CV.style.opacity = e.toFixed(3);
        _CUR_CV.style.transform = `translate3d(0,0,0) scale(${{(1.03 - e * 0.03).toFixed(4)}})`;
        _CUR_CV.style.boxShadow = 'none';
      }}
    }}
  }} else {{
    _PREV_CV.style.display = 'none';
    _PREV_CV.style.clipPath = 'none';
    _CUR_CV.style.clipPath = 'none';
    _CUR_CV.style.opacity = '1';
    _CUR_CV.style.transform = 'translate3d(0,0,0) scale(1)';
    _CUR_CV.style.boxShadow = 'none';
    if (_STINGER) _STINGER.style.display = 'none';
    _CUR_CV.innerHTML = _renderSceneHtml(sc, idx, tRel, t);
  }}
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
    y = IO.sanitize_pcm(y, sr=SR, peak_ceiling=0.92, fade_ms=8.0)
    out_wav = os.path.join(work, 'news_mix.wav')
    GTN._write_pcm16_wav(out_wav, y, SR)
    # Envelope RMS theo từng khung FPS để cột sóng âm thanh nhún thật theo giọng đọc
    hop = max(1, SR // FPS)
    n_env = int(total * FPS) + 2
    env_vals: list[float] = []
    vo_slice = vo[:out_n]
    rms_all = []
    for k in range(n_env):
        seg = vo_slice[k * hop:(k + 1) * hop]
        rms_all.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    p95 = float(np.percentile(rms_all, 95)) if rms_all else 1.0
    norm = max(0.02, p95)
    env_vals = [round(min(1.0, r / norm), 2) for r in rms_all]
    return out_wav, env_vals


def make(job: dict, outdir: str) -> dict:
    from playwright.sync_api import sync_playwright
    job = IO.normalize_job(job, 'ban_tin')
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

    # Tìm ảnh tư liệu thực tế + ghép thành phần vẽ tay từ kho 7.600+ hình
    seen_urls: set[str] = set()
    used_comps: list[str] = []
    comp_cat = SC.load_catalog()
    comp_uri_cache: dict[str, tuple[str, str]] = {}

    def _get_comp_uri(cid: str) -> tuple[str, str]:
        if cid in comp_uri_cache:
            return comp_uri_cache[cid]
        if not cid or cid not in comp_cat:
            return '', ''
        try:
            pair = (SC.render_component_data_uri(cid, size=480), comp_cat[cid].get('name', '').split(' · ')[0])
        except Exception:
            pair = ('', '')
        comp_uri_cache[cid] = pair
        return pair

    def _match_distinct_motif(text_big: str, text_say: str, used_cids: list[str], used_motifs: set[str]) -> str | None:
        cid_cand, _ = SC.match_component(text_big, text_say, used=used_cids)
        if not cid_cand or cid_cand not in comp_cat:
            return cid_cand
        # Nếu motif đã dùng ở beat trước, thử penalize các id cùng motif để đổi hẳn hình minh họa mới!
        m0 = comp_cat[cid_cand].get('motif', '')
        if m0 and m0 in used_motifs:
            blocked = list(used_cids) + [k for k, v in comp_cat.items() if v.get('motif') in used_motifs]
            alt_cid, alt_sc = SC.match_component(text_big, text_say, used=blocked)
            if alt_cid and alt_sc > 0.5:
                return alt_cid
        return cid_cand

    used_motifs: set[str] = set()
    prev_layout = ''
    for i, sc in enumerate(scenes):
        if sc.get('image_query') or (auto_media and meta['template_id'] == 'news/editorial-press-doc'):
            q = sc.get('image_query') or sc['heading'] or meta['title']
            res = MF.fetch_scene_media(q, work, i, seen_urls=seen_urls)
            sc['img_uri'] = _img_data_uri(res.get('image_path'))
            sc['credit'] = res.get('credit') or ''
        else:
            sc['img_uri'] = ''
            sc['credit'] = ''
        # Chống lặp bố cục liên tiếp trên cả Broadcast lẫn Editorial Press
        if meta['template_id'] == 'news/editorial-press-doc':
            cand_lay = sc.get('layout') or EDITORIAL_LAYOUTS[i % len(EDITORIAL_LAYOUTS)]
            if cand_lay == prev_layout:
                pool = [ly for ly in EDITORIAL_LAYOUTS if ly != prev_layout]
                cand_lay = pool[i % len(pool)]
            sc['layout'] = cand_lay
            prev_layout = cand_lay
        else:
            inferred = (
                sc.get('layout')
                or ('quote_wire' if sc.get('quote') else 'media_desk' if sc.get('img_uri') else 'stat_flash' if sc.get('stat') else 'bullet_brief' if len(sc.get('points') or []) >= 2 else 'headline_desk')
            )
            if inferred == prev_layout:
                bc_pool = [ly for ly in BROADCAST_LAYOUTS if ly != prev_layout]
                # Tránh chọn media_desk/stat_flash/quote_wire khi không có dữ liệu tương ứng
                valid_pool = [
                    ly for ly in bc_pool
                    if (ly != 'media_desk' or sc.get('img_uri'))
                    and (ly != 'stat_flash' or sc.get('stat'))
                    and (ly != 'quote_wire' or sc.get('quote'))
                    and (ly != 'bullet_brief' or len(sc.get('points') or []) >= 1)
                ] or bc_pool
                inferred = valid_pool[i % len(valid_pool)]
            sc['layout'] = inferred
            prev_layout = inferred
        cid = _match_distinct_motif(f"{sc['heading']} {sc['kicker']}", sc['say'], used_comps, used_motifs)
        if cid and cid in comp_cat:
            used_comps.append(cid)
            used_motifs.add(comp_cat[cid].get('motif', ''))
            sc['comp_uri'], sc['comp_name'] = _get_comp_uri(cid)
        else:
            sc['comp_uri'] = ''
            sc['comp_name'] = ''

    # Tổng hợp giọng đọc
    import dung_phim as DP
    voice = str(job.get('voice') or 'vina:Hải Đăng').strip()
    speed = float(job.get('toc_do') or 1.0)
    voice_style = str(job.get('voice_style') or 'news_anchor').strip()
    custom_el = str(job.get('elevenlabs_voice_id') or '').strip()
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
    v_eng = 'elevenlabs' if voice.startswith('elevenlabs:') else ('vina' if voice.startswith('vina:') else ('edge' if voice.startswith('edge:') else 'vieneu'))
    giong, _ = DP.doc_giong(loi, work, engine=v_eng, speed=speed, voice=voice, acting_style=voice_style, custom_elevenlabs_id=custom_el)
    scene_gap = 0.20 if voice_style == 'storyteller_pro' else 0.34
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
        sc['t1'] = round(t_cur + dur + scene_gap, 3)
        sc['clean_say'] = GTN.strip_vina_tags(sc['say'] or sc['heading'])
        beats = _split_scene_beats(sc['clean_say'], dur)
        # Dùng chung used_motifs toàn video để không lặp hình minh họa giữa các cảnh & nhịp
        for bi, bt in enumerate(beats):
            bcid = _match_distinct_motif(bt['caption'], bt['text'], used_comps, used_motifs)
            if bcid and bcid in comp_cat:
                used_comps.append(bcid)
                used_motifs.add(comp_cat[bcid].get('motif', ''))
                bt['comp_uri'], bt['comp_name'] = _get_comp_uri(bcid)
                if bi == 0:
                    sc['comp_uri'], sc['comp_name'] = bt['comp_uri'], bt['comp_name']
            else:
                bt['comp_uri'], bt['comp_name'] = sc.get('comp_uri', ''), sc.get('comp_name', '')
        sc['beats'] = beats
        t_cur = sc['t1']

    total = max(2.5, t_cur + 0.6)
    mix_wav, voice_env = _mix_audio(scenes, wavs, total, meta['music'], float(job.get('nhac_vol', 45)), work)

    html_doc = _build_html_doc(meta['template_id'], meta, scenes, W, H, env=voice_env)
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

        # Ảnh bìa chuyên nghiệp
        t_bia = min(1.8, max(0.8, total * 0.22))
        pg.evaluate(f'window.renderAt({t_bia:.3f})')
        tmp_bia = os.path.join(work, 'cover_raw.png')
        bia_out = os.path.join(outdir, 'bia.jpg')
        pg.screenshot(path=tmp_bia, type='png')
        try:
            import thumbnail_pro as TH
            TH.generate_pro_thumbnail(
                tmp_bia, bia_out,
                engine='ban_tin',
                title=meta['title'],
                script=job.get('script', ''),
                width=W, height=H,
                show_brand=bool(meta.get('show_brand', True)),
                brand_label=str(meta.get('brand') or job.get('brand') or ''),
                watermark=job.get('watermark'),
            )
        except Exception as _bia_err:
            log('Fallback bìa bản tin:', _bia_err)
            pg.screenshot(path=bia_out, type='jpeg', quality=92)

        wm_info = IO.prepare_watermark_overlay(job.get('watermark'), W, H, os.path.join(work, 'wm_overlay.png'))
        vid_tmp = os.path.join(work, 'vid.mp4')
        if n_frames <= 96:
            extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=1)
            ff = subprocess.Popen(
                [FF, '-v', 'error', '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', str(FPS),
                 '-i', '-', *extra_in, *filter_args,
                 '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                 '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'ultrafast', '-crf', '21',
                 vid_tmp],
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
        else:
            br.close()
            json.dump(
                {'html_path': html_path, 'W': W, 'H': H, 'FPS': FPS, 'wm_info': wm_info},
                open(os.path.join(work, 'chunk_meta.json'), 'w', encoding='utf-8'),
                ensure_ascii=False,
            )
            t_par = time.time()
            may = max(2, min(4, os.cpu_count() or 2))
            khuc = max(96, -(-n_frames // (may * 2)))
            viec = [(a_i, min(n_frames, a_i + khuc)) for a_i in range(0, n_frames, khuc)]
            log(f'  dựng song song {len(viec)} khúc bản tin trên {may} tiến trình Chromium...')
            chay = []
            while viec or chay:
                while viec and len(chay) < may:
                    a_i, b_i = viec.pop(0)
                    chay.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), '--phan', work, str(a_i), str(b_i)]))
                time.sleep(0.5)
                for proc in chay[:]:
                    if proc.poll() is not None:
                        chay.remove(proc)
                        if proc.returncode != 0:
                            for rem in chay:
                                rem.terminate()
                            raise RuntimeError('Lỗi khi dựng hình bản tin song song')
                        log(f'  còn {len(viec) + len(chay)} khúc ({time.time() - t_par:.0f}s)')
            chunks = sorted(f for f in os.listdir(work) if f.startswith('chunk_') and f.endswith('.mp4') and not f.endswith('.t.mp4'))
            list_f = os.path.join(work, 'chunks.txt')
            with open(list_f, 'w', encoding='utf-8') as fh:
                fh.write(''.join(f"file '{fn}'\n" for fn in chunks))
            subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list_f, '-c', 'copy', vid_tmp], check=True)

    aac = os.path.join(work, 'audio.m4a')
    IO.master_audio_to_m4a(
        mix_wav, aac, ff=FF,
        target_lufs=IO.BROADCAST_LUFS, true_peak=IO.BROADCAST_TP, lra=IO.BROADCAST_LRA,
        bitrate=IO.BROADCAST_AUDIO_BITRATE, channels=IO.BROADCAST_AUDIO_CHANNELS, sr=IO.BROADCAST_SR,
    )
    slug = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFD', meta['title'].lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('-')[:60] or 'ban-tin'
    final_name = f'{slug}.mp4'
    final_path = os.path.join(outdir, final_name)
    IO.mux_broadcast_mp4(vid_tmp, aac, final_path, ff=FF, audio_already_m4a=True)
    if (job.get('watermark') or {}).get('enabled') and not wm_info:
        IO.apply_video_watermark(final_path, job.get('watermark'), ff=FF, width=W, height=H)
    info = IO.build_standard_info({
        'ok': True,
        'loai': 'ban_tin',
        'template_id': meta['template_id'],
        'title': meta['title'],
        'seconds': round(total, 1),
        'file': final_name,
        'script': job.get('script', '')[:60000],
    }, engine='ban_tin', job=job, out_mp4_path=final_path, expected_w=W, expected_h=H)
    json.dump(info, open(os.path.join(outdir, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('Xong bản tin:', info['title'], f'{info["seconds"]}s')
    return info


def phan_render(work_dir: str, a: int, b: int) -> None:
    """Một tiến trình con dựng một khúc hình [a, b) cho Bản Tin & Tài Liệu (tăng tốc đa nhân)."""
    from playwright.sync_api import sync_playwright
    meta = json.load(open(os.path.join(work_dir, 'chunk_meta.json'), encoding='utf-8'))
    W, H, fps = int(meta['W']), int(meta['H']), int(meta['FPS'])
    html_path = str(meta['html_path'])
    wm_info = meta.get('wm_info')
    ra = os.path.join(work_dir, f'chunk_{a:06d}.mp4')
    extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=1)
    with sync_playwright() as p:
        try:
            br = p.chromium.launch(args=['--allow-file-access-from-files'])
        except Exception:
            br = p.chromium.launch(args=['--allow-file-access-from-files'], channel='chrome')
        pg = br.new_page(viewport={'width': W, 'height': H})
        page_errors: list[str] = []
        pg.on('pageerror', lambda e: page_errors.append(str(e)))
        pg.goto(Path(html_path).resolve().as_uri(), wait_until='load')
        pg.wait_for_timeout(80)
        ff = subprocess.Popen(
            [FF, '-v', 'error', '-y', '-f', 'image2pipe', '-vcodec', 'mjpeg', '-framerate', str(fps),
             '-i', '-', *extra_in, *filter_args,
             '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
             '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'ultrafast', '-crf', '21',
             '-threads', '2', ra + '.t.mp4'],
            stdin=subprocess.PIPE,
        )
        for fi in range(a, b):
            pg.evaluate(f'window.renderAt({fi / float(fps):.3f})')
            shot = pg.screenshot(type='jpeg', quality=86)
            ff.stdin.write(shot)
        ff.stdin.close()
        rc = ff.wait()
        br.close()
        if rc != 0 or page_errors:
            raise RuntimeError('Lỗi khúc bản tin: ' + (page_errors[0][:300] if page_errors else f'ffmpeg rc={rc}'))
    os.replace(ra + '.t.mp4', ra)


if __name__ == '__main__':
    if len(sys.argv) >= 5 and sys.argv[1] == '--phan':
        phan_render(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
        sys.exit(0)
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
