# -*- coding: utf-8 -*-
"""1-command build & verify pipeline for AI Video Studio Pro.

Chạy:
  python scripts/build_all.py
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STEPS = [
    ('Sync 12,600+ procedural scenes (shared + web)', ['node', 'scripts/build_scenes.mjs']),
    ('Sync 1,500+ Vietnamese characters (shared + web)', ['node', 'scripts/build_characters.mjs']),
    ('Sync 12,288+ hand-drawn components (JSON + TS + stats)', [sys.executable, '-X', 'utf8', 'scripts/build_components.py']),
    ('Sync 14,400+ philosophy scenes & elements (JSON + TS)', [sys.executable, '-X', 'utf8', 'scripts/build_philosophy_catalog.py']),
    ('Run full repository health checks', [sys.executable, '-X', 'utf8', 'scripts/health_check.py']),
]


def main() -> None:
    for label, cmd in STEPS:
        print(f'\n=== {label} ===', flush=True)
        r = subprocess.run(cmd, cwd=ROOT)
        if r.returncode != 0:
            print(f'[FAIL] Step failed: {label}', flush=True)
            sys.exit(r.returncode)
    print('\n[build_all] SUCCESS — All catalogs synced and verified.', flush=True)


if __name__ == '__main__':
    main()
