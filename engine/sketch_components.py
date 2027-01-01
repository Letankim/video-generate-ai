# -*- coding: utf-8 -*-
"""Hệ thống sinh 10.240+ thành phần minh họa vẽ tay (40 lĩnh vực đời sống & thương mại).

Đặc điểm:
- Vẽ supersampling 2x (1200x1200 RGBA -> downsample LANCZOS về `size x size`) để nét mực siêu mượt.
- Nét mực chì/bút dạ hữu cơ rung nhẹ tự nhiên (#1E1B18) + mảng màu nước pastel lệch nhẹ kiểu editorial.
- Tương thích 100% với `VP.extract_3stage()` & `stroke.plan()` để bàn tay vẽ từng nét + tô màu nước thật.
- 72 motif nền tảng đa lớp × 16 trạng thái ngữ nghĩa × 20 bảng màu lĩnh vực × huy hiệu viết tay tùy chọn.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import unicodedata
from functools import lru_cache
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(HERE, 'component_catalog.json')
HAND_FONT_PATH = os.path.join(HERE, 'assets', 'PatrickHand-Regular.ttf')

INK = (30, 27, 24, 255)
INK_SOFT = (74, 68, 62, 235)
WHITE = (255, 255, 255, 255)
CREAM = (252, 248, 236, 255)
SKIN = (252, 206, 162, 255)
SKIN_SH = (239, 178, 128, 255)
SHADOW_FLOOR = (30, 27, 24, 34)

# 12 bảng màu lĩnh vực kiểu editorial màu nước ấm (không neon chói)
PALETTES: dict[str, dict[str, tuple[int, int, int, int]]] = {
    'psych':      {'main': (155, 118, 214, 255), 'sub': (232, 218, 252, 255), 'accent': (232, 122, 46, 255), 'blob': (241, 232, 252, 200), 'dark': (86, 56, 148, 255)},
    'finance':    {'main': (36, 162, 120, 255),  'sub': (204, 242, 224, 255), 'accent': (236, 174, 44, 255), 'blob': (224, 246, 234, 200), 'dark': (18, 102, 74, 255)},
    'tech':       {'main': (56, 128, 224, 255),  'sub': (210, 230, 255, 255), 'accent': (56, 189, 214, 255), 'blob': (224, 238, 255, 200), 'dark': (26, 72, 152, 255)},
    'business':   {'main': (52, 86, 139, 255),   'sub': (214, 226, 242, 255), 'accent': (218, 112, 44, 255), 'blob': (228, 235, 246, 200), 'dark': (32, 52, 88, 255)},
    'marketing':  {'main': (232, 112, 68, 255),  'sub': (255, 224, 210, 255), 'accent': (242, 188, 46, 255), 'blob': (255, 236, 226, 200), 'dark': (168, 56, 30, 255)},
    'health':     {'main': (222, 92, 104, 255),  'sub': (254, 220, 224, 255), 'accent': (52, 176, 138, 255), 'blob': (254, 234, 236, 200), 'dark': (152, 44, 56, 255)},
    'education':  {'main': (226, 156, 38, 255),  'sub': (254, 240, 198, 255), 'accent': (62, 128, 216, 255), 'blob': (254, 244, 214, 200), 'dark': (154, 96, 18, 255)},
    'legal':      {'main': (112, 88, 72, 255),   'sub': (236, 226, 214, 255), 'accent': (188, 66, 56, 255),  'blob': (242, 235, 226, 200), 'dark': (68, 52, 40, 255)},
    'realestate': {'main': (198, 102, 62, 255),  'sub': (248, 226, 210, 255), 'accent': (72, 148, 128, 255), 'blob': (248, 236, 224, 200), 'dark': (130, 58, 30, 255)},
    'food':       {'main': (216, 128, 52, 255),  'sub': (254, 234, 204, 255), 'accent': (168, 58, 48, 255),  'blob': (252, 240, 218, 200), 'dark': (142, 74, 22, 255)},
    'eco':        {'main': (64, 168, 92, 255),   'sub': (212, 244, 218, 255), 'accent': (108, 186, 218, 255),'blob': (224, 248, 228, 200), 'dark': (34, 108, 54, 255)},
    'lifestyle':  {'main': (214, 104, 148, 255), 'sub': (252, 224, 236, 255), 'accent': (238, 174, 58, 255), 'blob': (252, 236, 244, 200), 'dark': (144, 50, 88, 255)},
    'heritage':   {'main': (196, 56, 48, 255),   'sub': (252, 226, 216, 255), 'accent': (230, 174, 46, 255), 'blob': (252, 238, 228, 200), 'dark': (134, 32, 26, 255)},
    'parenting':  {'main': (234, 136, 92, 255),  'sub': (255, 234, 220, 255), 'accent': (82, 168, 188, 255), 'blob': (255, 242, 232, 200), 'dark': (158, 76, 42, 255)},
    'craft':      {'main': (62, 108, 146, 255),  'sub': (216, 232, 244, 255), 'accent': (206, 118, 64, 255), 'blob': (230, 240, 248, 200), 'dark': (34, 64, 92, 255)},
    'mindful':    {'main': (76, 154, 142, 255),  'sub': (216, 242, 236, 255), 'accent': (214, 168, 94, 255), 'blob': (230, 246, 242, 200), 'dark': (42, 96, 88, 255)},
    'civic':      {'main': (44, 92, 168, 255),   'sub': (214, 228, 250, 255), 'accent': (212, 54, 54, 255),  'blob': (228, 238, 252, 200), 'dark': (24, 52, 108, 255)},
    'creator':    {'main': (224, 72, 118, 255),  'sub': (254, 220, 232, 255), 'accent': (244, 174, 38, 255), 'blob': (254, 236, 242, 200), 'dark': (148, 34, 72, 255)},
    'quant':      {'main': (24, 148, 132, 255),  'sub': (206, 242, 236, 255), 'accent': (236, 158, 36, 255), 'blob': (224, 248, 244, 200), 'dark': (14, 92, 82, 255)},
    'cinema':     {'main': (138, 76, 198, 255),  'sub': (234, 220, 252, 255), 'accent': (236, 124, 52, 255), 'blob': (242, 234, 254, 200), 'dark': (82, 38, 128, 255)},
    'retail_amber':  {'main': (218, 118, 42, 255),  'sub': (255, 232, 208, 255), 'accent': (44, 148, 132, 255), 'blob': (255, 240, 224, 200), 'dark': (146, 68, 18, 255)},
    'tax_slate':     {'main': (74, 96, 122, 255),   'sub': (218, 228, 240, 255), 'accent': (198, 72, 62, 255),  'blob': (232, 238, 246, 200), 'dark': (38, 54, 74, 255)},
    'wellness_sage': {'main': (92, 148, 116, 255),  'sub': (220, 240, 228, 255), 'accent': (224, 152, 74, 255), 'blob': (234, 246, 238, 200), 'dark': (48, 92, 68, 255)},
    'travel_ocean':  {'main': (36, 134, 178, 255),  'sub': (206, 236, 250, 255), 'accent': (242, 144, 54, 255), 'blob': (224, 244, 252, 200), 'dark': (18, 78, 112, 255)},
}

# =========================================================== primitives vẽ tay 2x
CANVAS = 1200


class _Sketch:
    """Bút vẽ tay hữu cơ trên canvas RGBA 1200×1200 (2× supersampling)."""

    def __init__(self, seed: int):
        self.rng = random.Random(seed)
        self.im = Image.new('RGBA', (CANVAS, CANVAS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im, 'RGBA')

    def _wobble_seg(self, p0, p1, amp=3.2, step=34.0):
        x0, y0 = p0
        x1, y1 = p1
        dist = math.hypot(x1 - x0, y1 - y0)
        n = max(2, int(dist / step))
        nx, ny = (-(y1 - y0) / (dist or 1.0), (x1 - x0) / (dist or 1.0))
        pts = [(x0, y0)]
        for i in range(1, n):
            t = i / float(n)
            j = self.rng.uniform(-amp, amp) * math.sin(math.pi * t)
            pts.append((x0 + (x1 - x0) * t + nx * j, y0 + (y1 - y0) * t + ny * j))
        pts.append((x1, y1))
        return pts

    def line(self, p0, p1, col=INK, w=11, amp=2.8):
        pts = self._wobble_seg(p0, p1, amp=amp)
        self.d.line(pts, fill=col, width=w, joint='curve')
        r = max(2, w // 2)
        for px, py in (pts[0], pts[-1]):
            self.d.ellipse((px - r, py - r, px + r, py + r), fill=col)

    def polyline(self, pts, col=INK, w=11, close=False, fill=None, off=(5, 5), amp=2.4):
        if len(pts) < 2:
            return
        if fill is not None and len(pts) >= 3:
            fpts = [(x + off[0], y + off[1]) for x, y in pts]
            self.d.polygon(fpts, fill=fill)
        full = []
        n = len(pts)
        for i in range(n - 1):
            full.extend(self._wobble_seg(pts[i], pts[i + 1], amp=amp))
        if close:
            full.extend(self._wobble_seg(pts[-1], pts[0], amp=amp))
        if col is not None:
            self.d.line(full, fill=col, width=w, joint='curve')

    def ellipse(self, cx, cy, rx, ry, fill=None, col=INK, w=11, off=(4, 5), amp=2.2):
        if fill is not None:
            self.d.ellipse((cx - rx + off[0], cy - ry + off[1], cx + rx + off[0], cy + ry + off[1]), fill=fill)
        if col is not None:
            pts = []
            steps = max(24, int((rx + ry) * 0.16))
            for i in range(steps + 1):
                a = 2 * math.pi * i / steps
                j = self.rng.uniform(-amp, amp)
                pts.append((cx + (rx + j) * math.cos(a), cy + (ry + j) * math.sin(a)))
            self.d.line(pts, fill=col, width=w, joint='curve')

    def rrect(self, x0, y0, x1, y1, r=28, fill=None, col=INK, w=11, off=(5, 5)):
        if fill is not None:
            self.d.rounded_rectangle((x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), radius=r, fill=fill)
        if col is not None:
            self.d.rounded_rectangle((x0, y0, x1, y1), radius=r, outline=col, width=w)

    def blob(self, cx=600, cy=585, r=365, col=(230, 240, 255, 195)):
        pts = []
        for i in range(44):
            a = 2 * math.pi * i / 44.0
            rr = r * (1.0 + 0.08 * math.sin(3 * a + self.rng.uniform(-0.1, 0.1)) + 0.05 * math.cos(2 * a))
            pts.append((cx + rr * math.cos(a), cy + rr * 0.88 * math.sin(a)))
        self.d.polygon(pts, fill=col)

    def shadow(self, cx=600, cy=965, rx=290, ry=28):
        self.d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=SHADOW_FLOOR)

    def hatch(self, x0, y0, x1, y1, step=28, col=INK_SOFT, w=4):
        for x in range(int(x0), int(x1), step):
            self.line((x, y0), (x + 18, y1), col=col, w=w, amp=1.5)

    def arrow(self, p0, p1, col=INK, w=13, head=36):
        self.line(p0, p1, col=col, w=w, amp=2.2)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        for da in (2.52, -2.52):
            self.line(p1, (p1[0] + head * math.cos(ang + da), p1[1] + head * math.sin(ang + da)), col=col, w=w, amp=1.4)

    def sparkle(self, cx, cy, r=28, col=(244, 184, 46, 255)):
        pts = []
        for i in range(8):
            a = i * math.pi / 4.0
            rr = r if i % 2 == 0 else r * 0.34
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        self.d.polygon(pts, fill=col)
        self.d.line(pts + [pts[0]], fill=INK, width=5, joint='curve')

    def rays(self, cx, cy, r0, r1, angles, col=INK, w=9):
        for deg in angles:
            a = math.radians(deg)
            self.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                      (cx + r1 * math.cos(a), cy + r1 * math.sin(a)), col=col, w=w, amp=1.5)

    def arc(self, bbox, start, end, col=INK, w=11):
        self.d.arc(bbox, start=start, end=end, fill=col, width=w)


# =========================================================== 40 motif vẽ tay đa lớp
def _m_brain_neural(sk: _Sketch, p):
    sk.blob(600, 560, 350, p['blob'])
    sk.shadow(600, 945, 250, 26)
    # Brain lobes
    sk.ellipse(470, 515, 165, 150, fill=p['sub'], col=INK, w=12)
    sk.ellipse(730, 515, 165, 150, fill=p['sub'], col=INK, w=12)
    sk.ellipse(445, 625, 145, 125, fill=p['main'], col=INK, w=12)
    sk.ellipse(755, 625, 145, 125, fill=p['main'], col=INK, w=12)
    sk.ellipse(600, 440, 140, 105, fill=p['sub'], col=INK, w=11)
    # Brain stem
    sk.rrect(545, 690, 655, 865, r=32, fill=p['sub'], col=INK, w=11)
    # Sulci curves
    sk.line((600, 355), (600, 710), col=INK, w=9)
    sk.arc((365, 450, 550, 610), 20, 170, col=INK, w=9)
    sk.arc((650, 450, 835, 610), 10, 160, col=INK, w=9)
    sk.arc((410, 560, 560, 700), 190, 350, col=INK, w=8)
    sk.arc((640, 560, 790, 700), 190, 350, col=INK, w=8)
    # Neural nodes + links
    nodes = [(430, 480), (505, 575), (700, 465), (765, 595), (600, 520)]
    for i in range(len(nodes) - 1):
        sk.line(nodes[i], nodes[i + 1], col=p['accent'], w=6, amp=1.2)
    for nx, ny in nodes:
        sk.ellipse(nx, ny, 22, 22, fill=p['accent'], col=INK, w=6, off=(0, 0))
    sk.rays(600, 430, 225, 275, (-130, -90, -50), col=p['accent'], w=9)


def _m_smartphone_feed(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 965, 240, 24)
    # Phone body
    sk.rrect(415, 215, 785, 895, r=48, fill=p['dark'], col=INK, w=14)
    sk.rrect(445, 280, 755, 800, r=20, fill=WHITE, col=INK, w=9, off=(0, 0))
    sk.ellipse(600, 848, 22, 22, fill=p['sub'], col=INK, w=6, off=(0, 0))
    sk.line((555, 248), (645, 248), col=WHITE, w=7, amp=0.5)
    # Feed cards inside screen
    sk.rrect(470, 315, 730, 465, r=18, fill=p['sub'], col=INK, w=7, off=(3, 3))
    sk.ellipse(520, 365, 28, 28, fill=p['accent'], col=INK, w=6, off=(0, 0))
    sk.line((565, 355), (705, 355), col=INK, w=7, amp=1.0)
    sk.line((565, 385), (675, 385), col=INK_SOFT, w=6, amp=1.0)
    sk.rrect(490, 412, 710, 444, r=10, fill=p['main'], col=INK, w=5, off=(0, 0))
    sk.rrect(470, 492, 730, 625, r=18, fill=CREAM, col=INK, w=7, off=(3, 3))
    sk.line((495, 535), (700, 535), col=INK, w=8)
    sk.line((495, 572), (650, 572), col=INK_SOFT, w=7)
    # Notification hearts / bubbles floating
    sk.ellipse(830, 350, 52, 42, fill=p['accent'], col=INK, w=9)
    sk.ellipse(360, 535, 44, 44, fill=p['main'], col=INK, w=9)
    sk.line((342, 535), (378, 535), col=WHITE, w=7, amp=0.5)
    sk.line((360, 517), (360, 553), col=WHITE, w=7, amp=0.5)
    sk.sparkle(845, 270, 26, p['accent'])
    # Hand thumb peeking
    sk.ellipse(395, 680, 52, 34, fill=SKIN, col=INK, w=10)
    sk.ellipse(805, 640, 48, 30, fill=SKIN, col=INK, w=10)


def _m_battery_energy(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 930, 270, 24)
    # Battery shell horizontal
    sk.rrect(250, 405, 895, 735, r=42, fill=WHITE, col=INK, w=14)
    sk.rrect(895, 495, 955, 645, r=18, fill=p['dark'], col=INK, w=12)
    # 4 charge bars
    bar_cols = [p['main'], p['main'], p['accent'], p['sub']]
    for i, bc in enumerate(bar_cols):
        bx = 290 + i * 145
        sk.rrect(bx, 445, bx + 118, 695, r=18, fill=bc, col=INK, w=9)
    # Lightning bolt center
    bolt = [(605, 275), (505, 575), (600, 575), (545, 830), (695, 520), (598, 520)]
    sk.polyline(bolt, fill=p['accent'], col=INK, w=11, close=True)
    sk.rays(600, 285, 85, 130, (-125, -90, -55), col=p['accent'], w=8)


def _m_alarm_alert(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 935, 250, 24)
    # Classic ringing alarm clock
    sk.ellipse(395, 315, 78, 62, fill=p['accent'], col=INK, w=11)
    sk.ellipse(805, 315, 78, 62, fill=p['accent'], col=INK, w=11)
    sk.line((455, 800), (395, 905), col=INK, w=14)
    sk.line((745, 800), (805, 905), col=INK, w=14)
    sk.ellipse(600, 585, 250, 250, fill=p['main'], col=INK, w=14)
    sk.ellipse(600, 585, 200, 200, fill=WHITE, col=INK, w=10, off=(0, 0))
    # Tick marks
    for deg in (0, 90, 180, 270):
        a = math.radians(deg)
        sk.line((600 + 150 * math.cos(a), 585 + 150 * math.sin(a)),
                (600 + 180 * math.cos(a), 585 + 180 * math.sin(a)), col=INK, w=10, amp=0.8)
    sk.line((600, 585), (600, 455), col=INK, w=13)
    sk.line((600, 585), (710, 625), col=p['accent'], w=11)
    sk.ellipse(600, 585, 18, 18, fill=INK, col=INK, w=4, off=(0, 0))
    # Ring waves
    sk.rays(345, 285, 55, 105, (140, 175, 210), col=p['accent'], w=9)
    sk.rays(855, 285, 55, 105, (-30, 5, 40), col=p['accent'], w=9)


def _m_growth_chart(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 945, 310, 24)
    # Board frame
    sk.rrect(255, 265, 945, 865, r=30, fill=WHITE, col=INK, w=13)
    # Grid lines
    for gy in (420, 560, 700):
        sk.line((310, gy), (890, gy), col=(218, 224, 232, 255), w=4, amp=0.8)
    # Rising bars
    bars = [(340, 690, p['sub']), (465, 600, p['sub']), (590, 495, p['main']), (715, 375, p['accent'])]
    for bx, top, col in bars:
        sk.rrect(bx, top, bx + 86, 800, r=14, fill=col, col=INK, w=10)
    # Axes
    sk.line((305, 805), (900, 805), col=INK, w=12)
    sk.line((305, 325), (305, 805), col=INK, w=12)
    # Trend curve arrow
    sk.polyline([(360, 665), (505, 565), (630, 470), (770, 340)], col=p['dark'], w=11, amp=1.8)
    sk.arrow((715, 385), (845, 290), col=p['dark'], w=11, head=34)
    sk.sparkle(855, 260, 24, p['accent'])


def _m_money_wealth(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 945, 290, 24)
    # Stacked coins left
    for i in range(5):
        cy = 835 - i * 48
        sk.rrect(260, cy - 22, 470, cy + 28, r=18, fill=p['accent'], col=INK, w=9)
        sk.ellipse(365, cy - 18, 105, 26, fill=(254, 230, 138, 255), col=INK, w=8, off=(0, 0))
    # Banknotes bundle right
    sk.rrect(500, 515, 920, 740, r=24, fill=p['main'], col=INK, w=12)
    sk.rrect(520, 470, 940, 695, r=24, fill=p['sub'], col=INK, w=12)
    sk.ellipse(730, 582, 74, 62, fill=WHITE, col=INK, w=9, off=(0, 0))
    # Coin badge in center
    sk.rrect(685, 470, 775, 695, r=8, fill=p['accent'], col=INK, w=8, off=(0, 0))
    # Floating gold coin
    sk.ellipse(620, 320, 88, 88, fill=p['accent'], col=INK, w=12)
    sk.ellipse(620, 320, 64, 64, fill=(254, 230, 138, 255), col=INK, w=7, off=(0, 0))
    sk.line((620, 272), (620, 368), col=INK, w=9)
    sk.sparkle(485, 290, 24, p['accent'])
    sk.sparkle(830, 330, 28, p['accent'])


def _m_piggy_vault(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 930, 260, 24)
    # Piggy legs
    sk.rrect(415, 765, 495, 895, r=22, fill=p['main'], col=INK, w=11)
    sk.rrect(675, 765, 755, 895, r=22, fill=p['main'], col=INK, w=11)
    # Ear + body + snout
    sk.polyline([(455, 425), (425, 305), (535, 380)], fill=p['sub'], col=INK, w=11, close=True)
    sk.ellipse(595, 605, 260, 200, fill=p['sub'], col=INK, w=14)
    sk.ellipse(845, 605, 68, 56, fill=p['main'], col=INK, w=12)
    sk.ellipse(828, 598, 9, 14, fill=INK, col=INK, w=2, off=(0, 0))
    sk.ellipse(862, 598, 9, 14, fill=INK, col=INK, w=2, off=(0, 0))
    sk.ellipse(725, 535, 16, 18, fill=INK, col=INK, w=2, off=(0, 0))
    # Coin slot + falling coin
    sk.line((535, 435), (655, 435), col=INK, w=14, amp=0.5)
    sk.ellipse(595, 285, 68, 68, fill=p['accent'], col=INK, w=11)
    sk.line((595, 248), (595, 322), col=INK, w=8)
    sk.arrow((595, 360), (595, 422), col=p['dark'], w=9, head=22)


def _m_ai_robot_chip(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 945, 250, 24)
    # Chip pins
    for k in range(4):
        pos = 405 + k * 128
        sk.line((pos, 265), (pos, 350), col=INK, w=12)
        sk.line((pos, 820), (pos, 905), col=INK, w=12)
        sk.line((265, pos), (350, pos), col=INK, w=12)
        sk.line((820, pos), (905, pos), col=INK, w=12)
    # Square CPU body
    sk.rrect(345, 345, 825, 825, r=44, fill=p['main'], col=INK, w=14)
    sk.rrect(415, 415, 755, 755, r=28, fill=WHITE, col=INK, w=10, off=(0, 0))
    # Inner glowing core / friendly AI face
    sk.rrect(460, 485, 710, 685, r=36, fill=p['sub'], col=INK, w=9, off=(0, 0))
    sk.ellipse(535, 575, 26, 30, fill=p['dark'], col=INK, w=5, off=(0, 0))
    sk.ellipse(635, 575, 26, 30, fill=p['dark'], col=INK, w=5, off=(0, 0))
    sk.arc((545, 585, 625, 650), 10, 170, col=INK, w=9)
    # Sparks
    sk.sparkle(865, 285, 28, p['accent'])
    sk.sparkle(315, 305, 22, p['accent'])


def _m_laptop_workspace(sk: _Sketch, p):
    sk.blob(600, 580, 360, p['blob'])
    sk.shadow(600, 910, 330, 26)
    # Screen
    sk.rrect(300, 290, 900, 725, r=32, fill=p['dark'], col=INK, w=14)
    sk.rrect(330, 320, 870, 695, r=18, fill=WHITE, col=INK, w=8, off=(0, 0))
    # Code / UI lines inside screen
    sk.rrect(365, 360, 595, 515, r=14, fill=p['sub'], col=INK, w=7)
    sk.rrect(625, 360, 835, 425, r=14, fill=p['accent'], col=INK, w=7)
    sk.rrect(625, 450, 835, 515, r=14, fill=p['main'], col=INK, w=7)
    for i, rw in enumerate((420, 360, 290)):
        sk.line((365, 565 + i * 38), (365 + rw, 565 + i * 38), col=INK_SOFT, w=9)
    # Keyboard base
    sk.polyline([(230, 835), (305, 725), (895, 725), (970, 835)], fill=p['sub'], col=INK, w=13, close=True)
    sk.rrect(510, 765, 690, 795, r=10, fill=WHITE, col=INK, w=7, off=(0, 0))
    sk.sparkle(915, 250, 24, p['accent'])


def _m_hourglass_clock(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 955, 240, 24)
    # Top & bottom caps
    sk.rrect(370, 225, 830, 295, r=24, fill=p['dark'], col=INK, w=12)
    sk.rrect(370, 845, 830, 915, r=24, fill=p['dark'], col=INK, w=12)
    # Glass bulbs
    sk.polyline([(420, 295), (780, 295), (635, 565), (565, 565)], fill=p['sub'], col=INK, w=12, close=True)
    sk.polyline([(565, 575), (635, 575), (780, 845), (420, 845)], fill=p['sub'], col=INK, w=12, close=True)
    # Golden sand
    sk.polyline([(478, 375), (722, 375), (618, 540), (582, 540)], fill=p['accent'], col=INK, w=7, close=True)
    sk.polyline([(600, 680), (748, 835), (452, 835)], fill=p['accent'], col=INK, w=7, close=True)
    for dy in (585, 618, 650):
        sk.ellipse(600, dy, 7, 7, fill=p['accent'], col=INK, w=2, off=(0, 0))


def _m_heart_wellness(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 935, 220, 22)
    # Bold editorial heart
    sk.ellipse(480, 465, 165, 160, fill=p['main'], col=None)
    sk.ellipse(720, 465, 165, 160, fill=p['main'], col=None)
    sk.polyline([(335, 535), (600, 845), (865, 535)], fill=p['main'], col=None, close=True)
    sk.arc((315, 305, 635, 625), 145, 360, col=INK, w=14)
    sk.arc((565, 305, 885, 625), 180, 395, col=INK, w=14)
    sk.line((342, 558), (600, 855), col=INK, w=14)
    sk.line((858, 558), (600, 855), col=INK, w=14)
    # ECG heartbeat line
    ecg = [(350, 575), (470, 575), (520, 470), (575, 675), (630, 515), (675, 575), (850, 575)]
    sk.polyline(ecg, col=WHITE, w=14, amp=0.5)
    sk.sparkle(850, 305, 26, p['accent'])


def _m_sleep_moon(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 935, 240, 22)
    # Crescent moon
    sk.ellipse(575, 555, 235, 235, fill=p['accent'], col=INK, w=14)
    sk.ellipse(665, 495, 195, 195, fill=p['blob'], col=None, off=(0, 0))
    sk.arc((470, 300, 860, 690), 115, 260, col=INK, w=12)
    # Clouds
    sk.ellipse(425, 765, 95, 62, fill=WHITE, col=INK, w=10)
    sk.ellipse(525, 745, 115, 74, fill=WHITE, col=INK, w=10)
    sk.ellipse(640, 770, 95, 58, fill=WHITE, col=INK, w=10)
    # Zzz & stars
    sk.sparkle(825, 365, 30, p['main'])
    sk.sparkle(365, 360, 22, p['main'])
    sk.sparkle(865, 560, 20, p['accent'])


def _m_lightbulb_idea(sk: _Sketch, p):
    sk.blob(600, 560, 340, p['blob'])
    sk.shadow(600, 945, 200, 22)
    sk.rays(600, 480, 260, 330, (-150, -120, -90, -60, -30, 0, 180), col=p['accent'], w=11)
    sk.ellipse(600, 480, 195, 195, fill=p['accent'], col=INK, w=14)
    sk.rrect(505, 645, 695, 780, r=28, fill=p['sub'], col=INK, w=12)
    sk.rrect(525, 780, 675, 845, r=22, fill=p['dark'], col=INK, w=12)
    sk.line((555, 705), (645, 705), col=INK, w=9)
    sk.line((555, 745), (645, 745), col=INK, w=9)
    # Filament
    sk.polyline([(555, 635), (555, 510), (600, 460), (645, 510), (645, 635)], col=INK, w=10)
    sk.sparkle(820, 315, 26, WHITE)


def _m_rocket_launch(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    # Exhaust flame
    sk.polyline([(530, 745), (600, 945), (670, 745)], fill=p['accent'], col=INK, w=11, close=True)
    sk.polyline([(560, 745), (600, 860), (640, 745)], fill=(254, 238, 150, 255), col=None, close=True)
    # Fins
    sk.polyline([(475, 600), (355, 765), (485, 735)], fill=p['accent'], col=INK, w=11, close=True)
    sk.polyline([(725, 600), (845, 765), (715, 735)], fill=p['accent'], col=INK, w=11, close=True)
    # Rocket body
    sk.ellipse(600, 520, 128, 255, fill=WHITE, col=INK, w=14)
    sk.polyline([(510, 370), (600, 235), (690, 370)], fill=p['main'], col=INK, w=12, close=True)
    sk.ellipse(600, 495, 56, 56, fill=p['sub'], col=INK, w=11)
    sk.ellipse(600, 495, 34, 34, fill=p['main'], col=INK, w=6, off=(0, 0))
    sk.sparkle(360, 340, 24, p['accent'])
    sk.sparkle(845, 410, 20, p['main'])


def _m_target_bullseye(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 940, 240, 24)
    for r, col in ((255, p['main']), (185, WHITE), (118, p['accent']), (52, p['main'])):
        sk.ellipse(585, 585, r, r, fill=col, col=INK, w=12, off=(0, 0))
    # Dart hitting center
    sk.line((585, 585), (865, 315), col=INK, w=15)
    sk.polyline([(825, 315), (905, 275), (865, 355)], fill=p['accent'], col=INK, w=9, close=True)
    sk.sparkle(420, 315, 24, p['accent'])


def _m_scale_justice(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 935, 270, 24)
    # Pillar & base
    sk.rrect(445, 845, 755, 905, r=18, fill=p['dark'], col=INK, w=12)
    sk.rrect(575, 325, 625, 855, r=14, fill=p['main'], col=INK, w=11)
    sk.line((320, 395), (880, 365), col=INK, w=15)
    sk.ellipse(600, 320, 34, 34, fill=p['accent'], col=INK, w=10, off=(0, 0))
    # Left pan
    sk.line((345, 395), (275, 645), col=INK, w=8)
    sk.line((345, 395), (415, 645), col=INK, w=8)
    sk.ellipse(345, 650, 95, 34, fill=p['accent'], col=INK, w=11)
    # Right pan
    sk.line((855, 365), (785, 615), col=INK, w=8)
    sk.line((855, 365), (925, 615), col=INK, w=8)
    sk.ellipse(855, 620, 95, 34, fill=p['sub'], col=INK, w=11)


def _m_shield_security(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 945, 210, 22)
    pts = [(600, 245), (855, 345), (825, 640), (600, 885), (375, 640), (345, 345)]
    sk.polyline(pts, fill=p['main'], col=INK, w=14, close=True)
    inner = [(600, 310), (795, 390), (770, 618), (600, 815), (430, 618), (405, 390)]
    sk.polyline(inner, fill=p['sub'], col=INK, w=8, close=True, off=(0, 0))
    # Check mark inside
    sk.polyline([(495, 560), (570, 645), (720, 470)], col=p['dark'], w=22, amp=1.5)
    sk.sparkle(845, 290, 24, p['accent'])


def _m_house_realestate(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 935, 320, 26)
    # Chimney
    sk.rrect(715, 295, 795, 445, r=12, fill=p['dark'], col=INK, w=11)
    # Body
    sk.rrect(325, 515, 875, 885, r=20, fill=CREAM, col=INK, w=13)
    # Roof
    sk.polyline([(255, 535), (600, 255), (945, 535)], fill=p['main'], col=INK, w=14, close=True)
    # Door & windows
    sk.rrect(535, 655, 665, 885, r=16, fill=p['dark'], col=INK, w=10)
    sk.ellipse(640, 775, 9, 9, fill=p['accent'], col=INK, w=3, off=(0, 0))
    sk.rrect(385, 595, 495, 705, r=12, fill=p['sub'], col=INK, w=9)
    sk.rrect(705, 595, 815, 705, r=12, fill=p['sub'], col=INK, w=9)
    sk.line((440, 595), (440, 705), col=INK, w=6)
    sk.line((760, 595), (760, 705), col=INK, w=6)
    # Bush left/right
    sk.ellipse(295, 835, 68, 56, fill=(102, 186, 114, 255), col=INK, w=10)
    sk.ellipse(905, 840, 62, 50, fill=(102, 186, 114, 255), col=INK, w=10)


def _m_coffee_food(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 915, 290, 24)
    # Steam wisps
    for sx in (505, 600, 695):
        sk.polyline([(sx, 405), (sx - 18, 335), (sx + 18, 275), (sx, 220)], col=p['accent'], w=10, amp=1.8)
    # Saucer
    sk.ellipse(585, 825, 255, 52, fill=p['sub'], col=INK, w=12)
    # Handle
    sk.arc((745, 520, 905, 710), 260, 100, col=INK, w=20)
    sk.arc((745, 520, 905, 710), 260, 100, col=p['accent'], w=9)
    # Cup body
    sk.rrect(365, 455, 805, 805, r=60, fill=p['main'], col=INK, w=14)
    sk.ellipse(585, 465, 218, 42, fill=(116, 72, 46, 255), col=INK, w=11, off=(0, 0))
    sk.ellipse(585, 465, 110, 20, fill=CREAM, col=None, off=(0, 0))


def _m_megaphone_media(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 930, 240, 22)
    # Handle
    sk.rrect(410, 625, 495, 845, r=20, fill=p['dark'], col=INK, w=12)
    # Cone
    sk.polyline([(305, 535), (765, 315), (765, 775), (305, 635)], fill=p['main'], col=INK, w=14, close=True)
    sk.ellipse(765, 545, 42, 232, fill=p['sub'], col=INK, w=12, off=(0, 0))
    sk.rrect(265, 515, 330, 655, r=18, fill=p['accent'], col=INK, w=11)
    # Sound waves
    sk.rays(830, 545, 60, 145, (-35, 0, 35), col=p['accent'], w=12)


def _m_books_learning(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 930, 300, 24)
    # Stack of 3 editorial books
    specs = [(305, 725, 895, 845, p['dark']), (335, 590, 865, 720, p['main']), (365, 455, 835, 585, p['accent'])]
    for x0, y0, x1, y1, col in specs:
        sk.rrect(x0, y0, x1, y1, r=18, fill=col, col=INK, w=12)
        sk.rrect(x0 + 26, y0 + 18, x1 - 14, y1 - 18, r=10, fill=WHITE, col=INK, w=6, off=(0, 0))
    # Grad cap perched on top
    sk.polyline([(395, 375), (600, 285), (805, 375), (600, 455)], fill=p['dark'], col=INK, w=12, close=True)
    sk.line((765, 390), (805, 520), col=p['accent'], w=10)
    sk.ellipse(805, 535, 18, 22, fill=p['accent'], col=INK, w=6, off=(0, 0))


def _m_gears_system(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    def _gear(cx, cy, r_out, r_in, teeth, col):
        pts = []
        for i in range(teeth * 2):
            a = 2 * math.pi * i / (teeth * 2)
            r = r_out if i % 2 == 0 else r_in
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        sk.polyline(pts, fill=col, col=INK, w=10, close=True, amp=1.0)
        sk.ellipse(cx, cy, r_in * 0.44, r_in * 0.44, fill=WHITE, col=INK, w=10, off=(0, 0))
    _gear(485, 595, 195, 152, 8, p['main'])
    _gear(755, 415, 138, 106, 7, p['accent'])
    _gear(765, 735, 112, 84, 6, p['sub'])


def _m_compass_roadmap(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 940, 230, 22)
    sk.ellipse(600, 575, 250, 250, fill=p['sub'], col=INK, w=14)
    sk.ellipse(600, 575, 200, 200, fill=WHITE, col=INK, w=10, off=(0, 0))
    # Compass needle
    sk.polyline([(600, 395), (650, 575), (600, 610), (550, 575)], fill=p['accent'], col=INK, w=10, close=True)
    sk.polyline([(600, 755), (650, 575), (600, 540), (550, 575)], fill=p['dark'], col=INK, w=10, close=True)
    sk.ellipse(600, 575, 24, 24, fill=WHITE, col=INK, w=8, off=(0, 0))
    sk.ellipse(600, 290, 34, 34, fill=p['accent'], col=INK, w=10, off=(0, 0))


def _m_checklist_plan(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 955, 250, 22)
    # Clipboard
    sk.rrect(355, 255, 845, 905, r=32, fill=p['sub'], col=INK, w=14)
    sk.rrect(395, 315, 805, 865, r=18, fill=WHITE, col=INK, w=8, off=(0, 0))
    sk.rrect(505, 215, 695, 305, r=20, fill=p['dark'], col=INK, w=11)
    # 3 check rows
    for i, checked in enumerate((True, True, False)):
        ry = 410 + i * 155
        sk.rrect(440, ry - 32, 504, ry + 32, r=12, fill=p['main'] if checked else CREAM, col=INK, w=8, off=(0, 0))
        if checked:
            sk.polyline([(452, ry), (468, ry + 18), (496, ry - 20)], col=WHITE, w=9, amp=0.5)
        sk.line((545, ry - 10), (755, ry - 10), col=INK, w=10)
        sk.line((545, ry + 22), (695, ry + 22), col=INK_SOFT, w=7)


def _m_team_people(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 930, 310, 24)
    specs = [(385, 620, 0.85, p['sub']), (815, 620, 0.85, p['accent']), (600, 575, 1.05, p['main'])]
    for cx, cy, sc, col in specs:
        sk.rrect(cx - 88 * sc, cy + 15 * sc, cx + 88 * sc, cy + 260 * sc, r=int(64 * sc), fill=col, col=INK, w=11)
        sk.ellipse(cx, cy - 68 * sc, 72 * sc, 72 * sc, fill=SKIN, col=INK, w=11)
        # Hair cap
        sk.arc((cx - 72 * sc, cy - 140 * sc, cx + 72 * sc, cy - 10 * sc), 185, 355, col=INK, w=20)
        sk.ellipse(cx - 22 * sc, cy - 72 * sc, 8, 9, fill=INK, col=INK, w=2, off=(0, 0))
        sk.ellipse(cx + 22 * sc, cy - 72 * sc, 8, 9, fill=INK, col=INK, w=2, off=(0, 0))
        sk.arc((cx - 22 * sc, cy - 62 * sc, cx + 22 * sc, cy - 32 * sc), 15, 165, col=INK, w=6)


def _m_handshake_deal(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 915, 290, 24)
    # Left & right sleeves
    sk.polyline([(205, 515), (435, 445), (475, 640), (205, 685)], fill=p['main'], col=INK, w=13, close=True)
    sk.polyline([(995, 515), (765, 445), (725, 640), (995, 685)], fill=p['accent'], col=INK, w=13, close=True)
    # Clasped hands center
    sk.ellipse(585, 575, 155, 108, fill=SKIN, col=INK, w=13)
    for k in range(3):
        sk.line((525 + k * 42, 545), (565 + k * 42, 650), col=INK, w=9)
    sk.sparkle(600, 330, 30, p['accent'])
    sk.rays(600, 330, 62, 105, (-135, -90, -45), col=p['main'], w=8)


def _m_shopping_ecom(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 250, 24)
    # Shopping bag handle
    sk.arc((470, 240, 730, 515), 180, 360, col=INK, w=18)
    sk.polyline([(345, 425), (855, 425), (895, 885), (305, 885)], fill=p['main'], col=INK, w=14, close=True)
    # Tag sticker
    sk.rrect(470, 545, 730, 725, r=24, fill=p['sub'], col=INK, w=10)
    sk.ellipse(600, 635, 46, 46, fill=p['accent'], col=INK, w=8, off=(0, 0))
    sk.sparkle(850, 325, 24, p['accent'])


def _m_dumbbell_fitness(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 920, 290, 24)
    # Center bar
    sk.rrect(245, 555, 955, 625, r=24, fill=p['dark'], col=INK, w=13)
    # Left & right plates
    sk.rrect(275, 420, 345, 760, r=22, fill=p['main'], col=INK, w=13)
    sk.rrect(355, 365, 445, 815, r=24, fill=p['accent'], col=INK, w=13)
    sk.rrect(755, 365, 845, 815, r=24, fill=p['accent'], col=INK, w=13)
    sk.rrect(855, 420, 925, 760, r=22, fill=p['main'], col=INK, w=13)
    sk.rays(600, 340, 80, 125, (-125, -90, -55), col=p['accent'], w=9)


def _m_leaf_eco(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 940, 210, 22)
    pts = [(600, 255), (845, 410), (805, 685), (600, 825), (395, 685), (355, 410)]
    sk.polyline(pts, fill=p['main'], col=INK, w=14, close=True)
    sk.line((600, 325), (600, 920), col=INK, w=13)
    sk.line((600, 520), (475, 445), col=INK, w=9)
    sk.line((600, 560), (725, 485), col=INK, w=9)
    sk.line((600, 670), (495, 610), col=INK, w=9)
    sk.sparkle(835, 295, 24, p['accent'])


def _m_car_mobility(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 865, 340, 24)
    # Car upper cabin + body
    sk.polyline([(365, 565), (455, 385), (745, 385), (835, 565)], fill=p['sub'], col=INK, w=13, close=True)
    sk.rrect(235, 555, 965, 765, r=42, fill=p['main'], col=INK, w=14)
    # Windows
    sk.polyline([(420, 555), (480, 425), (585, 425), (585, 555)], fill=WHITE, col=INK, w=8, close=True, off=(0, 0))
    sk.polyline([(615, 555), (615, 425), (720, 425), (780, 555)], fill=WHITE, col=INK, w=8, close=True, off=(0, 0))
    # Wheels
    for wx in (415, 785):
        sk.ellipse(wx, 765, 76, 76, fill=p['dark'], col=INK, w=12, off=(0, 0))
        sk.ellipse(wx, 765, 34, 34, fill=WHITE, col=INK, w=8, off=(0, 0))
    sk.ellipse(915, 635, 28, 22, fill=p['accent'], col=INK, w=6, off=(0, 0))


def _m_camera_studio(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 915, 290, 24)
    sk.rrect(470, 315, 730, 420, r=20, fill=p['dark'], col=INK, w=12)
    sk.rrect(265, 395, 935, 845, r=44, fill=p['main'], col=INK, w=14)
    sk.ellipse(600, 625, 165, 165, fill=WHITE, col=INK, w=13, off=(0, 0))
    sk.ellipse(600, 625, 118, 118, fill=p['dark'], col=INK, w=10, off=(0, 0))
    sk.ellipse(560, 585, 32, 24, fill=WHITE, col=None, off=(0, 0))
    sk.ellipse(825, 475, 26, 26, fill=p['accent'], col=INK, w=7, off=(0, 0))


def _m_stethoscope_med(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 230, 22)
    # Tubes
    sk.arc((365, 255, 665, 665), 0, 180, col=INK, w=20)
    sk.arc((365, 255, 665, 665), 0, 180, col=p['main'], w=9)
    sk.line((365, 265), (365, 455), col=INK, w=16)
    sk.line((665, 265), (665, 455), col=INK, w=16)
    sk.arc((515, 515, 825, 865), 0, 180, col=INK, w=20)
    sk.arc((515, 515, 825, 865), 0, 180, col=p['main'], w=9)
    # Chest piece
    sk.ellipse(825, 645, 76, 76, fill=p['accent'], col=INK, w=12)
    sk.ellipse(825, 645, 38, 38, fill=WHITE, col=INK, w=8, off=(0, 0))
    # Medical cross badge
    sk.rrect(325, 700, 495, 870, r=28, fill=p['sub'], col=INK, w=10)
    sk.line((410, 735), (410, 835), col=p['accent'], w=24, amp=0.5)
    sk.line((360, 785), (460, 785), col=p['accent'], w=24, amp=0.5)


def _m_dna_science(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    pts_a, pts_b = [], []
    for i in range(18):
        y = 265 + i * 39
        ph = i * 0.56
        xa = 600 + 165 * math.sin(ph)
        xb = 600 - 165 * math.sin(ph)
        pts_a.append((xa, y))
        pts_b.append((xb, y))
        if i % 2 == 0:
            sk.line((xa, y), (xb, y), col=p['accent'], w=9, amp=1.0)
    sk.polyline(pts_a, col=p['main'], w=16, amp=1.0)
    sk.polyline(pts_b, col=p['dark'], w=16, amp=1.0)
    sk.sparkle(825, 300, 24, p['accent'])
    sk.sparkle(365, 825, 22, p['main'])


def _m_trophy_crown(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 230, 22)
    # Handles
    sk.arc((270, 345, 490, 565), 90, 270, col=INK, w=18)
    sk.arc((710, 345, 930, 565), 270, 90, col=INK, w=18)
    # Cup
    sk.polyline([(395, 295), (805, 295), (735, 635), (465, 635)], fill=p['accent'], col=INK, w=14, close=True)
    sk.rrect(555, 635, 645, 785, r=12, fill=p['accent'], col=INK, w=12)
    sk.rrect(435, 785, 765, 885, r=22, fill=p['dark'], col=INK, w=13)
    sk.sparkle(600, 455, 46, WHITE)
    sk.sparkle(345, 265, 22, p['accent'])
    sk.sparkle(855, 265, 24, p['accent'])


def _m_mask_mirror(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 930, 250, 22)
    # Theater / dual persona mask
    sk.rrect(365, 275, 835, 835, r=180, fill=p['sub'], col=INK, w=14)
    sk.polyline([(600, 275), (835, 275), (835, 835), (600, 835)], fill=p['main'], col=INK, w=10, close=True, off=(0, 0))
    # Left smile side
    sk.ellipse(485, 495, 30, 22, fill=INK, col=INK, w=4, off=(0, 0))
    sk.arc((435, 585, 565, 685), 10, 170, col=INK, w=12)
    # Right worried side
    sk.ellipse(715, 495, 30, 22, fill=WHITE, col=INK, w=6, off=(0, 0))
    sk.arc((635, 625, 765, 725), 190, 350, col=WHITE, w=12)


def _m_maze_crossroads(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    sk.shadow(600, 945, 270, 22)
    # Signpost pole
    sk.rrect(572, 265, 628, 915, r=14, fill=p['dark'], col=INK, w=12)
    # Arrows left / right
    sk.polyline([(285, 355), (785, 355), (865, 425), (785, 495), (285, 495)], fill=p['accent'], col=INK, w=12, close=True)
    sk.polyline([(915, 545), (415, 545), (335, 615), (415, 685), (915, 685)], fill=p['main'], col=INK, w=12, close=True)
    sk.line((365, 425), (725, 425), col=WHITE, w=9)
    sk.line((475, 615), (835, 615), col=WHITE, w=9)


def _m_chain_break(sk: _Sketch, p):
    sk.blob(600, 580, 355, p['blob'])
    # Left chain link
    sk.ellipse(385, 625, 130, 74, fill=p['sub'], col=INK, w=16)
    sk.ellipse(385, 625, 76, 36, fill=p['blob'], col=INK, w=10, off=(0, 0))
    # Right chain link tilted away
    sk.ellipse(815, 535, 130, 74, fill=p['main'], col=INK, w=16)
    sk.ellipse(815, 535, 76, 36, fill=p['blob'], col=INK, w=10, off=(0, 0))
    # Break energy rays in middle
    sk.rays(600, 565, 45, 130, (-120, -90, -60, 60, 90, 120), col=p['accent'], w=12)
    sk.sparkle(600, 405, 32, p['accent'])


def _m_magnet_funnel(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 940, 230, 22)
    # Funnel trapezoid
    sk.polyline([(265, 295), (935, 295), (665, 645), (535, 645)], fill=p['main'], col=INK, w=14, close=True)
    sk.rrect(535, 645, 665, 845, r=14, fill=p['dark'], col=INK, w=13)
    # Incoming balls at top
    for bx, by, col in ((405, 255, p['accent']), (555, 220, p['sub']), (745, 245, p['accent'])):
        sk.ellipse(bx, by, 42, 42, fill=col, col=INK, w=10)
    # Converted star out bottom
    sk.sparkle(600, 905, 38, p['accent'])


def _m_globe_network(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 945, 240, 22)
    sk.ellipse(600, 575, 260, 260, fill=p['sub'], col=INK, w=14)
    sk.ellipse(600, 575, 120, 260, fill=None, col=INK, w=9, off=(0, 0))
    sk.line((345, 575), (855, 575), col=INK, w=9)
    sk.line((385, 455), (815, 455), col=INK, w=8)
    sk.line((385, 695), (815, 695), col=INK, w=8)
    # Network pins
    for px, py in ((465, 455), (715, 515), (545, 695), (755, 375)):
        sk.ellipse(px, py, 26, 26, fill=p['accent'], col=INK, w=7, off=(0, 0))


def _m_fire_pressure(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 945, 210, 22)
    # Layered hand-drawn flame
    outer = [(600, 245), (765, 475), (830, 680), (600, 885), (370, 680), (435, 475)]
    sk.polyline(outer, fill=p['accent'], col=INK, w=14, close=True)
    inner = [(600, 445), (700, 610), (705, 745), (600, 845), (495, 745), (500, 610)]
    sk.polyline(inner, fill=(254, 232, 138, 255), col=INK, w=9, close=True, off=(0, 0))
    sk.sparkle(365, 365, 22, p['accent'])
    sk.sparkle(840, 385, 24, p['main'])


# =========================================================== 20 motif mới (tổng 60)
def _m_person_thinking(sk: _Sketch, p: dict):
    sk.blob(575, 595, 360, p['blob'])
    sk.shadow(560, 920, 230, 34)
    sk.rrect(365, 595, 705, 905, r=92, fill=p['main'], col=INK, w=12)
    sk.rrect(470, 595, 600, 675, r=28, fill=CREAM, col=INK, w=9)
    sk.ellipse(535, 430, 128, 134, fill=SKIN, col=INK, w=12)
    sk.arc((400, 288, 670, 480), 185, 360, col=INK, w=18)
    sk.ellipse(492, 425, 11, 14, fill=INK, col=INK, w=2, off=(0, 0))
    sk.ellipse(578, 425, 11, 14, fill=INK, col=INK, w=2, off=(0, 0))
    sk.line((465, 392), (512, 385), col=INK, w=8)
    sk.line((558, 380), (608, 395), col=INK, w=8)
    sk.line((512, 495), (566, 488), col=INK, w=8)
    sk.polyline([(425, 700), (495, 645), (528, 558)], col=INK, w=14)
    sk.ellipse(532, 548, 28, 22, fill=SKIN, col=INK, w=9)
    sk.ellipse(725, 355, 22, 18, fill=WHITE, col=INK, w=8)
    sk.ellipse(775, 315, 32, 26, fill=WHITE, col=INK, w=9)
    sk.ellipse(845, 250, 120, 82, fill=WHITE, col=INK, w=11)
    sk.ellipse(785, 232, 68, 58, fill=WHITE, col=None)
    sk.ellipse(912, 258, 62, 52, fill=WHITE, col=None)
    sk.d.line([(830, 212), (855, 200), (875, 220), (848, 248), (848, 264)], fill=p['accent'], width=12, joint='curve')
    sk.ellipse(848, 286, 8, 8, fill=p['accent'], col=p['accent'], w=2, off=(0, 0))


def _m_person_working(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 918, 325, 34)
    sk.rrect(210, 725, 990, 775, r=18, fill=(214, 178, 134, 255), col=INK, w=11)
    sk.line((280, 775), (280, 905), col=INK, w=14)
    sk.line((920, 775), (920, 905), col=INK, w=14)
    sk.rrect(355, 495, 655, 725, r=80, fill=p['main'], col=INK, w=12)
    sk.ellipse(505, 362, 108, 114, fill=SKIN, col=INK, w=12)
    sk.arc((392, 242, 618, 412), 185, 355, col=INK, w=18)
    sk.ellipse(470, 362, 9, 12, fill=INK, col=INK, w=2, off=(0, 0))
    sk.ellipse(542, 362, 9, 12, fill=INK, col=INK, w=2, off=(0, 0))
    sk.arc((478, 392, 534, 428), 10, 170, col=INK, w=7)
    sk.polyline([(570, 725), (615, 520), (885, 520), (840, 725)], fill=p['sub'], col=INK, w=11, close=True)
    sk.ellipse(728, 620, 26, 26, fill=p['accent'], col=INK, w=7)
    sk.rrect(470, 705, 855, 728, r=10, fill=(195, 205, 220, 255), col=INK, w=9)
    sk.rrect(258, 622, 336, 724, r=16, fill=WHITE, col=INK, w=9)
    sk.arc((324, 642, 364, 698), -90, 90, col=INK, w=8)
    sk.polyline([(285, 602), (275, 568), (292, 540)], col=p['dark'], w=6)
    sk.polyline([(310, 602), (320, 568), (304, 540)], col=p['dark'], w=6)


def _m_person_celebrating(sk: _Sketch, p: dict):
    sk.blob(600, 585, 365, p['blob'])
    sk.shadow(600, 922, 210, 32)
    sk.line((465, 605), (305, 385), col=INK, w=24)
    sk.ellipse(295, 372, 34, 34, fill=SKIN, col=INK, w=10)
    sk.line((735, 605), (895, 385), col=INK, w=24)
    sk.ellipse(905, 372, 34, 34, fill=SKIN, col=INK, w=10)
    sk.rrect(455, 545, 745, 795, r=76, fill=p['main'], col=INK, w=12)
    sk.line((530, 795), (495, 912), col=INK, w=20)
    sk.line((670, 795), (705, 912), col=INK, w=20)
    sk.ellipse(600, 392, 118, 122, fill=SKIN, col=INK, w=12)
    sk.arc((480, 265, 720, 445), 185, 355, col=INK, w=16)
    sk.arc((538, 365, 578, 398), 195, 345, col=INK, w=8)
    sk.arc((622, 365, 662, 398), 195, 345, col=INK, w=8)
    sk.arc((555, 412, 645, 472), 10, 170, col=INK, w=9)
    sk.sparkle(250, 255, 28, p['accent'])
    sk.sparkle(955, 255, 28, p['accent'])
    sk.sparkle(420, 220, 20, p['dark'])
    sk.sparkle(790, 215, 20, (238, 184, 46, 255))
    sk.rrect(325, 290, 365, 312, r=6, fill=(238, 102, 52, 255), col=INK, w=5)
    sk.rrect(835, 305, 875, 327, r=6, fill=(38, 168, 118, 255), col=INK, w=5)


def _m_vietnam_lotus(sk: _Sketch, p: dict):
    sk.blob(600, 610, 360, p['blob'])
    sk.ellipse(600, 815, 320, 68, fill=(92, 176, 118, 255), col=INK, w=11)
    sk.line((340, 888), (485, 888), col=(72, 148, 198, 255), w=8)
    sk.line((695, 895), (860, 895), col=(72, 148, 198, 255), w=8)
    left2 = [(600, 795), (345, 725), (260, 560), (425, 585), (560, 720)]
    right2 = [(600, 795), (855, 725), (940, 560), (775, 585), (640, 720)]
    sk.polyline(left2, fill=(248, 178, 198, 255), col=INK, w=10, close=True)
    sk.polyline(right2, fill=(248, 178, 198, 255), col=INK, w=10, close=True)
    left1 = [(600, 790), (415, 650), (415, 430), (540, 520), (595, 710)]
    right1 = [(600, 790), (785, 650), (785, 430), (660, 520), (605, 710)]
    sk.polyline(left1, fill=(242, 134, 168, 255), col=INK, w=10, close=True)
    sk.polyline(right1, fill=(242, 134, 168, 255), col=INK, w=10, close=True)
    center = [(600, 265), (710, 480), (685, 715), (600, 795), (515, 715), (490, 480)]
    sk.polyline(center, fill=(252, 206, 220, 255), col=INK, w=12, close=True)
    sk.ellipse(600, 685, 72, 42, fill=(246, 196, 56, 255), col=INK, w=9)
    sk.sparkle(365, 315, 22, p['accent'])
    sk.sparkle(835, 315, 22, p['accent'])


def _m_ao_dai_culture(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 922, 210, 30)
    cone = [(600, 210), (885, 420), (315, 420)]
    sk.polyline(cone, fill=(246, 222, 164, 255), col=INK, w=12, close=True)
    for y in (270, 322, 372):
        ratio = (y - 210) / 210.0
        half = 285 * ratio
        sk.line((600 - half + 10, y), (600 + half - 10, y), col=(188, 146, 86, 255), w=6)
    sk.arc((315, 390, 885, 452), 0, 180, col=INK, w=10)
    bodice = [(470, 470), (730, 470), (695, 650), (745, 900), (455, 900), (505, 650)]
    sk.polyline(bodice, fill=p['main'], col=INK, w=12, close=True)
    sk.rrect(552, 442, 648, 492, r=16, fill=p['accent'], col=INK, w=9)
    sk.ellipse(600, 565, 44, 34, fill=p['accent'], col=INK, w=7)
    sk.line((600, 650), (600, 895), col=p['sub'], w=8)
    sk.sparkle(330, 550, 22, p['accent'])
    sk.sparkle(870, 550, 22, p['accent'])


def _m_temple_heritage(sk: _Sketch, p: dict):
    sk.blob(600, 600, 370, p['blob'])
    sk.shadow(600, 918, 340, 34)
    sk.rrect(260, 845, 940, 905, r=10, fill=(214, 206, 194, 255), col=INK, w=10)
    sk.rrect(310, 795, 890, 848, r=10, fill=(230, 222, 210, 255), col=INK, w=10)
    sk.rrect(355, 555, 845, 795, r=8, fill=CREAM, col=INK, w=10)
    for cx in (415, 535, 665, 785):
        sk.rrect(cx - 20, 555, cx + 20, 795, r=6, fill=p['main'], col=INK, w=9)
    sk.rrect(555, 645, 645, 795, r=12, fill=p['dark'], col=INK, w=9)
    roof1 = [(215, 560), (355, 435), (845, 435), (985, 560), (925, 578), (275, 578)]
    sk.polyline(roof1, fill=p['main'], col=INK, w=12, close=True)
    roof2 = [(325, 435), (465, 305), (735, 305), (875, 435)]
    sk.polyline(roof2, fill=(182, 62, 48, 255), col=INK, w=12, close=True)
    sk.rrect(550, 250, 650, 308, r=12, fill=p['accent'], col=INK, w=9)
    sk.ellipse(600, 225, 22, 22, fill=p['accent'], col=INK, w=7)


def _m_music_notes(sk: _Sketch, p: dict):
    sk.blob(600, 600, 360, p['blob'])
    sk.shadow(600, 912, 260, 34)
    sk.arc((330, 260, 870, 820), 180, 360, col=INK, w=26)
    sk.arc((330, 260, 870, 820), 180, 360, col=p['main'], w=14)
    sk.rrect(285, 520, 410, 775, r=52, fill=p['main'], col=INK, w=12)
    sk.rrect(365, 550, 425, 745, r=24, fill=p['sub'], col=INK, w=9)
    sk.rrect(790, 520, 915, 775, r=52, fill=p['main'], col=INK, w=12)
    sk.rrect(775, 550, 835, 745, r=24, fill=p['sub'], col=INK, w=9)
    sk.line((535, 710), (535, 470), col=INK, w=14)
    sk.line((695, 670), (695, 430), col=INK, w=14)
    sk.polyline([(530, 470), (700, 430), (700, 480), (530, 520)], fill=p['accent'], col=INK, w=10, close=True)
    sk.ellipse(500, 725, 44, 34, fill=p['accent'], col=INK, w=10)
    sk.ellipse(660, 685, 44, 34, fill=p['accent'], col=INK, w=10)
    sk.sparkle(315, 345, 22, p['accent'])


def _m_podcast_mic(sk: _Sketch, p: dict):
    sk.blob(600, 595, 360, p['blob'])
    sk.shadow(600, 916, 220, 32)
    for r in (210, 280):
        sk.arc((600 - r, 455 - r, 600 + r, 455 + r), -40, 40, col=p['accent'], w=11)
        sk.arc((600 - r, 455 - r, 600 + r, 455 + r), 140, 220, col=p['accent'], w=11)
    sk.rrect(495, 245, 705, 625, r=102, fill=p['sub'], col=INK, w=13)
    for yy in range(320, 540, 44):
        sk.line((525, yy), (675, yy), col=p['dark'], w=8)
    sk.rrect(495, 470, 705, 625, r=70, fill=p['main'], col=INK, w=12)
    sk.arc((440, 385, 760, 720), 0, 180, col=INK, w=14)
    sk.line((600, 720), (600, 865), col=INK, w=16)
    sk.rrect(445, 855, 755, 902, r=24, fill=p['dark'], col=INK, w=11)


def _m_calendar_schedule(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 915, 290, 34)
    sk.rrect(285, 315, 915, 880, r=38, fill=WHITE, col=INK, w=13)
    sk.rrect(285, 315, 915, 455, r=36, fill=p['main'], col=INK, w=13)
    for hx in (430, 770):
        sk.rrect(hx - 20, 245, hx + 20, 360, r=20, fill=p['accent'], col=INK, w=10)
    for r in range(3):
        for c in range(4):
            x0 = 350 + c * 130
            y0 = 515 + r * 112
            is_hi = (r == 1 and c == 2)
            fill_c = p['accent'] if is_hi else p['sub']
            sk.rrect(x0, y0, x0 + 96, y0 + 82, r=14, fill=fill_c, col=INK, w=7)
            if is_hi:
                sk.polyline([(x0 + 26, y0 + 44), (x0 + 44, y0 + 62), (x0 + 74, y0 + 24)], col=WHITE, w=10)


def _m_envelope_email(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 905, 300, 32)
    sk.rrect(365, 265, 835, 650, r=24, fill=WHITE, col=INK, w=11)
    for yy, wd in ((340, 310), (402, 260), (464, 210)):
        sk.line((425, yy), (425 + wd, yy), col=p['dark'], w=10)
    sk.ellipse(765, 385, 48, 48, fill=(36, 168, 118, 255), col=INK, w=9)
    sk.polyline([(740, 385), (758, 405), (792, 366)], col=WHITE, w=10)
    sk.rrect(265, 495, 935, 875, r=26, fill=p['sub'], col=INK, w=13)
    sk.polyline([(265, 505), (600, 725), (935, 505)], col=INK, w=12)
    sk.polyline([(265, 865), (505, 665)], col=INK, w=9)
    sk.polyline([(935, 865), (695, 665)], col=INK, w=9)
    sk.ellipse(600, 725, 40, 40, fill=p['accent'], col=INK, w=9)


def _m_magnifying_glass(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 920, 260, 30)
    sk.rrect(260, 300, 720, 860, r=26, fill=WHITE, col=INK, w=11)
    for yy in (400, 470, 540, 610, 680, 750):
        sk.line((320, yy), (650 if yy % 140 else 560, yy), col=p['sub'], w=14)
    sk.polyline([(695, 675), (925, 905)], col=p['dark'], w=44)
    sk.polyline([(695, 675), (925, 905)], col=INK, w=10)
    sk.ellipse(575, 520, 200, 200, fill=p['main'], col=INK, w=13)
    sk.ellipse(575, 520, 152, 152, fill=(224, 244, 255, 220), col=INK, w=10)
    sk.arc((465, 415, 685, 635), 205, 280, col=WHITE, w=14)
    sk.sparkle(835, 315, 26, p['accent'])


def _m_key_unlock(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 912, 265, 32)
    sk.arc((605, 260, 845, 520), 180, 330, col=INK, w=20)
    sk.rrect(565, 495, 915, 835, r=42, fill=p['main'], col=INK, w=13)
    sk.ellipse(740, 640, 40, 40, fill=WHITE, col=INK, w=9)
    sk.rrect(724, 665, 756, 745, r=12, fill=WHITE, col=INK, w=8)
    sk.ellipse(345, 435, 118, 118, fill=p['accent'], col=INK, w=13)
    sk.ellipse(345, 435, 48, 48, fill=p['blob'], col=INK, w=10)
    sk.line((345, 553), (345, 860), col=p['accent'], w=34)
    sk.line((345, 553), (345, 860), col=INK, w=10)
    sk.rrect(365, 725, 455, 765, r=10, fill=p['accent'], col=INK, w=10)
    sk.rrect(365, 800, 430, 838, r=10, fill=p['accent'], col=INK, w=10)
    sk.sparkle(895, 305, 28, p['accent'])


def _m_bridge_connect(sk: _Sketch, p: dict):
    sk.blob(600, 600, 370, p['blob'])
    sk.rrect(170, 620, 360, 885, r=28, fill=p['sub'], col=INK, w=11)
    sk.rrect(840, 620, 1030, 885, r=28, fill=p['sub'], col=INK, w=11)
    sk.rrect(355, 795, 845, 885, r=14, fill=(142, 206, 238, 255), col=INK, w=9)
    sk.rrect(210, 560, 990, 625, r=18, fill=p['main'], col=INK, w=12)
    sk.arc((310, 385, 890, 745), 180, 360, col=p['accent'], w=18)
    for px in (415, 510, 600, 690, 785):
        dy = math.sqrt(max(0, 1 - ((px - 600) / 290.0) ** 2)) * 180
        sk.line((px, 560), (px, 560 - dy), col=INK, w=9)
    sk.arrow((250, 340), (945, 340), col=p['dark'], w=12, head=34)


def _m_mountain_peak(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 912, 345, 34)
    sk.ellipse(795, 335, 72, 72, fill=(252, 212, 92, 255), col=INK, w=10)
    sk.polyline([(560, 865), (785, 480), (980, 865)], fill=p['sub'], col=INK, w=11, close=True)
    sk.polyline([(195, 875), (535, 310), (845, 875)], fill=p['main'], col=INK, w=13, close=True)
    sk.polyline([(435, 495), (535, 310), (628, 480), (575, 448), (535, 505), (490, 448)], fill=WHITE, col=INK, w=9, close=True)
    sk.line((535, 310), (535, 195), col=INK, w=11)
    sk.polyline([(535, 200), (665, 240), (535, 285)], fill=p['accent'], col=INK, w=10, close=True)


def _m_puzzle_piece(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 902, 280, 34)
    sk.rrect(285, 305, 595, 605, r=28, fill=p['main'], col=INK, w=12)
    sk.ellipse(615, 455, 56, 56, fill=p['main'], col=INK, w=12)
    sk.rrect(605, 305, 915, 605, r=28, fill=p['accent'], col=INK, w=12)
    sk.ellipse(615, 455, 56, 56, fill=p['main'], col=INK, w=10)
    sk.rrect(285, 600, 595, 890, r=28, fill=p['sub'], col=INK, w=12)
    sk.ellipse(440, 590, 52, 52, fill=p['sub'], col=INK, w=10)
    sk.rrect(635, 625, 945, 915, r=28, fill=WHITE, col=INK, w=12)
    sk.ellipse(790, 615, 52, 52, fill=WHITE, col=INK, w=10)
    sk.sparkle(925, 285, 24, p['accent'])


def _m_newspaper_press(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 905, 320, 32)
    sk.rrect(300, 295, 930, 860, r=22, fill=p['sub'], col=INK, w=11)
    sk.rrect(250, 250, 875, 840, r=22, fill=CREAM, col=INK, w=13)
    sk.rrect(295, 295, 830, 392, r=12, fill=p['main'], col=INK, w=10)
    sk.line((335, 344), (695, 344), col=WHITE, w=18)
    sk.rrect(295, 430, 575, 665, r=12, fill=p['sub'], col=INK, w=9)
    sk.polyline([(305, 645), (390, 535), (465, 610), (520, 560), (565, 645)], fill=p['dark'], col=INK, w=6, close=True)
    for yy in (445, 495, 545, 595, 645):
        sk.line((610, yy), (825, yy), col=INK_SOFT, w=10)
    for yy in (715, 765):
        sk.line((295, yy), (825, yy), col=INK_SOFT, w=10)


def _m_credit_card(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 880, 320, 34)
    sk.rrect(295, 310, 915, 685, r=36, fill=p['sub'], col=INK, w=11)
    sk.rrect(220, 415, 860, 815, r=38, fill=p['main'], col=INK, w=13)
    sk.rrect(285, 545, 405, 645, r=18, fill=(246, 204, 78, 255), col=INK, w=9)
    sk.line((345, 545), (345, 645), col=INK, w=6)
    sk.line((285, 595), (405, 595), col=INK, w=6)
    for bx in (285, 405, 525, 645):
        sk.line((bx, 725), (bx + 86, 725), col=WHITE, w=14)
    sk.ellipse(735, 525, 44, 44, fill=p['accent'], col=INK, w=7)
    sk.ellipse(775, 525, 44, 44, fill=(252, 208, 66, 230), col=INK, w=7)


def _m_storefront_shop(sk: _Sketch, p: dict):
    sk.blob(600, 600, 370, p['blob'])
    sk.shadow(600, 912, 340, 34)
    sk.rrect(275, 440, 925, 885, r=16, fill=CREAM, col=INK, w=12)
    sk.rrect(325, 545, 625, 765, r=14, fill=(208, 236, 252, 255), col=INK, w=10)
    sk.rrect(685, 545, 865, 885, r=14, fill=p['sub'], col=INK, w=10)
    sk.ellipse(825, 720, 12, 12, fill=p['accent'], col=INK, w=4, off=(0, 0))
    n_stripes = 6
    sw = 720 / n_stripes
    for i in range(n_stripes):
        x0 = 240 + i * sw
        col_s = p['main'] if i % 2 == 0 else WHITE
        sk.rrect(x0, 345, x0 + sw, 485, r=24, fill=col_s, col=INK, w=10)
    sk.rrect(340, 235, 860, 330, r=22, fill=p['accent'], col=INK, w=11)
    sk.line((415, 282), (785, 282), col=WHITE, w=16)


def _m_airplane_travel(sk: _Sketch, p: dict):
    sk.blob(600, 595, 365, p['blob'])
    pts = [(210, 775), (340, 685), (490, 590), (615, 505)]
    for i in range(len(pts) - 1):
        sk.line(pts[i], pts[i + 1], col=p['accent'], w=12)
    sk.ellipse(310, 815, 92, 46, fill=WHITE, col=INK, w=9)
    sk.ellipse(865, 710, 86, 42, fill=WHITE, col=INK, w=9)
    plane = [(455, 560), (885, 325), (945, 355), (535, 620)]
    sk.polyline(plane, fill=WHITE, col=INK, w=12, close=True)
    wing_top = [(585, 500), (615, 260), (685, 275), (675, 455)]
    wing_bot = [(635, 555), (845, 655), (785, 685), (565, 600)]
    tail = [(455, 560), (390, 425), (455, 415), (515, 525)]
    sk.polyline(wing_top, fill=p['main'], col=INK, w=11, close=True)
    sk.polyline(wing_bot, fill=p['main'], col=INK, w=11, close=True)
    sk.polyline(tail, fill=p['accent'], col=INK, w=10, close=True)


def _m_graduation_scroll(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 912, 260, 34)
    cap_top = [(600, 235), (935, 395), (600, 545), (265, 395)]
    sk.polyline(cap_top, fill=p['dark'], col=INK, w=12, close=True)
    base = [(425, 470), (600, 545), (775, 470), (775, 595), (600, 655), (425, 595)]
    sk.polyline(base, fill=p['main'], col=INK, w=11, close=True)
    sk.line((600, 395), (865, 455), col=p['accent'], w=12)
    sk.line((865, 455), (865, 610), col=p['accent'], w=12)
    sk.ellipse(865, 625, 22, 34, fill=p['accent'], col=INK, w=8)
    sk.rrect(325, 725, 875, 835, r=52, fill=CREAM, col=INK, w=12)
    sk.rrect(565, 720, 635, 840, r=14, fill=p['accent'], col=INK, w=9)
    sk.ellipse(545, 780, 28, 22, fill=p['accent'], col=INK, w=7)
    sk.ellipse(655, 780, 28, 22, fill=p['accent'], col=INK, w=7)


# =========================================================== 12 motif mới (tổng 72)
def _m_candlestick_chart(sk: _Sketch, p: dict):
    sk.blob(600, 585, 365, p['blob'])
    sk.shadow(600, 945, 320, 26)
    sk.rrect(210, 255, 990, 905, r=32, fill=CREAM, col=INK, w=12)
    sk.line((265, 835), (935, 835), col=INK, w=11)
    sk.line((265, 325), (265, 835), col=INK, w=11)
    candles = [
        (340, 620, 740, 550, 790, True),
        (445, 560, 670, 510, 725, False),
        (550, 480, 610, 420, 680, True),
        (655, 420, 540, 380, 600, True),
        (760, 450, 560, 405, 620, False),
        (865, 335, 465, 295, 510, True),
    ]
    for cx, y_top, y_bot, w_top, w_bot, up in candles:
        sk.line((cx, w_top), (cx, w_bot), col=INK, w=8, amp=1.0)
        col = (34, 164, 114, 255) if up else (218, 72, 68, 255)
        sk.rrect(cx - 28, y_top, cx + 28, y_bot, r=10, fill=col, col=INK, w=9, off=(3, 4))
    sk.polyline([(315, 700), (445, 625), (550, 550), (655, 485), (760, 495), (885, 370)], col=p['accent'], w=12, amp=1.6)
    sk.sparkle(895, 275, 28, p['accent'])


def _m_ev_charging_car(sk: _Sketch, p: dict):
    sk.blob(600, 595, 365, p['blob'])
    sk.shadow(600, 935, 345, 28)
    # Charging station tower
    sk.rrect(775, 305, 965, 900, r=28, fill=p['sub'], col=INK, w=12)
    sk.rrect(810, 355, 930, 485, r=16, fill=p['dark'], col=INK, w=9)
    sk.polyline([(875, 380), (848, 425), (878, 425), (855, 468)], col=(250, 204, 21, 255), w=9, amp=0.8)
    sk.rrect(795, 555, 945, 620, r=12, fill=p['accent'], col=INK, w=8)
    # Charging cable
    sk.polyline([(775, 640), (725, 725), (690, 720), (675, 675)], col=p['main'], w=12, amp=2.0)
    # EV Car body
    sk.polyline([(185, 760), (225, 585), (345, 495), (575, 495), (685, 600), (710, 760)], fill=p['main'], col=INK, w=13, close=True)
    sk.polyline([(290, 590), (360, 525), (545, 525), (615, 590)], fill=CREAM, col=INK, w=9, close=True)
    sk.ellipse(315, 775, 66, 66, fill=p['dark'], col=INK, w=11)
    sk.ellipse(315, 775, 26, 26, fill=CREAM, col=INK, w=7, off=(0, 0))
    sk.ellipse(600, 775, 66, 66, fill=p['dark'], col=INK, w=11)
    sk.ellipse(600, 775, 26, 26, fill=CREAM, col=INK, w=7, off=(0, 0))
    sk.sparkle(250, 390, 26, p['accent'])


def _m_solar_grid(sk: _Sketch, p: dict):
    sk.blob(600, 600, 365, p['blob'])
    sk.shadow(600, 935, 330, 26)
    # Sun + rays
    sk.ellipse(310, 310, 88, 88, fill=(252, 206, 66, 255), col=INK, w=11)
    sk.rays(310, 310, 112, 162, (0, 45, 90, 135, 180, 225, 270, 315), col=p['accent'], w=11)
    # Tilted solar panel grid
    panel = [(340, 495), (950, 495), (855, 795), (245, 795)]
    sk.polyline(panel, fill=p['main'], col=INK, w=13, close=True)
    for t in (0.25, 0.5, 0.75):
        x_top = 340 + (950 - 340) * t
        x_bot = 245 + (855 - 245) * t
        sk.line((x_top, 495), (x_bot, 795), col=CREAM, w=8, amp=1.0)
    for s in (0.33, 0.66):
        y = 495 + (795 - 495) * s
        x0 = 340 + (245 - 340) * s
        x1 = 950 + (855 - 950) * s
        sk.line((x0, y), (x1, y), col=CREAM, w=8, amp=1.0)
    sk.rrect(510, 795, 590, 905, r=12, fill=p['dark'], col=INK, w=11)
    sk.rrect(410, 890, 690, 925, r=14, fill=p['sub'], col=INK, w=10)
    sk.sparkle(915, 315, 30, p['accent'])


def _m_live_studio_stream(sk: _Sketch, p: dict):
    sk.blob(600, 585, 360, p['blob'])
    sk.shadow(600, 945, 240, 24)
    # Ring light
    sk.ellipse(600, 445, 235, 235, fill=None, col=p['accent'], w=24, off=(0, 0))
    sk.ellipse(600, 445, 248, 248, fill=None, col=INK, w=9, off=(0, 0))
    sk.ellipse(600, 445, 218, 218, fill=None, col=INK, w=8, off=(0, 0))
    # Tripod legs
    sk.line((600, 680), (600, 915), col=INK, w=14)
    sk.line((600, 745), (390, 925), col=INK, w=13)
    sk.line((600, 745), (810, 925), col=INK, w=13)
    # Phone inside ring
    sk.rrect(495, 290, 705, 625, r=30, fill=p['sub'], col=INK, w=12)
    sk.ellipse(600, 415, 48, 48, fill=p['main'], col=INK, w=9)
    sk.rrect(545, 475, 655, 560, r=26, fill=p['main'], col=INK, w=9)
    # LIVE badge
    sk.rrect(325, 225, 485, 292, r=16, fill=(224, 54, 58, 255), col=INK, w=9)
    sk.ellipse(362, 258, 12, 12, fill=WHITE, col=WHITE, w=2, off=(0, 0))
    sk.line((392, 258), (455, 258), col=WHITE, w=9)
    # Floating hearts/sparkles
    sk.sparkle(865, 295, 28, p['accent'])
    sk.ellipse(875, 405, 28, 28, fill=p['main'], col=INK, w=7)
    sk.ellipse(320, 440, 22, 22, fill=p['accent'], col=INK, w=7)


def _m_clapperboard_film(sk: _Sketch, p: dict):
    sk.blob(600, 595, 365, p['blob'])
    sk.shadow(600, 935, 300, 28)
    # Board body
    sk.rrect(255, 425, 945, 885, r=28, fill=p['dark'], col=INK, w=13)
    sk.rrect(295, 515, 905, 840, r=18, fill=CREAM, col=INK, w=9)
    sk.line((345, 605), (855, 605), col=p['main'], w=12)
    sk.line((345, 690), (745, 690), col=INK_SOFT, w=10)
    sk.line((345, 770), (665, 770), col=INK_SOFT, w=10)
    # Hinged angled clapper top
    top_pts = [(245, 425), (905, 255), (930, 345), (270, 515)]
    sk.polyline(top_pts, fill=p['accent'], col=INK, w=13, close=True)
    for k in range(4):
        x0 = 335 + k * 140
        y0 = 402 - k * 36
        sk.polyline([(x0, y0), (x0 + 68, y0 - 18), (x0 + 95, y0 + 70), (x0 + 27, y0 + 88)], fill=INK, col=INK, w=4, close=True, off=(0, 0))
    # Film sprocket strip on bottom
    sk.ellipse(815, 735, 56, 56, fill=p['accent'], col=INK, w=9)
    sk.polyline([(800, 708), (842, 735), (800, 762)], fill=WHITE, col=INK, w=6, close=True, off=(0, 0))


def _m_metro_train(sk: _Sketch, p: dict):
    sk.blob(600, 585, 365, p['blob'])
    sk.shadow(600, 935, 330, 26)
    # Elevated viaduct track
    sk.rrect(165, 715, 1035, 770, r=12, fill=p['sub'], col=INK, w=11)
    sk.rrect(300, 770, 365, 920, r=10, fill=p['dark'], col=INK, w=10)
    sk.rrect(835, 770, 900, 920, r=10, fill=p['dark'], col=INK, w=10)
    # Sleek metro train body
    sk.rrect(210, 415, 955, 715, r=68, fill=p['main'], col=INK, w=13)
    sk.rrect(235, 610, 930, 665, r=18, fill=p['accent'], col=INK, w=8, off=(0, 0))
    for wx in (275, 435, 595, 755):
        sk.rrect(wx, 470, wx + 120, 575, r=18, fill=CREAM, col=INK, w=9, off=(0, 0))
    sk.line((195, 385), (975, 385), col=p['dark'], w=9)
    sk.sparkle(960, 300, 26, p['accent'])


def _m_document_stamp(sk: _Sketch, p: dict):
    sk.blob(600, 590, 360, p['blob'])
    sk.shadow(600, 935, 275, 26)
    # Paper sheet
    sk.rrect(285, 215, 855, 910, r=28, fill=CREAM, col=INK, w=13)
    sk.rrect(345, 280, 675, 340, r=14, fill=p['main'], col=INK, w=9)
    for ly in (415, 485, 555, 625, 695):
        w_end = 785 if ly != 695 else 610
        sk.line((345, ly), (w_end, ly), col=INK_SOFT, w=10)
    # Official seal stamp & ribbons
    sk.polyline([(715, 765), (680, 925), (735, 895), (765, 935), (795, 765)], fill=p['accent'], col=INK, w=9, close=True)
    sk.ellipse(760, 720, 108, 108, fill=(216, 62, 58, 255), col=INK, w=12)
    sk.ellipse(760, 720, 78, 78, fill=CREAM, col=INK, w=8, off=(0, 0))
    sk.sparkle(760, 720, 44, p['accent'])


def _m_microscope_lab(sk: _Sketch, p: dict):
    sk.blob(600, 590, 360, p['blob'])
    sk.shadow(600, 935, 265, 26)
    # Base & arm
    sk.rrect(305, 825, 885, 905, r=26, fill=p['dark'], col=INK, w=13)
    sk.arc((430, 330, 865, 815), 265, 95, col=p['main'], w=48)
    sk.arc((430, 330, 865, 815), 265, 95, col=INK, w=12)
    # Eyepiece tube
    sk.polyline([(475, 240), (575, 215), (665, 540), (565, 565)], fill=p['sub'], col=INK, w=12, close=True)
    sk.rrect(455, 210, 595, 265, r=14, fill=p['dark'], col=INK, w=10)
    # Stage & sample slide
    sk.rrect(330, 650, 710, 695, r=12, fill=p['accent'], col=INK, w=10)
    sk.rrect(410, 625, 620, 650, r=8, fill=WHITE, col=INK, w=8, off=(0, 0))
    # Floating cells / sparkles
    sk.ellipse(320, 365, 34, 34, fill=p['main'], col=INK, w=8)
    sk.ellipse(275, 455, 22, 22, fill=p['accent'], col=INK, w=7)
    sk.sparkle(845, 285, 26, p['accent'])


def _m_radar_signal(sk: _Sketch, p: dict):
    sk.blob(600, 585, 365, p['blob'])
    sk.shadow(600, 945, 250, 22)
    # Concentric radar circles
    sk.ellipse(600, 565, 315, 315, fill=p['sub'], col=INK, w=13)
    sk.ellipse(600, 565, 215, 215, fill=None, col=p['main'], w=9, off=(0, 0))
    sk.ellipse(600, 565, 115, 115, fill=None, col=p['main'], w=9, off=(0, 0))
    # Crosshair axes
    sk.line((285, 565), (915, 565), col=INK_SOFT, w=7)
    sk.line((600, 250), (600, 880), col=INK_SOFT, w=7)
    # Sweep wedge
    wedge = [(600, 565), (600, 250), (825, 340)]
    sk.polyline(wedge, fill=(56, 189, 160, 190), col=p['dark'], w=10, close=True, off=(0, 0))
    # Target blips
    for bx, by, r in ((745, 405, 24), (445, 470, 20), (695, 705, 22)):
        sk.ellipse(bx, by, r, r, fill=p['accent'], col=INK, w=7, off=(0, 0))
    sk.ellipse(600, 565, 22, 22, fill=p['dark'], col=INK, w=7, off=(0, 0))


def _m_wallet_qr(sk: _Sketch, p: dict):
    sk.blob(600, 595, 360, p['blob'])
    sk.shadow(600, 935, 300, 26)
    # Phone / Wallet card
    sk.rrect(255, 315, 945, 865, r=42, fill=p['main'], col=INK, w=13)
    sk.rrect(305, 375, 675, 805, r=24, fill=CREAM, col=INK, w=10)
    # QR corner squares
    for qx, qy in ((345, 425), (535, 425), (345, 615)):
        sk.rrect(qx, qy, qx + 95, qy + 95, r=10, fill=INK, col=INK, w=6, off=(0, 0))
        sk.rrect(qx + 20, qy + 20, qx + 75, qy + 75, r=6, fill=CREAM, col=CREAM, w=4, off=(0, 0))
        sk.rrect(qx + 34, qy + 34, qx + 61, qy + 61, r=4, fill=INK, col=INK, w=2, off=(0, 0))
    # QR inner dots
    for dx, dy in ((470, 445), (470, 505), (465, 560), (545, 560), (605, 620), (545, 680), (470, 675), (605, 685)):
        sk.rrect(dx, dy, dx + 34, dy + 34, r=6, fill=p['dark'], col=p['dark'], w=2, off=(0, 0))
    # Side payment chip + sparkles
    sk.rrect(730, 445, 895, 565, r=22, fill=p['accent'], col=INK, w=10)
    sk.line((745, 645), (890, 645), col=WHITE, w=14)
    sk.line((745, 705), (855, 705), col=CREAM, w=12)
    sk.sparkle(865, 250, 30, p['accent'])


def _m_bookshelf_wisdom(sk: _Sketch, p: dict):
    sk.blob(600, 595, 365, p['blob'])
    sk.shadow(600, 935, 315, 26)
    # Two wooden shelves
    sk.rrect(225, 535, 975, 575, r=12, fill=(176, 126, 78, 255), col=INK, w=11)
    sk.rrect(225, 865, 975, 905, r=12, fill=(176, 126, 78, 255), col=INK, w=11)
    # Top row books
    top_books = [(275, 290, 82, p['main']), (365, 330, 74, p['accent']), (448, 265, 88, p['dark']), (546, 310, 78, p['sub'])]
    for bx, by, bw, bc in top_books:
        sk.rrect(bx, by, bx + bw, 535, r=12, fill=bc, col=INK, w=10)
        sk.line((bx + 18, by + 48), (bx + bw - 18, by + 48), col=WHITE, w=7)
    # Warm reading lamp on top shelf right
    sk.polyline([(715, 395), (765, 275), (895, 275), (945, 395)], fill=p['accent'], col=INK, w=11, close=True)
    sk.line((830, 395), (830, 515), col=INK, w=12)
    sk.rrect(770, 505, 890, 535, r=10, fill=p['dark'], col=INK, w=9)
    # Bottom row books
    bot_books = [(285, 620, 85, p['accent']), (380, 595, 92, p['dark']), (482, 645, 78, p['main']), (570, 610, 96, p['sub']), (725, 630, 90, p['main']), (825, 595, 88, p['accent'])]
    for bx, by, bw, bc in bot_books:
        sk.rrect(bx, by, bx + bw, 865, r=12, fill=bc, col=INK, w=10)


def _m_compass_globe_flight(sk: _Sketch, p: dict):
    sk.blob(600, 585, 365, p['blob'])
    sk.shadow(600, 940, 265, 24)
    # Globe base
    sk.ellipse(560, 595, 265, 265, fill=p['sub'], col=INK, w=13)
    sk.ellipse(560, 595, 118, 265, fill=None, col=p['main'], w=9, off=(0, 0))
    sk.line((295, 595), (825, 595), col=p['main'], w=9)
    sk.line((345, 455), (775, 455), col=p['main'], w=8)
    sk.line((345, 735), (775, 735), col=p['main'], w=8)
    # Curved international flight arc
    sk.arc((270, 225, 935, 695), 205, 340, col=p['accent'], w=13)
    # Plane silhouette at top right of arc
    plane = [(825, 295), (955, 245), (915, 360), (875, 325)]
    sk.polyline(plane, fill=p['accent'], col=INK, w=10, close=True)
    # Origin/destination pins
    sk.ellipse(385, 545, 26, 26, fill=p['dark'], col=INK, w=7, off=(0, 0))
    sk.ellipse(735, 435, 26, 26, fill=p['accent'], col=INK, w=7, off=(0, 0))
    sk.sparkle(250, 320, 24, p['accent'])


def _m_tax_invoice(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 950, 240, 22)
    pts = [(350, 220), (850, 220), (850, 900), (800, 860), (750, 900), (700, 860), (650, 900), (600, 860), (550, 900), (500, 860), (450, 900), (400, 860), (350, 900)]
    sk.polyline(pts, fill=WHITE, col=INK, w=12, close=True)
    sk.rrect(390, 265, 810, 355, r=18, fill=p['sub'], col=INK, w=9, off=(0, 0))
    for i in range(4):
        yy = 415 + i * 76
        sk.line((405, yy), (645, yy), col=INK, w=9)
        sk.line((695, yy), (795, yy), col=p['main'], w=10)
    sk.rrect(405, 725, 795, 815, r=16, fill=p['accent'], col=INK, w=9, off=(3, 3))
    sk.ellipse(795, 295, 62, 62, fill=p['main'], col=INK, w=9)
    sk.line((775, 295), (815, 295), col=WHITE, w=7, amp=0.5)
    sk.line((795, 275), (795, 315), col=WHITE, w=7, amp=0.5)


def _m_franchise_shop(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 945, 285, 22)
    sk.rrect(300, 445, 900, 905, r=24, fill=WHITE, col=INK, w=13)
    for i in range(5):
        x0 = 265 + i * 134
        col = p['main'] if i % 2 == 0 else p['sub']
        sk.rrect(x0, 345, x0 + 134, 465, r=22, fill=col, col=INK, w=10, off=(0, 0))
    sk.rrect(365, 530, 585, 765, r=16, fill=p['sub'], col=INK, w=10)
    sk.rrect(635, 530, 815, 900, r=16, fill=p['accent'], col=INK, w=10)
    sk.ellipse(775, 720, 14, 14, fill=WHITE, col=INK, w=4, off=(0, 0))
    for nx in (380, 600, 820):
        sk.line((nx, 250), (nx, 345), col=p['dark'], w=8)
        sk.ellipse(nx, 225, 36, 36, fill=p['accent'], col=INK, w=9)
    sk.line((416, 225), (784, 225), col=p['dark'], w=8)


def _m_ai_workflow_nodes(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 945, 260, 22)
    nodes = [(340, 370), (860, 370), (600, 580), (340, 790), (860, 790)]
    for a, b in ((nodes[0], nodes[2]), (nodes[1], nodes[2]), (nodes[2], nodes[3]), (nodes[2], nodes[4]), (nodes[0], nodes[1])):
        sk.arrow(a, b, col=p['dark'], w=10, head=28)
    for i, (nx, ny) in enumerate(nodes):
        col = p['accent'] if i == 2 else (p['main'] if i % 2 == 0 else p['sub'])
        r = 88 if i == 2 else 68
        sk.rrect(nx - r, ny - r * 0.72, nx + r, ny + r * 0.72, r=24, fill=col, col=INK, w=11)
        sk.line((nx - r * 0.48, ny), (nx + r * 0.48, ny), col=WHITE if i == 2 else INK, w=8)
    sk.sparkle(600, 255, 28, p['accent'])


def _m_burnout_candle(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 940, 220, 22)
    sk.ellipse(600, 895, 235, 38, fill=p['dark'], col=INK, w=11)
    sk.rrect(470, 505, 730, 885, r=32, fill=CREAM, col=INK, w=13)
    sk.polyline([(470, 545), (535, 650), (575, 560), (645, 700), (685, 575), (730, 545)], fill=p['sub'], col=INK, w=9)
    sk.line((600, 445), (600, 508), col=INK, w=11)
    sk.polyline([(600, 215), (685, 365), (660, 440), (600, 460), (540, 440), (515, 365)], fill=p['accent'], col=INK, w=11, close=True)
    sk.ellipse(600, 392, 34, 48, fill=(254, 240, 138, 255), col=None, w=0, off=(0, 0))
    sk.rays(600, 330, 120, 165, (-145, -110, -70, -35), col=p['accent'], w=8)


def _m_rental_key_contract(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 255, 22)
    sk.rrect(310, 245, 740, 890, r=26, fill=WHITE, col=INK, w=12)
    sk.rrect(355, 295, 695, 375, r=16, fill=p['sub'], col=INK, w=8, off=(0, 0))
    for i in range(4):
        yy = 445 + i * 75
        sk.line((360, yy), (675, yy), col=INK_SOFT, w=9)
    sk.ellipse(815, 420, 102, 102, fill=p['accent'], col=INK, w=13)
    sk.ellipse(815, 420, 42, 42, fill=WHITE, col=INK, w=9, off=(0, 0))
    sk.rrect(790, 520, 840, 880, r=16, fill=p['accent'], col=INK, w=12)
    sk.rrect(835, 720, 925, 765, r=10, fill=p['accent'], col=INK, w=10)
    sk.rrect(835, 800, 905, 845, r=10, fill=p['accent'], col=INK, w=10)


def _m_office_ladder(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 255, 22)
    cols = [p['sub'], p['sub'], p['main'], p['accent']]
    for i in range(4):
        x0 = 260 + i * 170
        y0 = 735 - i * 125
        sk.rrect(x0, y0, x0 + 148, 910, r=18, fill=cols[i], col=INK, w=11)
    sk.arrow((300, 645), (845, 265), col=p['dark'], w=14, head=38)
    sk.sparkle(850, 220, 32, (250, 204, 21, 255))


def _m_traffic_shield(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 235, 22)
    pts = [(600, 215), (900, 320), (860, 675), (600, 920), (340, 675), (300, 320)]
    sk.polyline(pts, fill=p['main'], col=INK, w=14, close=True)
    sk.rrect(510, 350, 690, 760, r=38, fill=p['dark'], col=INK, w=11)
    for cy, lc in ((445, (239, 68, 68, 255)), (555, (250, 204, 21, 255)), (665, (34, 197, 94, 255))):
        sk.ellipse(600, cy, 42, 42, fill=lc, col=INK, w=7, off=(0, 0))


def _m_vn_motorbike_trip(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 920, 310, 22)
    sk.ellipse(380, 770, 108, 108, fill=p['dark'], col=INK, w=13)
    sk.ellipse(380, 770, 48, 48, fill=WHITE, col=INK, w=8, off=(0, 0))
    sk.ellipse(825, 770, 108, 108, fill=p['dark'], col=INK, w=13)
    sk.ellipse(825, 770, 48, 48, fill=WHITE, col=INK, w=8, off=(0, 0))
    body = [(330, 670), (500, 540), (650, 630), (765, 420), (835, 420), (790, 645), (860, 700), (470, 700)]
    sk.polyline(body, fill=p['main'], col=INK, w=13, close=True)
    sk.rrect(410, 520, 600, 575, r=24, fill=p['accent'], col=INK, w=10)
    sk.line((745, 375), (855, 360), col=INK, w=13)
    sk.ellipse(845, 465, 30, 26, fill=(254, 240, 138, 255), col=INK, w=8)
    for ly in (510, 575, 640):
        sk.line((210, ly), (305, ly), col=p['accent'], w=8)


def _m_podcast_wave(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 940, 245, 22)
    sk.rrect(510, 260, 690, 600, r=86, fill=p['main'], col=INK, w=14)
    for hy in (370, 430, 490):
        sk.line((535, hy), (665, hy), col=WHITE, w=7, amp=0.5)
    sk.arc((440, 410, 760, 690), 0, 180, col=INK, w=13)
    sk.line((600, 690), (600, 865), col=INK, w=14)
    sk.line((490, 865), (710, 865), col=INK, w=15)
    heights = [75, 145, 105, 175]
    for i, hh in enumerate(heights):
        xl = 390 - i * 52
        xr = 810 + i * 52
        sk.line((xl, 455 - hh), (xl, 455 + hh), col=p['accent'], w=16)
        sk.line((xr, 455 - hh), (xr, 455 + hh), col=p['accent'], w=16)


def _m_livestream_cart(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 265, 22)
    sk.rrect(355, 250, 705, 860, r=36, fill=WHITE, col=INK, w=13)
    sk.rrect(390, 315, 670, 780, r=18, fill=p['sub'], col=INK, w=8, off=(0, 0))
    sk.rrect(410, 335, 535, 395, r=14, fill=(220, 38, 38, 255), col=INK, w=7, off=(0, 0))
    sk.ellipse(530, 540, 76, 76, fill=SKIN, col=INK, w=9)
    sk.polyline([(640, 550), (705, 550), (745, 765), (945, 765), (975, 600), (715, 600)], fill=p['accent'], col=INK, w=12)
    sk.ellipse(775, 825, 32, 32, fill=p['dark'], col=INK, w=8)
    sk.ellipse(920, 825, 32, 32, fill=p['dark'], col=INK, w=8)
    sk.sparkle(860, 445, 28, p['accent'])


def _m_qr_payment(sk: _Sketch, p):
    sk.blob(600, 580, 340, p['blob'])
    sk.shadow(600, 945, 240, 22)
    sk.rrect(330, 280, 870, 820, r=34, fill=WHITE, col=INK, w=14)
    for qx, qy in ((385, 335), (675, 335), (385, 625)):
        sk.rrect(qx, qy, qx + 140, qy + 140, r=18, fill=p['main'], col=INK, w=10, off=(0, 0))
        sk.rrect(qx + 34, qy + 34, qx + 106, qy + 106, r=10, fill=WHITE, col=INK, w=6, off=(0, 0))
    for dx, dy in ((690, 640), (755, 640), (690, 705), (755, 705), (565, 520), (620, 575)):
        sk.rrect(dx, dy, dx + 42, dy + 42, r=8, fill=p['dark'], col=INK, w=5, off=(0, 0))
    sk.line((260, 550), (940, 550), col=p['accent'], w=14)


def _m_family_dinner(sk: _Sketch, p):
    sk.blob(600, 580, 350, p['blob'])
    sk.shadow(600, 940, 290, 22)
    sk.ellipse(600, 680, 305, 130, fill=p['sub'], col=INK, w=13)
    sk.rrect(565, 785, 635, 920, r=14, fill=p['dark'], col=INK, w=10)
    sk.arc((490, 560, 710, 735), 0, 180, col=INK, w=12)
    sk.ellipse(600, 645, 110, 36, fill=p['accent'], col=INK, w=10)
    sk.ellipse(415, 695, 56, 26, fill=WHITE, col=INK, w=9)
    sk.ellipse(785, 695, 56, 26, fill=WHITE, col=INK, w=9)
    for sx in (555, 600, 645):
        sk.polyline([(sx, 585), (sx - 16, 525), (sx + 16, 465), (sx, 415)], col=p['main'], w=8)
    sk.ellipse(600, 295, 54, 54, fill=p['accent'], col=INK, w=10)
    sk.rays(600, 295, 78, 115, (-150, -90, -30, 150, 30), col=p['accent'], w=7)


def _m_diploma_cap(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 255, 22)
    cap = [(600, 270), (930, 415), (600, 560), (270, 415)]
    sk.polyline(cap, fill=p['dark'], col=INK, w=13, close=True)
    sk.polyline([(410, 480), (410, 645), (600, 725), (790, 645), (790, 480)], fill=p['main'], col=INK, w=12)
    sk.line((880, 435), (880, 645), col=p['accent'], w=12)
    sk.ellipse(880, 665, 28, 36, fill=p['accent'], col=INK, w=8)
    sk.rrect(365, 765, 835, 865, r=42, fill=CREAM, col=INK, w=12)
    sk.rrect(565, 755, 635, 875, r=14, fill=(214, 58, 52, 255), col=INK, w=9)


def _m_stock_candlestick(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 940, 280, 22)
    sk.line((280, 865), (930, 865), col=INK, w=12)
    sk.line((280, 270), (280, 865), col=INK, w=12)
    bars = [
        (385, 580, 760, 500, 820, (34, 197, 94, 255)),
        (515, 495, 660, 420, 735, (239, 68, 68, 255)),
        (645, 390, 600, 320, 670, (34, 197, 94, 255)),
        (785, 300, 495, 235, 560, (34, 197, 94, 255)),
    ]
    for cx, y0, y1, w0, w1, bc in bars:
        sk.line((cx, w0), (cx, w1), col=INK, w=9)
        sk.rrect(cx - 42, y0, cx + 42, y1, r=12, fill=bc, col=INK, w=10, off=(3, 3))
    sk.arrow((360, 735), (865, 275), col=p['accent'], w=11, head=34)


def _m_warehouse_parcel(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 275, 22)
    sk.rrect(300, 545, 610, 880, r=20, fill=p['sub'], col=INK, w=12)
    sk.rrect(590, 545, 900, 880, r=20, fill=p['main'], col=INK, w=12)
    sk.rrect(445, 270, 755, 575, r=20, fill=p['accent'], col=INK, w=13)
    for bx in (425, 715, 570):
        top = 270 if bx == 570 else 545
        sk.rrect(bx, top, bx + 62, top + 120, r=8, fill=CREAM, col=INK, w=7, off=(0, 0))
    sk.sparkle(825, 330, 26, (250, 204, 21, 255))


def _m_solar_turbine(sk: _Sketch, p):
    sk.blob(600, 580, 345, p['blob'])
    sk.shadow(600, 945, 255, 22)
    sk.line((520, 445), (520, 895), col=INK, w=16)
    sk.rrect(440, 875, 600, 915, r=14, fill=p['dark'], col=INK, w=10)
    for deg in (-90, 30, 150):
        a = math.radians(deg)
        tx = 520 + 230 * math.cos(a)
        ty = 445 + 230 * math.sin(a)
        sk.line((520, 445), (tx, ty), col=p['main'], w=24)
        sk.line((520, 445), (tx, ty), col=INK, w=7)
    sk.ellipse(520, 445, 34, 34, fill=p['accent'], col=INK, w=9)
    sk.polyline([(675, 695), (925, 695), (875, 865), (625, 865)], fill=p['dark'], col=INK, w=11, close=True)
    sk.line((755, 695), (705, 865), col=p['sub'], w=6)
    sk.line((840, 695), (790, 865), col=p['sub'], w=6)
    sk.line((650, 780), (900, 780), col=p['sub'], w=6)


MOTIF_DRAWERS: dict[str, Callable[[_Sketch, dict], None]] = {
    'brain_neural': _m_brain_neural,
    'smartphone_feed': _m_smartphone_feed,
    'battery_energy': _m_battery_energy,
    'alarm_alert': _m_alarm_alert,
    'growth_chart': _m_growth_chart,
    'money_wealth': _m_money_wealth,
    'piggy_vault': _m_piggy_vault,
    'ai_robot_chip': _m_ai_robot_chip,
    'laptop_workspace': _m_laptop_workspace,
    'hourglass_clock': _m_hourglass_clock,
    'heart_wellness': _m_heart_wellness,
    'sleep_moon': _m_sleep_moon,
    'lightbulb_idea': _m_lightbulb_idea,
    'rocket_launch': _m_rocket_launch,
    'target_bullseye': _m_target_bullseye,
    'scale_justice': _m_scale_justice,
    'shield_security': _m_shield_security,
    'house_realestate': _m_house_realestate,
    'coffee_food': _m_coffee_food,
    'megaphone_media': _m_megaphone_media,
    'books_learning': _m_books_learning,
    'gears_system': _m_gears_system,
    'compass_roadmap': _m_compass_roadmap,
    'checklist_plan': _m_checklist_plan,
    'team_people': _m_team_people,
    'handshake_deal': _m_handshake_deal,
    'shopping_ecom': _m_shopping_ecom,
    'dumbbell_fitness': _m_dumbbell_fitness,
    'leaf_eco': _m_leaf_eco,
    'car_mobility': _m_car_mobility,
    'camera_studio': _m_camera_studio,
    'stethoscope_med': _m_stethoscope_med,
    'dna_science': _m_dna_science,
    'trophy_crown': _m_trophy_crown,
    'mask_mirror': _m_mask_mirror,
    'maze_crossroads': _m_maze_crossroads,
    'chain_break': _m_chain_break,
    'magnet_funnel': _m_magnet_funnel,
    'globe_network': _m_globe_network,
    'fire_pressure': _m_fire_pressure,
    'person_thinking': _m_person_thinking,
    'person_working': _m_person_working,
    'person_celebrating': _m_person_celebrating,
    'vietnam_lotus': _m_vietnam_lotus,
    'ao_dai_culture': _m_ao_dai_culture,
    'temple_heritage': _m_temple_heritage,
    'music_notes': _m_music_notes,
    'podcast_mic': _m_podcast_mic,
    'calendar_schedule': _m_calendar_schedule,
    'envelope_email': _m_envelope_email,
    'magnifying_glass': _m_magnifying_glass,
    'key_unlock': _m_key_unlock,
    'bridge_connect': _m_bridge_connect,
    'mountain_peak': _m_mountain_peak,
    'puzzle_piece': _m_puzzle_piece,
    'newspaper_press': _m_newspaper_press,
    'credit_card': _m_credit_card,
    'storefront_shop': _m_storefront_shop,
    'airplane_travel': _m_airplane_travel,
    'graduation_scroll': _m_graduation_scroll,
    'candlestick_chart': _m_candlestick_chart,
    'ev_charging_car': _m_ev_charging_car,
    'solar_grid': _m_solar_grid,
    'live_studio_stream': _m_live_studio_stream,
    'clapperboard_film': _m_clapperboard_film,
    'metro_train': _m_metro_train,
    'document_stamp': _m_document_stamp,
    'microscope_lab': _m_microscope_lab,
    'radar_signal': _m_radar_signal,
    'wallet_qr': _m_wallet_qr,
    'bookshelf_wisdom': _m_bookshelf_wisdom,
    'compass_globe_flight': _m_compass_globe_flight,
    'tax_invoice': _m_tax_invoice,
    'franchise_shop': _m_franchise_shop,
    'ai_workflow_nodes': _m_ai_workflow_nodes,
    'burnout_candle': _m_burnout_candle,
    'rental_key_contract': _m_rental_key_contract,
    'office_ladder': _m_office_ladder,
    'traffic_shield': _m_traffic_shield,
    'vn_motorbike_trip': _m_vn_motorbike_trip,
    'podcast_wave': _m_podcast_wave,
    'livestream_cart': _m_livestream_cart,
    'qr_payment': _m_qr_payment,
    'family_dinner': _m_family_dinner,
    'diploma_cap': _m_diploma_cap,
    'stock_candlestick': _m_stock_candlestick,
    'warehouse_parcel': _m_warehouse_parcel,
    'solar_turbine': _m_solar_turbine,
}


# =========================================================== 12 trạng thái ngữ nghĩa
def _apply_state_overlay(sk: _Sketch, state: str, p: dict) -> None:
    if state == 'default':
        return
    if state == 'rise':
        sk.arrow((855, 440), (965, 250), col=(20, 152, 102, 255), w=16, head=40)
        sk.sparkle(250, 290, 26, (244, 184, 46, 255))
    elif state == 'drop':
        sk.polyline([(810, 295), (890, 385), (860, 445), (965, 555)], col=(206, 54, 54, 255), w=14, amp=1.5)
        sk.arrow((915, 495), (975, 570), col=(206, 54, 54, 255), w=14, head=36)
    elif state == 'alert':
        sk.polyline([(905, 195), (1025, 405), (785, 405)], fill=(252, 206, 62, 255), col=INK, w=11, close=True)
        sk.line((905, 265), (905, 340), col=INK, w=12, amp=0.5)
        sk.ellipse(905, 372, 9, 9, fill=INK, col=INK, w=2, off=(0, 0))
    elif state == 'loop':
        sk.arc((185, 185, 1015, 1015), 210, 325, col=p['accent'], w=14)
        sk.arrow((915, 315), (965, 415), col=p['accent'], w=12, head=34)
        sk.arc((185, 185, 1015, 1015), 35, 145, col=p['dark'], w=14)
        sk.arrow((285, 885), (235, 785), col=p['dark'], w=12, head=34)
    elif state == 'lock':
        sk.arc((845, 210, 965, 345), 180, 360, col=INK, w=12)
        sk.rrect(825, 285, 985, 420, r=20, fill=(214, 72, 62, 255), col=INK, w=11)
        sk.ellipse(905, 345, 16, 16, fill=WHITE, col=INK, w=4, off=(0, 0))
    elif state == 'spark':
        sk.ellipse(905, 295, 76, 76, fill=(28, 164, 112, 255), col=INK, w=11)
        sk.polyline([(868, 295), (898, 328), (948, 260)], col=WHITE, w=14, amp=0.5)
        sk.sparkle(250, 275, 28, (244, 184, 46, 255))
    elif state == 'timer':
        sk.rrect(855, 195, 955, 232, r=10, fill=p['dark'], col=INK, w=8)
        sk.ellipse(905, 315, 84, 84, fill=WHITE, col=INK, w=11)
        sk.line((905, 315), (905, 260), col=INK, w=10)
        sk.line((905, 315), (948, 338), col=p['accent'], w=9)
    elif state == 'split':
        sk.arrow((285, 275), (155, 275), col=p['dark'], w=13, head=32)
        sk.arrow((915, 275), (1045, 275), col=p['accent'], w=13, head=32)
    elif state == 'shield':
        sk.arc((165, 155, 1035, 1025), 185, 355, col=(34, 154, 108, 255), w=11)
    elif state == 'drain':
        for dy, dx in ((265, 875), (345, 945), (315, 825)):
            sk.ellipse(dx, dy, 22, 32, fill=(108, 186, 236, 255), col=INK, w=7)
    elif state == 'target':
        for x0, y0, sx, sy in ((210, 210, 1, 1), (990, 210, -1, 1), (210, 990, 1, -1), (990, 990, -1, -1)):
            sk.line((x0, y0), (x0 + 85 * sx, y0), col=p['accent'], w=12, amp=0.5)
            sk.line((x0, y0), (x0, y0 + 85 * sy), col=p['accent'], w=12, amp=0.5)
    elif state == 'paper_cut':
        # Viền giấy cắt 2.5D sticker + 3 mảnh tam giác giấy nổi bật
        sk.rrect(165, 165, 1035, 1035, r=64, fill=None, col=(255, 253, 246, 255), w=22)
        sk.rrect(165, 165, 1035, 1035, r=64, fill=None, col=p['accent'], w=7)
        sk.polyline([(920, 175), (995, 225), (915, 265)], fill=(252, 206, 62, 255), col=INK, w=8, close=True)
        sk.polyline([(205, 865), (275, 825), (285, 915)], fill=p['main'], col=INK, w=8, close=True)
        sk.polyline([(930, 880), (995, 850), (975, 945)], fill=p['dark'], col=INK, w=8, close=True)
    elif state == 'speech':
        # Bong bóng thoại truyện tranh 3 chấm góc phải trên
        sk.ellipse(905, 265, 118, 86, fill=WHITE, col=INK, w=11)
        sk.polyline([(825, 325), (790, 395), (875, 345)], fill=WHITE, col=INK, w=10, close=True, off=(0, 0))
        for dx in (-42, 0, 42):
            sk.ellipse(905 + dx, 265, 14, 14, fill=p['accent'], col=INK, w=4, off=(0, 0))
    elif state == 'crown':
        # Vương miện vàng nghiêng nhẹ góc phải trên
        pts = [(815, 330), (800, 205), (868, 258), (912, 180), (956, 258), (1022, 205), (998, 330)]
        sk.polyline(pts, fill=(250, 204, 21, 255), col=INK, w=11, close=True)
        sk.rrect(818, 320, 995, 355, r=10, fill=p['accent'], col=INK, w=8)
        sk.sparkle(912, 138, 24, (254, 240, 138, 255))
    elif state == 'stamp':
        # Con dấu chứng thực đỏ nghiêng góc phải trên
        sk.ellipse(905, 285, 96, 96, fill=(254, 242, 242, 240), col=(212, 48, 48, 255), w=14)
        sk.ellipse(905, 285, 70, 70, fill=None, col=(212, 48, 48, 255), w=6, off=(0, 0))
        sk.polyline([(870, 285), (898, 316), (946, 256)], col=(212, 48, 48, 255), w=13, amp=0.5)


STATE_NAMES = (
    'default', 'rise', 'drop', 'alert', 'loop', 'lock',
    'spark', 'timer', 'split', 'shield', 'drain', 'target',
    'paper_cut', 'speech', 'crown', 'stamp',
)


def _draw_badge(sk: _Sketch, label: str, p: dict) -> None:
    txt = str(label or '').strip().upper()[:12]
    if not txt:
        return
    try:
        font = ImageFont.truetype(HAND_FONT_PATH, 56)
    except Exception:
        return
    tw = sk.d.textlength(txt, font=font)
    bw = int(tw + 68)
    bh = 88
    bx0 = 165
    by0 = 165
    sk.rrect(bx0, by0, bx0 + bw, by0 + bh, r=42, fill=(252, 244, 198, 255), col=INK, w=10, off=(5, 6))
    sk.d.text((bx0 + 34, by0 + 10), txt, font=font, fill=INK)


# =========================================================== API công khai + inverted index <2ms
_CATALOG_CACHE: dict[str, dict] | None = None
_NORM_LIST: list[tuple[str, str, set[str], list[str]]] | None = None
_TOKEN_INDEX: dict[str, list[int]] | None = None


def _norm(s: str) -> str:
    x = unicodedata.normalize('NFD', str(s or '').lower()).replace('đ', 'd')
    x = ''.join(c for c in x if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9\s]', ' ', x)).strip()


def load_catalog() -> dict[str, dict]:
    global _CATALOG_CACHE, _NORM_LIST, _TOKEN_INDEX
    if _CATALOG_CACHE is None:
        cat: dict[str, dict] = {}
        try:
            with open(CATALOG_PATH, encoding='utf-8') as fh:
                data = json.load(fh)
            if data.get('v') == 2:
                domains = data.get('domains', [])
                motifs = data.get('motifs', [])
                states = data.get('states', [])
                for row in data.get('items', []):
                    cid, name, di, mi, si, badge, kw_str = row
                    dm = domains[di]
                    kws = [k.strip() for k in str(kw_str or '').split('|') if k.strip()]
                    cat[cid] = {
                        'id': cid,
                        'name': name,
                        'domain': dm['id'],
                        'domain_label': dm['label'],
                        'palette': dm['palette'],
                        'motif': motifs[mi],
                        'state': states[si],
                        'badge': badge,
                        'keywords': kws,
                    }
            else:
                cat = {it['id']: it for it in data.get('items', [])}
        except Exception:
            cat = {}
        _CATALOG_CACHE = cat
        _NORM_LIST = []
        _TOKEN_INDEX = {}
        for idx, (cid, it) in enumerate(cat.items()):
            name_n = _norm(it.get('name', ''))
            dom_n = _norm(it.get('domain_label', ''))
            kws = [_norm(k) for k in it.get('keywords', []) if _norm(k)]
            toks = set(name_n.split()) | set(dom_n.split()) | set(w for kw in kws for w in kw.split())
            _NORM_LIST.append((cid, name_n, toks, kws))
            for tok in toks:
                if len(tok) > 1 and tok not in _STOP:
                    _TOKEN_INDEX.setdefault(tok, []).append(idx)
    return _CATALOG_CACHE


def _strip_prefix(comp_id: str) -> str:
    s = str(comp_id or '').strip()
    if s.startswith('comp/') or s.startswith('comp:'):
        s = s[5:]
    return s


def has_component(comp_id: str) -> bool:
    return _strip_prefix(comp_id) in load_catalog()


def get_component_motif(comp_id: str) -> str:
    """Trả về motif gốc của thành phần để tránh vẽ lặp cùng một hình minh họa."""
    cid = _strip_prefix(comp_id)
    it = load_catalog().get(cid)
    return str(it.get('motif') or '') if it else ''


@lru_cache(maxsize=256)
def _render_cached(comp_id: str, size: int) -> Image.Image:
    cat = load_catalog()
    it = cat.get(comp_id)
    if not it:
        raise KeyError(f'Unknown sketch component: {comp_id}')
    seed = int(hashlib.md5(comp_id.encode('utf-8')).hexdigest()[:8], 16)
    pal = PALETTES.get(it.get('palette', 'tech'), PALETTES['tech'])
    motif = it.get('motif', 'lightbulb_idea')
    state = it.get('state', 'default')
    drawer = MOTIF_DRAWERS.get(motif, _m_lightbulb_idea)
    sk = _Sketch(seed)
    drawer(sk, pal)
    _apply_state_overlay(sk, state, pal)
    if it.get('badge'):
        _draw_badge(sk, it['badge'], pal)
    if size != CANVAS:
        return sk.im.resize((size, size), Image.Resampling.LANCZOS)
    return sk.im.copy()


def render_component(comp_id: str, size: int = 600) -> Image.Image:
    """Trả về ảnh RGBA vẽ tay sắc nét cho thành phần `comp_id`."""
    cid = _strip_prefix(comp_id)
    return _render_cached(cid, int(size)).copy()


def render_component_data_uri(comp_id: str, size: int = 520) -> str:
    """Trả về PNG Data URI base64 của thành phần vẽ tay (tối ưu nhúng HTML Bản Tin)."""
    import base64
    import io
    im = render_component(comp_id, size=size)
    buf = io.BytesIO()
    im.save(buf, format='PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')


_STOP = {
    'va', 'la', 'co', 'cho', 'cua', 'the', 'nhung', 'mot', 'cac', 'nhieu', 'khi', 'thi', 'se',
    'da', 'duoc', 'de', 'den', 'tu', 'voi', 'trong', 'ban', 'minh', 'nay', 'do', 'ra', 'vao',
    'len', 'xuong', 'hay', 'hon', 'nhu', 'rat', 'qua', 'lam', 'biet', 'thay', 'noi', 'ngay',
    'khong', 'chua', 'roi', 'cung', 'con', 'ma', 'vi', 'nen', 'o', 'tai',
}


_GENERIC_VAR_KWS = {
    'tang', 'tot hon', 'hieu qua', 'but pha', 'sai lam', 'bay', 'nguy co', 'rui ro', 'luu y',
    'cach lam', 'giai phap', 'bi quyet', 'chuan', 'giam', 'tut doc', 'thua lo', 'kem hieu qua',
    'lap lai', 'thoi quen', 'chu ky', 'mac ket', 'khoa chat', 'bi chan', 'kho khan', 'be tac',
    'thoi diem', 'hen gio', 'kip thoi', 'nhip do', 'khac biet', 'doi chieu', 'lua chon', 'hai mat',
    'cot loi', 'bao ve', 'uu tien', 'mau chot', 'tang truong', 'canh bao', 'quy trinh', 'suy giam',
    'vong lap', 'rao can', 'dung luc', 'so sanh', 'trong tam', 'truoc', 'sau', 'nhanh',
}


def match_component(text_big: str, text_say: str, used=(), used_motifs=()) -> tuple[str | None, float]:
    """Khớp ngữ nghĩa siêu nhanh (<2ms) trên 10.240+ thành phần nhờ inverted token index."""
    cat = load_catalog()
    if not _NORM_LIST or not _TOKEN_INDEX:
        return None, 0.0
    used_set = {_strip_prefix(u) for u in used if u}
    used_motif_set = {str(m).strip() for m in (used_motifs or ()) if m}
    for uid in used_set:
        um = cat.get(uid, {}).get('motif')
        if um:
            used_motif_set.add(um)
    big_n = _norm(text_big)
    say_n = _norm(text_say)
    full_n = f'{big_n} {say_n}'.strip()
    big_toks = {w for w in big_n.split() if len(w) > 1 and w not in _STOP}
    say_toks = {w for w in say_n.split() if len(w) > 1 and w not in _STOP}
    all_toks = big_toks | say_toks
    if not all_toks:
        return None, 0.0

    # Bỏ qua các token quá chung chung khi gom ứng viên nếu có token cụ thể
    specific_big = {w for w in big_toks if w not in _GENERIC_VAR_KWS}
    specific_say = {w for w in say_toks if w not in _GENERIC_VAR_KWS}
    q_big = specific_big or big_toks
    q_say = specific_say or say_toks

    hits: dict[int, float] = {}
    for tok in q_big:
        df = len(_TOKEN_INDEX.get(tok, ()))
        idf = 1.0 if df < 80 else (0.5 if df < 400 else 0.15)
        for idx in _TOKEN_INDEX.get(tok, ()):
            hits[idx] = hits.get(idx, 0.0) + 2.4 * idf
    for tok in q_say - q_big:
        df = len(_TOKEN_INDEX.get(tok, ()))
        idf = 1.0 if df < 80 else (0.5 if df < 400 else 0.15)
        for idx in _TOKEN_INDEX.get(tok, ()):
            hits[idx] = hits.get(idx, 0.0) + 0.9 * idf
    if not hits:
        return None, 0.0

    cand_indices = sorted(hits, key=hits.__getitem__, reverse=True)[:320]
    best_id, best_sc = None, 0.0
    for idx in cand_indices:
        cid, name_n, toks, kws = _NORM_LIST[idx]
        motif = cat.get(cid, {}).get('motif', '')
        base_name = name_n.split('  ')[0].strip()
        sc = 0.0
        for kw in kws:
            if not kw:
                continue
            mult = 0.18 if kw in _GENERIC_VAR_KWS else 1.0
            if kw in big_n:
                sc += (6.5 + min(len(kw.split()), 3) * 2.0) * mult
            elif kw in say_n:
                sc += (2.8 + min(len(kw.split()), 3) * 1.0) * mult
        if base_name and base_name in full_n:
            sc += 10.0
        sc += 1.6 * len(q_big & toks)
        sc += 0.6 * len(q_say & toks)
        # Ưu tiên biến thể gốc nếu điểm bằng nhau để nhãn sạch & đúng trọng tâm hơn
        if not any(cid.endswith(suf) for suf in ('_so_sanh', '_vong_lap', '_rao_can', '_dung_luc', '_trong_tam', '_suy_giam')):
            sc += 0.35
        if cid in used_set:
            sc *= 0.04
        elif motif and motif in used_motif_set:
            sc *= 0.07
        if sc > best_sc:
            best_id, best_sc = cid, sc
    # Nếu tất cả top ứng viên đều trùng motif đã vẽ, ưu tiên thêm motif chưa dùng trong toàn kho
    if best_id and best_id not in used_set and cat.get(best_id, {}).get('motif') in used_motif_set:
        for cid, it in cat.items():
            if cid in used_set:
                continue
            m = it.get('motif', '')
            if m and m not in used_motif_set:
                return cid, best_sc
    return best_id, best_sc
