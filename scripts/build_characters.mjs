#!/usr/bin/env node
/**
 * Builds 1,200+ unique Vietnamese characters (80 base archetypes x 15 style variants)
 * from tong_tai/kho.js (71 existing roles) + 9 new everyday Vietnamese roles.
 *
 * Outputs:
 *  - shared/character_data.js   (compact runtime expander for browser & Playwright)
 *  - web/src/data/characterCatalog.ts (typed catalog for React Studio UI & validator)
 *
 * Run:
 *  node scripts/build_characters.mjs
 *  node scripts/build_characters.mjs --check
 */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const KHO_PATH = path.join(ROOT, 'tong_tai', 'kho.js');
const OUT_JS = path.join(ROOT, 'shared', 'character_data.js');
const OUT_TS = path.join(ROOT, 'web', 'src', 'data', 'characterCatalog.ts');
const CHECK_ONLY = process.argv.includes('--check');
const CJK_RE = /[\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]/;

function fail(msg) {
  console.error(`[build_characters] ERROR: ${msg}`);
  process.exit(1);
}

// 29 everyday & commercial Vietnamese archetypes (71 + 29 = 100 base roles -> 1,500 characters)
const EXTRA_GROUPS = [
  ['ĐỜI THƯỜNG & NGHỀ SÁNG TẠO MỚI', [
    ['hoc_sinh_nam', 'Học sinh nam', { ao: '#f8fafc', quan: '#1e3a8a', toc: 'side_part', mau: '#1f1916', do: 'dong_phuc', vien: '#1d4ed8', cavat: '#dc2626', balo: '#1d4ed8', giay: '#f8fafc' }, 'cuoi'],
    ['hoc_sinh_nu', 'Học sinh nữ', { nu: 1, ao: '#f8fafc', vay: '#1e3a8a', toc: 'tet_sam', mau: '#231c19', do: 'dong_phuc', vien: '#2563eb', cavat: '#e11d48', balo: '#ec4899', giay: '#1e293b' }, 'cuoi'],
    ['shipper', 'Shipper giao hàng', { ao: '#f97316', quan: '#1e293b', toc: 'mu_luoi_trai', mu_mau: '#ea580c', do: 'ao_khoac', so: '#ffffff', tui_cheo: '#1e293b', giay: '#334155' }, 'cuoi'],
    ['bartender', 'Bartender / Pha chế', { ao: '#18181b', quan: '#09090b', toc: 'side_part', mau: '#27201c', do: 'tapde', td: '#92400e', so: '#ffffff', giay: '#111827' }, 'vua'],
    ['nhiep_anh_gia', 'Nhiếp ảnh gia', { ao: '#475569', quan: '#292524', toc: 'mu_noi', mu_mau: '#334155', do: 'ao_khoac', so: '#e2e8f0', tui_cheo: '#78350f', kinh_tron: 1 }, 'lanh'],
    ['tho_lam_banh', 'Thợ làm bánh', { nu: 1, son: '#e0607a', ao: '#fef3c7', vay: '#92400e', toc: 'bui_cao', mau: '#3f2c22', do: 'tapde', td: '#f43f5e', bong_hoa: '#fda4af', giay: '#475569' }, 'cuoi'],
    ['huong_dan_vien', 'Hướng dẫn viên du lịch', { ao: '#0d9488', quan: '#1e293b', toc: 'mu_luoi_trai', mu_mau: '#0f766e', do: 'so_mi', khan_ran: 1, tui_cheo: '#ca8a04', giay: '#f8fafc' }, 'cuoi'],
    ['nhac_si', 'Nhạc sĩ / Ca sĩ Indie', { ao: '#312e81', quan: '#1e1b4b', toc: 'mu_len', mu_mau: '#d97706', do: 'ao_len', kinh_tron: 1, tainghe: '#fbbf24', giay: '#f8fafc' }, 'thuong'],
    ['streamer_nu', 'Streamer nữ / Creator', { nu: 1, son: '#f43f5e', ao: '#a855f7', vay: '#581c87', toc: 'xoan_ngan', mau: '#7c2d12', do: 'yem_jean', quan: '#3b82f6', tainghe: '#f472b6', giay: '#fff' }, 'cuoi'],
  ]],
  ['CHUYÊN GIA & THƯƠNG MẠI VIỆT NAM', [
    ['ke_toan_truong', 'Kế toán trưởng', { nu: 1, son: '#be123c', ao: '#334155', vay: '#1e293b', toc: 'bui', mau: '#231c19', do: 'vest', so: '#f8fafc', kinh: 1, giay: '#0f172a' }, 'nghiem'],
    ['chuyen_vien_bds', 'Chuyên viên bất động sản', { ao: '#1e3a8a', quan: '#0f172a', toc: 'nguoc', mau: '#1c1917', do: 'vest', so: '#ffffff', cavat: '#f59e0b', giay: '#111827' }, 'cuoi'],
    ['nha_si', 'Nha sĩ / Bác sĩ răng hàm mặt', { nu: 1, son: '#e11d48', ao: '#f8fafc', vay: '#0284c7', toc: 'duoi', mau: '#27201c', do: 'blouse', so: '#e0f2fe', the_nv: '#0284c7', giay: '#f8fafc' }, 'cuoi'],
    ['ky_su_xay_dung', 'Kỹ sư xây dựng', { ao: '#d97706', quan: '#334155', toc: 'cua', mau: '#1f1916', do: 'ao_khoac', so: '#fef3c7', kinh: 1, giay: '#292524' }, 'nghiem'],
    ['tho_sua_xe', 'Thợ sửa xe / Gara', { ao: '#0f766e', quan: '#1e293b', toc: 'roi', mau: '#1f1916', do: 'ao_khoac', so: '#99f6e4', bang_dau: '#f97316', giay: '#111827' }, 'cuoi'],
    ['chu_tiem_vang', 'Chủ tiệm vàng', { nu: 1, son: '#dc2626', ao: '#991b1b', vay: '#450a0a', toc: 'bui_cao', mau: '#1f1916', do: 'aodai', ngoc: 1, ghim_ao: '#facc15', giay: '#78350f' }, 'vua'],
    ['duoc_si', 'Dược sĩ nhà thuốc', { nu: 1, son: '#e0607a', ao: '#ecfeff', vay: '#0e7490', toc: 'layer', mau: '#2b1e16', do: 'blouse', so: '#ffffff', the_nv: '#0d9488', giay: '#f8fafc' }, 'cuoi'],
    ['hlv_yoga', 'Huấn luyện viên Yoga', { nu: 1, son: '#f472b6', ao: '#10b981', vay: '#064e3b', toc: 'bui_cao', mau: '#3b2418', do: 'the_thao', bang_dau: '#d1fae5', giay: '#ecfdf5' }, 'cuoi'],
    ['mc_su_kien', 'MC sự kiện / Hội thảo', { ao: '#6d28d9', quan: '#1e1b4b', toc: 'vuot', mau: '#1f1916', do: 'vestmo', so: '#f5f3ff', mic_cai: 1, giay: '#09090b' }, 'cuoi'],
    ['nv_ngan_hang', 'Nhân viên ngân hàng', { nu: 1, son: '#e11d48', ao: '#0f766e', vay: '#134e4a', toc: 'bob', mau: '#231c19', do: 'vest', so: '#ffffff', khan: '#14b8a6', giay: '#111827' }, 'cuoi'],
    ['chu_quan_cafe', 'Chủ quán cà phê', { ao: '#78350f', quan: '#292524', toc: 'side_part', mau: '#27201c', do: 'tapde', td: '#b45309', so: '#fef3c7', kinh_tron: 1, giay: '#292524' }, 'cuoi'],
    ['bep_pho', 'Bếp phó / Đầu bếp Việt', { ao: '#f8fafc', quan: '#1e293b', toc: 'mu_bep', mu_mau: '#f8fafc', do: 'so_mi', khan: '#dc2626', giay: '#111827' }, 'cuoi'],
    ['chuyen_gia_mkt', 'Chuyên gia Marketing', { nu: 1, son: '#ec4899', ao: '#ea580c', vay: '#1e293b', toc: 'xoan', mau: '#5c3a21', do: 'vestmo', so: '#fff7ed', kinh_tron: 1, giay: '#0f172a' }, 'vua'],
    ['nv_ban_hang', 'Nhân viên bán hàng', { ao: '#2563eb', quan: '#1e293b', toc: 'nam', mau: '#1f1916', do: 'dong_phuc', vien: '#facc15', the_nv: '#2563eb', giay: '#f8fafc' }, 'cuoi'],
    ['bien_tap_vien', 'Biên tập viên nội dung', { nu: 1, son: '#e11d48', ao: '#4f46e5', vay: '#1e1b4b', toc: 'layer', mau: '#3b2418', do: 'ao_len', kinh: 1, tainghe: '#a5b4fc', giay: '#1e293b' }, 'thuong'],
    ['tho_cat_toc', 'Thợ cắt tóc / Barber', { ao: '#18181b', quan: '#27272a', toc: 'vuot', mau: '#475569', do: 'tapde', td: '#0f172a', so: '#e4e4e7', kinhden: 1, giay: '#09090b' }, 'lanh'],
    ['tai_xe_xe_tai', 'Tài xế xe tải đường dài', { ao: '#3f6212', quan: '#1e293b', toc: 'mu_luoi_trai', mu_mau: '#365314', do: 'ao_khoac', khan_ran: 1, giay: '#292524' }, 'thuong'],
    ['cong_nhan_nha_may', 'Công nhân nhà máy', { ao: '#0284c7', quan: '#1e3a8a', toc: 'cua', mau: '#1f1916', do: 'dong_phuc', vien: '#38bdf8', the_nv: '#0369a1', giay: '#1e293b' }, 'thuong'],
    ['ky_thuat_it', 'Kỹ thuật viên IT / Helpdesk', { ao: '#1e293b', quan: '#0f172a', toc: 'roi', mau: '#1f1916', do: 'hoodie', kinh: 1, tainghe: '#38bdf8', giay: '#f8fafc' }, 'lanh'],
    ['giang_vien_dh', 'Giảng viên đại học', { ao: '#475569', quan: '#1e293b', toc: 'hoi', mau: '#64748b', do: 'vestmo', so: '#f8fafc', kinh_tron: 1, cavat: '#1e3a8a', giay: '#0f172a' }, 'nghiem'],
  ]],
];

const EXPANDER_SRC = `
const _VP_PALETTES = [
  ['đỏ rượu', '#9f1239', '#4c0519', '#fde047'],
  ['xanh ngọc', '#0d9488', '#134e4a', '#fef08a'],
  ['xanh navy', '#1e3a8a', '#0f172a', '#93c5fd'],
  ['vàng mật', '#d97706', '#451a03', '#fef3c7'],
  ['hồng phấn', '#db2777', '#500724', '#fbcfe8'],
  ['tím than', '#6d28d9', '#2e1065', '#ddd6fe'],
  ['rêu rừng', '#15803d', '#14532d', '#bbf7d0'],
  ['cam cháy', '#ea580c', '#431407', '#fed7aa'],
  ['nâu cà phê', '#78350f', '#292524', '#fde68a'],
  ['trắng kem', '#f4f1ea', '#334155', '#0ea5e9'],
  ['xám khói', '#475569', '#1e293b', '#f8fafc'],
  ['đen tuyền', '#1e293b', '#09090b', '#facc15'],
  ['xanh trời', '#0284c7', '#0c4a6e', '#e0f2fe'],
  ['xanh bạc hà', '#10b981', '#064e3b', '#d1fae5'],
];

const _VP_HAIR_COLORS = [
  '#1f1916', '#3b2418', '#5c3a21', '#7c2d12', '#1e293b', '#475569', '#92400e',
];

const _VP_OUTFITS_MODERN = [
  ['so_mi', 'Sơ mi'],
  ['ao_khoac', 'Áo khoác'],
  ['ao_len', 'Áo len'],
  ['the_thao', 'Thể thao'],
  ['hoodie', 'Hoodie'],
  ['vest', 'Vest lịch lãm'],
  ['vestmo', 'Blazer mở'],
  ['dong_phuc', 'Đồng phục'],
  ['yem_jean', 'Yếm jean'],
  ['ao_choang_sang', 'Áo choàng dạ'],
  ['ao_ba_ba', 'Áo bà ba'],
  ['aodai', 'Áo dài'],
  ['tapde', 'Tạp dề'],
  ['blouse', 'Áo choàng trắng'],
];

const _VP_OUTFITS_ROYAL = [
  ['aodai', 'Gấm cung đình'],
  ['ao_choang_sang', 'Áo choàng triều'],
  ['ao_ba_ba', 'Lụa dân gian'],
  ['long', 'Hoàng bào lụa'],
  ['dai', 'Trường sam cổ'],
  ['aodai', 'Lễ phục thêu'],
  ['ao_choang_sang', 'Phi phong gấm'],
  ['aodai', 'Thường phục lụa'],
  ['ao_ba_ba', 'Áo lụa vườn xuân'],
  ['aodai', 'Gấm hội yến'],
  ['ao_choang_sang', 'Áo choàng đêm'],
  ['aodai', 'Lễ phục rồng phượng'],
  ['dai', 'Đạo bào thanh nhã'],
  ['aodai', 'Y phục du xuân'],
];

const _VP_HAIR_M = ['side_part', 'nguoc', 'roi', 'nam', 'cua', 'mu_luoi_trai', 'mu_len', 'vuot'];
const _VP_HAIR_F = ['dai', 'xoan', 'xoan_ngan', 'layer', 'bob', 'duoi', 'bui', 'bui_cao', 'tet_sam', 'mu_noi'];
const _VP_HAIR_ROYAL_M = ['khan_dong', 'nguoc', 'bui_nam', 'side_part', 'hoi'];
const _VP_HAIR_ROYAL_F = ['bui_cao', 'bui', 'dai', 'xoan', 'tet_sam', 'layer', 'haibui'];

const _VP_ACCESSORIES = [
  ['', {}],
  ['kính cận', { kinh: 1 }],
  ['kính tròn', { kinh_tron: 1 }],
  ['kính mát', { kinhden: 1 }],
  ['khăn cổ', { khan: '#e11d48' }],
  ['khăn rằn', { khan_ran: 1 }],
  ['túi chéo', { tui_cheo: '#92400e' }],
  ['tai nghe', { tainghe: '#22d3ee' }],
  ['thẻ NV', { the_nv: '#2563eb' }],
  ['bông hoa', { bong_hoa: '#f472b6' }],
  ['ngọc trai', { ngoc: 1 }],
  ['ghim vàng', { ghim_ao: '#facc15' }],
  ['băng đô', { bang_dau: '#ef4444' }],
  ['mic cài', { mic_cai: 1 }],
];

function _vpBuildVariants(baseGroups) {
  const catalog = [];
  const varEntries = [];
  const usedNames = new Set();
  for (let gi = 0; gi < baseGroups.length; gi++) {
    const grp = baseGroups[gi][0];
    const items = baseGroups[gi][1];
    const isRoyalGroup = grp.includes('CUNG ĐÌNH') || grp.includes('CỔ TRANG');
    for (let ii = 0; ii < items.length; ii++) {
      const [id, name, cfg, emo] = items[ii];
      const isF = !!cfg.nu;
      const isKid = !!cfg.be;
      usedNames.add(name);
      catalog.push({
        id,
        name,
        baseId: id,
        group: grp,
        gender: isF ? 'nu' : 'nam',
        outfit: cfg.do || 'nut',
        hair: cfg.toc || 'nam',
        isVariant: false,
        color: cfg.ao || '#2563eb',
        e: emo || 'n',
        cfg: { ...cfg },
      });
      const poolOut = isRoyalGroup ? _VP_OUTFITS_ROYAL : _VP_OUTFITS_MODERN;
      const poolHair = isRoyalGroup
        ? (isF ? _VP_HAIR_ROYAL_F : _VP_HAIR_ROYAL_M)
        : (isF ? _VP_HAIR_F : _VP_HAIR_M);

      for (let vi = 0; vi < 14; vi++) {
        const seed = gi * 97 + ii * 31 + vi * 7;
        const [pLabel, aoCol, quanCol, vienCol] = _VP_PALETTES[seed % _VP_PALETTES.length];
        const [doKey, doLabel] = poolOut[(vi + ii) % poolOut.length];
        let tocKey = poolHair[(vi * 3 + ii) % poolHair.length];
        if (cfg.toc === 'troc' && vi % 2 === 0) tocKey = 'troc';
        if (isKid && tocKey === 'hoi') tocKey = 'roi';
        const hairCol = cfg.rau ? '#cbd5e1' : _VP_HAIR_COLORS[(seed + vi) % _VP_HAIR_COLORS.length];
        const [accLabel, accObj] = _VP_ACCESSORIES[(vi + ii * 2) % _VP_ACCESSORIES.length];
        const vid = id + '__v' + (vi + 1);
        const vNameBase = name + ' · ' + doLabel + ' ' + pLabel;
        let vName = accLabel && vi % 2 === 1 ? (vNameBase + ' (' + accLabel + ')') : vNameBase;
        if (usedNames.has(vName)) vName = vNameBase + ' #' + (vi + 1);
        usedNames.add(vName);

        const vCfg = {
          ...cfg,
          ao: aoCol,
          quan: quanCol,
          vay: isF && (doKey === 'dam' || doKey === 'dong_phuc' || doKey === 'long') ? aoCol : (cfg.vay ? quanCol : undefined),
          vien: vienCol,
          so: '#f8fafc',
          td: vienCol,
          cavat: vienCol,
          mu_mau: aoCol,
          do: doKey,
          toc: tocKey,
          mau: hairCol,
          tay: doKey === 'dam' && cfg.tay0 ? 0 : aoCol,
          ...accObj,
        };
        if (doKey === 'yem_jean') vCfg.quan = '#2563eb';
        if (doKey === 'blouse') { vCfg.ao = '#f8fafc'; vCfg.tay = '#f8fafc'; }
        if (vCfg.khan) vCfg.khan = vienCol;
        if (vCfg.bong_hoa && !isF) delete vCfg.bong_hoa;
        if (vCfg.ngoc && !isF && !isRoyalGroup) delete vCfg.ngoc;

        varEntries.push([vid, vName, vCfg, emo || 'n']);
        catalog.push({
          id: vid,
          name: vName,
          baseId: id,
          group: grp,
          gender: isF ? 'nu' : 'nam',
          outfit: doKey,
          hair: tocKey,
          isVariant: true,
          color: vCfg.ao || '#2563eb',
          e: emo || 'n',
          cfg: vCfg,
        });
      }
    }
  }
  return { catalog, varEntries };
}
`;

// Read & extract the 71 base roles from tong_tai/kho.js safely via VM
const khoSrc = fs.readFileSync(KHO_PATH, 'utf8');
const sb = {
  AI: {
    chuno: { ao: '#c3283a', quan: '#1f1f26', toc: 'troc', do: 'hoa', bung: 1, xich: 1, kinhden: 1, rau2: 1 },
    me: { da: '#fbe9d6', ao: '#8c4f8f', quan: '#26222b', toc: 'bui', do: 'hoa', nu: 1 },
    colanh: { da: '#fdeee0', ao: '#f1b63a', quan: '#30354a', toc: 'non', do: 'nut', nu: 1 },
    ongtu: { da: '#f6dfc6', ao: '#7a5a3c', quan: '#3f352c', toc: 'hoi', do: 'nut', rau: 1 },
  },
  duong: () => {},
  co: () => {},
  elip: () => {},
  tocSau: () => {},
  tocTruoc: () => {},
  mat: () => {},
  nguoi: () => {},
};
vm.createContext(sb);
vm.runInContext(`${khoSrc}\n;globalThis.__BASE_KHO = KHO;`, sb);
const baseKho = sb.__BASE_KHO;
const allBaseGroups = [...baseKho, ...EXTRA_GROUPS];

// Run expander in Node to validate all 1,200+ characters
const expSb = {};
vm.createContext(expSb);
vm.runInContext(`${EXPANDER_SRC}\n;globalThis.__RES = _vpBuildVariants(${JSON.stringify(allBaseGroups)});`, expSb);
const { catalog, varEntries } = expSb.__RES;

const seenIds = new Set();
const seenNames = new Set();
for (const c of catalog) {
  if (!c.id || !/^[a-z0-9_]+$/.test(c.id)) fail(`Invalid character id: ${c.id}`);
  if (seenIds.has(c.id)) fail(`Duplicate character id: ${c.id}`);
  seenIds.add(c.id);
  if (seenNames.has(c.name)) fail(`Duplicate character name: ${c.name}`);
  seenNames.add(c.name);
  if (CJK_RE.test(c.name) || CJK_RE.test(c.group)) fail(`CJK found in ${c.id}: ${c.name}`);
}

const baseCount = catalog.filter((x) => !x.isVariant).length;
if (baseCount < 80) fail(`Expected >= 80 base roles, got ${baseCount}`);
if (catalog.length < 1200) fail(`Expected >= 1200 total characters, got ${catalog.length}`);

// Generate shared/character_data.js (compact runtime expander)
const jsOut = `// AUTO-GENERATED by scripts/build_characters.mjs — do not edit manually.
// Expands 80 Vietnamese base archetypes x 15 style/outfit/hair/accessory variants = ${catalog.length} unique characters.
(function (root) {
  'use strict';
  const EXTRA_GROUPS = ${JSON.stringify(EXTRA_GROUPS)};
${EXPANDER_SRC}
  const baseGroups = (typeof KHO !== 'undefined' && Array.isArray(KHO))
    ? [...KHO, ...EXTRA_GROUPS]
    : EXTRA_GROUPS;
  const { catalog, varEntries } = _vpBuildVariants(baseGroups);

  // Register 9 new base archetypes & all 1,120+ variants into AI and KHO
  if (typeof AI !== 'undefined') {
    for (const [, L] of EXTRA_GROUPS) {
      for (const [ma, ten, c, e] of L) {
        AI[ma] = { da: '#fdf3e6', giay: '#17171c', ...c, ten, e };
        if (AI[ma].tay === undefined) AI[ma].tay = c.tay0 ? 0 : c.ao;
      }
    }
    for (const [ma, ten, c, e] of varEntries) {
      AI[ma] = { da: '#fdf3e6', giay: '#17171c', ...c, ten, e };
      if (AI[ma].tay === undefined) AI[ma].tay = c.tay0 ? 0 : c.ao;
    }
  }
  if (typeof KHO !== 'undefined' && Array.isArray(KHO)) {
    for (const grp of EXTRA_GROUPS) KHO.push(grp);
    KHO.push(['BIẾN THỂ PHONG CÁCH (${varEntries.length})', varEntries]);
  }
  root.VP_CHARACTERS = catalog;
  root.VP_CHARACTER_GROUPS = baseGroups.map(([g]) => g);
})(typeof window !== 'undefined' ? window : globalThis);
`;

// Generate compact web/src/data/characterCatalog.ts (runtime expansion for small bundle size!)
const slimBaseGroups = allBaseGroups.map(([g, L]) => [
  g,
  L.map(([id, name, cfg, emo]) => [
    id,
    name,
    {
      nu: cfg.nu ? 1 : undefined,
      be: cfg.be ? 1 : undefined,
      rau: cfg.rau ? 1 : undefined,
      ao: cfg.ao,
      toc: cfg.toc,
      do: cfg.do,
    },
    emo || 'n',
  ]),
]);

const tsOut = `// AUTO-GENERATED by scripts/build_characters.mjs — do not edit manually.
// ${baseCount} base Vietnamese archetypes x 15 style variants = ${catalog.length} unique characters.

export interface CharacterItem {
  id: string;
  name: string;
  baseId: string;
  group: string;
  gender: 'nam' | 'nu';
  outfit: string;
  hair: string;
  isVariant: boolean;
  color: string;
  e: string;
}

const BASE_GROUPS_RAW: [string, [string, string, { nu?: number; be?: number; rau?: number; ao?: string; toc?: string; do?: string }, string][]][] = ${JSON.stringify(slimBaseGroups)};

${EXPANDER_SRC.replace('const _VP_PALETTES', 'const _VP_PALETTES: [string, string, string, string][]')
  .replace('const _VP_OUTFITS_MODERN', 'const _VP_OUTFITS_MODERN: [string, string][]')
  .replace('const _VP_OUTFITS_ROYAL', 'const _VP_OUTFITS_ROYAL: [string, string][]')
  .replace('const _VP_ACCESSORIES', 'const _VP_ACCESSORIES: [string, Record<string, unknown>][]')
  .replace('function _vpBuildVariants(baseGroups) {', 'function _vpBuildVariants(baseGroups: typeof BASE_GROUPS_RAW) {')
  .replace('const catalog = [];', 'const catalog: CharacterItem[] = [];')
  .replace('const varEntries = [];', 'const varEntries: unknown[] = [];')
  .replace('const usedNames = new Set();', 'const usedNames = new Set<string>();')
  .replace(/const vCfg = \{[\s\S]*?if \(vCfg\.ngoc[\s\S]*?delete vCfg\.ngoc;/, 'const vCfg: Record<string, unknown> = { ao: aoCol, do: doKey, toc: tocKey };')
  .replace('cfg: { ...cfg },', '')
  .replace('cfg: vCfg,', '')
  .replace("e: emo || 'n',", "e: emo || 'n',")
  .replace("varEntries.push([vid, vName, vCfg, emo || 'n']);", 'varEntries.push(vid);')
  .replace("color: vCfg.ao || '#2563eb',", "color: String(vCfg.ao || '#2563eb'),")
}

const _BUILT = _vpBuildVariants(BASE_GROUPS_RAW);

export const CHARACTER_CATALOG: CharacterItem[] = _BUILT.catalog;
export const BASE_CHARACTERS: CharacterItem[] = CHARACTER_CATALOG.filter((c) => !c.isVariant);
export const CHARACTER_GROUPS: string[] = BASE_GROUPS_RAW.map(([g]) => g);
export const TOTAL_CHARACTERS = CHARACTER_CATALOG.length;
export const TOTAL_BASE_CHARACTERS = BASE_CHARACTERS.length;

export const OUTFIT_LABELS: Record<string, string> = {
  vest: 'Vest',
  vestmo: 'Blazer mở',
  vestno: 'Vest nơ',
  aodai: 'Áo dài',
  ao_ba_ba: 'Áo bà ba',
  so_mi: 'Sơ mi',
  ao_khoac: 'Áo khoác',
  ao_len: 'Áo len',
  the_thao: 'Thể thao',
  dong_phuc: 'Đồng phục',
  yem_jean: 'Yếm jean',
  ao_choang_sang: 'Áo choàng dạ',
  hoodie: 'Hoodie',
  blouse: 'Blouse',
  tapde: 'Tạp dề',
  dam: 'Đầm/Váy',
  long: 'Áo lông',
  linh: 'Quân phục',
  dai: 'Trường sam',
  nut: 'Áo nút',
  hoa: 'Áo hoa',
  baloo: 'Ba lỗ',
};

export const HAIR_LABELS: Record<string, string> = {
  side_part: 'Rẽ ngôi',
  nguoc: 'Vuốt ngược',
  vuot: 'Vuốt dựng',
  roi: 'Rối năng động',
  nam: 'Ngắn cổ điển',
  cua: 'Đầu cua',
  hoi: 'Hói quý ông',
  troc: 'Trọc',
  dai: 'Dài mượt',
  xoan: 'Xoăn sóng',
  xoan_ngan: 'Xoăn ngắn',
  layer: 'Tỉa layer',
  bob: 'Tóc bob',
  duoi: 'Đuôi ngựa',
  bui: 'Búi cổ điển',
  bui_cao: 'Búi cao',
  tet_sam: 'Tết bím',
  haibim: 'Hai bím',
  haibui: 'Hai búi',
  khan_dong: 'Khăn đóng',
  non: 'Nón lá',
  mu: 'Mũ lưỡi trai CA',
  mu_luoi_trai: 'Mũ lưỡi trai',
  mu_len: 'Mũ len',
  mu_noi: 'Mũ nồi',
  mu_bep: 'Mũ đầu bếp',
  mu_pc: 'Mũ cơ trưởng',
  trum: 'Trùm đầu',
};
`;

if (CHECK_ONLY) {
  const norm = (s) => s.replace(/\r\n/g, '\n');
  const curJs = fs.existsSync(OUT_JS) ? norm(fs.readFileSync(OUT_JS, 'utf8')) : '';
  const curTs = fs.existsSync(OUT_TS) ? norm(fs.readFileSync(OUT_TS, 'utf8')) : '';
  if (curJs !== norm(jsOut)) fail('shared/character_data.js is out of sync — run node scripts/build_characters.mjs');
  if (curTs !== norm(tsOut)) fail('web/src/data/characterCatalog.ts is out of sync — run node scripts/build_characters.mjs');
  console.log(`[build_characters] OK — ${catalog.length} characters (${baseCount} base x 15 variants, ${allBaseGroups.length} groups)`);
} else {
  fs.writeFileSync(OUT_JS, jsOut, 'utf8');
  fs.writeFileSync(OUT_TS, tsOut, 'utf8');
  console.log(`[build_characters] WROTE shared/character_data.js & web/src/data/characterCatalog.ts — ${catalog.length} characters (${baseCount} base x 15 variants, ${allBaseGroups.length} groups)`);
}
