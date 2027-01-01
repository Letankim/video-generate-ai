# -*- coding: utf-8 -*-
"""Bộ sinh ảnh bìa chuyên nghiệp (High-CTR Editorial / Cinema Poster) cho cả 6 Engine.

Tự động phân tích tiêu đề + kịch bản tiếng Việt để:
  1. Gắn nhãn chủ đề (kicker badge) sắc nét, đúng ngách (100% tiếng Việt).
  2. Dàn tiêu đề cỡ lớn Montserrat Black cân dòng, KHÔNG cắt chữ giữa từ,
     tự tô điểm 1-3 từ khóa nhấn bằng màu chủ đạo tương phản cao.
  3. Trích câu hook / insight đắt giá nhất từ kịch bản đặt ở thanh mô tả dưới.
  4. Xử lý ánh sáng, tăng tương phản/độ nét khung hình gốc, phủ scrim điện ảnh
     mềm mại & film grain mịn tùy phong cách từng Studio.
  5. Giữ vùng an toàn lưới hồ sơ TikTok 3:4 (y=210..1630) cho ảnh dọc 1080x1920,
     và bố cục tạp chí/YouTube bên trái cho ảnh ngang 1920x1080.
  6. Hỗ trợ chèn logo watermark kênh (PNG/RGBA) sạch sẽ khi bật watermark.
"""
from __future__ import annotations

import os
import re
import unicodedata
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_MONTSERRAT_PATH = os.path.join(_HERE, 'assets', 'fonts', 'Montserrat.ttf')
_HAND_PATH = os.path.join(_HERE, 'assets', 'fonts', 'PatrickHand-Regular.ttf')

_BRACKET_TAG_RE = re.compile(r'\[[^\]\n]{1,64}\]')
_META_LINE_RE = re.compile(
    r'^(?:TIÊU\s*ĐỀ|TIEU\s*DE|TÊN|TEN|NGUỒN|NGUON|NHẠC|NHAC|VAI|CẢNH|CANH|'
    r'CÓ|CO|VÀO|VAO|RA|HÌNH|HINH|CHỮ|CHU|THỜI\s*GIAN|THOI\s*GIAN|CẮT\s*ĐÔI|CAT\s*DOI|'
    r'NHÂN\s*VẬT|NHAN\s*VAT|PHỤ\s*KIỆN|PHU\s*KIEN|MÀU|MAU|DATELINE|TICKER|KIỂM\s*TRA)\s*:',
    re.I,
)
_SPEAKER_PREFIX_RE = re.compile(r'^(?:KỂ|KE|DẪN|DAN|[A-ZÀ-Ỹ][\wÀ-ỹ]{0,24})(?:\s*\([^)]{0,60}\))?\s*:\s*')

_FONT_WEIGHT_MAP = {
    'Black': 900,
    'ExtraBold': 800,
    'Bold': 700,
    'SemiBold': 600,
    'Medium': 500,
    'Regular': 400,
}

# 6 bảng màu & định hướng nghệ thuật chuẩn thương mại
ENGINE_THEMES: dict[str, dict[str, Any]] = {
    'triet_ly': {
        'mode': 'dark_editorial',
        'bg_base': (10, 11, 14),
        'scrim_rgb': (8, 9, 12),
        'accent': (218, 165, 76),       # Vàng đồng điện ảnh
        'accent_alt': (94, 210, 224),   # Xanh băng nhẹ
        'badge_bg': (196, 143, 54, 238),
        'badge_fg': (14, 12, 10),
        'title_fg': (247, 243, 235),
        'hook_fg': (228, 223, 214),
        'hook_bg': (16, 18, 24, 208),
        'default_badge': 'TRIẾT LÝ ĐÊM KHUYA',
        'border_rgb': (196, 143, 54),
        'glow_rgb': (196, 143, 54),
    },
    'kich_tinh': {
        'mode': 'cinema_poster',
        'bg_base': (12, 10, 14),
        'scrim_rgb': (10, 6, 10),
        'accent': (248, 202, 76),       # Vàng poster phim
        'accent_alt': (239, 68, 68),    # Đỏ cao trào
        'badge_bg': (220, 38, 38, 242),
        'badge_fg': (255, 255, 255),
        'title_fg': (255, 252, 245),
        'hook_fg': (241, 245, 249),
        'hook_bg': (15, 10, 14, 214),
        'default_badge': 'PHIM NGẮN KỊCH TÍNH',
        'border_rgb': (239, 68, 68),
        'glow_rgb': (220, 38, 38),
    },
    'ke_chuyen': {
        'mode': 'storybook',
        'bg_base': (14, 22, 38),
        'scrim_rgb': (10, 16, 30),
        'accent': (251, 191, 36),       # Vàng mật ấm
        'accent_alt': (56, 189, 248),   # Xanh trời dịu
        'badge_bg': (37, 99, 235, 240),
        'badge_fg': (255, 255, 255),
        'title_fg': (255, 255, 255),
        'hook_fg': (226, 232, 240),
        'hook_bg': (12, 19, 34, 208),
        'default_badge': 'CÂU CHUYỆN THẬT',
        'border_rgb': (251, 191, 36),
        'glow_rgb': (59, 130, 246),
    },
    'vetay': {
        'mode': 'light_editorial',
        'bg_base': (245, 240, 228),     # Giấy kem mỹ thuật ấm
        'scrim_rgb': (245, 240, 228),
        'accent': (196, 62, 46),        # Đỏ biên tập tạp chí
        'accent_alt': (29, 78, 216),    # Xanh mực bút
        'badge_bg': (196, 62, 46, 246),
        'badge_fg': (255, 253, 248),
        'title_fg': (24, 22, 20),
        'hook_fg': (40, 36, 32),
        'hook_bg': (255, 252, 244, 238),
        'default_badge': 'GIẢI THÍCH NHANH',
        'border_rgb': (30, 27, 24),
        'glow_rgb': (232, 122, 46),
    },
    'ban_tin': {
        'mode': 'broadcast',
        'bg_base': (11, 15, 25),
        'scrim_rgb': (8, 12, 22),
        'accent': (250, 204, 21),       # Vàng tin nóng
        'accent_alt': (220, 38, 38),    # Đỏ thời sự
        'badge_bg': (220, 38, 38, 248),
        'badge_fg': (255, 255, 255),
        'title_fg': (255, 255, 255),
        'hook_fg': (226, 232, 240),
        'hook_bg': (10, 15, 26, 224),
        'default_badge': 'TIÊU ĐIỂM 24H',
        'border_rgb': (220, 38, 38),
        'glow_rgb': (220, 38, 38),
    },
    'anime': {
        'mode': 'anime_key',
        'bg_base': (12, 16, 34),
        'scrim_rgb': (10, 14, 30),
        'accent': (103, 232, 249),      # Cyan anime
        'accent_alt': (251, 191, 36),   # Vàng sao
        'badge_bg': (124, 58, 237, 240),
        'badge_fg': (255, 255, 255),
        'title_fg': (255, 255, 255),
        'hook_fg': (236, 242, 255),
        'hook_bg': (12, 16, 34, 206),
        'default_badge': 'ANIME 3D',
        'border_rgb': (103, 232, 249),
        'glow_rgb': (124, 58, 237),
    },
}

_PHILOSOPHY_ACCENT_OVERRIDES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    'amber_cyan': ((226, 174, 82), (94, 210, 224)),
    'cyan_amber': ((94, 210, 224), (226, 174, 82)),
    'crimson_gold': ((239, 98, 98), (235, 190, 96)),
    'emerald_gold': ((74, 214, 160), (226, 174, 82)),
    'violet_mist': ((180, 152, 252), (244, 184, 110)),
    'rose_ivory': ((244, 132, 152), (232, 198, 130)),
    'slate_ice': ((148, 210, 248), (226, 174, 82)),
    'gold_noir': ((232, 184, 84), (244, 236, 216)),
}

_TOPIC_RULES: list[tuple[tuple[str, ...], str]] = [
    (('co phieu', 'chung khoan', 'tai chinh', 'dau tu', 'tien', 'gia', 'kinh te', 'lam phat', 'loi nhuan', 'ty'), 'TÀI CHÍNH · KINH TẾ'),
    (('ai', 'cong nghe', 'phan mem', 'thuat toan', 'lap trinh', 'ung dung', 'robot', 'du lieu'), 'CÔNG NGHỆ · AI'),
    (('tam ly', 'tram cam', 'chua lanh', 'co don', 'buong', 'yeu', 'tinh cam', 'noi tam', 'met moi', 'tri hoan', 'hoan hao'), 'TÂM LÝ · CHIÊM NGHIỆM'),
    (('ban tin', 'thoi su', 'tin nong', 'su kien', 'chinh sach', 'toan cau', 'thi truong', 'bo y te'), 'BẢN TIN TIÊU ĐIỂM'),
    (('plot twist', 'phan boi', 'mat', 'sat thu', 'toa an', 'bat qua tang', 'tong tai', 'hoang hau', 'quy phi', 'giet'), 'PHIM NGẮN KỊCH TÍNH'),
    (('du hoc', 'sinh vien', 'hoc tap', 'ky nang', 'su nghiep', 'phong van', 'cong viec', 'sếp'), 'KỸ NĂNG · SỰ NGHIỆP'),
    (('suc khoe', 'benh vien', 'bac si', 'giac ngu', 'tap luyen', 'gym', 'thuoc'), 'SỨC KHỎE · ĐỜI SỐNG'),
    (('ban hang', 'marketing', 'khach hang', 'khoi nghiep', 'thuong hieu', 'doanh thu'), 'KINH DOANH · CHIẾN LƯỢC'),
]

_PUNCH_WORDS = {
    'khong', 'dung', 'bi', 'mat', 'su', 'that', 'cach', 'tai', 'sao', 'vi', 'sao',
    'cuoi', 'cung', 'bat', 'ngo', 'sai', 'lam', 'luon', 'mai', 'het', 'ngay',
    'lon', 'nhat', 'dau', 'tien', 'buong', 'giu', 'chot', 'soc', 'bay', 'luat',
    'qua', 'that', 'chua', 'bao', 'gio', 'dung', 'lai', 'vuot', 'roi', 'tien',
}


def _strip_accents(s: str) -> str:
    n = unicodedata.normalize('NFD', (s or '').replace('đ', 'd').replace('Đ', 'D'))
    return ''.join(c for c in n if unicodedata.category(c) != 'Mn').lower()


def strip_tags(text: str) -> str:
    if not text:
        return ''
    s = unicodedata.normalize('NFC', str(text))
    s = _BRACKET_TAG_RE.sub(' ', s)
    s = s.replace('—', ' ').replace('–', ' ').replace('|', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def _trim_words(text: str, max_chars: int) -> str:
    s = strip_tags(text)
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars].rsplit(' ', 1)[0].strip(' ,;:.!?-')
    return (cut if len(cut) >= max_chars * 0.45 else s[:max_chars].strip()) + '…'


def load_font(size: int, weight: str = 'Black', *, hand: bool = False) -> ImageFont.FreeTypeFont:
    path = _HAND_PATH if (hand and os.path.isfile(_HAND_PATH)) else _MONTSERRAT_PATH
    if not os.path.isfile(path):
        return ImageFont.load_default()
    f = ImageFont.truetype(path, int(max(10, size)))
    if not hand:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            try:
                f.set_variation_by_axes([_FONT_WEIGHT_MAP.get(weight, 800)])
            except Exception:
                pass
    return f


def _has_keyword(combined_norm: str, kw: str) -> bool:
    if ' ' in kw:
        return kw in combined_norm
    return re.search(r'(?<![a-z0-9])' + re.escape(kw) + r'(?![a-z0-9])', combined_norm) is not None


def detect_topic_badge(engine: str, title: str, script: str = '', brand: str = '') -> str:
    theme = ENGINE_THEMES.get(engine, ENGINE_THEMES['triet_ly'])
    # Ưu tiên badge riêng rõ ràng cho từng dòng phim
    if engine == 'ban_tin':
        combined = _strip_accents(f'{title} {script[:320]}')
        if any(_has_keyword(combined, k) for k in ('tai chinh', 'chung khoan', 'kinh te', 'co phieu')):
            return 'TIÊU ĐIỂM TÀI CHÍNH'
        if any(_has_keyword(combined, k) for k in ('ai', 'cong nghe', 'chip', 'phan mem')):
            return 'TIÊU ĐIỂM CÔNG NGHỆ'
        return 'BẢN TIN TIÊU ĐIỂM'
    if engine == 'triet_ly':
        combined = _strip_accents(f'{title} {script[:360]}')
        if any(_has_keyword(combined, k) for k in ('tri hoan', 'hoan hao', 'ky luat', 'kiet suc')):
            return 'GÓC NHÌN · TÂM LÝ'
        if any(_has_keyword(combined, k) for k in ('buong', 'co don', 'yeu', 'moi quan he', 'phong trong')):
            return 'TRIẾT LÝ · TÌNH CẢM'
        return 'TRIẾT LÝ ĐÊM KHUYA'
    if engine == 'kich_tinh':
        combined = _strip_accents(f'{title} {script[:360]}')
        if any(_has_keyword(combined, k) for k in ('hoang hau', 'quy phi', 'be ha', 'dai dien', 'co trang')):
            return 'CỔ TRANG KỊCH TÍNH'
        if any(_has_keyword(combined, k) for k in ('toa an', 'luat su', 'cong an', 'phap dinh')):
            return 'PHÁP ĐÌNH · TWIST'
        if any(_has_keyword(combined, k) for k in ('tai chinh', 'co phieu', 'tap doan', 'tong tai')):
            return 'TỔNG TÀI · CAO TRÀO'
        return 'PHIM NGẮN KỊCH TÍNH'

    combined = _strip_accents(f'{title} {script[:420]}')
    for keys, label in _TOPIC_RULES:
        if any(_has_keyword(combined, k) for k in keys):
            return label
    clean_brand = strip_tags(brand).upper()
    if clean_brand and len(clean_brand) <= 22 and 'AI VIDEO STUDIO' not in clean_brand:
        return clean_brand
    return str(theme['default_badge'])


def extract_hook_line(script: str, title: str = '', max_chars: int = 76) -> str:
    """Trích câu mở đầu/kết luận cuốn hút nhất (đã xóa tag & tên người nói)."""
    if not script:
        return ''
    norm_title = _strip_accents(title)
    candidates: list[str] = []
    conclusion = ''
    for raw in str(script).splitlines():
        line = raw.strip()
        if not line:
            continue
        if re.match(r'^KẾT\s*:', line, re.I):
            c = strip_tags(re.sub(r'^KẾT\s*:\s*', '', line, flags=re.I))
            if len(c) >= 12:
                conclusion = c
            continue
        if _META_LINE_RE.match(line):
            continue
        line = re.sub(r'^\*\s*', '', line)
        line = re.sub(r'@[a-z0-9_]+', '', line, flags=re.I)
        line = _SPEAKER_PREFIX_RE.sub('', line)
        line = strip_tags(line)
        # Bỏ dòng tiêu đề thẻ vẽ tay dạng "Mở đầu | phụ đề" nếu quá ngắn
        if len(line) < 18:
            continue
        if norm_title and _strip_accents(line) == norm_title:
            continue
        # Bỏ từ dẫn quá giống tiêu đề
        if norm_title and norm_title in _strip_accents(line) and len(line) < len(title) + 10:
            continue
        candidates.append(line)
        if len(candidates) >= 4:
            break

    pick = candidates[0] if candidates else conclusion
    if not pick:
        return ''
    # Ưu tiên lấy 1 câu đầu tiên gọn gàng
    m_sent = re.split(r'(?<=[.!?…])\s+', pick)
    if m_sent and 16 <= len(m_sent[0]) <= max_chars:
        return m_sent[0].strip()
    return _trim_words(pick, max_chars)


def _measure(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> float:
    return float(draw.textlength(text, font=font))


def wrap_balanced_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_w: int,
    *,
    start_size: int,
    min_size: int = 38,
    max_lines: int = 3,
    weight: str = 'Black',
) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    """Tự động thu nhỏ cỡ chữ và ngắt dòng cân bằng, tuyệt đối không cắt giữa từ."""
    clean = strip_tags(text)
    if not clean:
        clean = 'CÂU CHUYỆN ĐÁNG XEM'
    words = clean.split()

    for sz in range(int(start_size), int(min_size) - 1, -4):
        font = load_font(sz, weight=weight)
        # Thử xếp tham lam trước
        lines: list[str] = []
        cur: list[str] = []
        too_wide_word = False
        for w in words:
            if _measure(draw, w, font) > max_w * 1.02:
                too_wide_word = True
                break
            trial = ' '.join(cur + [w])
            if not cur or _measure(draw, trial, font) <= max_w:
                cur.append(w)
            else:
                lines.append(' '.join(cur))
                cur = [w]
        if cur:
            lines.append(' '.join(cur))
        if too_wide_word or len(lines) > max_lines:
            continue

        # Cân bằng lại 2 dòng hoặc 3 dòng để không bị 1 chữ rớt lẻ ở dòng cuối
        if len(lines) == 2 and len(words) >= 4:
            best = lines
            best_diff = abs(_measure(draw, lines[0], font) - _measure(draw, lines[1], font))
            for k in range(1, len(words)):
                a = ' '.join(words[:k])
                b = ' '.join(words[k:])
                wa, wb = _measure(draw, a, font), _measure(draw, b, font)
                if wa <= max_w and wb <= max_w:
                    diff = abs(wa - wb)
                    if diff < best_diff:
                        best_diff = diff
                        best = [a, b]
            lines = best
        elif len(lines) >= 2 and len(lines[-1].split()) == 1 and len(lines[-2].split()) >= 3:
            p2 = lines[-2].split()
            cand_prev = ' '.join(p2[:-1])
            cand_last = p2[-1] + ' ' + lines[-1]
            if _measure(draw, cand_last, font) <= max_w:
                lines[-2] = cand_prev
                lines[-1] = cand_last
        return font, lines

    font = load_font(min_size, weight=weight)
    lines = []
    cur = []
    for w in words:
        trial = ' '.join(cur + [w])
        if not cur or _measure(draw, trial, font) <= max_w:
            cur.append(w)
        else:
            lines.append(' '.join(cur))
            cur = [w]
    if cur:
        lines.append(' '.join(cur))
    if len(lines) > max_lines:
        keep = lines[:max_lines]
        keep[-1] = _trim_words(' '.join(lines[max_lines - 1:]), max(12, len(keep[-1]) + 4))
        lines = keep
    return font, lines


def pick_highlight_indices(lines: list[str]) -> set[tuple[int, int]]:
    """Chọn 1-3 từ tạo điểm nhấn thị giác (số, từ khóa cảm xúc, hoặc 1-2 từ kết)."""
    hits: set[tuple[int, int]] = set()
    flat: list[tuple[int, int, str]] = []
    for li, ln in enumerate(lines):
        for wi, w in enumerate(ln.split()):
            norm = re.sub(r'[^a-z0-9]', '', _strip_accents(w))
            flat.append((li, wi, norm))
            if any(ch.isdigit() for ch in norm) and len(hits) < 3:
                hits.add((li, wi))
    if not hits:
        for li, wi, norm in flat:
            if norm in _PUNCH_WORDS and len(hits) < 2:
                hits.add((li, wi))
    # Luôn ưu tiên tô sáng ít nhất 1-2 từ cuối nếu chưa có điểm nhấn rõ ràng
    if len(hits) == 0 and flat:
        if len(flat) >= 3:
            last_li = flat[-1][0]
            tail = [(li, wi) for li, wi, _ in flat if li == last_li][-2:]
            hits.update(tail)
        else:
            hits.add((flat[-1][0], flat[-1][1]))
    elif len(hits) == 1 and len(lines) >= 2:
        last_words = lines[-1].split()
        if len(last_words) <= 3:
            for wi in range(len(last_words)):
                hits.add((len(lines) - 1, wi))
    return hits


def _cover_fit(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    sw, sh = im.size
    if sw <= 0 or sh <= 0:
        return Image.new('RGB', (target_w, target_h), (12, 14, 18))
    scale = max(target_w / float(sw), target_h / float(sh))
    nw, nh = max(target_w, int(round(sw * scale))), max(target_h, int(round(sh * scale)))
    rs = im.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = (nw - target_w) // 2
    oy = (nh - target_h) // 2
    return rs.crop((ox, oy, ox + target_w, oy + target_h))


def _load_bg(bg_source: Any, width: int, height: int, theme: dict[str, Any]) -> Image.Image:
    im: Image.Image | None = None
    if isinstance(bg_source, Image.Image):
        im = bg_source.convert('RGB')
    elif isinstance(bg_source, np.ndarray):
        arr = np.asarray(bg_source)
        if arr.ndim == 3 and arr.shape[2] >= 3:
            im = Image.fromarray(arr[:, :, :3].astype(np.uint8), mode='RGB')
    elif isinstance(bg_source, (str, os.PathLike)) and os.path.isfile(str(bg_source)):
        try:
            im = Image.open(str(bg_source)).convert('RGB')
        except Exception:
            im = None
    if im is None:
        return _make_studio_backdrop(width, height, theme)
    return im


def _make_studio_backdrop(width: int, height: int, theme: dict[str, Any]) -> Image.Image:
    base = np.array(theme['bg_base'], dtype=np.float32)
    glow = np.array(theme['glow_rgb'], dtype=np.float32)
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    cx, cy = width * 0.5, height * 0.48
    dist = np.sqrt(((xx - cx) / max(1.0, width * 0.65)) ** 2 + ((yy - cy) / max(1.0, height * 0.55)) ** 2)
    falloff = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    alpha = 0.08 if theme['mode'] == 'light_editorial' else 0.30
    arr = base[None, None, :] * (1.0 - falloff[:, :, None] * alpha) + glow[None, None, :] * (falloff[:, :, None] * alpha)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode='RGB')


def _apply_paper_grain(im: Image.Image, strength: float = 4.5, seed: int = 17) -> Image.Image:
    rng = np.random.default_rng(seed)
    arr = np.asarray(im, dtype=np.float32)
    noise = rng.normal(0.0, strength, size=(arr.shape[0], arr.shape[1], 1)).astype(np.float32)
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8), mode='RGB')


def _vertical_scrim(
    width: int,
    height: int,
    rgb: tuple[int, int, int],
    stops: list[tuple[float, float]],
) -> Image.Image:
    """Tạo lớp phủ chuyển sắc dọc RGBA theo danh sách điểm dừng (từ 0..1, alpha 0..1)."""
    ys = np.linspace(0.0, 1.0, height, dtype=np.float32)
    xp = np.array([p[0] for p in stops], dtype=np.float32)
    fp = np.array([p[1] for p in stops], dtype=np.float32)
    al = np.interp(ys, xp, fp).clip(0.0, 1.0)
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 2] = rgb
    rgba[:, :, 3] = (al[:, None] * 255.0).astype(np.uint8)
    return Image.fromarray(rgba, mode='RGBA')


def _horizontal_scrim(
    width: int,
    height: int,
    rgb: tuple[int, int, int],
    stops: list[tuple[float, float]],
) -> Image.Image:
    xs = np.linspace(0.0, 1.0, width, dtype=np.float32)
    xp = np.array([p[0] for p in stops], dtype=np.float32)
    fp = np.array([p[1] for p in stops], dtype=np.float32)
    al = np.interp(xs, xp, fp).clip(0.0, 1.0)
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 2] = rgb
    rgba[:, :, 3] = (al[None, :] * 255.0).astype(np.uint8)
    return Image.fromarray(rgba, mode='RGBA')


def _draw_radial_glow(
    width: int,
    height: int,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    rgb: tuple[int, int, int],
    max_alpha: float = 0.28,
) -> Image.Image:
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    d2 = ((xx - cx) / max(1.0, rx)) ** 2 + ((yy - cy) / max(1.0, ry)) ** 2
    al = np.clip(1.0 - d2, 0.0, 1.0) ** 2.0 * max_alpha
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 2] = rgb
    rgba[:, :, 3] = (al * 255.0).astype(np.uint8)
    return Image.fromarray(rgba, mode='RGBA')


def _draw_pill_badge(
    canvas: Image.Image,
    text: str,
    x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    bg_rgba: tuple[int, int, int, int],
    fg_rgb: tuple[int, int, int],
    *,
    center_x: int | None = None,
    dot_rgb: tuple[int, int, int] | None = None,
    pad_x: int = 24,
    pad_y: int = 12,
    radius: int = 999,
) -> tuple[int, int, int, int]:
    d = ImageDraw.Draw(canvas)
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = max(12, bb[2] - bb[0]), max(12, bb[3] - bb[1])
    dot_extra = 24 if dot_rgb else 0
    bw = tw + pad_x * 2 + dot_extra
    bh = th + pad_y * 2
    bx = (center_x - bw // 2) if center_x is not None else x
    by = y
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=min(radius, bh // 2), fill=bg_rgba)
    tx = bx + pad_x + dot_extra
    if dot_rgb:
        dcx = bx + pad_x + 7
        dcy = by + bh // 2
        d.ellipse([dcx - 6, dcy - 6, dcx + 6, dcy + 6], fill=dot_rgb)
    d.text((tx - bb[0], by + (bh - th) // 2 - bb[1]), text, font=font, fill=fg_rgb)
    return (bx, by, bx + bw, by + bh)


def _draw_highlighted_lines(
    canvas: Image.Image,
    lines: list[str],
    font: ImageFont.FreeTypeFont,
    *,
    top_y: int,
    area_w: int,
    left_x: int = 0,
    align: str = 'center',
    fg_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    shadow: bool = True,
    line_gap: float = 1.16,
    stroke_w: int = 0,
) -> int:
    """Vẽ tiêu đề nhiều dòng với bóng đổ sắc nét và tô màu nổi bật từ khóa."""
    shadow_layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0)) if shadow else None
    sd = ImageDraw.Draw(shadow_layer) if shadow_layer else None
    d = ImageDraw.Draw(canvas)

    ascent, descent = font.getmetrics()
    line_h = int(round((ascent + descent) * line_gap))
    space_w = float(d.textlength(' ', font=font))
    hl_set = pick_highlight_indices(lines)

    y = top_y
    for li, ln in enumerate(lines):
        words = ln.split()
        total_w = float(d.textlength(ln, font=font))
        if align == 'center':
            x = left_x + (area_w - total_w) / 2.0
        else:
            x = float(left_x)
        cx = x
        for wi, w in enumerate(words):
            color = accent_rgb if (li, wi) in hl_set else fg_rgb
            if sd is not None:
                sd.text((cx + 0, y + 6), w, font=font, fill=(0, 0, 0, 175))
                sd.text((cx + 2, y + 3), w, font=font, fill=(0, 0, 0, 120))
            if stroke_w > 0:
                d.text(
                    (cx, y), w, font=font, fill=color,
                    stroke_width=stroke_w, stroke_fill=(8, 10, 16, 225),
                )
            else:
                d.text((cx, y), w, font=font, fill=color)
            cx += float(d.textlength(w, font=font)) + space_w
        y += line_h

    if shadow_layer is not None:
        blurred = shadow_layer.filter(ImageFilter.GaussianBlur(radius=6))
        # Composite shadow underneath text by re-rendering crisp text on top
        canvas.alpha_composite(blurred)
        y = top_y
        d2 = ImageDraw.Draw(canvas)
        for li, ln in enumerate(lines):
            words = ln.split()
            total_w = float(d2.textlength(ln, font=font))
            cx = (left_x + (area_w - total_w) / 2.0) if align == 'center' else float(left_x)
            for wi, w in enumerate(words):
                color = accent_rgb if (li, wi) in hl_set else fg_rgb
                if stroke_w > 0:
                    d2.text((cx, y), w, font=font, fill=color, stroke_width=stroke_w, stroke_fill=(8, 10, 16, 225))
                else:
                    d2.text((cx, y), w, font=font, fill=color)
                cx += float(d2.textlength(w, font=font)) + space_w
            y += line_h
    return y


def _draw_hook_card(
    canvas: Image.Image,
    hook_text: str,
    *,
    x: int,
    y: int,
    max_w: int,
    center_x: int | None,
    bg_rgba: tuple[int, int, int, int],
    fg_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    font_size: int = 32,
) -> tuple[int, int, int, int] | None:
    clean = strip_tags(hook_text)
    if not clean:
        return None
    d = ImageDraw.Draw(canvas)
    font, lines = wrap_balanced_lines(
        d, clean, max_w - 56,
        start_size=font_size, min_size=24, max_lines=2, weight='SemiBold',
    )
    ascent, descent = font.getmetrics()
    line_h = int(round((ascent + descent) * 1.24))
    max_lw = max((_measure(d, ln, font) for ln in lines), default=0.0)
    card_w = int(min(max_w, max_lw + 64))
    card_h = line_h * len(lines) + 32
    bx = (center_x - card_w // 2) if center_x is not None else x
    by = y
    d.rounded_rectangle([bx, by, bx + card_w, by + card_h], radius=16, fill=bg_rgba, outline=(*accent_rgb, 145), width=2)
    # Thanh nhấn mảnh bên trái
    d.rounded_rectangle([bx + 12, by + 16, bx + 18, by + card_h - 16], radius=3, fill=accent_rgb)
    ty = by + 14
    for ln in lines:
        d.text((bx + 32, ty), ln, font=font, fill=fg_rgb)
        ty += line_h
    return (bx, by, bx + card_w, by + card_h)


def _composite_watermark_logo(
    canvas: Image.Image,
    watermark: dict | None,
    *,
    max_w: int,
    max_h: int,
    right_x: int,
    top_y: int,
    align: str = 'right',
) -> None:
    if not isinstance(watermark, dict) or not watermark.get('enabled'):
        return
    try:
        import io_standard as IO
        logo_im = IO._load_watermark_image(watermark)
        if logo_im is None:
            return
        scale = min(max_w / float(max(1, logo_im.width)), max_h / float(max(1, logo_im.height)))
        nw = max(24, int(round(logo_im.width * scale)))
        nh = max(16, int(round(logo_im.height * scale)))
        rs = logo_im.resize((nw, nh), Image.Resampling.LANCZOS)
        op = max(0.35, min(1.0, float(watermark.get('opacity', 0.9) or 0.9)))
        r, g, b, a = rs.split()
        a_np = (np.asarray(a, dtype=np.float32) * op).clip(0, 255).astype(np.uint8)
        rs = Image.merge('RGBA', (r, g, b, Image.fromarray(a_np, mode='L')))
        ox = (right_x - nw) if align == 'right' else (right_x - nw // 2)
        canvas.alpha_composite(rs, (max(20, ox), max(20, top_y)))
    except Exception:
        pass


def _paste_framed_hero(
    canvas: Image.Image,
    hero: Image.Image,
    box: tuple[int, int, int, int],
    *,
    border_rgb: tuple[int, int, int],
    glow_rgb: tuple[int, int, int] | None = None,
    radius: int = 26,
    contain_bg: tuple[int, int, int] | None = None,
    shadow_alpha: int = 120,
) -> None:
    x0, y0, x1, y1 = box
    bw, bh = max(80, x1 - x0), max(80, y1 - y0)

    if contain_bg is not None:
        inner = Image.new('RGB', (bw, bh), contain_bg)
        sw, sh = hero.size
        k = min((bw - 24) / float(max(1, sw)), (bh - 24) / float(max(1, sh)))
        nw, nh = max(20, int(round(sw * k))), max(20, int(round(sh * k)))
        inner.paste(hero.resize((nw, nh), Image.Resampling.LANCZOS), ((bw - nw) // 2, (bh - nh) // 2))
    else:
        inner = _cover_fit(hero, bw, bh)

    # Subtle ambient glow behind framed artwork
    if glow_rgb is not None:
        glow = _draw_radial_glow(
            canvas.width, canvas.height,
            (x0 + x1) / 2.0, (y0 + y1) / 2.0,
            bw * 0.72, bh * 0.68,
            glow_rgb, max_alpha=0.22,
        )
        canvas.alpha_composite(glow)

    # Drop shadow
    sh_layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_layer).rounded_rectangle([x0 + 4, y0 + 12, x1 + 4, y1 + 12], radius=radius, fill=(0, 0, 0, shadow_alpha))
    canvas.alpha_composite(sh_layer.filter(ImageFilter.GaussianBlur(radius=18)))

    # Rounded mask paste
    mask = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=radius, fill=255)
    canvas.paste(inner, (x0, y0), mask)
    ImageDraw.Draw(canvas).rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=(*border_rgb, 185), width=3)


def generate_pro_thumbnail(
    bg_source: Any,
    out_path: str,
    *,
    engine: str,
    title: str,
    script: str = '',
    hook: str = '',
    width: int = 1080,
    height: int = 1920,
    accent_theme: str | None = None,
    show_brand: bool = True,
    brand_label: str = '',
    watermark: dict | None = None,
    quality: int = 92,
) -> str:
    """Sinh ảnh bìa chuyên nghiệp (portrait 1080×1920 hoặc landscape 1920×1080)."""
    eng = engine if engine in ENGINE_THEMES else 'triet_ly'
    theme = dict(ENGINE_THEMES[eng])
    if eng == 'triet_ly' and accent_theme in _PHILOSOPHY_ACCENT_OVERRIDES:
        a1, a2 = _PHILOSOPHY_ACCENT_OVERRIDES[accent_theme]
        theme['accent'] = a1
        theme['accent_alt'] = a2
        theme['border_rgb'] = a1
        theme['glow_rgb'] = a1
        theme['badge_bg'] = (*a1, 240)

    W, H = int(width), int(height)
    is_portrait = H >= W
    mode = theme['mode']

    raw_bg = _load_bg(bg_source, W, H, theme)
    clean_title = strip_tags(title) or 'CÂU CHUYỆN ĐÁNG XEM'
    badge_text = detect_topic_badge(eng, clean_title, script, brand_label)
    hook_text = strip_tags(hook) if hook else extract_hook_line(script, clean_title, max_chars=74 if is_portrait else 88)
    brand_clean = strip_tags(brand_label) if show_brand else ''

    # 1) Chuẩn bị nền theo từng định hướng nghệ thuật
    if mode == 'light_editorial':
        bg_img = _make_studio_backdrop(W, H, theme)
        bg_img = _apply_paper_grain(bg_img, strength=3.6, seed=21)
        canvas = bg_img.convert('RGBA')
        d_bg = ImageDraw.Draw(canvas)
        # Viền tạp chí mảnh cổ điển
        m = 34 if is_portrait else 28
        d_bg.rounded_rectangle([m, m, W - m, H - m], radius=18, outline=(30, 27, 24, 34), width=2)
    elif mode == 'dark_editorial':
        # Ảnh triết lý vốn tối — tăng sáng/tương phản nhẹ và làm nền blur tối tinh tế + khung trung tâm nét
        blur_bg = _cover_fit(raw_bg, W, H).filter(ImageFilter.GaussianBlur(radius=22))
        blur_bg = ImageEnhance.Brightness(blur_bg).enhance(0.55)
        canvas = blur_bg.convert('RGBA')
        canvas.alpha_composite(_draw_radial_glow(W, H, W * 0.5, H * 0.52, W * 0.65, H * 0.42, theme['glow_rgb'], max_alpha=0.20))
    else:
        hero_bg = _cover_fit(raw_bg, W, H)
        hero_bg = ImageEnhance.Contrast(hero_bg).enhance(1.12)
        hero_bg = ImageEnhance.Color(hero_bg).enhance(1.10)
        hero_bg = ImageEnhance.Sharpness(hero_bg).enhance(1.12)
        canvas = hero_bg.convert('RGBA')

    d = ImageDraw.Draw(canvas)

    # 2) Bố cục Dọc 9:16 (TikTok / Reels / Shorts — vùng an toàn 3:4: y=210..1630)
    if is_portrait:
        pad_x = 68
        area_w = W - pad_x * 2

        if mode == 'light_editorial':
            # Header bar trên nền giấy kem
            top_y = 228
            badge_font = load_font(30, weight='ExtraBold')
            bb_rect = _draw_pill_badge(
                canvas, badge_text.upper(), pad_x, top_y, badge_font,
                theme['badge_bg'], theme['badge_fg'], pad_x=26, pad_y=12,
            )
            if watermark and watermark.get('enabled'):
                _composite_watermark_logo(canvas, watermark, max_w=240, max_h=64, right_x=W - pad_x, top_y=top_y - 2, align='right')
            elif brand_clean:
                bf = load_font(24, weight='Bold')
                btw = _measure(d, brand_clean.upper(), bf)
                d.text((W - pad_x - btw, top_y + 14), brand_clean.upper(), font=bf, fill=(90, 82, 72))

            # Tiêu đề lớn tạp chí
            t_font, t_lines = wrap_balanced_lines(
                d, clean_title.upper(), area_w,
                start_size=94, min_size=50, max_lines=3, weight='Black',
            )
            next_y = _draw_highlighted_lines(
                canvas, t_lines, t_font,
                top_y=bb_rect[3] + 34, area_w=area_w, left_x=pad_x, align='left',
                fg_rgb=theme['title_fg'], accent_rgb=theme['accent'], shadow=False, line_gap=1.12,
            )
            # Nét gạch tay nhấn dưới tiêu đề
            d.rounded_rectangle([pad_x, next_y + 10, pad_x + 190, next_y + 19], radius=4, fill=theme['accent'])
            d.rounded_rectangle([pad_x + 206, next_y + 10, pad_x + 242, next_y + 19], radius=4, fill=theme['accent_alt'])

            # Khung minh họa trung tâm
            hero_top = max(next_y + 42, 690)
            hero_bot = 1438 if hook_text else 1560
            hero_proc = ImageEnhance.Contrast(raw_bg).enhance(1.06)
            _paste_framed_hero(
                canvas, hero_proc, (pad_x, hero_top, W - pad_x, hero_bot),
                border_rgb=theme['border_rgb'], glow_rgb=None, radius=24,
                contain_bg=(255, 252, 246), shadow_alpha=75,
            )
            if hook_text:
                _draw_hook_card(
                    canvas, hook_text,
                    x=pad_x, y=hero_bot + 26, max_w=area_w, center_x=W // 2,
                    bg_rgba=theme['hook_bg'], fg_rgb=theme['hook_fg'], accent_rgb=theme['accent'],
                    font_size=30,
                )

        elif mode == 'dark_editorial':
            # Header + watermark + badge ở đỉnh vùng an toàn TikTok 3:4
            top_y = 208
            if watermark and watermark.get('enabled'):
                _composite_watermark_logo(canvas, watermark, max_w=330, max_h=82, right_x=W // 2, top_y=top_y, align='center')
                top_y += 78
            badge_font = load_font(28, weight='ExtraBold')
            bb_rect = _draw_pill_badge(
                canvas, badge_text.upper(), pad_x, top_y, badge_font,
                theme['badge_bg'], theme['badge_fg'], center_x=W // 2, pad_x=28, pad_y=12,
            )

            # Giới hạn tiêu đề gọn trong vùng y=bb_rect[3]+24 .. 710 để không bao giờ đè khung hình
            title_top = bb_rect[3] + 24
            max_hero_y0 = 736
            t_font, t_lines = wrap_balanced_lines(
                d, clean_title, area_w,
                start_size=82, min_size=46, max_lines=3, weight='Black',
            )
            # Thu nhỏ thêm nếu 3 dòng quá cao so với khoảng trống phía trên khung
            for _ in range(8):
                ascent, descent = t_font.getmetrics()
                lh = int(round((ascent + descent) * 1.13))
                total_th = lh * len(t_lines)
                if title_top + total_th + 46 <= max_hero_y0 or t_font.size <= 46:
                    break
                t_font, t_lines = wrap_balanced_lines(
                    d, clean_title, area_w,
                    start_size=max(46, t_font.size - 6), min_size=42, max_lines=3, weight='Black',
                )
            t_end = _draw_highlighted_lines(
                canvas, t_lines, t_font,
                top_y=title_top, area_w=area_w, left_x=pad_x, align='center',
                fg_rgb=theme['title_fg'], accent_rgb=theme['accent'], shadow=True, line_gap=1.13,
            )
            # Hairline đồng đặt tách biệt hoàn toàn dưới chân chữ & trên viền khung hình
            line_y = t_end + 12
            d = ImageDraw.Draw(canvas)
            d.rounded_rectangle([W // 2 - 74, line_y, W // 2 + 74, line_y + 4], radius=2, fill=theme['accent'])

            # Khung hình Triết Lý tự co giãn phía dưới tiêu đề, giữ lề thở >= 28px
            hero_y0 = max(724, line_y + 30)
            hero_y1 = 1430 if hook_text else 1560
            hero_proc = ImageEnhance.Brightness(raw_bg).enhance(1.42)
            hero_proc = ImageEnhance.Contrast(hero_proc).enhance(1.22)
            hero_proc = ImageEnhance.Color(hero_proc).enhance(1.18)
            _paste_framed_hero(
                canvas, hero_proc, (pad_x, hero_y0, W - pad_x, hero_y1),
                border_rgb=theme['border_rgb'], glow_rgb=theme['glow_rgb'], radius=26,
                shadow_alpha=155,
            )

            if hook_text:
                _draw_hook_card(
                    canvas, hook_text,
                    x=pad_x, y=hero_y1 + 26, max_w=area_w, center_x=W // 2,
                    bg_rgba=theme['hook_bg'], fg_rgb=theme['hook_fg'], accent_rgb=theme['accent'],
                    font_size=30,
                )

        else:
            # Cinema Poster / Storybook / Broadcast / Anime 3D (nền tràn viền + scrim trên/dưới)
            scrim = _vertical_scrim(
                W, H, theme['scrim_rgb'],
                [(0.0, 0.88), (0.28, 0.72), (0.44, 0.14), (0.68, 0.18), (0.80, 0.76), (1.0, 0.94)],
            )
            canvas.alpha_composite(scrim)
            if mode == 'broadcast':
                # Dải đỏ phát sóng đỉnh vùng an toàn
                d.rectangle([0, 0, W, 16], fill=theme['accent_alt'])
                d.rectangle([pad_x, 200, W - pad_x, 205], fill=theme['accent_alt'])

            top_y = 228
            badge_font = load_font(30, weight='ExtraBold')
            bb_rect = _draw_pill_badge(
                canvas, badge_text.upper(), pad_x, top_y, badge_font,
                theme['badge_bg'], theme['badge_fg'],
                dot_rgb=(255, 255, 255) if mode == 'broadcast' else None,
                pad_x=26, pad_y=12,
            )
            if watermark and watermark.get('enabled'):
                _composite_watermark_logo(canvas, watermark, max_w=240, max_h=64, right_x=W - pad_x, top_y=top_y - 2, align='right')
            elif brand_clean:
                bf = load_font(24, weight='Bold')
                btw = _measure(d, brand_clean.upper(), bf)
                d.text((W - pad_x - btw, top_y + 14), brand_clean.upper(), font=bf, fill=(226, 232, 240, 220))

            # Headline đặt ở nửa trên vùng an toàn (không che mặt nhân vật giữa khung)
            title_upper = clean_title.upper() if mode in ('broadcast', 'cinema_poster') else clean_title
            t_font, t_lines = wrap_balanced_lines(
                d, title_upper, area_w,
                start_size=92, min_size=48, max_lines=3, weight='Black',
            )
            next_y = _draw_highlighted_lines(
                canvas, t_lines, t_font,
                top_y=bb_rect[3] + 28, area_w=area_w, left_x=pad_x, align='left',
                fg_rgb=theme['title_fg'], accent_rgb=theme['accent'],
                shadow=True, line_gap=1.12,
                stroke_w=3 if mode == 'anime_key' else 0,
            )
            d.rounded_rectangle([pad_x, next_y + 10, pad_x + 150, next_y + 18], radius=4, fill=theme['accent'])

            # Hook teaser đặt sát đáy vùng an toàn TikTok 3:4
            if hook_text:
                _draw_hook_card(
                    canvas, hook_text,
                    x=pad_x, y=1442, max_w=area_w, center_x=W // 2,
                    bg_rgba=theme['hook_bg'], fg_rgb=theme['hook_fg'], accent_rgb=theme['accent'],
                    font_size=31,
                )

    # 3) Bố cục Ngang 16:9 (YouTube High-CTR Thumbnail)
    else:
        pad_x = 84
        if mode == 'light_editorial':
            left_w = int(W * 0.50)
            badge_font = load_font(28, weight='ExtraBold')
            bb_rect = _draw_pill_badge(
                canvas, badge_text.upper(), pad_x, 128, badge_font,
                theme['badge_bg'], theme['badge_fg'], pad_x=24, pad_y=10,
            )
            t_font, t_lines = wrap_balanced_lines(
                d, clean_title.upper(), left_w,
                start_size=92, min_size=48, max_lines=3, weight='Black',
            )
            next_y = _draw_highlighted_lines(
                canvas, t_lines, t_font,
                top_y=bb_rect[3] + 34, area_w=left_w, left_x=pad_x, align='left',
                fg_rgb=theme['title_fg'], accent_rgb=theme['accent'], shadow=False, line_gap=1.14,
            )
            d.rounded_rectangle([pad_x, next_y + 14, pad_x + 170, next_y + 22], radius=4, fill=theme['accent'])
            if hook_text:
                _draw_hook_card(
                    canvas, hook_text,
                    x=pad_x, y=min(H - 190, next_y + 52), max_w=left_w, center_x=None,
                    bg_rgba=theme['hook_bg'], fg_rgb=theme['hook_fg'], accent_rgb=theme['accent'],
                    font_size=28,
                )
            hero_proc = ImageEnhance.Contrast(raw_bg).enhance(1.06)
            _paste_framed_hero(
                canvas, hero_proc, (pad_x + left_w + 56, 128, W - pad_x, H - 128),
                border_rgb=theme['border_rgb'], radius=24, contain_bg=(255, 252, 246), shadow_alpha=75,
            )
            if watermark and watermark.get('enabled'):
                _composite_watermark_logo(canvas, watermark, max_w=240, max_h=60, right_x=W - pad_x, top_y=52, align='right')
        else:
            if mode == 'dark_editorial':
                hero_proc = _cover_fit(raw_bg, W, H)
                hero_proc = ImageEnhance.Brightness(hero_proc).enhance(1.38)
                hero_proc = ImageEnhance.Contrast(hero_proc).enhance(1.22)
                canvas = hero_proc.convert('RGBA')
                canvas.alpha_composite(_draw_radial_glow(W, H, W * 0.72, H * 0.50, W * 0.42, H * 0.55, theme['glow_rgb'], max_alpha=0.22))
            scrim = _horizontal_scrim(
                W, H, theme['scrim_rgb'],
                [(0.0, 0.94), (0.42, 0.86), (0.64, 0.36), (1.0, 0.14)],
            )
            canvas.alpha_composite(scrim)
            canvas.alpha_composite(_vertical_scrim(W, H, theme['scrim_rgb'], [(0.0, 0.42), (0.18, 0.0), (0.82, 0.0), (1.0, 0.62)]))

            if mode == 'broadcast':
                d = ImageDraw.Draw(canvas)
                d.rectangle([0, 0, W, 12], fill=theme['accent_alt'])

            left_w = int(W * 0.54)
            badge_font = load_font(28, weight='ExtraBold')
            bb_rect = _draw_pill_badge(
                canvas, badge_text.upper(), pad_x, 152, badge_font,
                theme['badge_bg'], theme['badge_fg'],
                dot_rgb=(255, 255, 255) if mode == 'broadcast' else None,
                pad_x=26, pad_y=11,
            )
            if watermark and watermark.get('enabled'):
                _composite_watermark_logo(canvas, watermark, max_w=260, max_h=64, right_x=W - pad_x, top_y=56, align='right')
            elif brand_clean:
                d = ImageDraw.Draw(canvas)
                bf = load_font(24, weight='Bold')
                btw = _measure(d, brand_clean.upper(), bf)
                d.text((W - pad_x - btw, 64), brand_clean.upper(), font=bf, fill=(226, 232, 240, 225))

            title_upper = clean_title.upper() if mode in ('broadcast', 'cinema_poster') else clean_title
            t_font, t_lines = wrap_balanced_lines(
                d, title_upper, left_w,
                start_size=98, min_size=50, max_lines=3, weight='Black',
            )
            next_y = _draw_highlighted_lines(
                canvas, t_lines, t_font,
                top_y=bb_rect[3] + 34, area_w=left_w, left_x=pad_x, align='left',
                fg_rgb=theme['title_fg'], accent_rgb=theme['accent'],
                shadow=True, line_gap=1.12,
                stroke_w=3 if mode == 'anime_key' else 0,
            )
            d = ImageDraw.Draw(canvas)
            d.rounded_rectangle([pad_x, next_y + 14, pad_x + 170, next_y + 22], radius=4, fill=theme['accent'])
            if hook_text:
                _draw_hook_card(
                    canvas, hook_text,
                    x=pad_x, y=min(H - 188, next_y + 52), max_w=left_w, center_x=None,
                    bg_rgba=theme['hook_bg'], fg_rgb=theme['hook_fg'], accent_rgb=theme['accent'],
                    font_size=28,
                )

    out_rgb = canvas.convert('RGB')
    if mode != 'light_editorial':
        out_rgb = _apply_paper_grain(out_rgb, strength=2.6, seed=11)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    out_rgb.save(out_path, format='JPEG', quality=int(quality), optimize=True, progressive=True)
    return out_path
