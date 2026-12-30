# -*- coding: utf-8 -*-
"""Hệ thống sinh 1.200+ thành phần minh họa vẽ tay (24 lĩnh vực đời sống & thương mại).

Đặc điểm:
- Vẽ supersampling 2x (1200x1200 RGBA -> downsample LANCZOS về `size x size`) để nét mực siêu mượt.
- Nét mực chì/bút dạ hữu cơ rung nhẹ tự nhiên (#1E1B18) + mảng màu nước pastel lệch nhẹ kiểu editorial.
- Tương thích 100% với `VP.extract_3stage()` & `stroke.plan()` để bàn tay vẽ từng nét + tô màu nước thật.
- 40 motif nền tảng đa lớp × 12 trạng thái ngữ nghĩa × 12 bảng màu lĩnh vực × huy hiệu viết tay tùy chọn.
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


STATE_NAMES = (
    'default', 'rise', 'drop', 'alert', 'loop', 'lock',
    'spark', 'timer', 'split', 'shield', 'drain', 'target',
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


# =========================================================== API công khai + khớp từ khóa
_CATALOG_CACHE: dict[str, dict] | None = None
_NORM_INDEX: list[tuple[str, str, set[str], list[str]]] | None = None


def _norm(s: str) -> str:
    x = unicodedata.normalize('NFD', str(s or '').lower()).replace('đ', 'd')
    x = ''.join(c for c in x if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9\s]', ' ', x)).strip()


def load_catalog() -> dict[str, dict]:
    global _CATALOG_CACHE, _NORM_INDEX
    if _CATALOG_CACHE is None:
        try:
            with open(CATALOG_PATH, encoding='utf-8') as fh:
                data = json.load(fh)
            _CATALOG_CACHE = {it['id']: it for it in data.get('items', [])}
        except Exception:
            _CATALOG_CACHE = {}
        _NORM_INDEX = []
        for cid, it in _CATALOG_CACHE.items():
            name_n = _norm(it.get('name', ''))
            dom_n = _norm(it.get('domain_label', ''))
            kws = [_norm(k) for k in it.get('keywords', []) if _norm(k)]
            toks = set(name_n.split()) | set(dom_n.split()) | set(w for kw in kws for w in kw.split())
            _NORM_INDEX.append((cid, name_n, toks, kws))
    return _CATALOG_CACHE


def _strip_prefix(comp_id: str) -> str:
    s = str(comp_id or '').strip()
    if s.startswith('comp/') or s.startswith('comp:'):
        s = s[5:]
    return s


def has_component(comp_id: str) -> bool:
    return _strip_prefix(comp_id) in load_catalog()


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


_STOP = {
    'va', 'la', 'co', 'cho', 'cua', 'the', 'nhung', 'mot', 'cac', 'nhieu', 'khi', 'thi', 'se',
    'da', 'duoc', 'de', 'den', 'tu', 'voi', 'trong', 'ban', 'minh', 'nay', 'do', 'ra', 'vao',
    'len', 'xuong', 'hay', 'hon', 'nhu', 'rat', 'qua', 'lam', 'biet', 'thay', 'noi', 'ngay',
    'khong', 'chua', 'roi', 'cung', 'con', 'se', 'nhung', 'ma', 'vi', 'nen', 'o', 'tai',
}


def match_component(text_big: str, text_say: str, used=()) -> tuple[str | None, float]:
    """Khớp ngữ nghĩa tốt nhất trong 1.200+ thành phần vẽ tay (ưu tiên chưa dùng)."""
    load_catalog()
    if not _NORM_INDEX:
        return None, 0.0
    used_set = {_strip_prefix(u) for u in used if u}
    big_n = _norm(text_big)
    say_n = _norm(text_say)
    full_n = f'{big_n} {say_n}'.strip()
    big_toks = {w for w in big_n.split() if len(w) > 1 and w not in _STOP}
    say_toks = {w for w in say_n.split() if len(w) > 1 and w not in _STOP}

    best_id, best_sc = None, 0.0
    for cid, name_n, toks, kws in _NORM_INDEX:
        sc = 0.0
        for kw in kws:
            if not kw:
                continue
            if kw in big_n:
                sc += 6.0 + min(len(kw.split()), 3) * 1.8
            elif kw in say_n:
                sc += 2.6 + min(len(kw.split()), 3) * 0.9
        if name_n and name_n in full_n:
            sc += 8.0
        sc += 1.4 * len(big_toks & toks)
        sc += 0.55 * len(say_toks & toks)
        if cid in used_set:
            sc *= 0.08
        if sc > best_sc:
            best_id, best_sc = cid, sc
    return best_id, best_sc
