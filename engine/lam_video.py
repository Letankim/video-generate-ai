# -*- coding: utf-8 -*-
"""HD Vẽ Tay (VideoPaint Studio 3-Stage Engine) – dựng video vẽ tay chuyên nghiệp từ kịch bản.

Cách chạy:  python engine/lam_video.py job.json out/
job.json:   {"id": "...", "script": "<kịch bản>", "voice": "edge:vi-VN-HoaiMyNeural",
             "paper_style": "paper|whiteboard|kraft|notebook|chalkboard",
             "painter_mode": "vp3stage|classic"}

Phong cách: một tấm bảng lớn có vân giấy thật, máy quay lia theo lời đọc, phác chì XDoG →
màu nước trong suốt → hoàn thiện màu gouache, nét bút dạ quang nổi bật, phụ đề Karaoke.
"""
import json, math, os, re, subprocess, sys, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stroke
import kichban as KB
import sketch_components as SC
import vp_painter as VP
import studio_sfx as SFX
import io_standard as IO

A = os.path.join(HERE, 'assets') + '/'
W, H, FPS = 1080, 1920, 24
ACTIVE_THEME = dict(VP.get_theme('paper'))
PAPER = ACTIVE_THEME['bg']
INK = ACTIVE_THEME['ink']; RED = ACTIVE_THEME['red']; OR = ACTIVE_THEME['accent']; BLUE = ACTIVE_THEME['blue']
PAINTER_MODE = ['vp3stage']
TEMPLATE_ID = ['classic_whiteboard']
_SKETCH_HUD_CACHE = {}


def _sketch_pill_item(text, fs=56, bg=(250, 243, 200, 255), border=(30, 27, 24, 255), ink=(30, 27, 24, 255), max_w=920):
    """Tạo nhãn dán vàng kem bo tròn chuẩn Sketch Cards Explainer (VideoPaint Studio)."""
    txt_lay = hand_text(text, fs, ink, max_w - 64)
    th, tw = txt_lay.shape[:2]
    pad_x, pad_y = 32, 16
    w, h = tw + pad_x * 2 + 8, th + pad_y * 2 + 8
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Đổ bóng giấy nhẹ
    d.rounded_rectangle((6, 8, w - 2, h - 1), radius=22, fill=(30, 27, 24, 38))
    d.rounded_rectangle((2, 2, w - 6, h - 7), radius=22, fill=bg, outline=border, width=4)
    im.alpha_composite(Image.fromarray(txt_lay), (pad_x + 2, pad_y))
    return np.asarray(im).copy()


def _trim_words(text, max_chars, ellipsis=True):
    """Cắt chuỗi theo ranh giới từ tiếng Việt (tuyệt đối không cắt đứt giữa từ)."""
    s = re.sub(r'\s+', ' ', str(text or '')).strip()
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars + 1].rsplit(' ', 1)[0].strip(' ,;:-–—|')
    if not cut:
        cut = s[:max_chars].strip()
    return (cut + '…') if ellipsis else cut


def _wrap_balanced(text, font, max_w, max_lines=2):
    """Chia dòng cân bằng theo bề rộng pixel & ranh giới từ."""
    words = str(text or '').split()
    if not words:
        return ['']
    full = ' '.join(words)
    if font.getlength(full) <= max_w:
        return [full]
    if max_lines == 2 and len(words) >= 2:
        best = None
        best_score = float('inf')
        for i in range(1, len(words)):
            l1 = ' '.join(words[:i])
            l2 = ' '.join(words[i:])
            w1, w2 = font.getlength(l1), font.getlength(l2)
            over = max(0.0, max(w1, w2) - max_w)
            diff = abs(w1 - w2)
            score = over * 100.0 + diff
            if score < best_score:
                best_score = score
                best = [l1, l2]
        return best or [full]
    lines, cur = [], ''
    for wd in words:
        cand = (cur + ' ' + wd).strip()
        if cur and font.getlength(cand) > max_w:
            lines.append(cur)
            cur = wd
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def _fit_hud_title(text, max_w, max_h, color, max_size=82, min_size=40):
    """Vẽ tiêu đề HUD căn trái tự co & chia 1–2 dòng cân bằng — KHÔNG bao giờ cắt đứt chữ hay dấu."""
    clean = re.sub(r'\[[^\]\n]{1,48}\]', ' ', str(text or ''))
    clean = re.sub(r'\s+([,.;:!?…])', r'\1', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()
    clean = clean.replace('→', '»').replace('⇒', '»').replace('➜', '»').replace('✓', '•').replace('✔', '•')
    # Ưu tiên 1 dòng nếu còn đủ to & rõ (>= 56px)
    for sz in range(max_size, 55, -2):
        f = ImageFont.truetype(HANDF, sz)
        if f.getlength(clean) <= max_w:
            return hand_text(clean, sz, color, maxw=max_w, align='left')
    # Sau đó tự chia 2 dòng cân bằng (giảm cỡ dần tới khi vừa cả max_w lẫn max_h)
    chosen_sz, chosen_lines = min_size, _wrap_balanced(clean, ImageFont.truetype(HANDF, min_size), max_w, max_lines=2)
    for sz in range(min(max_size - 16, 62), min_size - 1, -2):
        f = ImageFont.truetype(HANDF, sz)
        ls = _wrap_balanced(clean, f, max_w, max_lines=2)
        lh = int(sz * 1.12)
        est_h = lh * len(ls) + int(sz * 0.42)
        if max(f.getlength(x) for x in ls) <= max_w and est_h <= max_h:
            chosen_sz, chosen_lines = sz, ls
            break
    # Nếu tiêu đề quá dài vẫn vượt 2 dòng ở min_size -> tự xuống tối đa 3 dòng nhỏ hơn gọn khung
    f = ImageFont.truetype(HANDF, chosen_sz)
    if max(f.getlength(x) for x in chosen_lines) > max_w:
        chosen_sz = max(32, min_size - 6)
        f = ImageFont.truetype(HANDF, chosen_sz)
        chosen_lines = _wrap_balanced(clean, f, max_w, max_lines=3)
    return _render_lines_rgba(chosen_lines, f, chosen_sz, color, align='left')


def _template_top_hud(step_idx, total_steps, heading_text, tpl_id):
    """Vẽ Top HUD theo template (`creative/sketch-cards-explainer`, `creative/editorial-mindmap`, `creative/dark-chalk-explainer`)."""
    key = (step_idx, total_steps, heading_text, tpl_id)
    if key in _SKETCH_HUD_CACHE:
        return _SKETCH_HUD_CACHE[key]
    title_y = 114
    if tpl_id == 'creative/dark-chalk-explainer':
        bg_rgb = (22, 30, 34)
        badge_bg, badge_bd, badge_fg = (42, 54, 58, 215), (250, 204, 21, 255), (250, 204, 21, 255)
        dot_act, dot_done, dot_idle, dot_bd = (250, 204, 21, 255), (226, 232, 240, 255), (34, 46, 52, 255), (241, 245, 249, 255)
        title_col, line_col = (248, 250, 252), (250, 204, 21, 255)
    elif tpl_id == 'creative/editorial-mindmap':
        bg_rgb = (232, 220, 196)
        badge_bg, badge_bd, badge_fg = (255, 248, 232, 235), (154, 52, 18, 255), (154, 52, 18, 255)
        dot_act, dot_done, dot_idle, dot_bd = (194, 65, 12, 255), (154, 52, 18, 255), (245, 235, 215, 255), (56, 40, 26, 255)
        title_col, line_col = (46, 30, 18), (194, 65, 12, 255)
    else:
        bg_rgb = (244, 240, 226)
        badge_bg, badge_bd, badge_fg = (250, 243, 200, 190), (201, 74, 56, 255), (201, 74, 56, 255)
        dot_act, dot_done, dot_idle, dot_bd = (232, 122, 46, 255), (201, 74, 56, 255), (244, 240, 226, 255), (30, 27, 24, 255)
        title_col, line_col = (30, 27, 24), (232, 122, 46, 255)

    ht = _fit_hud_title(heading_text, W - 112, 134, title_col, max_size=82, min_size=40) if heading_text else None
    uw = min(W - 112, (ht.shape[1] + 24) if ht is not None else 460)
    uy = min(258, title_y + (ht.shape[0] if ht is not None else 96) + 6)
    hud_h = max(296, uy + 46)
    solid_h = max(215, uy + 10)

    im = Image.new('RGBA', (W, hud_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for yy in range(hud_h):
        al = 248 if yy < solid_h else int(248 * (1.0 - (yy - solid_h) / float(max(1, hud_h - solid_h))))
        d.line([(0, yy), (W, yy)], fill=(*bg_rgb, max(0, al)))
    badge_txt = f'{"Ý CHÍNH" if tpl_id == "creative/editorial-mindmap" else "PHẦN" if tpl_id == "creative/dark-chalk-explainer" else "BƯỚC"} {step_idx + 1} / {max(1, total_steps)}'
    fb = F(28, 'Bold')
    btw = d.textlength(badge_txt, font=fb)
    px0, py0 = 56, 48
    d.rounded_rectangle((px0, py0, px0 + btw + 46, py0 + 54), radius=27, fill=badge_bg, outline=badge_bd, width=3)
    d.text((px0 + 23, py0 + 11), badge_txt, font=fb, fill=badge_fg)
    n_dots = min(max(1, total_steps), 8)
    dot_gap = 34
    start_x = W - 56 - (n_dots - 1) * dot_gap
    dot_y = py0 + 27
    for di in range(n_dots):
        cur_active = di <= min(step_idx, n_dots - 1)
        fill_c = dot_act if di == min(step_idx, n_dots - 1) else (dot_done if cur_active else dot_idle)
        d.ellipse((start_x + di * dot_gap - 11, dot_y - 11, start_x + di * dot_gap + 11, dot_y + 11),
                  fill=fill_c, outline=dot_bd, width=3)
    if ht is not None:
        im.alpha_composite(Image.fromarray(ht), (56, title_y))
    pts = [(54 + uw * (k_p / 27.0), uy + math.sin((k_p / 27.0) * math.pi) * 6 + math.sin((k_p / 27.0) * 11.0) * 1.8) for k_p in range(28)]
    d.line(pts, fill=line_col, width=7, joint='curve')
    arr = np.asarray(im).copy()
    _SKETCH_HUD_CACHE[key] = arr
    return arr


def _sketch_top_hud(step_idx, total_steps, heading_text, prog=1.0):
    return _template_top_hud(step_idx, total_steps, heading_text, TEMPLATE_ID[0])


def apply_theme(style='paper'):
    """Đồng bộ toàn bộ bảng màu, nền giấy, phụ đề & biểu tượng theo chất liệu giấy đã chọn."""
    global ACTIVE_THEME, PAPER, INK, RED, OR, BLUE, GREY
    ACTIVE_THEME = dict(VP.get_theme(style))
    PAPER = ACTIVE_THEME['bg']
    INK = ACTIVE_THEME['ink']
    RED = ACTIVE_THEME['red']
    OR = ACTIVE_THEME['accent']
    BLUE = ACTIVE_THEME['blue']
    GREY = ACTIVE_THEME['grey']
    _subcache.clear()
    _ICON_CACHE.clear()
CW, CH = 1080, 1060                       # một ô trên bảng (khít vùng nội dung)
GX, GY = 220, 200                         # khe giữa các ô (chỗ vẽ mũi tên)
COLS = 3
SAFE_TOP = 195                            # đáy dải thương hiệu gọn phía trên (64 khi ẩn thương hiệu)
SAFE_BOT = 1360                           # mép trên vùng phụ đề
SAFE_MARGIN_X = 32                        # lề an toàn hai bên màn hình
SCX, SCY = 540, (SAFE_TOP + SAFE_BOT) // 2  # tâm vùng nội dung an toàn trên màn hình
SUB_Y = 1440


def configure_viewport(show_brand=True):
    """Cập nhật vùng nhìn an toàn theo chế độ Hiện / Ẩn thông tin thương hiệu."""
    global SAFE_TOP, SAFE_BOT, SCX, SCY
    SAFE_TOP = 195 if show_brand else 64
    SAFE_BOT = 1360
    SCX = W // 2
    SCY = (SAFE_TOP + SAFE_BOT) // 2
PER_CHAPTER = 8                           # tối đa số ô nội dung trên một bảng
DEFAULT_PHONE = ''
GAP = 0.48                                # nghỉ tự nhiên giữa các ô (đủ nhịp thở kể chuyện)
OVERVIEW = 1.15                           # lùi máy xem toàn cảnh cuối chương (ngắn + có tiếng vút để không bị hẫng)
LEAD = 0.25
HANDF = A + 'PatrickHand-Regular.ttf'


def ffmpeg_exe():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


FF = ffmpeg_exe()


def log(*a):
    print(*a, flush=True)


# =========================================================== phát âm, lời đọc
_PA = None


def phat_am():
    global _PA
    if _PA is None:
        try:
            d = json.load(open(os.path.join(HERE, 'phat_am.json'), encoding='utf-8'))
        except Exception:
            d = {}
        try:
            if HERE not in sys.path:
                sys.path.insert(0, HERE)
            import giong_tu_nhien as GTN
            safe_mp = GTN.filter_vina_words_map(d)
        except Exception:
            safe_mp = {
                str(k).strip(): str(v).strip()
                for k, v in (d.items() if isinstance(d, dict) else [])
                if str(k).strip() and str(v).strip() and len(str(k).strip()) > 4
            }
        # rx đặt None: clean_say() dùng trực tiếp GTN.chuan_hoa_phat_am (phân biệt HOA/thường chuẩn);
        # safe_mp đã loại bỏ AI/UI/UX/OT/CV... để vina-tts POST /v1/words không đè từ Việt 'ai'.
        _PA = (None, safe_mp)
    return _PA


def clean_say(text, keep_vina_tags=False):
    """Chuẩn hoá lời đọc cho giọng máy (chữ trên bảng giữ nguyên).
    - Khi keep_vina_tags=True (Vina-TTS): giữ CHỈ thẻ nghỉ `[nghỉ Xs]`, XÓA SẠCH mọi thẻ `[...]` khác (cả ngoặc lẫn chữ bên trong).
    - Khi keep_vina_tags=False (VieNeu / Edge): ánh xạ alias cười/thở dài/hắng giọng -> 3 token gốc VieNeu và XÓA SẠCH mọi thẻ `[...]` khác."""
    try:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import giong_tu_nhien as GTN
        text = GTN.chuan_hoa_phat_am(text)
    except Exception:
        rx, mp = phat_am()
        if rx:
            text = rx.sub(lambda m: mp.get(m.group(1).lower(), m.group(1)), text)
    t = re.sub(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', r'ngày \1 tháng \2 năm \3', text)
    t = re.sub(r'\b(\d{1,2})/(\d{4})\b', r'tháng \1 năm \2', t)
    t = re.sub(r'(\d)\s*[–-]\s*(\d)', r'\1 đến \2', t)
    t = re.sub(r'(\d)\s*%', r'\1 phần trăm', t)
    t = t.replace('—', ', ').replace('–', ', ').replace('&', ' và ').replace('*', '')
    t = t.replace('→', ' sang ').replace('=', ' là ').replace('+', ' cộng ')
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
        t = re.sub(r'[\[\]{}<>#|_~^@]', ' ', t)
        t = re.sub(r'\s*,\s*,+', ', ', t)
        t = re.sub(r'\s+', ' ', t).strip()
        for i_s, tg in enumerate(saved):
            t = t.replace(f'\x01{i_s}\x02', tg)
        return t
    import giong_tu_nhien as GTN
    t = GTN._PARALINGUISTIC_RX.sub(lambda m: f" {GTN.PARALINGUISTIC_VIENEU.get(GTN._norm_para_key(m.group(1)), '')} ", t)
    saved_p = []
    t = re.sub(r'\[(?:cười|thở dài|hắng giọng)\]', lambda m: (saved_p.append(m.group(0)), f'\x01{len(saved_p) - 1}\x02')[1], t, flags=re.I)
    t = re.sub(r'\[[^\]\n]{1,48}\]', ' ', t)
    t = t.replace('…', ', ').replace('...', ', ')
    t = re.sub(r'[\[\]{}<>#|_~^@]', ' ', t)
    t = re.sub(r'\s*,\s*,+', ', ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    for i_s, tg in enumerate(saved_p):
        t = t.replace(f'\x01{i_s}\x02', tg)
    return t


# =========================================================== giọng đọc
def read_wav(path):
    """Đọc wav bất kỳ -> mono float32 44.1 kHz (đổi qua ffmpeg cho chắc)."""
    tmp = path + '.44k.wav'
    subprocess.run([FF, '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '44100', '-sample_fmt', 's16', tmp], check=True)
    with wave.open(tmp) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    os.remove(tmp)
    return a


def trim(a, sr=44100):
    """Cắt khoảng lặng đầu/cuối, chừa 0,06 giây."""
    if len(a) == 0:
        return a
    env = np.convolve(np.abs(a), np.ones(441) / 441, mode='same')
    thr = max(0.004, env.max() * 0.03)
    idx = np.nonzero(env > thr)[0]
    if len(idx) == 0:
        return a
    s, e = max(0, idx[0] - int(0.06 * sr)), min(len(a), idx[-1] + int(0.12 * sr))
    return a[s:e]


VOICES, USED_VOICE = [], ['']


def tts_all(texts, voice, work, speed=1.0, natural_master=True, emotions=None, acting_style='storyteller_pro', custom_elevenlabs_id='', lock_tone=True):
    """Đọc từng ô bằng ElevenLabs v3, Vina-TTS, Edge Neural TTS, hoặc VieNeu-TTS.
    Khi lock_tone=True (mặc định cho HD Vẽ Tay 1 người kể), khóa đồng nhất giọng đọc, cao độ, EQ, tốc độ & âm lượng
    xuyên suốt từ ô đầu tiên đến ô kết/CTA.
    FAKE_TTS=1: tạo sóng thử."""
    outs = [os.path.join(work, f'say_{i:03d}.wav') for i in range(len(texts))]
    if os.environ.get('FAKE_TTS'):
        for t, o in zip(texts, outs):
            n = int(44100 * max(1.0, len(t.split()) / 3.3))
            with wave.open(o, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
                tone = (np.sin(np.arange(n) / 44100 * 2 * np.pi * 180) * 600).astype(np.int16)
                w.writeframes(tone.tobytes())
        return outs
    if voice and voice.startswith('elevenlabs:'):
        try:
            import giong_tu_nhien as GTN
            v_inner = voice[11:].strip()
            el_v = custom_elevenlabs_id.strip() if (custom_elevenlabs_id and v_inner in ('', 'auto')) else (v_inner or 'storyteller')
            items = [
                {
                    'text': t,
                    'out_wav': o,
                    'voice': el_v,
                    'speed': float(speed or 1.0),
                    'emotion': 'neutral' if lock_tone else ((emotions[i] if emotions and i < len(emotions) else '') or ''),
                }
                for i, (t, o) in enumerate(zip(texts, outs))
            ]
            log(f'Đọc song song bằng ElevenLabs Expressive ({el_v} · {acting_style}{" · khóa đồng nhất" if lock_tone else ""})')
            res = GTN.doc_elevenlabs_batch(items, ff=FF, sr=44100, acting_style=acting_style, lock_tone=lock_tone)
            USED_VOICE[0] = f'elevenlabs:{res[0].get("model", "eleven_v3") if res else "eleven_v3"}'
            return outs
        except Exception as e:
            log('ElevenLabs lỗi/chưa có key, tự chuyển sang Vina-TTS:', e)
            voice = 'vina:auto:nam'
    if voice and voice.startswith('edge:'):
        try:
            import giong_tu_nhien as GTN
            edge_v = voice[5:].strip() or 'vi-VN-HoaiMyNeural'
            log(f'Đọc song song bằng Edge Neural TTS (giọng hội thoại tự nhiên): {edge_v} (tốc độ {speed}× · {acting_style}{" · khóa đồng nhất" if lock_tone else ""})')
            items = [
                {
                    'text': t,
                    'out_wav': o,
                    'voice': edge_v,
                    'speed': speed,
                    'emotion': 'neutral' if lock_tone else ((emotions[i] if emotions and i < len(emotions) else '') or ''),
                    'idx': i,
                    'total': len(texts),
                }
                for i, (t, o) in enumerate(zip(texts, outs))
            ]
            GTN.doc_edge_tts_batch(items, ff=FF, sr=44100, concurrency=8, acting_style=acting_style, lock_tone=lock_tone)
            log(f'  giọng xong {len(texts)}/{len(texts)}')
            USED_VOICE[0] = f'edge:{edge_v}'
            return outs
        except Exception as e:
            log('Edge-TTS lỗi, tự chuyển sang VieNeu-TTS:', e)
            voice = 'auto:nu' if 'HoaiMy' in voice else 'auto:nam'
    if voice and voice.startswith('vina:'):
        try:
            import giong_tu_nhien as GTN
            v_inner = voice[5:].strip()
            ref_audio = None
            chosen_v = 'Hải Đăng'
            if v_inner.startswith('clone:'):
                src = os.path.join(HERE, 'assets', 'giong', v_inner[6:].strip())
                if not os.path.exists(src):
                    raise RuntimeError('Không tìm thấy file giọng mẫu: ' + v_inner[6:])
                ref = os.path.join(work, 'giong_mau.wav')
                try:
                    GTN.select_golden_clone_window(src, ref, ff=FF)
                except Exception:
                    subprocess.run([FF, '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '24000', '-t', '7.5', ref], check=True)
                ref_audio = ref
                chosen_v = None
            elif v_inner == 'auto:nam_bo':
                chosen_v = 'Quang Sơn'
            elif v_inner == 'auto:nu':
                chosen_v = 'Ngọc Huyền'
            elif v_inner in ('', 'auto', 'auto:nam'):
                chosen_v = 'Hải Đăng'
            else:
                chosen_v = v_inner

            _, pa_map = phat_am()
            items = []
            for i, (t, o) in enumerate(zip(texts, outs)):
                if lock_tone:
                    emo = 'neutral'
                else:
                    raw_emo = (emotions[i] if emotions and i < len(emotions) else '') or ''
                    emo = raw_emo if raw_emo else GTN.infer_vietnamese_emotion(t, idx=i, total=len(texts))
                items.append({
                    'text': t,
                    'out_wav': o,
                    'voice': chosen_v,
                    'ref_audio': ref_audio,
                    'emotion': emo,
                    'speed': float(speed or 1.0),
                })
            log(f'Đọc song song bằng Vina-TTS (Rust siêu nhanh 13×): {chosen_v or "clone"} (tốc độ {speed}× · {acting_style}{" · khóa đồng nhất" if lock_tone else ""})')
            GTN.doc_vina_batch(items, ff=FF, sr=44100, phat_am_map=pa_map, max_workers=4, acting_style=acting_style, lock_tone=lock_tone)
            log(f'  giọng Vina-TTS xong {len(texts)}/{len(texts)}')
            USED_VOICE[0] = f'vina:{chosen_v or "clone"}'
            return outs
        except Exception as e:
            log('Vina-TTS chưa sẵn sàng/lỗi, tự chuyển sang VieNeu-TTS Python:', e)
            voice = 'vieneu:' + voice[5:].strip()
    if voice and voice.startswith('vieneu:'):
        voice = voice[7:].strip() or 'auto:nam'
    jf = os.path.join(work, 'tts.json')
    eff_emotions = ['neutral'] * len(texts) if lock_tone else list(emotions or [])
    job = {
        'texts': texts,
        'outs': outs,
        'voice': voice or 'auto:nam',
        'speed': float(speed or 1.0),
        'emotions': eff_emotions,
        'acting_style': acting_style,
        'lock_tone': bool(lock_tone),
    }
    if voice and voice.startswith('clone:'):                     # giọng nhân bản từ file ghi âm trong kho
        src = os.path.join(HERE, 'assets', 'giong', voice[6:])
        if not os.path.exists(src):
            raise RuntimeError('Không tìm thấy file giọng mẫu: ' + voice[6:])
        ref = os.path.join(work, 'giong_mau.wav')
        try:
            import giong_tu_nhien as GTN
            GTN.select_golden_clone_window(src, ref, ff=FF)
        except Exception:
            subprocess.run([FF, '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '24000', '-t', '7.5', ref], check=True)
        job = {
            'texts': texts,
            'outs': outs,
            'ref_audio': ref,
            'speed': float(speed or 1.0),
            'emotions': eff_emotions,
            'acting_style': acting_style,
            'lock_tone': bool(lock_tone),
        }
    json.dump(job, open(jf, 'w', encoding='utf-8'), ensure_ascii=False)
    p = subprocess.run([sys.executable, os.path.join(HERE, 'vieneu_worker.py'), jf], capture_output=True, text=True)
    log(p.stdout[-2000:])
    VOICES[:] = [l.split('\t', 1)[1] for l in p.stdout.splitlines() if l.startswith('VOICE\t')]
    picked = [l.split('\t', 1)[1] for l in p.stdout.splitlines() if l.startswith('PICKED\t')]
    if picked:
        USED_VOICE[0] = picked[0]
    if p.returncode != 0 or not all(os.path.exists(o) for o in outs):
        raise RuntimeError('Không tạo được giọng đọc VieNeu.\n' + (p.stderr or '')[-1500:])
    already_mastered = any(l.strip() == 'MASTERED' for l in p.stdout.splitlines())
    if not already_mastered and (natural_master or abs(float(speed or 1.0) - 1.0) >= 0.02):
        try:
            import giong_tu_nhien as GTN
            for o in outs:
                tmp_m = o + '.m.wav'
                GTN.master_voice_wav(o, tmp_m, speed=float(speed or 1.0), ff=FF, acting_style=acting_style)
                os.replace(tmp_m, o)
        except Exception as e:
            log('Bỏ qua bước làm ấm giọng:', e)
    return outs


# =========================================================== hình, chữ, nét
def paper(w, h, seed=1):
    return VP.make_paper(w, h, ACTIVE_THEME['style'], seed=seed)


def over(dst, src, x, y, mult=1.0):
    h, w = src.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[:, :, 3:4].astype(np.float32) * (mult / 255.0)
    d = dst[y0:y1, x0:x1]
    d[:] = (d * (1 - a) + s[:, :, :3] * a).astype(np.uint8)


def load_hand(name):
    im = np.asarray(Image.open(A + name + '.png').convert('RGBA')).copy()
    tip = json.load(open(A + name + '.json'))['tip']
    sh = np.zeros_like(im); sh[:, :, :3] = (30, 28, 26)
    sh[:, :, 3] = cv2.GaussianBlur((im[:, :, 3] * 0.22).astype(np.uint8), (0, 0), 7)
    return im, sh, tip


class Item:
    """Một thứ được vẽ: lớp RGBA + thời điểm hiện từng điểm ảnh + đường đi đầu bút."""
    def __init__(self, layer, x, y, rev, pen, kind='line', weight=1.0, hand=True):
        self.layer, self.x, self.y = layer, int(x), int(y)
        self.rev, self.pen, self.kind = rev, pen, kind
        self.weight, self.hand = weight, hand
        self.t0 = self.t1 = 0.0
        self.baked = False

    def part(self, p):
        if p >= 1:
            return self.layer
        out = self.layer.copy()
        out[:, :, 3] = np.where(self.rev <= p, out[:, :, 3], 0)
        return out


def plan_layer(layer, mode='img'):
    m = layer[:, :, 3] > 40
    res = stroke.plan(m, mode, unit=30 if mode == 'text' else 40)
    if res is None:
        rev = np.where(m, 0.0, np.inf).astype(np.float32)
        h, w = m.shape
        return rev, np.array([[0, w / 2, h / 2], [1, w / 2, h / 2]], np.float32)
    rev, pen = res
    return np.where(m, rev, np.inf).astype(np.float32), pen


def mk(layer, x, y, mode='img', **kw):
    rev, pen = plan_layer(layer, mode)
    return Item(layer, x, y, rev, pen, **kw)


def _render_lines_rgba(lines, font, size, color, align='center'):
    """Vẽ danh sách dòng tiếng Việt có đệm biên chính xác theo bbox thực (không bao giờ mất dấu)."""
    lh = int(size * 1.12)
    bxs = [font.getbbox(l or 'A') for l in lines]
    min_top = min(b[1] for b in bxs)
    max_bot = max(b[3] for b in bxs)
    pad_top = max(6, 4 - min_top)
    pad_bot = max(10, (max_bot - lh) + 10)
    wmax = int(max(font.getlength(l) for l in lines))
    h_tot = lh * (len(lines) - 1) + max(lh, max_bot - min_top + 14) + pad_bot // 2
    im = Image.new('RGBA', (wmax + 24, max(size + 20, h_tot + pad_top)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = tuple(color[:3])
    rgba = col + (255,)
    for i, l in enumerate(lines):
        lw = font.getlength(l)
        x = 10 if align == 'left' else (wmax - lw) / 2 + 12
        d.text((x, pad_top + i * lh), l, font=font, fill=rgba, stroke_width=1, stroke_fill=rgba)
    return np.asarray(im).copy()


def hand_text(text, size, color, maxw=960, align='center'):
    text = str(text or '').replace('→', '»').replace('⇒', '»').replace('➜', '»').replace('✓', '•').replace('✔', '•')   # font viết tay không có các ký tự này
    f = ImageFont.truetype(HANDF, size)
    while f.getlength(text) > maxw and size > 44:
        size -= 4; f = ImageFont.truetype(HANDF, size)
    if f.getlength(text) > maxw:                          # vẫn dài: xuống dòng cân bằng theo từ
        lines = _wrap_balanced(text, f, maxw, max_lines=3)
    else:
        lines = [text]
    return _render_lines_rgba(lines, f, size, color, align=align)


def text_item(text, size, color, maxw=960):
    lay = hand_text(text, size, color, maxw)
    return mk(lay, 0, 0, 'text', weight=0.25 + 0.045 * len(text))


def shape(w, h, fn, width=9, color=RED):
    im = Image.new('RGBA', (max(4, int(w)), max(4, int(h))), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im), color + (255,), width)
    return np.asarray(im).copy()


def rough_circle(w, h, color=RED, width=9, seed=0):
    rng = np.random.RandomState(seed)
    def fn(d, c, wd):
        pts = []
        for i in range(70):
            a = -2.4 + i / 70 * 6.28 * 1.08
            r = 1 + 0.04 * math.sin(i * 0.4 + rng.rand())
            pts.append((w / 2 + (w / 2 - 12) * r * math.cos(a), h / 2 + (h / 2 - 12) * r * math.sin(a)))
        d.line(pts, fill=c, width=wd, joint='curve')
    return shape(w, h, fn, width, color)


def underline(w, color=RED, width=9):
    def fn(d, c, wd):
        d.line([(8 + i, 16 + 5 * math.sin(i / 40.0)) for i in range(0, int(w) - 16, 6)], fill=c, width=wd, joint='curve')
    return shape(w, 34, fn, width, color)


def cross(w, h, color=RED, width=14):
    def fn(d, c, wd):
        d.line([(16, 16), (w - 16, h - 16)], fill=c, width=wd)
        d.line([(w - 16, 16), (16, h - 16)], fill=c, width=wd)
    return shape(w, h, fn, width, color)


def arrow(x0, y0, x1, y1, color=(70, 66, 62), width=9, bend=0.2):
    pad = 40
    ox, oy = min(x0, x1) - pad, min(y0, y1) - pad
    w, h = abs(x1 - x0) + 2 * pad, abs(y1 - y0) + 2 * pad
    ax, ay, bx, by = x0 - ox, y0 - oy, x1 - ox, y1 - oy
    mx, my = (ax + bx) / 2, (ay + by) / 2
    nx, ny = -(by - ay), (bx - ax)
    L = max(1.0, math.hypot(nx, ny))
    cx, cy = mx + nx / L * bend * L * 0.5, my + ny / L * bend * L * 0.5
    pts = [((1 - u) ** 2 * ax + 2 * (1 - u) * u * cx + u * u * bx, (1 - u) ** 2 * ay + 2 * (1 - u) * u * cy + u * u * by)
           for u in np.linspace(0, 1, 40)]
    def fn(d, c, wd):
        d.line(pts, fill=c, width=wd, joint='curve')
        (px, py), (qx, qy) = pts[-4], pts[-1]
        ang = math.atan2(qy - py, qx - px)
        for s in (2.6, -2.6):
            d.line([(qx, qy), (qx + 34 * math.cos(ang + s), qy + 34 * math.sin(ang + s))], fill=c, width=wd)
    lay = shape(w, h, fn, width, color)
    it = mk(lay, ox, oy, hand=False, weight=0.0)
    return it


def kho_items(name, box=600, color=False):
    if name.startswith('comp/') or SC.has_component(name):
        im = SC.render_component(name, size=int(box)).convert('RGBA')
    else:
        im = Image.open(A + 'kho/' + name + '.png').convert('RGBA')
    k = min(box / im.width, (box - 40) / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    a = np.asarray(im).copy()
    if PAINTER_MODE[0] == 'vp3stage':
        line_mask, sketch_rgba, wash_rgba, final_rgba = VP.extract_3stage(a, is_dark_bg=ACTIVE_THEME['dark'])
        rev, pen = stroke.plan(line_mask, 'img', unit=40) or (
            np.zeros(line_mask.shape, np.float32), np.array([[0, 0, 0], [1, 0, 0]], np.float32)
        )
        # Lớp 1: phác chì / phấn XDoG nguyên bản sắc nét
        sk_m = sketch_rgba[:, :, 3] > 8
        out = [Item(sketch_rgba, 0, 0, np.where(sk_m, rev, np.inf).astype(np.float32), pen, weight=1.9)]
        if color:
            cm = a[:, :, 3] > 30
            res = stroke.brush(a, cm)
            if res is not None:
                crev, cpen = res
                crev_m = np.where(cm, crev, np.inf).astype(np.float32)
                # Lớp 2: quét màu nước trong suốt (under-wash) vẫn hiện rõ nét phác ở trên
                out.append(Item(wash_rgba, 0, 0, crev_m, cpen, kind='color', weight=0.95))
                # Lớp 3: hoàn thiện lớp màu đậm & độ tương phản gốc
                out.append(Item(final_rgba, 0, 0, crev_m, cpen, kind='color', weight=1.15))
        return out, (a.shape[1], a.shape[0])
    # Chế độ cổ điển (nét mực)
    lum = a[:, :, :3].astype(np.int32).mean(axis=2)
    m = (a[:, :, 3] > 120) & (lum < 100)
    lay = a.copy(); lay[:, :, :3] = INK; lay[:, :, 3] = np.where(m, 255, 0).astype(np.uint8)
    rev, pen = stroke.plan(m, 'img', unit=40) or (np.zeros(m.shape, np.float32), np.array([[0, 0, 0], [1, 0, 0]], np.float32))
    out = [Item(lay, 0, 0, np.where(m, rev, np.inf).astype(np.float32), pen, weight=2.2)]
    if color:
        cm = a[:, :, 3] > 30
        res = stroke.brush(a, cm)
        if res is not None:
            crev, cpen = res
            out.append(Item(a, 0, 0, np.where(cm, crev, np.inf).astype(np.float32), cpen, kind='color', weight=1.6))
    return out, (a.shape[1], a.shape[0])


def photo_items(path, k=0):
    """Ảnh thật (trường): ảnh logo trong suốt thì tô hiện dần; ảnh chụp thì in kiểu ảnh polaroid dán băng keo."""
    src = Image.open(A + path).convert('RGBA')
    is_logo = 'logo' in os.path.basename(path)
    if is_logo:
        src.thumbnail((520, 500))
        a = np.asarray(src).copy()
        cm = a[:, :, 3] > 30
        res = stroke.brush(a, cm) if cm.any() else None
        crev, cpen = res if res is not None else (np.zeros(cm.shape, np.float32), np.array([[0, 0, 0, 0], [1, 0, 0, 0]], np.float32))
        return [Item(a, 0, 0, np.where(cm, crev, np.inf).astype(np.float32), cpen, kind='color', weight=1.4)], (a.shape[1], a.shape[0])
    src = src.convert('RGB')
    kk = min(600 / src.width, 440 / src.height)
    src = src.resize((int(src.width * kk), int(src.height * kk)), Image.LANCZOS)
    bw, bt, bb = 18, 18, 62
    card = Image.new('RGBA', (src.width + 2 * bw, src.height + bt + bb), (255, 255, 255, 255))
    card.paste(src, (bw, bt))
    ang = (-3, 2.5, -2, 3)[k % 4]
    pad = 60
    canvas = Image.new('RGBA', (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', card.size, (30, 28, 26, 70))
    canvas.alpha_composite(sh, (pad + 10, pad + 14))
    canvas = Image.fromarray(np.dstack([np.asarray(canvas)[:, :, :3], cv2.GaussianBlur(np.asarray(canvas)[:, :, 3], (0, 0), 9)]))
    canvas.alpha_composite(card, (pad, pad))
    d = ImageDraw.Draw(canvas)
    for tx in (pad + 30, pad + card.width - 150):                 # băng keo
        d.rectangle((tx, pad - 22, tx + 120, pad + 24), fill=(240, 226, 170, 200))
    canvas = canvas.rotate(ang, resample=Image.BICUBIC, expand=True)
    a = np.asarray(canvas).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    rev = (yy / h * 0.8 + xx / w * 0.2).astype(np.float32)        # hiện dần từ trên xuống như đang dán ảnh
    rev = np.where(a[:, :, 3] > 10, rev, np.inf).astype(np.float32)
    pen = np.array([[0, w / 2, 0], [1, w / 2, h]], np.float32)
    return [Item(a, 0, 0, rev, pen, kind='photo', weight=1.0, hand=False)], (w, h)


def logo_items():
    lg = Image.open(A + 'logo.png').convert('RGBA'); lg.thumbnail((680, 320))
    if ACTIVE_THEME['dark']:
        pad = 24
        bg = Image.new('RGBA', (lg.width + pad * 2, lg.height + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle((0, 0, bg.width - 1, bg.height - 1), radius=34, fill=(255, 255, 255, 244))
        bg.alpha_composite(lg, (pad, pad))
        lg = bg
    a = np.asarray(lg).copy()
    cm = a[:, :, 3] > 30
    res = stroke.brush(a, cm)
    crev, cpen = res if res is not None else (np.zeros(cm.shape, np.float32), np.array([[0, 0, 0, 0], [1, 0, 0, 0]], np.float32))
    return [Item(a, 0, 0, np.where(cm, crev, np.inf).astype(np.float32), cpen, kind='color', weight=1.4)], (a.shape[1], a.shape[0])


# =========================================================== dựng một ô
STRIKE = re.compile(r'\b(miễn|không|bỏ|cấm|hết|ngừng|huỷ|hủy|giảm|không cần)\b', re.I)


GREY = (120, 114, 106)


def rough_box(sz, color=INK, width=7, seed=0):
    rng = np.random.RandomState(seed)
    def fn(d, c, wd):
        j = lambda: rng.uniform(-3, 3)
        p = [(8 + j(), 8 + j()), (sz - 8 + j(), 8 + j()), (sz - 8 + j(), sz - 8 + j()), (8 + j(), sz - 8 + j()), (8 + j(), 10 + j())]
        d.line(p, fill=c, width=wd, joint='curve')
    return shape(sz, sz, fn, width, color)


def tick_mark(sz, color=BLUE, width=13):
    def fn(d, c, wd):
        d.line([(sz * 0.12, sz * 0.55), (sz * 0.4, sz * 0.82), (sz * 0.92, sz * 0.1)], fill=c, width=wd, joint='curve')
    return shape(sz, sz, fn, width, color)


def num_circle(n, sz=104, color=OR, seed=0):
    lay = rough_circle(sz, sz, color, 8, seed)
    t = hand_text(str(n), int(sz * 0.62), color, sz)
    im = Image.fromarray(lay); im.alpha_composite(Image.fromarray(t), ((sz - t.shape[1]) // 2, (sz - t.shape[0]) // 2 - 2))
    return np.asarray(im).copy()


def vline(h, color=INK, width=7):
    def fn(d, c, wd):
        d.line([(10 + 3 * math.sin(i / 50.0), i) for i in range(4, int(h) - 4, 6)], fill=c, width=wd, joint='curve')
    return shape(20, h, fn, width, color)


def left_text(text, size, color, maxw):
    """Chữ viết tay canh trái (nhiều dòng thì từng dòng canh trái)."""
    f = ImageFont.truetype(HANDF, size)
    words, lines, cur = text.split(), [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if f.getlength(t) > maxw and cur:
            lines.append(cur); cur = wd
        else:
            cur = t
    lines.append(cur)
    lh = int(size * 1.08)
    wmax = int(max(f.getlength(l) for l in lines))
    im = Image.new('RGBA', (wmax + 16, lh * len(lines) + int(size * 0.3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((6, i * lh + 2), l, font=f, fill=color + (255,), stroke_width=1, stroke_fill=color + (255,))
    return np.asarray(im).copy()


def fit_text(fn, text, size, color, maxw, maxh, minsize=40):
    """Giảm cỡ chữ đến khi vừa khung."""
    while True:
        lay = fn(text, size, color, maxw)
        if lay.shape[0] <= maxh or size <= minsize:
            return lay
        size -= 4


def build_special(b, k, ox, oy):
    """Ô so sánh 2 cột / các bước / danh sách tick: chữ to ở trên, nội dung vẽ tay lần lượt theo lời đọc."""
    tl = []
    bigsz = 118 if len(b['big']) <= 14 else (100 if len(b['big']) <= 20 else 86)
    big = text_item(b['big'], bigsz, RED, 980)
    big.x, big.y = ox + (CW - big.layer.shape[1]) // 2, oy + 24
    tl.append(big)
    y = oy + 24 + int(big.layer.shape[0] * 0.86)
    if b['small']:
        sm = text_item(b['small'], 66, INK, 980)
        sm.x, sm.y = ox + (CW - sm.layer.shape[1]) // 2, y
        tl.append(sm); y += sm.layer.shape[0]
    ul = mk(underline(min(900, big.layer.shape[1] + 40), RED), ox + (CW - min(900, big.layer.shape[1] + 40)) // 2, y + 4, weight=0.2)
    tl.append(ul)
    top, bottom = y + 70, oy + CH - 30
    items = b['items']
    kind = b['kind']
    if kind == 'danhsach':
        n = len(items); rh = min(170, (bottom - top) / n); fs = int(min(70, rh * 0.5))
        for i, t in enumerate(items):
            ry = top + i * rh
            bx = mk(rough_box(78, INK, 7, k * 7 + i), ox + 80, int(ry + (rh - 78) / 2), weight=0.22)
            lay = fit_text(left_text, t, fs, INK, 780, int(rh - 6))
            tx = mk(lay, ox + 190, int(ry + (rh - lay.shape[0]) / 2), 'text', weight=0.2 + 0.04 * len(t))
            tk = mk(tick_mark(92, BLUE), ox + 82, int(ry + (rh - 78) / 2 - 22), weight=0.22)
            tl += [bx, tx, tk]
    elif kind == 'cacbuoc':
        n = len(items); rh = min(185, (bottom - top) / n); fs = int(min(70, rh * 0.48)); cs = int(min(104, rh * 0.62))
        cx = ox + 150
        for i, t in enumerate(items):
            ry = top + i * rh
            ci = mk(num_circle(i + 1, cs, OR, k * 5 + i), cx - cs // 2, int(ry + (rh - cs) / 2), weight=0.3)
            lay = fit_text(left_text, t, fs, RED if i == n - 1 else INK, 760, int(rh - 6))
            tx = mk(lay, ox + 250, int(ry + (rh - lay.shape[0]) / 2), 'text', weight=0.2 + 0.04 * len(t))
            tl += [ci, tx]
            if i + 1 < n:
                gap0 = int(ry + (rh + cs) / 2) + 6
                gap1 = int(ry + rh + (rh - cs) / 2) - 6
                if gap1 - gap0 > 16:
                    tl.append(mk(vline(gap1 - gap0, GREY, 6), cx - 10, gap0, weight=0.08))
    else:                                                       # so sánh 2 cột
        head = [x.strip() for x in items[0].split('|')]
        if len(head) < 2:
            head = (head + ['', ''])[:2]
        rows = []
        for t in items[1:]:
            parts = [x.strip() for x in t.split('|')]
            crit = ''
            if len(parts) >= 3:
                crit, parts = parts[0], parts[1:3]
            elif ':' in parts[0]:
                crit, parts[0] = [x.strip() for x in parts[0].split(':', 1)]
            parts = (parts + [''])[:2]
            rows.append((crit, parts))
        c1, c2 = ox + 280, ox + 800
        for txt, cx, col in ((head[0], c1, BLUE), (head[1], c2, OR)):
            lay = fit_text(hand_text, txt, 80, col, 470, 130)
            it = mk(lay, cx - lay.shape[1] // 2, top - 20, 'text', weight=0.2 + 0.04 * len(txt))
            tl.append(it)
            uw = min(460, lay.shape[1])
            tl.append(mk(underline(uw, col, 8), cx - uw // 2, top - 20 + lay.shape[0] - 14, weight=0.12))
        htop = top + 130
        tl.append(mk(vline(150, GREY, 6), ox + 530, top - 20, weight=0.06))
        n = max(1, len(rows)); rh = (bottom - htop) / n
        has_crit = any(c for c, _ in rows)
        for i, (crit, (a, bb)) in enumerate(rows):
            ry = htop + i * rh
            vy = ry
            if has_crit and crit:
                cl = fit_text(hand_text, crit, 54, GREY, 900, 70)
                cit = mk(cl, ox + (CW - cl.shape[1]) // 2, int(ry), 'text', weight=0.12 + 0.02 * len(crit))
                # chừa chỗ ngang qua đường kẻ giữa
                tl.append(cit); vy = ry + cl.shape[0] - 6
            room = int(ry + rh - vy - 8)
            fs = int(min(66, room * 0.62))
            if room > 30:
                tl.append(mk(vline(room, GREY, 6), ox + 530, int(vy), weight=0.05))
            for txt, cx in ((a, c1), (bb, c2)):
                lay = fit_text(hand_text, txt, fs, INK, 460, room)
                tl.append(mk(lay, cx - lay.shape[1] // 2, int(vy + (room - lay.shape[0]) / 2), 'text', weight=0.2 + 0.04 * len(txt)))
    return tl, [big], []


def build_cell(b, k, ox, oy, used_color):
    """Trả về (items, focus_box_items, focus_trigger_items)."""
    if b.get('kind'):
        return build_special(b, k, ox, oy)
    tpl = TEMPLATE_ID[0]
    is_sketch = tpl == 'creative/sketch-cards-explainer'
    is_mindmap = tpl == 'creative/editorial-mindmap'
    is_chalk = tpl == 'creative/dark-chalk-explainer'
    is_creative = is_sketch or is_mindmap or is_chalk
    if b['cta']:
        its, (iw, ih) = logo_items()
    elif b['image'].startswith('truong/'):
        its, (iw, ih) = photo_items(b['image'], k)
    else:
        its, (iw, ih) = kho_items(b['image'], 540 if is_creative else 600, color=used_color)
    ix, iy = ox + (CW - iw) // 2, oy + (28 if is_creative else 40) + ((530 if is_creative else 560) - ih) // 2
    for it in its:
        it.x, it.y = ix, iy
    tl = []
    if is_mindmap:
        # Khung thẻ giấy kem viền nét đôi + đinh ghim tròn đỏ cam kiểu Editorial Mindmap
        card_im = Image.new('RGBA', (CW - 28, CH - 24), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card_im)
        cd.rounded_rectangle((8, 10, CW - 34, CH - 30), radius=34, fill=(46, 30, 18, 36))
        cd.rounded_rectangle((2, 2, CW - 42, CH - 38), radius=34, fill=(252, 246, 232, 232), outline=(120, 74, 42, 255), width=5)
        cd.rounded_rectangle((14, 14, CW - 54, CH - 50), radius=26, outline=(194, 65, 12, 110), width=3)
        cd.ellipse((CW // 2 - 30, -2, CW // 2 + 2, 30), fill=(194, 65, 12, 255), outline=(56, 34, 20, 255), width=4)
        card_arr = np.asarray(card_im).copy()
        ch_h, ch_w = card_arr.shape[:2]
        yy_c, xx_c = np.mgrid[0:ch_h, 0:ch_w]
        c_rev = np.where(card_arr[:, :, 3] > 6, (yy_c / float(ch_h)) * 0.5 + (xx_c / float(ch_w)) * 0.5, np.inf).astype(np.float32)
        c_pen = np.array([[0, 0, 0], [1, ch_w, ch_h]], np.float32)
        tl.append(Item(card_arr, ox + 14, oy + 12, c_rev, c_pen, kind='color', weight=0.14, hand=False))
    elif is_chalk:
        # Khung phấn nét đứt bo góc vàng phấn trên bảng đen để thành phần nổi bật tối đa
        chalk_im = Image.new('RGBA', (CW - 32, CH - 32), (0, 0, 0, 0))
        kd = ImageDraw.Draw(chalk_im)
        kd.rounded_rectangle((6, 6, CW - 40, CH - 40), radius=34, fill=(32, 46, 52, 145), outline=(250, 204, 21, 185), width=5)
        chalk_arr = np.asarray(chalk_im).copy()
        kh_h, kh_w = chalk_arr.shape[:2]
        yy_k, xx_k = np.mgrid[0:kh_h, 0:kh_w]
        k_rev = np.where(chalk_arr[:, :, 3] > 6, xx_k / max(1.0, float(kh_w)), np.inf).astype(np.float32)
        k_pen = np.array([[0, 0, 0], [1, kh_w, kh_h]], np.float32)
        tl.append(Item(chalk_arr, ox + 16, oy + 16, k_rev, k_pen, kind='color', weight=0.12, hand=False))
    if b['num'] and not is_creative:
        c = rough_circle(130, 130, OR, 9, k)
        tl.append(mk(c, ox + 70, oy + 50, weight=0.35))
        ni = text_item(b['num'], 100, OR); ni.weight = 0.25
        ni.x, ni.y = ox + 135 - ni.layer.shape[1] // 2, oy + 115 - ni.layer.shape[0] // 2 - 6
        tl.append(ni)
    ty = oy + (592 if is_creative else 620)
    if is_sketch:
        lbl_lay = _sketch_pill_item(b['big'], fs=68 if len(b['big']) <= 20 else 56, max_w=920)
        lh, lw = lbl_lay.shape[:2]
        big = mk(lbl_lay, ox + (CW - lw) // 2, ty, 'text', weight=0.36)
        tl.append(big)
        ty += lh + 18
        if b['small']:
            sm_lay = _sketch_pill_item(b['small'], fs=52 if len(b['small']) <= 28 else 44, bg=(255, 255, 255, 235), max_w=880)
            small = mk(sm_lay, ox + (CW - sm_lay.shape[1]) // 2, ty, 'text', weight=0.28)
            tl.append(small)
        items = its[:1] + tl + its[1:]
        return items, [big], [big]
    if is_mindmap:
        lbl_lay = _sketch_pill_item(b['big'], fs=66 if len(b['big']) <= 20 else 54, bg=(254, 240, 206, 255), border=(154, 52, 18, 255), ink=(46, 30, 18, 255), max_w=900)
        lh, lw = lbl_lay.shape[:2]
        big = mk(lbl_lay, ox + (CW - lw) // 2, ty, 'text', weight=0.36)
        tl.append(big)
        ty += lh + 16
        if b['small']:
            sm_lay = _sketch_pill_item(b['small'], fs=50 if len(b['small']) <= 28 else 42, bg=(255, 252, 244, 245), border=(120, 74, 42, 255), ink=(64, 42, 26, 255), max_w=860)
            tl.append(mk(sm_lay, ox + (CW - sm_lay.shape[1]) // 2, ty, 'text', weight=0.28))
        bg_card, rest_tl = tl[:1], tl[1:]
        items = bg_card + its + rest_tl
        return items, [big], [big]
    if is_chalk:
        lbl_lay = _sketch_pill_item(b['big'], fs=66 if len(b['big']) <= 20 else 54, bg=(38, 52, 58, 245), border=(250, 204, 21, 255), ink=(250, 204, 21, 255), max_w=900)
        lh, lw = lbl_lay.shape[:2]
        big = mk(lbl_lay, ox + (CW - lw) // 2, ty, 'text', weight=0.36)
        tl.append(big)
        ty += lh + 16
        if b['small']:
            sm_lay = _sketch_pill_item(b['small'], fs=50 if len(b['small']) <= 28 else 42, bg=(24, 34, 38, 240), border=(226, 232, 240, 200), ink=(248, 250, 252, 255), max_w=860)
            tl.append(mk(sm_lay, ox + (CW - sm_lay.shape[1]) // 2, ty, 'text', weight=0.28))
        bg_card, rest_tl = tl[:1], tl[1:]
        items = bg_card + its + rest_tl
        return items, [big], [big]
    bigsz = 150 if len(b['big']) <= 10 else (124 if len(b['big']) <= 16 else 100)
    big = text_item(b['big'], bigsz, RED, 960)
    big.x, big.y = ox + (CW - big.layer.shape[1]) // 2, ty
    # Quét bút dạ quang VideoPaint dưới tiêu đề chính để tăng độ nổi bật
    hi_items = []
    if not b['cta'] and PAINTER_MODE[0] == 'vp3stage':
        hi_lay = VP.highlighter_sweep(big.layer.shape[1], int(big.layer.shape[0] * 0.72), ACTIVE_THEME['hi'], seed=k)
        h_h, h_w = hi_lay.shape[:2]
        yy, xx = np.mgrid[0:h_h, 0:h_w]
        h_rev = np.where(hi_lay[:, :, 3] > 6, xx / max(1.0, float(h_w)), np.inf).astype(np.float32)
        h_pen = np.array([[0, 0, h_h / 2], [1, h_w, h_h / 2]], np.float32)
        hi_items.append(Item(hi_lay, big.x - 16, big.y + int(big.layer.shape[0] * 0.22), h_rev, h_pen, kind='color', weight=0.18, hand=False))
    tl = tl + hi_items
    tl.append(big)
    ty += int(big.layer.shape[0] * 0.86)
    small = None
    if b['small']:
        small = text_item(b['small'], 88 if len(b['small']) <= 22 else 74, INK, 960)
        small.x, small.y = ox + (CW - small.layer.shape[1]) // 2, ty
        tl.append(small)
    items = its[:1] + tl + its[1:]
    # nhấn mạnh tự động
    extra = []
    if b['cta']:
        pass
    elif re.search(r'\d', b['big']) or (small is not None and re.search(r'\d', b['small'])):   # có con số -> khoanh tròn
        tgt = big if re.search(r'\d', b['big']) else small
        w, h = tgt.layer.shape[1] + 90, tgt.layer.shape[0] + 40
        extra.append(mk(rough_circle(w, h, RED, 8, k), tgt.x - 45, tgt.y - 20, weight=0.4))
    elif STRIKE.match(b['big'].strip()) and not used_color:      # chữ to mở đầu bằng "miễn/không/bỏ" -> gạch chéo lên hình
        extra.append(mk(cross(iw - 120, ih - 80), ix + 60, iy + 40, weight=0.4))
    else:                                                          # còn lại: gạch chân chữ to
        lay = underline(big.layer.shape[1] - 10, RED)
        extra.append(mk(lay, big.x + 5, big.y + big.layer.shape[0] - 30, weight=0.3))
    items += extra
    if extra and extra[0].layer.shape[0] > 200 and extra[0].x == ix + 60:  # gạch chéo: phóng vào hình
        fbox, ftrig = its[:1] + extra, extra
    else:
        fbox, ftrig = [big] + extra, [big] + extra
    return items, fbox, ftrig


# =========================================================== phụ đề
def F(sz, w='Bold'):
    f = ImageFont.truetype(A + 'fonts/Montserrat.ttf', sz)
    try:
        f.set_variation_by_name(w)
    except Exception:
        pass
    return f


SUBF = None


def sub_chunks(text, maxw=7):
    text = re.sub(r'\[[^\]\n]{1,48}\]', ' ', str(text or ''))
    text = re.sub(r'\s+([,.;:!?…])', r'\1', text)
    words = text.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or (re.search(r'[.,:;?!]$', w) and len(cur) >= 3):
            out.append(cur); cur = []
    if cur:
        if out and len(cur) <= 2:
            out[-1] += cur
        else:
            out.append(cur)
    return out


_subcache = {}


def subtitle_img(words, wi, style='cinema_pill'):
    global SUBF
    key = (' '.join(words), wi, style)
    if key in _subcache:
        return _subcache[key]
    if style == 'clean_hand':
        f = ImageFont.truetype(HANDF, 62)
        d = ImageDraw.Draw(Image.new('L', (1, 1)))
        sp = d.textlength(' ', font=f)
        ws = [d.textlength(w, font=f) for w in words]
        tw = sum(ws) + sp * (len(words) - 1)
        scale = min(1.0, 920 / (tw + 48))
        im = Image.new('RGBA', (int(tw) + 48, 108), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        x = 24
        for i, (w, ww) in enumerate(zip(words, ws)):
            dd.text((x, 10), w, font=f, fill=(30, 27, 24, 255))
            if i == wi:
                dd.line([(x - 2, 86), (x + ww + 2, 84)], fill=(232, 122, 46, 255), width=8)
            x += ww + sp
        if scale < 1:
            im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        a = np.asarray(im).copy()
        _subcache[key] = a
        return a
    if SUBF is None:
        SUBF = F(52, 'Bold')
    f = SUBF
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    sp = d.textlength(' ', font=f)
    ws = [d.textlength(w, font=f) for w in words]
    tw = sum(ws) + sp * (len(words) - 1)
    scale = min(1.0, 880 / (tw + 84))
    im = Image.new('RGBA', (int(tw) + 84, 112), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    if style == 'cinema_pill':
        dd.rounded_rectangle((3, 7, im.width - 1, 110), radius=28, fill=(0, 0, 0, 75))
        dd.rounded_rectangle((0, 2, im.width - 4, 105), radius=28, fill=(12, 16, 28, 224), outline=(255, 255, 255, 58), width=2)
    elif style == 'highlighter':
        pbg = ACTIVE_THEME['pill_bg']
        pbd = ACTIVE_THEME['pill_border']
        dd.rounded_rectangle((0, 4, im.width - 1, 107), radius=26, fill=pbg, outline=pbd, width=3)
    x = 42
    for i, (w, ww) in enumerate(zip(words, ws)):
        if i == wi:
            if style == 'highlighter':
                poly = [(x - 10, 24), (x + ww + 12, 20), (x + ww + 6, 90), (x - 14, 92)]
                dd.polygon(poly, fill=(250, 204, 21, 238))
                dd.text((x, 25), w, font=f, fill=(15, 23, 42))
            elif style == 'cinema_pill':
                dd.rounded_rectangle((x - 10, 18, x + ww + 10, 89), radius=14, fill=(250, 204, 21, 245))
                dd.text((x, 24), w, font=f, fill=(15, 23, 42))
            else:
                dd.text((x, 25), w, font=f, fill=(250, 204, 21), stroke_width=6, stroke_fill=(15, 23, 42))
        else:
            if style == 'cinema_pill':
                dd.text((x, 24), w, font=f, fill=(248, 250, 252))
            elif style == 'highlighter':
                dd.text((x, 25), w, font=f, fill=INK)
            else:
                dd.text((x, 25), w, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(15, 23, 42))
        x += ww + sp
    if scale < 1:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    a = np.asarray(im).copy()
    _subcache[key] = a
    return a


# =========================================================== khung cố định
def _icon(kind, size=96, color=RED):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=(255, 255, 255, 255), outline=(226, 220, 208), width=3)
    c, r = size / 2, size * 0.26
    if kind == 'tim':
        d.ellipse((c - r, c - r * 0.75, c, c + r * 0.25), fill=color); d.ellipse((c, c - r * 0.75, c + r, c + r * 0.25), fill=color)
        d.polygon([(c - r * 0.97, c - r * 0.1), (c + r * 0.97, c - r * 0.1), (c, c + r * 1.05)], fill=color)
    elif kind == 'luu':
        d.polygon([(c - r * 0.7, c - r), (c + r * 0.7, c - r), (c + r * 0.7, c + r), (c, c + r * 0.45), (c - r * 0.7, c + r)], fill=OR)
    elif kind == 'chiase':
        d.polygon([(c + r, c - r * 0.1), (c + r * 0.1, c - r * 0.9), (c + r * 0.1, c + r * 0.7)], fill=BLUE)
        d.line([(c + r * 0.2, c - r * 0.1), (c - r * 0.3, c - r * 0.05), (c - r * 0.8, c + r * 0.5), (c - r * 0.9, c + r)], fill=BLUE, width=int(size * 0.09), joint='curve')
    else:                                                      # theo dõi: người + dấu cộng
        d.ellipse((c - r * 0.9, c - r * 0.95, c - r * 0.1, c - r * 0.15), fill=INK)
        d.pieslice((c - r * 1.3, c - r * 0.05, c + r * 0.3, c + r * 1.55), 180, 360, fill=INK)
        d.rectangle((c + r * 0.35, c - r * 0.12, c + r * 1.15, c + r * 0.12), fill=RED)
        d.rectangle((c + r * 0.62, c - r * 0.4, c + r * 0.88, c + r * 0.4), fill=RED)
    return im


def pop_sound(sr, k):
    """Âm bật biểu tượng sạch kiểu studio (VideoPaint ui_glass_tick / kpi_chime_soft)."""
    return (SFX.synth('ui_glass_tick' if k < 3 else 'kpi_chime_soft', sr) * 0.45).astype(np.float32)


def whoosh(sr, dur=0.55):
    """Tiếng chuyển cảnh ấm kiểu điện ảnh (VideoPaint cinema_whoosh)."""
    return (SFX.synth('cinema_whoosh', sr) * 0.42).astype(np.float32)


# =========================================================== nhạc nền
def music_bed(key, voice, sr, vol=50):
    """Nhạc nền đủ dài bằng voice, nhỏ dần khi có lời (ducking), vào/ra êm.
    vol 0..100: 50 = nhạc nhỏ hơn giọng khoảng 17 dB (chuẩn video nói)."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'nhac')
    path = None
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if os.path.splitext(f)[0] == key and not f.startswith(('.', '_')):
            path = os.path.join(folder, f); break
    if not path:
        log('Không thấy nhạc', key); return None
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'], capture_output=True).stdout
    m = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if len(m) < sr:
        return None
    n = len(voice)
    tu_soan = False
    try:
        ds_path = os.path.join(folder, '_danh_sach.json')
        meta_nhac = json.load(open(ds_path, encoding='utf-8')) if os.path.exists(ds_path) else {}
        tu_soan = bool(meta_nhac.get(key, {}).get('tu_soan'))
    except Exception:
        tu_soan = key in ('nhe_nhang', 'tuoi_sang', 'tram_lang', 'kich_tinh', 'cong_nghe', 'hao_hung')
    if tu_soan:                                                    # vòng lặp liền mạch sẵn (cả 14 bài studio)
        reps = n // len(m) + 1
        bed = np.tile(m, reps)[:n]
    else:                                                          # nhạc tải lên: nối vòng có đan chéo 1,5 giây
        xf = int(1.5 * sr); bed = m.copy()
        while len(bed) < n:
            r = np.linspace(0, 1, xf, dtype=np.float32)
            bed = np.concatenate([bed[:-xf], bed[-xf:] * (1 - r) + m[:xf] * r, m[xf:]])
        bed = bed[:n]
    fi, fo = int(0.8 * sr), int(2.2 * sr)
    bed[:fi] *= np.linspace(0, 1, fi); bed[-fo:] *= np.linspace(1, 0, fo)
    # độ to: so với giọng đọc (đo trên đoạn có lời)
    def _moving_avg(arr, w):
        w = max(1, int(w))
        if w <= 1 or len(arr) == 0:
            return arr.copy()
        left = w // 2
        right = w - 1 - left
        padded = np.pad(arr.astype(np.float64), (left, right), mode='constant')
        cs = np.cumsum(np.insert(padded, 0, 0.0))
        return ((cs[w:] - cs[:-w]) / w).astype(np.float32)

    win = int(0.05 * sr)
    env = np.sqrt(np.maximum(0.0, _moving_avg(voice ** 2, win)))
    act = env > 0.02
    v_rms = float(np.sqrt((voice[act] ** 2).mean())) if act.any() else 0.1
    m_rms = float(np.sqrt((bed[bed != 0] ** 2).mean())) + 1e-9
    rel_db = -17 + (float(vol) - 50) * 0.24
    bed *= v_rms * 10 ** (rel_db / 20) / m_rms
    # nhỏ nhạc khi đang nói (khoảng 6 dB), lên lại từ từ trong khoảng lặng
    a = np.clip(env / 0.04, 0, 1)
    k = int(0.35 * sr)
    a = _moving_avg(a, k)
    bed *= 1 - 0.5 * np.clip(a * 1.6, 0, 1)
    return bed.astype(np.float32)


ICONS = ['tim', 'luu', 'chiase', 'theodoi']
MIX = [None]
VOICE_ONLY = [None]
POP0, POPD = 0.35, 0.34                                            # biểu tượng đầu bật sau 0.35s, cách nhau 0.34s


def draw_icons(fr, dt, size=150):
    """Vẽ 4 biểu tượng tim / lưu / chia sẻ / theo dõi bật lần lượt (dt = giây kể từ lúc bắt đầu đoạn cuối)."""
    gap = 70
    tw = len(ICONS) * size + (len(ICONS) - 1) * gap
    x0, cy = (W - tw) // 2, 1250
    for i, k in enumerate(ICONS):
        u = dt - (POP0 + i * POPD)
        if u <= 0:
            continue
        sc = 1.18 * ease(u / 0.16) if u < 0.16 else 1.18 - 0.18 * ease((u - 0.16) / 0.14) if u < 0.3 else 1.0
        if sc <= 0.05:
            continue
        key = (k, int(sc * 100))
        im = _ICON_CACHE.get(key)
        if im is None:
            big = _icon(k, size * 2)
            sh = Image.new('RGBA', (size * 2 + 40, size * 2 + 40), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse((20, 30, size * 2 + 20, size * 2 + 30), fill=(0, 0, 0, 60))
            sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(big, (20, 20))
            s2 = max(8, int((size + 20) * sc))
            im = np.asarray(sh.resize((s2, s2), Image.LANCZOS)).copy()
            _ICON_CACHE[key] = im
        cx = x0 + i * (size + gap) + size // 2
        over(fr, im, cx - im.shape[1] // 2, cy - im.shape[0] // 2)


_ICON_CACHE = {}


def top_band(brand_label='AI VIDEO STUDIO PRO'):
    bh = 195
    band = np.zeros((bh, W, 4), np.uint8); band[:, :, :3] = PAPER
    al = np.ones(bh, np.float32); al[138:] = np.linspace(1, 0, bh - 138)
    band[:, :, 3] = (al[:, None] * 255).astype(np.uint8)
    im = Image.fromarray(band)
    logo = Image.open(A + 'logo.png').convert('RGBA'); logo.thumbnail((260, 82))
    if ACTIVE_THEME['dark']:
        pad = 10
        bg = Image.new('RGBA', (logo.width + pad * 2, logo.height + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle((0, 0, bg.width - 1, bg.height - 1), radius=16, fill=(255, 255, 255, 240))
        bg.alpha_composite(logo, (pad, pad))
        im.alpha_composite(bg, (48, 42))
    else:
        im.alpha_composite(logo, (52, 50))
    lbl = _trim_words(brand_label, 30).upper()
    if lbl:
        d = ImageDraw.Draw(im)
        fs = 28
        f = F(fs, 'Bold')
        tw = d.textlength(lbl, font=f)
        max_pill_w = W - 52 - 340
        while tw + 48 > max_pill_w and fs > 18:
            fs -= 2
            f = F(fs, 'Bold')
            tw = d.textlength(lbl, font=f)
        x1 = W - 52
        x0 = max(340, x1 - tw - 48)
        d.rounded_rectangle((x0, 62, x1, 118), radius=28, fill=BLUE)
        d.text((x0 + 24, 90 - fs * 0.62), lbl, font=f, fill=(15, 23, 42) if ACTIVE_THEME['dark'] else 'white')
    return np.asarray(im).copy()


def bottom_band():
    band = np.zeros((560, W, 4), np.uint8); band[:, :, :3] = PAPER
    al = np.ones(560, np.float32); al[:90] = np.linspace(0, 1, 90)
    band[:, :, 3] = (al[:, None] * 255).astype(np.uint8)
    return band


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


# =========================================================== chương = một tấm bảng
class Chapter:
    def __init__(self, blocks, first, last):
        self.blocks = blocks
        n = len(blocks)
        self.cols = COLS if n > 4 else 2
        self.rows = math.ceil(n / self.cols)
        self.snake = []
        for i in range(n):
            r, c = divmod(i, self.cols)
            self.snake.append((r, c if r % 2 == 0 else self.cols - 1 - c))
        self.BW = CW * self.cols + GX * (self.cols - 1)
        self.BH = CH * self.rows + GY * (self.rows - 1)
        self.first, self.last = first, last
        self.pad = 450
        self.board = paper(self.BW + 2 * self.pad, self.BH + 2 * self.pad, seed=len(blocks) + 3)
        self.items, self.focus, self.conns = [], {}, {}

    def origin(self, k):
        r, c = self.snake[k]
        return c * (CW + GX), r * (CH + GY)

    def center(self, k):
        ox, oy = self.origin(k)
        return ox + CW / 2, oy + CH / 2

    def build(self, n_color):
        self.cells = []
        self.cell_bounds = {}
        for k, b in enumerate(self.blocks):
            ox, oy = self.origin(k)
            col = (self.first and k == 0) or (k in n_color)
            items, fb, ft = build_cell(b, k, ox, oy, col)
            self.cells.append(items)
            self.focus[k] = (fb, ft)
            if items:
                ax0 = min(it.x for it in items)
                ay0 = min(it.y for it in items)
                ax1 = max(it.x + it.layer.shape[1] for it in items)
                ay1 = max(it.y + it.layer.shape[0] for it in items)
                self.cell_bounds[k] = (ax0, ay0, ax1, ay1)
            else:
                self.cell_bounds[k] = (ox, oy, ox + CW, oy + CH)
            if k > 0:
                (r0, c0), (r1, c1) = self.snake[k - 1], self.snake[k]
                px, py = self.origin(k - 1)
                if r0 == r1:
                    y = py + 330
                    a = (px + CW - 60, y, ox + 60, y) if c1 > c0 else (px + 60, y, ox + CW - 60, y)
                else:
                    x = px + CW // 2 + (300 if c0 == self.cols - 1 else -300)
                    a = (x, py + CH - 30, x, oy + 40)
                self.conns[k] = arrow(*a)
        self.all = [it for c in self.cells for it in c] + list(self.conns.values())

    def _safe_camera(self, k, target_x, target_y, desired_scale):
        """Khóa góc máy sao cho TOÀN BỘ hình vẽ + chữ của ô k nằm gọn 100% trong vùng nhìn an toàn."""
        ax0, ay0, ax1, ay1 = self.cell_bounds.get(k, (*self.origin(k), self.origin(k)[0] + CW, self.origin(k)[1] + CH))
        aw = max(1.0, float(ax1 - ax0))
        ah = max(1.0, float(ay1 - ay0))
        acx = (ax0 + ax1) / 2.0
        acy = (ay0 + ay1) / 2.0
        safe_w = W - 2 * SAFE_MARGIN_X
        safe_h = SAFE_BOT - SAFE_TOP
        s_fit = min((safe_w - 20.0) / aw, (safe_h - 24.0) / ah)
        s = min(float(desired_scale), s_fit)
        s = max(0.5, s)
        # Giới hạn cx, cy để cả 4 biên (ax0, ax1, ay0, ay1) không bao giờ vượt ra ngoài vùng an toàn
        cx_lo = ax1 - (W - SAFE_MARGIN_X - SCX) / s
        cx_hi = ax0 + (SCX - SAFE_MARGIN_X) / s
        cy_lo = ay1 - (SAFE_BOT - 12 - SCY) / s
        cy_hi = ay0 + (SCY - SAFE_TOP - 12) / s
        cx = acx if cx_lo > cx_hi else min(max(float(target_x), cx_lo), cx_hi)
        cy = acy if cy_lo > cy_hi else min(max(float(target_y), cy_lo), cy_hi)
        return (cx, cy, s)

    def schedule(self, times):
        """times[k] = (bắt đầu nói, hết nói) của ô k. Gán thời gian cho từng nét + sự kiện phóng to an toàn."""
        self.starts, self.ends = [], []
        n = len(self.blocks)
        for k in range(n):
            if k == 0:
                self.starts.append(self.t_begin)
            elif self.blocks[k]['cta']:
                self.starts.append(times[k][0] - 0.55)
            else:
                self.starts.append(times[k][0] - 0.45)
        for k in range(n):
            if k + 1 < n and not self.blocks[k + 1]['cta']:
                self.ends.append(self.starts[k + 1])
            else:
                self.ends.append(times[k][1] + 0.35)
        self.fev = {}
        for k, items in enumerate(self.cells):
            hook = self.first and k == 0
            if hook:                                            # chữ ô đầu hiện sẵn: giữ người xem từ giây đầu
                txt = [it for it in items[1:] if it.kind == 'line' and it.weight > 0.31 and it.layer.shape[0] > 60 and it.hand]
                for it in txt:
                    it.t0 = it.t1 = -1.0
                draw = [it for it in items if it not in txt]
                win0, win1 = self.starts[0] + 0.05, self.ends[0] - 0.4
            else:
                draw = items
                win0, win1 = self.starts[k] + (0.5 if k > 0 else 0.15), self.ends[k] - 0.3
                if k in self.conns:
                    c = self.conns[k]; c.t0, c.t1 = self.starts[k] + 0.05, self.starts[k] + 0.45
            tot = sum(it.weight for it in draw) or 1
            span = max(0.8, win1 - win0)
            rate = min(1.0, span / (tot * 0.92)) * 0.92
            t = win0
            for it in draw:
                d = it.weight * rate
                it.t0, it.t1 = t, t + d
                t += d
            fb, ft = self.focus[k]
            if ft and not self.blocks[k]['cta']:
                x0 = min(i.x for i in fb); y0 = min(i.y for i in fb)
                x1 = max(i.x + i.layer.shape[1] for i in fb); y1 = max(i.y + i.layer.shape[0] for i in fb)
                ax0, ay0, ax1, ay1 = self.cell_bounds[k]
                acx, acy = (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0
                tx = 0.35 * ((x0 + x1) / 2.0) + 0.65 * acx
                ty = 0.35 * ((y0 + y1) / 2.0) + 0.65 * acy
                fx, fy, fs = self._safe_camera(k, tx, ty, 1.12)
                f0 = max(0.0, min(i.t0 for i in ft)) - 0.15
                f1 = min(max(i.t1 for i in ft) + 0.9, self.ends[k] - 0.45)
                if f1 - f0 > 0.6:
                    self.fev[k] = (f0, f1, fx, fy, fs)
        self.s_full = min((W - 80) / self.BW, (SAFE_BOT - SAFE_TOP - 40) / self.BH)
        for it in self.all:
            if it.t0 < 0:
                over(self.board, it.layer, it.x + self.pad, it.y + self.pad); it.baked = True

    def _cell_base(self, k, s_des=0.93):
        ax0, ay0, ax1, ay1 = self.cell_bounds[k]
        return self._safe_camera(k, (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0, s_des)

    def camera(self, t):
        full = (self.BW / 2, self.BH / 2, self.s_full)
        n = len(self.blocks)
        cta = self.blocks[-1]['cta']
        last_main = n - 2 if cta else n - 1
        if cta and self.starts[n - 1] - 0.0 <= t:                   # ô kết: vào viết lời kêu gọi rồi giữ rõ hotline
            zin = self.starts[n - 1]
            cp = self._cell_base(n - 1, 0.95)
            if t < zin + 0.55:
                return lerp(full, cp, ease((t - zin) / 0.55))
            return cp
        if t >= self.ends[last_main]:
            zout = self.ends[last_main]
            return lerp(self._cell_base(last_main, 0.97), full, ease((t - zout) / 1.1))
        k = max(i for i, s in enumerate(self.starts) if s <= t + 1e-6)
        dur = max(0.5, self.ends[k] - self.starts[k])
        u = min(1.0, max(0.0, (t - self.starts[k]) / dur))
        # Subtle cubic micro-push during cell draw/hold for living studio framing
        eu = u * u * (3.0 - 2.0 * u)
        p0 = self._cell_base(k, 0.935)
        p1 = self._cell_base(k, 0.950)
        c_base = lerp(p0, p1, eu)
        dx = 18.0 * math.sin(u * math.pi * 2.0)
        dy = 12.0 * math.sin(u * math.pi * 1.5)
        c = self._safe_camera(k, c_base[0] + dx, c_base[1] + dy, c_base[2])
        travel_dur = 0.55
        if k > 0 and t < self.starts[k] + travel_dur:
            # Parabolic zoom-out-then-zoom-in glide arc with quintic smoothstep
            tu = min(1.0, max(0.0, (t - self.starts[k]) / travel_dur))
            qs = tu * tu * tu * (tu * (tu * 6.0 - 15.0) + 10.0)
            prev_c = self._cell_base(k - 1, 0.950)
            gx = prev_c[0] + (c[0] - prev_c[0]) * qs
            gy = prev_c[1] + (c[1] - prev_c[1]) * qs
            base_z = prev_c[2] + (c[2] - prev_c[2]) * qs
            arc_dip = 0.095 * math.sin(tu * math.pi)
            gz = max(self.s_full * 0.95, base_z * (1.0 - arc_dip))
            return (gx, gy, gz)
        fe = self.fev.get(k)
        if fe:
            f0, f1, fx, fy, fs = fe
            if f0 <= t <= f1 + 0.4:
                w = 1 - (1 - min(1.0, (t - f0) / 0.32)) ** 3
                if t > f1:
                    w *= 1 - ease((t - f1) / 0.4)
                c = lerp(c, (fx, fy, fs), w)
        return c

    def frame(self, t):
        """Trả về (khung hình RGB, vị trí tay hoặc None) — tối ưu cắt ROI viewport, không copy cả bảng 25MB."""
        for it in self.all:
            if not it.baked and it.t1 <= t and it.t0 >= 0:
                over(self.board, it.layer, it.x + self.pad, it.y + self.pad); it.baked = True
        active = [it for it in self.all if not it.baked and it.t0 <= t < it.t1]
        cx, cy, s = self.camera(t)
        pad = self.pad
        if abs(s - 1.0) < 1e-4:
            x0, y0 = int(cx - SCX), int(cy - SCY)
            fr = np.full((H, W, 3), PAPER, np.uint8)
            sx0, sy0 = max(-pad, x0), max(-pad, y0)
            sx1, sy1 = min(self.BW + pad, x0 + W), min(self.BH + pad, y0 + H)
            if sx1 > sx0 and sy1 > sy0:
                fr[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = self.board[sy0 + pad:sy1 + pad, sx0 + pad:sx1 + pad]
            for it in active:
                p = (t - it.t0) / max(1e-3, it.t1 - it.t0)
                over(fr, it.part(p), it.x - x0, it.y - y0)
        else:
            rx0 = max(-pad, int(cx - SCX / s) - 4)
            ry0 = max(-pad, int(cy - SCY / s) - 4)
            rx1 = min(self.BW + pad, int(cx + (W - SCX) / s) + 4)
            ry1 = min(self.BH + pad, int(cy + (H - SCY) / s) + 4)
            if rx1 <= rx0 or ry1 <= ry0:
                fr = np.full((H, W, 3), PAPER, np.uint8)
            else:
                roi_src = self.board[ry0 + pad:ry1 + pad, rx0 + pad:rx1 + pad]
                vis = [
                    it for it in active
                    if it.x + it.layer.shape[1] > rx0 and it.x < rx1
                    and it.y + it.layer.shape[0] > ry0 and it.y < ry1
                ]
                if vis:
                    roi = roi_src.copy()
                    for it in vis:
                        p = (t - it.t0) / max(1e-3, it.t1 - it.t0)
                        over(roi, it.part(p), it.x - rx0, it.y - ry0)
                else:
                    roi = roi_src
                M = np.float32([[s, 0, SCX - (cx - rx0) * s], [0, s, SCY - (cy - ry0) * s]])
                fr = cv2.warpAffine(roi, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR,
                                    borderMode=cv2.BORDER_CONSTANT, borderValue=PAPER)
        hand = None
        if s >= 0.80:
            for it in active:
                if it.hand:
                    p = (t - it.t0) / max(1e-3, it.t1 - it.t0)
                    px, py = stroke.pen_at(it.pen, p)
                    lift = stroke.pen_lift(it.pen, p) if it.kind == 'color' else 0.0
                    hand = (it.kind, SCX + (it.x + px - cx) * s, SCY + (it.y + py - cy) * s, lift)
        return fr, hand


# =========================================================== ảnh bìa cho TikTok / Reels / Shorts
def make_cover(
    b,
    title,
    outpath,
    brand_label='AI VIDEO STUDIO PRO',
    show_brand=True,
    script='',
    watermark=None,
    hero_frame=None,
):
    """Ảnh bìa chuyên nghiệp chuẩn biên tập cho TikTok / Reels / Shorts (vùng an toàn 3:4)."""
    import thumbnail_pro as TH
    hero_im = None
    if b.get('image') and b['image'] != 'logo' and not str(b['image']).startswith('@'):
        try:
            if b['image'].startswith('comp/') or SC.has_component(b['image']):
                pic = SC.render_component(b['image'], size=820).convert('RGBA')
            else:
                pic = Image.open(A + (b['image'] if b['image'].startswith('truong/') else 'kho/' + b['image'] + '.png')).convert('RGBA')
            bg = Image.new('RGBA', (max(760, pic.width + 64), max(620, pic.height + 64)), (255, 252, 246, 255))
            bg.alpha_composite(pic, ((bg.width - pic.width) // 2, (bg.height - pic.height) // 2))
            hero_im = bg.convert('RGB')
        except Exception:
            hero_im = None
    if hero_im is None and hero_frame is not None:
        hero_im = hero_frame
    hook_txt = (b.get('say') or '').strip() if not script else ''
    return TH.generate_pro_thumbnail(
        hero_im,
        outpath,
        engine='vetay',
        title=title or b.get('big') or 'Giải thích nhanh',
        script=script or b.get('say') or '',
        hook=hook_txt,
        width=W,
        height=H,
        show_brand=show_brand,
        brand_label=brand_label,
        watermark=watermark,
    )


# =========================================================== tự kiểm tra video sau khi làm
def qa_check(job, blocks, chapters, timeline, out_mp4, total, sr, tail):
    """Trả về danh sách lỗi/lưu ý (rỗng = ổn)."""
    out = []
    # 1) khoảng lặng: đoạn không có lời quá dài (trừ phần kết), và đoạn im hẳn (kể cả nhạc)
    try:
        v = VOICE_ONLY[0]; m = MIX[0]
        win = int(0.05 * sr)
        def gaps(x, thr, min_len):
            e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode='same'))
            quiet = e < thr
            res, i, n = [], int(LEAD * sr), int((total - tail) * sr)
            while i < n:
                if quiet[i]:
                    j = i
                    while j < n and quiet[j]:
                        j += 1
                    if (j - i) / sr >= min_len:
                        res.append((i / sr, j / sr))
                    i = j
                else:
                    i += 1
            return res
        for a, b in gaps(m, 0.003, 1.0):
            out.append(f'Im lặng hoàn toàn {b - a:.1f} giây ở giây {a:.0f}. Nên bật nhạc nền hoặc kiểm tra lại.')
        speech = [(a, b) for a, b in gaps(v, 0.01, 2.4)]
        for a, b in speech:
            out.append(f'Không có lời đọc {b - a:.1f} giây ở giây {a:.0f}.')
    except Exception as e:
        log('Không kiểm được âm thanh:', e)
    # 2) chữ / hình tràn khỏi ô
    for ch in chapters:
        for k, items in enumerate(ch.cells):
            ox, oy = ch.origin(k)
            for it in items:
                h, w = it.layer.shape[:2]
                if it.x < ox - 12 or it.y < oy - 12 or it.x + w > ox + CW + 12 or it.y + h > oy + CH + 12:
                    out.append(f'Ô "{ch.blocks[k]["big"]}": chữ hoặc hình bị tràn khỏi ô. Nên rút ngắn chữ.'); break
    # 3) hình lặp lại
    seen = {}
    for b in blocks:
        im = b.get('image') or ''
        if im and im != 'logo' and not im.startswith('@'):
            seen.setdefault(im, []).append(b['big'])
    for im, bs in seen.items():
        if len(bs) > 1:
            out.append(f'Hình "{im}" dùng {len(bs)} lần (ô: {", ".join(bs)}). Nên đổi hình cho đỡ lặp.')
    # 4) con số trên bảng không có trong phần KIỂM TRA nguồn (nếu kịch bản có phần này)
    raw = job.get('script', '')
    mk_ = re.search(r'(?m)^\s*(KIỂM TRA|KIEM TRA)\b(.*)', raw, re.S)
    if mk_:
        src = mk_.group(0)
        srcn = re.sub(r'[.,\s]', '', src)
        for b in blocks:
            if b['cta']:
                continue
            for num in re.findall(r'\d[\d.,]*', b['big'] + ' ' + b['small'] + ' ' + ' '.join(b.get('items') or [])):
                key = re.sub(r'[.,]', '', num)
                if len(key) >= 2 and key not in srcn:
                    out.append(f'Con số "{num}" (ô "{b["big"]}") không thấy trong phần KIỂM TRA nguồn. Kiểm tra lại trước khi đăng.')
    # 5) file video: đủ độ dài, có tiếng
    try:
        r = subprocess.run([FF, '-v', 'error', '-i', out_mp4, '-map', '0:a:0', '-f', 'null', '-'], capture_output=True, text=True)
        info = subprocess.run([FF, '-i', out_mp4], capture_output=True, text=True).stderr
        md = re.search(r'Duration: (\d+):(\d+):([\d.]+)', info)
        dur = int(md.group(1)) * 3600 + int(md.group(2)) * 60 + float(md.group(3)) if md else 0
        if abs(dur - total) > 1.0:
            out.append(f'Video dài {dur:.1f} giây, lệch so với dự tính {total:.1f} giây.')
        if 'Audio' not in info:
            out.append('Video không có tiếng.')
        if r.returncode != 0 or r.stderr.strip():
            out.append('File video có lỗi khi đọc lại. Nên làm lại video.')
    except Exception as e:
        log('Không kiểm được file:', e)
    return out


def _expand_long_blocks(blocks):
    """Tự chia ô có lời thoại quá dài (>= 34 từ) thành 2–3 thẻ minh họa nối tiếp để video không bị đứng hình."""
    out = []
    for b in blocks:
        say = str(b.get('say') or '').strip()
        if b.get('cta') or b.get('kind') or len(say.split()) < 34:
            out.append(b)
            continue
        sents = [s.strip() for s in re.split(r'(?<=[.!?…])\s+', say) if s.strip()]
        if len(sents) < 2:
            sents = [s.strip() for s in re.split(r'(?<=[,;:])\s+', say) if s.strip()]
        if len(sents) < 2:
            out.append(b)
            continue
        target_chunks = 3 if len(say.split()) >= 58 and len(sents) >= 3 else 2
        chunks = []
        tot_w = len(say.split())
        per_w = tot_w / float(target_chunks)
        cur = []
        for s in sents:
            if cur and len(chunks) < target_chunks - 1 and len(' '.join(cur).split()) >= per_w * 0.78:
                chunks.append(' '.join(cur).strip())
                cur = [s]
            else:
                cur.append(s)
        if cur:
            chunks.append(' '.join(cur).strip())
        if len(chunks) < 2:
            out.append(b)
            continue
        b0 = dict(b)
        b0['say'] = chunks[0]
        out.append(b0)
        for ch_txt in chunks[1:]:
            head_clause = re.split(r'[,.;:!?…]', ch_txt)[0].strip()
            out.append({
                'big': _trim_words(head_clause or ch_txt, 26),
                'small': '',
                'num': None,
                'img': None,
                'cta': False,
                'say': ch_txt,
            })
    return out


# =========================================================== chính
def make(job, outdir):
    job = IO.normalize_job(job, 'vetay')
    os.makedirs(outdir, exist_ok=True)
    work = os.path.join(outdir, 'tmp'); os.makedirs(work, exist_ok=True)
    TEMPLATE_ID[0] = str(job.get('template_id') or 'classic_whiteboard')
    is_sketch_cards = TEMPLATE_ID[0] in (
        'creative/sketch-cards-explainer',
        'creative/editorial-mindmap',
        'creative/dark-chalk-explainer',
    )
    _SKETCH_HUD_CACHE.clear()
    if TEMPLATE_ID[0] == 'creative/sketch-cards-explainer':
        auto_paper = 'sketch_cream'
        auto_sub = 'clean_hand'
    elif TEMPLATE_ID[0] == 'creative/editorial-mindmap':
        auto_paper = 'kraft'
        auto_sub = 'highlighter'
    elif TEMPLATE_ID[0] == 'creative/dark-chalk-explainer':
        auto_paper = 'chalkboard'
        auto_sub = 'clean_stroke'
    else:
        auto_paper = job.get('paper_style', 'paper')
        auto_sub = str(job.get('sub_style') or 'cinema_pill')
    apply_theme(auto_paper)
    PAINTER_MODE[0] = 'classic' if job.get('painter_mode') == 'classic' else 'vp3stage'
    look = str(job.get('look') or 'studio_paint')
    transition = str(job.get('transition') or 'auto')
    sub_style = auto_sub
    studio_fx = job.get('studio_fx', True) is not False
    show_brand = (False if is_sketch_cards else job.get('show_brand', True) is not False)
    configure_viewport(show_brand)
    if is_sketch_cards:
        global SAFE_TOP, SCY
        SAFE_TOP = 282
        SCY = (SAFE_TOP + SAFE_BOT) // 2
    d = KB.parse(job.get('script', ''))
    blocks = [b for b in d['blocks'] if b['say'] or b['big']]
    if not blocks:
        raise RuntimeError('Kịch bản trống.')
    brand_name = (job.get('brand') or 'AI Video Studio Pro').strip() if show_brand else ''
    log(f'Theme giấy: {ACTIVE_THEME["style"]} | Chế độ vẽ: {PAINTER_MODE[0]} | Look: {look} | Trans: {transition} | Sub: {sub_style} | Hiện kênh: {show_brand}')
    has_cta = any(b['cta'] for b in blocks)
    if show_brand and not has_cta:
        blocks.append({'big': f'Inbox {brand_name}', 'small': '', 'num': None, 'img': 'logo', 'cta': True,
                       'say': f'Cần tư vấn, liên hệ {brand_name} nhé.'})
        has_cta = True
    if has_cta:
        cta = [b for b in blocks if b['cta']][-1]
        blocks = [b for b in blocks if not b['cta']] + [cta]       # ô kết luôn ở cuối
    blocks = _expand_long_blocks(blocks)
    used = []
    used_motifs = set()
    school = d.get('school') or job.get('school') or ''
    for b in blocks:
        b['image'] = 'logo' if b['cta'] else ('@' + b['kind'] if b.get('kind') else KB.pick_image(b, used, school, used_motifs=used_motifs))
        used.append(b['image'])
    if school:                                                     # ảnh thật chưa dùng: đặt vào các ô chưa có ảnh trường
        rest = [p['file'] for p in KB.school_photos(school).values() if p['file'] not in used and not p['logo']]
        end_idx = -1 if has_cta else len(blocks)
        if rest and not blocks[0].get('img') and not blocks[0].get('kind') and not blocks[0]['image'].startswith('truong/'):
            blocks[0]['image'] = rest.pop(0)                       # mở đầu bằng ảnh thật của trường
        for i, b in enumerate(blocks[1:end_idx], start=1):
            if not rest:
                break
            if not b.get('img') and not b.get('kind') and not b['image'].startswith('truong/') and i % 3 == 1:
                b['image'] = rest.pop(0)
    log('Số ô:', len(blocks))
    # ---- giọng đọc
    phone = (job['phone'] if 'phone' in job else DEFAULT_PHONE).strip() if show_brand else ''
    want_cta = bool(job.get('cta', True)) and show_brand
    last = blocks[-1]
    if has_cta and (want_cta or phone):                            # ô kết luôn: thương hiệu + hotline
        if not re.match(r'(?i)\s*(bình luận|comment)\s+\S', last['big']) and 'inbox' in last['big'].lower():
            last['big'] = f'Liên hệ {brand_name}'
        last['small'] = phone or last['small']
    if has_cta and want_cta:                                       # tự thêm lời nhắc thả tim / lưu / theo dõi nếu chưa có
        low = last['say'].lower()
        if 'theo dõi' not in low and 'thả tim' not in low:
            last['say'] = last['say'].rstrip() + ' Thả tim, lưu video và theo dõi kênh để biết thêm nhiều thông tin hữu ích nhé.'
    import giong_tu_nhien as GTN
    chosen_voice = (job.get('voice') or '').strip() or d.get('voice') or 'vina:Hải Đăng'
    acting_style = str(job.get('voice_style') or 'storyteller_pro').strip()
    custom_el = str(job.get('elevenlabs_voice_id') or '').strip()
    emo_list = ['neutral'] * len(blocks)
    keep_tags = str(chosen_voice).startswith(('vina:', 'edge:', 'elevenlabs:'))
    say_txt = [clean_say(b['say'], keep_vina_tags=keep_tags) for b in blocks]
    wavs = tts_all(
        say_txt,
        chosen_voice,
        work,
        speed=float(job.get('toc_do') or 1.0),
        natural_master=job.get('tu_nhien', True),
        emotions=emo_list,
        acting_style=acting_style,
        custom_elevenlabs_id=custom_el,
        lock_tone=True,
    )
    clips = [trim(read_wav(w)) for w in wavs]
    # ---- chia chương
    main = blocks[:-1] if has_cta else blocks
    nch = max(1, math.ceil(len(main) / PER_CHAPTER))
    per = math.ceil(len(main) / nch) if main else 0
    chapters = []
    for c in range(nch):
        part = main[c * per:(c + 1) * per]
        if has_cta and c == nch - 1:
            part = part + [blocks[-1]]
        chapters.append(Chapter(part, c == 0, c == nch - 1))
    # ---- dòng thời gian âm thanh
    sr = 44100
    t = LEAD
    timeline = []                                                  # (block index, start, end)
    sfx = []
    flip_sfx = []
    marker_sfx = []
    bi = 0
    audio = [np.zeros(int(LEAD * sr), np.float32)]
    for ci, ch in enumerate(chapters):
        ch.t_begin = t - (LEAD if ci == 0 else 0.0)
        times = []
        for k, b in enumerate(ch.blocks):
            if b['cta'] and not is_sketch_cards:
                sfx.append(t)
                pad = np.zeros(int(OVERVIEW * sr), np.float32); audio.append(pad); t += OVERVIEW
            elif PAINTER_MODE[0] == 'vp3stage' and b['big']:
                marker_sfx.append(t + 0.05)
            clip = clips[bi]
            times.append((t, t + len(clip) / sr))
            timeline.append((bi, t, t + len(clip) / sr))
            audio.append(clip); t += len(clip) / sr
            eff_gap = 0.16 if acting_style == 'storyteller_pro' else GAP
            audio.append(np.zeros(int(eff_gap * sr), np.float32)); t += eff_gap
            bi += 1
        if not ch.last:
            sfx.append(t)                                          # lùi máy ra
            flip_sfx.append(t + OVERVIEW + 0.45 - 0.55)            # tiếng lật giấy sang bảng mới
            audio.append(np.zeros(int((OVERVIEW + 0.45) * sr), np.float32)); t += OVERVIEW + 0.45
        ch.times = times
        ch.t_end = t
        log(f'Chương {ci + 1}: {ch.t_begin:.1f}s → {t:.1f}s')
    TAIL = 0.2 + POP0 + 3 * POPD + 1.3 if want_cta else 1.4       # đủ chỗ cho 4 biểu tượng bật ra
    t_icons = t + 0.2                                              # ngay sau câu kêu gọi
    total = t + TAIL
    tail = np.zeros(int(TAIL * sr), np.float32)
    if want_cta:
        for i in range(len(ICONS)):
            a0 = int((0.2 + POP0 + i * POPD) * sr); snd = pop_sound(sr, i)
            tail[a0:a0 + len(snd)] += snd[:len(tail) - a0]
    audio.append(tail)
    mix = np.concatenate(audio)
    for st in sfx:                                                 # tiếng vút nhẹ lấp khoảng lặng khi lùi máy
        a0 = max(0, int(st * sr)); w_ = whoosh(sr)[:max(0, len(mix) - a0)]
        mix[a0:a0 + len(w_)] += w_
    for st in flip_sfx:                                            # tiếng lật giấy crisp sang chương mới
        a0 = max(0, int(st * sr)); w_ = (SFX.synth('paper_crisp_flip', sr) * 0.40)[:max(0, len(mix) - a0)]
        mix[a0:a0 + len(w_)] += w_
    for st in marker_sfx:                                          # tiếng quét bút dạ quang VideoPaint
        a0 = max(0, int(st * sr)); w_ = (SFX.synth('marker_swipe', sr) * 0.26)[:max(0, len(mix) - a0)]
        mix[a0:a0 + len(w_)] += w_
    VOICE_ONLY[0] = mix.copy()
    nhac = job.get('nhac', 'nhe_nhang')
    if nhac and nhac != 'tat':
        bed = music_bed(nhac, mix.copy(), sr, job.get('nhac_vol', 50))
        if bed is not None:
            mix = mix + bed
            log('Nhạc nền:', nhac, 'âm lượng', job.get('nhac_vol', 50))
    mix = IO.sanitize_pcm(mix, sr=sr, peak_ceiling=0.92, fade_ms=6.0)
    MIX[0] = mix
    pcm = (mix.clip(-1, 1) * 32767).astype(np.int16)
    voice_wav = os.path.join(work, 'voice.wav')
    with wave.open(voice_wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    # ---- dựng bảng
    for ci, ch in enumerate(chapters):
        log('Chương', ci + 1, ':', len(ch.blocks), 'ô')
        n = len(ch.blocks)
        colored = {n - 2} if ch.last and n >= 3 else set()
        if job.get('mau') == 'het':                                # tô màu tất cả các ô (trừ ô kết)
            colored = {k for k, b in enumerate(ch.blocks) if not b['cta']}
        ch.build(colored)
        ch.schedule(ch.times)
    # ---- phụ đề: từng cụm, chia thời gian theo độ dài chữ
    subs = []
    for bi_, s0, s1 in timeline:
        chunks = sub_chunks(blocks[bi_]['say'])
        lens = [sum(len(w) + 1 for w in c) for c in chunks]
        tot = sum(lens) or 1
        tt = s0
        for c, ln in zip(chunks, lens):
            d_ = (s1 - s0) * ln / tot
            subs.append((tt, tt + d_, c))
            tt += d_

    def sub_at(tm):
        for i, (a, b_, words) in enumerate(subs):
            nxt = subs[i + 1][0] if i + 1 < len(subs) else total
            if a - 0.05 <= tm < min(nxt, b_ + 0.35):
                wi = min(len(words) - 1, int((tm - a) / max(0.01, b_ - a) * len(words)))
                return words, max(0, wi)
        return None

    # ---- ghi video
    TB = top_band(brand_name) if show_brand else None
    BB = bottom_band()
    HAND, HAND_C = load_hand('hand'), load_hand('hand_to')
    out_mp4 = os.path.join(outdir, 'video.mp4')
    wm_png_tmp = os.path.join(outdir, '_wm_overlay.png')
    wm_info = IO.prepare_watermark_overlay(job.get('watermark'), W, H, wm_png_tmp)
    extra_wm_in, filter_wm_args = IO.ffmpeg_wm_filter(wm_info, video_idx=0, wm_idx=2, audio_idx=1)
    n = int(total * FPS)
    ff = subprocess.Popen([FF, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-i', voice_wav, *extra_wm_in,
                           *filter_wm_args,
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                           '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-preset', 'ultrafast', '-crf', '21',
                           '-ar', str(IO.BROADCAST_SR), '-ac', str(IO.BROADCAST_AUDIO_CHANNELS),
                           '-c:a', 'aac', '-b:a', IO.BROADCAST_AUDIO_BITRATE,
                           '-af', f'alimiter=limit=0.95,loudnorm=I={IO.BROADCAST_LUFS:.1f}:TP={IO.BROADCAST_TP:.1f}:LRA={IO.BROADCAST_LRA:.1f}',
                           '-shortest', '-movflags', '+faststart', out_mp4], stdin=subprocess.PIPE)
    only = job.get('_frames')
    cover = None
    for fi in ([x if x >= 0 else n + x for x in only] if only else range(n)):
        tm = fi / FPS
        ci = max(i for i, ch in enumerate(chapters) if ch.t_begin <= tm + 1e-6)
        ch = chapters[ci]
        fr, hand = ch.frame(tm)
        if ci + 1 < len(chapters) and tm > ch.t_end - 0.55:        # chuyển bảng chuẩn VideoPaint (xoay 4 kiểu mượt, không lặp)
            u_raw = min(1.0, max(0.0, (tm - (ch.t_end - 0.55)) / 0.55))
            u = ease(u_raw)
            mid_g = math.sin(math.pi * u_raw)
            nx_, _ = chapters[ci + 1].frame(chapters[ci + 1].t_begin)
            auto_pool = ('paper_flip', 'whip_pan', 'shutter_wipe', 'cinema_fade')
            tkind = auto_pool[ci % len(auto_pool)] if transition == 'auto' else transition
            if tkind == 'cinema_fade':
                sc_in = 1.0 + (1.0 - u) * 0.025
                if sc_in > 1.001:
                    nw, nh = int(W * sc_in), int(H * sc_in)
                    nz = cv2.resize(nx_, (nw, nh), interpolation=cv2.INTER_LINEAR)
                    ox, oy = (nw - W) // 2, (nh - H) // 2
                    nx_ = nz[oy:oy + H, ox:ox + W]
                fr = cv2.addWeighted(fr, 1.0 - u, nx_, u, 0.0)
            elif tkind == 'shutter_wipe':
                yy, xx = np.ogrid[:H, :W]
                edge = (xx * 0.92 + yy * 0.14) / (W * 0.92 + H * 0.14)
                mask = np.clip((u * 1.16 - 0.08 - edge) / 0.08 + 0.5, 0.0, 1.0).astype(np.float32)
                fr = (fr.astype(np.float32) * (1.0 - mask[:, :, None]) + nx_.astype(np.float32) * mask[:, :, None]).astype(np.uint8)
            elif tkind == 'whip_pan':
                off = int(W * u)
                if 0 < off < W:
                    base = np.concatenate([fr[:, off:], nx_[:, :off]], axis=1)
                    kw = max(3, int(25 * mid_g) | 1)
                    k_h = np.zeros((1, kw), dtype=np.float32); k_h[0, :] = 1.0 / kw
                    fr = cv2.filter2D(base, -1, k_h)
            else:
                # paper_flip với bóng đổ cong mềm + ánh highlight mép giấy
                off = int(W * u)
                if 0 < off < W:
                    fr = np.concatenate([fr[:, off:], nx_[:, :off]], axis=1)
                    seam = W - off
                    sw0, sw1 = max(0, seam - 60), min(W, seam)
                    if sw1 > sw0:
                        t_l = np.linspace(0.0, 1.0, sw1 - sw0, dtype=np.float32)
                        dark = (0.36 * mid_g * (t_l ** 1.6))[None, :, None]
                        fr[:, sw0:sw1] = (fr[:, sw0:sw1].astype(np.float32) * (1.0 - dark)).astype(np.uint8)
                    hl0, hl1 = max(0, seam - 10), min(W, seam + 4)
                    if hl1 > hl0:
                        t_h = np.sin(np.linspace(0.0, math.pi, hl1 - hl0, dtype=np.float32))[None, :, None]
                        fr[:, hl0:hl1] = np.clip(fr[:, hl0:hl1].astype(np.float32) + 64.0 * mid_g * t_h, 0, 255).astype(np.uint8)
                    cs0, cs1 = seam, min(W, seam + 48)
                    if cs1 > cs0:
                        t_r = np.linspace(1.0, 0.0, cs1 - cs0, dtype=np.float32)
                        cast = (0.28 * mid_g * (t_r ** 1.4))[None, :, None]
                        fr[:, cs0:cs1] = (fr[:, cs0:cs1].astype(np.float32) * (1.0 - cast)).astype(np.uint8)
            hand = None
        if hand and studio_fx:
            VP.draw_contact_spark(fr, hand[1], hand[2], tm, color=OR if hand[0] == 'color' else (235, 195, 120))
        if hand:
            im, sh, tip = HAND if hand[0] != 'color' else HAND_C
            hx, hy = hand[1] - tip[0] + hand[3] * 16, hand[2] - tip[1] - hand[3] * 30
            over(fr, sh, int(hx + 22), int(hy + 30)); over(fr, im, int(hx), int(hy))
        if TB is not None and not is_sketch_cards:
            over(fr, TB, 0, 0)
        if is_sketch_cards:
            # Tìm ô hiện tại để hiển thị BƯỚC X / N + chấm tiến độ + tiêu đề gạch chân cong
            cur_bi = max((bi_ for bi_, s0_, _ in timeline if s0_ <= tm + 0.05), default=0)
            hud_arr = _sketch_top_hud(cur_bi, len(blocks), d.get('title') or blocks[cur_bi]['big'])
            over(fr, hud_arr, 0, 0)
        else:
            over(fr, BB, 0, 1360)
        if not is_sketch_cards:
            fr = VP.apply_cinema_grade(fr, look)
        s = sub_at(tm)
        if s:
            sb = subtitle_img(*s, style=sub_style)
            over(fr, sb, (W - sb.shape[1]) // 2 if is_sketch_cards else (520 - sb.shape[1] // 2), 1560 if is_sketch_cards else SUB_Y)
        if want_cta and tm > t_icons and not is_sketch_cards:                              # 4 biểu tượng bật lần lượt + tiếng tách
            draw_icons(fr, tm - t_icons)
        # Thanh tiến trình bo tròn hiện đại
        if not is_sketch_cards:
            cv2.line(fr, (86, 1606), (954, 1606), (226, 220, 210), 12, cv2.LINE_AA)
            cv2.line(fr, (86, 1606), (86 + max(12, int(868 * min(1, tm / total))), 1606), OR, 12, cv2.LINE_AA)
        if only:
            Image.fromarray(fr).resize((540, 960)).save(os.path.join(outdir, f'thu_{fi:05d}.jpg'), quality=85)
            continue
        ff.stdin.write(fr.tobytes())
        if cover is None and tm >= 2.6:
            cover = fr.copy()
        if fi % 300 == 0:
            log(f'Khung {fi}/{n}')
    ff.stdin.close(); ff.wait()
    title = d.get('title') or blocks[0]['big']
    try:
        make_cover(
            blocks[0],
            title,
            os.path.join(outdir, 'bia.jpg'),
            brand_name or 'AI VIDEO STUDIO PRO',
            show_brand=show_brand,
            script=job.get('script', ''),
            watermark=job.get('watermark'),
            hero_frame=cover,
        )
    except Exception as e:                                         # bìa lỗi: dùng khung hình trong video
        log('Không vẽ được bìa:', e)
        if cover is not None:
            Image.fromarray(cover).save(os.path.join(outdir, 'bia.jpg'), quality=88)
    kiem_tra = qa_check(job, blocks, chapters, timeline, out_mp4, total, sr, TAIL)
    slug = re.sub(r'[^a-z0-9]+', '-', KB.khong_dau(title)).strip('-')[:60] or 'video'
    if os.path.isfile(wm_png_tmp):
        try:
            os.remove(wm_png_tmp)
        except OSError:
            pass
    if (job.get('watermark') or {}).get('enabled') and not wm_info:
        IO.apply_video_watermark(out_mp4, job.get('watermark'), ff=FF, width=W, height=H)
    info = IO.build_standard_info(
        {'ok': True, 'file': f'{slug}.mp4', 'title': title, 'source': d.get('source', ''),
         'seconds': round(total, 1), 'cells': len(blocks), 'images': [b['image'] for b in blocks],
         'warnings': d['warnings'], 'voice': USED_VOICE[0] or job.get('voice') or 'auto:nam', 'voices': VOICES,
         'script': job.get('script', '')[:60000], 'kiem_tra': kiem_tra, 'nhac': job.get('nhac', 'nhe_nhang')},
        engine='vetay', job=job, out_mp4_path=out_mp4, expected_w=W, expected_h=H,
    )
    json.dump(info, open(os.path.join(outdir, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    log('Xong', info)
    return info


if __name__ == '__main__':
    job = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2] if len(sys.argv) > 2 else 'out'
    try:
        make(job, out)
    except Exception as e:
        import traceback; traceback.print_exc()
        os.makedirs(out, exist_ok=True)
        json.dump({'ok': False, 'error': str(e)[:1500], 'job': job}, open(os.path.join(out, 'info.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False)
        sys.exit(1)
