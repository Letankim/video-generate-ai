# -*- coding: utf-8 -*-
"""Dựng phim người que từ kịch bản.  python ke_chuyen/dung_phim.py job.json out
job.json = {"id": "...", "script": "...", "kenh": "...", "nhac_vol": 50}
FAKE_TTS=1: thử nhanh không cần giọng đọc."""
import base64, difflib, json, os, re, subprocess, sys, time, unicodedata
import numpy as np
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import butter, lfilter, resample_poly

HERE = os.path.dirname(os.path.abspath(__file__)); GOC = os.path.dirname(HERE); SR = 44100; FPS = 24
sys.path.insert(0, os.path.join(GOC, 'engine'))
import studio_sfx as SFX
import io_standard as IO
import shutil
def _find_ff():
    e = os.environ.get('FFMPEG')
    if e: return e
    if shutil.which('ffmpeg'): return 'ffmpeg'
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'
FF = _find_ff()
def log(*a): print(*a, flush=True)

# ---------------- lời đọc ----------------
def phat_am():
    try: d = json.load(open(os.path.join(GOC, 'engine', 'phat_am.json'), encoding='utf-8'))
    except Exception: d = {}
    eng_dir = os.path.join(GOC, 'engine')
    if eng_dir not in sys.path:
        sys.path.insert(0, eng_dir)
    try:
        import giong_tu_nhien as GTN
        safe_mp = GTN.filter_vina_words_map(d)
    except Exception:
        safe_mp = {
            str(k).strip(): str(v).strip()
            for k, v in (d.items() if isinstance(d, dict) else [])
            if str(k).strip() and str(v).strip() and len(str(k).strip()) > 4
        }
    return None, safe_mp
def sach(t, rx, mp, keep_vina_tags=False):
    eng_dir = os.path.join(GOC, 'engine')
    if eng_dir not in sys.path:
        sys.path.insert(0, eng_dir)
    import giong_tu_nhien as GTN
    t = GTN.chuan_hoa_phat_am(t)
    t = re.sub(r'(\d)\.(\d{3})(?!\d)', r'\1\2', t); t = re.sub(r'(\d)\.(\d{3})(?!\d)', r'\1\2', t)
    t = re.sub(r'(\d)\s*%', r'\1 phần trăm', t); t = re.sub(r'(\d)\s*[–-]\s*(\d)', r'\1 đến \2', t)
    if keep_vina_tags:
        saved = []
        keep_rx = re.compile(
            r'\[\s*(?:nghỉ|nghi|ngắt|ngat|pause)(?:\s+[\d.,]+\s*(?:ms|s)?)?\s*\]|'
            r'\[\s*(?:vui(?:\s+vẻ)?|buồn(?:\s+bã)?|giận(?:\s+dữ)?|ngạc\s+nhiên|dịu\s+dàng|'
            r'thở\s+dài|tho\s+dai|sigh|cười\s+nhẹ|cuoi\s+nhe|cười\s+mỉm|cuoi\s+mim|cười\s+lớn|cuoi\s+lon|'
            r'cười\s+đểu|cuoi\s+deu|cười|cuoi|haha|hihi|chuckle|laugh(?:ter)?|khẩy|khay|'
            r'hắng\s+giọng|hang\s+giong|khụ|khu|ahem|há\s+hốc|ha\s+hoc|giật\s+mình|gasp|'
            r'thì\s+thầm|thi\s+tham|whispers?|'
            r'hít\s+thở|hit\s+tho|lấy\s+hơi|breath|inhale)\s*\]',
            re.I,
        )
        t = keep_rx.sub(lambda m: (saved.append(m.group(0)), f'\x01{len(saved) - 1}\x02')[1], t)
        t = re.sub(r'\[[^\]\n]{1,48}\]', ' ', t)
        t = t.replace('–', ', ').replace('—', ', ').replace('&', ' và ')
        # Giữ nguyên dấu ngoặc kép ("...") để split_expressive_clauses() tách lời thoại trực tiếp
        t = re.sub(r'[\[\]{}<>#|_~^@*()]', ' ', t)
        t = re.sub(r'\s+', ' ', t).strip(' ,')
        for i_s, tg in enumerate(saved):
            t = t.replace(f'\x01{i_s}\x02', tg)
        return t
    # Bảo toàn 3 thẻ gốc của VieNeu-TTS v3-Turbo ([cười], [thở dài], [hắng giọng]), XÓA SẠCH mọi thẻ [...] khác
    t = GTN._PARALINGUISTIC_RX.sub(lambda m: f" {GTN.PARALINGUISTIC_VIENEU.get(GTN._norm_para_key(m.group(1)), '')} ", t)
    saved_p = []
    t = re.sub(r'\[(?:cười|thở dài|hắng giọng)\]', lambda m: (saved_p.append(m.group(0)), f'\x01{len(saved_p) - 1}\x02')[1], t, flags=re.I)
    t = re.sub(r'\[[^\]\n]{1,48}\]', ' ', t)
    t = t.replace('…', ', ').replace('...', ', ').replace('–', ', ').replace('—', ', ').replace('&', ' và ')
    t = re.sub(r'["“”\[\]{}<>#|_~^@*()]', ' ', t); t = re.sub(r'\s*,\s*([.!?])', r'\1', t)
    t = re.sub(r'\s+', ' ', re.sub(r'(\s*,\s*){2,}', ', ', t)).strip(' ,')
    for i_s, tg in enumerate(saved_p):
        t = t.replace(f'\x01{i_s}\x02', tg)
    return t
def tron(s):
    s = unicodedata.normalize('NFC', s.lower()); s = re.sub(r'[^\w\s]', ' ', s); return ' '.join(s.split())

_SO = {'một': '1', 'hai': '2', 'ba': '3', 'bốn': '4', 'năm': '5', 'sáu': '6', 'bảy': '7', 'tám': '8', 'chín': '9', 'mười': '10'}
def so_chu(s): return ' '.join(_SO.get(w, w) for w in s.split())

# Danh sách giọng miền Bắc & miền Nam/Trung (không ép đổi miền khi người dùng chọn giọng cụ thể)
GIONG_BAC = ['Xuân Vĩnh', 'Hải Đăng', 'Quốc Tuấn', 'Phạm Tuyên', 'Thiện Minh', 'Thanh Bình', 'Minh Đức', 'Thiền Tâm Đức', 'Adam bựa',
             'Ngọc Huyền', 'Trúc Ly', 'Quỳnh Anh', 'Mai Anh', 'Ngọc Linh', 'Đoan Trang']
GIONG_NU_BAC = ['Ngọc Huyền', 'Trúc Ly', 'Quỳnh Anh', 'Mai Anh', 'Ngọc Linh', 'Đoan Trang']
GIONG_NAM_BO_NAM = ['Quang Sơn', 'Minh Triết', 'Thái Sơn', 'Đức Trí', 'Adam']
GIONG_NAM_BO_NU = ['Ngọc Trân', 'Thùy Dung', 'Thục Đoan', 'Mỹ Duyên', 'Kim Thanh']
DOI_BAC = {'Quang Sơn': 'Phạm Tuyên', 'Thái Sơn': 'Thiện Minh', 'Minh Triết': 'Minh Đức', 'Đức Trí': 'Thanh Bình', 'Adam': 'Hải Đăng',
           'Ngọc Trân': 'Trúc Ly', 'Thùy Dung': 'Mai Anh', 'Thục Đoan': 'Ngọc Linh', 'Mỹ Duyên': 'Quỳnh Anh', 'Kim Thanh': 'Đoan Trang'}
def giong_bac(g, allow_south=False):
    g = (g or '').strip()
    if allow_south and (g in GIONG_NAM_BO_NAM or g in GIONG_NAM_BO_NU):
        return g
    if g in GIONG_BAC: return g
    for k, v in DOI_BAC.items():
        if k.lower() == g.lower():
            return k if allow_south else v
    return g if any(b.lower() in g.lower() for b in GIONG_BAC) else 'Xuân Vĩnh'

def doc_giong_elevenlabs(loi, work, speed=1.0, voice='', acting_style='storyteller_pro', custom_voice_id='', lock_tone=False):
    """Đọc song song bằng ElevenLabs v3 (tự fallback eleven_multilingual_v2 nếu cần) có đầy đủ biểu cảm."""
    sys.path.insert(0, os.path.join(GOC, 'engine'))
    import giong_tu_nhien as GTN
    rx, mp = phat_am()
    v_inner = voice[11:].strip() if voice.startswith('elevenlabs:') else voice.strip()
    forced_el = ''
    if v_inner and v_inner.lower() != 'auto':
        forced_el = GTN.resolve_elevenlabs_voice_id(v_inner)
    elif custom_voice_id:
        forced_el = custom_voice_id.strip()
    male_pool = ['storyteller', 'drama_m', 'deep_m']
    female_pool = ['narrator_f', 'drama_f', 'warm_f']
    role_map = {}
    items = []
    meta = []
    for i, l in enumerate(loi):
        role = (l.get('ai') or l.get('giong') or 'ke').strip()
        if forced_el:
            vid = forced_el
        else:
            if role not in role_map:
                if l.get('nu'):
                    role_map[role] = female_pool[len([x for x in role_map.values() if x in female_pool]) % len(female_pool)]
                elif role.lower() in ('', 'ke', 'kể', 'nguoi_ke', 'người kể', 'narrator'):
                    role_map[role] = 'storyteller'
                else:
                    role_map[role] = male_pool[len([x for x in role_map.values() if x in male_pool]) % len(male_pool)]
            vid = role_map[role]
        inline_emo = GTN.extract_bracket_emotion(l['loi'])
        chu = sach(l['loi'], rx, mp, keep_vina_tags=True)
        p = os.path.join(work, f'el_{i:03d}.wav')
        emo = 'neutral' if lock_tone else (l.get('cam') or l.get('e') or inline_emo or GTN.infer_vietnamese_emotion(l['loi'], idx=i, total=len(loi)))
        items.append({
            'text': chu,
            'out_wav': p,
            'voice': vid,
            'speed': float(speed or 1.0),
            'emotion': emo,
        })
        meta.append((l['loi'], chu, vid, role, emo, p))
    log(f'  tổng hợp {len(items)} câu bằng ElevenLabs Expressive ({acting_style})...')
    res = GTN.doc_elevenlabs_batch(items, ff=FF, sr=SR, acting_style=acting_style, lock_tone=lock_tone)
    ra, kt = [], []
    for i, (raw_l, chu, vid, role, emo, p) in enumerate(meta):
        t_rms = 0.170 if lock_tone else (0.155 if emo == 'whisper' else (0.180 if emo == 'dramatic' else 0.170))
        ra.append(doc_wav(p, target_rms=t_rms))
        kt.append({'cau': raw_l, 'nghe': GTN.strip_vina_tags(chu), 'diem': 1.0, 'mat_tieng': False, 'chua_kiem': False})
        if (i + 1) % 10 == 0 or i + 1 == len(meta):
            m_used = res[i].get('model', 'eleven_v3') if i < len(res) else 'eleven_v3'
            log(f'  [ElevenLabs/{m_used}] {i + 1}/{len(meta)} {vid} ({role}/{emo or "bt"}): {GTN.strip_vina_tags(chu)[:44]}')
    return ra, kt

def doc_giong_edge(loi, work, speed=1.0, voice='', acting_style='natural', lock_tone=False):
    """Đọc song song từng câu bằng Microsoft Edge Neural TTS có cảm xúc & ngữ điệu tự nhiên như người thật.
    Nếu voice chỉ định rõ (vd: edge:vi-VN-HoaiMyNeural / edge:vi-VN-NamMinhNeural) thì dùng đúng giọng đó;
    nếu là '' hoặc 'edge:auto' thì tự phân vai Nam/Nữ kèm biến tấu nhẹ pitch/rate."""
    sys.path.insert(0, os.path.join(GOC, 'engine'))
    import giong_tu_nhien as GTN
    rx, mp = phat_am()
    forced_voice = ''
    if voice and voice.startswith('edge:'):
        v = voice[5:].strip()
        if v and v.lower() != 'auto':
            forced_voice = v
    role_map = {}
    items = []
    meta = []
    for i, l in enumerate(loi):
        role = (l.get('ai') or l.get('giong') or 'ke').strip()
        if forced_voice:
            if role not in role_map:
                role_map[role] = (forced_voice, '+0Hz', '+0%')
        elif role not in role_map:
            gender_hint = 'nu' if l.get('nu') else ''
            role_map[role] = GTN.chon_giong_edge_theo_vai(role, gender_hint=gender_hint, role_index=len(role_map))
        v_id, pitch, rate = role_map[role]
        inline_emo = GTN.extract_bracket_emotion(l['loi'])
        chu = sach(l['loi'], rx, mp, keep_vina_tags=True)
        p = os.path.join(work, f'edge_{i:03d}.wav')
        emo = 'neutral' if lock_tone else (l.get('cam') or l.get('e') or inline_emo or GTN.infer_vietnamese_emotion(l['loi'], idx=i, total=len(loi)))
        items.append({
            'text': chu,
            'out_wav': p,
            'voice': v_id,
            'pitch': pitch,
            'rate': rate,
            'speed': speed,
            'emotion': emo,
            'idx': i,
            'total': len(loi),
        })
        meta.append((l['loi'], chu, v_id, role, emo, p))
    log(f'  tổng hợp song song {len(items)} câu bằng Edge Neural TTS ({acting_style})...')
    GTN.doc_edge_tts_batch(items, ff=FF, sr=SR, concurrency=8, acting_style=acting_style, lock_tone=lock_tone)
    ra = []
    kt = []
    for i, (raw_l, chu, v_id, role, emo, p) in enumerate(meta):
        t_rms = 0.170 if lock_tone else (0.155 if emo == 'whisper' else (0.180 if emo == 'dramatic' else 0.170))
        ra.append(doc_wav(p, target_rms=t_rms))
        kt.append({'cau': raw_l, 'nghe': chu, 'diem': 1.0, 'mat_tieng': False, 'chua_kiem': False})
        if (i + 1) % 5 == 0 or i + 1 == len(meta):
            log(f'  giọng tự nhiên {i + 1}/{len(meta)} {v_id} ({role}/{emo or "bt"}): {chu[:44]}')
    return ra, kt


def doc_giong(loi, work, engine='vieneu', speed=1.0, voice='', acting_style='storyteller_pro', custom_elevenlabs_id='', lock_tone=False):
    """Đọc mỗi câu bằng ElevenLabs v3 (`elevenlabs:...`), vina-tts (Rust, siêu nhanh 13× + 5 sắc thái gốc),
    VieNeu-TTS v3-Turbo Python (chuẩn VideoPaint Studio), hoặc Edge Neural TTS (`edge:...`)."""
    rx, mp = phat_am(); ra = []
    if not lock_tone and loi:
        _roles_norm = {(l.get('ai') or l.get('giong') or 'ke').strip().lower() for l in loi}
        _has_exp_drama = any((l.get('cam') or l.get('e') or '').strip().lower() in ('dramatic', 'whisper', 'shout') or ('[' in str(l.get('loi') or '')) for l in loi)
        if len(_roles_norm) <= 1 and not _has_exp_drama:
            lock_tone = True
    if os.environ.get('FAKE_TTS'):
        for l in loi:
            n = int(SR * max(.8, len(l['loi'].split()) / 4.4)); t = np.arange(n) / SR
            ra.append((np.sin(2 * np.pi * 170 * t) * .12 * np.abs(np.sin(t * 13))).astype(np.float32))
        return ra, []
    v_str = (voice or '').strip()
    use_el = v_str.startswith('elevenlabs:') or (not v_str and engine == 'elevenlabs')
    if use_el:
        try:
            return doc_giong_elevenlabs(loi, work, speed=speed, voice=v_str, acting_style=acting_style, custom_voice_id=custom_elevenlabs_id, lock_tone=lock_tone)
        except Exception as e:
            log('ElevenLabs chưa sẵn sàng/lỗi, tự chuyển sang Vina-TTS:', e)
            v_str = 'vina:auto'
            engine = 'vina'

    use_edge = v_str.startswith('edge:') or (not v_str and engine == 'edge')
    if use_edge:
        try:
            return doc_giong_edge(loi, work, speed=speed, voice=v_str, acting_style=acting_style, lock_tone=lock_tone)
        except Exception as e:
            log('Edge-TTS lỗi, tự chuyển sang VieNeu-TTS:', e)

    sys.path.insert(0, os.path.join(GOC, 'engine'))
    import giong_tu_nhien as GTN
    use_vina = v_str.startswith('vina:') or (engine == 'vina' and not v_str.startswith(('edge:', 'vieneu:')))
    if use_vina:
        try:
            v_inner = v_str[5:].strip() if v_str.startswith('vina:') else v_str
            forced_vina = ''
            ref_audio_v = ''
            south_auto_v = False
            if v_inner.startswith('clone:'):
                cand = os.path.join(GOC, 'engine', 'assets', 'giong', v_inner[6:].strip())
                if os.path.exists(cand):
                    ref_wav = os.path.join(work, 'clone_ref.wav')
                    ref_audit = GTN.select_golden_clone_window(cand, ref_wav, ff=FF)
                    ref_audio_v = ref_wav
                    log(
                        f"  [Vina-TTS] dùng giọng nhân bản: {os.path.basename(cand)} -> {ref_audit['duration_s']:.1f}s | "
                        f"F0={ref_audit['f0_hz']:.1f}Hz | spread={ref_audit['f0_spread_st']:.2f}st | "
                        f"SNR={ref_audit['snr_db']:.1f}dB ({ref_audit['verdict']} {ref_audit['score']}/100)"
                    )
                else:
                    log('  [Vina-TTS] không tìm thấy file giọng nhân bản:', v_inner[6:])
            elif v_inner == 'auto:nam_bo':
                south_auto_v = True
            elif v_inner == 'auto:nu':
                forced_vina = 'Ngọc Huyền'
            elif v_inner == 'auto:nam':
                forced_vina = 'Hải Đăng'
            elif v_inner and v_inner != 'auto':
                forced_vina = v_inner

            nu_role_map_v = {}
            nam_role_map_v = {}
            v_items = []
            v_clean = []
            v_labels = []
            for i, l in enumerate(loi):
                inline_emo = GTN.extract_bracket_emotion(l['loi'])
                chu = sach(l['loi'], rx, mp, keep_vina_tags=True)
                v_clean.append(chu)
                if ref_audio_v:
                    gv = None
                    gv_lbl = 'clone'
                elif forced_vina:
                    gv = forced_vina
                    gv_lbl = forced_vina
                elif south_auto_v:
                    role_k = (l.get('ai') or '').strip().lower() or f'r_{i}'
                    if l.get('nu'):
                        if role_k not in nu_role_map_v:
                            nu_role_map_v[role_k] = GIONG_NAM_BO_NU[len(nu_role_map_v) % len(GIONG_NAM_BO_NU)]
                        gv = nu_role_map_v[role_k]
                    else:
                        if role_k not in nam_role_map_v:
                            nam_role_map_v[role_k] = GIONG_NAM_BO_NAM[len(nam_role_map_v) % len(GIONG_NAM_BO_NAM)]
                        gv = nam_role_map_v[role_k]
                    gv_lbl = gv
                else:
                    gb = giong_bac(l.get('giong') or 'Xuân Vĩnh')
                    if l.get('nu') and gb not in GIONG_NU_BAC:
                        role_k = (l.get('ai') or '').strip().lower() or f'nu_{i}'
                        if role_k not in nu_role_map_v:
                            nu_role_map_v[role_k] = GIONG_NU_BAC[len(nu_role_map_v) % len(GIONG_NU_BAC)]
                        gb = nu_role_map_v[role_k]
                    gv = gb
                    gv_lbl = gb
                p = os.path.join(work, f'vina_{i:03d}.wav')
                emo = 'neutral' if lock_tone else (l.get('cam') or l.get('e') or inline_emo or GTN.infer_vietnamese_emotion(l['loi'], idx=i, total=len(loi)))
                v_items.append({
                    'text': chu,
                    'out_wav': p,
                    'voice': gv,
                    'ref_audio': ref_audio_v or None,
                    'emotion': emo,
                    'speed': float(speed or 1.0),
                })
                v_labels.append(gv_lbl)
            log(f'  tổng hợp {len(v_items)} câu bằng Vina-TTS (Rust 13× · {acting_style}{" · khóa tông" if lock_tone else ""})...')
            meta_v = GTN.doc_vina_batch(v_items, ff=FF, sr=SR, phat_am_map=mp, acting_style=acting_style, lock_tone=lock_tone)
            ra_v, kt_v = [], []
            for i, (it, mi) in enumerate(zip(v_items, meta_v)):
                emo_i = 'neutral' if lock_tone else it.get('emotion', '')
                t_rms = 0.170 if lock_tone else (0.155 if emo_i == 'whisper' else (0.180 if emo_i == 'dramatic' else 0.170))
                ra_v.append(doc_wav(it['out_wav'], target_rms=t_rms))
                kt_v.append({
                    'cau': loi[i]['loi'],
                    'nghe': GTN.strip_vina_tags(v_clean[i]),
                    'diem': 1.0 if mi['ok'] else 0,
                    'mat_tieng': not mi['ok'],
                    'chua_kiem': False,
                })
                if (i + 1) % 10 == 0 or i + 1 == len(v_items):
                    log(f'  [Vina] {i + 1}/{len(v_items)} {v_labels[i]} (mood={mi["mood"]} ×{mi["tempo"]}): {GTN.strip_vina_tags(v_clean[i])[:44]}')
            return ra_v, kt_v
        except Exception as e:
            log('Vina-TTS chưa sẵn sàng/lỗi, tự chuyển sang VieNeu-TTS Python:', e)
            if v_str.startswith('vina:'):
                v_str = v_str[5:].strip()

    forced_vieneu = ''
    ref_audio = ''
    south_auto = False
    if v_str.startswith('clone:'):
        cand = os.path.join(GOC, 'engine', 'assets', 'giong', v_str[6:].strip())
        if os.path.exists(cand):
            ref_wav = os.path.join(work, 'clone_ref.wav')
            ref_audit = GTN.select_golden_clone_window(cand, ref_wav, ff=FF)
            ref_audio = ref_wav
            log(
                f"  dùng giọng nhân bản: {os.path.basename(cand)} -> {ref_audit['duration_s']:.1f}s | "
                f"F0={ref_audit['f0_hz']:.1f}Hz | spread={ref_audit['f0_spread_st']:.2f}st | "
                f"SNR={ref_audit['snr_db']:.1f}dB ({ref_audit['verdict']} {ref_audit['score']}/100)"
            )
        else:
            log('  không tìm thấy file giọng nhân bản, rơi về giọng mặc định:', v_str[6:])
    elif v_str.startswith('vieneu:'):
        nm = v_str[7:].strip()
        if nm == 'auto:nam_bo':
            south_auto = True
        elif nm == 'auto:nu':
            forced_vieneu = 'Ngọc Huyền'
        elif nm == 'auto:nam':
            forced_vieneu = 'Hải Đăng'
        elif nm and nm.lower() != 'auto':
            forced_vieneu = nm
    elif v_str == 'auto:nam_bo':
        south_auto = True
    elif v_str == 'auto:nu':
        forced_vieneu = 'Ngọc Huyền'
    elif v_str == 'auto:nam':
        forced_vieneu = 'Hải Đăng'
    elif v_str and v_str != 'auto' and not v_str.startswith('edge:'):
        forced_vieneu = v_str

    nu_role_map = {}
    nam_role_map = {}
    items = []
    texts_clean = []
    giong_cua = []
    for i, l in enumerate(loi):
        inline_emo = GTN.extract_bracket_emotion(l['loi'])
        chu = sach(l['loi'], rx, mp)
        texts_clean.append(chu)
        if ref_audio:
            g = None
            g_lbl = 'clone'
        elif forced_vieneu:
            g = forced_vieneu
            g_lbl = forced_vieneu
        elif south_auto:
            role_k = (l.get('ai') or '').strip().lower() or f'r_{i}'
            if l.get('nu'):
                if role_k not in nu_role_map:
                    nu_role_map[role_k] = GIONG_NAM_BO_NU[len(nu_role_map) % len(GIONG_NAM_BO_NU)]
                g = nu_role_map[role_k]
            else:
                if role_k not in nam_role_map:
                    nam_role_map[role_k] = GIONG_NAM_BO_NAM[len(nam_role_map) % len(GIONG_NAM_BO_NAM)]
                g = nam_role_map[role_k]
            g_lbl = g
        else:
            gb = giong_bac(l.get('giong') or 'Xuân Vĩnh')
            # Bảo vệ giới tính: nếu dòng đánh dấu nữ mà giọng đang là nam thì đổi sang giọng nữ Bắc ổn định
            if l.get('nu') and gb not in GIONG_NU_BAC:
                role_k = (l.get('ai') or '').strip().lower() or f'nu_{i}'
                if role_k not in nu_role_map:
                    nu_role_map[role_k] = GIONG_NU_BAC[len(nu_role_map) % len(GIONG_NU_BAC)]
                gb = nu_role_map[role_k]
            g = gb
            g_lbl = gb
        p = os.path.join(work, f'vn_{i:03d}.wav')
        emo = 'neutral' if lock_tone else (l.get('cam') or l.get('e') or inline_emo or '')
        items.append({
            'text': chu,
            'out_wav': p,
            'voice': g,
            'ref_audio': ref_audio or None,
            'emotion': emo,
            'speed': float(speed or 1.0),
        })
        giong_cua.append(g_lbl)

    log(f'  tổng hợp {len(items)} câu bằng VieNeu v3-Turbo ({acting_style}{" · khóa tông" if lock_tone else ""})...')
    meta_res = GTN.doc_vieneu_batch(items, ff=FF, sr=SR, acting_style=acting_style, lock_tone=lock_tone)
    cam = []
    kt = []
    for i, (it, m_info) in enumerate(zip(items, meta_res)):
        if not m_info['ok']:
            cam.append(loi[i]['loi'])
        if (i + 1) % 10 == 0 or i + 1 == len(items):
            log(f'  giọng {i + 1}/{len(items)} {giong_cua[i]} ({m_info["raw_sps"]}→x{m_info["tempo"]}): {texts_clean[i][:44]}')
        emo_i = 'neutral' if lock_tone else items[i].get('emotion', '')
        t_rms = 0.170 if lock_tone else (0.155 if emo_i == 'whisper' else (0.180 if emo_i == 'dramatic' else 0.170))
        ra.append(doc_wav(it['out_wav'], target_rms=t_rms))
        kt.append({
            'cau': loi[i]['loi'],
            'nghe': texts_clean[i] if m_info['ok'] else '',
            'diem': 0 if not m_info['ok'] else 1.0,
            'mat_tieng': not m_info['ok'],
            'chua_kiem': False,
        })
    if os.environ.get('KIEM_GIONG') == '1':
        try:
            from faster_whisper import WhisperModel
            wm = WhisperModel(os.environ.get('WHISPER', 'small'), device='cpu', compute_type='int8')
            for i, it in enumerate(items):
                if not meta_res[i]['ok']:
                    continue
                a = resample_poly(ra[i], 160, 441).astype(np.float32)
                segs, _ = wm.transcribe(np.concatenate([np.zeros(4800, np.float32), a, np.zeros(4800, np.float32)]), language='vi', beam_size=3)
                nghe = ' '.join(q.text for q in segs).strip()
                d = difflib.SequenceMatcher(None, so_chu(tron(texts_clean[i])), so_chu(tron(nghe))).ratio()
                kt[i]['nghe'] = nghe
                kt[i]['diem'] = round(d, 2)
                log(f'  nghe lại {i + 1}: {d:.2f} | {nghe}')
        except Exception as e:
            log('Không có Whisper, bỏ qua kiểm tra:', e)
    return ra, kt

def co_tieng(p):
    r, x = wavfile.read(p); return len(x) > r * .15 and float(np.abs(x.astype(np.float64)).max()) > (90 if x.dtype == np.int16 else .003)

def nhip_cau(x):
    """Các đoạn có tiếng trong câu [[đầu, cuối], …] (giây), để phụ đề từng chữ chạy đúng lúc giọng nói và ngừng khi giọng ngừng."""
    h = SR // 50; k = len(x) // h
    if k < 5: return []
    e = np.sqrt((x[:k * h].reshape(k, h) ** 2).mean(1)); e = np.convolve(e, np.ones(3) / 3, 'same')
    if e.max() < 1e-3: return []
    q = np.nonzero(e > max(.012, .09 * e.max()))[0]; ra = []
    for i in q:
        if ra and (i - ra[-1][1]) * .02 < .14: ra[-1][1] = int(i)
        else: ra.append([int(i), int(i)])
    return [[round(a * .02, 2), round((b + 1) * .02, 2)] for a, b in ra if b - a >= 2]

def doc_wav(p, target_rms=0.17):
    r, x = wavfile.read(p); x = x.astype(np.float32) / (32768 if x.dtype == np.int16 else 2147483648 if x.dtype == np.int32 else 1)
    if x.ndim > 1: x = x.mean(1)
    if r != SR:
        from math import gcd
        k = gcd(r, SR); x = resample_poly(x, SR // k, r // k)
    if len(x) < 2000 or np.abs(x).max() < 1e-4: return np.zeros(max(len(x), SR), np.float32)
    e = np.convolve(np.abs(x), np.ones(441) / 441, 'same'); w = np.nonzero(e > max(.002, .012 * e.max()))[0]
    if len(w) == 0: return np.zeros(max(len(x), SR), np.float32)
    x = x[max(0, w[0] - 700): w[-1] + 1100].copy(); n = min(350, len(x) // 4); x[:n] *= np.linspace(0, 1, n); n = min(450, len(x) // 3); x[-n:] *= np.linspace(1, 0, n)
    act = np.abs(x) > .03 * np.abs(x).max()
    if np.any(act): x = x / (np.sqrt((x[act] ** 2).mean()) + 1e-9) * float(target_rms)
    pk = float(np.abs(x).max())
    if pk > .90: x = x * (.90 / pk)
    return x.astype(np.float32)

# ---------------- tiếng động ----------------
rg = np.random.default_rng(7)
def loc(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def on(d, lo, hi): x = loc(rg.normal(size=int(d * SR)), lo, hi); return x / (np.abs(x).max() + 1e-9)
def hinh(x, p=1): return x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** p
def t_(d): return np.arange(int(d * SR)) / SR
def not_(f, d, tau=4): t = t_(d); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-6 * t)) * np.exp(-tau * t) * np.minimum(1, t / .004)
def ghep(*q):
    n = max(int(a * SR) + len(x) for a, x, v in q); y = np.zeros(n)
    for a, x, v in q: i = int(a * SR); y[i:i + len(x)] += x * v
    return y
def tieng(ten):
    t = t_(.35)
    def _pad_add(a, b, va=1.0, vb=1.0):
        n = max(len(a), len(b)); y = np.zeros(n, dtype=np.float32)
        y[:len(a)] += a.astype(np.float32) * va; y[:len(b)] += b.astype(np.float32) * vb
        return y
    return {
        'vut': lambda: SFX.synth('cinema_whoosh', SR) * .52,
        'vut_nhe': lambda: SFX.synth('whip_snap', SR) * .40,
        'bup': lambda: SFX.synth('ui_glass_tick', SR) * .48,
        'shutter': lambda: SFX.synth('shutter_click_whoosh', SR) * .46,
        'paper_flip': lambda: SFX.synth('paper_crisp_flip', SR) * .48,
        'film_burn': lambda: SFX.synth('film_burn_warm', SR) * .46,
        'stamp': lambda: SFX.synth('press_stamp', SR) * .62,
        'card_settle': lambda: SFX.synth('card_settle', SR) * .44,
        'marker': lambda: SFX.synth('marker_swipe', SR) * .44,
        'vo': lambda: ghep((0, hinh(on(.09, 1500, 9000), .4), .5), (0, np.sin(2 * np.pi * 120 * t) * np.exp(-26 * t), .4), *[(.02 + .045 * k, np.sin(2 * np.pi * (2300 + (k * 937) % 2900) * t_(.3)) * np.exp(-(17 + k) * t_(.3)), .13 - .009 * k) for k in range(9)]),
        'chuongxe': lambda: ghep(*[(k, sum(np.sin(2 * np.pi * f * t_(.7)) * a for f, a in ((2093, .6), (4210, .22))) * np.exp(-6 * t_(.7)), .16) for k in (0, .13, .4, .53)]),
        'buoc': lambda: hinh(on(.07, 120, 800)) * .3, 'chuong': lambda: ghep(*[(k * .42, hinh(np.sign(np.sin(2 * np.pi * 148 * t_(.3))) * .5 + np.sin(2 * np.pi * 296 * t_(.3)) * .4, .4), .13) for k in range(2)]),
        'may_in': lambda: hinh(on(.34, 500, 5000) * (.35 + .65 * (np.sin(2 * np.pi * 38 * t_(.34)) > 0)), .35) * .16,
        'but': lambda: SFX.synth('marker_swipe', SR) * .44,
        'tien': lambda: ghep(*[(k * .13, hinh(on(.1, 2500, 9000)), .16) for k in range(4)]),
        'giay': lambda: SFX.synth('paper_crisp_flip', SR) * .48,
        'tu': lambda: ghep((0, hinh(np.sin(2 * np.pi * (210 * t_(.6) + 60 * np.sin(5 * t_(.6)))) * .3 + on(.6, 200, 900) * .6), .18), (.55, np.sin(2 * np.pi * 95 * t) * np.exp(-16 * t), .4)),
        'tram': lambda: SFX.synth('curtain_swell', SR) * .60,
        'tach': lambda: SFX.synth('card_settle', SR) * .48,
        'ting': lambda: SFX.synth('kpi_chime_soft', SR) * .45,
        'dau': lambda: SFX.synth('deep_doc_boom', SR) * .66,
        'boong': lambda: np.sin(2 * np.pi * (300 * t + 500 * t * t)) * np.exp(-9 * t) * .4,
        'chot': lambda: _pad_add(SFX.synth('deep_doc_boom', SR), SFX.synth('kpi_chime_soft', SR), .58, .34),
        'nuoc': lambda: hinh(on(2.6, 900, 6000), .5) * .13, 'may': lambda: ghep(*[(k * .5, not_(95, .2, 20) + on(.2, 300, 2000) * np.exp(-30 * t_(.2)) * .5, .2) for k in range(5)]), 'vali': lambda: hinh(on(1.1, 150, 1200), .6) * .14,
        'bua_toa': lambda: ghep(*[(k * .24, hinh(on(.06, 220, 1800), .4) * .55, .9) for k in (0, 1)], *[(k * .24, np.sin(2 * np.pi * (145 - 60 * t_(.12)) * t_(.12)) * np.exp(-24 * t_(.12)) * .6, .9) for k in (0, 1)]),
        'vo_tay': lambda: ghep(*[(k * .035, hinh(on(.08, 700, 4800), 1.5), .09 * np.sin(np.pi * k / 48)) for k in range(48)]),
        'tin_tuc': lambda: ghep((0, not_(880, .35, 6), .22), (.14, not_(1175, .35, 6), .22), (.28, not_(1568, .7, 4), .24)),
        'cang_thang': lambda: hinh(np.sin(2 * np.pi * (55 * t_(1.8) + 28 * t_(1.8) ** 2)) * .38 + on(1.8, 120, 900) * .16, 1.8),
    }.get(ten, lambda: np.zeros(10))()
def nen_tieng(loai, d):
    """Tiếng nền của từng nơi: chim, dế, mưa, xưởng máy, phố..."""
    d = max(0.2, float(d))
    n = int(d * SR); t = np.arange(n) / SR; y = on(d, 60, 500) * .05
    if loai == 'que':
        for _ in range(int(d * 1.1)):
            a = int(rg.uniform(0, max(.1, d - .5)) * SR); f = rg.uniform(2300, 3900); k = rg.integers(2, 5)
            for q in range(k): z = t_(.07); s = np.sin(2 * np.pi * (f * z + rg.uniform(2000, 6000) * z * z)) * np.sin(np.pi * z / .07); i = a + int(q * .11 * SR); e = min(n, i + len(s)); y[i:e] += s[:max(0, e - i)] * .035
        y += on(d, 1500, 6000) * .008
    elif loai == 'dem': y += np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 15 * t) > 0) * (np.sin(2 * np.pi * .7 * t) > -.3) * .011 + np.sin(2 * np.pi * 3700 * t) * (np.sin(2 * np.pi * 11 * t + 1) > 0) * (np.sin(2 * np.pi * .45 * t + 2) > 0) * .008
    elif loai == 'mua': y += on(d, 900, 9000) * .13 + on(d, 200, 900) * .06
    elif loai == 'xuong': y += np.sin(2 * np.pi * 100 * t) * .022 + on(d, 80, 300) * .06 + np.where((t % 1.4) < .12, on(d, 400, 2500) * .07, 0)
    elif loai == 'pho': y += on(d, 80, 700) * (.07 + .04 * np.sin(2 * np.pi * .13 * t)) + on(d, 400, 2200) * .02
    elif loai == 'san_bay':
        y += on(d, 150, 1400) * .05
        for q, f in enumerate([784, 659, 523]):
            s = not_(f, 1.4, 2.4) * .045; i = int((.35 + q * .38) * SR); e = min(n, i + len(s))
            if i < n: y[i:e] += s[:e - i]
    elif loai == 'may_bay': y += on(d, 70, 420) * .16 + on(d, 600, 2500) * .02
    elif loai == 'bep': y += on(d, 1500, 7000) * .035 + on(d, 100, 600) * .04
    elif loai == 'hoi_truong': y += on(d, 180, 950) * (.045 + .02 * np.sin(2 * np.pi * .2 * t)) + on(d, 900, 2600) * .01
    elif loai == 'cafe':
        y += on(d, 200, 1100) * (.04 + .018 * np.sin(2 * np.pi * .17 * t))
        for _ in range(int(d * .5)):
            i = int(rg.uniform(0, max(.1, d - .3)) * SR); s = not_(rg.uniform(2400, 3800), .22, 16) * .03; e = min(n, i + len(s)); y[i:e] += s[:max(0, e - i)]
    k = min(int(.3 * SR), n // 3); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k); return y

def tron_tieng(tl, giong, nhac, vol, work):
    N = int(tl['T'] * SR); vo = np.zeros(N + SR * 8); fx = np.zeros(N + SR * 8); am = np.zeros(N + SR * 8)
    for q, x in zip(tl['noi'], giong):
        i = int(q['t'] * SR); vo[i:i + len(x)] += x
    for a in tl['am']:
        x = tieng(a['ten']); i = max(0, int(a['t'] * SR)); m = min(len(x), len(fx) - i); fx[i:i + m] += x[:m] * a['to']
    for c in tl['canh']:
        a, b = c['t0'], min(c['t1'], tl['T']); x = nen_tieng(c['amb'], b - a + .25); i = int(a * SR); am[i:i + len(x)] += x[:len(am) - i]
    v = np.convolve((np.abs(vo) > .01)[::441].astype(float), np.ones(45) / 45, 'same'); T = np.arange(len(vo)) / SR; noi = np.clip(np.interp(T, np.arange(len(v)) * .01, v) * 1.6, 0, 1)
    mu = np.zeros_like(vo); f = next((os.path.join(GOC, 'engine', 'assets', 'nhac', nhac + e) for e in ('.m4a', '.mp3', '.wav') if os.path.exists(os.path.join(GOC, 'engine', 'assets', 'nhac', nhac + e))), None)
    if f and nhac != 'tat':
        raw = subprocess.run([FF, '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout; m = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
        m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * .17 * 10 ** ((-13.5 + (vol - 50) * .24) / 20); mu = np.tile(m, len(mu) // len(m) + 1)[:len(mu)] * (1 - .62 * noi)
        k = SR; mu[:k] *= np.linspace(0, 1, k)
    for s in tl['shots']:                                        # màn chữ và chỗ "lặng": nhạc lùi xuống
        if s['co'] == 'chu': mu *= 1 - .75 * np.clip((T - s['t0'] + .2) / .4, 0, 1) * np.clip((s['t1'] - T) / .6, 0, 1)
    y = (vo * 1.05 + fx * .78 * (1 - .28 * noi) + am * (1 - .42 * noi) + mu)[:N]; k = min(int(1.1 * SR), len(y) // 3); y[-k:] *= np.linspace(1, 0, k)
    y = IO.sanitize_pcm(y, sr=SR, peak_ceiling=0.92, fade_ms=6.0)
    p = os.path.join(work, 'tieng.wav')
    wavfile.write(p, SR, (np.clip(y, -0.98, 0.98) * 32767).astype(np.int16)); h = SR // 60; e = np.sqrt(np.add.reduceat(vo[:N] ** 2, np.arange(0, N, h)) / h)
    return p, [round(float(z), 2) for z in np.clip(e / .22, 0, 1.1)]

# ---------------- dựng hình ----------------
def mo_trang(p):
    args = ['--allow-file-access-from-files', '--force-color-profile=srgb']
    try: b = p.chromium.launch(args=args)
    except Exception: b = p.chromium.launch(args=args, channel='chrome')
    pg = b.new_page(); loi = []; pg.on('pageerror', lambda e: loi.append(str(e))); pg.goto(Path(HERE, 'dung.html').resolve().as_uri())
    pg.evaluate("Promise.all([500,600,700,800].map(w=>Promise.all([document.fonts.load(w+' 40px \"KC Chu\"','Ắ'),document.fonts.load(w+' 40px \"KC Than\"','Ắ')])).concat([document.fonts.load('40px \"KC Tay\"','Ắ')]))"); return b, pg, loi

def phan(work, ten_f, ng, a, b):
    """Một tiến trình con dựng một khúc hình cho Kể chuyện 2D (tăng tốc đa nhân)."""
    from playwright.sync_api import sync_playwright
    d = json.load(open(os.path.join(work, 'du_lieu.json'), encoding='utf-8'))
    ra = os.path.join(work, f'{ten_f}_{a:06d}.mp4')
    with sync_playwright() as p:
        br, pg, loi_js = mo_trang(p)
        try:
            pg.evaluate('d=>KC.themNen(d)', json.load(open(os.path.join(HERE, 'nen', '_them.json'), encoding='utf-8')))
        except FileNotFoundError:
            pass
        pg.evaluate('o=>KC.dat(o)', {k: d[k] for k in ('kenh', 'ghichu', 'che', 'look', 'transition', 'sub_style', 'studio_fx') if d.get(k) is not None})
        pg.evaluate(
            "async ([s,dai,nh,e,n])=>{window.kb=KC.parse(s);window.tl=KC.build(window.kb,dai,nh);window.ENV=e;const c=document.getElementById('c');c.width=n?1920:1080;c.height=n?1080:1920;window.G=c.getContext('2d',{alpha:false});const sc=document.createElement('canvas');sc.width=n?1280:720;sc.height=n?720:1280;const sg=sc.getContext('2d',{alpha:false});await KC.load([window.tl]);window.KH=(t,g)=>{KC.draw(G,tl,t,x=>ENV[Math.floor(x*60)]||0,g);sg.drawImage(c,0,0,sc.width,sc.height);return sc.toDataURL('image/jpeg',.86)}}",
            [d['script'], d['dai'], d['nhip'], d['env'], ng],
        )
        tw, th = (1920, 1080) if ng else (1080, 1920)
        wm_info = (d.get('wm_by_ng') or {}).get(str(ng))
        extra_in, filter_args = IO.ffmpeg_wm_filter(wm_info, pre_vf=f'scale={tw}:{th}:flags=bilinear', video_idx=0, wm_idx=1)
        f = subprocess.Popen(
            [FF, '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-',
             *extra_in, *filter_args, '-colorspace', 'bt709',
             '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-crf', '21',
             '-preset', 'ultrafast', '-threads', '2', ra + '.t.mp4'],
            stdin=subprocess.PIPE,
        )
        for i in range(a, b, 30):
            for u in pg.evaluate('([x,y,g])=>{const r=[];for(let i=x;i<y;i++)r.push(KH(i/%d,g));return r}' % FPS, [i, min(b, i + 30), ng]):
                f.stdin.write(base64.b64decode(u.split(',')[1]))
        f.stdin.close()
        assert f.wait() == 0 and not loi_js, loi_js
        br.close()
    os.replace(ra + '.t.mp4', ra)


def dung(job, out):
    from playwright.sync_api import sync_playwright
    job = IO.normalize_job(job, 'ke_chuyen')
    t0 = time.time(); os.makedirs(out, exist_ok=True); work = os.path.join(out, '_tam'); os.makedirs(work, exist_ok=True)
    show_brand = job.get('show_brand', True) is not False
    kenh_val = (job.get('kenh') if show_brand else '')
    ghichu_val = (job.get('ghichu') if show_brand else '')
    with sync_playwright() as p:
        b, pg, loi_js = mo_trang(p)
        try: pg.evaluate('d=>KC.themNen(d)', json.load(open(os.path.join(HERE, 'nen', '_them.json'), encoding='utf-8')))   # nơi anh tự thêm trên trang web
        except FileNotFoundError: pass
        studio_opts = {
            'look': str(job.get('look') or 'studio_paint'),
            'transition': str(job.get('transition') or 'auto'),
            'sub_style': str(job.get('sub_style') or 'cinema_pill'),
            'studio_fx': job.get('studio_fx', True) is not False,
        }
        pg.evaluate('o=>KC.dat(o)', {'kenh': kenh_val or '', 'ghichu': ghichu_val or '', **({'che': job['che']} if job.get('che') is not None else {}), **studio_opts})
        kb = pg.evaluate('s=>{window.kb=KC.parse(s);return {ten:kb.ten,nhac:kb.nhac,bao:kb.bao,loi:KC.loiCua(kb)}}', job['script'])
        if not kb['loi']: raise RuntimeError('Kịch bản chưa có câu nào để đọc. Hãy xem lại kịch bản mẫu.')
        log(f"Phim: {kb['ten']} – {len(kb['loi'])} câu | Hiện kênh: {show_brand}")
        acting_style = str(job.get('voice_style') or 'storyteller_pro').strip()
        custom_el = str(job.get('elevenlabs_voice_id') or '').strip()
        giong, kt = doc_giong(
            kb['loi'], work,
            engine=job.get('voice_engine', 'vieneu'),
            speed=float(job.get('toc_do') or 1.08),
            voice=job.get('voice', ''),
            acting_style=acting_style,
            custom_elevenlabs_id=custom_el,
        )
        log(f'Giọng xong sau {time.time() - t0:.0f}s')
        dai = [round(len(x) / SR, 3) for x in giong]
        nhip = [nhip_cau(x) for x in giong]
        tl = pg.evaluate("([d,nh])=>{window.tl=KC.build(kb,d,nh);return {T:tl.T,phan:tl.phan||[],noi:tl.noi,am:tl.am,canh:tl.canh.map(c=>({t0:c.t0,t1:c.t1,amb:c.amb})),shots:tl.shots.map(s=>({t0:s.t0,t1:s.t1,co:s.co}))}}", [dai, nhip])
        nhac = job.get('nhac') or kb['nhac']; tieng_f, env = tron_tieng(tl, giong, nhac, float(job.get('nhac_vol', 50)), work)
        n = int(tl['T'] * FPS); co_ngang = pg.evaluate("tl.kb.kieu!=='tranh'"); khung = job.get('khung') or 'ca_hai'
        if khung == 'ngang' and co_ngang: ban = [('video.mp4', 1)]                     # YouTube: chỉ dựng khung ngang
        elif khung == 'doc' or not co_ngang: ban = [('video.mp4', 0)]                  # TikTok: chỉ dựng khung dọc
        else: ban = [('video.mp4', 0), ('video_ngang.mp4', 1)]                         # cả hai: chung giọng, chung nhịp
        khung = 'ngang' if ban == [('video.mp4', 1)] else 'doc' if len(ban) == 1 else 'ca_hai'
        pg.evaluate("async e=>{window.ENV=e;window.G=document.getElementById('c').getContext('2d',{alpha:false});const sc=document.createElement('canvas');window._SC=sc;window._SG=sc.getContext('2d',{alpha:false});await KC.load([tl]);window.KH=(t,n)=>{const c=document.getElementById('c');KC.draw(G,tl,t,x=>ENV[Math.floor(x*60)]||0,n);sc.width=n?1280:720;sc.height=n?720:1280;_SG.drawImage(c,0,0,sc.width,sc.height);return sc.toDataURL('image/jpeg',.86)}}", env)
        is_wide_bia = (khung == 'ngang')
        bw_bia, bh_bia = (1920, 1080) if is_wide_bia else (1080, 1920)
        bia_out = os.path.join(out, 'bia.jpg')
        try:
            import thumbnail_pro as TH
            c0_t1 = float(tl['canh'][0]['t1']) if tl.get('canh') else tl['T'] * 0.3
            t_hero = min(float(tl['T']) * 0.22, max(1.5, c0_t1 * 0.55))
            raw_hero_uri = pg.evaluate(
                "([t,n])=>{const c=document.getElementById('c');c.width=n?1920:1080;c.height=n?1080:1920;KC.draw(c.getContext('2d',{alpha:false}),tl,t,x=>ENV[Math.floor(x*60)]||0,n);return c.toDataURL('image/png')}",
                [t_hero, 1 if is_wide_bia else 0],
            )
            tmp_hero = os.path.join(work, 'bia_hero.png')
            open(tmp_hero, 'wb').write(base64.b64decode(raw_hero_uri.split(',', 1)[1]))
            TH.generate_pro_thumbnail(
                tmp_hero, bia_out,
                engine='ke_chuyen',
                title=kb.get('ten') or 'Câu chuyện đáng xem',
                script=job.get('script', ''),
                width=bw_bia, height=bh_bia,
                show_brand=show_brand,
                brand_label=kenh_val or '',
                watermark=job.get('watermark'),
            )
        except Exception as _bia_err:
            log('Fallback bìa kể chuyện:', _bia_err)
            bia = pg.evaluate("o=>{const c=document.getElementById('c');c.width=o.ngang?1920:1080;c.height=o.ngang?1080:1920;KC.bia(c.getContext('2d'),tl,o);return c.toDataURL('image/jpeg',.92)}", {**(job.get('bia') or {}), 'ngang': 1 if is_wide_bia else 0})
            open(bia_out, 'wb').write(base64.b64decode(bia.split(',')[1]))
        wm_by_ng = {
            str(ng): IO.prepare_watermark_overlay(
                job.get('watermark'),
                1920 if ng else 1080,
                1080 if ng else 1920,
                os.path.join(work, f'wm_{ng}.png'),
            )
            for _, ng in ban
        }
        if n <= 120:
            for ten_f, ng in ban:
                pg.evaluate("n=>{const c=document.getElementById('c');c.width=n?1920:1080;c.height=n?1080:1920}", ng)
                tw, th = (1920, 1080) if ng else (1080, 1920)
                extra_in, filter_args = IO.ffmpeg_wm_filter(wm_by_ng.get(str(ng)), pre_vf=f'scale={tw}:{th}:flags=bilinear', video_idx=0, wm_idx=1)
                f = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', *extra_in, *filter_args, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-crf', '21', '-preset', 'ultrafast', os.path.join(work, ten_f)], stdin=subprocess.PIPE)
                for i in range(0, n, 30):
                    for u in pg.evaluate('([a,n,g])=>{const r=[];for(let i=a;i<n;i++)r.push(KH(i/%d,g));return r}' % FPS, [i, min(n, i + 30), ng]): f.stdin.write(base64.b64decode(u.split(',')[1]))
                    if i % 600 == 0: log(f'  hình {"ngang" if ng else "dọc"} {i}/{n} ({time.time() - t0:.0f}s)')
                f.stdin.close(); assert f.wait() == 0, 'ffmpeg lỗi'
        b.close()
        if loi_js: raise RuntimeError('Lỗi vẽ: ' + loi_js[0])
    if n > 120:
        json.dump(
            {'script': job['script'], 'kenh': kenh_val or '', 'ghichu': ghichu_val or '', 'che': job.get('che'),
             'dai': dai, 'nhip': nhip, 'env': env, 'wm_by_ng': wm_by_ng, **studio_opts},
            open(os.path.join(work, 'du_lieu.json'), 'w', encoding='utf-8'), ensure_ascii=False,
        )
        may = max(2, os.cpu_count() or 2)
        khuc = max(100, -(-n // (may * 2)))
        viec = [(ten_f, ng, a, min(n, a + khuc)) for ten_f, ng in ban for a in range(0, n, khuc)]
        log(f'  dựng song song {len(viec)} khúc trên {may} tiến trình Chromium...')
        chay = []
        while viec or chay:
            while viec and len(chay) < may:
                ten_f, ng, a, bb = viec.pop(0)
                chay.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), '--phan', work, ten_f, str(ng), str(a), str(bb)]))
            time.sleep(0.6)
            for c in chay[:]:
                if c.poll() is not None:
                    chay.remove(c)
                    assert c.returncode == 0, 'Lỗi khi dựng hình song song'
                    log(f'  còn {len(viec) + len(chay)} khúc ({time.time() - t0:.0f}s)')
        for ten_f, _ in ban:
            ds = sorted(f for f in os.listdir(work) if f.startswith(ten_f + '_') and f.endswith('.mp4') and not f.endswith('.t.mp4'))
            list_f = os.path.join(work, ten_f + '.txt')
            open(list_f, 'w', encoding='utf-8').write(''.join(f"file '{f}'\n" for f in ds))
            subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list_f, '-c', 'copy', os.path.join(work, ten_f)], check=True)
    aac = os.path.join(work, 'tieng.m4a')
    IO.master_audio_to_m4a(tieng_f, aac, ff=FF, target_lufs=IO.BROADCAST_LUFS, true_peak=IO.BROADCAST_TP, lra=IO.BROADCAST_LRA, bitrate=IO.BROADCAST_AUDIO_BITRATE, channels=IO.BROADCAST_AUDIO_CHANNELS, sr=IO.BROADCAST_SR)
    for ten_f, is_wide in ban:
        _out_p = os.path.join(out, ten_f)
        IO.mux_broadcast_mp4(os.path.join(work, ten_f), aac, _out_p, ff=FF, audio_already_m4a=True)
        if (job.get('watermark') or {}).get('enabled') and not wm_by_ng.get(str(is_wide)):
            IO.apply_video_watermark(_out_p, job.get('watermark'), ff=FF, width=1920 if is_wide else 1080, height=1080 if is_wide else 1920)
    ten = re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', kb['ten'].lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('_')[:50] or 'video'
    _main_w, _main_h = (1920, 1080) if khung == 'ngang' else (1080, 1920)
    voice_qa = None
    try:
        import voice_director as VD
        _by_sc, _by_tx = {}, {}
        for _li, _pcm in zip(kb['loi'], giong):
            _sk = str(_li.get('ai') or _li.get('giong') or 'ke').strip().lower()
            _by_sc.setdefault(_sk, []).append(_pcm)
            _by_tx.setdefault(_sk, []).append(str(_li.get('loi') or ''))
        if _by_sc:
            voice_qa = VD.audit_program_consistency(_by_sc, _by_tx, sr=SR, style=acting_style)
            voice_qa['strict_lock'] = bool(job.get('strict_voice_lock', True) is not False)
            log(f"[Kể Chuyện QA] score={voice_qa['score']}/100 sim_min={voice_qa['min_similarity']:.3f} f0={voice_qa['f0_spread_st']:.2f}st rms={voice_qa['rms_spread_db']:.2f}dB")
    except Exception as _qa_err:
        log('[Kể Chuyện QA] bỏ qua:', _qa_err)
    info = IO.build_standard_info({'ok': True, 'loai': 'ke_chuyen', 'title': kb['ten'], 'seconds': round(tl['T'], 1), 'file': ten + '.mp4', 'file_ngang': ten + '_ngang_16x9.mp4' if len(ban) > 1 else '', 'khung': khung, 'chuong': tl.get('phan') or [], 'che': job.get('che') or 'duhoc', 'script': job['script'], 'canh_bao': kb['bao'], 'doc_chua_ro': [k for k in kt if k['diem'] < .8], 'cau_mat_tieng': [k['cau'] for k in kt if k.get('mat_tieng')], 'chua_kiem_giong': any(k.get('chua_kiem') for k in kt), 'phut_dung': round((time.time() - t0) / 60, 1), **({'voice_qa': voice_qa} if voice_qa else {})}, engine='ke_chuyen', job=job, out_mp4_path=os.path.join(out, ban[0][0]), expected_w=_main_w, expected_h=_main_h)
    json.dump(kt, open(os.path.join(out, 'kiem_tra_giong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return info

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--phan':
        phan(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
        sys.exit(0)
    job = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    try: info = dung(job, out)
    except Exception as e:
        import traceback; traceback.print_exc(); info = {'ok': False, 'loai': 'ke_chuyen', 'error': ('' if isinstance(e, RuntimeError) else 'Hệ thống kết xuất gặp sự cố: ') + str(e)[:400], 'job': job}
    json.dump(info, open(os.path.join(out, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False); log(json.dumps({k: v for k, v in info.items() if k != 'script'}, ensure_ascii=False)); sys.exit(0 if info['ok'] else 1)
