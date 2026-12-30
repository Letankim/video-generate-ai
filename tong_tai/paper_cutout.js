/* PAPER-CUTOUT 2.5D CHIBI STICKMAN RENDERER (`paper_cutout_25d`)
   Inspired by modern Vietnamese 2.5D storybook stickman comedy:
   - Cute chibi stickman bodies with thick rounded dark limbs & patched colorful tunics
   - Razor-sharp warm-white die-cut paper sticker border (#fffdf6)
   - Real angled sunlit ground cast shadows projected onto the floor
   - Signature gags: rainbow layered "thick-skin" paper stack aura on `vua`/`deu`,
     full blushing red-peach face flush + sweat drops + wind lean on `ngai`/`lo`
   - Warm sunlit 2.5D diorama FX (sky kites, fluttering paper sheets, sparkles/confetti)
   - Center-middle bold outlined comic subtitles & golden tilted impact shouts (ẦM!, BA THƯƠNG CON!) */
(function (root) {
  'use strict';

  const SW = 680;
  const SH = 720;
  const FX = 340;
  const FY = 640;
  const INK = '#1c1613';
  const PAPER_WHITE = '#fffdf6';
  const TAU = Math.PI * 2;

  const _sp = typeof document !== 'undefined' ? document.createElement('canvas') : null;
  const _out = typeof document !== 'undefined' ? document.createElement('canvas') : null;
  const _sh = typeof document !== 'undefined' ? document.createElement('canvas') : null;
  if (_sp) { _sp.width = SW; _sp.height = SH; }
  if (_out) { _out.width = SW; _out.height = SH; }
  if (_sh) { _sh.width = SW; _sh.height = SH; }

  const PALETTE_POOL = [
    '#0d9488', '#ea580c', '#ec4899', '#2563eb', '#16a34a',
    '#f59e0b', '#dc2626', '#7c3aed', '#0284c7', '#db2777',
  ];
  const RAINBOW = ['#ef4444', '#f97316', '#facc15', '#22c55e', '#3b82f6', '#ec4899', '#a855f7'];
  const CONFETTI_COLORS = ['#facc15', '#f43f5e', '#38bdf8', '#4ade80', '#fb923c', '#c084fc', '#fff7ed'];

  function hashStr(s) {
    let h = 2166136261;
    const str = String(s || 'vai');
    for (let i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function hexLum(hex) {
    const h = String(hex || '#64748b').replace('#', '');
    if (h.length < 6) return 128;
    const r = parseInt(h.slice(0, 2), 16) || 0;
    const g = parseInt(h.slice(2, 4), 16) || 0;
    const b = parseInt(h.slice(4, 6), 16) || 0;
    return r * 0.299 + g * 0.587 + b * 0.114;
  }

  function brightenColor(raw, h) {
    if (!raw || raw[0] !== '#' || hexLum(raw) < 62) {
      return PALETTE_POOL[h % PALETTE_POOL.length];
    }
    return raw;
  }

  function elip(g, x, y, rx, ry, fill, lw, stroke, rot) {
    g.beginPath();
    g.ellipse(x, y, Math.max(0.5, rx), Math.max(0.5, ry), rot || 0, 0, TAU);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (lw) { g.lineWidth = lw; g.strokeStyle = stroke || INK; g.stroke(); }
  }

  function drawKitePatch(g, cx, cy, sz) {
    g.save();
    g.translate(cx, cy);
    g.beginPath();
    g.moveTo(0, -sz * 1.15);
    g.lineTo(sz * 0.85, 0);
    g.lineTo(0, sz * 1.25);
    g.lineTo(-sz * 0.85, 0);
    g.closePath();
    g.fillStyle = '#fffbeb';
    g.fill();
    g.lineWidth = 3.5;
    g.strokeStyle = INK;
    g.stroke();
    // 2 bright quadrants
    g.beginPath(); g.moveTo(0, -sz * 1.15); g.lineTo(sz * 0.85, 0); g.lineTo(0, 0); g.closePath();
    g.fillStyle = '#ef4444'; g.fill();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(-sz * 0.85, 0); g.lineTo(0, sz * 1.25); g.closePath();
    g.fillStyle = '#facc15'; g.fill();
    g.beginPath(); g.moveTo(0, -sz * 1.15); g.lineTo(0, sz * 1.25); g.moveTo(-sz * 0.85, 0); g.lineTo(sz * 0.85, 0);
    g.strokeStyle = INK; g.lineWidth = 2.8; g.stroke();
    // tiny tail
    g.beginPath(); g.moveTo(0, sz * 1.25); g.quadraticCurveTo(sz * 0.4, sz * 1.65, -sz * 0.2, sz * 2.0);
    g.strokeStyle = '#ef4444'; g.lineWidth = 3; g.stroke();
    g.restore();
  }

  function drawStarPatch(g, cx, cy, r) {
    g.save();
    g.translate(cx, cy);
    g.beginPath();
    for (let i = 0; i < 10; i++) {
      const a = -Math.PI / 2 + i * (Math.PI / 5);
      const rr = i % 2 === 0 ? r : r * 0.45;
      if (i === 0) g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr);
      else g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    }
    g.closePath();
    g.fillStyle = '#fef08a'; g.fill();
    g.lineWidth = 3.2; g.strokeStyle = INK; g.stroke();
    g.restore();
  }

  function drawChibiLimb(g, x0, y0, a, b, side, l1, l2, w, handR) {
    const x1 = x0 + Math.sin(a) * l1 * side;
    const y1 = y0 + Math.cos(a) * l1;
    const x2 = x1 + Math.sin(a + b) * l2 * side;
    const y2 = y1 + Math.cos(a + b) * l2;
    g.lineCap = 'round';
    g.lineJoin = 'round';
    g.lineWidth = w;
    g.strokeStyle = INK;
    g.beginPath();
    g.moveTo(x0, y0);
    g.lineTo(x1, y1);
    g.lineTo(x2, y2);
    g.stroke();
    // tiny white highlight dot on stick hand/foot for tactile charm
    if (handR) {
      elip(g, x2, y2, handR, handR * 0.85, '#fffaf3', 5.5, INK);
    }
    return [x2, y2, a + b];
  }

  function drawRainbowStack(g, rx, ry, dir, depth) {
    // Iconic comedic "mặt dày / tự tin" layered rainbow paper stack extruded behind head!
    const steps = depth || 12;
    const dx = (dir || -1) * 9.5;
    const dy = -1.6;
    for (let i = steps; i >= 1; i--) {
      const col = i === steps ? PAPER_WHITE : RAINBOW[i % RAINBOW.length];
      g.beginPath();
      g.ellipse(dx * i, dy * i, rx + (i === steps ? 4 : 0), ry + (i === steps ? 4 : 0), 0, 0, TAU);
      g.fillStyle = col;
      g.fill();
      if (i === steps || i % 3 === 0) {
        g.lineWidth = 4;
        g.strokeStyle = INK;
        g.stroke();
      }
    }
  }

  function drawHairBack(g, style, hairCol, c) {
    c = c || {};
    if (c.voan) {
      g.beginPath(); g.moveTo(-76, -50); g.bezierCurveTo(-112, 30, -110, 120, -82, 146); g.lineTo(82, 146); g.bezierCurveTo(110, 120, 112, 30, 76, -50); g.closePath();
      g.fillStyle = 'rgba(255,255,255,0.82)'; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    }
    if (style === 'dai' || style === 'co_nu' || style === 'non') {
      g.beginPath(); g.moveTo(-78, -22); g.bezierCurveTo(-96, 48, -80, 98, -48, 108); g.lineTo(48, 108); g.bezierCurveTo(80, 98, 96, 48, 78, -22); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
    } else if (style === 'xoan' || style === 'xoan_ngan') {
      if (style === 'xoan_ngan') {
        // Wavy side puffs flaring outward behind lower cheeks so short curly hair reads unmistakably
        [-1, 1].forEach(s => {
          g.beginPath();
          g.moveTo(s * 68, -28);
          g.bezierCurveTo(s * 124, -18, s * 114, 18, s * 122, 42);
          g.bezierCurveTo(s * 124, 70, s * 96, 78, s * 76, 62);
          g.quadraticCurveTo(s * 60, 26, s * 68, -28);
          g.closePath();
          g.fillStyle = hairCol; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
        });
      } else {
        const bot = 114;
        g.beginPath(); g.moveTo(-76, -24); g.bezierCurveTo(-116, 4, -98, 40, -108, bot * 0.65); g.bezierCurveTo(-102, bot + 14, -68, bot + 10, -54, bot - 2);
        g.lineTo(54, bot - 2); g.bezierCurveTo(68, bot + 10, 102, bot + 14, 108, bot * 0.65); g.bezierCurveTo(98, 40, 116, 4, 76, -24); g.closePath();
        g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
      }
    } else if (style === 'layer') {
      g.beginPath(); g.moveTo(-80, -24); g.bezierCurveTo(-104, 38, -96, 86, -74, 116); g.lineTo(-42, 98); g.lineTo(0, 114); g.lineTo(42, 98); g.lineTo(74, 116); g.bezierCurveTo(96, 86, 104, 38, 80, -24); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
    } else if (style === 'bob' || style === 'phuong') {
      g.beginPath(); g.moveTo(-80, -22); g.bezierCurveTo(-96, 26, -90, 56, -68, 66); g.lineTo(68, 66); g.bezierCurveTo(90, 56, 96, 26, 80, -22); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
    } else if (style === 'duoi') {
      g.beginPath(); g.moveTo(-58, -56); g.bezierCurveTo(-124, -76, -138, -8, -118, 42); g.bezierCurveTo(-106, 12, -88, -6, -68, -20); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      elip(g, -68, -42, 12, 12, '#f43f5e', 4, INK);
    } else if (style === 'haibim') {
      [-1, 1].forEach(s => {
        g.beginPath(); g.moveTo(s * 68, -16); g.bezierCurveTo(s * 116, 4, s * 112, 54, s * 96, 84); g.bezierCurveTo(s * 80, 70, s * 74, 36, s * 64, 10); g.closePath();
        g.fillStyle = hairCol; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke();
        elip(g, s * 86, -2, 11, 11, '#ec4899', 3.5, INK);
      });
    } else if (style === 'haibui') {
      [-1, 1].forEach(s => elip(g, s * 56, -80, 26, 26, hairCol, 7, INK));
    } else if (style === 'tet_sam') {
      g.beginPath(); g.moveTo(-72, -10); g.bezierCurveTo(-96, 36, -92, 86, -70, 124); g.lineTo(-48, 124); g.bezierCurveTo(-66, 84, -70, 36, -58, -6); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke();
      for (let y = 26; y <= 106; y += 22) elip(g, -68, y, 16, 12, hairCol, 4.5, INK);
      elip(g, -64, 120, 9, 9, '#f43f5e', 3, INK);
    } else if (style === 'bui' || style === 'bui_cao') {
      elip(g, 0, style === 'bui_cao' ? -96 : -82, 34, 28, hairCol, 7.5, INK);
      elip(g, 28, style === 'bui_cao' ? -90 : -78, 12, 12, c.vien || '#f472b6', 3.5, INK);
      elip(g, 28, style === 'bui_cao' ? -90 : -78, 5, 5, '#fde047', 0);
    } else if (style === 'trum') {
      g.beginPath(); g.moveTo(-98, 58); g.bezierCurveTo(-120, -68, -56, -110, 0, -114); g.bezierCurveTo(56, -110, 120, -68, 98, 58); g.closePath();
      g.fillStyle = '#26262f'; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
    }
  }

  function drawHairFront(g, style, hairCol, isKid, c) {
    c = c || {};
    const _drawBangShell = (curveTop) => {
      g.beginPath();
      g.moveTo(-84, -20);
      g.bezierCurveTo(-92, curveTop || -94, 92, (curveTop || -94) - 2, 84, -18);
      g.quadraticCurveTo(46, -48, 12, -32);
      g.quadraticCurveTo(-18, -50, -84, -20);
      g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.38)'; g.lineWidth = 4.5; g.lineCap = 'round';
      g.beginPath(); g.moveTo(-48, -48); g.quadraticCurveTo(-8, -66, 36, -52); g.stroke();
    };
    if (style === 'troc') {
      g.strokeStyle = 'rgba(255,255,255,0.65)'; g.lineWidth = 6;
      g.beginPath(); g.arc(0, -14, 58, -2.2, -1.6); g.stroke();
    } else if (style === 'hoi') {
      elip(g, -68, -20, 22, 34, '#cbd5e1', 6.5, INK, -0.2);
      elip(g, 68, -20, 22, 34, '#cbd5e1', 6.5, INK, 0.2);
    } else if (style === 'non') {
      g.beginPath(); g.moveTo(-130, -34); g.lineTo(0, -126); g.lineTo(130, -34); g.quadraticCurveTo(0, -60, -130, -34); g.closePath();
      g.fillStyle = '#fde68a'; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
      g.strokeStyle = '#b45309'; g.lineWidth = 3.5;
      g.beginPath(); g.moveTo(-78, -66); g.quadraticCurveTo(0, -82, 78, -66); g.moveTo(-40, -94); g.quadraticCurveTo(0, -104, 40, -94); g.stroke();
    } else if (style === 'khan_dong' || style === 'vua' || style === 'mu_quan' || style === 'mu_tru') {
      const km = c.ao && c.ao !== '#ffffff' ? c.ao : '#1e3a8a';
      const v = c.vien || '#facc15';
      g.beginPath(); g.moveTo(-88, -42); g.quadraticCurveTo(0, -124, 88, -42); g.lineTo(80, -28); g.quadraticCurveTo(0, -48, -80, -28); g.closePath();
      g.fillStyle = km; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      g.strokeStyle = v; g.lineWidth = 5; g.beginPath(); g.moveTo(-78, -42); g.quadraticCurveTo(0, -84, 78, -42); g.stroke();
      elip(g, 0, -62, 9, 9, v, 3, INK);
    } else if (style === 'mu_luoi_trai') {
      const hm = c.mu_mau || brightenColor(c.ao, 1);
      _drawBangShell(-84);
      g.beginPath(); g.moveTo(-82, -46); g.quadraticCurveTo(-84, -108, 0, -110); g.quadraticCurveTo(84, -108, 82, -46); g.closePath();
      g.fillStyle = hm; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      g.beginPath(); g.moveTo(-74, -48); g.quadraticCurveTo(22, -68, 114, -36); g.quadraticCurveTo(64, -22, -74, -38); g.closePath();
      g.fillStyle = hm; g.fill(); g.lineWidth = 6.5; g.strokeStyle = INK; g.stroke();
      elip(g, 0, -108, 7, 5, '#fff', 2.5, INK);
    } else if (style === 'mu_len') {
      const hm = c.mu_mau || '#e11d48';
      _drawBangShell(-82);
      g.beginPath(); g.moveTo(-82, -44); g.quadraticCurveTo(-84, -118, 0, -118); g.quadraticCurveTo(84, -118, 82, -44); g.closePath();
      g.fillStyle = hm; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      elip(g, 0, -124, 18, 18, '#fef3c7', 5, INK);
      g.beginPath(); g.moveTo(-86, -42); g.quadraticCurveTo(0, -60, 86, -42); g.lineTo(82, -24); g.quadraticCurveTo(0, -42, -82, -24); g.closePath();
      g.fillStyle = '#fef3c7'; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
    } else if (style === 'mu_noi') {
      const hm = c.mu_mau || '#7c2d12';
      _drawBangShell(-88);
      g.beginPath(); g.moveTo(-90, -58); g.bezierCurveTo(-98, -102, -24, -120, 32, -108); g.bezierCurveTo(96, -96, 108, -62, 76, -42); g.quadraticCurveTo(0, -66, -90, -58); g.closePath();
      g.fillStyle = hm; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      elip(g, 14, -106, 6, 9, hm, 3.5, INK);
    } else if (style === 'mu' || style === 'mu_pc') {
      const hm = style === 'mu_pc' ? '#172554' : '#26365a';
      _drawBangShell(-82);
      g.beginPath(); g.moveTo(-86, -46); g.quadraticCurveTo(0, -118, 86, -46); g.lineTo(78, -38); g.quadraticCurveTo(0, -52, -78, -38); g.closePath();
      g.fillStyle = hm; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      g.beginPath(); g.moveTo(-76, -46); g.quadraticCurveTo(22, -66, 104, -36); g.quadraticCurveTo(56, -24, -76, -34); g.closePath();
      g.fillStyle = '#0f172a'; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
      elip(g, 0, -78, 10, 10, '#facc15', 3, INK);
    } else if (style === 'mu_bep') {
      _drawBangShell(-78);
      g.beginPath(); g.moveTo(-74, -68); g.bezierCurveTo(-110, -86, -98, -138, -54, -134); g.bezierCurveTo(-36, -162, 36, -162, 54, -134); g.bezierCurveTo(98, -138, 110, -86, 74, -68); g.closePath();
      g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
      g.fillStyle = '#f8fafc'; g.fillRect(-72, -76, 144, 34); g.lineWidth = 6.5; g.strokeStyle = INK; g.strokeRect(-72, -76, 144, 34);
    } else if (style === 'side_part') {
      g.beginPath(); g.moveTo(-84, -18); g.bezierCurveTo(-96, -98, 96, -100, 84, -16); g.quadraticCurveTo(42, -52, 8, -34); g.quadraticCurveTo(-24, -56, -84, -18); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 4.5;
      g.beginPath(); g.moveTo(-30, -90); g.quadraticCurveTo(-18, -62, -12, -38); g.stroke();
    } else if (style === 'nguoc' || style === 'cua' || style === 'vuot') {
      _drawBangShell(style === 'cua' ? -84 : -100);
    } else if (style === 'trum') {
      g.beginPath(); g.moveTo(-90, 32); g.bezierCurveTo(-104, -64, -52, -102, 0, -104); g.bezierCurveTo(52, -102, 104, -64, 90, 32); g.bezierCurveTo(78, -26, 56, -48, 0, -52); g.bezierCurveTo(-56, -48, -78, -26, -90, 32); g.closePath();
      g.fillStyle = '#26262f'; g.fill(); g.lineWidth = 7.5; g.strokeStyle = INK; g.stroke();
    } else if ((isKid && !c.nu) || style === 'roi') {
      g.beginPath();
      g.moveTo(-84, -18); g.lineTo(-96, -54); g.lineTo(-56, -62); g.lineTo(-42, -102); g.lineTo(-6, -74);
      g.lineTo(30, -104); g.lineTo(54, -62); g.lineTo(96, -52); g.lineTo(84, -18);
      g.quadraticCurveTo(42, -46, 0, -34); g.quadraticCurveTo(-40, -46, -84, -18); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
      g.strokeStyle = 'rgba(255,255,255,0.45)'; g.lineWidth = 5;
      g.beginPath(); g.moveTo(-36, -62); g.quadraticCurveTo(-8, -74, 22, -62); g.stroke();
    } else {
      _drawBangShell(-94);
      g.beginPath(); g.moveTo(-6, -72); g.quadraticCurveTo(10, -106, -12, -102); g.quadraticCurveTo(22, -94, 10, -70); g.closePath();
      g.fillStyle = hairCol; g.fill(); g.lineWidth = 6.5; g.strokeStyle = INK; g.stroke();
    }
    if (c.bang_dau) {
      g.beginPath(); g.moveTo(-82, -42); g.quadraticCurveTo(0, -60, 82, -42); g.lineTo(80, -28); g.quadraticCurveTo(0, -46, -80, -28); g.closePath();
      g.fillStyle = c.bang_dau; g.fill(); g.lineWidth = 4.5; g.strokeStyle = INK; g.stroke();
    }
    if (c.muyta) {
      g.beginPath(); g.moveTo(-42, -68); g.lineTo(-34, -106); g.quadraticCurveTo(0, -114, 34, -106); g.lineTo(42, -68); g.closePath();
      g.fillStyle = '#fff'; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
      g.fillStyle = '#d3222f'; g.fillRect(-4, -98, 8, 22); g.fillRect(-11, -91, 22, 8);
    }
    if (c.voan) {
      g.beginPath(); g.moveTo(-46, -74); g.lineTo(-30, -102); g.lineTo(0, -114); g.lineTo(30, -102); g.lineTo(46, -74); g.closePath();
      g.fillStyle = '#fde047'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
    }
    if (c.bong_hoa) {
      const fc = typeof c.bong_hoa === 'string' ? c.bong_hoa : '#f472b6';
      g.save(); g.translate(-56, -60);
      for (let i = 0; i < 5; i++) { const a = i * TAU / 5; elip(g, Math.cos(a) * 10, Math.sin(a) * 10, 8, 8, fc, 2.5, INK); }
      elip(g, 0, 0, 6, 6, '#fde047', 2, INK);
      g.restore();
    }
    if (c.tainghe) {
      const led = typeof c.tainghe === 'string' ? c.tainghe : '#22d3ee';
      g.beginPath(); g.arc(0, -6, 90, Math.PI * 1.05, Math.PI * 1.95);
      g.strokeStyle = '#1e293b'; g.lineWidth = 14; g.lineCap = 'round'; g.stroke();
      [-88, 88].forEach(x => { elip(g, x, 6, 15, 28, '#1e293b', 5, INK); elip(g, x + (x < 0 ? -3 : 3), 6, 7, 17, led, 0); });
    }
  }

  function drawChibiFace(g, e, m, c, t, hasBandaid) {
    const blink = (t % 3.2) < 0.11 && !['soc', 'cuoi', 'ngai', 'gian'].includes(e);
    const lx = -30;
    const rx = 30;
    const ey = -4;

    // Rosy cheeks always cute; intensified flush when blushing (`ngai` / `lo`)
    if (e === 'ngai' || e === 'lo') {
      const blushG = g.createRadialGradient(0, 6, 10, 0, 2, 82);
      blushG.addColorStop(0, 'rgba(239,68,68,0.52)');
      blushG.addColorStop(0.6, 'rgba(248,113,113,0.38)');
      blushG.addColorStop(1, 'rgba(254,202,202,0.0)');
      elip(g, 0, 2, 78, 68, blushG, 0);
      elip(g, -46, 22, 18, 11, 'rgba(220,38,38,0.55)', 0);
      elip(g, 46, 22, 18, 11, 'rgba(220,38,38,0.55)', 0);
    } else {
      elip(g, -46, 22, 15, 9, 'rgba(251,113,133,0.58)', 0);
      elip(g, 46, 22, 15, 9, 'rgba(251,113,133,0.58)', 0);
    }

    // Optional cute freckles + band-aid on cheek
    if (hasBandaid) {
      g.save();
      g.translate(-44, 34);
      g.rotate(-0.18);
      g.beginPath();
      if (g.roundRect) g.roundRect(-18, -8, 36, 16, 7); else g.rect(-18, -8, 36, 16);
      g.fillStyle = '#fde68a'; g.fill();
      g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
      elip(g, -7, 0, 2.2, 2.2, '#b45309', 0);
      elip(g, 7, 0, 2.2, 2.2, '#b45309', 0);
      g.restore();
    }

    g.lineCap = 'round';
    g.lineJoin = 'round';
    if (e === 'cuoi' || e === 'am_ap') {
      // Bright ^ ^ curved smiling eyes
      g.strokeStyle = INK; g.lineWidth = 8.5;
      for (const ex of [lx, rx]) {
        g.beginPath();
        g.arc(ex, ey + 6, 15, Math.PI * 1.12, Math.PI * 1.88);
        g.stroke();
      }
      // Cute cheerful open smile
      const mh = 12 + m * 18;
      g.beginPath();
      g.ellipse(0, 28, 22, mh, 0, 0, Math.PI);
      g.closePath();
      g.fillStyle = '#7f1d1d'; g.fill();
      g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
      elip(g, 0, 28 + mh * 0.65, 11, mh * 0.35, '#fb7185', 0);
    } else if (e === 'ngai' || e === 'lo') {
      // Embarrassed `> <` or narrow tight eyes + wavy 〰 mouth + sweat drop
      g.strokeStyle = INK; g.lineWidth = 8;
      g.beginPath();
      g.moveTo(lx - 13, ey - 8); g.lineTo(lx + 4, ey); g.lineTo(lx - 13, ey + 8);
      g.moveTo(rx + 13, ey - 8); g.lineTo(rx - 4, ey); g.lineTo(rx + 13, ey + 8);
      g.stroke();
      // wiggly mouth
      g.beginPath();
      g.moveTo(-22, 34);
      g.quadraticCurveTo(-11, 24, 0, 34);
      g.quadraticCurveTo(11, 44, 22, 34);
      g.strokeStyle = INK; g.lineWidth = 7; g.stroke();
      // Floating blue sweat drop
      g.beginPath();
      g.moveTo(68, -26);
      g.bezierCurveTo(56, -6, 56, 10, 68, 10);
      g.bezierCurveTo(80, 10, 80, -6, 68, -26);
      g.fillStyle = '#7dd3fc'; g.fill();
      g.lineWidth = 4.5; g.strokeStyle = INK; g.stroke();
    } else if (e === 'khoc' || e === 'buon') {
      // Huge glossy tearful chibi eyes
      for (const ex of [lx, rx]) {
        elip(g, ex, ey, 16, 18, INK, 0);
        elip(g, ex - 5, ey - 6, 6, 6.5, '#fff', 0);
        elip(g, ex + 5, ey + 5, 3.2, 3.2, '#fff', 0);
        // shiny tear
        if (e === 'khoc') {
          elip(g, ex + (ex < 0 ? -12 : 12), ey + 20 + Math.sin(t * 9) * 3, 6.5, 9, '#7dd3fc', 3, INK);
        }
      }
      g.strokeStyle = INK; g.lineWidth = 7;
      g.beginPath();
      g.moveTo(-18, 38); g.quadraticCurveTo(0, 22, 18, 38);
      g.stroke();
    } else if (e === 'soc' || e === 'so_hai') {
      for (const ex of [lx, rx]) {
        elip(g, ex, ey, 19, 21, '#fff', 6.5, INK);
        elip(g, ex, ey, 6, 6, INK, 0);
      }
      elip(g, 0, 32, 20, 22 + m * 10, '#7f1d1d', 6.5, INK);
      elip(g, 0, 44, 12, 8, '#fb7185', 0);
      // double sweat drop
      g.beginPath();
      g.moveTo(72, -32); g.bezierCurveTo(60, -14, 60, 0, 72, 0); g.bezierCurveTo(84, 0, 84, -14, 72, -32);
      g.fillStyle = '#7dd3fc'; g.fill(); g.lineWidth = 4.5; g.strokeStyle = INK; g.stroke();
    } else if (e === 'gian' || e === 'am_anh' || e === 'quyet_tam') {
      for (const ex of [lx, rx]) {
        elip(g, ex, ey + 2, 11, 12, INK, 0);
        elip(g, ex - 3, ey - 2, 4, 4, '#fff', 0);
      }
      // sharp slanted eyebrows
      g.strokeStyle = INK; g.lineWidth = 9;
      g.beginPath();
      g.moveTo(lx - 18, ey - 22); g.lineTo(lx + 14, ey - 10);
      g.moveTo(rx + 18, ey - 22); g.lineTo(rx - 14, ey - 10);
      g.stroke();
      if (m > 0.14) {
        elip(g, 0, 32, 22, 10 + m * 22, '#7f1d1d', 6.5, INK);
      } else {
        g.beginPath(); g.moveTo(-20, 36); g.quadraticCurveTo(0, 24, 20, 36); g.stroke();
      }
      if (e === 'gian') {
        // comic anger mark
        g.save(); g.translate(64, -52);
        g.strokeStyle = '#dc2626'; g.lineWidth = 6.5;
        g.beginPath();
        g.moveTo(-12, -4); g.lineTo(-4, -4); g.lineTo(-4, -12);
        g.moveTo(12, -4); g.lineTo(4, -4); g.lineTo(4, -12);
        g.moveTo(-12, 4); g.lineTo(-4, 4); g.lineTo(-4, 12);
        g.moveTo(12, 4); g.lineTo(4, 4); g.lineTo(4, 12);
        g.stroke();
        g.restore();
      }
    } else if (e === 'vua' || e === 'deu' || e === 'khinh') {
      // Confident half-lidded smirk ("mặt dày" gag!)
      for (const ex of [lx, rx]) {
        g.save();
        g.beginPath(); g.rect(ex - 20, ey - 2, 40, 24); g.clip();
        elip(g, ex, ey, 13, 12, INK, 0);
        g.restore();
        g.strokeStyle = INK; g.lineWidth = 7.5;
        g.beginPath(); g.moveTo(ex - 16, ey - 2); g.lineTo(ex + 16, ey - 2); g.stroke();
      }
      g.strokeStyle = INK; g.lineWidth = 7.5;
      g.beginPath();
      g.moveTo(-18, 32); g.quadraticCurveTo(8, 38, 22, 20);
      g.stroke();
    } else {
      // Cute default / talking round glossy eyes
      for (const ex of [lx, rx]) {
        if (blink) {
          g.strokeStyle = INK; g.lineWidth = 7.5;
          g.beginPath(); g.moveTo(ex - 13, ey); g.lineTo(ex + 13, ey); g.stroke();
        } else {
          elip(g, ex, ey, 11, 13, INK, 0);
          elip(g, ex - 3.5, ey - 4.5, 4, 4.5, '#fff', 0);
        }
      }
      if (m > 0.14) {
        elip(g, 0, 29, 17, 6 + m * 20, '#7f1d1d', 5.8, INK);
        elip(g, 0, 29 + (6 + m * 14) * 0.65, 9, 4 + m * 5, '#fb7185', 0);
      } else {
        g.strokeStyle = INK; g.lineWidth = 7;
        g.beginPath(); g.moveTo(-16, 26); g.quadraticCurveTo(0, 38, 16, 26); g.stroke();
      }
    }

    // Round glasses (for grandpa/teacher/analyst roles)
    if (c.kinh || c.kinh_tron) {
      g.strokeStyle = '#334155'; g.lineWidth = 5.5;
      elip(g, lx, ey, c.kinh_tron ? 23 : 22, c.kinh_tron ? 23 : 19, 'rgba(186,230,253,0.16)', 5.5, '#334155');
      elip(g, rx, ey, c.kinh_tron ? 23 : 22, c.kinh_tron ? 23 : 19, 'rgba(186,230,253,0.16)', 5.5, '#334155');
      g.beginPath(); g.moveTo(lx + 22, ey - 2); g.lineTo(rx - 22, ey - 2); g.stroke();
    }
    if (c.kinhden) {
      g.beginPath();
      if (g.roundRect) { g.roundRect(lx - 24, ey - 16, 48, 30, 8); g.roundRect(rx - 24, ey - 16, 48, 30, 8); }
      g.fillStyle = '#0f172a'; g.fill();
      g.strokeStyle = '#0f172a'; g.lineWidth = 7;
      g.beginPath(); g.moveTo(lx + 24, ey - 4); g.lineTo(rx - 24, ey - 4); g.stroke();
    }
    // Cute beard / mustache for older male roles
    if (c.rau) {
      g.beginPath();
      g.moveTo(-24, 18); g.quadraticCurveTo(0, 8, 24, 18);
      g.fillStyle = '#e5e7eb'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
      g.beginPath(); g.moveTo(-14, 58); g.quadraticCurveTo(0, 96, 14, 58); g.closePath();
      g.fillStyle = '#e5e7eb'; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    }
  }

  function renderSprite(ma, o) {
    const sg = _sp.getContext('2d');
    sg.setTransform(1, 0, 0, 1, 0, 0);
    sg.clearRect(0, 0, SW, SH);

    const _aiMap = (typeof AI !== 'undefined' && AI) || root.AI || {};
    const c = _aiMap[ma] || {};
    const h = hashStr(ma);
    const t = o.t || 0;
    const e = o.e || 'n';
    const m = o.m || 0;
    const tunic = brightenColor(c.ao, h);
    const hairCol = c.mau || (c.rau ? '#475569' : '#261e1a');
    const isKid = /con|hoc_sinh|be|nhoc|thieu_nien|tieu_thu/.test(ma) && !/bo|me|ong|ba|giam_doc|tong_tai|giao/.test(ma);
    const hasBandaid = isKid || (h % 4 === 1 && !c.rau && !c.kinhden);
    const di = o.di || 0;
    const walk = di ? Math.sin(t * di) : 0;
    const bob = di ? -Math.abs(Math.cos(t * di)) * 10 : Math.sin(t * 2.8 + h * 0.1) * 3.5;
    const talkingSq = m > 0.12 ? 1 + Math.sin(t * 22) * 0.025 * m : 1;
    const tilt = (e === 'ngai' || e === 'so_hai') ? Math.sin(t * 7) * 0.06 - 0.08 : (o.nghieng || 0);

    sg.save();
    sg.translate(FX, FY);
    sg.scale(1 / talkingSq, talkingSq);
    if (o.xoay) {
      sg.translate(0, -240);
      sg.rotate(o.xoay);
      sg.translate(0, 240);
    }

    // 1. Thick rounded dark stick legs
    drawChibiLimb(sg, -34, -196 + bob, -walk * 0.32, walk * 0.12, -1, 98, 98, 17, 0);
    drawChibiLimb(sg, 34, -196 + bob, walk * 0.32, -walk * 0.12, 1, 98, 98, 17, 0);
    // Cute round little shoes
    elip(sg, -34 - Math.sin(-walk * 0.32) * 98, -2 + Math.min(0, walk * 14), 22, 11, INK, 0);
    elip(sg, 34 + Math.sin(walk * 0.32) * 98, -2 + Math.min(0, -walk * 14), 22, 11, INK, 0);

    sg.translate(0, bob);
    sg.rotate(tilt);

    // 2. Back arms (if gesturing)
    const tayT = o.tayT || [0.36 + Math.sin(t * 2.4) * 0.08, 0.25];
    const tayP = o.tayP || [0.36 - Math.sin(t * 2.4) * 0.08, 0.25];
    const talkWave = m > 0.15 ? Math.sin(t * 10) * 0.22 : 0;

    // 3. Cute trapezoid/bell tunic body
    sg.beginPath();
    sg.moveTo(-48, -326);
    sg.quadraticCurveTo(0, -340, 48, -326);
    sg.lineTo(74, -184);
    sg.quadraticCurveTo(0, -162, -74, -184);
    sg.closePath();
    sg.fillStyle = tunic;
    sg.fill();
    sg.lineWidth = 9.5;
    sg.strokeStyle = INK;
    sg.stroke();

    // Cute soft highlight on left side of tunic
    sg.strokeStyle = 'rgba(255,255,255,0.28)';
    sg.lineWidth = 8;
    sg.lineCap = 'round';
    sg.beginPath();
    sg.moveTo(-36, -304);
    sg.lineTo(-50, -212);
    sg.stroke();

    // Outfit-specific details on top of cute trapezoid chibi tunic (supports all 22 outfits + accessories!)
    const trim = c.vien || '#fde047';
    if (c.do === 'vest' || c.do === 'vestmo' || c.do === 'vestno') {
      sg.beginPath(); sg.moveTo(-24, -330); sg.lineTo(0, -238); sg.lineTo(24, -330); sg.closePath();
      sg.fillStyle = c.so || '#ffffff'; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
      if (c.do === 'vest') {
        sg.beginPath(); sg.moveTo(-5, -326); sg.lineTo(5, -326); sg.lineTo(9, -252); sg.lineTo(0, -240); sg.lineTo(-9, -252); sg.closePath();
        sg.fillStyle = c.cavat || '#dc2626'; sg.fill(); sg.lineWidth = 3; sg.strokeStyle = INK; sg.stroke();
      } else if (c.do === 'vestno') {
        sg.beginPath(); sg.moveTo(0, -308); sg.lineTo(-16, -318); sg.lineTo(-16, -298); sg.closePath(); sg.moveTo(0, -308); sg.lineTo(16, -318); sg.lineTo(16, -298); sg.closePath();
        sg.fillStyle = '#0f172a'; sg.fill(); sg.lineWidth = 3; sg.strokeStyle = INK; sg.stroke();
      }
      sg.strokeStyle = INK; sg.lineWidth = 4;
      sg.beginPath(); sg.moveTo(-26, -322); sg.lineTo(0, -238); sg.lineTo(26, -322); sg.stroke();
    } else if (c.do === 'aodai' || c.do === 'tau' || c.do === 'bao' || c.do === 'giap') {
      sg.strokeStyle = trim; sg.lineWidth = 5;
      sg.beginPath(); sg.moveTo(-22, -328); sg.quadraticCurveTo(0, -316, 22, -328); sg.moveTo(8, -322); sg.quadraticCurveTo(32, -286, 36, -190); sg.stroke();
      elip(sg, 14, -308, 4.5, 4.5, trim, 2, INK); elip(sg, 28, -284, 4.5, 4.5, trim, 2, INK);
    } else if (c.do === 'ao_ba_ba') {
      sg.strokeStyle = INK; sg.lineWidth = 3.5;
      sg.beginPath(); sg.moveTo(0, -324); sg.lineTo(0, -184); sg.stroke();
      [-296, -268, -240, -212].forEach(y => elip(sg, 0, y, 4.5, 4.5, '#fef3c7', 2, INK));
      sg.strokeRect(-42, -228, 22, 20); sg.strokeRect(20, -228, 22, 20);
    } else if (c.do === 'so_mi') {
      sg.beginPath(); sg.moveTo(-24, -328); sg.lineTo(0, -296); sg.lineTo(-10, -284); sg.lineTo(-30, -308); sg.closePath();
      sg.moveTo(24, -328); sg.lineTo(0, -296); sg.lineTo(10, -284); sg.lineTo(30, -308); sg.closePath();
      sg.fillStyle = '#fff'; sg.fill(); sg.lineWidth = 3.5; sg.strokeStyle = INK; sg.stroke();
      sg.beginPath(); sg.moveTo(0, -296); sg.lineTo(0, -184); sg.stroke();
      [-270, -242, -214].forEach(y => elip(sg, 8, y, 3.8, 3.8, '#e2e8f0', 2, INK));
    } else if (c.do === 'ao_khoac') {
      sg.fillStyle = c.so || '#f8fafc'; sg.fillRect(-16, -328, 32, 146);
      sg.strokeStyle = INK; sg.lineWidth = 4; sg.strokeRect(-16, -328, 32, 146);
      sg.strokeStyle = '#cbd5e1'; sg.lineWidth = 3.5; sg.beginPath(); sg.moveTo(-16, -328); sg.lineTo(-16, -182); sg.moveTo(16, -328); sg.lineTo(16, -182); sg.stroke();
    } else if (c.do === 'ao_len') {
      sg.strokeStyle = 'rgba(255,255,255,0.28)'; sg.lineWidth = 3.5;
      for (let x = -38; x <= 38; x += 19) { sg.beginPath(); sg.moveTo(x, -318); sg.lineTo(x + 2, -190); sg.stroke(); }
      sg.strokeStyle = 'rgba(0,0,0,0.2)'; sg.lineWidth = 8; sg.beginPath(); sg.moveTo(-66, -196); sg.quadraticCurveTo(0, -182, 66, -196); sg.stroke();
    } else if (c.do === 'the_thao') {
      sg.strokeStyle = trim; sg.lineWidth = 7;
      sg.beginPath(); sg.moveTo(-40, -324); sg.lineTo(-56, -190); sg.moveTo(40, -324); sg.lineTo(56, -190); sg.stroke();
      sg.lineWidth = 6; sg.beginPath(); sg.moveTo(-18, -264); sg.lineTo(18, -264); sg.moveTo(-14, -242); sg.lineTo(14, -242); sg.stroke();
    } else if (c.do === 'dong_phuc') {
      sg.beginPath(); sg.moveTo(-38, -328); sg.lineTo(0, -276); sg.lineTo(38, -328); sg.lineTo(32, -310); sg.lineTo(0, -258); sg.lineTo(-32, -310); sg.closePath();
      sg.fillStyle = '#fff'; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
      sg.beginPath(); sg.moveTo(0, -274); sg.lineTo(-14, -254); sg.lineTo(0, -234); sg.lineTo(14, -254); sg.closePath();
      sg.fillStyle = c.cavat || '#dc2626'; sg.fill(); sg.lineWidth = 3; sg.strokeStyle = INK; sg.stroke();
    } else if (c.do === 'yem_jean') {
      const jm = c.quan || '#2563eb';
      sg.fillStyle = jm; sg.beginPath(); sg.moveTo(-34, -280); sg.lineTo(34, -280); sg.lineTo(58, -184); sg.lineTo(-58, -184); sg.closePath(); sg.fill(); sg.lineWidth = 5; sg.strokeStyle = INK; sg.stroke();
      sg.lineWidth = 10; sg.strokeStyle = jm; sg.beginPath(); sg.moveTo(-30, -326); sg.lineTo(-24, -280); sg.moveTo(30, -326); sg.lineTo(24, -280); sg.stroke();
      elip(sg, -24, -276, 5, 5, '#facc15', 2, INK); elip(sg, 24, -276, 5, 5, '#facc15', 2, INK);
    } else if (c.do === 'ao_choang_sang') {
      sg.beginPath(); sg.moveTo(-24, -328); sg.lineTo(0, -250); sg.lineTo(24, -328); sg.closePath();
      sg.fillStyle = c.so || '#1e293b'; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
      sg.fillStyle = trim; sg.fillRect(-58, -228, 116, 14); sg.lineWidth = 3.5; sg.strokeStyle = INK; sg.strokeRect(-58, -228, 116, 14);
      elip(sg, 0, -221, 9, 9, '#fef08a', 3, INK);
    } else if (c.do === 'hoodie') {
      sg.strokeStyle = '#fff'; sg.lineWidth = 4.5; sg.lineCap = 'round';
      sg.beginPath(); sg.moveTo(-12, -310); sg.lineTo(-14, -264); sg.moveTo(12, -310); sg.lineTo(14, -264); sg.stroke();
      sg.strokeStyle = INK; sg.lineWidth = 4; sg.beginPath(); sg.moveTo(-32, -234); sg.lineTo(32, -234); sg.lineTo(42, -196); sg.lineTo(-42, -196); sg.closePath(); sg.stroke();
    } else if (c.do === 'blouse') {
      sg.beginPath(); sg.moveTo(-18, -328); sg.lineTo(0, -268); sg.lineTo(18, -328); sg.closePath();
      sg.fillStyle = '#bae6fd'; sg.fill(); sg.lineWidth = 3.5; sg.strokeStyle = INK; sg.stroke();
      sg.strokeStyle = '#334155'; sg.lineWidth = 4.5; sg.beginPath(); sg.moveTo(-18, -318); sg.bezierCurveTo(-26, -262, -6, -252, -4, -238); sg.stroke();
      elip(sg, -4, -234, 7.5, 7.5, '#cbd5e1', 2.5, INK);
    } else if (c.do === 'tapde') {
      sg.fillStyle = c.td || '#f59e0b'; sg.beginPath(); sg.moveTo(-34, -280); sg.lineTo(34, -280); sg.lineTo(46, -184); sg.lineTo(-46, -184); sg.closePath(); sg.fill(); sg.lineWidth = 4.5; sg.strokeStyle = INK; sg.stroke();
    } else if (c.do === 'dam' || c.do === 'long') {
      sg.strokeStyle = c.do === 'long' ? '#facc15' : 'rgba(0,0,0,0.22)'; sg.lineWidth = 6;
      sg.beginPath(); sg.moveTo(-54, -220); sg.quadraticCurveTo(0, -208, 54, -220); sg.stroke();
    } else if (c.do === 'linh') {
      sg.fillStyle = '#17130f'; sg.fillRect(-62, -224, 124, 14);
      sg.fillStyle = '#facc15'; sg.fillRect(-10, -226, 20, 18);
    } else {
      // Deterministic shirt patch / decoration (8 distinct Vietnamese storybook emblems)
      const patchType = h % 8;
      if (patchType === 0) drawKitePatch(sg, 4, -252, 22);
      else if (patchType === 1) drawStarPatch(sg, 2, -254, 24);
      else if (patchType === 2) {
        sg.save();
        sg.fillStyle = '#fde047'; sg.fillRect(-34, -278, 26, 26); sg.strokeStyle = INK; sg.lineWidth = 4; sg.strokeRect(-34, -278, 26, 26);
        sg.fillStyle = '#fb7185'; sg.fillRect(16, -242, 24, 24); sg.strokeRect(16, -242, 24, 24);
        sg.fillStyle = '#7dd3fc'; sg.fillRect(-10, -220, 22, 20); sg.strokeRect(-10, -220, 22, 20);
        sg.restore();
      } else if (patchType === 3) {
        if (c.nu) {
          sg.beginPath(); sg.moveTo(0, -308); sg.lineTo(-22, -320); sg.lineTo(-22, -296); sg.closePath();
          sg.moveTo(0, -308); sg.lineTo(22, -320); sg.lineTo(22, -296); g_close(sg);
          sg.fillStyle = '#fb7185'; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
        } else {
          sg.beginPath(); sg.moveTo(-8, -324); sg.lineTo(8, -324); sg.lineTo(14, -242); sg.lineTo(0, -226); sg.lineTo(-14, -242); sg.closePath();
          sg.fillStyle = '#ef4444'; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
        }
      } else if (patchType === 4) {
        sg.save(); sg.translate(0, -252);
        for (let i = -2; i <= 2; i++) elip(sg, i * 10, Math.abs(i) * 4, 11, 22, i === 0 ? '#f472b6' : '#fbcfe8', 3.5, INK, i * 0.28);
        elip(sg, 0, 12, 20, 7, '#22c55e', 3, INK); sg.restore();
      } else if (patchType === 5) {
        sg.save(); sg.translate(0, -254); sg.strokeStyle = '#fde047'; sg.lineWidth = 5;
        for (let i = 0; i < 8; i++) { const a = (i / 8) * TAU; sg.beginPath(); sg.moveTo(Math.cos(a) * 18, Math.sin(a) * 18); sg.lineTo(Math.cos(a) * 30, Math.sin(a) * 30); sg.stroke(); }
        elip(sg, 0, 0, 18, 18, '#facc15', 3.5, INK); sg.restore();
      } else if (patchType === 6) {
        sg.save(); sg.translate(0, -252); sg.beginPath();
        sg.moveTo(4, -28); sg.lineTo(-16, 4); sg.lineTo(2, 4); sg.lineTo(-6, 30); sg.lineTo(18, -6); sg.lineTo(0, -6); sg.closePath();
        sg.fillStyle = '#fde047'; sg.fill(); sg.lineWidth = 3.5; sg.strokeStyle = INK; sg.stroke(); sg.restore();
      } else {
        sg.save(); sg.translate(0, -252); sg.beginPath();
        sg.moveTo(0, 22); sg.bezierCurveTo(-28, 2, -26, -24, 0, -8); sg.bezierCurveTo(26, -24, 28, 2, 0, 22);
        sg.fillStyle = '#fb7185'; sg.fill(); sg.lineWidth = 3.5; sg.strokeStyle = INK; sg.stroke(); sg.restore();
      }
    }
    // Accessories layered cleanly on torso
    if (c.ngoc) { for (let i = 0; i < 7; i++) elip(sg, -24 + i * 8, -314 + Math.sin(i / 6 * Math.PI) * 16, 4.5, 4.5, '#fff', 2.2, INK); }
    if (c.khan) {
      const km = typeof c.khan === 'string' ? c.khan : '#e11d48';
      sg.beginPath(); sg.moveTo(-34, -324); sg.quadraticCurveTo(0, -296, 34, -324); sg.lineTo(30, -304); sg.quadraticCurveTo(0, -280, -30, -304); sg.closePath();
      sg.fillStyle = km; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
      sg.fillStyle = km; sg.fillRect(-20, -300, 14, 44); sg.lineWidth = 3.5; sg.strokeStyle = INK; sg.strokeRect(-20, -300, 14, 44);
    }
    if (c.khan_ran) {
      sg.beginPath(); sg.moveTo(-36, -326); sg.quadraticCurveTo(0, -294, 36, -326); sg.lineTo(32, -302); sg.quadraticCurveTo(0, -276, -32, -302); sg.closePath();
      sg.fillStyle = '#fff'; sg.fill(); sg.lineWidth = 4; sg.strokeStyle = INK; sg.stroke();
      sg.strokeStyle = '#1f2937'; sg.lineWidth = 2.8;
      for (let x = -24; x <= 24; x += 12) { sg.beginPath(); sg.moveTo(x, -316); sg.lineTo(x, -294); sg.stroke(); }
      sg.fillStyle = '#fff'; sg.fillRect(-22, -298, 16, 46); sg.strokeStyle = INK; sg.lineWidth = 3.5; sg.strokeRect(-22, -298, 16, 46);
    }
    if (c.tui_cheo) {
      sg.strokeStyle = INK; sg.lineWidth = 11; sg.beginPath(); sg.moveTo(-36, -324); sg.lineTo(48, -196); sg.stroke();
      sg.strokeStyle = typeof c.tui_cheo === 'string' ? c.tui_cheo : '#92400e'; sg.lineWidth = 6.5; sg.stroke();
    }
    if (c.the_nv) {
      const tm = typeof c.the_nv === 'string' ? c.the_nv : '#2563eb';
      sg.strokeStyle = tm; sg.lineWidth = 4; sg.beginPath(); sg.moveTo(-16, -324); sg.lineTo(0, -264); sg.lineTo(16, -324); sg.stroke();
      sg.fillStyle = '#fff'; sg.fillRect(-13, -264, 26, 30); sg.lineWidth = 3.2; sg.strokeStyle = INK; sg.strokeRect(-13, -264, 26, 30);
      sg.fillStyle = tm; sg.fillRect(-13, -264, 26, 9);
    }
    if (c.mic_cai) {
      elip(sg, -16, -280, 6.5, 6.5, '#0f172a', 2.5, INK);
    }

    // 4. Arms on top of torso shoulders
    drawChibiLimb(sg, -52, -304, tayT[0] + talkWave * 0.4, tayT[1], -1, 74, 72, 15, 11);
    const pHand = drawChibiLimb(sg, 52, -304, tayP[0] - talkWave, tayP[1], 1, 74, 72, 15, 11);
    if (o.cam) {
      sg.save();
      o.cam(sg, pHand[0], pHand[1], pHand[2]);
      sg.restore();
    }

    // 5. Big cute round chibi head
    sg.save();
    sg.translate(0, -408);
    sg.rotate((o.dau || 0) * 0.8 + (m > 0.14 ? Math.sin(t * 14) * 0.035 : 0));

    // Signature rainbow 3D layered paper stack gag on `vua` / `deu`!
    if (e === 'vua' || e === 'deu') {
      drawRainbowStack(sg, 84, 74, -1, 11);
    }

    drawHairBack(sg, c.toc || '', hairCol, c);

    // Warm cream-white plump head
    elip(sg, 0, 0, 84, 74, '#fffaf3', 9.5, INK);

    // Cute tiny side ears
    elip(sg, -83, 6, 13, 18, '#fffaf3', 7.5, INK);
    elip(sg, 83, 6, 13, 18, '#fffaf3', 7.5, INK);

    // Face expression
    drawChibiFace(sg, e, m, c, t, hasBandaid);

    // Hair front / hat
    drawHairFront(sg, c.toc || '', hairCol, isKid, c);
    sg.restore();

    sg.restore();
  }

  function g_close(g) { g.closePath(); }

  function buildStickerAndShadow() {
    // Razor-sharp warm-white die-cut paper sticker border via 12-direction circular stamp
    const og = _out.getContext('2d');
    og.globalCompositeOperation = 'source-over';
    og.clearRect(0, 0, SW, SH);
    const R = 10.5;
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * TAU;
      og.drawImage(_sp, Math.cos(a) * R, Math.sin(a) * R);
    }
    og.drawImage(_sp, 0, 0);
    og.globalCompositeOperation = 'source-in';
    og.fillStyle = PAPER_WHITE;
    og.fillRect(0, 0, SW, SH);
    og.globalCompositeOperation = 'source-over';

    // Flat warm-umber silhouette for angled ground cast shadow
    const shg = _sh.getContext('2d');
    shg.globalCompositeOperation = 'source-over';
    shg.clearRect(0, 0, SW, SH);
    shg.drawImage(_out, 0, 0);
    shg.globalCompositeOperation = 'source-in';
    shg.fillStyle = 'rgba(42, 24, 8, 0.27)';
    shg.fillRect(0, 0, SW, SH);
    shg.globalCompositeOperation = 'source-over';
  }

  function drawChar(g, ma, o) {
    if (!_sp || !_out || !_sh) return;
    renderSprite(ma, o);
    buildStickerAndShadow();

    const s = (o.s || 1) * 0.94;
    const flip = o.lat ? -1 : 1;

    // 1. Real angled sunlit ground cast shadow projected onto the floor plane
    if (!o.bay) {
      g.save();
      g.translate(o.x, o.y + 4 * s);
      g.transform(1, 0, -0.58, 0.28, 0, 0);
      g.scale(flip * s, s);
      g.drawImage(_sh, -FX, -FY);
      g.restore();
    }

    // 2. White die-cut paper sticker + crisp tactile lift shadow + chibi character sprite
    g.save();
    g.translate(o.x, o.y);
    g.scale(flip * s, s);
    g.shadowColor = 'rgba(24, 14, 6, 0.24)';
    g.shadowBlur = 12;
    g.shadowOffsetX = 4;
    g.shadowOffsetY = 6;
    g.drawImage(_out, -FX, -FY);
    g.shadowColor = 'transparent';
    g.shadowBlur = 0;
    g.shadowOffsetX = 0;
    g.shadowOffsetY = 0;
    g.drawImage(_sp, -FX, -FY);
    g.restore();
  }

  function drawKite(g, x, y, sz, col1, col2, sway) {
    g.save();
    g.translate(x, y);
    g.rotate(sway);
    // kite string trailing downward softly
    g.strokeStyle = 'rgba(255,255,255,0.45)';
    g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(0, sz); g.quadraticCurveTo(sz * 0.6, sz * 2.2, -sz * 0.3, sz * 4.2); g.stroke();
    // kite body
    g.beginPath();
    g.moveTo(0, -sz * 1.1); g.lineTo(sz * 0.85, 0); g.lineTo(0, sz * 1.15); g.lineTo(-sz * 0.85, 0);
    g.closePath();
    g.fillStyle = col1; g.fill();
    g.lineWidth = 2.6; g.strokeStyle = '#fffdf6'; g.stroke();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(sz * 0.85, 0); g.lineTo(0, sz * 1.15); g.closePath();
    g.fillStyle = col2; g.fill();
    // tail ribbons
    g.strokeStyle = col2; g.lineWidth = 3;
    g.beginPath(); g.moveTo(0, sz * 1.15);
    g.quadraticCurveTo(sz * 0.55, sz * 1.85, -sz * 0.35, sz * 2.55);
    g.stroke();
    g.restore();
  }

  function drawDioramaFX(g, s, u, t, W, H) {
    g.save();
    // 1. Warm sunlit upper-left directional glow (unifies all 10,800 scenes into vibrant 2.5D diorama!)
    const sun = g.createRadialGradient(W * 0.16, H * 0.08, 40, W * 0.25, H * 0.18, Math.max(W, H) * 0.92);
    sun.addColorStop(0, 'rgba(255,238,175,0.22)');
    sun.addColorStop(0.45, 'rgba(255,214,130,0.06)');
    sun.addColorStop(1, 'rgba(255,190,100,0.0)');
    g.fillStyle = sun;
    g.fillRect(0, 0, W, H);

    // 2. Detect scene mood for kites / wind paper / happy confetti
    const vpMeta = root.VP_SCENES ? root.VP_SCENES.get(s.nen) : null;
    const isDark = vpMeta ? !!vpMeta.dark : false;
    const spE = s.ai && s.P && s.P[s.ai] ? s.P[s.ai].e : '';
    const isWindy = ['ngai', 'lo', 'soc', 'so_hai'].includes(spE) || s.k === 'tat';
    const isHappy = ['cuoi', 'am_ap'].includes(spE) || s.k === 'ket';

    // Bobbing colorful Vietnamese diamond kites in upper frame for bright daytime scenes
    if (!isDark) {
      const kiteCols = [['#f43f5e', '#fde047'], ['#38bdf8', '#f97316'], ['#a855f7', '#4ade80'], ['#facc15', '#ec4899']];
      for (let i = 0; i < 4; i++) {
        const kx = W * (0.14 + i * 0.24) + Math.sin(t * (0.55 + i * 0.12) + i * 1.9) * 28;
        const ky = H * (0.09 + (i % 2) * 0.06) + Math.cos(t * 0.7 + i * 2.3) * 16;
        drawKite(g, kx, ky, 16 + (i % 2) * 6, kiteCols[i][0], kiteCols[i][1], Math.sin(t * 1.2 + i) * 0.24);
      }
    }

    // Fluttering colored paper sheets & wind lines during blush/shock reactions
    if (isWindy) {
      g.strokeStyle = 'rgba(255,255,255,0.42)';
      g.lineWidth = 3;
      g.lineCap = 'round';
      for (let i = 0; i < 6; i++) {
        const wy = H * (0.16 + i * 0.12);
        const wx = ((t * 980 + i * 290) % (W + 320)) - 160;
        g.beginPath(); g.moveTo(wx, wy); g.lineTo(wx + 120, wy - 14); g.stroke();
      }
      for (let i = 0; i < 6; i++) {
        const px = ((t * 360 + i * 210) % (W + 160)) - 80;
        const py = H * (0.18 + ((i * 0.14 + Math.sin(t * 3 + i) * 0.04) % 0.64));
        g.save();
        g.translate(px, py);
        g.rotate(t * 4.5 + i);
        g.scale(1, 0.55 + 0.45 * Math.sin(t * 8 + i));
        g.fillStyle = CONFETTI_COLORS[i % CONFETTI_COLORS.length];
        g.strokeStyle = INK; g.lineWidth = 2.5;
        g.fillRect(-18, -14, 36, 28);
        g.strokeRect(-18, -14, 36, 28);
        g.restore();
      }
    }

    // Warm floating paper confetti triangles (extra festive on happy/ending beats)
    const nC = isHappy ? 28 : 12;
    for (let i = 0; i < nC; i++) {
      const cx = (i * 193.7 + Math.sin(t * (0.7 + (i % 4) * 0.18) + i) * 52) % W;
      const cy = ((i * 149.3 + t * (isHappy ? 95 : 42) * (0.7 + (i % 3) * 0.25)) % (H + 80)) - 40;
      g.save();
      g.translate(cx, cy);
      g.rotate(t * 2.2 + i * 1.4);
      g.fillStyle = CONFETTI_COLORS[i % CONFETTI_COLORS.length];
      g.beginPath();
      g.moveTo(0, -10); g.lineTo(10, 8); g.lineTo(-9, 6);
      g.closePath();
      g.fill();
      g.restore();
    }
    g.restore();
  }

  function isImpactLine(text) {
    const raw = String(text || '').trim();
    if (!raw) return false;
    const letters = raw.replace(/[^A-Za-zÀ-ỹà-ỹ]/g, '');
    if (letters.length >= 2 && letters === letters.toUpperCase() && letters !== letters.toLowerCase()) {
      return true;
    }
    const words = raw.split(/\s+/).filter(Boolean);
    if (raw.endsWith('!') && words.length <= 3 && raw.length <= 18) return true;
    return false;
  }

  function drawSub(g, p, t, W, H, NG, VU) {
    if (!p || !Array.isArray(p.tu) || !p.tu.length) return;
    const full = p.tu.join(' ').trim();
    const impact = isImpactLine(full);
    const popRaw = Math.max(0, Math.min(1, (t - p.a) / 0.16));
    const pop = 1 + 2.6 * Math.pow(popRaw - 1, 3) + 1.6 * Math.pow(popRaw - 1, 2);
    const sc = Math.max(0.4, 0.72 + 0.28 * pop);

    let fs = impact ? (NG ? 84 : 96) : (NG ? 54 : (VU ? 56 : 62));
    const maxW = NG ? W * 0.82 : W * 0.88;
    const fontFamily = '"T","Montserrat",system-ui,sans-serif';
    g.save();
    g.font = `900 ${fs}px ${fontFamily}`;

    let lines = [p.tu];
    if (!impact && g.measureText(full).width > maxW) {
      let best = 1e9;
      for (let i = 1; i < p.tu.length; i++) {
        const w1 = g.measureText(p.tu.slice(0, i).join(' ')).width;
        const w2 = g.measureText(p.tu.slice(i).join(' ')).width;
        const score = Math.max(w1, w2);
        if (score < best) { best = score; lines = [p.tu.slice(0, i), p.tu.slice(i)]; }
      }
    }
    const widest = Math.max(...lines.map((l) => g.measureText(l.join(' ')).width));
    if (widest > maxW) {
      fs = Math.max(36, Math.round(fs * (maxW / widest)));
      g.font = `900 ${fs}px ${fontFamily}`;
    }

    const baseY = impact ? (NG ? H * 0.34 : H * 0.28) : (NG ? H * 0.84 : (VU ? H * 0.78 : H * 0.84));
    const lh = fs * 1.18;
    g.translate(W / 2, baseY);
    g.scale(sc, sc);
    if (impact) g.rotate(-0.055);

    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.lineJoin = 'round';
    g.lineCap = 'round';

    lines.forEach((arr, i) => {
      const txt = arr.join(' ');
      const y = (i - (lines.length - 1) / 2) * lh;
      if (impact) {
        // Subtle 8-point comic burst rays behind golden shout words (ẦM!, BA THƯƠNG CON!)
        g.save();
        g.translate(0, y);
        const rx = Math.max(90, widest * 0.56);
        const ry = Math.max(58, fs * 0.85);
        g.beginPath();
        for (let k = 0; k < 16; k++) {
          const a = (k / 16) * TAU;
          const m = k % 2 === 0 ? 1.28 : 0.72;
          const bx = Math.cos(a) * rx * m;
          const by = Math.sin(a) * ry * m;
          if (k === 0) g.moveTo(bx, by); else g.lineTo(bx, by);
        }
        g.closePath();
        g.fillStyle = 'rgba(254, 240, 138, 0.30)';
        g.fill();
        g.lineWidth = 4;
        g.strokeStyle = 'rgba(249, 115, 22, 0.55)';
        g.stroke();
        g.restore();
      }
      g.save();
      g.shadowColor = 'rgba(0,0,0,0.52)';
      g.shadowBlur = impact ? 14 : 9;
      g.shadowOffsetY = impact ? 8 : 5;
      g.lineWidth = Math.max(10, fs * (impact ? 0.28 : 0.25));
      g.strokeStyle = '#17120e';
      g.strokeText(txt, 0, y);
      g.shadowColor = 'transparent';
      if (impact) {
        const grad = g.createLinearGradient(0, y - fs * 0.55, 0, y + fs * 0.55);
        grad.addColorStop(0, '#fef08a');
        grad.addColorStop(0.55, '#facc15');
        grad.addColorStop(1, '#f97316');
        g.fillStyle = grad;
      } else {
        g.fillStyle = '#ffffff';
      }
      g.fillText(txt, 0, y);
      g.restore();
    });
    g.restore();
  }

  root.PAPER_CUTOUT = { drawChar, drawDioramaFX, drawSub, isImpactLine };
})(typeof window !== 'undefined' ? window : globalThis);
