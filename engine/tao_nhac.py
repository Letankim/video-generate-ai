# -*- coding: utf-8 -*-
"""Tự soạn nhạc nền bằng máy (không dùng bản ghi của ai nên không dính bản quyền).
Mỗi bài là một vòng lặp liền mạch; phần mềm tự lặp cho đủ độ dài video.
Chạy: python engine/tao_nhac.py  -> engine/assets/nhac/<mã>.m4a + _danh_sach.json
"""
import json, os, subprocess, sys
import numpy as np

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'assets', 'nhac')

NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def hz(name, octave):
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def midi_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a=0.005, d=0.0, s=1.0, r=0.05, tau=None):
    t = np.arange(n) / SR
    e = np.ones(n, np.float32)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    if tau:
        e[na:] *= np.exp(-(t[na:] - a) / tau)
    nr = min(n, int(r * SR))
    if nr > 0:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


# ---------------- nhạc cụ ----------------
def epiano(f, dur, vel=1.0):
    """Đàn piano điện êm: âm cơ bản + vài hoạ âm tắt nhanh hơn + rung nhẹ."""
    n = int(dur * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t / 1.6)
         + 0.28 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.55)
         + 0.08 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.25)
         + 0.05 * np.sin(2 * np.pi * 4.01 * f * t) * np.exp(-t / 0.08))
    y *= 1 + 0.07 * np.sin(2 * np.pi * 4.6 * t)
    return (y * env_adsr(n, a=0.004, r=0.12) * vel).astype(np.float32)


def pluck(f, dur, vel=1.0, bright=0.5, seed=0):
    """Dây gảy (kiểu ukulele) theo thuật toán Karplus-Strong."""
    n = int(dur * SR)
    p = max(2, int(SR / f))
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, p).astype(np.float32)
    for _ in range(2):                                   # bớt chói
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n, np.float32)
    decay = 0.996 - (1 - bright) * 0.004
    i = 0
    while i < n:
        k = min(p, n - i)
        out[i:i + k] = buf[:k]
        nb = decay * 0.5 * (buf + np.roll(buf, -1))
        buf = nb
        i += k
    return out * env_adsr(n, a=0.002, r=0.08) * vel


def pad(freqs, dur, vel=1.0):
    """Lớp nền mềm: mỗi nốt 3 dây hơi lệch cao độ, vào chậm ra chậm."""
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n, np.float32)
    for f in freqs:
        for det in (-0.0035, 0.0, 0.0042):
            ff = f * (1 + det)
            y += (np.sin(2 * np.pi * ff * t) + 0.22 * np.sin(2 * np.pi * 2 * ff * t) + 0.06 * np.sin(2 * np.pi * 3 * ff * t)).astype(np.float32)
    y /= max(1, 3 * len(freqs))
    e = np.minimum(1, t / 0.7) * np.minimum(1, (dur - t) / 0.9)
    return (y * np.clip(e, 0, 1) * vel).astype(np.float32)


def bass(f, dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(2 * np.pi * 2 * f * t)
    return (y * env_adsr(n, a=0.008, r=0.08, tau=0.9) * vel).astype(np.float32)


def kick(vel=1.0):
    n = int(0.32 * SR); t = np.arange(n) / SR
    f = 48 + 70 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t / 0.11) * vel).astype(np.float32)


def shaker(vel=1.0, seed=0):
    n = int(0.09 * SR); t = np.arange(n) / SR
    x = np.random.default_rng(seed).standard_normal(n).astype(np.float32)
    x = np.diff(x, prepend=0)                            # bỏ âm trầm, chỉ còn tiếng "xè"
    return (x * np.exp(-t / 0.022) * 0.25 * vel).astype(np.float32)


def snap(vel=1.0, seed=0):
    n = int(0.18 * SR); t = np.arange(n) / SR
    x = np.random.default_rng(seed + 9).standard_normal(n).astype(np.float32)
    k = 6
    x = np.convolve(x, np.ones(k) / k, mode='same')
    return (x * np.exp(-t / 0.045) * 0.55 * vel).astype(np.float32)


def reverb(x, wet=0.2, length=1.6, tau=0.42, seed=1):
    n = int(length * SR); t = np.arange(n) / SR
    ir = np.random.default_rng(seed).standard_normal(n).astype(np.float32) * np.exp(-t / tau)
    ir = np.convolve(ir, np.ones(24) / 24, mode='same')  # tiếng vang ấm, không xì
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    nfft = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(ir, nfft), nfft)[:len(x) + n].astype(np.float32)
    out = np.zeros(len(x) + n, np.float32)
    out[:len(x)] += x * (1 - wet)
    out += y * wet * 0.9
    return out


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    # lọc một cực (chạy theo khối cho nhanh bằng lfilter nếu có scipy)
    try:
        from scipy.signal import lfilter
        return lfilter([1 - a], [1, -a], x).astype(np.float32)
    except Exception:
        for i, v in enumerate(x):
            acc = (1 - a) * v + a * acc
            y[i] = acc
        return y


class Song:
    def __init__(self, bpm, bars, beats=4):
        self.bpm, self.bars, self.beats = bpm, bars, beats
        self.spb = 60.0 / bpm
        self.length = bars * beats * self.spb
        self.tail = 2.5
        self.tracks = {}

    def add(self, track, t, sig):
        buf = self.tracks.setdefault(track, np.zeros(int((self.length + self.tail + 4) * SR), np.float32))
        i = max(0, int(t * SR))
        k = min(len(sig), len(buf) - i)
        if k > 0:
            buf[i:i + k] += sig[:k]

    def render(self, mix, rev):
        n = int((self.length + self.tail) * SR)
        out = np.zeros(n + int(2 * SR), np.float32)
        for name, buf in self.tracks.items():
            b = buf[:n] * mix.get(name, 1.0)
            if rev.get(name):
                b = reverb(b, wet=rev[name])[:len(out)]
            out[:len(b)] += b[:len(out)]
        L = int(self.length * SR)
        loop = out[:L].copy()
        tail = out[L:L + int(self.tail * SR)]
        loop[:len(tail)] += tail                         # phần ngân ở cuối cộng vào đầu -> lặp liền mạch
        loop = lowpass(loop, 9000)
        loop -= loop.mean()
        rms = np.sqrt((loop ** 2).mean()) + 1e-9
        loop = np.tanh(loop / rms * 0.1 * 2.2) / 2.2     # chuẩn độ to + nén nhẹ
        return loop.astype(np.float32)


def chord(names, octave=4):
    """'C E G' -> các tần số, nốt sau thấp hơn nốt trước thì lên quãng tám."""
    out, last = [], -1
    for nm in names.split():
        m = NOTE[nm] + 12 * (octave + 1)
        while m <= last:
            m += 12
        out.append(m); last = m
    return out


# ---------------- 3 bài ----------------
def bai_nhe_nhang():
    """Nhẹ nhàng (mặc định cho video kiến thức): piano lofi ấm, trống rất nhẹ."""
    s = Song(84, 16)
    prog = [('F A C E', 'F'), ('E G B D', 'E'), ('D F A C', 'D'), ('C E G B', 'C')]
    rng = np.random.default_rng(5)
    penta = [0, 2, 4, 7, 9]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for k, m in enumerate(ms):                          # rải hợp âm nhẹ
            s.add('piano', t0 + k * 0.03, epiano(midi_hz(m), 2.8, 0.26))
        for k, m in enumerate(ms[1:]):
            s.add('piano', t0 + 2.5 * s.spb + k * 0.025, epiano(midi_hz(m + 12), 1.6, 0.09))
        s.add('bass', t0, bass(hz(root, 2), 2 * s.spb, 0.55))
        s.add('bass', t0 + 2.5 * s.spb, bass(hz(root, 2) * (1.5 if bar % 2 else 1.0), 1.4 * s.spb, 0.4))
        for b_ in range(4):
            if b_ in (0, 2) and bar >= 2:
                s.add('drum', t0 + b_ * s.spb, kick(0.55 if b_ == 0 else 0.4))
            if b_ in (1, 3) and bar >= 4:
                s.add('drum', t0 + b_ * s.spb, snap(0.28, bar * 4 + b_))
            if bar >= 2:
                for h in (0, 0.5):
                    s.add('hat', t0 + (b_ + h) * s.spb + 0.012 * rng.standard_normal(), shaker(0.5 if h else 0.3, bar * 8 + b_))
        if bar >= 4 and bar % 4 in (0, 2):                 # giai điệu thưa, ngũ cung
            base = 79
            for st in (0.0, 1.0, 1.5, 2.5):
                m = base + penta[int(rng.integers(0, 5))] - (12 if rng.random() < 0.2 else 0)
                s.add('lead', t0 + st * s.spb, epiano(midi_hz(m), 1.2, 0.1))
    return s.render({'piano': 1.0, 'bass': 0.28, 'drum': 0.3, 'hat': 1.2, 'lead': 1.1},
                    {'piano': 0.28, 'lead': 0.35, 'drum': 0.08})


def bai_tuoi_sang():
    """Tươi sáng (học bổng, tin vui, đi làm): ukulele gảy rải + vỗ tay nhẹ."""
    s = Song(100, 16)
    prog = [('C E G', 'C'), ('G B D', 'G'), ('A C E', 'A'), ('F A C', 'F')]
    pat = [0, 1, 2, 1, 0, 1, 2, 1]
    rng = np.random.default_rng(9)
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for k, idx in enumerate(pat):
            s.add('uke', t0 + k * 0.5 * s.spb + 0.006 * rng.standard_normal(),
                  pluck(midi_hz(ms[idx]), 1.1, 0.42 if k % 2 == 0 else 0.3, seed=bar * 8 + k))
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms], 4 * s.spb + 0.3, 0.22))
        s.add('bass', t0, bass(hz(root, 2), 1.5 * s.spb, 0.55))
        s.add('bass', t0 + 2 * s.spb, bass(hz(root, 2), 1.5 * s.spb, 0.45))
        if bar >= 2:
            s.add('drum', t0, kick(0.5)); s.add('drum', t0 + 2 * s.spb, kick(0.4))
            s.add('drum', t0 + 1 * s.spb, snap(0.3, bar)); s.add('drum', t0 + 3 * s.spb, snap(0.3, bar + 50))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.4 if h % 2 else 0.22, bar * 8 + h))
        if bar >= 8 and bar % 2 == 0:                      # câu "huýt sáo" đơn giản
            mel = [ms[2] + 12, ms[1] + 12, ms[0] + 12, ms[1] + 12]
            for k, m in enumerate(mel):
                s.add('lead', t0 + k * s.spb, epiano(midi_hz(m), 0.9, 0.08))
    return s.render({'uke': 2.2, 'pad': 0.7, 'bass': 0.25, 'drum': 0.25, 'hat': 1.2, 'lead': 1.2},
                    {'uke': 0.2, 'pad': 0.3, 'lead': 0.3})


def bai_tram_lang():
    """Trầm lắng (lưu ý, cảnh báo, chuyện thật): lớp nền dày + vài nốt piano chậm."""
    s = Song(70, 16)
    prog = [('A C E', 'A'), ('F A C', 'F'), ('C E G', 'C'), ('G B D', 'G')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms] + [midi_hz(ms[0] - 12)], 4 * s.spb + 0.6, 0.5))
        s.add('bass', t0, bass(hz(root, 2), 3.5 * s.spb, 0.5))
        for k, st in enumerate((0, 1.5, 3)):
            m = ms[(k + bar) % 3] + 24
            s.add('piano', t0 + st * s.spb, epiano(midi_hz(m), 2.5, 0.16))
        if bar >= 4:
            s.add('drum', t0, kick(0.35)); s.add('drum', t0 + 0.35 * s.spb, kick(0.22))   # nhịp tim nhẹ
    return s.render({'pad': 1.0, 'bass': 0.25, 'piano': 1.3, 'drum': 0.3}, {'pad': 0.3, 'piano': 0.4})


def bai_kich_tinh():
    """Kịch tính (tổng tài, plot twist, review sâu): bass đập dồn + arpeggio thứ căng thẳng."""
    s = Song(118, 16)
    prog = [('D F A', 'D'), ('A# D F', 'A#'), ('G A# D', 'G'), ('A C# E', 'A')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms] + [midi_hz(ms[0] - 12)], 4 * s.spb + 0.3, 0.36))
        for k in range(8):
            st = k * 0.5 * s.spb
            s.add('bass', t0 + st, bass(hz(root, 2), 0.48 * s.spb, 0.62 if k % 2 == 0 else 0.36))
            s.add('arp', t0 + st, pluck(midi_hz(ms[k % 3] + 12 + (12 if k in (3, 7) else 0)), 0.45, 0.24, bright=0.75, seed=bar * 16 + k))
        if bar >= 2:
            for k in (0, 1.5, 2, 3.5):
                s.add('drum', t0 + k * s.spb, kick(0.68 if k in (0, 2) else 0.42))
            s.add('drum', t0 + 1 * s.spb, snap(0.32, bar + 10))
            s.add('drum', t0 + 3 * s.spb, snap(0.38, bar + 70))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.32 if h % 2 else 0.18, bar * 10 + h))
    return s.render({'pad': 0.78, 'bass': 0.34, 'arp': 1.25, 'drum': 0.45, 'hat': 0.9},
                    {'pad': 0.3, 'arp': 0.22})


def bai_cong_nghe():
    """Công nghệ & Kinh doanh: synth điện tử hiện đại, nhịp gọn, sạch sẽ."""
    s = Song(108, 16)
    prog = [('A C E', 'A'), ('F A C', 'F'), ('G B D', 'G'), ('E G B', 'E')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms], 4 * s.spb + 0.2, 0.28))
        for k in range(4):
            s.add('bass', t0 + k * s.spb, bass(hz(root, 2), 0.78 * s.spb, 0.5))
        for k in (0, 0.75, 1.5, 2.25, 3, 3.5):
            s.add('synth', t0 + k * s.spb, epiano(midi_hz(ms[int(k * 2) % 3]), 0.55, 0.18))
        if bar >= 1:
            for k in (0, 2):
                s.add('drum', t0 + k * s.spb, kick(0.55))
            for k in (1, 3):
                s.add('drum', t0 + k * s.spb, snap(0.26, bar + 120))
            for h in range(16):
                s.add('hat', t0 + h * 0.25 * s.spb, shaker(0.26 if h % 4 == 2 else 0.12, bar * 16 + h))
    return s.render({'pad': 0.75, 'bass': 0.3, 'synth': 1.15, 'drum': 0.38, 'hat': 0.9},
                    {'pad': 0.25, 'synth': 0.28})


def bai_hao_hung():
    """Hào hứng & Truyền cảm hứng: hợp âm trưởng rộng mở, tiết tấu tiến lên."""
    s = Song(116, 16)
    prog = [('C E G', 'C'), ('G B D', 'G'), ('A C E', 'A'), ('F A C', 'F')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        s.add('pad', t0, pad([midi_hz(m) for m in ms], 4 * s.spb + 0.35, 0.34))
        for k in range(8):
            s.add('uke', t0 + k * 0.5 * s.spb,
                  pluck(midi_hz(ms[(k // 2 + k) % 3]), 0.85, 0.42 if k % 2 == 0 else 0.28, bright=0.68, seed=bar * 9 + k))
        for k in (0, 1.5, 2.5):
            s.add('bass', t0 + k * s.spb, bass(hz(root, 2), 1.1 * s.spb, 0.56))
        if bar >= 2:
            for k in range(4):
                s.add('drum', t0 + k * s.spb, kick(0.58 if k % 2 == 0 else 0.36))
            s.add('drum', t0 + 1 * s.spb, snap(0.35, bar + 200))
            s.add('drum', t0 + 3 * s.spb, snap(0.35, bar + 260))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.36 if h % 2 else 0.2, bar * 8 + h))
        if bar >= 4:
            for k, m in enumerate((ms[2] + 12, ms[1] + 12, ms[2] + 12, ms[0] + 24)):
                s.add('lead', t0 + k * s.spb, epiano(midi_hz(m), 0.8, 0.11))
    return s.render({'uke': 1.85, 'pad': 0.8, 'bass': 0.28, 'drum': 0.34, 'hat': 1.0, 'lead': 1.1},
                    {'uke': 0.22, 'pad': 0.32, 'lead': 0.28})


def bai_lofi_chill():
    """Lo-fi Chill & Cà phê: hợp âm 7 ấm áp, nhịp lười thư giãn."""
    s = Song(80, 16)
    prog = [('D F A C', 'D'), ('G B D F', 'G'), ('C E G B', 'C'), ('A C E G', 'A')]
    rng = np.random.default_rng(17)
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for k, m in enumerate(ms):
            s.add('piano', t0 + k * 0.045, epiano(midi_hz(m), 3.1, 0.22))
        s.add('piano', t0 + 2.5 * s.spb, epiano(midi_hz(ms[2] + 12), 1.8, 0.12))
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms[:3]], 4 * s.spb + 0.4, 0.22))
        s.add('bass', t0, bass(hz(root, 2), 2.4 * s.spb, 0.46))
        s.add('bass', t0 + 2.75 * s.spb, bass(hz(root, 2), 1.1 * s.spb, 0.36))
        if bar >= 1:
            s.add('drum', t0, kick(0.46))
            s.add('drum', t0 + 2.5 * s.spb, kick(0.36))
            s.add('drum', t0 + 1 * s.spb, snap(0.22, bar + 301))
            s.add('drum', t0 + 3 * s.spb, snap(0.24, bar + 341))
            for h in range(8):
                sw = 0.04 if h % 2 else 0.0
                s.add('hat', t0 + (h * 0.5 + sw) * s.spb, shaker(0.28 if h % 2 else 0.15, bar * 8 + h + 30))
        if bar >= 4 and bar % 2 == 0:
            for st, idx in ((0.5, 3), (1.75, 2), (3.25, 1)):
                if rng.random() > 0.15:
                    s.add('lead', t0 + st * s.spb, epiano(midi_hz(ms[idx] + 12), 1.3, 0.09))
    return s.render({'piano': 1.05, 'pad': 0.65, 'bass': 0.28, 'drum': 0.28, 'hat': 0.9, 'lead': 1.0},
                    {'piano': 0.32, 'pad': 0.35, 'lead': 0.38})


def bai_tin_tuc():
    """Bản tin & Thời sự 24H: pulse điện tử gọn, nhịp đều hiện đại."""
    s = Song(114, 16)
    prog = [('E G B', 'E'), ('C E G', 'C'), ('G B D', 'G'), ('D F# A', 'D')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms], 4 * s.spb + 0.15, 0.24))
        for k in range(16):
            st = k * 0.25 * s.spb
            vel = 0.18 if k % 4 == 0 else 0.10 if k % 2 == 0 else 0.07
            s.add('arp', t0 + st, pluck(midi_hz(ms[k % 3] + (12 if k in (7, 15) else 0)), 0.26, vel, bright=0.82, seed=bar * 16 + k + 50))
        for k in (0, 1, 2, 3):
            s.add('bass', t0 + k * s.spb, bass(hz(root, 2), 0.7 * s.spb, 0.44 if k % 2 == 0 else 0.34))
        if bar >= 1:
            for k in (0, 2):
                s.add('drum', t0 + k * s.spb, kick(0.5))
            for k in (1, 3):
                s.add('drum', t0 + k * s.spb, snap(0.24, bar + 400))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.26 if h % 2 else 0.14, bar * 8 + h + 40))
    return s.render({'pad': 0.7, 'arp': 1.5, 'bass': 0.32, 'drum': 0.34, 'hat': 0.85},
                    {'pad': 0.22, 'arp': 0.18})


def bai_co_trang():
    """Cổ trang & Á Đông: đàn tranh ngũ cung Karplus-Strong + sáo pad mềm."""
    s = Song(82, 16)
    penta = [midi_hz(m) for m in (62, 64, 66, 69, 71, 74, 76, 78, 81)]  # D E F# A B
    prog = [('D A', 'D'), ('B F#', 'B'), ('G D', 'G'), ('A E', 'A')]
    motifs = [[0, 2, 3, 5, 3, 2], [4, 3, 2, 0, 2, 3], [5, 6, 5, 3, 2, 3], [3, 2, 0, 2, 4, 3]]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms] + [midi_hz(ms[0] + 12)], 4 * s.spb + 0.6, 0.32))
        s.add('bass', t0, bass(hz(root, 2), 3.6 * s.spb, 0.42))
        pat = motifs[bar % 4]
        for k, idx in enumerate(pat):
            st = (k * 0.65) * s.spb
            s.add('zither', t0 + st, pluck(penta[idx], 1.8, 0.38 if k % 2 == 0 else 0.28, bright=0.72, seed=bar * 7 + k + 70))
        if bar % 4 == 0:
            s.add('gong', t0, bass(hz(root, 1), 3.8 * s.spb, 0.55))
            s.add('gong', t0, epiano(hz(root, 2), 3.0, 0.14))
        if bar >= 2:
            s.add('drum', t0, kick(0.32))
            s.add('drum', t0 + 2.5 * s.spb, kick(0.24))
    return s.render({'pad': 0.85, 'zither': 2.0, 'bass': 0.24, 'gong': 0.4, 'drum': 0.24},
                    {'zither': 0.36, 'pad': 0.42, 'gong': 0.5})


def bai_kinh_di_bi_an():
    """Bí ẩn & Điều tra: nền thứ u ám, nhịp tim trầm & chuông cao lạnh."""
    s = Song(92, 16)
    prog = [('C D# G', 'C'), ('G# C D#', 'G#'), ('F G# C', 'F'), ('G B D', 'G')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms] + [midi_hz(ms[0] - 12)], 4 * s.spb + 0.5, 0.45))
        s.add('bass', t0, bass(hz(root, 2), 1.8 * s.spb, 0.52))
        s.add('bass', t0 + 2.0 * s.spb, bass(hz(root, 2), 1.8 * s.spb, 0.42))
        s.add('drum', t0, kick(0.55))
        s.add('drum', t0 + 0.35 * s.spb, kick(0.32))
        if bar >= 2:
            for k in (1, 3):
                s.add('drum', t0 + k * s.spb, kick(0.26))
        if bar % 2 == 0:
            s.add('bell', t0 + 1.5 * s.spb, epiano(midi_hz(ms[1] + 36), 2.2, 0.08))
        else:
            s.add('bell', t0 + 2.5 * s.spb, epiano(midi_hz(ms[2] + 24), 2.0, 0.09))
        if bar >= 4:
            for k in range(8):
                s.add('hat', t0 + k * 0.5 * s.spb, shaker(0.18 if k % 2 else 0.1, bar * 8 + k + 90))
    return s.render({'pad': 0.95, 'bass': 0.34, 'drum': 0.4, 'bell': 1.25, 'hat': 0.75},
                    {'pad': 0.42, 'bell': 0.52})


def bai_lang_man():
    """Lãng mạn & Cảm xúc: piano rải sâu lắng cùng lớp pad dịu dàng."""
    s = Song(76, 16)
    prog = [('F A C', 'F'), ('C E G', 'C'), ('D F A', 'D'), ('A# D F', 'A#')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms], 4 * s.spb + 0.6, 0.38))
        s.add('bass', t0, bass(hz(root, 2), 3.6 * s.spb, 0.4))
        arp = [ms[0], ms[1], ms[2], ms[1] + 12, ms[2], ms[1], ms[0], ms[2]]
        for k, m in enumerate(arp):
            s.add('piano', t0 + k * 0.5 * s.spb, epiano(midi_hz(m), 2.2, 0.18 if k % 2 == 0 else 0.13))
        if bar >= 4 and bar % 2 == 0:
            for k, m in enumerate((ms[2] + 12, ms[1] + 12, ms[0] + 12)):
                s.add('lead', t0 + (k * 1.25 + 0.25) * s.spb, epiano(midi_hz(m), 1.9, 0.12))
    return s.render({'pad': 0.85, 'piano': 1.0, 'bass': 0.24, 'lead': 1.05},
                    {'pad': 0.42, 'piano': 0.36, 'lead': 0.42})


def bai_the_thao():
    """Thể thao & Bứt phá: four-on-the-floor sôi động, bass đẩy năng lượng."""
    s = Song(126, 16)
    prog = [('E G B', 'E'), ('G B D', 'G'), ('D F# A', 'D'), ('C E G', 'C')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms], 4 * s.spb + 0.15, 0.28))
        for k in range(4):
            s.add('drum', t0 + k * s.spb, kick(0.72))
            s.add('bass', t0 + (k + 0.5) * s.spb, bass(hz(root, 2), 0.45 * s.spb, 0.6))
        for k in (1, 3):
            s.add('drum', t0 + k * s.spb, snap(0.42, bar + 500))
        for h in range(8):
            s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.42 if h % 2 else 0.18, bar * 8 + h + 50))
        for k in range(8):
            m = ms[k % 3] + (12 if k in (2, 5, 7) else 0)
            s.add('lead', t0 + k * 0.5 * s.spb, pluck(midi_hz(m), 0.35, 0.22, bright=0.82, seed=bar * 11 + k + 500))
    return s.render({'pad': 0.72, 'bass': 0.36, 'drum': 0.46, 'hat': 1.0, 'lead': 1.3},
                    {'pad': 0.25, 'lead': 0.18})


def bai_sang_trong():
    """Sang trọng & Lifestyle: Rhodes jazz mượt mà, walking bass thanh lịch."""
    s = Song(98, 16)
    prog = [('C E G B', 'C'), ('A C E G', 'A'), ('D F A C', 'D'), ('G B D F', 'G')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for st in (0.0, 1.5, 2.5):
            for m in ms:
                s.add('piano', t0 + st * s.spb, epiano(midi_hz(m), 1.4, 0.14))
        walk = [0, 4, 7, 5]
        for k, off in enumerate(walk):
            s.add('bass', t0 + k * s.spb, bass(midi_hz(NOTE[root] + 12 * 3 + off), 0.85 * s.spb, 0.45))
        if bar >= 1:
            for k in (0, 2):
                s.add('drum', t0 + k * s.spb, kick(0.38))
            for k in (1, 3):
                s.add('drum', t0 + k * s.spb, snap(0.24, bar + 600))
            for h in range(8):
                sw = 0.05 if h % 2 else 0.0
                s.add('hat', t0 + (h * 0.5 + sw) * s.spb, shaker(0.32 if h % 2 else 0.16, bar * 8 + h + 60))
        if bar >= 4 and bar % 2 == 1:
            for k, m in enumerate((ms[3] + 12, ms[2] + 12, ms[1] + 12)):
                s.add('lead', t0 + (k + 0.5) * s.spb, epiano(midi_hz(m), 0.9, 0.11))
    return s.render({'piano': 1.0, 'bass': 0.3, 'drum': 0.28, 'hat': 1.0, 'lead': 1.0},
                    {'piano': 0.3, 'lead': 0.32})


def bai_hai_huoc():
    """Vui nhộn & Hài hước: giai điệu tưng tửng, staccato bắt tai."""
    s = Song(112, 16)
    prog = [('F A C', 'F'), ('C E G', 'C'), ('D F A', 'D'), ('A# D F', 'A#')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for k in (0, 1, 2, 3):
            s.add('bass', t0 + k * s.spb, bass(hz(root, 2) * (1.5 if k == 2 else 1.0), 0.4 * s.spb, 0.5))
        for k in (0.5, 1.5, 2.5, 3.5):
            for m in ms:
                s.add('uke', t0 + k * s.spb, pluck(midi_hz(m), 0.28, 0.24, bright=0.82, seed=bar * 12 + int(k * 2) + 700))
        bounce = [ms[0] + 12, ms[2] + 12, ms[1] + 12, ms[2] + 12, ms[0] + 24, ms[2] + 12]
        for k, m in enumerate(bounce):
            if k < 4 or bar % 2 == 1:
                s.add('lead', t0 + (k * 0.5 + (0.25 if k % 2 else 0)) * s.spb,
                      epiano(midi_hz(m), 0.3, 0.12))
        s.add('drum', t0, kick(0.48))
        s.add('drum', t0 + 2 * s.spb, kick(0.44))
        s.add('drum', t0 + 1 * s.spb, snap(0.32, bar + 700))
        s.add('drum', t0 + 3 * s.spb, snap(0.32, bar + 740))
    return s.render({'uke': 1.55, 'bass': 0.28, 'drum': 0.3, 'lead': 1.15},
                    {'uke': 0.18, 'lead': 0.2})


def bai_podcast_tam_su():
    """Podcast & Tâm sự: Rhodes ấm mượt, nhịp chậm sâu lắng hợp chia sẻ & kể chuyện."""
    s = Song(76, 16)
    prog = [('D F A C', 'D'), ('A# D F A', 'A#'), ('F A C E', 'F'), ('C E G A#', 'C')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms], 4 * s.spb + 0.4, 0.28))
        for k, m in enumerate(ms):
            s.add('piano', t0 + k * 0.06, epiano(midi_hz(m + 12), 2.4, 0.18))
        s.add('bass', t0, bass(hz(root, 2), 3.4 * s.spb, 0.44))
        if bar >= 2:
            s.add('drum', t0, kick(0.32))
            s.add('drum', t0 + 2 * s.spb, kick(0.24))
            for h in range(4):
                s.add('hat', t0 + (h + 0.5) * s.spb, shaker(0.18, bar * 4 + h + 800))
    return s.render({'pad': 0.72, 'piano': 1.05, 'bass': 0.26, 'drum': 0.22, 'hat': 0.7},
                    {'pad': 0.34, 'piano': 0.32})


def bai_tai_chinh_kinh_te():
    """Tài chính & Kinh tế: nhịp xung điềm tĩnh, bass vững và synth sắc nét."""
    s = Song(102, 16)
    prog = [('E G B', 'E'), ('C E G', 'C'), ('D F# A', 'D'), ('B D F#', 'B')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        s.add('pad', t0, pad([midi_hz(m - 12) for m in ms], 4 * s.spb + 0.2, 0.24))
        for k in range(8):
            st = k * 0.5 * s.spb
            s.add('synth', t0 + st, epiano(midi_hz(ms[k % 3]), 0.42, 0.16 if k % 2 == 0 else 0.10))
        for k in (0, 2):
            s.add('bass', t0 + k * s.spb, bass(hz(root, 2), 1.4 * s.spb, 0.48))
        if bar >= 1:
            for k in (0, 2):
                s.add('drum', t0 + k * s.spb, kick(0.46))
            for k in (1, 3):
                s.add('drum', t0 + k * s.spb, snap(0.20, bar + 820))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.22 if h % 2 else 0.12, bar * 8 + h + 820))
    return s.render({'pad': 0.65, 'synth': 1.08, 'bass': 0.28, 'drum': 0.30, 'hat': 0.8},
                    {'pad': 0.26, 'synth': 0.24})


def bai_chua_lanh_thien():
    """Chữa lành & Thiền định: pad bay bổng không trống, chuông ngũ cung thư giãn."""
    s = Song(62, 16)
    prog = [('C E G B', 'C'), ('A C E G', 'A'), ('F A C E', 'F'), ('G B D', 'G')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms] + [midi_hz(ms[0] - 12)], 4 * s.spb + 0.9, 0.46))
        s.add('bass', t0, bass(hz(root, 2), 3.8 * s.spb, 0.28))
        if bar % 2 == 0:
            s.add('bell', t0 + 0.5 * s.spb, epiano(midi_hz(ms[2] + 24), 3.2, 0.11))
        if bar % 2 == 1:
            s.add('bell', t0 + 2.0 * s.spb, epiano(midi_hz(ms[0] + 24), 3.0, 0.10))
    return s.render({'pad': 0.95, 'bass': 0.20, 'bell': 0.90},
                    {'pad': 0.45, 'bell': 0.50})


def bai_ban_hang_chot_don():
    """Bán hàng & Chốt đơn: năng lượng cao, tươi sáng bắt tai cho livestream & promo."""
    s = Song(122, 16)
    prog = [('G B D', 'G'), ('D F# A', 'D'), ('E G B', 'E'), ('C E G', 'C')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for k in range(4):
            s.add('bass', t0 + k * s.spb, bass(hz(root, 2), 0.72 * s.spb, 0.56))
            s.add('drum', t0 + k * s.spb, kick(0.56 if k % 2 == 0 else 0.48))
        for k in (0.5, 1.5, 2.5, 3.5):
            for m in ms:
                s.add('uke', t0 + k * s.spb, pluck(midi_hz(m), 0.34, 0.24, bright=0.85, seed=bar * 8 + int(k * 2) + 860))
        if bar >= 1:
            for k in (1, 3):
                s.add('drum', t0 + k * s.spb, snap(0.32, bar + 860))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.32 if h % 2 else 0.16, bar * 8 + h + 860))
        if bar >= 4:
            for k, m in enumerate((ms[2] + 12, ms[1] + 12, ms[0] + 12, ms[2] + 12)):
                s.add('lead', t0 + k * s.spb, epiano(midi_hz(m), 0.45, 0.10))
    return s.render({'uke': 1.45, 'bass': 0.30, 'drum': 0.38, 'hat': 0.9, 'lead': 1.0},
                    {'uke': 0.18, 'lead': 0.22})


def bai_hanh_dong_ruot_duoi():
    """Hành động & Rượt đuổi: bass 16th dồn dập, trống căng thẳng hợp cao trào phim ngắn."""
    s = Song(132, 16)
    prog = [('C D# G', 'C'), ('G# C D#', 'G#'), ('A# D F', 'A#'), ('G A# D', 'G')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 3)
        s.add('pad', t0, pad([midi_hz(m) for m in ms], 4 * s.spb + 0.2, 0.32))
        for k in range(8):
            st = k * 0.5 * s.spb
            s.add('bass', t0 + st, bass(hz(root, 2), 0.35 * s.spb, 0.62 if k % 2 == 0 else 0.38))
            s.add('arp', t0 + st, pluck(midi_hz(ms[k % 3] + 12), 0.28, 0.24, bright=0.88, seed=bar * 16 + k + 900))
        for k in (0, 1.5, 2, 3.0, 3.5):
            s.add('drum', t0 + k * s.spb, kick(0.68 if k in (0, 2) else 0.45))
        for k in (1, 3):
            s.add('drum', t0 + k * s.spb, snap(0.36, bar + 900))
        for h in range(16):
            s.add('hat', t0 + h * 0.25 * s.spb, shaker(0.28 if h % 4 == 2 else 0.14, bar * 16 + h + 900))
    return s.render({'pad': 0.72, 'bass': 0.36, 'arp': 1.20, 'drum': 0.46, 'hat': 0.9},
                    {'pad': 0.22, 'arp': 0.18})


def bai_hoc_tap_tap_trung():
    """Học tập & Tập trung: nhịp lo-fi mềm đều, không gắt hợp video giáo dục & kiến thức."""
    s = Song(80, 16)
    prog = [('F A C E', 'F'), ('D F A C', 'D'), ('G B D F', 'G'), ('C E G B', 'C')]
    for bar in range(s.bars):
        t0 = bar * 4 * s.spb
        ch, root = prog[bar % 4]
        ms = chord(ch, 4)
        for st in (0.0, 2.0):
            for m in ms:
                s.add('piano', t0 + st * s.spb, epiano(midi_hz(m), 1.9, 0.14))
        s.add('bass', t0, bass(hz(root, 2), 2.8 * s.spb, 0.42))
        if bar >= 2:
            s.add('drum', t0, kick(0.36))
            s.add('drum', t0 + 2.5 * s.spb, kick(0.26))
            s.add('drum', t0 + 1 * s.spb, snap(0.18, bar + 940))
            s.add('drum', t0 + 3 * s.spb, snap(0.18, bar + 960))
            for h in range(8):
                s.add('hat', t0 + h * 0.5 * s.spb, shaker(0.20 if h % 2 else 0.10, bar * 8 + h + 940))
    return s.render({'piano': 1.0, 'bass': 0.28, 'drum': 0.24, 'hat': 0.72},
                    {'piano': 0.30})


BAI = {
    'nhe_nhang': ('Nhẹ nhàng (mặc định)', 'Piano ấm, trống rất nhẹ. Hợp video chia sẻ, giáo dục, giải thích.', bai_nhe_nhang),
    'tuoi_sang': ('Tươi sáng', 'Ukulele vui tươi. Hợp tin vui, mẹo hay, du lịch, đời sống.', bai_tuoi_sang),
    'tram_lang': ('Trầm lắng', 'Nền dày, chậm. Hợp cảnh báo, phân tích sâu, chuyện thật.', bai_tram_lang),
    'kich_tinh': ('Kịch tính', 'Bass dồn dập, arpeggio thứ căng thẳng. Hợp phim tổng tài, plot twist.', bai_kich_tinh),
    'cong_nghe': ('Công nghệ & Kinh doanh', 'Synth hiện đại, nhịp gọn sạch. Hợp AI, tài chính, khởi nghiệp, review.', bai_cong_nghe),
    'hao_hung': ('Hào hứng & Truyền cảm hứng', 'Hợp âm trưởng rộng mở, năng lượng cao. Hợp bán hàng, giới thiệu sản phẩm.', bai_hao_hung),
    'lofi_chill': ('Lo-fi Chill & Cà phê', 'Rhodes 7th ấm áp, nhịp chậm thư giãn. Hợp Đà Lạt, chữa lành, tâm sự.', bai_lofi_chill),
    'tin_tuc': ('Bản tin & Thời sự 24H', 'Synth xung nhịp đều, sắc nét. Hợp tin nóng, công nghệ, phân tích thị trường.', bai_tin_tuc),
    'co_trang': ('Cổ trang & Á Đông', 'Đàn tranh ngũ cung, pad bay bổng, cồng trầm. Hợp cổ trang, xuyên không.', bai_co_trang),
    'kinh_di_bi_an': ('Bí ẩn & Điều tra', 'Nền thứ u ám, nhịp tim & chuông lạnh. Hợp điều tra, pháp lý, cảnh báo.', bai_kinh_di_bi_an),
    'lang_man': ('Lãng mạn & Cảm xúc', 'Piano rải dịu dàng, pad sâu lắng. Hợp gia đình, du học, tâm lý.', bai_lang_man),
    'the_thao': ('Thể thao & Bứt phá', 'Four-on-the-floor sôi động. Hợp gym, kỷ luật, khởi nghiệp, năng lượng.', bai_the_thao),
    'sang_trong': ('Sang trọng & Lifestyle', 'Jazz điện tử thanh lịch. Hợp bất động sản, penthouse, xe sang, thời trang.', bai_sang_trong),
    'hai_huoc': ('Vui nhộn & Hài hước', 'Staccato tưng tửng bắt tai. Hợp review ẩm thực, bắt trend, đời thường.', bai_hai_huoc),
    'podcast_tam_su': ('Podcast & Tâm sự', 'Rhodes ấm chậm, êm ái hợp kể chuyện, podcast và góc suy ngẫm.', bai_podcast_tam_su),
    'tai_chinh_kinh_te': ('Tài chính & Kinh tế', 'Nhịp xung điềm tĩnh, bass vững hợp phân tích tài chính, thị trường.', bai_tai_chinh_kinh_te),
    'chua_lanh_thien': ('Chữa lành & Thiền định', 'Pad không gian tĩnh lặng không trống, chuông ngũ cung thư giãn.', bai_chua_lanh_thien),
    'ban_hang_chot_don': ('Bán hàng & Chốt đơn', 'Nhịp sôi động bắt tai hợp promo sản phẩm, livestream và flash sale.', bai_ban_hang_chot_don),
    'hanh_dong_ruot_duoi': ('Hành động & Rượt đuổi', 'Bass 16th dồn dập hợp cảnh cao trào, truy đuổi, lật kèo kịch tính.', bai_hanh_dong_ruot_duoi),
    'hoc_tap_tap_trung': ('Học tập & Tập trung', 'Lo-fi đều nhẹ không gắt, hợp bài giảng, kiến thức và hướng dẫn.', bai_hoc_tap_tap_trung),
}


def ffmpeg():
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


def _to_gentle_stereo(y: np.ndarray) -> np.ndarray:
    """Tạo độ rộng stereo tự nhiên mượt mà (Haas micro-delay ~8ms trên dải cao, không mất pha mono)."""
    d = max(1, int(0.008 * SR))
    y_del = np.roll(y, d)
    left = y * 0.92 + y_del * 0.08
    right = y * 0.92 - y_del * 0.08
    # Bảo toàn năng lượng tương đương
    st = np.stack([left, right], axis=1).astype(np.float32)
    pk = float(np.max(np.abs(st))) if st.size else 0.0
    if pk > 0.94:
        st *= 0.94 / pk
    return st


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    ff = ffmpeg()
    for key, (ten, mo_ta, fn) in BAI.items():
        y = fn()
        st = _to_gentle_stereo(y)
        pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
        p = subprocess.Popen(
            [
                ff, '-v', 'error', '-y',
                '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-af', 'alimiter=limit=0.95,loudnorm=I=-18.0:TP=-1.5:LRA=7.0',
                '-ar', str(SR), '-ac', '2',
                '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                os.path.join(OUT, key + '.m4a'),
            ],
            stdin=subprocess.PIPE,
        )
        p.communicate(pcm.tobytes())
        assert p.returncode == 0, f'FFmpeg failed for {key}'
        meta[key] = {'ten': ten, 'mo_ta': mo_ta, 'giay': round(len(y) / SR, 1), 'tu_soan': True}
        print(key, round(len(y) / SR, 1), 's (48kHz stereo -18 LUFS)', flush=True)
    old = {}
    try:
        old = json.load(open(os.path.join(OUT, '_danh_sach.json'), encoding='utf-8'))
    except Exception:
        pass
    old.update(meta)
    json.dump(old, open(os.path.join(OUT, '_danh_sach.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
