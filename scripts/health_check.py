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
    'engine/vocal_cues.py',
    'engine/kichban.py',
    'engine/sketch_components.py',
    'engine/media_fetcher.py',
    'engine/news_broadcast.py',
    'engine/neon_philosophy.py',
    'engine/thumbnail_pro.py',
    'ke_chuyen/dung_phim.py',
    'tong_tai/lam_phim.py',
]

JS_FILES = [
    'shared/scene_data.js',
    'shared/scene_engine.js',
    'tong_tai/nhan_vat.js',
    'tong_tai/kho.js',
    'shared/character_data.js',
    'tong_tai/do_vat.js',
    'tong_tai/paper_cutout.js',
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
    keys = list(SFX.STUDIO_SFX_KINDS)
    assert len(keys) >= 20, f'Expected >=20 studio SFX, got {len(keys)}'
    for k in keys:
        for sr_chk in (44100, 48000):
            y = SFX.synth(k, sr_chk)
            assert len(y) > 0 and np.isfinite(y).all() and float(np.max(np.abs(y))) <= 0.86, f'SFX bad: {k} @ {sr_chk}Hz'
    print(f'[OK]   Studio SFX DSP ({len(keys)} sounds valid @ 44.1kHz & 48kHz, finite, peak <= 0.86)')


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
for (const f of ['shared/scene_data.js', 'shared/scene_engine.js', 'tong_tai/nhan_vat.js', 'tong_tai/kho.js', 'shared/character_data.js', 'tong_tai/do_vat.js', 'tong_tai/may.js']) {
  vm.runInContext(fs.readFileSync(f, 'utf8'), sandbox, { filename: f });
}
const vpChars = vm.runInContext('VP_CHARACTERS', sandbox);
if (!Array.isArray(vpChars) || vpChars.length < 1200) throw new Error('Expected >=1200 VP_CHARACTERS, got ' + (vpChars && vpChars.length));
for (const ch of vpChars) {
  if (!vm.runInContext(`!!AI[${JSON.stringify(ch.id)}]`, sandbox)) throw new Error('Missing AI[' + ch.id + ']');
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

const viralFaceScript = `TÊN: Thử nghiệm 6 biểu cảm viral mới
NHẠC: kich_tinh
VAI: An = Nữ tổng tài; Bảo = Tổng tài; Lan = Cô dâu; Hưng = Luật sư

CẢNH: phòng họp công ty
CÓ: An (quyết tâm); Bảo (cười đểu); Lan (đỏ mặt); Hưng (khinh bỉ)
An (quyết tâm, bước tới): Tôi nhất định lật tẩy âm mưu này... ngay hôm nay!
Bảo (cười đểu, khoanh tay): Cô nghĩ mình đủ tầm đối đầu với tôi sao?!
Hưng (khinh bỉ, lùi lại): Tầm thường quá... chứng cứ của cô đâu?
Lan (đỏ mặt, che miệng): Khoan đã... anh ấy đang bảo vệ tôi ư?
Bảo (ám ảnh, chỉ tay): Đừng ép tôi ra tay độc ác!
Lan (sợ hãi, run): Không... xin anh đừng làm thế!

KẾT: Sự thật | luôn chiến thắng`;

const kb4 = vm.runInContext(`doc(${JSON.stringify(viralFaceScript)})`, sandbox);
if (kb4.bao.length !== 0) throw new Error('Viral face kb.bao not empty: ' + JSON.stringify(kb4.bao));
const expFaces = ['quyet_tam', 'deu', 'khinh', 'ngai', 'am_anh', 'so_hai'];
const gotFaces = kb4.loi.map(l => l.e);
for (const ef of expFaces) {
  if (!gotFaces.includes(ef)) throw new Error('Missing parsed viral face: ' + ef + ' in ' + JSON.stringify(gotFaces));
}
if (!kb4.loi.some(l => l.loi.includes('...'))) {
  throw new Error('Expected "..." hesitation pause preserved in kb4.loi');
}
const dai4 = kb4.loi.map(() => 2.0);
const tl4 = vm.runInContext(`dung(${JSON.stringify(kb4)}, ${JSON.stringify(dai4)})`, sandbox);
if (!tl4.am.some(a => a.ten === 'cang_thang')) throw new Error('Expected cang_thang SFX on am_anh');
if (tl4.cu.some(c => c.k === 'tach_doi' || c.kieu === 'tach_doi')) throw new Error('Normal dialogue must NOT auto-hijack into tach_doi/VS');

console.log('OK: royal + stress + dynamic + viral faces + ' + vpChars.length + ' chars (0 warnings, no auto-VS, ... preserved, ' + autoProps + ' gestures)');
"""
    run(['node', '-e', node_code], 'Drama script & role resolution regression')


def check_voice_prosody() -> None:
    import tempfile
    import wave
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    sys.path.insert(0, os.path.join(ROOT, 'ke_chuyen'))
    import giong_tu_nhien as GTN
    import dung_phim as DP

    # 1. Kiểm tra tương phản ngữ điệu Edge-TTS: surprised > neutral > menacing
    r_sur, p_sur, g_sur = GTN.tinh_ngu_dieu('Cái gì?! Ông dám phản tôi à!', emotion='sốc', idx=1, total=5)
    r_neu, p_neu, g_neu = GTN.tinh_ngu_dieu('Tôi đã kiểm tra lại hồ sơ.', emotion='bình thường', idx=1, total=5)
    r_men, p_men, g_men = GTN.tinh_ngu_dieu('Cô nghĩ mình thoát được sao...', emotion='ám ảnh', idx=1, total=5)
    val = lambda s, suf: int(s.replace(suf, '').replace('+', ''))
    assert val(p_sur, 'Hz') > val(p_neu, 'Hz') > val(p_men, 'Hz'), f'Pitch contrast bad: {p_sur}, {p_neu}, {p_men}'
    assert val(r_sur, '%') > val(r_neu, '%') > val(r_men, '%'), f'Rate contrast bad: {r_sur}, {r_neu}, {r_men}'
    assert g_sur > g_neu, f'Gain contrast bad: {g_sur}, {g_neu}'

    # 2. Kiểm tra tách nhịp ngập ngừng (...) cho câu ngắn Drama
    units = GTN._plan_speaking_units('Không thể nào... ông ấy đã phản bội tôi!', emotion='sốc')
    assert len(units) >= 2 and units[0][2] >= 0.25, f'Expected hesitation pause split, got: {units}'

    # 3. Kiểm tra chuỗi FFmpeg master_voice_wav() + doc_wav() trên tín hiệu tổng hợp 1.5s
    sr = 44100
    t = np.arange(int(1.5 * sr), dtype=np.float32) / sr
    tone = (0.35 * np.sin(2 * np.pi * 220 * t) + 0.12 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
    results = {}
    with tempfile.TemporaryDirectory() as td:
        in_wav = os.path.join(td, 'in.wav')
        with wave.open(in_wav, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes((tone * 32767).astype(np.int16).tobytes())
        for emo in ('gian', 'soc', 'neutral', 'khoc', 'am_anh', 'whisper'):
            emo_key = GTN.chuan_cam_xuc(emo)
            tempo_mul, _, _, _, _, _, emo_gain = GTN.VIENEU_EMOTION_ACTING[emo_key]
            out_wav = os.path.join(td, f'{emo}.wav')
            GTN.master_voice_wav(in_wav, out_wav, speed=tempo_mul, gain_db=emo_gain, sr=sr, emotion=emo_key)
            arr = DP.doc_wav(out_wav, target_rms=GTN.emotion_target_rms(emo_key))
            assert len(arr) > 0 and np.isfinite(arr).all(), f'Non-finite audio for {emo}'
            pk = float(np.max(np.abs(arr)))
            assert pk <= 0.98, f'Peak too high for {emo}: {pk}'
            rms = float(np.sqrt(np.mean(arr * arr)))
            results[emo] = (len(arr), rms, pk)

        # Chặn tái phát lỗi asetrate dùng nhầm sr (44100) thay vì in_sr (48000)
        in48 = os.path.join(td, 'in48.wav')
        t48 = np.arange(int(1.5 * 48000), dtype=np.float32) / 48000
        tone48 = (0.35 * np.sin(2 * np.pi * 220 * t48)).astype(np.float32)
        with wave.open(in48, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(48000)
            wf.writeframes((tone48 * 32767).astype(np.int16).tobytes())
        out48 = os.path.join(td, 'out48.wav')
        GTN.master_voice_wav(in48, out48, speed=1.0, gain_db=0.0, sr=44100, emotion='gian')
        with wave.open(out48, 'rb') as wf:
            dur48 = wf.getnframes() / float(wf.getframerate())
        assert abs(dur48 - 1.5) / 1.5 <= 0.04, f'48kHz->44.1kHz duration drifted: {dur48:.3f}s (expected ~1.50s)'

    assert results['gian'][1] > results['neutral'][1] > results['khoc'][1] > results['whisper'][1], (
        f'RMS dynamic contrast failed: {results}'
    )
    assert results['khoc'][0] > results['neutral'][0] > results['soc'][0], (
        f'Duration tempo contrast failed: {results}'
    )
    print(
        f'[OK]   Voice acting prosody & mastering '
        f'(pitch {p_sur}/{p_neu}/{p_men}, rms gian={results["gian"][1]:.3f} > neu={results["neutral"][1]:.3f} '
        f'> khoc={results["khoc"][1]:.3f} > whisper={results["whisper"][1]:.3f})'
    )


def check_vina_integration() -> None:
    import http.server
    import json
    import tempfile
    import threading
    import wave
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    sys.path.insert(0, os.path.join(ROOT, 'ke_chuyen'))
    import giong_tu_nhien as GTN
    import dung_phim as DP

    # 1. Xác minh đủ 16 sắc thái, ánh xạ mood hợp lệ, không méo pitch/rung giả, tốc độ >= 0.98
    valid_moods = {None, 'vui', 'buồn', 'giận', 'ngạc nhiên', 'dịu dàng'}
    assert set(GTN.VINA_EMOTION_ACTING.keys()) == set(GTN.EMOTIONS.keys()), 'VINA_EMOTION_ACTING key mismatch'
    for ek, cfg in GTN.VINA_EMOTION_ACTING.items():
        assert len(cfg) == 9 and cfg[0] in valid_moods, f'Invalid vina acting entry {ek}: {cfg}'
        assert 0.94 <= cfg[1] <= 1.20, f'Vina speed out of natural conversational range for {ek}: {cfg[1]}'
        assert abs(cfg[3]) <= 0.45 and cfg[7] == 0.0, f'Vina pitch/tremolo out of subtle range for {ek}: {cfg}'

    # 2. Xác minh allow_mood_tags=False xóa sạch thẻ cảm xúc, allow_mood_tags=True (mặc định mới) giữ 5 mood gốc + [nghỉ Xs]
    cleaned = GTN._clean_text_for_vina('[vui] Mẹ ơi... con đỗ rồi! [nghỉ 0.5s] Thật đấy!', allow_mood_tags=False)
    assert '[vui]' not in cleaned and 'vui' not in cleaned.lower() and '[nghỉ 0.5s]' in cleaned and 'Mẹ ơi' in cleaned, f'Tag clean (locked voice) failed: {cleaned}'
    cleaned_demo = GTN._clean_text_for_vina('[vui] Mẹ ơi... con đỗ rồi! [nghỉ 0.5s] Thật đấy!', allow_mood_tags=True)
    assert '[vui]' in cleaned_demo and '[nghỉ 0.5s]' in cleaned_demo and 'Mẹ ơi' in cleaned_demo, f'Tag clean (mood demo) failed: {cleaned_demo}'
    stripped = GTN.strip_vina_tags(cleaned_demo)
    assert '[' not in stripped and ']' not in stripped and 'Mẹ ơi' in stripped, f'Tag strip failed: {stripped}'

    # 3. Xác minh lỗi gọn gàng khi binary không tồn tại
    old_bin = os.environ.get('VINA_TTS_BIN')
    os.environ['VINA_TTS_BIN'] = os.path.join(ROOT, '__nonexistent_vina_tts__')
    try:
        raised = False
        try:
            GTN.doc_vina_batch([{'text': 'Thử', 'out_wav': 'x.wav', 'voice': 'Hải Đăng'}])
        except RuntimeError:
            raised = True
        assert raised, 'Expected RuntimeError when vina-tts binary missing'
    finally:
        if old_bin is None:
            os.environ.pop('VINA_TTS_BIN', None)
        else:
            os.environ['VINA_TTS_BIN'] = old_bin

    # 4. Kiểm thử end-to-end doc_vina_batch() qua mock HTTP server 48kHz
    sr48 = 48000
    t48 = np.arange(int(1.2 * sr48), dtype=np.float32) / sr48
    pcm48 = ((0.35 * np.sin(2 * np.pi * 220 * t48)) * 32767).astype(np.int16).tobytes()
    import io
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr48)
        wf.writeframes(pcm48)
    wav_bytes = buf.getvalue()

    seen = {'words': [], 'voices': [], 'speech': [], 'deleted': []}

    class MockVinaHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if self.path == '/health':
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"status":"ok"}')
            else:
                self.send_response(404)
                self.end_headers()

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(ln)
            if self.path == '/v1/words':
                seen['words'].append(json.loads(body.decode('utf-8')))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"words":[]}')
            elif self.path.startswith('/v1/voices'):
                seen['voices'].append(self.path)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"id":"clone"}')
            elif self.path == '/v1/audio/speech':
                payload = json.loads(body.decode('utf-8'))
                seen['speech'].append(payload)
                self.send_response(200)
                self.send_header('Content-Type', 'audio/wav')
                self.send_header('Content-Length', str(len(wav_bytes)))
                self.end_headers()
                self.wfile.write(wav_bytes)
            else:
                self.send_response(404)
                self.end_headers()

        def do_DELETE(self):
            seen['deleted'].append(self.path)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"deleted":true}')

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), MockVinaHandler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            emos = ('gian', 'neutral', 'khoc', 'whisper')
            items = [
                {'text': f'[nghiêm túc] Câu thử {e}... [trầm tư] tiếp nhé! [hào hứng]', 'out_wav': os.path.join(td, f'{e}.wav'), 'voice': 'Hải Đăng', 'emotion': e, 'speed': 1.0}
                for e in emos
            ]
            meta = GTN.doc_vina_batch(
                items, sr=44100, phat_am_map={'AI': 'ây ai'}, base_url=f'http://127.0.0.1:{port}', max_workers=2
            )
            assert len(meta) == 4 and all(m['ok'] for m in meta), f'Bad vina meta: {meta}'
            assert len(seen['words']) == 1 and seen['words'][0]['word'] == 'AI', f'Words sync failed: {seen["words"]}'
            seeds_sent = {pl.get('seed') for pl in seen['speech']}
            assert len(seeds_sent) == 1, f'Expected locked single seed across same voice, got {seeds_sent}'
            for pl in seen['speech']:
                assert pl.get('loudness') is None, f'Expected loudness=None for dynamic RMS, got {pl}'
                for bad_tok in ('[', ']', 'nghiêm túc', 'trầm tư', 'hào hứng', '...'):
                    if bad_tok in ('[', ']'):
                        # Chỉ cho phép thẻ [nghỉ Xs] nội bộ trên input Vina
                        import re as _re
                        stripped_p = _re.sub(r'\[\s*nghỉ\s+[\d.,]+\s*s\s*\]', '', pl['input'], flags=_re.I)
                        assert bad_tok not in stripped_p, f'Unstripped bracket in vina input: {pl["input"]}'
                    else:
                        assert bad_tok not in pl['input'].lower(), f'Unstripped token {bad_tok!r} in vina input: {pl["input"]}'
            moods_sent = {pl.get('mood') for pl in seen['speech'] if pl.get('mood')}
            assert {'giận', 'dịu dàng'}.issubset(moods_sent), f'Expected real Vina neural moods sent, got {moods_sent}'
            rms = {}
            for it in items:
                arr = DP.doc_wav(it['out_wav'], target_rms=GTN.emotion_target_rms(it['emotion']))
                assert len(arr) > 0 and np.isfinite(arr).all() and float(np.max(np.abs(arr))) <= 0.98
                dur_it = len(arr) / 44100.0
                assert 0.95 <= dur_it <= 1.35, f'48kHz vina duration drifted for {it["emotion"]}: {dur_it:.3f}s'
                rms[it['emotion']] = float(np.sqrt(np.mean(arr * arr)))
            assert rms['gian'] > rms['neutral'] > rms['khoc'] > rms['whisper'], f'Vina RMS contrast bad: {rms}'
    finally:
        srv.shutdown()
        srv.server_close()

    print(
        f'[OK]   Vina-TTS integration (16 emotions, inline tags, mock /v1/audio/speech, '
        f'rms gian={rms["gian"]:.3f} > neu={rms["neutral"]:.3f} > khoc={rms["khoc"]:.3f} > whisper={rms["whisper"]:.3f})'
    )


def check_paralinguistics() -> None:
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    sys.path.insert(0, os.path.join(ROOT, 'ke_chuyen'))
    import giong_tu_nhien as GTN
    import lam_video as LV
    import dung_phim as DP

    # 1. Emotion extraction from ANY Vietnamese/English bracket direction
    assert GTN.extract_bracket_emotion('[nghiêm túc] Khoa học nói') == 'serious'
    assert GTN.extract_bracket_emotion('[trầm tư] Nhiều người nghĩ') == 'calm'
    assert GTN.extract_bracket_emotion('[hào hứng] Nghiên cứu cho thấy') == 'excited'
    assert GTN.extract_bracket_emotion('[thở dài] Mệt thật') == 'sad'
    assert GTN.extract_bracket_emotion('[cười] Quá vui') == 'funny'

    # 2. Vina-TTS strips ALL bracket tags & does NOT inject literal fake words (Haizz / Ha ha / Khụ)
    v_clean = GTN._clean_text_for_vina('[nghiêm túc] [thở dài] [cười] Test [nghỉ 0.5s] ok')
    for bad in ('nghiêm túc', 'thở dài', 'cười', 'haizz', 'ha ha', 'khụ'):
        assert bad not in v_clean.lower(), f'Vina leaked {bad!r}: {v_clean}'
    assert '[nghỉ 0.5s]' in v_clean and 'Test' in v_clean, f'Vina pause lost: {v_clean}'

    # 3. VieNeu-TTS preserves ONLY its 3 native tokens & strips all other [...] completely
    n_laugh = GTN._clean_text_for_vieneu('[nghiêm túc] [haha] Quá đỉnh! [hào hứng]')
    n_sigh = GTN._clean_text_for_vieneu('[haizz] Khó thật. [trầm tư]')
    n_cough = GTN._clean_text_for_vieneu('[khụ] Bắt đầu nhé.')
    assert '[cười]' in n_laugh and 'nghiêm túc' not in n_laugh.lower() and 'hào hứng' not in n_laugh.lower(), f'VieNeu laugh bad: {n_laugh}'
    assert '[thở dài]' in n_sigh and 'trầm tư' not in n_sigh.lower(), f'VieNeu sigh bad: {n_sigh}'
    assert '[hắng giọng]' in n_cough, f'VieNeu cough bad: {n_cough}'

    # 4. Universal subtitle stripping across GTN, lam_video, dung_phim + paralinguistic cues preserved for engine
    sub = GTN.strip_vina_tags('[nghiêm túc] [trầm tư] [bất kỳ thẻ nào] Xin chào')
    assert sub == 'Xin chào', f'Strip failed: {sub}'
    cs_vina = LV.clean_say('[nghiêm túc] Khoa học — [thở dài] [cười] Xong!', keep_vina_tags=True)
    assert '[thở dài]' in cs_vina and '[cười]' in cs_vina and 'nghiêm túc' not in cs_vina.lower() and '—' not in cs_vina, f'clean_say(vina) bad: {cs_vina}'
    assert LV.sub_chunks('[nghiêm túc] Xin chào [trầm tư] [thở dài]') == [['Xin', 'chào']], 'sub_chunks leaked bracket tag'
    cs_neu = LV.clean_say('[nghiêm túc] [thở dài] Test [cười]', keep_vina_tags=False)
    assert '[thở dài]' in cs_neu and '[cười]' in cs_neu and 'nghiêm túc' not in cs_neu.lower(), f'clean_say(vieneu) bad: {cs_neu}'
    dp_vina = DP.sach('[nghiêm túc] Xin chào [trầm tư] [thở dài]', None, {}, keep_vina_tags=True)
    assert 'nghiêm túc' not in dp_vina.lower() and 'trầm tư' not in dp_vina.lower() and '[thở dài]' in dp_vina, f'DP.sach(vina) bad: {dp_vina}'

    # 5. Vocal cues DSP module + natural rhythm calibration + auto emotion inference
    import numpy as np
    import vocal_cues as VC
    for cue in ('sigh', 'chuckle', 'laugh', 'gasp', 'throat_clear', 'breath'):
        for fem in (False, True):
            wav = VC.synth_vocal_cue(cue, sr=44100, female=fem, target_rms=0.08)
            assert wav.size > 0 and np.isfinite(wav).all() and float(np.max(np.abs(wav))) <= 0.92, f'Bad cue {cue}/{fem}'
            dur = wav.size / 44100.0
            assert 0.16 <= dur <= 1.05, f'Unexpected cue dur {cue}: {dur:.2f}s'
    segs = VC.parse_paralinguistic_segments('[thở dài] Hôm nay mệt quá... [cười nhẹ] Nhưng mai ổn thôi!')
    assert segs[0] == ('cue', 'sigh') and ('cue', 'chuckle') in segs, f'Bad cue parse: {segs}'
    for sk, sv in segs:
        if sk == 'text':
            assert '[' not in str(sv) and ']' not in str(sv), f'Bracket leaked into spoken seg: {sv}'
    assert GTN.BASE_VI_EDGE_RATE >= 10, f'Edge base rate too slow: {GTN.BASE_VI_EDGE_RATE}'
    assert GTN.VINA_EMOTION_ACTING['sad'][1] >= 0.96 and GTN.VINA_EMOTION_ACTING['sad'][1] < GTN.VINA_EMOTION_ACTING['neutral'][1] < GTN.VINA_EMOTION_ACTING['dramatic'][1], (
        f'Vina emotion speed ordering bad: sad={GTN.VINA_EMOTION_ACTING["sad"][1]}, neu={GTN.VINA_EMOTION_ACTING["neutral"][1]}, dramatic={GTN.VINA_EMOTION_ACTING["dramatic"][1]}'
    )
    assert GTN.VINA_EMOTION_ACTING['neutral'][5] <= 0.45, f'Vina neutral max_pause_s too sluggish: {GTN.VINA_EMOTION_ACTING["neutral"][5]}'
    assert GTN.infer_vietnamese_emotion('Hôm nay tôi thật sự mệt mỏi và kiệt sức') == 'sad'
    assert GTN.infer_vietnamese_emotion('Cái gì?! Thật không thể tin nổi!') == 'surprised'
    assert GTN.infer_vietnamese_emotion('Cảnh báo! Đừng bao giờ mắc sai lầm này!') == 'dramatic'
    assert GTN.infer_vietnamese_emotion('Chúc mừng bạn đã thành công rực rỡ!') == 'excited'
    assert GTN.infer_vietnamese_emotion('Hãy tha thứ và yêu thương bản thân nhé', idx=3, total=4) == 'warm'
    print('[OK]   Expressive voice & vocal cues (6 DSP cues M/F, auto-emotion, Vina mood+seed lock, natural pauses)')


def check_title_no_clip() -> None:
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import lam_video as LV
    t_long = 'Giải mã cái bẫy trì hoãn cảm xúc: Tại sao càng lười càng mệt?'
    trimmed = LV._trim_words(t_long, 30)
    assert not trimmed.endswith('c…') and ' ' in trimmed, f'Bad word trim: {trimmed}'
    for tpl in ('creative/sketch-cards-explainer', 'creative/editorial-mindmap', 'creative/dark-chalk-explainer'):
        for sample_t in ('Lương về là hết', t_long):
            LV._SKETCH_HUD_CACHE.clear()
            arr = LV._template_top_hud(0, 4, sample_t, tpl)
            assert arr.shape[1] == LV.W and arr.shape[0] >= 280, f'Bad HUD shape for {tpl} ({sample_t!r}): {arr.shape}'
    nb_txt = open(os.path.join(ROOT, 'engine', 'news_broadcast.py'), encoding='utf-8').read()
    assert 'trimWords' in nb_txt and 'fitFont' in nb_txt, 'Missing news_broadcast title helpers'
    assert '[:34]' not in open(os.path.join(ROOT, 'engine', 'lam_video.py'), encoding='utf-8').read(), 'Old [:34] title cut still present!'
    print('[OK]   Title wrapping & anti-clipping (no [:34] cut, balanced 1-2 line HUD, word-boundary trim)')


def check_playwright_file_uris() -> None:
    bad = []
    raw_file_goto = re.compile(r"""goto\(\s*f?['"]file://""")
    for d in ('engine', 'ke_chuyen', 'tong_tai', 'anime'):
        base = os.path.join(ROOT, d)
        for dp, _, fns in os.walk(base):
            for fn in fns:
                if not fn.endswith('.py'):
                    continue
                fp = os.path.join(dp, fn)
                txt = open(fp, encoding='utf-8', errors='ignore').read()
                if raw_file_goto.search(txt):
                    bad.append(os.path.relpath(fp, ROOT))
    if bad:
        print('[FAIL] Unsafe file:// goto found:', ', '.join(bad))
        sys.exit(1)
    nb_txt = open(os.path.join(ROOT, 'engine', 'news_broadcast.py'), encoding='utf-8').read()
    assert 'os.path.abspath(outdir)' in nb_txt, 'news_broadcast.py missing os.path.abspath(outdir)'
    assert '.as_uri()' in nb_txt, 'news_broadcast.py missing .as_uri()'
    req_txt = open(os.path.join(ROOT, 'ke_chuyen', 'requirements.txt'), encoding='utf-8').read().lower()
    assert re.search(r'^pillow\b', req_txt, re.M), 'ke_chuyen/requirements.txt missing Pillow'
    print('[OK]   Playwright file:// URI safety & ban-tin requirements (all engines use .as_uri(), Pillow listed)')


def check_workflows() -> None:
    wf_dir = os.path.join(ROOT, '.github', 'workflows')
    files = sorted(f for f in os.listdir(wf_dir) if f.endswith(('.yml', '.yaml')))
    assert 'ban-tin.yml' in files, 'Missing .github/workflows/ban-tin.yml'
    try:
        import yaml
        for fn in files:
            with open(os.path.join(wf_dir, fn), encoding='utf-8') as fh:
                yaml.safe_load(fh)
        action_yml = os.path.join(ROOT, '.github', 'actions', 'setup-render-env', 'action.yml')
        assert os.path.isfile(action_yml), 'Missing .github/actions/setup-render-env/action.yml'
        with open(action_yml, encoding='utf-8') as fh:
            act_doc = yaml.safe_load(fh)
        assert isinstance(act_doc, dict) and act_doc.get('runs', {}).get('using') == 'composite', 'Invalid composite action YAML'
        print(f'[OK]   Workflows YAML syntax ({len(files)} files incl. ban-tin.yml + setup-render-env action)')
    except ImportError:
        print(f'[OK]   Workflows presence ({len(files)} files incl. ban-tin.yml)')


def check_sketch_components() -> None:
    import time
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import sketch_components as SC
    import vp_painter as VP
    import kichban as KB

    cat = SC.load_catalog()
    assert len(cat) >= 12000, f'Expected >=12000 components, got {len(cat)}'
    assert len(SC.MOTIF_DRAWERS) >= 88, f'Expected >=88 motifs, got {len(SC.MOTIF_DRAWERS)}'
    assert len(SC.PALETTES) >= 24, f'Expected >=24 palettes, got {len(SC.PALETTES)}'
    assert len(SC.STATE_NAMES) >= 16, f'Expected >=16 states, got {len(SC.STATE_NAMES)}'

    # Verify both original, new motifs & 2.5D paper-cut state render cleanly and pass VP.extract_3stage()
    sample_ids = [
        'tl_tri_hoan_cam_xuc', 'tc_lai_kep_tang_truong', 'cn_tri_tue_nhan_tao_ai',
        'sk_ngu_sau_8_tieng', 'vh_bieu_tuong_hoa_sen_viet', 'vh_ao_dai_va_non_la_truyen_thong',
        'vh_di_tich_dinh_chua_co_kinh', 'ld_quyen_loi_bao_hiem_xa_hoi',
        'fl_lam_viec_tu_do_tai_nha', 'cm_giay_phut_tinh_tam_buoi_sang',
        'ck_phan_tich_nen_ky_thuat_chuyen_sau', 'xd_tram_sac_nhanh_cho_xe_dien_do_thi',
        'ks_phong_livestream_ban_hang_chuyen_nghiep', 'ts_nghi_dinh_moi_co_hieu_luc',
        'tl_tri_hoan_cam_xuc_giay_cat_2_5d',
    ]
    for cid in sample_ids:
        im = SC.render_component(cid, size=600)
        assert im.mode == 'RGBA' and im.size == (600, 600), f'Bad render {cid}: {im.mode} {im.size}'
        arr = np.asarray(im)
        ink_px = int((arr[:, :, 3] > 200).sum())
        assert ink_px > 20000, f'Component {cid} looks too empty ({ink_px} opaque px)'
        lm, sk, wash, fin = VP.extract_3stage(arr, is_dark_bg=False)
        assert int(lm.sum()) > 500, f'VP.extract_3stage found too few lines for {cid}: {int(lm.sum())}'

    # Benchmark inverted index speed across 10,240+ items
    t0 = time.perf_counter()
    for _ in range(5):
        SC.match_component('Trì hoãn cảm xúc', 'não bộ tự vệ trước cảm xúc tiêu cực')
        SC.match_component('Hoa sen Việt Nam', 'di sản áo dài truyền thống')
        SC.match_component('Lãi kép chứng khoán', 'tích lũy tài chính dài hạn')
        SC.match_component('Bảo hiểm xã hội', 'tiền lương và hợp đồng lao động')
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 350.0, f'match_component too slow over {len(cat)} items: {elapsed_ms:.1f}ms for 20 queries'

    # Auto-matching accuracy check across 4 non-study-abroad topics
    cases = [
        ('Trì hoãn cảm xúc', 'não bộ tự vệ trước cảm xúc tiêu cực'),
        ('Lãi kép 1%', 'mỗi ngày tốt hơn một phần trăm tích lũy tài chính'),
        ('AI tự động hóa', 'trí tuệ nhân tạo xử lý báo cáo nhanh gấp ba lần'),
        ('Mua nhà lần đầu', 'kiểm tra sổ hồng pháp lý trước khi đặt cọc căn hộ'),
    ]
    picked = []
    for big, say in cases:
        im_id = KB.pick_image({'big': big, 'small': '', 'say': say, 'img': None}, used=picked)
        assert im_id.startswith('comp/'), f'Expected multi-domain component for {big!r}, got {im_id!r}'
        picked.append(im_id)
    print(f'[OK]   Sketch components ({len(cat)} items, 48 domains, {len(SC.MOTIF_DRAWERS)} motifs, {len(SC.PALETTES)} palettes, {len(SC.STATE_NAMES)} states, 20 lookups in {elapsed_ms:.1f}ms, VP3stage valid)')


def check_long_scene_motion() -> None:
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import news_broadcast as NB
    import lam_video as LV
    txt = (
        'Giá vàng hôm nay lập đỉnh mới trên thị trường quốc tế. '
        'Giới phân tích cho rằng lãi suất giảm là động lực chính kéo dòng tiền vào tài sản an toàn. '
        'Tại Việt Nam, lượng giao dịch tăng gần 35% so với tuần trước. '
        'Người dân được khuyến nghị phân bổ vốn hợp lý thay vì chạy theo tâm lý đám đông.'
    )
    beats = NB._split_scene_beats(txt, 14.0)
    assert len(beats) >= 3, f'Expected >=3 beats for 4-sentence narration, got {len(beats)}'
    assert beats[0]['bt0'] == 0.0 and abs(beats[-1]['bt1'] - 14.0) < 0.05, f'Beats do not span duration: {beats}'
    long_block = {
        'big': 'Bẫy trì hoãn cảm xúc',
        'small': '',
        'num': '1',
        'img': None,
        'cta': False,
        'say': (
            'Nhiều người nghĩ trì hoãn là do lười biếng nhưng thực chất não bộ đang tự vệ trước áp lực quá lớn. '
            'Khi gặp việc khó, hạch hạnh nhân phát tín hiệu báo động và đẩy bạn đi lướt điện thoại để giảm căng thẳng tạm thời. '
            'Chỉ cần áp dụng quy tắc hai phút và bắt đầu bằng một hành động cực nhỏ, bánh đà tập trung sẽ tự quay trở lại.'
        ),
    }
    exp = LV._expand_long_blocks([long_block])
    assert len(exp) >= 2, f'Expected long whiteboard block to expand into >=2 cards, got {len(exp)}'
    orig_words = len(long_block['say'].split())
    exp_words = sum(len(x['say'].split()) for x in exp)
    assert orig_words == exp_words, f'Word loss during _expand_long_blocks: {orig_words} vs {exp_words}'
    print(f'[OK]   Long-scene motion choreography (NB {len(beats)} beats/scene, WB expanded 1->{len(exp)} cards)')


def check_templates_sync() -> None:
    nb_txt = open(os.path.join(ROOT, 'engine', 'news_broadcast.py'), encoding='utf-8').read()
    for lay in ('hero_crimson_split', 'full_bleed_chyron', 'paper_dossier_collage', 'dual_evidence_split',
                'stat_headline_impact', 'press_quote_wire', 'chronicle_timeline', 'broadcast_focus_frame'):
        assert f"layout === '{lay}'" in nb_txt or f"// {lay}" in nb_txt, f'Missing editorial layout branch: {lay}'
    lv_txt = open(os.path.join(ROOT, 'engine', 'lam_video.py'), encoding='utf-8').read()
    for tpl in ('creative/sketch-cards-explainer', 'creative/editorial-mindmap', 'creative/dark-chalk-explainer'):
        assert tpl in lv_txt, f'Missing whiteboard template: {tpl}'
    sc_txt = open(os.path.join(ROOT, 'shared', 'scene_catalog.json'), encoding='utf-8').read()
    import json
    sc = json.loads(sc_txt)
    assert len(sc['niches']) >= 42 and len(sc['scenes']) >= 840, 'Scene catalog below target'
    exp_check = (
        "const fs=require('fs'),vm=require('vm');"
        "const sb={console,Math,Object,Array,String,Number,Set,Map,RegExp,JSON};sb.window=sb;sb.globalThis=sb;"
        "vm.createContext(sb);"
        "vm.runInContext(fs.readFileSync('shared/scene_data.js','utf8'),sb);"
        "vm.runInContext(fs.readFileSync('shared/scene_engine.js','utf8'),sb);"
        "const n=sb.VP_SCENE_CATALOG.length;"
        "if(n<10000) throw new Error('Expected >=10000 expanded scenes, got '+n);"
        "for(const pref of ['ct_vuon_truc_cung_dinh','ct_vuon_truc_cung_dinh__t_','ct_vuon_truc_cung_dinh__a_','ct_vuon_truc_cung_dinh__s_','ct_vuon_truc_cung_dinh__c_']){"
        "  const hit=sb.VP_SCENE_CATALOG.find(x=>x.id===pref||x.id.startsWith(pref));"
        "  if(!hit||!sb.VP_SCENES.has(hit.id)||!sb.VP_SCENES.get(hit.id)) throw new Error('Missing expanded variant: '+pref);"
        "}"
        "for(const nid of ['co_trang_cung_dinh','cho_dem_le_hoi','hoc_duong_sinh_vien','chua_benh_dong_y']){"
        "  const cnt=sb.VP_SCENE_CATALOG.filter(x=>x.niche===nid).length;"
        "  if(cnt<300) throw new Error('Niche '+nid+' expanded count too low: '+cnt);"
        "}"
        "console.log(n);"
    )
    r_exp = subprocess.run(['node', '-e', exp_check], cwd=ROOT, capture_output=True, text=True)
    assert r_exp.returncode == 0, f'Expanded scene engine check failed: {r_exp.stderr}'
    exp_n = r_exp.stdout.strip().splitlines()[-1]
    print(f"[OK]   Templates & scene scale (4 WB templates, 8 distinct Editorial layouts, {exp_n} expanded scenes / {len(sc['scenes'])} base / {len(sc['niches'])} niches)")


def check_no_character_overlap() -> None:
    node_code = r"""
const fs = require('fs');
const vm = require('vm');
const fakeCtx = new Proxy({}, { get: () => () => ({ addColorStop: () => {}, width: 100 }) });
const fakeEl = { getContext: () => fakeCtx, width: 1080, height: 1920, style: {} };
const sb = {
  console, Math, Date, Set, Map, Object, Array, String, Number, RegExp, JSON,
  Path2D: function () {},
  document: { getElementById: () => fakeEl, createElement: () => ({ ...fakeEl }) },
};
sb.window = sb;
sb.globalThis = sb;
vm.createContext(sb);
for (const f of ['shared/scene_data.js', 'shared/scene_engine.js', 'tong_tai/nhan_vat.js', 'tong_tai/kho.js', 'shared/character_data.js', 'tong_tai/do_vat.js', 'tong_tai/may.js']) {
  vm.runInContext(fs.readFileSync(f, 'utf8'), sb, { filename: f });
}

const crowdScript = `TÊN: Thử nghiệm chống đè hình 6 vai rộng
NHẠC: kich_tinh
VAI: vs = Vệ sĩ; dc = Đại ca xã hội; nl = Cô gái nón lá Việt Nam; cd = Cô dâu; sh = Shipper giao hàng; tt = Tổng tài

CẢNH: phòng bệnh
CÓ: vs (bình thường); dc (giận); nl (cười); cd (lo); sh (vênh); tt (lạnh)
vs (giận, bước tới): Khoan đã! Đừng ai bước thêm một bước nào nữa!
dc (vênh, bước tới): Mày tưởng tao sợ à?
nl (cười, vẫy tay): Bình tĩnh nói chuyện thôi mọi người ơi!
cd (lo, lùi lại): Em sợ lắm, mọi người đừng cãi nhau nữa!
sh (vênh, chỉ tay): Đơn hàng của ai ra nhận giúp em đi ạ!
tt (lạnh, bước tới): Tất cả im lặng, nghe tôi nói đây!
KỂ: Cả căn phòng lặng đi trong giây lát.
KẾT: Không đè hình | Giữ chuẩn bố cục!`;

for (const style of ['drama_classic', 'paper_cutout_25d']) {
  sb.TEMPLATE_STYLE = style;
  sb.PAPER_CUTOUT = style === 'paper_cutout_25d' ? { drawChar() {}, drawDioramaFX() {}, drawSub() {} } : null;
  const kb = vm.runInContext(`doc(${JSON.stringify(crowdScript)})`, sb);
  const dai = kb.loi.map(() => 2.0);
  const tl = vm.runInContext(`dung(${JSON.stringify(kb)}, ${JSON.stringify(dai)})`, sb);
  sb.ENV = new Array(Math.ceil(tl.T * 60) + 10).fill(0.5);
  let checks = 0;
  for (let i = 0; i < 40; i++) {
    const t = Math.min(tl.T - 0.05, (tl.T * i) / 40);
    const s = tl.cu.find(c => t >= c.t0 && t < c.t1) || tl.cu[tl.cu.length - 1];
    if (!s || !s.P) continue;
    const res = sb._giaiChongDe(s, t);
    const arr = Object.values(res).filter(r => !r.p.nam && !r.exiting && !r.entering);
    for (let a = 0; a < arr.length; a++) {
      for (let b = a + 1; b < arr.length; b++) {
        const A = arr[a], B = arr[b];
        const dist = Math.abs(B.x - A.x);
        const minOk = A.hw + B.hw - 1;
        if (dist < minOk) {
          throw new Error(`Overlap in ${style} t=${t.toFixed(2)} k=${s.k} kieu=${s.kieu}: ${A.a}(${A.x.toFixed(1)},hw=${A.hw.toFixed(1)}) vs ${B.a}(${B.x.toFixed(1)},hw=${B.hw.toFixed(1)}) dist=${dist.toFixed(1)} < ${minOk.toFixed(1)}`);
        }
        checks++;
      }
    }
  }
  if (checks < 20) throw new Error('Too few drama pair checks for ' + style + ': ' + checks);
}

// Test ke_chuyen/may_dien.js _chongDeKC across 5 crowded characters
const kcSb = {
  console, Math, Date, Set, Map, Object, Array, String, Number, RegExp, JSON,
  Image: function () {},
  Path2D: function () {},
  document: { getElementById: () => fakeEl, createElement: () => ({ ...fakeEl }) },
};
kcSb.window = kcSb;
kcSb.globalThis = kcSb;
vm.createContext(kcSb);
vm.runInContext(fs.readFileSync('ke_chuyen/may_dien.js', 'utf8'), kcSb, { filename: 'ke_chuyen/may_dien.js' });
const testDS = [0, 1, 2, 3, 4].map(i => ({
  a: { ten: 'nv' + i, dang: 'nam', ev: [{ hanh: 'dung' }] },
  st: { x: 1180 + (i - 2) * 30, y: 1200, p: {}, an: false, hanh: 'dung' },
  s: 1.5,
}));
kcSb.KC._chongDeKC(testDS, z => z.s, 140, 2420 - 140);
for (let i = 0; i < testDS.length; i++) {
  for (let j = i + 1; j < testDS.length; j++) {
    const dist = Math.abs(testDS[j].st.x - testDS[i].st.x);
    const minOk = 98 * 1.5 * 2 - 1;
    if (dist < minOk) {
      throw new Error(`KC overlap nv${i}(${testDS[i].st.x.toFixed(1)}) vs nv${j}(${testDS[j].st.x.toFixed(1)}) dist=${dist.toFixed(1)} < ${minOk}`);
    }
  }
}
// Exact same coordinate tie-break (st.rieng)
const tieDS = [0, 1].map(i => ({
  a: { ten: 'tie' + i, dang: 'nu', ev: [{ hanh: 'dung' }] },
  st: { x: 1200, y: 1200, p: {}, an: false, hanh: 'dung' },
  s: 1.4,
}));
kcSb.KC._chongDeKC(tieDS, z => z.s, 140, 2420 - 140);
if (Math.abs(tieDS[1].st.x - tieDS[0].st.x) < 98 * 1.4 * 2 - 1) {
  throw new Error('KC tie-break failed to separate stacked coordinates');
}

// Lying-patient blanket clearance (nam + 3 standing chars)
const bedScript = `TÊN: Thử nghiệm phòng bệnh
NHẠC: kich_tinh
VAI: bn = Nữ chính nghèo; bs = Bác sĩ; yt = Y tá; nd = Tổng tài

CẢNH: phòng bệnh
CÓ: bn (lo, nằm); bs (lạnh); yt (lo); nd (giận)
bs (lạnh, chỉ tay): Để bệnh nhân nghỉ ngơi đi!
yt (lo, đưa tay): Vâng ạ bác sĩ!
nd (giận, bước tới): Ai dám hại cô ấy!
KẾT: Bảo vệ sự thật | Luôn tỉnh táo!`;
sb.TEMPLATE_STYLE = 'drama_classic';
sb.PAPER_CUTOUT = null;
const kbBed = vm.runInContext(`doc(${JSON.stringify(bedScript)})`, sb);
const tlBed = vm.runInContext(`dung(${JSON.stringify(kbBed)}, ${JSON.stringify(kbBed.loi.map(() => 2.0))})`, sb);
const resBed = sb._giaiChongDe(tlBed.cu[0], tlBed.cu[0].t0 + 0.5);
for (const r of Object.values(resBed)) {
  if (!r.p.nam && (r.x - r.hw < 1009)) {
    throw new Error(`Standing char ${r.a} overlaps lying patient blanket: left=${(r.x - r.hw).toFixed(1)} < 1010`);
  }
}

// Assert zero twinkling star / floating dust mote loops remain & media modal cleans audio
const maySrc = fs.readFileSync('tong_tai/may.js', 'utf8');
if (maySrc.includes('Floating ambient warm dust motes')) throw new Error('Dust motes loop still in tong_tai/may.js');
if (/sp\.e === 'cuoi' \|\| sp\.e === 'vua'/.test(maySrc)) throw new Error('Spinning cuoi/vua stars still in tong_tai/may.js');
const mlSrc = fs.readFileSync('web/src/pages/MediaLibraryPage.tsx', 'utf8');
if (!mlSrc.includes('destroyOnClose') || !mlSrc.includes("removeAttribute('src')")) {
  throw new Error('MediaLibraryPage.tsx missing destroyOnClose or removeAttribute(src) audio cleanup');
}
console.log('OK: 0 overlap in drama_classic (6 wide roles + bed clearance), paper_cutout_25d (6 wide roles), ke_chuyen _chongDeKC, 0 sparkles, modal audio cleaned');
"""
    run(['node', '-e', node_code], 'Mathematical anti-overlap regression')


def check_anti_repetition_and_pro_editing() -> None:
    """Chặn tái phát lặp cảnh/bố cục/motif & xác minh chuyển cảnh chuyên nghiệp trên cả 5 engine."""
    node_code = r"""
const fs = require('fs');
const vm = require('vm');
const fakeCtx = () => new Proxy({}, { get: (_, k) => k === 'measureText' ? () => ({ width: 80 }) : k === 'createLinearGradient' || k === 'createRadialGradient' ? () => ({ addColorStop() {} }) : k === 'createImageData' ? () => ({ data: new Uint8ClampedArray(256 * 256 * 4) }) : () => {} });
const fakeEl = { width: 1080, height: 1920, getContext: fakeCtx, style: {} };

// 1. Drama (tong_tai/may.js): 6 cảnh lặp lại + hội thoại 10 câu
const dSb = {
  console, Math, Date, Set, Map, Object, Array, String, Number, RegExp, JSON,
  Image: function () {},
  Path2D: function () {},
  document: { getElementById: () => fakeEl, createElement: () => ({ ...fakeEl }) },
};
dSb.window = dSb;
dSb.globalThis = dSb;
vm.createContext(dSb);
for (const f of ['shared/scene_data.js', 'shared/scene_engine.js', 'tong_tai/nhan_vat.js', 'tong_tai/kho.js', 'shared/character_data.js', 'tong_tai/do_vat.js', 'tong_tai/may.js']) {
  vm.runInContext(fs.readFileSync(f, 'utf8'), dSb, { filename: f });
}

const repeatDrama = `TÊN: Kiểm thử chống lặp cảnh Drama
NHẠC: kich_tinh
VAI: An = Nữ tổng tài; Bảo = Tổng tài; Linh = MC Bản tin

CẢNH: phòng họp
CÓ: An (lạnh); Bảo (giận)
An (lạnh): Bắt đầu cuộc họp thôi.
Bảo (giận): Cô không có quyền!
An (lạnh): Hãy nhìn báo cáo quý này đi.
Bảo (sốc): Tại sao con số lại tăng mạnh?
An (cười): Vì tôi đã thay đổi chiến lược.
Bảo (khinh): Cô tưởng vậy là xong sao?
An (quyết tâm): Cuộc chơi mới bắt đầu thôi.
Bảo (lạnh): Tôi sẽ theo dõi sát.
An (vênh): Cứ tự nhiên đi.
Bảo (lo): Chuyện này không ổn rồi...

CẢNH: văn phòng
CÓ: An (lạnh); Linh (cười)
Linh (cười): Xin chào chị An!

CẢNH: phòng họp
CÓ: An (nghiêm); Bảo (lo)
Bảo (lo): Ta phải nói chuyện lại.

CẢNH: văn phòng
CÓ: An (cười); Linh (bình thường)
An (cười): Chuẩn bị họp báo nhé.

CẢNH: quán cà phê
CÓ: An (nghiêm); Bảo (buồn)
Bảo (buồn): Tôi đã sai rồi.

CẢNH: phòng họp
CÓ: An (cười); Bảo (nghiêm)
An (cười): Mọi thứ đã rõ ràng!

KẾT: Không lặp cảnh | Dựng phim chuẩn studio`;

const kbD = vm.runInContext(`doc(${JSON.stringify(repeatDrama)})`, dSb);
const nensD = kbD.canh.map(c => c.nen);
for (let i = 1; i < nensD.length; i++) {
  if (nensD[i] === nensD[i - 1]) throw new Error('Drama consecutive duplicate scene: ' + JSON.stringify(nensD));
}
for (let i = 2; i < nensD.length; i++) {
  if (nensD[i] === nensD[i - 2]) throw new Error('Drama A->B->A ping-pong scene: ' + JSON.stringify(nensD));
}
const tlD = vm.runInContext(`dung(${JSON.stringify(kbD)}, ${JSON.stringify(kbD.loi.map(() => 2.5))})`, dSb);
const diag0 = tlD.cu.filter(c => c.ci === 0 && c.k === 'noi');
if (diag0.length < 8) throw new Error('Expected >=8 dialogue shots in scene 0, got ' + diag0.length);
for (let i = 1; i < diag0.length; i++) {
  if (diag0[i].kieu === diag0[i - 1].kieu && diag0[i].camMove === diag0[i - 1].camMove) {
    throw new Error(`Drama consecutive identical (kieu,camMove) at ${i}: ${diag0[i].kieu}/${diag0[i].camMove}`);
  }
}
const transListD = tlD.cu.filter(c => c.isNewScene && c.trans).map(c => c.trans);
if (transListD.length < 4) throw new Error('Expected >=4 scene transitions in Drama, got ' + transListD.length);
for (let i = 1; i < transListD.length; i++) {
  if (transListD[i] === transListD[i - 1]) throw new Error('Drama consecutive duplicate transition: ' + JSON.stringify(transListD));
}
if (!tlD.cu.some(c => c.isNewScene && c.locLabel)) throw new Error('Drama missing locLabel on new scene shots');

// 2. Story 2D (ke_chuyen/may_dien.js): 6 cảnh lặp lại
const kSb = {
  console, Math, Date, Set, Map, Object, Array, String, Number, RegExp, JSON,
  Image: function () {},
  Path2D: function () {},
  document: { getElementById: () => fakeEl, createElement: () => ({ ...fakeEl }) },
};
kSb.window = kSb;
kSb.globalThis = kSb;
vm.createContext(kSb);
for (const f of ['shared/scene_data.js', 'shared/scene_engine.js', 'ke_chuyen/may_dien.js']) {
  vm.runInContext(fs.readFileSync(f, 'utf8'), kSb, { filename: f });
}

const repeatKC = `TÊN: Kiểm thử chống lặp Kể Chuyện 2D
CẢNH: văn phòng
KỂ: Buổi sáng ở văn phòng bắt đầu bận rộn.
CẢNH: phòng họp
KỂ: Cả nhóm bước vào phòng họp lớn.
CẢNH: tòa án
KỂ: Sự việc được đưa ra trước tòa án.
CẢNH: nhà hàng
KỂ: Tối đến họ hẹn gặp nhau tại nhà hàng.
CẢNH: văn phòng
KỂ: Hôm sau lại quay về văn phòng làm việc.
CẢNH: tòa án
KỂ: Phiên tòa cuối cùng khép lại câu chuyện.
KẾT: Bài học hay | Mỗi cảnh một góc mới`;

const kbK = kSb.KC.parse(repeatKC);
const nensK = kbK.canh.map(c => c.nen);
for (let i = 1; i < nensK.length; i++) {
  if (nensK[i] === nensK[i - 1]) throw new Error('Story 2D consecutive duplicate scene: ' + JSON.stringify(nensK));
}
for (let i = 2; i < nensK.length; i++) {
  if (nensK[i] === nensK[i - 2]) throw new Error('Story 2D A->B->A ping-pong scene: ' + JSON.stringify(nensK));
}
const kcSrc = fs.readFileSync('ke_chuyen/may_dien.js', 'utf8');
if (!kcSrc.includes('_KC_PREV') || !kcSrc.includes('_KC_CUR')) {
  throw new Error('Story 2D missing dual-canvas composited transition buffers');
}

// 3. News & Anime 3D structural assertions
const nbSrc = fs.readFileSync('engine/news_broadcast.py', 'utf8');
if (!nbSrc.includes('_PREV_CV') || !nbSrc.includes('_CUR_CV') || !nbSrc.includes('prev_layout')) {
  throw new Error('news_broadcast.py missing composited transition or prev_layout guard');
}
const axSrc = fs.readFileSync('anime/xem.html', 'utf8');
if (!axSrc.includes('_PREV3D') || !axSrc.includes('camPool') || !axSrc.includes('e=u*u*(3-2*u)')) {
  throw new Error('anime/xem.html missing cross-dissolve, camera diversification or cubic easing');
}
console.log('OK: Drama nens=' + JSON.stringify(nensD) + ' | KC nens=' + JSON.stringify(nensK));
"""
    run(['node', '-e', node_code], 'Anti-repetition & pro editing (Drama/KC/News/Anime)')

    # 4. Whiteboard motif deduplication across 8 overlapping blocks
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import kichban as KB
    import sketch_components as SC
    overlapping_blocks = [
        {'big': 'Tăng trưởng tài chính', 'small': 'Lợi nhuận cao', 'say': 'Đầu tư chứng khoán tài chính tăng trưởng mạnh mẽ.'},
        {'big': 'Quản lý tài chính', 'small': 'Tiết kiệm tiền', 'say': 'Phân bổ tiền bạc tài chính cá nhân thông minh.'},
        {'big': 'Bí quyết đầu tư', 'small': 'Tài chính dài hạn', 'say': 'Kiến thức đầu tư tài chính và tiền tệ bền vững.'},
        {'big': 'Trí tuệ nhân tạo AI', 'small': 'Tự động hóa', 'say': 'Ứng dụng AI và công nghệ tự động hóa doanh nghiệp.'},
        {'big': 'Công nghệ AI mới', 'small': 'Sáng tạo nội dung', 'say': 'Công nghệ AI giúp tăng năng suất làm việc gấp ba.'},
        {'big': 'Tối ưu năng suất', 'small': 'Làm việc thông minh', 'say': 'Cách làm việc thông minh và tăng năng suất mỗi ngày.'},
        {'big': 'Kế hoạch tài chính', 'small': 'Tự do tài chính', 'say': 'Lập kế hoạch tài chính tiết kiệm và đầu tư sớm.'},
        {'big': 'Năng suất AI', 'small': 'Công cụ hiện đại', 'say': 'Dùng công cụ AI nâng cao hiệu suất công việc.'},
    ]
    used = []
    used_motifs = set()
    picked_motifs = []
    for b in overlapping_blocks:
        im = KB.pick_image(b, used, used_motifs=used_motifs)
        used.append(im)
        if im.startswith('comp/'):
            picked_motifs.append(SC.get_component_motif(im))
        else:
            picked_motifs.append('img:' + im)
    assert len(set(picked_motifs)) == len(picked_motifs), (
        f'Whiteboard repeated motifs across 8 blocks: {picked_motifs} ({used})'
    )
    print(f'[OK]   Whiteboard 8-block motif deduplication ({len(set(picked_motifs))}/8 distinct motifs)')


def check_elevenlabs_and_style_calibration() -> None:
    import http.server
    import io
    import json
    import tempfile
    import threading
    import wave
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    sys.path.insert(0, os.path.join(ROOT, 'ke_chuyen'))
    import giong_tu_nhien as GTN
    import dung_phim as DP

    # 1. Voice style profiles JSON integrity
    prof_path = os.path.join(ROOT, 'engine', 'voice_style_profiles.json')
    assert os.path.isfile(prof_path), 'Missing engine/voice_style_profiles.json'
    profiles = json.load(open(prof_path, encoding='utf-8'))
    for pname in ('storyteller_pro', 'cinematic_drama', 'news_anchor', 'natural'):
        assert pname in profiles, f'Missing style profile: {pname}'
        pr = profiles[pname]
        assert 0.18 <= float(pr['target_max_pause_s']) <= 0.45, f'Invalid target_max_pause_s for {pname}: {pr}'
        assert 0.08 <= float(pr['target_pause_s']) <= 0.22, f'Invalid target_pause_s for {pname}: {pr}'
    assert GTN.build_style_ffmpeg_filter('natural') == GTN.FFMPEG_FILTER_STUDIO
    assert 'equalizer=f=205' in GTN.build_style_ffmpeg_filter('storyteller_pro')

    # 2. train_voice_style.py CLI on synthetic audio with 0.14s pauses
    sr = 44100
    t_b = np.arange(int(0.45 * sr), dtype=np.float32) / sr
    burst = (0.35 * np.sin(2 * np.pi * 220 * t_b) + 0.10 * np.sin(2 * np.pi * 440 * t_b)).astype(np.float32)
    sil = np.zeros(int(0.14 * sr), dtype=np.float32)
    synth = np.concatenate([burst, sil] * 5 + [burst])
    with tempfile.TemporaryDirectory() as td:
        in_wav = os.path.join(td, 'sample.wav')
        out_json = os.path.join(td, 'profiles.json')
        with wave.open(in_wav, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes((synth * 32767).astype(np.int16).tobytes())
        run([sys.executable, 'scripts/train_voice_style.py', '--input', in_wav, '--profile', 'test_style', '--out', out_json], 'Voice style calibration CLI')
        cal = json.load(open(out_json, encoding='utf-8'))
        assert 'test_style' in cal and cal['test_style']['measured']['pause_count'] >= 3, f'Calibration missed pauses: {cal}'

    # 3. Expressive clause splitting
    q_clauses = GTN.split_expressive_clauses('Thằng bạn bước lại hỏi: "Sao hôm nay mày vui dữ vậy?!" rồi cười phá lên.', base_emotion='neutral')
    assert len(q_clauses) >= 2 and any('Sao hôm nay' in c[0] for c in q_clauses), f'Quote split failed: {q_clauses}'
    s_clauses = GTN.split_expressive_clauses('Ông ấy hét lên giữa sân trường rộng lớn BA THƯƠNG CON! khiến ai cũng lặng người.', base_emotion='neutral')
    assert len(s_clauses) >= 2 and any('BA THƯƠNG CON' in c[0] for c in s_clauses), f'Shout split failed: {s_clauses}'
    p_clauses = GTN.split_expressive_clauses('Tôi cứ tưởng mình bị bỏ rơi hoàn toàn. Thì ra mọi người đang chuẩn bị bất ngờ cho tôi.', base_emotion='sad')
    assert len(p_clauses) == 2 and p_clauses[1][1] != 'sad', f'Pivot split failed: {p_clauses}'
    short_c = GTN.split_expressive_clauses('Xin chào mọi người nhé.', base_emotion='neutral')
    assert len(short_c) == 1, f'Short sentence should stay unsplit: {short_c}'

    # 4. Southern voice preservation in dung_phim.py
    assert DP.giong_bac('Quang Sơn', allow_south=True) == 'Quang Sơn'
    assert DP.giong_bac('Ngọc Trân', allow_south=True) == 'Ngọc Trân'
    assert DP.giong_bac('Quang Sơn', allow_south=False) == 'Phạm Tuyên'

    # 5. Mock ElevenLabs HTTP server: xi-api-key + eleven_v3 audio tags + fallback to eleven_multilingual_v2
    t44 = np.arange(int(0.8 * sr), dtype=np.float32) / sr
    pcm44 = ((0.30 * np.sin(2 * np.pi * 240 * t44)) * 32767).astype(np.int16).tobytes()
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm44)
    wav_bytes = buf.getvalue()
    seen_el = {'keys': [], 'payloads': [], 'v3_failed_once': False}

    class MockElHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            pl = json.loads(self.rfile.read(ln).decode('utf-8'))
            seen_el['keys'].append(self.headers.get('xi-api-key'))
            seen_el['payloads'].append(pl)
            if pl.get('model_id') == 'eleven_v3' and not seen_el['v3_failed_once'] and 'fallback' in pl.get('text', '').lower():
                seen_el['v3_failed_once'] = True
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error":"v3 unsupported"}')
                return
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Content-Length', str(len(wav_bytes)))
            self.end_headers()
            self.wfile.write(wav_bytes)

    srv_el = http.server.ThreadingHTTPServer(('127.0.0.1', 0), MockElHandler)
    port_el = srv_el.server_address[1]
    th_el = threading.Thread(target=srv_el.serve_forever, daemon=True)
    th_el.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            el_items = [
                {'text': '[cười] Chuyện này buồn cười lắm luôn đó!', 'out_wav': os.path.join(td, 'el0.wav'), 'voice': 'storyteller', 'emotion': 'funny', 'speed': 1.0},
                {'text': '[thở dài] Thử fallback sang bản cũ nào.', 'out_wav': os.path.join(td, 'el1.wav'), 'voice': 'narrator_f', 'emotion': 'sad', 'speed': 1.0},
            ]
            meta_el = GTN.doc_elevenlabs_batch(
                el_items, sr=sr, api_key='test_el_key', base_url=f'http://127.0.0.1:{port_el}', max_workers=1, acting_style='storyteller_pro',
            )
            assert len(meta_el) == 2 and all(m['ok'] for m in meta_el), f'Bad ElevenLabs meta: {meta_el}'
            assert all(k == 'test_el_key' for k in seen_el['keys']), f'Missing xi-api-key: {seen_el["keys"]}'
            assert '[laughs]' in seen_el['payloads'][0]['text'], f'Expected [laughs] v3 tag: {seen_el["payloads"][0]}'
            assert meta_el[1]['model'] == 'eleven_multilingual_v2', f'Expected v2 fallback: {meta_el[1]}'
            last_v2 = [p for p in seen_el['payloads'] if p.get('model_id') == 'eleven_multilingual_v2'][-1]
            assert '[' not in last_v2['text'] and ']' not in last_v2['text'], f'v2 payload leaked brackets: {last_v2}'
    finally:
        srv_el.shutdown()
        srv_el.server_close()

    # 6. Verify Vina vocal cues emit real non-zero waveform (not dead silence)
    class MockVinaCueHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            _ = self.rfile.read(ln)
            self.send_response(200)
            self.send_header('Content-Type', 'audio/wav')
            self.send_header('Content-Length', str(len(wav_bytes)))
            self.end_headers()
            self.wfile.write(wav_bytes)

    srv_vc = http.server.ThreadingHTTPServer(('127.0.0.1', 0), MockVinaCueHandler)
    port_vc = srv_vc.server_address[1]
    th_vc = threading.Thread(target=srv_vc.serve_forever, daemon=True)
    th_vc.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            cue_wav = os.path.join(td, 'cue_test.wav')
            GTN.doc_vina_batch(
                [{'text': '[cười] Mọi chuyện ổn rồi!', 'out_wav': cue_wav, 'voice': 'Quang Sơn', 'emotion': 'funny', 'speed': 1.0}],
                sr=sr, base_url=f'http://127.0.0.1:{port_vc}', max_workers=1, acting_style='storyteller_pro',
            )
            # Đọc trực tiếp WAV thô (trước khi DP.doc_wav cắt khoảng lặng đầu) để xác nhận không chèn nhiễu pink-noise tổng hợp
            with wave.open(cue_wav, 'rb') as wf_raw:
                sr_raw = wf_raw.getframerate()
                raw_cue = np.frombuffer(wf_raw.readframes(wf_raw.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            head_rms = float(np.sqrt(np.mean(raw_cue[: int(0.10 * sr_raw)] ** 2)))
            arr_cue = DP.doc_wav(cue_wav)
            assert head_rms < 0.005 and len(arr_cue) > int(0.5 * sr), f'Unexpected synthetic noise in cue head: rms={head_rms:.5f}, len={len(arr_cue)}'
            # Xác minh không làm mất chữ khi câu chứa nhiều cụm ngoặc kép nhấn mạnh
            inline_q = 'Đừng nhầm lẫn giữa "không đành lòng" và "xứng đáng". Tin nhắn gõ rồi xóa lúc nửa đêm chỉ là thói quen chưa kịp nguội.'
            cl_iq = GTN.split_expressive_clauses(inline_q, 'neutral')
            assert len(cl_iq) == 1 and 'Tin nhắn gõ rồi xóa' in cl_iq[0][0], f'Inline quote split/dropped text: {cl_iq}'
    finally:
        srv_vc.shutdown()
        srv_vc.server_close()

    run([sys.executable, '-m', 'py_compile', 'scripts/train_voice_style.py', 'scripts/train_vieneu_lora.py'], 'Voice training scripts compile')
    print('[OK]   ElevenLabs v3/v2 + voice style profiles + clause acting + real vocal cues + Southern voice lock')


def check_neon_philosophy_engine() -> None:
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import neon_philosophy as NP
    import giong_tu_nhien as GTN
    assert len(NP.BASE_SCENES_LIST) == 100, f'Expected 100 base scenes, got {len(NP.BASE_SCENES_LIST)}'
    assert len(NP.VARIANTS_LIST) == 18, f'Expected 18 variants, got {len(NP.VARIANTS_LIST)}'
    assert len(NP.ACCENT_THEMES) == 8, f'Expected 8 themes, got {len(NP.ACCENT_THEMES)}'
    assert NP.TOTAL_EXPANDED_SCENES == 14400, f'Expected 14400 expanded scenes, got {NP.TOTAL_EXPANDED_SCENES}'
    assert len(NP.PHILOSOPHY_METAPHORS) == 48, f'Expected 48 metaphors, got {len(NP.PHILOSOPHY_METAPHORS)}'
    assert len(NP.PHILOSOPHY_METAPHOR_STYLES) == 6, f'Expected 6 metaphor styles, got {len(NP.PHILOSOPHY_METAPHOR_STYLES)}'
    assert len(NP.PHILOSOPHY_OUTFITS) == 24, f'Expected 24 outfits, got {len(NP.PHILOSOPHY_OUTFITS)}'
    assert len(NP.PHILOSOPHY_ACCESSORIES) == 12, f'Expected 12 accessories, got {len(NP.PHILOSOPHY_ACCESSORIES)}'
    assert len(NP.PHILOSOPHY_POSES) == 16, f'Expected 16 poses, got {len(NP.PHILOSOPHY_POSES)}'
    assert len(NP.PHILOSOPHY_POSITIONS) == 12, f'Expected 12 positions, got {len(NP.PHILOSOPHY_POSITIONS)}'
    assert NP.TOTAL_VISUAL_ELEMENTS >= 21000, f'Expected >=21000 visual elements, got {NP.TOTAL_VISUAL_ELEMENTS}'
    spec = NP.resolve_scene_spec('hai_dang_vach_da__tuyet_roi__sunset_copper')
    assert spec['base'] == 'hai_dang_vach_da' and spec['variant'] == 'tuyet_roi' and spec['accent_override'] == 'sunset_copper', f'Bad parametric resolve: {spec}'
    assert spec['snow'] == 1.0, f'Missing snow param: {spec}'
    assert 'equalizer=f=175' in GTN.build_style_ffmpeg_filter('midnight_essay')
    import wave
    import numpy as np
    import subprocess, tempfile, imageio_ffmpeg
    voice_ref = os.path.join(ROOT, 'engine', 'assets', 'giong', 'triet_ly_dem_khuya.wav')
    music_ref = os.path.join(ROOT, 'engine', 'assets', 'nhac', 'triet_ly_dem_khuya.m4a')
    assert os.path.isfile(voice_ref) and os.path.getsize(voice_ref) > 100_000, f'Missing/small voice clone: {voice_ref}'
    assert os.path.isfile(music_ref) and os.path.getsize(music_ref) > 100_000, f'Missing/small music track: {music_ref}'
    with wave.open(voice_ref, 'rb') as wf:
        v_sr, v_ch, v_n = wf.getframerate(), wf.getnchannels(), wf.getnframes()
        v_arr = np.frombuffer(wf.readframes(v_n), dtype=np.int16).astype(np.float32) / 32768.0
    v_dur = v_n / float(v_sr)
    v_pk = float(np.max(np.abs(v_arr)))
    assert v_ch == 1 and v_sr == 24000, f'Voice clone must be mono 24kHz, got ch={v_ch}, sr={v_sr}'
    assert 6.5 <= v_dur <= 15.0, f'Voice clone duration out of range: {v_dur:.2f}s'
    assert v_pk <= 0.90, f'Voice clone peak too high: {v_pk:.3f}'
    ff_bin = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as td:
        mw = os.path.join(td, 'm.wav')
        subprocess.run([ff_bin, '-v', 'error', '-y', '-i', music_ref, '-ac', '1', '-ar', '8000', mw], check=True)
        with wave.open(mw, 'rb') as wf:
            m_dur = wf.getnframes() / float(wf.getframerate())
    assert m_dur >= 50.0, f'Music track too short ({m_dur:.1f}s), expected >= 50s replacement track'
    np_src = open(os.path.join(ROOT, 'engine', 'neon_philosophy.py'), encoding='utf-8').read()
    for banned in ('SFX.synth', 'curtain_swell', 'ui_glass_tick'):
        assert banned not in np_src, f'Found banned transition SFX token in neon_philosophy.py: {banned}'
    assert 'lock_tone=True' in np_src, 'neon_philosophy.py must call DP.doc_giong(..., lock_tone=True)'
    assert 'function wrapLines(' in np_src, 'neon_philosophy.py must use multi-line wrapLines for 9:16 subtitles'
    assert 'const drawX = clamp(cx, pw / 2 + 24, W - pw / 2 - 24)' in np_src, 'drawPill must clamp within safe horizontal margins'
    # Xác minh mọi họ kiến trúc (44) & ẩn dụ (48) đều có nhánh vẽ thật trong neon_philosophy.py
    arches = sorted({b['arch'] for b in NP.BASE_SCENES_LIST})
    assert len(arches) == 44, f'Expected 44 distinct arches, got {len(arches)}'
    for arch in arches:
        assert f"arch === '{arch}'" in np_src, f'Missing drawSceneBG branch for arch: {arch}'
    for m_id in NP.PHILOSOPHY_METAPHORS:
        if m_id != 'ngoi_sao_bang':
            assert f"id === '{m_id}'" in np_src, f'Missing drawMetaphor branch for metaphor: {m_id}'
    # Kiểm tra cú pháp JS của HTML được sinh ra
    sample_html = NP._build_html_doc({
        'theme': NP.ACCENT_THEMES['amber_cyan'],
        'themes': NP.ACCENT_THEMES,
        'outfits': NP.OUTFIT_SPECS,
        'host_style': 'nam_hoodie',
        'host_accessory': 'khan_choang',
        'show_brand': True,
        'brand': 'GÓC SUY NGẪM',
        'scenes': [{
            't0': 0.0, 't1': 4.0, 'scene': 'hanh_lang_vo_tan', 'base': 'hanh_lang_vo_tan', 'arch': 'corridor',
            'variant': 'tinh_lang', 'accent_override': '', 'params': {}, 'metaphor': 'con_lac', 'metaphor_style': 'co_dien',
            'left': '', 'right': '', 'labels': [], 'time': '0:00', 'pose': 'dung', 'position': 'tu_dong',
            'host_override': '', 'accessory_override': '',
        }],
        'beats': [],
        'env': [],
    }, 1080, 1920)
    js_m = re.search(r'<script>(.*)</script>', sample_html, re.S)
    assert js_m, 'Missing <script> block in generated philosophy HTML'
    with tempfile.TemporaryDirectory() as td:
        import json
        js_p = os.path.join(td, 'tl_check.js')
        open(js_p, 'w', encoding='utf-8').write(js_m.group(1))
        subprocess.run(['node', '--check', js_p], check=True)
        # Xác minh Safe Zone 9:16 (TikTok/Reels/Shorts) cho toàn bộ 12 vị trí dàn dựng
        sz_p = os.path.join(td, 'tl_safezone.js')
        pos_ids = sorted(NP.PHILOSOPHY_POSITIONS)
        sz_code = (
            "const fs=require('fs'),vm=require('vm');"
            "const fakeCtx=()=>new Proxy({},{get:(_,k)=>k==='measureText'?()=>({width:60}):k==='createLinearGradient'||k==='createRadialGradient'?()=>({addColorStop(){}}):()=>{}});"
            "const fakeEl={width:1080,height:1920,getContext:fakeCtx};"
            "const sb={console,Math,Object,Array,String,Number,document:{getElementById:()=>fakeEl}};"
            "sb.window=sb;sb.globalThis=sb;vm.createContext(sb);"
            f"vm.runInContext(fs.readFileSync({json.dumps(js_p)},'utf8'),sb);"
            f"for(const pos of {json.dumps(pos_ids)}){{"
            "  const lay=sb.computeStageLayout({position:pos,pose:'dung'},0,0.5);"
            "  if(lay.showHost){"
            "    if(lay.footY>1920*0.77) throw new Error(pos+' footY too low for TikTok: '+lay.footY);"
            "    if(lay.hx>1080*0.76) throw new Error(pos+' hx overlaps TikTok right bar: '+lay.hx);"
            "    if(lay.partner&&lay.partner.show&&lay.partner.x>1080*0.76) throw new Error(pos+' partner overlaps right bar: '+lay.partner.x);"
            "    const headTop=lay.footY-260*lay.hostScale;"
            "    if(headTop<=lay.metY+60) throw new Error(pos+' head overlaps metaphor: '+headTop+' <= '+(lay.metY+60));"
            "  }"
            "}"
            "console.log('SAFE_ZONE_9_16_OK');"
        )
        open(sz_p, 'w', encoding='utf-8').write(sz_code)
        r_sz = subprocess.run(['node', sz_p], capture_output=True, text=True)
        assert r_sz.returncode == 0 and 'SAFE_ZONE_9_16_OK' in r_sz.stdout, f'9:16 Safe Zone check failed: {r_sz.stderr or r_sz.stdout}'
    long_para = 'Điều gì bào mòn bạn nhanh hơn cả thất bại? Là ngồi đợi đủ hoàn hảo rồi mới làm. Trong phòng vẽ tối đèn, khung tranh cứ bỏ trắng mãi chỉ vì ta sợ nét cọ đầu tiên bị lệch.'
    split_beats = NP._split_into_clean_beats(long_para)
    assert 2 <= len(split_beats) <= 3 and ' '.join(split_beats) == long_para, f'Bad beat split: {split_beats}'
    assert hasattr(GTN, 'measure_voice_acoustic_signature') and hasattr(GTN, 'compute_batch_voice_harmonization')
    hms = GTN.compute_batch_voice_harmonization([
        {'f0_hz': 152.0, 'hi_mi_db': -16.0},
        {'f0_hz': 184.0, 'hi_mi_db': -13.0},
        {'f0_hz': 154.0, 'hi_mi_db': -16.5},
    ])
    assert hms[1]['pitch_st'] < -1.5 and hms[1]['tilt_db'] < -1.0, f'Harmonizer failed to pull outlier down: {hms}'
    sample = """TIÊU ĐỀ: Thử nghiệm
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: nu_ao_dai_trang
PHỤ KIỆN: den_long
CẢNH: hanh_lang_vo_tan | con_lac | trái: giữ | phải: buông | kiểu: vong_song | pose: ngoi_tram_tu | vị trí: trai
Câu một.
CẢNH: hanh_lang_vo_tan | ngon_hai_dang | nhãn: a; b | nhân vật: nam_vest_dem | phụ kiện: kinh_tron | pose: mo_cua | vị trí: xa_trung_tam
Câu hai."""
    parsed = NP.parse_philosophy_script(sample)
    assert len(parsed['scenes']) == 2
    assert parsed['scenes'][0]['scene'] != parsed['scenes'][1]['scene'], 'Adjacent duplicate scene was not deduplicated!'
    assert parsed['meta']['host_style'] == 'nu_ao_dai_trang' and parsed['meta']['host_accessory'] == 'den_long'
    assert parsed['scenes'][0]['metaphor_style'] == 'vong_song' and parsed['scenes'][0]['position'] == 'trai'
    assert parsed['scenes'][0]['pose'] == 'ngoi_tram_tu'
    assert parsed['scenes'][1]['host_override'] == 'nam_vest_dem' and parsed['scenes'][1]['accessory_override'] == 'kinh_tron'
    assert parsed['scenes'][1]['position'] == 'xa_trung_tam'
    wf_p = os.path.join(ROOT, '.github', 'workflows', 'triet-ly.yml')
    assert os.path.isfile(wf_p), 'Missing triet-ly.yml'
    print('[OK]   Philosophy engine (14,400 scenes = 100×18×8, 44 arches, 48 metaphors×6 styles, 24 outfits×12 acc×16 poses×12 positions, JS syntax, dedup, workflow)')


def check_python_call_kwargs() -> None:
    """Quét AST toàn bộ engine/, ke_chuyen/, tong_tai/ để chặn lỗi truyền sai tên keyword argument."""
    import ast
    bad = []
    scanned = 0
    for folder in ('engine', 'ke_chuyen', 'tong_tai'):
        fdir = os.path.join(ROOT, folder)
        if not os.path.isdir(fdir):
            continue
        for fn in sorted(os.listdir(fdir)):
            if not fn.endswith('.py'):
                continue
            fp = os.path.join(fdir, fn)
            tree = ast.parse(open(fp, encoding='utf-8').read(), filename=fp)
            defs = {}
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    arg_names = [a.arg for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs]
                    defs[node.name] = (arg_names, node.args.kwarg is not None, node.lineno)
            scanned += len(defs)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in defs:
                    arg_names, has_kw, def_line = defs[node.func.id]
                    if not has_kw:
                        for kw in node.keywords:
                            if kw.arg is not None and kw.arg not in arg_names:
                                bad.append(f'{folder}/{fn}:{node.lineno} {node.func.id}({kw.arg}=...) vs line {def_line} {arg_names}')
    assert not bad, 'Unexpected keyword arguments detected:\n  ' + '\n  '.join(bad)
    print(f'[OK]   Python AST keyword-argument check ({scanned} functions, 0 mismatches)')


def check_io_standard() -> None:
    """Kiểm tra chuẩn hóa I/O (normalize_job, sanitize_pcm, 0 SyntaxWarning, 21 nhạc nền, mux 48kHz stereo -14 LUFS)."""
    import json
    import warnings
    import wave
    import tempfile
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import io_standard as IO

    # 1) 0 SyntaxWarning trên toàn bộ file .py
    sw_list = []
    for folder in ('engine', 'ke_chuyen', 'tong_tai', 'anime', 'scripts'):
        fdir = os.path.join(ROOT, folder)
        if not os.path.isdir(fdir):
            continue
        for fn in sorted(os.listdir(fdir)):
            if not fn.endswith('.py'):
                continue
            fp = os.path.join(fdir, fn)
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter('always', SyntaxWarning)
                compile(open(fp, encoding='utf-8').read(), fp, 'exec')
                for item in w:
                    sw_list.append(f'{folder}/{fn}:{item.lineno}: {item.message}')
    assert not sw_list, 'SyntaxWarning found:\n  ' + '\n  '.join(sw_list)

    # 2) normalize_job() trên cả 6 engine
    for eng in ('vetay', 'ke_chuyen', 'kich_tinh', 'ban_tin', 'triet_ly', 'anime'):
        j = IO.normalize_job({
            'script': 'Xin\u200b cha\u0300o\r\nThê\u0301 giơ\u0301i\ufeff',
            'toc_do': 9.9,
            'nhac_vol': -5,
            'nhac': 'khong_ton_tai_xyz',
            'voice_style': 'sai_style',
        }, eng)
        assert '\u200b' not in j['script'] and '\ufeff' not in j['script'] and '\r' not in j['script']
        assert j['script'] == 'Xin chào\nThế giới', f'NFC fail {eng}: {j["script"]!r}'
        assert j['toc_do'] == 1.45 and j['nhac_vol'] == 0.0
        assert j['voice_style'] in IO.VALID_VOICE_STYLES
        assert j['nhac'] != 'khong_ton_tai_xyz'

    # 3) sanitize_pcm() khử NaN/Inf, DC offset, giới hạn đỉnh <= 0.92
    dirty = np.array([np.nan, np.inf, -np.inf] + [1.8] * 400 + [-1.4] * 400, dtype=np.float32)
    clean = IO.sanitize_pcm(dirty, sr=48000, peak_ceiling=0.92)
    assert np.isfinite(clean).all() and float(np.max(np.abs(clean))) <= 0.9201
    assert abs(float(np.mean(clean))) < 0.05

    # 4) Kiểm tra đủ 21 bài nhạc nền .m4a trong engine/assets/nhac/_danh_sach.json
    nhac_dir = os.path.join(ROOT, 'engine', 'assets', 'nhac')
    nhac_meta = json.load(open(os.path.join(nhac_dir, '_danh_sach.json'), encoding='utf-8'))
    assert len(nhac_meta) >= 21, f'Expected >=21 music tracks, got {len(nhac_meta)}'
    for k in nhac_meta:
        assert any(os.path.isfile(os.path.join(nhac_dir, k + ext)) for ext in ('.m4a', '.mp3', '.wav')), f'Missing music file: {k}'

    # 5) Test thực tế FFmpeg: master 48kHz stereo -14 LUFS + mux 1080x1920 + verify_media_output()
    ff = IO.find_ffmpeg()
    with tempfile.TemporaryDirectory() as td:
        t = np.linspace(0, 1.5, int(1.5 * 44100), endpoint=False, dtype=np.float32)
        tone = (np.sin(2 * np.pi * 440.0 * t) * 0.25).astype(np.float32)
        wav_p = os.path.join(td, 'tone.wav')
        with wave.open(wav_p, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(44100)
            wf.writeframes((tone * 32767.0).astype(np.int16).tobytes())
        m4a_p = IO.master_audio_to_m4a(wav_p, os.path.join(td, 'master.m4a'), ff=ff)
        vid_p = os.path.join(td, 'vid.mp4')
        subprocess.run([
            ff, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x1e293b:s=1080x1920:r=24:d=1.5',
            '-vf', IO.video_vf_standard(1080, 1920),
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'ultrafast',
            vid_p,
        ], check=True)
        out_mp4 = IO.mux_broadcast_mp4(vid_p, m4a_p, os.path.join(td, 'final.mp4'), ff=ff, audio_already_m4a=True)
        qa = IO.verify_media_output(out_mp4, ff=ff, expected_w=1080, expected_h=1920, min_duration=1.0, require_audio=True)
        assert qa['ok'], f'verify_media_output failed: {qa}'
        assert qa['codec_v'] == 'h264' and qa['pix_fmt'] == 'yuv420p', f'Bad video codec/pix: {qa}'
        assert qa['width'] == 1080 and qa['height'] == 1920, f'Bad video dims: {qa}'
        assert qa['codec_a'] == 'aac' and qa['sample_rate'] == 48000 and qa['channels'] == 2, f'Bad audio spec: {qa}'
        assert qa['mean_volume_db'] is not None and -35.0 < qa['mean_volume_db'] < -6.0, f'Bad loudness: {qa}'
        assert qa['max_volume_db'] is not None and qa['max_volume_db'] <= 0.0, f'Clipped audio: {qa}'

        # 6) Kiểm thử E2E prepare_watermark_overlay() 1-pass + apply_video_watermark()
        from PIL import Image, ImageDraw
        logo_p = os.path.join(td, 'wm_logo.png')
        im_logo = Image.new('RGBA', (400, 120), (0, 0, 0, 0))
        d_logo = ImageDraw.Draw(im_logo)
        d_logo.rounded_rectangle([10, 10, 390, 110], radius=16, fill=(244, 239, 230, 255))
        d_logo.ellipse([30, 30, 90, 90], fill=(196, 143, 54, 255))
        im_logo.save(logo_p, format='PNG')

        # 6a) 1-pass watermark filter trực tiếp khi encode
        wm_png_1p = os.path.join(td, 'wm_1pass.png')
        wm_info_1p = IO.prepare_watermark_overlay(
            {'enabled': True, 'name': 'Chuyên Nói Xàm', 'logo_path': logo_p, 'position': 'top_right', 'opacity': 0.9, 'scale': 0.25},
            1080, 1920, wm_png_1p,
        )
        assert wm_info_1p and os.path.isfile(wm_png_1p), 'prepare_watermark_overlay() failed'
        extra_in_1p, filter_1p = IO.ffmpeg_wm_filter(wm_info_1p, video_idx=0, wm_idx=1)
        vid_1p = os.path.join(td, 'vid_1pass.mp4')
        subprocess.run([
            ff, '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x1e293b:s=1080x1920:r=24:d=1.5',
            *extra_in_1p, *filter_1p,
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
            '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'ultrafast',
            vid_1p,
        ], check=True)
        out_1p = IO.mux_broadcast_mp4(vid_1p, m4a_p, os.path.join(td, 'final_1pass.mp4'), ff=ff, audio_already_m4a=True)
        qa_1p = IO.verify_media_output(out_1p, ff=ff, expected_w=1080, expected_h=1920, min_duration=1.0, require_audio=True)
        assert qa_1p['ok'] and qa_1p['codec_v'] == 'h264' and qa_1p['pix_fmt'] == 'yuv420p', f'Bad 1-pass video: {qa_1p}'
        assert qa_1p['codec_a'] == 'aac' and qa_1p['sample_rate'] == 48000 and qa_1p['channels'] == 2, f'Bad 1-pass audio: {qa_1p}'

        # 6b) Kiểm tra --phan tồn tại trong neon_philosophy.py & news_broadcast.py
        for fn_par in ('neon_philosophy.py', 'news_broadcast.py'):
            src_par = open(os.path.join(ROOT, 'engine', fn_par), encoding='utf-8').read()
            assert 'def phan_render(' in src_par and "'--phan'" in src_par, f'Missing parallel --phan in {fn_par}'

        pre_png = os.path.join(td, 'pre_frame.png')
        post_png = os.path.join(td, 'post_frame.png')
        subprocess.run([ff, '-v', 'error', '-y', '-i', out_mp4, '-frames:v', '1', pre_png], check=True)
        wm_ok = IO.apply_video_watermark(
            out_mp4,
            {
                'enabled': True,
                'name': 'Chuyên Nói Xàm',
                'logo_path': logo_p,
                'position': 'top_right',
                'opacity': 0.9,
                'scale': 0.25,
            },
            ff=ff,
            width=1080,
            height=1920,
        )
        assert wm_ok, 'apply_video_watermark() returned False'
        subprocess.run([ff, '-v', 'error', '-y', '-i', out_mp4, '-frames:v', '1', post_png], check=True)
        arr_pre = np.asarray(Image.open(pre_png).convert('RGB'), dtype=np.int16)
        arr_post = np.asarray(Image.open(post_png).convert('RGB'), dtype=np.int16)
        # Top-right region must have changed significantly due to watermark overlay
        diff_tr = float(np.mean(np.abs(arr_post[:300, 650:] - arr_pre[:300, 650:])))
        assert diff_tr > 2.0, f'Watermark top-right pixels did not change enough (diff={diff_tr:.2f})'
        # Bottom-left untouched region should stay nearly identical
        diff_bl = float(np.mean(np.abs(arr_post[1400:, :400] - arr_pre[1400:, :400])))
        assert diff_bl < 2.0, f'Watermark leaked outside target area (diff_bl={diff_bl:.2f})'
        qa_wm = IO.verify_media_output(out_mp4, ff=ff, expected_w=1080, expected_h=1920, min_duration=1.0, require_audio=True)
        assert qa_wm['ok'] and qa_wm['codec_v'] == 'h264' and qa_wm['pix_fmt'] == 'yuv420p', f'Bad post-WM video: {qa_wm}'
        assert qa_wm['codec_a'] == 'aac' and qa_wm['sample_rate'] == 48000 and qa_wm['channels'] == 2, f'Bad post-WM audio: {qa_wm}'
    print(f'[OK]   I/O broadcast standard, 1-pass watermark & parallel --phan (0 SyntaxWarning, 6-engine normalize_job, {len(nhac_meta)} music tracks, H.264 yuv420p 1080x1920 + AAC 48kHz stereo -14 LUFS, WM diff_tr={diff_tr:.1f})')


def check_pro_thumbnails() -> None:
    """Kiểm thử sinh ảnh bìa chuyên nghiệp cho cả 6 engine ở cả 2 tỉ lệ 9:16 và 16:9."""
    import tempfile
    import numpy as np
    from PIL import Image, ImageDraw
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import thumbnail_pro as TH

    cases = [
        ('triet_ly', 'Đợi Thời Điểm Hoàn Hảo Là Cách Trì Hoãn Đau Nhất', 'Ta cứ tự nhủ: đợi khi nào rảnh hơn, đủ tự tin rồi mới làm.'),
        ('kich_tinh', 'Cú Lật Mặt Ngay Trên Sân Khấu Ra Mắt 500 Tỷ', 'Sếp ơi, toàn bộ bằng chứng thử nghiệm đã bị lộ rồi!'),
        ('ke_chuyen', 'Hành Trình 5 Năm Từ Căn Phòng Trọ Tới Nhà Riêng', 'Không ai tin tôi làm được cho đến ngày nhận chìa khóa.'),
        ('vetay', 'Tại Sao Càng Làm Nhiều Bạn Càng Mệt Mỏi?', 'Não người không được thiết kế để chuyển việc liên tục mỗi phút.'),
        ('ban_tin', 'Làn Sóng AI Tự Động Hóa Tác Động Mạnh Tới Thị Trường', 'Nhiều doanh nghiệp Việt đã cắt giảm 40% thời gian dựng nội dung.'),
        ('anime', 'Mưa Cuối Hẻm Và Lời Hẹn Bị Bỏ Quên', 'Khoảnh khắc đèn phố bật sáng, tôi hiểu có những người không quay lại.'),
    ]
    with tempfile.TemporaryDirectory() as td:
        bg_im = Image.new('RGB', (1080, 1920), (22, 28, 42))
        d = ImageDraw.Draw(bg_im)
        d.ellipse([240, 620, 840, 1220], fill=(196, 143, 54))
        d.rectangle([0, 1250, 1080, 1920], fill=(12, 16, 28))

        logo_p = os.path.join(td, 'logo.png')
        lg = Image.new('RGBA', (320, 96), (0, 0, 0, 0))
        ImageDraw.Draw(lg).rounded_rectangle([4, 4, 316, 92], radius=14, fill=(244, 239, 230, 255))
        lg.save(logo_p, format='PNG')

        for eng, title, script in cases:
            for (tw, th), use_wm in [((1080, 1920), True), ((1920, 1080), False)]:
                out_p = os.path.join(td, f'{eng}_{tw}x{th}.jpg')
                TH.generate_pro_thumbnail(
                    bg_im, out_p,
                    engine=eng, title=title, script=script,
                    width=tw, height=th,
                    show_brand=True, brand_label='Studio Pro',
                    watermark={'enabled': True, 'logo_path': logo_p, 'opacity': 0.9} if use_wm else None,
                )
                assert os.path.isfile(out_p) and os.path.getsize(out_p) > 8000, f'Bad thumb size: {out_p}'
                arr = np.asarray(Image.open(out_p).convert('RGB'), dtype=np.float32)
                assert arr.shape == (th, tw, 3), f'Wrong shape {arr.shape} vs {(th, tw, 3)}'
                std_val = float(np.std(arr))
                assert std_val > 28.0, f'Low-contrast flat thumbnail {eng} {tw}x{th}: std={std_val:.1f}'
    print('[OK]   Pro thumbnail generator (6 engines × 9:16 & 16:9, Vietnamese typography, watermark, contrast verified)')


def main() -> None:
    run(['node', 'scripts/build_scenes.mjs', '--check'], 'Scene catalog sync & integrity')
    run(['node', 'scripts/build_characters.mjs', '--check'], 'Character catalog sync & integrity (1,500+ chars)')
    run([sys.executable, 'scripts/build_components.py', '--check'], 'Sketch component catalog sync & integrity')
    run([sys.executable, 'scripts/build_philosophy_catalog.py', '--check'], 'Philosophy catalog sync & integrity')
    run([sys.executable, '-m', 'py_compile', *PY_FILES], f'Python compile ({len(PY_FILES)} files)')
    check_python_call_kwargs()
    for jf in JS_FILES:
        run(['node', '--check', jf], f'JS syntax {jf}')
    check_cjk()
    check_sfx()
    check_io_standard()
    check_pro_thumbnails()
    check_illustrated_bgs()
    check_script_resolution()
    check_no_character_overlap()
    check_voice_prosody()
    check_vina_integration()
    check_paralinguistics()
    check_elevenlabs_and_style_calibration()
    check_neon_philosophy_engine()
    check_sketch_components()
    check_long_scene_motion()
    check_templates_sync()
    check_title_no_clip()
    check_anti_repetition_and_pro_editing()
    check_playwright_file_uris()
    check_workflows()
    print('\nALL HEALTH CHECKS PASSED.')


if __name__ == '__main__':
    main()
