# -*- coding: utf-8 -*-
"""Tạo bộ nhận diện thương hiệu & logo mới cho AI Video Studio Pro.
Xuất:
  - engine/assets/logo.png       (900x420 RGBA, nền trong suốt)
  - web/public/logo.png          (bản sao cho web)
  - web/public/icon-180.png      (180x180 favicon / apple-touch-icon)
  - web/public/icon-512.png      (512x512 PWA icon)
  - web/public/manifest.webmanifest
"""
import json, math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_PATH = os.path.join(HERE, 'assets', 'fonts', 'Montserrat.ttf')
WEB_PUBLIC = os.path.join(ROOT, 'web', 'public')


def get_font(size, weight='ExtraBold'):
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def make_gradient_square(size, c1=(37, 99, 235), c2=(124, 58, 237), c3=(14, 165, 233)):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / max(1, size - 1)
    t1 = np.clip(0.58 * xx + 0.42 * yy, 0.0, 1.0)[..., None]
    glow = np.exp(-(((xx - 0.22) ** 2 + (yy - 0.18) ** 2) / 0.14))[..., None]
    rgb = np.array(c1) * (1 - t1) + np.array(c2) * t1
    rgb = rgb * (1 - 0.42 * glow) + np.array(c3) * (0.42 * glow)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def draw_emblem(size=512, pad=0, radius_ratio=0.24):
    """Biểu tượng hình học hiện đại: nút Play điện ảnh kết hợp nét cọ sáng tạo vàng-xanh."""
    ss = 2  # supersampling cho viền sắc mịn
    S = size * ss
    inner = (size - 2 * pad) * ss
    p = pad * ss
    rad = int(inner * radius_ratio)

    base = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    grad = Image.fromarray(make_gradient_square(inner)).convert('RGBA')
    mask = Image.new('L', (inner, inner), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner - 1, inner - 1), radius=rad, fill=255)

    # Bóng mềm dưới badge
    if pad > 0:
        sh = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((p, p + int(S * 0.025), p + inner - 1, p + inner - 1 + int(S * 0.025)),
                                             radius=rad, fill=(37, 99, 235, 95))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(S * 0.04))))

    badge = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
    badge.paste(grad, (0, 0), mask)

    # Viền sáng tinh tế trên cạnh badge
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle((int(inner * 0.025), int(inner * 0.025), inner - int(inner * 0.025), inner - int(inner * 0.025)),
                         radius=int(rad * 0.92), outline=(255, 255, 255, 85), width=max(2, int(inner * 0.018)))

    # Quầng sáng mờ góc dưới phải
    orb = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
    ImageDraw.Draw(orb).ellipse((int(inner * 0.42), int(inner * 0.48), int(inner * 1.15), int(inner * 1.18)),
                                fill=(251, 191, 36, 90))
    orb = orb.filter(ImageFilter.GaussianBlur(int(inner * 0.14)))
    masked_orb = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
    masked_orb.paste(orb, (0, 0), mask)
    badge.alpha_composite(masked_orb)

    # Nét cọ năng động (brush swoosh) chạy chéo dưới tam giác Play
    sw = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sw)
    pts = []
    for i in range(48):
        u = i / 47.0
        x = inner * (0.14 + 0.72 * u)
        y = inner * (0.76 - 0.18 * math.sin(u * math.pi * 0.85) - 0.16 * (u ** 1.7))
        w = inner * (0.022 + 0.045 * math.sin(u * math.pi))
        pts.append((x, y, w))
    for i in range(len(pts) - 1):
        x0, y0, w0 = pts[i]
        x1, y1, w1 = pts[i + 1]
        u = i / (len(pts) - 1)
        col = (
            int(56 + (251 - 56) * u),
            int(189 + (191 - 189) * u),
            int(248 + (36 - 248) * u),
            245,
        )
        sd.line([(x0, y0), (x1, y1)], fill=col, width=max(3, int((w0 + w1) * 0.9)))
    badge.alpha_composite(sw)

    # Nút Play bo góc trắng nổi bật
    cx, cy = inner * 0.50, inner * 0.45
    r = inner * 0.24
    tri = [
        (cx - r * 0.68, cy - r * 0.88),
        (cx - r * 0.68, cy + r * 0.88),
        (cx + r * 1.02, cy),
    ]
    # Bóng nhẹ dưới nút Play
    ps = Image.new('RGBA', (inner, inner), (0, 0, 0, 0))
    ImageDraw.Draw(ps).polygon([(x, y + inner * 0.03) for x, y in tri], fill=(15, 23, 42, 75))
    badge.alpha_composite(ps.filter(ImageFilter.GaussianBlur(int(inner * 0.03))))

    ImageDraw.Draw(badge).polygon(tri, fill=(255, 255, 255, 255))

    # Ngôi sao AI nhỏ 4 cánh ở góc trên phải
    sx, sy, sr = inner * 0.77, inner * 0.24, inner * 0.095
    star = []
    for i in range(8):
        ang = i * math.pi / 4.0 - math.pi / 2.0
        rr = sr if i % 2 == 0 else sr * 0.30
        star.append((sx + rr * math.cos(ang), sy + rr * math.sin(ang)))
    ImageDraw.Draw(badge).polygon(star, fill=(253, 224, 71, 255))

    base.alpha_composite(badge, (p, p))
    return base.resize((size, size), Image.LANCZOS)


def draw_wordmark(out_path):
    """Logo ngang 900x420 RGBA cho tiêu đề video, ảnh bìa và trang web."""
    W, H = 900, 320
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    emblem = draw_emblem(size=256, pad=18, radius_ratio=0.26)
    canvas.alpha_composite(emblem, (18, (H - 256) // 2))

    d = ImageDraw.Draw(canvas)
    f_main = get_font(86, 'ExtraBold')
    f_sub = get_font(54, 'ExtraBold')
    f_tag = get_font(25, 'SemiBold')

    tx = 292
    # Dòng 1: AI VIDEO
    d.text((tx, 52), 'AI VIDEO', font=f_main, fill=(15, 23, 42, 255))
    # Dòng 2: STUDIO PRO (badge chữ tím xanh hiện đại)
    d.text((tx, 146), 'STUDIO', font=f_sub, fill=(37, 99, 235, 255))
    studio_w = d.textlength('STUDIO ', font=f_sub)
    pro_x = int(tx + studio_w + 4)
    pro_w = int(d.textlength('PRO', font=f_sub)) + 30
    d.rounded_rectangle((pro_x, 150, pro_x + pro_w, 212), radius=14, fill=(124, 58, 237, 255))
    d.text((pro_x + 15, 146), 'PRO', font=f_sub, fill=(255, 255, 255, 255))
    # Dòng 3: Tagline thương mại
    d.text((tx + 2, 224), 'SÁNG TẠO VIDEO TỰ ĐỘNG', font=f_tag, fill=(71, 85, 105, 255))

    canvas.save(out_path, optimize=True)


def main():
    os.makedirs(WEB_PUBLIC, exist_ok=True)
    logo_path = os.path.join(HERE, 'assets', 'logo.png')
    draw_wordmark(logo_path)
    shutil.copy2(logo_path, os.path.join(WEB_PUBLIC, 'logo.png'))

    icon512 = draw_emblem(size=512, pad=20, radius_ratio=0.22)
    icon512.save(os.path.join(WEB_PUBLIC, 'icon-512.png'), optimize=True)
    icon180 = icon512.resize((180, 180), Image.LANCZOS)
    icon180.save(os.path.join(WEB_PUBLIC, 'icon-180.png'), optimize=True)

    manifest = {
        'name': 'AI Video Studio Pro',
        'short_name': 'Studio Pro',
        'description': 'Nền tảng sản xuất Video AI tự động đa phong cách chuẩn thương mại.',
        'start_url': '/',
        'display': 'standalone',
        'background_color': '#0b1120',
        'theme_color': '#2563eb',
        'icons': [
            {'src': '/icon-180.png', 'sizes': '180x180', 'type': 'image/png'},
            {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'},
        ],
    }
    with open(os.path.join(WEB_PUBLIC, 'manifest.webmanifest'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)

    print('Generated:', logo_path, 'icon-180.png, icon-512.png, manifest.webmanifest')


if __name__ == '__main__':
    main()
