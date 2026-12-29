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
    'tong_tai/do_vat.js',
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
    assert len(ids) >= 48, f'Expected >=48 illustrated scenes, got {len(ids)}'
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


def check_script_resolution() -> None:
    node_code = r"""
const fs = require('fs');
const vm = require('vm');
const fakeCtx = new Proxy({}, { get: () => () => ({ addColorStop: () => {}, width: 100 }) });
const fakeEl = { getContext: () => fakeCtx, width: 1080, height: 1920, style: {} };
const sandbox = {
  console, Math, Date, Set, Map, Object, Array, String, Number, RegExp, JSON,
  Path2D: function () {},
  document: { getElementById: () => fakeEl, createElement: () => ({ ...fakeEl }) },
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
for (const f of ['shared/scene_data.js', 'shared/scene_engine.js', 'tong_tai/nhan_vat.js', 'tong_tai/kho.js', 'tong_tai/do_vat.js', 'tong_tai/may.js']) {
  vm.runInContext(fs.readFileSync(f, 'utf8'), sandbox, { filename: f });
}

const royalScript = `TÊN: Bẫy Độc Của Quý Phi
NHẠC: co_trang
VAI: An = Tiểu thư xuyên không (khăn); Liễu = Quý phi độc ác (vòng cổ); Vua = Hoàng đế (áo choàng); Phong = Vương gia lạnh lùng (ghim áo); Lâm = Thần y xuống núi

CẢNH: ngự hoa viên
CÓ: Liễu (khóc); Vua (lo); An (bình thường)
Liễu (khóc, ôm đầu): Bệ hạ ơi, cứu thiếp! An tiểu thư bỏ độc vào trà hại thiếp rồi!
Vua (giận, chỉ tay): Gan to bằng trời! Dám đầu độc Quý phi ngay trong ngự hoa viên à?
An (bình thường, khoanh tay): Khoan đã Bệ hạ, thần thiếp chưa chạm tay vào chén trà đó nửa bước.

CẢNH: đại điện hoàng cung
CÓ: Vua (nghiêm); Liễu (buồn); An (bình thường); Phong (lạnh)
VÀO: Lâm
Lâm (bình thường, cúi chào): Thảo dân tham kiến Bệ hạ. Xin phép xem qua chén trà và vết máu.

CẢNH: nhà lao
CÓ: Liễu (khóc)
VÀO: An
VÀO: Phong
Liễu (khóc, quỳ): An tiểu thư, tha cho ta!
Phong (ấm áp, nói): Nàng làm tốt lắm.

KẾT: Gieo nhân nào gặt quả nấy | Sống ngay thẳng mới vững vàng!`;

const kb = vm.runInContext(`doc(${JSON.stringify(royalScript)})`, sandbox);
if (kb.bao.length !== 0) throw new Error('Royal kb.bao not empty: ' + JSON.stringify(kb.bao));
const scenes = kb.canh.map(c => c.nen);
const expScenes = ['ngu_hoa_vien', 'dai_dien', 'nha_lao_co'];
if (JSON.stringify(scenes) !== JSON.stringify(expScenes)) {
  throw new Error('Unexpected royal scenes: ' + JSON.stringify(scenes));
}
const allRoles = Object.assign({}, ...kb.canh.map(c => c.vai));
const expRoles = { An: 'tieu_thu__an', 'Liễu': 'quy_phi__lieu', Vua: 'hoang_de__vua', Phong: 'vuong_gia__phong', 'Lâm': 'than_y' };
for (const [alias, role] of Object.entries(expRoles)) {
  if (allRoles[alias] !== role) throw new Error(`Role mismatch ${alias}: got ${allRoles[alias]}, expected ${role}`);
  if (!vm.runInContext(`!!AI[${JSON.stringify(role)}]`, sandbox)) throw new Error(`Missing AI[${role}]`);
}
const nuList = new Set(vm.runInContext('NU_', sandbox));
const namList = new Set(vm.runInContext('NAM_', sandbox));
const voiceOf = a => kb.loi.find(l => l.ai === a)?.giong;
for (const fa of ['An', 'Liễu']) {
  const g = voiceOf(fa);
  if (!nuList.has(g)) throw new Error(`Expected female voice for ${fa}, got ${g}`);
}
for (const ma of ['Vua', 'Phong', 'Lâm']) {
  const g = voiceOf(ma);
  if (!namList.has(g)) throw new Error(`Expected male voice for ${ma}, got ${g}`);
}

const stressScript = `TÊN: Thử nghiệm sáng tạo
NHẠC: kich_tinh
VAI: My = Nữ CEO phản diện; Bà = Bà lão bán trà; Ông = Ông chủ tiệm vàng; Nam = Thám tử tư

CẢNH: vườn hoa cung đình
CÓ: My (vênh); Bà (lo)
My (cười): Đừng tưởng ta không biết gì.

CẢNH: ngục tối đá lạnh
CÓ: Ông (sốc)
Ông (lo): Thả tôi ra!

CẢNH: quán phở sáng vỉa hè
CÓ: Bà (cười); Nam (nghiêm)
Nam (lạnh): Tôi đang điều tra vụ án này.

CẢNH: phòng họp bí mật trên tầng 30
CÓ: My (giận); Nam (cười)
My (giận): Ngươi làm sao tìm ra nơi này?

KẾT: Sự thật | luôn chiến thắng`;

const kb2 = vm.runInContext(`doc(${JSON.stringify(stressScript)})`, sandbox);
if (kb2.canh.length !== 4) throw new Error('Stress test scene count mismatch: ' + kb2.canh.length);
for (const sc of kb2.canh) {
  if (!sc.nen) throw new Error('Stress test empty scene bg');
  for (const [a, m] of Object.entries(sc.vai)) {
    if (!vm.runInContext(`!!AI[${JSON.stringify(m)}]`, sandbox)) throw new Error(`Stress test missing AI[${m}] for ${a}`);
  }
}

const dynamicScript = `TÊN: Thử nghiệm đạo diễn động
NHẠC: co_trang
VAI: An = Tiểu thư xuyên không (khăn); Liễu = Quý phi độc ác (vòng cổ); Vua = Hoàng đế (áo choàng); Phong = Vương gia lạnh lùng (ghim áo)

CẢNH: ngự hoa viên
CÓ: Liễu (vênh); Vua (bình thường); An (lạnh)
Liễu (cười, uống trà): Bệ hạ nếm thử chén trà này đi ạ.
Vua (sốc, lùi lại): Khoan đã! Sao mùi trà này lại lạ thế này?
HÌNH: chén trà (TRÀ CÓ ĐỘC)
THỜI GIAN: Hai giờ sau tại đại điện...

CẢNH: đại điện hoàng cung
CÓ: Vua (giận); Liễu (lo); An (lạnh); Phong (bình thường)
Vua (giận, đập bàn): Nói mau! Ai đã sai người bỏ độc vào chén trà đó?
Liễu (khóc, chắp tay): Bẩm Bệ hạ, thần thiếp bị oan!
CẮT ĐÔI: Vua | Liễu
An (cười, bước tới): Thần thiếp có ghi âm cuộc gọi của Quý phi đây ạ.
Phong (lạnh, gọi điện): Bắt giữ hết bọn chúng ngay lập tức!
Liễu (buồn, quay lưng): Xong thật rồi...
Phong (cười, vỗ tay): Tuyệt vời lắm tiểu thư!
Vua (vênh, cầm quạt): Tốt lắm, thưởng lớn cho hai người!

KẾT: Sự thật | luôn chiến thắng`;

const kb3 = vm.runInContext(`doc(${JSON.stringify(dynamicScript)})`, sandbox);
if (kb3.bao.length !== 0) throw new Error('Dynamic kb.bao not empty: ' + JSON.stringify(kb3.bao));
const dai3 = kb3.loi.map(() => 2.0);
const tl3 = vm.runInContext(`dung(${JSON.stringify(kb3)}, ${JSON.stringify(dai3)})`, sandbox);
const kinds3 = new Set(tl3.cu.map(c => c.k));
const shotTypes3 = new Set(tl3.cu.map(c => c.kieu).filter(Boolean));
for (const needK of ['thoigian', 'hinh', 'tach_doi']) {
  if (!kinds3.has(needK)) throw new Error('Missing cinematic directive shot kind: ' + needK);
}
if (!shotTypes3.has('nghieng')) throw new Error('Expected Dutch-angle shot "nghieng" in dynamic timeline: ' + [...shotTypes3]);
const autoProps = tl3.cu.filter(c => c.k === 'noi' && c.P[c.ai]?.cu?.length > 0).length;
if (autoProps < 6) throw new Error('Expected >=6 choreographed gesture shots, got ' + autoProps);

console.log('OK: royal + stress + dynamic (0 warnings, thoigian/hinh/tach_doi/nghieng, ' + autoProps + ' gestures)');
"""
    run(['node', '-e', node_code], 'Drama script & role resolution regression')


def main() -> None:
    run(['node', 'scripts/build_scenes.mjs', '--check'], 'Scene catalog sync & integrity')
    run([sys.executable, '-m', 'py_compile', *PY_FILES], f'Python compile ({len(PY_FILES)} files)')
    for jf in JS_FILES:
        run(['node', '--check', jf], f'JS syntax {jf}')
    check_cjk()
    check_sfx()
    check_illustrated_bgs()
    check_script_resolution()
    print('\nALL HEALTH CHECKS PASSED.')


if __name__ == '__main__':
    main()
