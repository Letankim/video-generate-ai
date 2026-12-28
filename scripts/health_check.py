"""1-command repository health check for AI Video Studio Pro.

Checks:
1. Scene catalog sync & integrity (`node scripts/build_scenes.mjs --check`)
2. Python syntax compilation on core engines
3. Node.js syntax check on shared + engine scripts
4. Zero CJK characters across source directories
5. Studio SFX & Story/Drama sound registry sanity
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CJK_RE = re.compile(r'[\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]')

PY_FILES = [
    'engine/studio_sfx.py',
    'engine/vp_painter.py',
    'engine/lam_video.py',
    'engine/giong_tu_nhien.py',
    'engine/kichban.py',
    'ke_chuyen/dung_phim.py',
    'tong_tai/lam_phim.py',
]

JS_FILES = [
    'shared/scene_data.js',
    'shared/scene_engine.js',
    'tong_tai/nhan_vat.js',
    'tong_tai/kho.js',
    'tong_tai/may.js',
    'ke_chuyen/may_dien.js',
]

SCAN_DIRS = [
    'shared',
    'web/src',
    'web/worker',
]


def run(cmd: list[str], label: str) -> None:
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(f'[FAIL] {label}')
        if r.stdout:
            print(r.stdout.strip())
        if r.stderr:
            print(r.stderr.strip())
        sys.exit(1)
    msg = (r.stdout or '').strip().splitlines()
    print(f'[OK]   {label}' + (f' — {msg[-1]}' if msg else ''))


def check_cjk() -> None:
    hits = []
    scan_files = [
        os.path.join(ROOT, 'tong_tai', 'may.js'),
        os.path.join(ROOT, 'tong_tai', 'kho.js'),
        os.path.join(ROOT, 'ke_chuyen', 'may_dien.js'),
    ]
    for d in SCAN_DIRS:
        base = os.path.join(ROOT, d)
        for dp, _, fns in os.walk(base):
            for fn in fns:
                if fn.endswith(('.js', '.ts', '.tsx', '.json', '.css')):
                    scan_files.append(os.path.join(dp, fn))
    for fp in scan_files:
        if not os.path.exists(fp):
            continue
        txt = open(fp, encoding='utf-8', errors='ignore').read()
        m = CJK_RE.search(txt)
        if m:
            rel = os.path.relpath(fp, ROOT)
            hits.append(f'{rel} ({m.group(0)})')
    if hits:
        print('[FAIL] Zero-CJK check found:', ', '.join(hits[:10]))
        sys.exit(1)
    print(f'[OK]   Zero-CJK check ({len(scan_files)} files scanned)')


def check_sfx() -> None:
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import numpy as np
    import studio_sfx as SFX
    keys = [
        'cinema_whoosh', 'whip_snap', 'shutter_click_whoosh', 'curtain_swell',
        'paper_crisp_flip', 'film_burn_warm', 'deep_doc_boom', 'kpi_chime_soft',
        'marker_swipe', 'card_settle', 'press_stamp', 'ui_glass_tick',
    ]
    for k in keys:
        y = SFX.synth(k, 44100)
        assert len(y) > 0 and np.isfinite(y).all() and float(np.max(np.abs(y))) <= 0.98, f'SFX bad: {k}'
    print(f'[OK]   Studio SFX DSP ({len(keys)} sounds valid, finite, peak <= 0.98)')


def check_illustrated_bgs() -> None:
    from PIL import Image
    ts_fp = os.path.join(ROOT, 'web', 'src', 'data', 'illustratedScenes.ts')
    txt = open(ts_fp, encoding='utf-8').read()
    ids = re.findall(r"thumbUrl:\s*'/kt/nen/([a-z0-9_]+)\.jpg'", txt)
    assert len(ids) >= 40, f'Expected >=40 illustrated scenes, got {len(ids)}'
    bad = []
    for sid in ids:
        fp = os.path.join(ROOT, 'tong_tai', 'nen', f'{sid}.jpg')
        if not os.path.exists(fp):
            bad.append(f'{sid} (missing)')
            continue
        with Image.open(fp) as im:
            if im.size != (2420, 1351):
                bad.append(f'{sid} ({im.size})')
    if bad:
        print('[FAIL] Illustrated backgrounds:', ', '.join(bad[:10]))
        sys.exit(1)
    print(f'[OK]   Illustrated JPG backgrounds ({len(ids)} files verified at 2420x1351)')


def main() -> None:
    run(['node', 'scripts/build_scenes.mjs', '--check'], 'Scene catalog sync & integrity')
    run([sys.executable, '-m', 'py_compile', *PY_FILES], f'Python compile ({len(PY_FILES)} files)')
    for jf in JS_FILES:
        run(['node', '--check', jf], f'JS syntax {jf}')
    check_cjk()
    check_sfx()
    check_illustrated_bgs()
    print('\nALL HEALTH CHECKS PASSED.')


if __name__ == '__main__':
    main()
