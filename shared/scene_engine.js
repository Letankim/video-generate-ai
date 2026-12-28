/* SHARED PARAMETRIC SCENE ENGINE — VideoPaint Pro Architectural Renderer
   Single compositional renderer for all 320+ 100% Vietnamese scenes across 20 life niches.
   Compatible with tong_tai/may.js, ke_chuyen/may_dien.js, and Web Studio live thumbnail preview. */
(function (root) {
  'use strict';

  const BW = 2420;
  const BH = 1351;
  const HOR = 1005; // Floor/ground horizon line — keeps standing area y: 900..1180 clear for characters
  const OL = '#1e1b24';

  const _byId = new Map();
  const _byKey = new Map();
  const _cache = new Map();
  const CACHE_MAX = 24;

  function normKey(k) {
    return String(k || '').replace(/^proc\//, '').trim();
  }

  function normText(s) {
    return String(s || '')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd')
      .replace(/Đ/g, 'D')
      .toLowerCase()
      .trim();
  }

  function ensureIndex() {
    if (_byId.size > 0) return;
    const list = root.VP_SCENE_CATALOG || [];
    for (const sc of list) {
      _byId.set(sc.id, sc);
      _byKey.set('proc/' + sc.id, sc);
      _byKey.set(sc.id, sc);
    }
  }

  function hashStr(s) {
    let h = 2166136261;
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function makeRng(seed) {
    let s = seed >>> 0 || 1;
    return () => {
      s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
      return s / 4294967296;
    };
  }

  function hexToRgb(hex) {
    const h = String(hex || '#94a3b8').replace('#', '');
    const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
    if (!Number.isFinite(n)) return [148, 163, 184];
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function shade(hex, f) {
    const [r, g, b] = hexToRgb(hex);
    const cl = (v) => Math.max(0, Math.min(255, Math.round(v)));
    return `rgb(${cl(r * f)},${cl(g * f)},${cl(b * f)})`;
  }

  function isDarkHex(hex) {
    const [r, g, b] = hexToRgb(hex);
    return r * 0.299 + g * 0.587 + b * 0.114 < 118;
  }

  function lin(g, x0, y0, x1, y1, stops) {
    const q = g.createLinearGradient(x0, y0, x1, y1);
    for (const [p, c] of stops) q.addColorStop(p, c);
    return q;
  }

  function box(g, x, y, w, h, f, lw = 4, r = 0, st = OL) {
    g.beginPath();
    if (r > 0 && g.roundRect) g.roundRect(x, y, w, h, r);
    else g.rect(x, y, w, h);
    if (f) {
      g.fillStyle = f;
      g.fill();
    }
    if (lw > 0) {
      g.lineWidth = lw;
      g.strokeStyle = st;
      g.stroke();
    }
  }

  // ---------- Sky & Exterior Atmosphere ----------
  function drawSky(g, x, y, w, h, time, accent, rnd) {
    g.save();
    g.beginPath();
    g.rect(x, y, w, h);
    g.clip();

    const stops =
      time === 'dem'
        ? [[0, '#070c1e'], [0.55, '#13214a'], [1, '#2a3768']]
        : time === 'mua'
        ? [[0, '#1e293b'], [0.55, '#334155'], [1, '#64748b']]
        : time === 'hoang_hon'
        ? [[0, '#312e81'], [0.4, '#c2410c'], [0.75, '#fb923c'], [1, '#fef08a']]
        : time === 'chieu'
        ? [[0, '#3b82f6'], [0.5, '#93c5fd'], [0.85, '#fed7aa'], [1, '#fef3c7']]
        : [[0, '#3898ec'], [0.55, '#93d5fb'], [1, '#fef9e7']];

    g.fillStyle = lin(g, x, y, x, y + h, stops);
    g.fillRect(x, y, w, h);

    if (time === 'dem') {
      const mx = x + w * (0.72 + rnd() * 0.14);
      const my = y + h * (0.18 + rnd() * 0.1);
      const mg = g.createRadialGradient(mx, my, 12, mx, my, 170);
      mg.addColorStop(0, 'rgba(254,249,195,0.85)');
      mg.addColorStop(0.28, 'rgba(254,243,199,0.28)');
      mg.addColorStop(1, 'rgba(254,243,199,0)');
      g.fillStyle = mg;
      g.fillRect(mx - 180, my - 180, 360, 360);
      g.fillStyle = '#fef9c3';
      g.beginPath();
      g.arc(mx, my, 42, 0, Math.PI * 2);
      g.fill();
      for (let i = 0; i < 65; i++) {
        const sx = x + rnd() * w;
        const sy = y + rnd() * (h * 0.58);
        const sr = 1 + rnd() * 2.5;
        g.fillStyle = `rgba(255,255,255,${(0.35 + rnd() * 0.65).toFixed(2)})`;
        g.beginPath();
        g.arc(sx, sy, sr, 0, Math.PI * 2);
        g.fill();
      }
    } else if (time === 'hoang_hon' || time === 'chieu' || time === 'sang') {
      const sx = x + w * (time === 'hoang_hon' ? 0.5 : 0.78 - rnd() * 0.2);
      const sy = y + h * (time === 'hoang_hon' ? 0.72 : time === 'chieu' ? 0.34 : 0.2);
      const sr = time === 'hoang_hon' ? 92 : 64;
      const sg = g.createRadialGradient(sx, sy, sr * 0.4, sx, sy, sr * 3.8);
      sg.addColorStop(0, time === 'hoang_hon' ? 'rgba(254,240,138,0.85)' : 'rgba(255,251,235,0.72)');
      sg.addColorStop(0.45, time === 'hoang_hon' ? 'rgba(251,146,60,0.32)' : 'rgba(254,249,195,0.16)');
      sg.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = sg;
      g.fillRect(sx - sr * 4, sy - sr * 4, sr * 8, sr * 8);
      g.fillStyle = time === 'hoang_hon' ? '#fef08a' : '#fffbeb';
      g.beginPath();
      g.arc(sx, sy, sr, 0, Math.PI * 2);
      g.fill();
      // Soft clouds
      g.fillStyle = time === 'hoang_hon' ? 'rgba(255,237,213,0.45)' : 'rgba(255,255,255,0.72)';
      for (let i = 0; i < 5; i++) {
        const cx = x + w * (0.08 + i * 0.21 + (rnd() - 0.5) * 0.08);
        const cy = y + h * (0.14 + rnd() * 0.28);
        const cw = 70 + rnd() * 70;
        g.beginPath();
        g.ellipse(cx, cy, cw, 24, 0, 0, Math.PI * 2);
        g.ellipse(cx - cw * 0.45, cy + 8, cw * 0.6, 18, 0, 0, Math.PI * 2);
        g.ellipse(cx + cw * 0.45, cy + 8, cw * 0.55, 16, 0, 0, Math.PI * 2);
        g.fill();
      }
    }

    // Distant hills/skyline silhouettes
    if (time === 'mua') {
      g.strokeStyle = 'rgba(203,213,225,0.34)';
      g.lineWidth = 2.5;
      g.beginPath();
      for (let i = 0; i < 90; i++) {
        const rx = x + rnd() * w;
        const ry = y + rnd() * h;
        g.moveTo(rx, ry);
        g.lineTo(rx - 14, ry + 58);
      }
      g.stroke();
    }
    void accent;
    g.restore();
  }

  function drawSkyline(g, x, y, w, h, time, rnd, dense = true) {
    g.save();
    g.beginPath();
    g.rect(x, y, w, h);
    g.clip();
    const n = dense ? Math.max(8, Math.floor(w / 92)) : Math.max(5, Math.floor(w / 145));
    for (let i = 0; i < n; i++) {
      const bw = 58 + rnd() * 68;
      const bh = h * (0.28 + rnd() * 0.56);
      const bx = x + (i / n) * w + (rnd() - 0.5) * 28;
      const by = y + h - bh;
      const base =
        time === 'dem'
          ? (i % 2 ? '#0f172a' : '#172554')
          : time === 'mua'
          ? '#334155'
          : time === 'hoang_hon'
          ? (i % 2 ? '#4c1d95' : '#7c2d12')
          : (i % 2 ? '#64748b' : '#7b9ab8');
      g.fillStyle = base;
      g.fillRect(bx, by, bw, bh);
      g.strokeStyle = time === 'dem' ? '#1e293b' : 'rgba(255,255,255,0.18)';
      g.lineWidth = 2;
      g.strokeRect(bx, by, bw, bh);
      for (let wy = by + 18; wy < y + h - 18; wy += 28) {
        for (let wx = bx + 10; wx < bx + bw - 14; wx += 20) {
          if (time === 'dem') {
            if (rnd() > 0.52) {
              g.fillStyle = rnd() > 0.3 ? '#fde68a' : '#7dd3fc';
              g.fillRect(wx, wy, 10, 14);
            }
          } else {
            g.fillStyle = 'rgba(235,248,255,0.38)';
            g.fillRect(wx, wy, 10, 14);
          }
        }
      }
    }
    g.restore();
  }

  function drawMountains(g, yBase, time, color) {
    g.save();
    const layers = [
      { h: 250, freq: 0.0022, off: 0.4, c: time === 'dem' ? '#0f2942' : shade(color, 0.78), a: 0.65 },
      { h: 170, freq: 0.0036, off: 2.1, c: time === 'dem' ? '#12263a' : shade(color, 0.62), a: 0.85 },
    ];
    for (const ly of layers) {
      g.globalAlpha = ly.a;
      g.fillStyle = ly.c;
      g.beginPath();
      g.moveTo(0, yBase);
      for (let x = 0; x <= BW; x += 60) {
        const yy = yBase - ly.h * (0.45 + 0.55 * Math.abs(Math.sin(x * ly.freq + ly.off)));
        g.lineTo(x, yy);
      }
      g.lineTo(BW, yBase);
      g.closePath();
      g.fill();
    }
    g.restore();
  }

  // ---------- 10 Perspective Floor / Ground Renderers ----------
  function drawFloor(g, floor, pal, time, rnd) {
    const [p0, p1, p2] = pal;
    const dark = time === 'dem' || time === 'mua';
    const y0 = HOR;
    const fh = BH - y0;

    if (floor === 'wood') {
      const c1 = dark ? '#4b3626' : '#d6b48e';
      const c2 = dark ? '#2a1d14' : '#ab845c';
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, c1], [1, c2]]);
      g.fillRect(0, y0, BW, fh);
      g.strokeStyle = 'rgba(42,24,10,0.22)';
      g.lineWidth = 2.5;
      for (let y = y0 + 28; y < BH; y += 34) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(BW, y); g.stroke();
      }
      for (let i = -9; i <= 9; i++) {
        g.beginPath(); g.moveTo(BW / 2 + i * 165, y0); g.lineTo(BW / 2 + i * 330, BH); g.stroke();
      }
    } else if (floor === 'marble') {
      const c1 = dark ? '#334155' : '#f1f5f9';
      const c2 = dark ? '#1e293b' : '#cbd5e1';
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, c1], [1, c2]]);
      g.fillRect(0, y0, BW, fh);
      g.strokeStyle = dark ? 'rgba(148,163,184,0.18)' : 'rgba(71,85,105,0.16)';
      g.lineWidth = 3;
      for (let i = -8; i <= 8; i++) {
        g.beginPath(); g.moveTo(BW / 2 + i * 180, y0); g.lineTo(BW / 2 + i * 370, BH); g.stroke();
      }
      for (let y = y0 + 70; y < BH; y += 92) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(BW, y); g.stroke();
      }
      // Subtle gloss band
      g.fillStyle = dark ? 'rgba(255,255,255,0.06)' : 'rgba(255,255,255,0.28)';
      g.fillRect(0, y0 + 18, BW, 52);
    } else if (floor === 'tile') {
      const c1 = dark ? '#2d3748' : shade(p1, 0.96);
      const c2 = dark ? '#1a202c' : shade(p1, 0.78);
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, c1], [1, c2]]);
      g.fillRect(0, y0, BW, fh);
      g.strokeStyle = dark ? 'rgba(255,255,255,0.08)' : 'rgba(15,23,42,0.13)';
      g.lineWidth = 3;
      for (let i = -10; i <= 10; i++) {
        g.beginPath(); g.moveTo(BW / 2 + i * 150, y0); g.lineTo(BW / 2 + i * 310, BH); g.stroke();
      }
      for (let y = y0 + 52; y < BH; y += 68) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(BW, y); g.stroke();
      }
    } else if (floor === 'asphalt') {
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, dark ? '#1f2937' : '#4b5563'], [1, dark ? '#0b0f17' : '#2f3640']]);
      g.fillRect(0, y0, BW, fh);
      // Sidewalk curb
      g.fillStyle = dark ? '#374151' : '#cbd5e1';
      g.fillRect(0, y0, BW, 52);
      g.strokeStyle = OL; g.lineWidth = 4;
      g.beginPath(); g.moveTo(0, y0 + 52); g.lineTo(BW, y0 + 52); g.stroke();
      // Dashed yellow lane markings
      g.fillStyle = '#facc15';
      for (let x = 80; x < BW; x += 260) {
        g.fillRect(x, y0 + 185, 130, 14);
      }
      if (time === 'mua') {
        g.fillStyle = 'rgba(147,197,253,0.14)';
        for (let i = 0; i < 6; i++) {
          g.beginPath(); g.ellipse(220 + i * 400, y0 + 160 + (i % 2) * 80, 140, 22, 0, 0, Math.PI * 2); g.fill();
        }
      }
    } else if (floor === 'grass') {
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, dark ? '#14532d' : '#4ade80'], [1, dark ? '#052e16' : '#15803d']]);
      g.fillRect(0, y0, BW, fh);
      // Curved sunlit path
      g.fillStyle = dark ? '#3f3f46' : '#e7d7b8';
      g.beginPath();
      g.moveTo(BW * 0.36, y0);
      g.quadraticCurveTo(BW * 0.44, y0 + 160, BW * 0.24, BH);
      g.lineTo(BW * 0.78, BH);
      g.quadraticCurveTo(BW * 0.62, y0 + 160, BW * 0.64, y0);
      g.closePath();
      g.fill();
      // Grass blades
      g.strokeStyle = dark ? '#166534' : '#16a34a';
      g.lineWidth = 4;
      for (let i = 0; i < 70; i++) {
        const gx = rnd() * BW, gy = y0 + 18 + rnd() * (fh - 30);
        g.beginPath(); g.moveTo(gx, gy); g.lineTo(gx + (rnd() - 0.5) * 14, gy - 18 - rnd() * 14); g.stroke();
      }
    } else if (floor === 'sand') {
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, dark ? '#3b4f6e' : '#38bdf8'], [0.22, dark ? '#1e3a5f' : '#bae6fd'], [0.28, dark ? '#64523a' : '#f3d8a0'], [1, dark ? '#453624' : '#d8b473']]);
      g.fillRect(0, y0, BW, fh);
      // Surf line
      g.strokeStyle = 'rgba(255,255,255,0.75)';
      g.lineWidth = 8;
      g.beginPath();
      for (let x = 0; x <= BW; x += 60) {
        const yy = y0 + 82 + Math.sin(x * 0.015) * 10;
        if (x === 0) g.moveTo(x, yy); else g.lineTo(x, yy);
      }
      g.stroke();
    } else if (floor === 'concrete') {
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, dark ? '#374151' : '#cbd5e1'], [1, dark ? '#1f2937' : '#94a3b8']]);
      g.fillRect(0, y0, BW, fh);
      g.strokeStyle = 'rgba(15,23,42,0.18)';
      g.lineWidth = 3;
      for (let i = -6; i <= 6; i++) {
        g.beginPath(); g.moveTo(BW / 2 + i * 240, y0); g.lineTo(BW / 2 + i * 440, BH); g.stroke();
      }
      // Subtle safety stripe near horizon
      g.fillStyle = shade(p2, 0.9);
      g.fillRect(0, y0 + 14, BW, 10);
    } else if (floor === 'carpet') {
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, dark ? '#27273a' : shade(p2, 0.42)], [1, dark ? '#171724' : shade(p2, 0.28)]]);
      g.fillRect(0, y0, BW, fh);
      g.fillStyle = 'rgba(255,255,255,0.06)';
      for (let i = 0; i < 14; i++) {
        g.fillRect(i * 185, y0, 92, fh);
      }
      // Center runner highlight
      g.fillStyle = 'rgba(255,255,255,0.07)';
      g.beginPath();
      g.moveTo(BW * 0.34, y0); g.lineTo(BW * 0.66, y0);
      g.lineTo(BW * 0.84, BH); g.lineTo(BW * 0.16, BH); g.closePath(); g.fill();
    } else if (floor === 'water') {
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, dark ? '#0b1d36' : '#0ea5e9'], [0.55, dark ? '#102a4e' : '#0284c7'], [1, dark ? '#091529' : '#0369a1']]);
      g.fillRect(0, y0, BW, fh);
      // Light ripples
      for (let i = 0; i < 36; i++) {
        const rx = rnd() * BW, ry = y0 + 20 + rnd() * (fh - 30);
        g.fillStyle = dark ? 'rgba(253,224,71,0.18)' : 'rgba(255,255,255,0.28)';
        g.fillRect(rx, ry, 55 + rnd() * 140, 5);
      }
      // Wooden dock strip where characters stand cleanly
      g.fillStyle = dark ? '#3e2723' : '#a16207';
      g.fillRect(0, y0 + 115, BW, BH - (y0 + 115));
      g.strokeStyle = OL; g.lineWidth = 5;
      g.beginPath(); g.moveTo(0, y0 + 115); g.lineTo(BW, y0 + 115); g.stroke();
      g.strokeStyle = 'rgba(0,0,0,0.28)'; g.lineWidth = 3;
      for (let x = 0; x < BW; x += 86) {
        g.beginPath(); g.moveTo(x, y0 + 115); g.lineTo(x - 36, BH); g.stroke();
      }
    } else {
      // stage
      g.fillStyle = lin(g, 0, y0, 0, BH, [[0, '#1e293b'], [0.4, '#0f172a'], [1, '#020617']]);
      g.fillRect(0, y0, BW, fh);
      const gl = g.createLinearGradient(0, y0, 0, y0 + 80);
      gl.addColorStop(0, p2);
      gl.addColorStop(1, 'rgba(0,0,0,0)');
      g.globalAlpha = 0.25;
      g.fillStyle = gl;
      g.fillRect(0, y0, BW, 80);
      g.globalAlpha = 1;
      g.strokeStyle = 'rgba(255,255,255,0.08)';
      g.lineWidth = 3;
      for (let i = -8; i <= 8; i++) {
        g.beginPath(); g.moveTo(BW / 2 + i * 160, y0); g.lineTo(BW / 2 + i * 320, BH); g.stroke();
      }
    }

    // Horizon grounding shadow line
    g.fillStyle = 'rgba(0,0,0,0.18)';
    g.fillRect(0, y0, BW, 14);
    g.strokeStyle = OL;
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(0, y0);
    g.lineTo(BW, y0);
    g.stroke();
    void p0;
  }

  // ---------- Architectural Shell by Camera Angle ----------
  function drawShell(g, sc, rnd) {
    const [p0, p1, p2] = sc.pal;
    const isExt = sc.angle === 'exterior' || sc.angle === 'balcony';

    if (isExt) {
      drawSky(g, 0, 0, BW, HOR + 20, sc.time, p2, rnd);
      if (sc.arch === 'nature_rural_vn' || sc.props.includes('pine_trees') || sc.props.includes('rice_field')) {
        drawMountains(g, HOR, sc.time, p1);
      } else {
        drawSkyline(g, 0, 120, BW, HOR - 120, sc.time, rnd, sc.arch !== 'nature_rural_vn');
      }
      return;
    }

    // Interior wall base
    g.fillStyle = lin(g, 0, 0, 0, HOR, [[0, p0], [1, p1]]);
    g.fillRect(0, 0, BW, HOR);

    // Subtle ceiling cove
    const dark = isDarkHex(p0);
    g.fillStyle = dark ? 'rgba(0,0,0,0.28)' : 'rgba(255,255,255,0.42)';
    g.fillRect(0, 0, BW, 64);
    g.strokeStyle = dark ? 'rgba(255,255,255,0.12)' : 'rgba(15,23,42,0.1)';
    g.lineWidth = 4;
    g.beginPath(); g.moveTo(0, 64); g.lineTo(BW, 64); g.stroke();

    // Wainscoting / accent paneling for depth
    g.fillStyle = dark ? 'rgba(255,255,255,0.04)' : 'rgba(15,23,42,0.045)';
    g.fillRect(0, HOR - 230, BW, 230);
    g.fillStyle = shade(p2, 0.9);
    g.globalAlpha = 0.22;
    g.fillRect(0, HOR - 234, BW, 8);
    g.globalAlpha = 1;

    // Angle-specific perspective walls so shots from the same niche look genuinely different!
    if (sc.angle === 'corner') {
      const cx = BW * 0.42;
      g.fillStyle = shade(p1, 0.9);
      g.beginPath(); g.moveTo(0, 0); g.lineTo(cx, 64); g.lineTo(cx, HOR); g.lineTo(0, HOR); g.closePath(); g.fill();
      g.strokeStyle = OL; g.lineWidth = 4;
      g.beginPath(); g.moveTo(cx, 0); g.lineTo(cx, HOR); g.stroke();
    } else if (sc.angle === 'left') {
      g.fillStyle = shade(p1, 0.88);
      g.beginPath(); g.moveTo(0, 0); g.lineTo(380, 74); g.lineTo(380, HOR); g.lineTo(0, HOR); g.closePath(); g.fill();
      g.strokeStyle = 'rgba(0,0,0,0.22)'; g.lineWidth = 4;
      g.beginPath(); g.moveTo(380, 0); g.lineTo(380, HOR); g.stroke();
    } else if (sc.angle === 'right') {
      g.fillStyle = shade(p1, 0.88);
      g.beginPath(); g.moveTo(BW, 0); g.lineTo(BW - 380, 74); g.lineTo(BW - 380, HOR); g.lineTo(BW, HOR); g.closePath(); g.fill();
      g.strokeStyle = 'rgba(0,0,0,0.22)'; g.lineWidth = 4;
      g.beginPath(); g.moveTo(BW - 380, 0); g.lineTo(BW - 380, HOR); g.stroke();
    } else if (sc.angle === 'hallway') {
      // Converging perspective walls
      g.fillStyle = shade(p1, 0.84);
      g.beginPath(); g.moveTo(0, 0); g.lineTo(540, 210); g.lineTo(540, HOR - 90); g.lineTo(0, HOR); g.closePath(); g.fill();
      g.beginPath(); g.moveTo(BW, 0); g.lineTo(BW - 540, 210); g.lineTo(BW - 540, HOR - 90); g.lineTo(BW, HOR); g.closePath(); g.fill();
      g.strokeStyle = OL; g.lineWidth = 4;
      g.strokeRect(540, 210, BW - 1080, HOR - 300);
      // Perspective ceiling lines
      g.strokeStyle = 'rgba(0,0,0,0.18)';
      g.beginPath(); g.moveTo(0, 0); g.lineTo(540, 210); g.moveTo(BW, 0); g.lineTo(BW - 540, 210); g.stroke();
    } else if (sc.angle === 'counter') {
      // Horizontal architectural divider accent band
      g.fillStyle = shade(p2, 0.95);
      g.fillRect(0, 68, BW, 22);
      g.fillStyle = dark ? 'rgba(255,255,255,0.05)' : 'rgba(15,23,42,0.06)';
      g.fillRect(0, 560, BW, 12);
    }

    // Subtle vertical panel rhythm
    g.strokeStyle = dark ? 'rgba(255,255,255,0.05)' : 'rgba(15,23,42,0.05)';
    g.lineWidth = 2;
    for (let x = 220; x < BW; x += 260) {
      g.beginPath(); g.moveTo(x, 64); g.lineTo(x, HOR - 230); g.stroke();
    }
  }

  // ---------- Vietnamese Architectural Signage ----------
  function drawSign(g, text, x, y, bgColor, textColor, maxW = 920) {
    if (!text) return;
    g.save();
    let fs = 46;
    g.font = `900 ${fs}px T, "KC Chu", Montserrat, Arial, sans-serif`;
    let tw = g.measureText(text).width;
    if (tw > maxW - 84) {
      fs = Math.max(28, Math.floor((fs * (maxW - 84)) / tw));
      g.font = `900 ${fs}px T, "KC Chu", Montserrat, Arial, sans-serif`;
      tw = g.measureText(text).width;
    }
    const bw = Math.min(maxW, tw + 76);
    const bh = fs + 38;
    // Soft shadow
    g.fillStyle = 'rgba(0,0,0,0.22)';
    g.beginPath();
    if (g.roundRect) g.roundRect(x - bw / 2 + 5, y - bh / 2 + 7, bw, bh, 14);
    else g.rect(x - bw / 2 + 5, y - bh / 2 + 7, bw, bh);
    g.fill();
    // Signboard body
    box(g, x - bw / 2, y - bh / 2, bw, bh, bgColor, 5, 14, '#fef3c7');
    g.fillStyle = textColor;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(text, x, y + 2);
    g.restore();
  }

  // ---------- Modular Vector Props (55+ props) ----------
  function drawPlant(g, x, y, s = 1) {
    g.save(); g.translate(x, y); g.scale(s, s);
    box(g, -34, -68, 68, 68, '#b45309', 4, 10);
    box(g, -40, -78, 80, 16, '#d97706', 4, 6);
    g.lineWidth = 8; g.strokeStyle = '#78350f';
    g.beginPath(); g.moveTo(0, -78); g.lineTo(0, -185); g.stroke();
    [[-32, -160, 38, '#15803d'], [32, -155, 36, '#16a34a'], [0, -210, 44, '#22c55e'], [-18, -192, 28, '#4ade80']].forEach(([cx, cy, r, c]) => {
      g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fillStyle = c; g.fill();
      g.lineWidth = 4; g.strokeStyle = OL; g.stroke();
    });
    g.restore();
  }

  function drawPendant(g, x, y = 165, accent = '#fef3c7') {
    g.save();
    g.strokeStyle = OL; g.lineWidth = 4;
    g.beginPath(); g.moveTo(x, 0); g.lineTo(x, y); g.stroke();
    // Soft light cone
    const cg = lin(g, x, y, x, y + 360, [[0, 'rgba(255,243,199,0.28)'], [1, 'rgba(255,243,199,0)']]);
    g.fillStyle = cg;
    g.beginPath(); g.moveTo(x - 32, y + 18); g.lineTo(x + 32, y + 18); g.lineTo(x + 170, y + 380); g.lineTo(x - 170, y + 380); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(x - 38, y + 20); g.quadraticCurveTo(x, y - 16, x + 38, y + 20); g.closePath();
    g.fillStyle = '#334155'; g.fill(); g.stroke();
    g.fillStyle = accent; g.beginPath(); g.arc(x, y + 22, 11, 0, Math.PI); g.fill();
    g.restore();
  }

  function drawProp(g, name, sc, rnd, slotIdx) {
    const [p0, p1, p2] = sc.pal;
    const dark = sc.time === 'dem' || sc.time === 'mua' || isDarkHex(p0);
    const sideX = slotIdx % 2 === 0 ? 110 : 1850;

    switch (name) {
      case 'city_window': {
        const wx = sc.angle === 'corner' ? 1120 : sc.angle === 'left' ? 560 : sc.angle === 'right' ? 300 : 480;
        const ww = sc.angle === 'wide' ? 1460 : 1080;
        const wy = 230, wh = 560;
        drawSky(g, wx, wy, ww, wh, sc.time, p2, rnd);
        drawSkyline(g, wx, wy, ww, wh, sc.time, rnd, true);
        g.strokeStyle = '#334155'; g.lineWidth = 10;
        g.strokeRect(wx, wy, ww, wh);
        for (let m = wx + ww / 3; m < wx + ww - 40; m += ww / 3) {
          g.beginPath(); g.moveTo(m, wy); g.lineTo(m, wy + wh); g.stroke();
        }
        break;
      }
      case 'exec_desk': {
        const dx = sc.angle === 'left' ? 460 : sc.angle === 'right' ? 1320 : 880;
        box(g, dx, 845, 660, 165, '#5c3a21', 5, 10);
        box(g, dx - 22, 832, 704, 24, '#7c4d2b', 5, 8);
        box(g, dx + 240, 760, 180, 74, '#1e293b', 4, 6);
        box(g, dx + 250, 770, 160, 52, '#38bdf8', 0, 4);
        break;
      }
      case 'open_desks': {
        const xs = sc.angle === 'wide' ? [140, 1660] : [140, 1720];
        xs.forEach((ox) => {
          box(g, ox, 860, 540, 26, '#e2e8f0', 4, 6);
          box(g, ox + 28, 886, 20, 118, '#475569', 3);
          box(g, ox + 492, 886, 20, 118, '#475569', 3);
          for (let i = 0; i < 2; i++) {
            box(g, ox + 80 + i * 220, 770, 145, 86, '#1e293b', 4, 6);
            box(g, ox + 90 + i * 220, 780, 125, 66, i % 2 ? '#60a5fa' : '#34d399', 0, 4);
          }
        });
        break;
      }
      case 'conference_table': {
        box(g, 560, 885, 1300, 125, '#475569', 5, 12);
        box(g, 520, 870, 1380, 26, '#92400e', 5, 10);
        for (let cx = 640; cx <= 1780; cx += 280) {
          box(g, cx - 50, 818, 100, 54, '#334155', 4, 14);
        }
        break;
      }
      case 'glass_partition': {
        g.save();
        g.fillStyle = dark ? 'rgba(56,189,248,0.12)' : 'rgba(186,230,253,0.34)';
        g.fillRect(140, 260, 420, 740);
        g.fillRect(1860, 260, 420, 740);
        g.strokeStyle = '#334155'; g.lineWidth = 8;
        g.strokeRect(140, 260, 420, 740);
        g.strokeRect(1860, 260, 420, 740);
        g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 10;
        g.beginPath(); g.moveTo(180, 310); g.lineTo(290, 950); g.moveTo(1900, 310); g.lineTo(2010, 950); g.stroke();
        g.restore();
        break;
      }
      case 'whiteboard': {
        const bx = sc.angle === 'right' ? 1200 : 180;
        box(g, bx, 310, 560, 350, '#ffffff', 10, 10, '#475569');
        g.strokeStyle = '#2563eb'; g.lineWidth = 6;
        g.beginPath(); g.moveTo(bx + 50, 410); g.lineTo(bx + 320, 410); g.moveTo(bx + 50, 470); g.lineTo(bx + 260, 470); g.stroke();
        g.fillStyle = '#facc15'; g.fillRect(bx + 360, 390, 120, 86);
        g.fillStyle = '#fb7185'; g.fillRect(bx + 360, 498, 120, 86);
        break;
      }
      case 'bookshelf': {
        const xs = sc.angle === 'hallway' ? [120, 1980] : [80, 2000];
        const bk = ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#0f766e'];
        xs.forEach((bx) => {
          box(g, bx, 270, 320, 730, '#6c4228', 6, 8);
          for (let r = 0; r < 4; r++) {
            const sy = 320 + r * 165;
            box(g, bx + 14, sy + 115, 292, 16, '#4a2c16', 3);
            for (let b = 0; b < 6; b++) {
              box(g, bx + 22 + b * 46, sy + 18, 36, 98, bk[(r + b + Math.floor(rnd() * 3)) % bk.length], 2, 3);
            }
          }
        });
        break;
      }
      case 'elevator_doors': {
        const ex = sc.angle === 'hallway' ? 980 : 1820;
        box(g, ex, 340, 420, 665, '#475569', 8, 8);
        box(g, ex + 20, 360, 185, 640, '#cbd5e1', 4);
        box(g, ex + 215, 360, 185, 640, '#cbd5e1', 4);
        box(g, ex + 145, 286, 130, 42, '#0f172a', 3, 6);
        g.fillStyle = '#22c55e'; g.font = 'bold 26px monospace'; g.textAlign = 'center'; g.fillText('▲ 12', ex + 210, 315);
        break;
      }
      case 'reception_desk': {
        box(g, 660, 810, 1100, 195, shade(p2, 0.92), 6, 16);
        box(g, 635, 792, 1150, 28, '#f8fafc', 5, 8);
        break;
      }
      case 'pantry_bar': {
        box(g, 160, 740, 860, 265, '#92400e', 5, 10);
        box(g, 140, 722, 900, 26, '#fef3c7', 4, 8);
        break;
      }
      case 'balcony_rail': {
        g.fillStyle = dark ? 'rgba(56,189,248,0.12)' : 'rgba(255,255,255,0.28)';
        g.fillRect(0, 760, BW, 240);
        g.strokeStyle = '#334155'; g.lineWidth = 14;
        g.beginPath(); g.moveTo(0, 760); g.lineTo(BW, 760); g.stroke();
        g.lineWidth = 6;
        for (let x = 80; x < BW; x += 220) {
          g.beginPath(); g.moveTo(x, 760); g.lineTo(x, 1005); g.stroke();
        }
        break;
      }
      case 'server_racks': {
        [140, 420, 1780, 2040].forEach((rx) => {
          box(g, rx, 290, 210, 715, '#0f172a', 5, 8, '#334155');
          for (let y = 330; y < 960; y += 52) {
            box(g, rx + 18, y, 174, 34, '#1e293b', 2, 4, '#475569');
            g.fillStyle = y % 104 === 0 ? '#22c55e' : '#38bdf8';
            g.fillRect(rx + 28, y + 12, 16, 10);
            g.fillStyle = '#f59e0b';
            g.fillRect(rx + 54, y + 12, 10, 10);
          }
        });
        break;
      }
      case 'stock_screens': {
        box(g, 560, 280, 1300, 430, '#090d16', 10, 14, '#334155');
        // Stock candles
        g.strokeStyle = '#1e293b'; g.lineWidth = 2;
        for (let y = 340; y < 680; y += 64) { g.beginPath(); g.moveTo(590, y); g.lineTo(1830, y); g.stroke(); }
        for (let i = 0; i < 20; i++) {
          const cx = 640 + i * 58;
          const up = Math.sin(i * 0.9 + rnd() * 2) > -0.1;
          const bh = 36 + rnd() * 90;
          const by = 520 - bh * (up ? 1.1 : 0.3) + (rnd() - 0.5) * 60;
          g.fillStyle = up ? '#10b981' : '#ef4444';
          g.fillRect(cx, by, 26, bh);
          g.strokeStyle = g.fillStyle; g.lineWidth = 4;
          g.beginPath(); g.moveTo(cx + 13, by - 22); g.lineTo(cx + 13, by + bh + 22); g.stroke();
        }
        break;
      }
      case 'chart_wall': {
        const hasRightConflict = sc.props.includes('elevator_doors') || sc.props.includes('wardrobe') || sc.props.includes('bookshelf');
        const cx = hasRightConflict ? 120 : 1875;
        const cy = 325;
        box(g, cx, cy, 430, 290, '#ffffff', 6, 12, '#cbd5e1');
        const cols = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444'];
        [105, 165, 130, 210].forEach((h, i) => {
          box(g, cx + 52 + i * 86, cy + 252 - h, 50, h, cols[i], 3, 6);
        });
        break;
      }
      case 'sofa_lounge': {
        box(g, 160, 810, 560, 165, shade(p2, 0.86), 5, 22);
        box(g, 140, 895, 600, 110, shade(p2, 0.72), 5, 16);
        box(g, 1740, 810, 520, 165, shade(p2, 0.86), 5, 22);
        box(g, 1720, 895, 560, 110, shade(p2, 0.72), 5, 16);
        break;
      }
      case 'coffee_machine': {
        box(g, 280, 620, 260, 195, '#cbd5e1', 5, 12);
        box(g, 315, 665, 190, 95, '#1e293b', 4, 8);
        g.fillStyle = '#f59e0b'; g.fillRect(340, 690, 42, 42);
        break;
      }
      case 'cafe_tables': {
        [340, 2060].forEach((tx) => {
          box(g, tx - 140, 860, 280, 22, '#92400e', 4, 8);
          box(g, tx - 18, 882, 36, 120, '#334155', 4);
          box(g, tx - 90, 992, 180, 16, '#1e293b', 4, 6);
        });
        break;
      }
      case 'bakery_case': {
        box(g, 1540, 740, 720, 265, '#f8fafc', 6, 14);
        box(g, 1565, 765, 670, 140, 'rgba(186,230,253,0.45)', 4, 8);
        ['#f59e0b', '#fb7185', '#fde047', '#d97706'].forEach((c, i) => {
          box(g, 1605 + i * 155, 835, 110, 56, c, 3, 18);
        });
        break;
      }
      case 'pho_stall': {
        box(g, 160, 600, 740, 405, '#b45309', 6, 10);
        // Mái hiên sọc đỏ-kem đậm chất quán ăn Việt
        for (let i = 0; i < 8; i++) {
          box(g, 140 + i * 97.5, 535, 97.5, 68, i % 2 ? '#fef3c7' : '#dc2626', 3, 6);
        }
        box(g, 180, 632, 700, 155, 'rgba(255,247,237,0.82)', 4, 8);
        // Steaming broth pot
        box(g, 380, 700, 150, 115, '#94a3b8', 5, 12);
        g.strokeStyle = 'rgba(255,255,255,0.75)'; g.lineWidth = 6;
        for (let i = 0; i < 3; i++) {
          g.beginPath(); g.moveTo(418 + i * 36, 685); g.quadraticCurveTo(432 + i * 36, 640, 412 + i * 36, 595); g.stroke();
        }
        break;
      }
      case 'dining_table': {
        box(g, 1480, 860, 760, 145, '#78350f', 5, 10);
        box(g, 1450, 845, 820, 26, '#fef3c7', 4, 8);
        [1580, 1860, 2120].forEach((px) => {
          g.fillStyle = '#ffffff'; g.beginPath(); g.ellipse(px, 840, 38, 10, 0, 0, Math.PI * 2); g.fill();
        });
        break;
      }
      case 'bar_stools': {
        [320, 540, 1880, 2100].forEach((sx) => {
          box(g, sx - 12, 855, 24, 150, '#334155', 3);
          box(g, sx - 46, 835, 92, 26, shade(p2, 0.9), 4, 10);
        });
        break;
      }
      case 'kitchen_island': {
        box(g, 420, 815, 760, 190, '#e2e8f0', 5, 10);
        box(g, 395, 795, 810, 28, '#334155', 4, 8);
        break;
      }
      case 'kitchen_hood': {
        box(g, 1620, 0, 480, 240, '#64748b', 5);
        g.beginPath(); g.moveTo(1620, 240); g.lineTo(2100, 240); g.lineTo(2220, 390); g.lineTo(1500, 390); g.closePath();
        g.fillStyle = '#94a3b8'; g.fill(); g.lineWidth = 5; g.strokeStyle = OL; g.stroke();
        break;
      }
      case 'lantern_row': {
        const lxs = sc.sign && !sc.props.includes('vn_signboard') ? [220, 560, 1860, 2200] : [260, 640, 1020, 1400, 1780, 2160];
        for (let i = 0; i < lxs.length; i++) {
          const lx = lxs[i];
          g.strokeStyle = OL; g.lineWidth = 4;
          g.beginPath(); g.moveTo(lx, 0); g.lineTo(lx, 175); g.stroke();
          const lg = g.createRadialGradient(lx, 225, 10, lx, 225, 115);
          lg.addColorStop(0, 'rgba(254,240,138,0.55)'); lg.addColorStop(1, 'rgba(249,115,22,0)');
          g.fillStyle = lg; g.fillRect(lx - 120, 105, 240, 240);
          g.fillStyle = i % 2 === 0 ? '#dc2626' : '#f59e0b';
          g.beginPath(); g.ellipse(lx, 225, 42, 54, 0, 0, Math.PI * 2); g.fill();
          g.lineWidth = 4; g.strokeStyle = OL; g.stroke();
        }
        break;
      }
      case 'lantern_string': {
        g.strokeStyle = '#334155'; g.lineWidth = 4;
        g.beginPath(); g.moveTo(0, 170); g.quadraticCurveTo(BW / 2, 310, BW, 170); g.stroke();
        for (let i = 1; i <= 11; i++) {
          const t = i / 12;
          const x = t * BW;
          const y = (1 - t) * (1 - t) * 170 + 2 * (1 - t) * t * 310 + t * t * 170;
          g.fillStyle = '#fde047';
          g.beginPath(); g.arc(x, y + 10, 13, 0, Math.PI * 2); g.fill();
          g.fillStyle = 'rgba(254,240,138,0.28)';
          g.beginPath(); g.arc(x, y + 10, 34, 0, Math.PI * 2); g.fill();
        }
        break;
      }
      case 'street_tables': {
        [280, 2060].forEach((tx) => {
          box(g, tx - 110, 885, 220, 115, '#1d4ed8', 4, 8);
          box(g, tx - 125, 875, 250, 18, '#3b82f6', 4, 6);
          box(g, tx - 180, 930, 56, 70, '#dc2626', 4, 6);
          box(g, tx + 124, 930, 56, 70, '#dc2626', 4, 6);
        });
        break;
      }
      case 'bed_modern': {
        box(g, 140, 580, 620, 280, '#475569', 6, 18);
        box(g, 165, 760, 570, 240, '#f8fafc', 5, 14);
        box(g, 205, 700, 220, 74, '#e2e8f0', 4, 18);
        box(g, 465, 700, 220, 74, '#e2e8f0', 4, 18);
        break;
      }
      case 'bunk_bed': {
        box(g, 120, 360, 480, 640, '#334155', 8, 8);
        box(g, 138, 490, 444, 120, '#3b82f6', 4, 10);
        box(g, 138, 790, 444, 120, '#0ea5e9', 4, 10);
        break;
      }
      case 'tv_console': {
        box(g, 1620, 380, 620, 340, '#0f172a', 8, 10);
        box(g, 1640, 400, 580, 300, '#1e3a8a', 0, 6);
        box(g, 1580, 810, 700, 140, '#78350f', 5, 8);
        break;
      }
      case 'wardrobe': {
        box(g, 1840, 260, 440, 745, '#92400e', 6, 8);
        g.strokeStyle = OL; g.lineWidth = 4;
        g.beginPath(); g.moveTo(2060, 260); g.lineTo(2060, 1005); g.stroke();
        break;
      }
      case 'wedding_arch': {
        g.save();
        g.strokeStyle = '#db2777'; g.lineWidth = 22;
        g.beginPath(); g.arc(BW / 2, 740, 420, Math.PI, 0); g.stroke();
        g.strokeStyle = '#fbcfe8'; g.lineWidth = 10;
        g.beginPath(); g.arc(BW / 2, 740, 420, Math.PI, 0); g.stroke();
        for (let a = Math.PI; a <= Math.PI * 2; a += 0.28) {
          const fx = BW / 2 + Math.cos(a) * 420, fy = 740 + Math.sin(a) * 420;
          g.fillStyle = Math.round(a * 5) % 2 ? '#fff1f2' : '#f43f5e';
          g.beginPath(); g.arc(fx, fy, 26, 0, Math.PI * 2); g.fill();
        }
        g.restore();
        break;
      }
      case 'chandelier': {
        g.save(); g.translate(BW / 2, 120);
        g.fillStyle = 'rgba(254,240,138,0.28)'; g.beginPath(); g.arc(0, 40, 240, 0, Math.PI * 2); g.fill();
        g.strokeStyle = '#d97706'; g.lineWidth = 7;
        g.beginPath(); g.ellipse(0, 0, 210, 38, 0, 0, Math.PI * 2); g.stroke();
        g.beginPath(); g.ellipse(0, 62, 130, 26, 0, 0, Math.PI * 2); g.stroke();
        g.restore();
        break;
      }
      case 'pool_infinity': {
        g.fillStyle = lin(g, 0, 760, 0, 1005, [[0, '#38bdf8'], [1, '#0284c7']]);
        g.fillRect(140, 810, 2140, 195);
        g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.strokeRect(140, 810, 2140, 195);
        break;
      }
      case 'gallery_frames': {
        [[200, 310, '#f59e0b'], [1960, 310, '#3b82f6']].forEach(([fx, fy, c]) => {
          box(g, fx, fy, 260, 310, '#ffffff', 8, 8, '#78350f');
          box(g, fx + 34, fy + 34, 192, 242, shade(c, 0.9), 0, 4);
        });
        break;
      }
      case 'hotel_desk': {
        box(g, 560, 800, 1300, 205, '#451a03', 6, 14);
        box(g, 535, 782, 1350, 28, '#fde68a', 5, 8);
        break;
      }
      case 'vanity_mirror': {
        box(g, 180, 300, 420, 480, '#bae6fd', 10, 18, '#d97706');
        for (let i = 0; i < 6; i++) {
          g.fillStyle = '#fef9c3';
          g.beginPath(); g.arc(220 + i * 68, 300, 12, 0, Math.PI * 2); g.fill();
        }
        box(g, 140, 780, 500, 220, '#fdf2f8', 5, 10);
        break;
      }
      case 'tet_blossom': {
        [[240, 820, '#f43f5e'], [2160, 820, '#facc15']].forEach(([tx, ty, c]) => {
          box(g, tx - 56, ty + 80, 112, 105, '#b91c1c', 5, 12);
          g.strokeStyle = '#5c3a21'; g.lineWidth = 14;
          g.beginPath(); g.moveTo(tx, ty + 80); g.lineTo(tx, ty - 220); g.moveTo(tx, ty - 60); g.lineTo(tx - 110, ty - 190); g.moveTo(tx, ty - 80); g.lineTo(tx + 120, ty - 200); g.stroke();
          for (let i = 0; i < 20; i++) {
            const fx = tx + (rnd() - 0.5) * 260, fy = ty - 120 + (rnd() - 0.5) * 220;
            g.fillStyle = c; g.beginPath(); g.arc(fx, fy, 18 + rnd() * 12, 0, Math.PI * 2); g.fill();
          }
        });
        break;
      }
      case 'altar_decor': {
        box(g, 920, 420, 580, 380, '#78350f', 6, 10);
        box(g, 980, 460, 460, 190, '#b91c1c', 4, 8);
        box(g, 1080, 710, 260, 90, '#fbbf24', 4, 8);
        break;
      }
      case 'kids_shelves': {
        box(g, 1740, 420, 520, 580, '#fef08a', 6, 14);
        ['#f43f5e', '#38bdf8', '#22c55e'].forEach((c, i) => box(g, 1775, 480 + i * 165, 450, 95, c, 4, 10));
        break;
      }
      case 'hospital_bed': {
        box(g, 140, 690, 620, 210, '#f8fafc', 5, 16);
        box(g, 160, 620, 170, 82, '#e0f2fe', 4, 18);
        box(g, 120, 560, 36, 440, '#94a3b8', 5);
        break;
      }
      case 'iv_monitor': {
        box(g, 1920, 420, 280, 210, '#0f172a', 6, 10);
        g.strokeStyle = '#22c55e'; g.lineWidth = 5;
        g.beginPath(); g.moveTo(1940, 520); g.lineTo(2000, 520); g.lineTo(2020, 465); g.lineTo(2040, 575); g.lineTo(2065, 520); g.lineTo(2175, 520); g.stroke();
        box(g, 2048, 630, 24, 370, '#64748b', 4);
        break;
      }
      case 'dental_chair': {
        box(g, 1680, 740, 460, 130, '#0ea5e9', 5, 28);
        box(g, 1920, 560, 110, 220, '#0284c7', 5, 20);
        box(g, 1790, 870, 160, 130, '#cbd5e1', 5, 12);
        break;
      }
      case 'pharmacy_shelf': {
        box(g, 120, 290, 480, 710, '#ffffff', 6, 10, '#16a34a');
        ['#22c55e', '#3b82f6', '#ef4444', '#f59e0b'].forEach((c, r) => {
          for (let i = 0; i < 6; i++) box(g, 150 + i * 72, 340 + r * 165, 52, 92, c, 2, 6);
        });
        break;
      }
      case 'herb_cabinets': {
        box(g, 100, 280, 620, 725, '#78350f', 6, 8);
        for (let r = 0; r < 5; r++) for (let c = 0; c < 4; c++) {
          box(g, 124 + c * 146, 310 + r * 134, 128, 112, '#92400e', 3, 6);
          g.fillStyle = '#fbbf24'; g.beginPath(); g.arc(188 + c * 146, 366 + r * 134, 8, 0, Math.PI * 2); g.fill();
        }
        break;
      }
      case 'spa_bed': {
        box(g, 1560, 760, 660, 180, '#fce7f3', 5, 22);
        box(g, 1590, 710, 160, 60, '#f472b6', 4, 14);
        break;
      }
      case 'salon_mirrors': {
        [200, 1800].forEach((mx) => {
          box(g, mx, 300, 360, 510, '#bae6fd', 10, 20, '#334155');
          box(g, mx - 20, 810, 400, 38, '#1e293b', 4, 8);
        });
        break;
      }
      case 'gavel_bench': {
        box(g, 640, 650, 1140, 355, '#5c3a21', 6, 12);
        box(g, 600, 620, 1220, 38, '#7c4d2b', 6, 10);
        box(g, 1130, 520, 160, 100, '#b91c1c', 5, 10);
        break;
      }
      case 'evidence_board': {
        box(g, 1520, 310, 680, 420, '#d6b48e', 10, 8, '#5c3a21');
        const pts = [[1620, 410], [1870, 385], [2080, 460], [1750, 595], [1990, 620]];
        g.strokeStyle = '#dc2626'; g.lineWidth = 4;
        g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
        pts.forEach(([x, y]) => { box(g, x - 44, y - 48, 88, 96, '#fffbeb', 3, 4); });
        break;
      }
      case 'interrogation_table': {
        box(g, 760, 865, 900, 140, '#334155', 6, 8);
        box(g, 730, 845, 960, 28, '#64748b', 5, 6);
        break;
      }
      case 'bank_counter': {
        box(g, 200, 745, 2020, 260, '#f8fafc', 6, 10, '#1e3a8a');
        box(g, 180, 725, 2060, 28, shade(p2, 0.92), 5, 6);
        break;
      }
      case 'atm_kiosk': {
        [680, 1340].forEach((ax) => {
          box(g, ax, 360, 340, 645, '#1e3a8a', 6, 16);
          box(g, ax + 46, 440, 248, 170, '#38bdf8', 5, 10);
          box(g, ax + 46, 650, 248, 90, '#cbd5e1', 4, 8);
        });
        break;
      }
      case 'gold_counter': {
        box(g, 280, 780, 1860, 225, '#7f1d1d', 6, 10, '#fbbf24');
        box(g, 260, 755, 1900, 36, '#fde68a', 5, 8);
        break;
      }
      case 'model_building': {
        box(g, 1520, 760, 680, 245, '#e2e8f0', 5, 10);
        for (let i = 0; i < 4; i++) {
          const h = 110 + (i % 3) * 65;
          box(g, 1590 + i * 145, 760 - h, 105, h, '#93c5fd', 4, 4);
        }
        break;
      }
      case 'fashion_rack': {
        [140, 1760].forEach((rx) => {
          g.strokeStyle = '#334155'; g.lineWidth = 10;
          g.beginPath(); g.moveTo(rx, 1000); g.lineTo(rx, 460); g.lineTo(rx + 460, 460); g.lineTo(rx + 460, 1000); g.stroke();
          ['#ec4899', '#3b82f6', '#facc15', '#10b981', '#a855f7'].forEach((c, i) => {
            box(g, rx + 40 + i * 82, 485, 62, 230, c, 3, 12);
          });
        });
        break;
      }
      case 'supermarket_aisle': {
        [80, 1840].forEach((ax) => {
          box(g, ax, 280, 500, 720, '#e2e8f0', 6, 8);
          ['#ef4444', '#f59e0b', '#22c55e', '#3b82f6'].forEach((c, r) => {
            for (let b = 0; b < 6; b++) box(g, ax + 24 + b * 76, 330 + r * 160, 58, 95, c, 2, 6);
          });
        });
        break;
      }
      case 'car_showroom': {
        g.beginPath();
        g.moveTo(680, 910); g.lineTo(780, 750); g.lineTo(1080, 690); g.lineTo(1430, 690); g.lineTo(1710, 790); g.lineTo(1820, 910);
        g.closePath(); g.fillStyle = shade(p2, 0.95); g.fill(); g.lineWidth = 7; g.strokeStyle = OL; g.stroke();
        g.fillStyle = '#0f172a';
        g.beginPath(); g.moveTo(980, 775); g.lineTo(1100, 712); g.lineTo(1380, 712); g.lineTo(1540, 775); g.closePath(); g.fill();
        [910, 1590].forEach((wx) => {
          g.beginPath(); g.arc(wx, 920, 82, 0, Math.PI * 2); g.fillStyle = '#18181b'; g.fill(); g.lineWidth = 7; g.strokeStyle = OL; g.stroke();
          g.beginPath(); g.arc(wx, 920, 42, 0, Math.PI * 2); g.fillStyle = '#cbd5e1'; g.fill();
        });
        break;
      }
      case 'moto_showroom': {
        [1680, 2020].forEach((mx) => {
          g.beginPath(); g.arc(mx - 65, 920, 52, 0, Math.PI * 2); g.arc(mx + 65, 920, 52, 0, Math.PI * 2);
          g.fillStyle = '#18181b'; g.fill();
          box(g, mx - 75, 815, 150, 72, shade(p2, 0.95), 4, 18);
        });
        break;
      }
      case 'phone_counter': {
        box(g, 280, 780, 1860, 225, '#f8fafc', 6, 12);
        for (let i = 0; i < 6; i++) {
          box(g, 380 + i * 280, 725, 76, 52, '#0f172a', 3, 6);
        }
        break;
      }
      case 'flower_stand': {
        box(g, 140, 790, 420, 210, '#92400e', 5, 10);
        ['#f43f5e', '#facc15', '#ec4899', '#a855f7', '#fb923c'].forEach((c, i) => {
          g.fillStyle = c; g.beginPath(); g.arc(200 + i * 74, 735 - (i % 2) * 32, 36, 0, Math.PI * 2); g.fill();
        });
        break;
      }
      case 'washer_row': {
        [220, 560, 1620, 1960].forEach((wx) => {
          box(g, wx, 620, 280, 385, '#f8fafc', 6, 12);
          g.beginPath(); g.arc(wx + 140, 815, 95, 0, Math.PI * 2); g.fillStyle = '#38bdf8'; g.fill();
          g.lineWidth = 10; g.strokeStyle = '#64748b'; g.stroke();
        });
        break;
      }
      case 'market_canopy': {
        for (let x = 0; x < BW; x += 220) {
          box(g, x, 310, 220, 110, (x / 220) % 2 ? '#ffffff' : shade(p2, 0.92), 4);
        }
        break;
      }
      case 'camera_rig': {
        box(g, 180, 620, 190, 130, '#0f172a', 5, 10);
        box(g, 110, 645, 76, 80, '#334155', 5, 8);
        g.strokeStyle = '#1e293b'; g.lineWidth = 10;
        g.beginPath(); g.moveTo(275, 750); g.lineTo(185, 1005); g.moveTo(275, 750); g.lineTo(365, 1005); g.stroke();
        break;
      }
      case 'podcast_desk': {
        box(g, 680, 825, 1060, 180, '#292524', 5, 14);
        box(g, 650, 805, 1120, 26, '#92400e', 5, 8);
        [910, 1510].forEach((mx) => {
          g.strokeStyle = '#64748b'; g.lineWidth = 8;
          g.beginPath(); g.moveTo(mx, 805); g.lineTo(mx, 690); g.stroke();
          box(g, mx - 24, 635, 48, 72, '#0f172a', 4, 22);
        });
        break;
      }
      case 'stream_ringlight': {
        g.strokeStyle = '#0f172a'; g.lineWidth = 10;
        g.beginPath(); g.moveTo(2020, 650); g.lineTo(2020, 1005); g.stroke();
        g.strokeStyle = '#ffffff'; g.lineWidth = 22;
        g.beginPath(); g.arc(2020, 520, 125, 0, Math.PI * 2); g.stroke();
        g.strokeStyle = '#f472b6'; g.lineWidth = 6;
        g.beginPath(); g.arc(2020, 520, 142, 0, Math.PI * 2); g.stroke();
        break;
      }
      case 'news_desk': {
        box(g, 520, 810, 1380, 195, '#0c4a6e', 6, 20, '#38bdf8');
        box(g, 500, 795, 1420, 24, '#ef4444', 0, 8);
        break;
      }
      case 'stage_led': {
        box(g, 380, 240, 1660, 560, '#0f172a', 10, 18, shade(p2, 1.05));
        const lg = lin(g, 380, 240, 2040, 800, [[0, shade(p2, 0.7)], [0.5, '#1e3a8a'], [1, shade(p2, 0.5)]]);
        g.globalAlpha = 0.58; g.fillStyle = lg; g.fillRect(400, 260, 1620, 520); g.globalAlpha = 1;
        break;
      }
      case 'esports_desks': {
        box(g, 180, 830, 820, 175, '#1e1b4b', 5, 10, '#22d3ee');
        box(g, 1420, 830, 820, 175, '#1e1b4b', 5, 10, '#ec4899');
        for (let i = 0; i < 3; i++) {
          box(g, 240 + i * 240, 725, 165, 100, '#090d16', 4, 8, '#38bdf8');
          box(g, 1480 + i * 240, 725, 165, 100, '#090d16', 4, 8, '#ec4899');
        }
        break;
      }
      case 'cinema_screen': {
        box(g, 260, 210, 1900, 620, '#020617', 12, 12, '#fbbf24');
        const cg = lin(g, 280, 230, 2140, 810, [[0, '#1e293b'], [0.5, '#3b82f6'], [1, '#0f172a']]);
        g.globalAlpha = 0.45; g.fillStyle = cg; g.fillRect(280, 230, 1860, 580); g.globalAlpha = 1;
        break;
      }
      case 'airplane_seats': {
        [140, 380, 1800, 2040].forEach((sx) => {
          box(g, sx, 640, 205, 340, '#1d4ed8', 5, 24);
          box(g, sx + 22, 660, 161, 88, '#f8fafc', 3, 12);
        });
        break;
      }
      case 'cockpit_panel': {
        box(g, 240, 740, 1940, 265, '#0f172a', 8, 16, '#334155');
        for (let i = 0; i < 7; i++) {
          box(g, 360 + i * 245, 790, 180, 125, '#020617', 4, 8, '#38bdf8');
          g.fillStyle = i % 2 ? '#22c55e' : '#38bdf8';
          g.fillRect(380 + i * 245, 815, 110, 16);
        }
        break;
      }
      case 'metro_seats': {
        box(g, 160, 790, 520, 185, '#0284c7', 5, 16);
        box(g, 1740, 790, 520, 185, '#0284c7', 5, 16);
        break;
      }
      case 'train_platform': {
        box(g, 180, 480, 2060, 380, '#e2e8f0', 6, 22);
        box(g, 180, 620, 2060, 34, shade(p2, 0.95), 0);
        for (let x = 280; x < 2100; x += 280) box(g, x, 510, 210, 96, '#0ea5e9', 4, 10);
        break;
      }
      case 'car_interior': {
        g.fillStyle = '#0f172a';
        g.fillRect(0, 0, 180, BH); g.fillRect(BW - 180, 0, 180, BH);
        g.fillRect(0, 0, BW, 160);
        box(g, 0, 820, BW, 531, '#1e293b', 6);
        break;
      }
      case 'parking_pillars': {
        [180, 1980].forEach((px) => {
          box(g, px, 64, 240, 941, '#475569', 6);
          for (let y = 760; y < 980; y += 52) {
            g.fillStyle = (y / 52) % 2 === 0 ? '#facc15' : '#0f172a';
            g.fillRect(px + 4, y, 232, 26);
          }
        });
        break;
      }
      case 'gas_pump': {
        [240, 1940].forEach((gx) => {
          box(g, gx, 520, 220, 485, '#dc2626', 6, 16);
          box(g, gx + 30, 570, 160, 120, '#0f172a', 4, 8);
          g.fillStyle = '#22c55e'; g.fillRect(gx + 50, 610, 120, 22);
        });
        break;
      }
      case 'vn_shophouses': {
        const cols = ['#fef08a', '#fed7aa', '#bae6fd', '#fce7f3', '#dcfce7'];
        const xs = [0, 440, 1600, 2000];
        xs.forEach((sx, i) => {
          const w = 410, h = 580 + (i % 2) * 140;
          box(g, sx, HOR - h, w, h, dark ? shade(cols[i % cols.length], 0.32) : cols[i % cols.length], 5);
          for (let r = 0; r < 2; r++) for (let c = 0; c < 2; c++) {
            box(g, sx + 55 + c * 175, HOR - h + 90 + r * 170, 120, 110, dark ? '#fde68a' : '#334155', 4, 6);
          }
        });
        break;
      }
      case 'vn_alley': {
        box(g, 0, 120, 580, 885, dark ? '#1f2937' : '#e7e5e4', 5);
        box(g, 1840, 120, 580, 885, dark ? '#1f2937' : '#e7e5e4', 5);
        // Overhead tangled utility lines (subtle Vietnamese alley vibe)
        g.strokeStyle = 'rgba(15,23,42,0.45)'; g.lineWidth = 3;
        for (let i = 0; i < 4; i++) {
          g.beginPath(); g.moveTo(0, 210 + i * 28); g.quadraticCurveTo(BW / 2, 290 + i * 18, BW, 195 + i * 30); g.stroke();
        }
        break;
      }
      case 'bridge_lights': {
        g.strokeStyle = shade(p2, 1.0); g.lineWidth = 10;
        g.beginPath(); g.moveTo(0, 740); g.lineTo(BW, 740); g.stroke();
        [620, 1800].forEach((tx) => {
          g.strokeStyle = '#cbd5e1'; g.lineWidth = 22;
          g.beginPath(); g.moveTo(tx, 740); g.lineTo(tx, 160); g.stroke();
          g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,0.65)';
          for (let d = 1; d <= 5; d++) {
            g.beginPath(); g.moveTo(tx, 180 + d * 40); g.lineTo(tx - d * 95, 740); g.moveTo(tx, 180 + d * 40); g.lineTo(tx + d * 95, 740); g.stroke();
          }
        });
        break;
      }
      case 'rice_field': {
        g.fillStyle = sc.time === 'chieu' ? '#eab308' : '#84cc16';
        for (let i = 0; i < 4; i++) {
          g.beginPath(); g.moveTo(0, HOR - 40 - i * 48); g.quadraticCurveTo(BW / 2, HOR - 120 - i * 48, BW, HOR - 30 - i * 48);
          g.lineTo(BW, HOR); g.lineTo(0, HOR); g.closePath();
          g.fillStyle = shade(sc.time === 'chieu' ? '#eab308' : '#84cc16', 1 - i * 0.08);
          g.fill();
        }
        break;
      }
      case 'pine_trees': {
        [160, 420, 1980, 2240].forEach((px, i) => {
          const h = 340 + (i % 2) * 85;
          box(g, px - 18, HOR - 130, 36, 130, '#5c3a21', 4);
          g.fillStyle = dark ? '#064e3b' : '#15803d';
          for (let t = 0; t < 3; t++) {
            const ty = HOR - 120 - t * (h * 0.25);
            const tw = 145 - t * 28;
            g.beginPath(); g.moveTo(px, ty - 140); g.lineTo(px - tw, ty); g.lineTo(px + tw, ty); g.closePath(); g.fill();
          }
        });
        break;
      }
      case 'lotus_pond': {
        for (let i = 0; i < 10; i++) {
          const lx = 180 + i * 220 + (rnd() - 0.5) * 60;
          const ly = HOR + 25 + rnd() * 55;
          g.fillStyle = '#16a34a'; g.beginPath(); g.ellipse(lx, ly, 48, 16, 0, 0, Math.PI * 2); g.fill();
          if (i % 2 === 0) {
            g.fillStyle = '#f472b6'; g.beginPath(); g.arc(lx, ly - 10, 16, 0, Math.PI * 2); g.fill();
          }
        }
        break;
      }
      case 'palm_beach': {
        [210, 2210].forEach((px, i) => {
          const dir = i === 0 ? 1 : -1;
          g.strokeStyle = '#78350f'; g.lineWidth = 28;
          g.beginPath(); g.moveTo(px, HOR + 20); g.quadraticCurveTo(px + dir * 120, 620, px + dir * 210, 340); g.stroke();
          g.fillStyle = dark ? '#064e3b' : '#16a34a';
          for (let a = -2; a <= 2; a++) {
            g.beginPath(); g.ellipse(px + dir * 210 + Math.cos(a * 0.6) * 110, 340 + Math.sin(a * 0.6) * 70, 120, 24, a * 0.5, 0, Math.PI * 2); g.fill();
          }
        });
        break;
      }
      case 'halong_rocks': {
        [[380, 380, 240], [1080, 310, 210], [1860, 420, 310]].forEach(([rx, rh, rw]) => {
          g.fillStyle = dark ? '#1e293b' : '#475569';
          g.beginPath(); g.moveTo(rx - rw / 2, HOR); g.quadraticCurveTo(rx - rw * 0.35, HOR - rh, rx, HOR - rh - 30);
          g.quadraticCurveTo(rx + rw * 0.35, HOR - rh, rx + rw / 2, HOR); g.closePath(); g.fill();
        });
        break;
      }
      case 'boats_river': {
        [440, 1880].forEach((bx) => {
          g.fillStyle = '#78350f';
          g.beginPath(); g.moveTo(bx - 160, HOR - 10); g.lineTo(bx + 160, HOR - 10); g.lineTo(bx + 110, HOR + 52); g.lineTo(bx - 110, HOR + 52); g.closePath(); g.fill();
        });
        break;
      }
      case 'village_gate': {
        box(g, 420, 340, 140, 665, '#fef3c7', 6);
        box(g, 1860, 340, 140, 665, '#fef3c7', 6);
        g.fillStyle = '#991b1b';
        g.beginPath(); g.moveTo(280, 350); g.lineTo(1210, 175); g.lineTo(2140, 350); g.lineTo(2060, 405); g.lineTo(360, 405); g.closePath(); g.fill();
        g.lineWidth = 6; g.strokeStyle = OL; g.stroke();
        break;
      }
      case 'pagoda_roof': {
        g.fillStyle = '#b91c1c';
        g.beginPath(); g.moveTo(740, 520); g.lineTo(1210, 220); g.lineTo(1680, 520); g.closePath(); g.fill();
        g.lineWidth = 6; g.strokeStyle = '#fbbf24'; g.stroke();
        box(g, 880, 520, 660, 480, '#fef3c7', 6);
        break;
      }
      case 'greenhouse_rows': {
        g.strokeStyle = 'rgba(255,255,255,0.65)'; g.lineWidth = 8;
        g.beginPath(); g.arc(BW / 2, HOR, 980, Math.PI, 0); g.stroke();
        g.fillStyle = '#15803d';
        [200, 1880].forEach((rx) => box(g, rx, 860, 340, 140, '#16a34a', 4, 18));
        break;
      }
      case 'factory_belt': {
        box(g, 140, 825, 2140, 76, '#475569', 5, 10);
        for (let x = 220; x < 2200; x += 260) box(g, x, 750, 110, 78, '#d97706', 4, 6);
        break;
      }
      case 'warehouse_racks': {
        [100, 1880].forEach((rx) => {
          box(g, rx, 260, 440, 745, '#334155', 6);
          for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) {
            box(g, rx + 24 + c * 134, 320 + r * 220, 116, 130, r % 2 ? '#d97706' : '#ca8a04', 4, 6);
          }
        });
        break;
      }
      case 'crane_site': {
        g.strokeStyle = '#f59e0b'; g.lineWidth = 18;
        g.beginPath(); g.moveTo(1960, HOR); g.lineTo(1960, 140); g.lineTo(940, 210); g.stroke();
        box(g, 120, 480, 460, 525, '#94a3b8', 5);
        break;
      }
      case 'car_lift': {
        box(g, 1680, 320, 62, 685, '#dc2626', 5);
        box(g, 2160, 320, 62, 685, '#dc2626', 5);
        box(g, 1660, 620, 580, 42, '#334155', 4);
        break;
      }
      case 'solar_panels': {
        [240, 1720].forEach((sx) => {
          g.fillStyle = '#1e3a8a';
          g.beginPath(); g.moveTo(sx, 880); g.lineTo(sx + 80, 720); g.lineTo(sx + 480, 720); g.lineTo(sx + 400, 880); g.closePath(); g.fill();
          g.lineWidth = 5; g.strokeStyle = '#93c5fd'; g.stroke();
        });
        break;
      }
      case 'gym_rack': {
        [140, 1820].forEach((gx) => {
          box(g, gx, 850, 440, 38, '#1e293b', 4);
          for (let i = 0; i < 4; i++) {
            g.fillStyle = '#ef4444'; g.beginPath(); g.arc(gx + 55 + i * 105, 815, 36, 0, Math.PI * 2); g.fill();
          }
        });
        break;
      }
      case 'yoga_mats': {
        ['#10b981', '#a855f7', '#06b6d4'].forEach((c, i) => box(g, 380 + i * 620, 1020, 380, 32, c, 3, 14));
        break;
      }
      case 'stadium_pitch': {
        g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 8;
        g.beginPath(); g.arc(BW / 2, HOR + 120, 220, 0, Math.PI * 2); g.stroke();
        box(g, 140, 780, 2140, 225, '#166534', 0);
        break;
      }
      case 'court_net': {
        g.strokeStyle = '#ffffff'; g.lineWidth = 10;
        g.beginPath(); g.moveTo(160, 740); g.lineTo(2260, 740); g.stroke();
        g.lineWidth = 3;
        for (let x = 200; x < 2260; x += 65) {
          g.beginPath(); g.moveTo(x, 740); g.lineTo(x, 910); g.stroke();
        }
        break;
      }
      case 'boxing_ring': {
        g.strokeStyle = '#ef4444'; g.lineWidth = 12;
        [680, 780, 880].forEach((y) => { g.beginPath(); g.moveTo(180, y); g.lineTo(2240, y); g.stroke(); });
        box(g, 140, 620, 48, 385, '#1e3a8a', 4);
        box(g, 2232, 620, 48, 385, '#dc2626', 4);
        break;
      }
      case 'potted_plant': {
        drawPlant(g, slotIdx % 2 === 0 ? 480 : 1940, HOR - 4, 1.0);
        break;
      }
      case 'vn_signboard': {
        if (!sc.sign) break;
        const sx = sc.props.includes('pho_stall') ? 510 : sc.props.includes('bakery_case') ? 1900 : sideX + 260;
        drawSign(g, sc.sign, sx, 385, shade(p2, 0.92), '#fef3c7', 560);
        break;
      }
      case 'flag_banner': {
        [360, 2060].forEach((fx) => {
          box(g, fx - 55, 210, 110, 300, '#dc2626', 4, 6);
          g.fillStyle = '#facc15'; g.beginPath(); g.arc(fx, 340, 26, 0, Math.PI * 2); g.fill();
        });
        break;
      }
      case 'wall_clock': {
        g.fillStyle = '#ffffff'; g.beginPath(); g.arc(1980, 260, 56, 0, Math.PI * 2); g.fill();
        g.lineWidth = 6; g.strokeStyle = '#1e293b'; g.stroke();
        g.beginPath(); g.moveTo(1980, 260); g.lineTo(1980, 225); g.moveTo(1980, 260); g.lineTo(2008, 268); g.stroke();
        break;
      }
      case 'pendant_lights': {
        const lxs = sc.sign && !sc.props.includes('vn_signboard') ? [560, 1860] : [720, 1210, 1700];
        lxs.forEach((lx) => drawPendant(g, lx, 145, dark ? '#fde68a' : '#fff7ed'));
        break;
      }
      case 'street_lamp': {
        [130, 2290].forEach((lx) => {
          box(g, lx - 10, 290, 20, 720, '#334155', 4);
          const lg = g.createRadialGradient(lx, 295, 10, lx, 295, 190);
          lg.addColorStop(0, 'rgba(254,240,138,0.52)'); lg.addColorStop(1, 'rgba(254,240,138,0)');
          g.fillStyle = lg; g.fillRect(lx - 190, 105, 380, 380);
          g.fillStyle = '#fef08a'; g.beginPath(); g.arc(lx, 295, 22, 0, Math.PI * 2); g.fill();
        });
        break;
      }
      case 'moon_mist': {
        g.save(); g.fillStyle = 'rgba(226,232,240,0.22)';
        for (let i = 0; i < 6; i++) {
          g.beginPath(); g.ellipse(260 + i * 380, HOR - 120 + (i % 2) * 40, 340, 62, 0, 0, Math.PI * 2); g.fill();
        }
        g.restore();
        break;
      }
      case 'tents_camp': {
        g.fillStyle = '#ea580c';
        g.beginPath(); g.moveTo(220, HOR); g.lineTo(440, 720); g.lineTo(660, HOR); g.closePath(); g.fill();
        g.lineWidth = 5; g.strokeStyle = OL; g.stroke();
        break;
      }
      case 'futuristic_sky': {
        drawSkyline(g, 0, 160, BW, HOR - 160, sc.time, rnd, true);
        break;
      }
      case 'vr_pod': {
        box(g, 1780, 420, 340, 585, '#1e293b', 6, 48, '#38bdf8');
        box(g, 1825, 490, 250, 240, '#0ea5e9', 4, 24);
        break;
      }
      default:
        break;
    }
  }

  function render(key, w = BW, h = BH) {
    ensureIndex();
    const id = normKey(key);
    const sc = _byId.get(id);
    if (!sc) return null;
    const ck = `${id}|${w}|${h}`;
    if (_cache.has(ck)) {
      const hit = _cache.get(ck);
      _cache.delete(ck);
      _cache.set(ck, hit);
      return hit;
    }

    const cv = document.createElement('canvas');
    cv.width = BW;
    cv.height = BH;
    const g = cv.getContext('2d');
    const rnd = makeRng(hashStr(sc.id));

    drawShell(g, sc, rnd);
    drawFloor(g, sc.floor, sc.pal, sc.time, rnd);

    // Draw props in back-to-front order (windows/skies/lamps/screens first, furniture & plants last)
    const backSet = new Set(['city_window', 'futuristic_sky', 'vn_shophouses', 'vn_alley', 'village_gate', 'pagoda_roof', 'halong_rocks', 'rice_field', 'bridge_lights', 'stadium_pitch', 'market_canopy', 'glass_partition', 'stage_led', 'cinema_screen', 'street_lamp', 'stock_screens', 'chart_wall', 'lantern_string']);
    const sorted = [...sc.props].sort((a, b) => (backSet.has(a) ? 0 : 1) - (backSet.has(b) ? 0 : 1));
    sorted.forEach((p, i) => drawProp(g, p, sc, rnd, i));

    // Place crisp Vietnamese top architectural sign safely above character heads
    if (sc.sign && !sc.props.includes('vn_signboard')) {
      const signDark = sc.time === 'dem' || sc.time === 'mua' || isDarkHex(sc.pal[2]);
      drawSign(g, sc.sign, BW / 2, 165, signDark ? sc.pal[2] : shade(sc.pal[2], 0.92), '#fef9c3');
    }

    let out = cv;
    if (w !== BW || h !== BH) {
      out = document.createElement('canvas');
      out.width = w;
      out.height = h;
      const og = out.getContext('2d');
      og.imageSmoothingQuality = 'high';
      og.drawImage(cv, 0, 0, w, h);
    }

    if (_cache.size >= CACHE_MAX) {
      const oldest = _cache.keys().next().value;
      _cache.delete(oldest);
    }
    _cache.set(ck, out);
    return out;
  }

  function has(key) {
    ensureIndex();
    return _byKey.has(key) || _byId.has(normKey(key));
  }

  function get(key) {
    ensureIndex();
    return _byKey.get(key) || _byId.get(normKey(key)) || null;
  }

  function list() {
    ensureIndex();
    return root.VP_SCENE_CATALOG || [];
  }

  function match(text, exclude) {
    ensureIndex();
    const s = normText(text);
    if (!s) return null;
    const ex = new Set(exclude || []);
    let best = null;
    let bestScore = 0;
    for (const sc of list()) {
      if (ex.has(sc.id) || ex.has('proc/' + sc.id)) continue;
      for (const kw of [...(sc.k || []), sc.ten]) {
        const nk = normText(kw);
        if (nk && s.includes(nk) && nk.length > bestScore) {
          bestScore = nk.length;
          best = sc;
        }
      }
    }
    return best;
  }

  function nichePools(prefix = '') {
    ensureIndex();
    const out = {};
    for (const sc of list()) {
      if (!out[sc.niche]) out[sc.niche] = [];
      out[sc.niche].push(prefix + sc.id);
    }
    return out;
  }

  root.VP_SCENES = { has, get, list, render, match, nichePools, BW, BH };
})(typeof window !== 'undefined' ? window : globalThis);
