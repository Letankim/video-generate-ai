# -*- coding: utf-8 -*-
"""Bộ vẽ 3 tầng & 5 chất liệu giấy chuẩn VideoPaint Studio cho HD Vẽ Tay.

Port từ D:/FPT/Work/Sass/VideoPaint_Studio/videopaint/:
  - paper.py: 5 chất liệu giấy có vân thật (cotton, whiteboard, kraft, notebook, chalkboard)
  - painter_engine.py: XDoG nét chì/mực nguyên bản + gạch bóng nhẹ + màu nước trong suốt + lớp hoàn thiện
  - whiteboard_kit.py: nét bút dạ quang (highlighter sweep) & màu sắc hài hòa theo nền giấy
"""
from __future__ import annotations

import math, re, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage


THEMES: dict[str, dict] = {
    'paper': {
        'label': 'Giấy Kem Mỹ Thuật',
        'style': 'paper',
        'bg': (247, 243, 233),
        'ink': (38, 36, 34),
        'red': (196, 48, 44),
        'accent': (228, 120, 24),
        'blue': (32, 70, 170),
        'grey': (120, 114, 106),
        'hi': (253, 224, 71, 120),
        'pill_bg': (255, 255, 255),
        'pill_border': (222, 214, 198),
        'dark': False,
    },
    'whiteboard': {
        'label': 'Bảng Trắng Marker',
        'style': 'whiteboard',
        'bg': (248, 250, 252),
        'ink': (15, 23, 42),
        'red': (220, 38, 38),
        'accent': (245, 158, 11),
        'blue': (37, 99, 235),
        'grey': (100, 116, 139),
        'hi': (191, 219, 254, 145),
        'pill_bg': (255, 255, 255),
        'pill_border': (203, 213, 225),
        'dark': False,
    },
    'kraft': {
        'label': 'Giấy Kraft Cổ Điển',
        'style': 'kraft',
        'bg': (224, 202, 170),
        'ink': (43, 30, 20),
        'red': (166, 52, 38),
        'accent': (192, 112, 24),
        'blue': (26, 92, 98),
        'grey': (106, 86, 66),
        'hi': (250, 204, 21, 110),
        'pill_bg': (247, 237, 218),
        'pill_border': (184, 156, 120),
        'dark': False,
    },
    'notebook': {
        'label': 'Sổ Tay Kẻ Ô',
        'style': 'notebook',
        'bg': (250, 247, 239),
        'ink': (30, 41, 59),
        'red': (218, 32, 72),
        'accent': (217, 119, 6),
        'blue': (55, 48, 163),
        'grey': (100, 116, 139),
        'hi': (254, 240, 138, 135),
        'pill_bg': (255, 255, 255),
        'pill_border': (203, 213, 225),
        'dark': False,
    },
    'chalkboard': {
        'label': 'Bảng Đen Phấn Trắng',
        'style': 'chalkboard',
        'bg': (22, 32, 40),
        'ink': (241, 245, 249),
        'red': (251, 113, 133),
        'accent': (253, 224, 71),
        'blue': (56, 189, 248),
        'grey': (148, 163, 184),
        'hi': (56, 189, 248, 92),
        'pill_bg': (30, 41, 59),
        'pill_border': (71, 85, 105),
        'dark': True,
    },
    'sketch_cream': {
        'label': 'Sketch Cards Kem Ấm (TikTok Viral)',
        'style': 'paper',
        'bg': (244, 240, 226),
        'ink': (30, 27, 24),
        'red': (201, 74, 56),
        'accent': (232, 122, 46),
        'blue': (59, 130, 246),
        'grey': (143, 138, 127),
        'hi': (250, 243, 200, 235),
        'pill_bg': (250, 243, 200),
        'pill_border': (30, 27, 24),
        'dark': False,
    },
}


def get_theme(style: str | None) -> dict:
    return THEMES.get(str(style or 'paper').lower().strip(), THEMES['paper'])


def _blotch(w: int, h: int, cell: int, rng: np.random.Generator) -> np.ndarray:
    gw = max(2, w // cell + 3)
    gh = max(2, h // cell + 3)
    small = rng.normal(0.0, 1.0, (gh, gw)).astype(np.float32)
    im = Image.fromarray(small, mode='F').resize((w, h), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32)


def make_paper(w: int, h: int, style: str = 'paper', seed: int = 0) -> np.ndarray:
    """Sinh bề mặt giấy / bảng trắng / kraft / sổ tay / bảng đen có vân tự nhiên."""
    th = get_theme(style)
    base = np.array(th['bg'], dtype=np.float32)[None, None, :]
    rng = np.random.default_rng(seed + 11)
    st = th['style']

    if st == 'whiteboard':
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        sheen = np.exp(-((yy - 0.14) ** 2) / 0.12) * 5.0
        fine = rng.normal(0.0, 1.0, (h, w)).astype(np.float32) * 1.1
        arr = base + sheen[..., None] + fine[..., None]
        return np.clip(arr, 0, 255).astype(np.uint8)

    if st == 'chalkboard':
        b1 = _blotch(w, h, 180, rng) * 5.5
        b2 = _blotch(w, h, 48, rng) * 2.8
        fine = rng.normal(0.0, 1.0, (h, w)).astype(np.float32) * 2.4
        yy = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
        spot = np.clip(1.0 - 0.35 * (xx * xx + yy * yy), 0.65, 1.0)
        arr = (base + (b1 + b2 + fine)[..., None]) * spot[..., None]
        return np.clip(arr, 0, 255).astype(np.uint8)

    # paper / kraft / notebook
    b_macro = _blotch(w, h, 160, rng) * (5.2 if st == 'kraft' else 3.4)
    b_mid = _blotch(w, h, 44, rng) * (3.6 if st == 'kraft' else 2.2)
    fine = rng.normal(0.0, 1.0, (h, w)).astype(np.float32) * (2.6 if st == 'kraft' else 1.7)
    yy = np.linspace(-1, 1, h, dtype=np.float32)[:, None]
    xx = np.linspace(-1, 1, w, dtype=np.float32)[None, :]
    vig = 1.0 - (0.045 if st == 'kraft' else 0.025) * np.clip(xx * xx + yy * yy, 0.0, 1.8)
    arr = (base + (b_macro + b_mid + fine)[..., None]) * vig[..., None]

    if st == 'kraft':
        # Sợi giấy kraft & vài hạt lấm tấm cổ điển
        streak = _blotch(max(4, w // 3), h, 8, rng)
        streak = np.asarray(Image.fromarray(streak, mode='F').resize((w, h), Image.BILINEAR))
        arr += streak[..., None] * 2.2
        speck = rng.random((h, w)) < 0.0018
        arr[speck] *= 0.78

    img = np.clip(arr, 0, 255).astype(np.uint8)

    if st == 'notebook':
        pil = Image.fromarray(img).convert('RGBA')
        ov = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        step = 48
        line_c = (100, 130, 175, 42)
        for x in range(0, w, step):
            d.line([(x, 0), (x, h)], fill=line_c, width=1)
        for y in range(0, h, step):
            d.line([(0, y), (w, y)], fill=line_c, width=1)
        d.line([(68, 0), (68, h)], fill=(225, 29, 72, 48), width=2)
        d.line([(76, 0), (76, h)], fill=(225, 29, 72, 28), width=1)
        pil.alpha_composite(ov)
        return np.asarray(pil.convert('RGB')).copy()

    return img


def extract_3stage(
    rgba: np.ndarray,
    is_dark_bg: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Tách ảnh minh họa thành 3 tầng như họa sĩ thật vẽ tay (từ VideoPaint painter_engine.py):
      - line_mask: mặt nạ bool các nét biên chính để lập lộ trình bút chì/mực
      - sketch_rgba: lớp phác thảo XDoG độ phân giải gốc + gạch bóng nhẹ
      - wash_rgba: lớp màu nước trong suốt (under-wash) vẫn giữ nét phác rõ ở trên
      - final_rgba: ảnh màu hoàn thiện gốc
    """
    arr = rgba[:, :, :3].copy()
    alpha = rgba[:, :, 3]
    opaque = alpha > 35
    th, tw = arr.shape[:2]

    arr_f = arr.astype(np.float32)
    L = arr_f @ np.array([0.299, 0.587, 0.114], dtype=np.float32)

    g_tiny = ndimage.gaussian_filter(L, sigma=0.55)
    g_fine = ndimage.gaussian_filter(L, sigma=1.60)
    g_mid = ndimage.gaussian_filter(L, sigma=3.20)

    dog_fine = np.maximum(0.0, g_fine - g_tiny)
    dog_mid = np.maximum(0.0, g_mid - g_fine)

    L_sm = ndimage.gaussian_filter(L, sigma=0.85)
    grad_mag = np.hypot(ndimage.sobel(L_sm, axis=1), ndimage.sobel(L_sm, axis=0))

    c1 = ndimage.gaussian_filter(arr_f[..., 0] - arr_f[..., 1], sigma=0.95)
    c2 = ndimage.gaussian_filter(0.5 * (arr_f[..., 0] + arr_f[..., 1]) - arr_f[..., 2], sigma=0.95)
    cmag = np.hypot(
        np.hypot(ndimage.sobel(c1, axis=1), ndimage.sobel(c1, axis=0)),
        np.hypot(ndimage.sobel(c2, axis=1), ndimage.sobel(c2, axis=0)),
    ) * 0.42

    edge_raw = np.maximum(grad_mag, cmag)
    op_grad = edge_raw[opaque & (edge_raw > 2.0)]
    if op_grad.size > 64:
        g_lo = max(14.0, min(42.0, float(np.percentile(op_grad, 54)) * 0.90))
        g_hi = max(g_lo + 28.0, min(165.0, float(np.percentile(op_grad, 92)) * 1.08))
    else:
        g_lo, g_hi = 22.0, 95.0

    grad_norm = np.clip((edge_raw - g_lo) / max(18.0, g_hi - g_lo), 0.0, 1.0)
    ink_trough = np.clip((dog_fine - 3.2) / 14.5, 0.0, 1.0) * 0.88 + np.clip((dog_mid - 4.5) / 22.0, 0.0, 1.0) * 0.36
    edge_ink = np.clip(np.maximum(ink_trough, grad_norm * 0.86), 0.0, 1.0)
    edge_ink = np.where(edge_ink < 0.12, 0.0, np.clip((edge_ink - 0.10) / 0.82, 0.0, 1.0))

    # Gạch bóng chéo nhẹ kiểu phác thảo bút chì
    yy = np.arange(th, dtype=np.float32)[:, None]
    xx = np.arange(tw, dtype=np.float32)[None, :]
    hatch = 0.5 + 0.5 * np.sin((xx * 0.78 + yy * 0.62) * 1.35)
    if is_dark_bg:
        light_depth = np.clip((g_mid - 110.0) / 135.0, 0.0, 1.0)
        shade = light_depth * (0.05 + 0.09 * hatch)
        chalk = np.full_like(arr_f, np.array([241.0, 245.0, 249.0], dtype=np.float32))
        sketch_rgb = np.clip(chalk * 0.84 + arr_f * 0.16, 0, 255).astype(np.uint8)
    else:
        shadow_depth = np.clip((155.0 - g_mid) / 145.0, 0.0, 1.0)
        shade = (shadow_depth ** 1.35) * (0.04 + 0.10 * hatch)
        graphite = np.array([46.0, 40.0, 35.0], dtype=np.float32)
        sketch_rgb = np.clip(graphite * 0.78 + arr_f * 0.22, 20, 120).astype(np.uint8)

    sketch_a = np.clip(np.where(opaque, np.maximum(edge_ink, shade), 0.0), 0.0, 0.96)
    sketch_rgba = np.dstack([sketch_rgb, (sketch_a * 255.0).astype(np.uint8)])
    line_mask = opaque & (edge_ink > 0.26)

    # Lớp màu nước trong suốt (translucent under-wash) giữ nét vẽ rõ ràng ở trên
    arr_soft = np.asarray(Image.fromarray(arr).filter(ImageFilter.GaussianBlur(radius=2.0)), dtype=np.float32)
    if is_dark_bg:
        wash_base = arr_soft * 0.56
        ink_over = np.clip(edge_ink * 0.76, 0.0, 0.82)[..., None]
        wash_rgb = np.clip(wash_base * (1.0 - ink_over) + sketch_rgb.astype(np.float32) * ink_over, 0, 255).astype(np.uint8)
    else:
        mean_c = arr_soft.mean(axis=2, keepdims=True)
        wet = mean_c + (arr_soft - mean_c) * 1.18
        wash_base = np.clip(wet * 0.52 + 255.0 * 0.48, 0.0, 255.0)
        ink_over = np.clip(edge_ink * 0.80, 0.0, 0.84)[..., None]
        wash_rgb = np.clip(wash_base * (1.0 - ink_over) + sketch_rgb.astype(np.float32) * ink_over, 0, 255).astype(np.uint8)

    wash_rgba = np.dstack([wash_rgb, alpha])
    return line_mask, sketch_rgba, wash_rgba, rgba.copy()


def highlighter_sweep(w: int, h: int, rgba_color: tuple[int, int, int, int], seed: int = 0) -> np.ndarray:
    """Dải bút dạ quang vẽ tay hơi nghiêng mềm mại (chữ ký hình ảnh của VideoPaint Studio)."""
    rng = np.random.default_rng(seed + 31)
    pad = 16
    cw, ch = max(40, int(w) + pad * 2), max(24, int(h) + pad)
    im = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y_top = int(ch * 0.24) + int(rng.integers(-2, 3))
    y_bot = int(ch * 0.90) + int(rng.integers(-2, 3))
    skew = int(rng.integers(5, 11))
    poly = [
        (pad - 6 + skew, y_top),
        (cw - pad + 8, y_top + int(rng.integers(-3, 2))),
        (cw - pad + 2 - skew // 2, y_bot),
        (pad - 10, y_bot + int(rng.integers(-2, 3))),
    ]
    d.polygon(poly, fill=rgba_color)
    im = im.filter(ImageFilter.GaussianBlur(radius=1.6))
    return np.asarray(im).copy()


def _strip_accents(s: str) -> str:
    s = unicodedata.normalize('NFD', (s or '').lower().replace('đ', 'd'))
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def detect_cover_tag(title: str, text: str, brand: str = 'AI VIDEO STUDIO PRO') -> str:
    """Nhận diện nhãn chủ đề thương mại tự động trên ảnh bìa (không còn nhãn cũ)."""
    t = _strip_accents(f'{title} {text}')
    rules = [
        (('luong', 'tai chinh', 'dau tu', 'co phieu', 'tiet kiem', 'the tin dung', 'tra gop', 'tien', 'von', 'gia vang', 'lai suat'), 'TÀI CHÍNH & ĐẦU TƯ'),
        (('bat dong san', 'mua nha', 'can ho', 'chung cu', 'so hong', 'dat dai', 'nha dau tu'), 'BẤT ĐỘNG SẢN'),
        (('tri tue nhan tao', 'chatgpt', 'gemini', 'cong nghe', 'phan mem', 'video ai', 'tu dong hoa', 'lap trinh', 'ai '), 'CÔNG NGHỆ & AI'),
        (('thuong hieu', 'marketing', 'ban hang', 'chot don', 'storytelling', 'khach hang', 'tiktok', 'content', 'livestream'), 'MARKETING & BÁN HÀNG'),
        (('khoi nghiep', 'kinh doanh', 'quan ca phe', 'quan ly', 'lanh dao', 'doi nhom', 'ceo', 'doanh nghiep'), 'KINH DOANH THỰC CHIẾN'),
        (('suc khoe', 'ngu', 'gym', 'ky luat', 'thoi quen', 'tap luyen', 'giam can', 'stress'), 'SỨC KHỎE & KỶ LUẬT'),
        (('ngoai ngu', 'tieng anh', 'doc sach', 'hoc tap', 'ky nang', 'dam phan', 'tu duy'), 'KỸ NĂNG & PHÁT TRIỂN'),
        (('luat', 'ban quyen', 'phap ly', 'hop dong', 'toa an'), 'PHÁP LÝ & ĐỜI SỐNG'),
    ]
    for kws, label in rules:
        if any(k in t for k in kws):
            return label
    clean_brand = (brand or 'AI VIDEO STUDIO PRO').strip().upper()[:26]
    return clean_brand or 'AI VIDEO STUDIO PRO'


# =========================================================== hậu kỳ màu phim (từ realism.py)
_VIG_CACHE: dict[tuple[int, int, str], np.ndarray] = {}


def _get_grade_lut(h: int, w: int, look: str) -> tuple[np.ndarray, np.ndarray | None]:
    """Tạo và cache mặt nạ vignette + hệ số màu để mỗi khung hình xử lý < 1.5 ms."""
    key = (h, w, look)
    if key in _VIG_CACHE:
        return _VIG_CACHE[key]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot((xx - w * 0.5) / (w * 0.5), (yy - h * 0.5) / (h * 0.5)) / 1.414
    d2 = np.clip(d, 0.0, 1.0) ** 2.1
    if look == 'warm_cinema':
        vig = (1.0 - 0.15 * d2)[..., None] * np.array([1.025, 1.00, 0.965], dtype=np.float32)[None, None, :]
    elif look == 'noir_thriller':
        vig = (1.0 - 0.28 * d2)[..., None] * np.array([0.94, 0.97, 1.03], dtype=np.float32)[None, None, :]
    else:  # studio_paint
        vig = (1.0 - 0.06 * d2)[..., None] * np.array([1.008, 1.00, 0.99], dtype=np.float32)[None, None, :]
    _VIG_CACHE[key] = vig.astype(np.float32)
    return _VIG_CACHE[key]


def apply_cinema_grade(fr: np.ndarray, look: str = 'studio_paint') -> np.ndarray:
    """Áp dụng lớp màu điện ảnh & vignette nhẹ chuẩn VideoPaint realism.py (vectorized + cached)."""
    lk = str(look or 'studio_paint').lower().strip()
    if lk == 'clean_broadcast':
        return fr
    h, w = fr.shape[:2]
    vig = _get_grade_lut(h, w, lk)
    out = fr.astype(np.float32) * vig
    if lk == 'noir_thriller':
        out = 128.0 + (out - 128.0) * 1.08
    elif lk == 'warm_cinema':
        out += np.array([4.0, 1.5, -3.5], dtype=np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)


def draw_contact_spark(fr: np.ndarray, x: float, y: float, t: float, color: tuple[int, int, int] = (235, 160, 40)) -> None:
    """Hiệu ứng tia sáng/bụi phấn tinh tế ngay đầu bút khi đang vẽ tay (chuẩn VideoPaint)."""
    h, w = fr.shape[:2]
    ix, iy = int(round(x)), int(round(y))
    if ix < 8 or iy < 8 or ix >= w - 8 or iy >= h - 8:
        return
    r = 12
    x0, y0 = max(0, ix - r), max(0, iy - r)
    x1, y1 = min(w, ix + r + 1), min(h, iy + r + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    pulse = 0.55 + 0.45 * math.sin(t * 28.0)
    dist = np.hypot(xx - ix, yy - iy)
    glow = np.clip(1.0 - dist / 10.5, 0.0, 1.0) ** 2.2 * (0.42 * pulse)
    roi = fr[y0:y1, x0:x1].astype(np.float32)
    col = np.array(color, dtype=np.float32)
    roi = roi * (1.0 - glow[..., None]) + col * glow[..., None]
    fr[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)

