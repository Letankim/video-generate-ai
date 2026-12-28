"""Slice 2x2 illustrated background grids into 4 studio-grade 2420x1351 JPGs in tong_tai/nen/.

Usage:
  python scripts/slice_bg_grid.py <grid.png> <id1> <id2> <id3> <id4>
  python scripts/slice_bg_grid.py --sheet <out.jpg> <id1> <id2> ...
"""
from __future__ import annotations

import os
import sys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, 'tong_tai', 'nen')
TARGET_W, TARGET_H = 2420, 1351


def find_divider(profile: np.ndarray, size: int) -> tuple[int, int]:
    """Detect white divider band near the center (44%..56%); fallback to 50% ± 1.2%."""
    lo, hi = int(size * 0.44), int(size * 0.56)
    idxs = [k for k in range(lo, hi) if profile[k] > 228]
    if idxs:
        return max(0, idxs[0] - 4), min(size, idxs[-1] + 5)
    mid = size // 2
    pad = max(4, int(size * 0.012))
    return mid - pad, mid + pad


def crop_and_save(im: Image.Image, box: tuple[int, int, int, int], out_path: str, quality: int = 87) -> None:
    x0, y0, x1, y1 = box
    cw, ch = x1 - x0, y1 - y0
    # Slight 1.5% inner trim guarantees zero white grid edges or tiny corner marks
    mx = max(2, int(cw * 0.015))
    my = max(2, int(ch * 0.015))
    x0 += mx
    x1 -= mx
    y0 += my
    y1 -= my
    cw, ch = x1 - x0, y1 - y0

    target_ratio = TARGET_W / TARGET_H
    if cw / ch > target_ratio:
        d = int((cw - ch * target_ratio) / 2)
        x0 += d
        x1 -= d
    else:
        d = int((ch - cw / target_ratio) / 2)
        y0 += d
        y1 -= d

    # Extra subtle bottom-right clean trim if ratio allows
    tile = im.crop((x0, y0, x1, y1)).resize((TARGET_W, TARGET_H), Image.LANCZOS)
    tile.save(out_path, format='JPEG', quality=quality, optimize=True, progressive=True)


def slice_grid(grid_path: str, ids: list[str]) -> None:
    assert len(ids) == 4, 'Expected exactly 4 scene IDs (TL, TR, BL, BR)'
    os.makedirs(OUT_DIR, exist_ok=True)
    im = Image.open(grid_path).convert('RGB')
    arr = np.asarray(im)
    h, w = arr.shape[:2]

    col_prof = np.percentile(arr.min(axis=2), 20, axis=0)
    row_prof = np.percentile(arr.min(axis=2), 20, axis=1)
    xa, xb = find_divider(col_prof, w)
    ya, yb = find_divider(row_prof, h)

    quads = [
        (0, 0, xa, ya),
        (xb, 0, w, ya),
        (0, yb, xa, h),
        (xb, yb, w, h),
    ]
    print(f'Grid {os.path.basename(grid_path)} ({w}x{h}) -> div x=[{xa},{xb}] y=[{ya},{yb}]')
    for sid, box in zip(ids, quads):
        out_path = os.path.join(OUT_DIR, f'{sid}.jpg')
        crop_and_save(im, box, out_path)
        kb = os.path.getsize(out_path) / 1024
        print(f'  Saved {sid}.jpg ({TARGET_W}x{TARGET_H}, {kb:.0f} KB)')


def make_sheet(out_path: str, ids: list[str], cols: int = 4) -> None:
    tw, th = 420, 234
    rows = (len(ids) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 28) + 16), (18, 22, 32))
    draw = ImageDraw.Draw(sheet)
    for i, sid in enumerate(ids):
        fp = os.path.join(OUT_DIR, f'{sid}.jpg')
        if not os.path.exists(fp):
            continue
        im = Image.open(fp).convert('RGB').resize((tw, th), Image.LANCZOS)
        r, c = divmod(i, cols)
        x = 8 + c * (tw + 8)
        y = 8 + r * (th + 28)
        sheet.paste(im, (x, y))
        draw.text((x + 4, y + th + 5), sid, fill=(226, 232, 240))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    sheet.save(out_path, quality=88)
    print(f'Saved contact sheet {out_path} ({sheet.size[0]}x{sheet.size[1]})')


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == '--sheet':
        make_sheet(sys.argv[2], sys.argv[3:])
    elif len(sys.argv) == 6:
        slice_grid(sys.argv[1], sys.argv[2:6])
    else:
        print(__doc__)
        sys.exit(1)
