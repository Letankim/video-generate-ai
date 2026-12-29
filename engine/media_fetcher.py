# -*- coding: utf-8 -*-
"""Bộ tìm ảnh & tư liệu thực tế cho Bản Tin Tài Liệu Báo Chí (`news/editorial-press-doc`).

Nguồn miễn phí không cần API key:
  1. Wikimedia Commons API (ưu tiên ảnh báo chí độ phân giải cao, không SVG/icon)
  2. Wikipedia Lead Image API (vi.wikipedia.org + en.wikipedia.org)
  3. Openverse API (ảnh Creative Commons / Public Domain)
  4. Tùy chọn Pexels / Pixabay nếu có PEXELS_API_KEY / PIXABAY_API_KEY trong biến môi trường.

Không bao giờ crash khi mất mạng: nếu không tìm được ảnh hợp lệ sẽ trả `image_path: None`
để engine tự dựng đồ họa báo chí tương phản mạnh thay thế.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from PIL import Image

_UA = 'AIVideoStudioPro/2.0 (Editorial Press Media Fetcher)'
_BAD_WORDS = ('logo', 'icon', 'flag', 'map', 'coat_of_arms', 'seal', 'symbol', 'diagram', 'chart', 'svg', 'stub')


def _http_json(url: str, headers: dict[str, str] | None = None, timeout: float = 10.0) -> Any:
    hdrs = {'User-Agent': _UA, 'Accept': 'application/json'}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, headers=hdrs)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode('utf-8', 'ignore'))


def _download_image(url: str, dst: Path, timeout: float = 18.0, min_side: int = 480) -> bool:
    tmp = dst.with_suffix(dst.suffix + '.part')
    try:
        req = urllib.request.Request(url, headers={'User-Agent': _UA})
        with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, 'wb') as fh:
            total = 0
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                total += len(chunk)
                if total > 18 * 1024 * 1024:
                    raise RuntimeError('image too large')
                fh.write(chunk)
        if total < 6000:
            tmp.unlink(missing_ok=True)
            return False
        with Image.open(tmp) as im:
            rgb = im.convert('RGB')
            w, h = rgb.size
            if max(w, h) < min_side or min(w, h) < 280:
                tmp.unlink(missing_ok=True)
                return False
            if max(w, h) > 1600:
                sc = 1600.0 / float(max(w, h))
                rgb = rgb.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.Resampling.LANCZOS)
            dst.parent.mkdir(parents=True, exist_ok=True)
            rgb.save(dst, format='JPEG', quality=90)
        tmp.unlink(missing_ok=True)
        return True
    except Exception:
        tmp.unlink(missing_ok=True)
        return False


def _search_pexels(query: str, seen: set[str]) -> list[tuple[str, str, str]]:
    key = (os.environ.get('PEXELS_API_KEY') or '').strip()
    if not key:
        return []
    out = []
    try:
        q = urllib.parse.quote(query)
        d = _http_json(
            f'https://api.pexels.com/v1/search?query={q}&per_page=5&orientation=landscape',
            headers={'Authorization': key},
        )
        for p in d.get('photos') or []:
            u = (p.get('src') or {}).get('large2x') or (p.get('src') or {}).get('large')
            if u and u not in seen:
                out.append((u, f"Pexels · {p.get('photographer') or ''}".strip(' ·'), 'pexels'))
    except Exception:
        pass
    return out


def _search_pixabay(query: str, seen: set[str]) -> list[tuple[str, str, str]]:
    key = (os.environ.get('PIXABAY_API_KEY') or '').strip()
    if not key:
        return []
    out = []
    try:
        q = urllib.parse.quote(query)
        d = _http_json(
            f'https://pixabay.com/api/?key={key}&q={q}&image_type=photo&per_page=5&safesearch=true'
        )
        for h in d.get('hits') or []:
            u = h.get('largeImageURL') or h.get('webformatURL')
            if u and u not in seen:
                out.append((u, f"Pixabay · {h.get('user') or ''}".strip(' ·'), 'pixabay'))
    except Exception:
        pass
    return out


def _search_wikimedia(query: str, seen: set[str]) -> list[tuple[str, str, str]]:
    out = []
    fallback = []
    try:
        q = urllib.parse.quote(query)
        url = (
            'https://commons.wikimedia.org/w/api.php?action=query&format=json'
            f'&generator=search&gsrnamespace=6&gsrsearch={q}+filetype:bitmap&gsrlimit=12'
            '&prop=imageinfo&iiprop=url|size|mime&iiurlwidth=1280'
        )
        d = _http_json(url)
        pages = list(((d.get('query') or {}).get('pages') or {}).values())
        for pg in pages:
            title = str(pg.get('title') or '').lower()
            if any(bw in title for bw in _BAD_WORDS):
                continue
            ii = (pg.get('imageinfo') or [{}])[0]
            mime = str(ii.get('mime') or '')
            if mime not in ('image/jpeg', 'image/png', 'image/webp'):
                continue
            w, h = int(ii.get('width') or 0), int(ii.get('height') or 0)
            if w < 640 or h < 360:
                continue
            u = ii.get('thumburl') or ii.get('url')
            if u and u not in seen:
                entry = (u, 'Wikimedia Commons', 'wikimedia')
                if w >= h * 1.1:
                    out.append(entry)
                else:
                    fallback.append(entry)
    except Exception:
        pass
    return out + fallback


def _search_wikipedia(query: str, seen: set[str]) -> list[tuple[str, str, str]]:
    out = []
    for lang in ('vi', 'en'):
        try:
            q = urllib.parse.quote(query)
            url = (
                f'https://{lang}.wikipedia.org/w/api.php?action=query&format=json'
                f'&generator=search&gsrsearch={q}&gsrlimit=4'
                '&prop=pageimages&piprop=original|thumbnail&pithumbsize=1280'
            )
            d = _http_json(url)
            pages = list(((d.get('query') or {}).get('pages') or {}).values())
            for pg in pages:
                src = (pg.get('thumbnail') or {}).get('source') or (pg.get('original') or {}).get('source')
                if not src or src in seen or src.lower().endswith('.svg'):
                    continue
                low = src.lower()
                if any(bw in low for bw in _BAD_WORDS):
                    continue
                out.append((src, f'Wikipedia ({lang.upper()})', f'wikipedia_{lang}'))
        except Exception:
            pass
    return out


def _search_openverse(query: str, seen: set[str]) -> list[tuple[str, str, str]]:
    out = []
    try:
        q = urllib.parse.quote(query)
        d = _http_json(f'https://api.openverse.org/v1/images/?q={q}&page_size=6&mature=false')
        for r in d.get('results') or []:
            u = r.get('url')
            if not u or u in seen or u.lower().endswith('.svg'):
                continue
            out.append((u, f"Openverse · {r.get('creator') or ''}".strip(' ·'), 'openverse'))
    except Exception:
        pass
    return out


def fetch_scene_media(
    query: str,
    out_dir: str,
    idx: int,
    seen_urls: set[str] | None = None,
) -> dict[str, str | None]:
    """Tìm và tải 1 ảnh tư liệu báo chí HD duy nhất cho cảnh `idx`."""
    q = re.sub(r'\s+', ' ', str(query or '').strip())
    if not q:
        return {'image_path': None, 'credit': '', 'source': ''}
    seen = seen_urls if seen_urls is not None else set()
    dst = Path(out_dir) / f'media_{idx:02d}.jpg'
    candidates: list[tuple[str, str, str]] = []
    candidates.extend(_search_pexels(q, seen))
    candidates.extend(_search_pixabay(q, seen))
    candidates.extend(_search_wikimedia(q, seen))
    candidates.extend(_search_wikipedia(q, seen))
    candidates.extend(_search_openverse(q, seen))

    for url, credit, src in candidates:
        if url in seen:
            continue
        seen.add(url)
        if _download_image(url, dst):
            return {'image_path': str(dst), 'credit': credit, 'source': src}
    return {'image_path': None, 'credit': '', 'source': ''}
