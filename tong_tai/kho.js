// KHO NHÂN VẬT: thêm kiểu tóc, trang phục, nét mặt và danh sách vai. Nạp sau nhan_vat.js
const KHO = [
  ['HIỆN ĐẠI · NAM', [
    ['tong_tai', 'Tổng tài', { ao: '#23283a', quan: '#1b1f2d', toc: 'nguoc', do: 'vest', cavat: '#7a1622', ghim_ao: '#facc15' }, 'lanh'],
    ['thieu_gia', 'Thiếu gia ăn chơi', { ao: '#f3efe6', quan: '#e4ddcf', toc: 'roi', mau: '#c98a3a', do: 'vestmo', so: '#c3283a', giay: '#6b3d22' }, 'vua'],
    ['chang_re', 'Chàng rể bị khinh', { ao: '#8fa3b8', quan: '#4a5160', toc: 'nam', mau: '#2a2320', do: 'tapde', td: '#d9b36a' }, 'thuong'],
    ['tro_ly', 'Trợ lý', { ao: '#7d8798', quan: '#4a5160', toc: 'nam', do: 'vest', cavat: '#2f62b0', kinh: 1, the_nv: '#2f62b0' }, 'n'],
    ['ve_si', 'Vệ sĩ', { ao: '#17171c', quan: '#111116', toc: 'cua', do: 'vest', cavat: '#17171c', kinhden: 1, tai: 1, to: 1.14 }, 'lanh'],
    ['quan_gia', 'Quản gia', { ao: '#2b2b33', quan: '#1c1c22', toc: 'nguoc', mau: '#a9a59d', do: 'vestno', gang: '#fff', ria: '#a9a59d' }, 'n'],
    ['lao_gia', 'Lão gia chủ tịch', { da: '#f6dfc6', ao: '#2b2628', quan: '#1f1b1d', toc: 'hoi', do: 'vest', cavat: '#8b1e24', rau: 1, gay: 1 }, 'gian'],
    ['bac_si', 'Bác sĩ', { ao: '#fbfbf8', quan: '#4a5a6c', toc: 'nam', do: 'blouse', kinh: 1 }, 'n'],
    ['dai_ca', 'Đại ca xã hội', { ...AI.chuno, bung: 1.32 }, 'gian'],
  ]],
  ['SINH VIÊN & ĐỜI THƯỜNG VIỆT NAM', [
    ['dhs_nam', 'Sinh viên nam', { ao: '#e07b39', quan: '#3f5680', toc: 'roi', mau: '#231d1b', do: 'hoodie', balo: '#2f6f73', giay: '#f4f4f0' }, 'n'],
    ['dhs_nu', 'Sinh viên nữ', { nu: 1, ao: '#f2c14e', quan: '#4f6fa3', toc: 'duoi', do: 'hoodie', balo: '#c65b6b', giay: '#f4f4f0' }, 'n'],
    ['dhs_nam_nha', 'Sinh viên nam ở nhà', { ao: '#e07b39', quan: '#3f5680', toc: 'roi', mau: '#231d1b', do: 'hoodie', giay: '#f4f4f0' }, 'n'],
    ['dhs_nu_nha', 'Sinh viên nữ ở nhà', { nu: 1, ao: '#f2c14e', quan: '#4f6fa3', toc: 'duoi', do: 'hoodie', giay: '#f4f4f0' }, 'n'],
    ['ban_cung_phong', 'Bạn cùng phòng', { ao: '#5b8f6a', quan: '#4a4a55', toc: 'cua', do: 'hoodie', giay: '#f4f4f0' }, 'cuoi'],
    ['tu_van_vien', 'Chuyên viên tư vấn', { ao: '#24458c', quan: '#1f2b44', toc: 'nguoc', do: 'vest', cavat: '#c8202c' }, 'cuoi'],
    ['chu_quan', 'Chủ quán phở Việt', { ao: '#f3efe6', quan: '#3a3a42', toc: 'nguoc', mau: '#4b4643', do: 'tapde', td: '#c0392b', bung: 1.18, da: '#f8e3cb' }, 'gian'],
    ['bo_que', 'Bố quê', { da: '#efcfa8', ao: '#8b9a7a', quan: '#4a4338', toc: 'nam', mau: '#8d8780', do: 'nut', giay: '#7a4a2a' }, 'thuong'],
  ]],
  ['HIỆN ĐẠI · NỮ', [
    ['nu_ngheo', 'Nữ chính nghèo', { nu: 1, ao: '#a9c3d8', quan: '#4f6fa3', toc: 'duoi', do: 'nut', giay: '#f4f4f0' }, 'thuong'],
    ['nu_lot_xac', 'Nữ chính lột xác', { nu: 1, son: '#c8202c', ao: '#b3162a', vay: '#b3162a', toc: 'xoan', mau: '#2a1a18', do: 'dam', tay0: 1, khuyen: '#ffd24a', giay: '#b3162a' }, 'vua'],
    ['tra_xanh', 'Nữ phụ trà xanh', { nu: 1, son: '#e0607a', ao: '#f7c1d3', vay: '#f7c1d3', toc: 'dai', mau: '#5a3826', do: 'dam', no: '#fff', giay: '#fff' }, 'khoc'],
    ['nu_tong_tai', 'Nữ tổng tài', { nu: 1, son: '#b3162a', ao: '#f4f1ea', quan: '#f0ece2', toc: 'bob', do: 'vestmo', so: '#22222a', giay: '#17171c', khuyen: '#dfe6ee', ghim_ao: '#facc15' }, 'lanh'],
    ['me_chong', 'Mẹ chồng phu nhân', { nu: 1, son: '#a3122a', da: '#fbe9d6', ao: '#3b2a55', vay: '#3b2a55', toc: 'bui', mau: '#2b2226', do: 'long', ngoc: 1, khuyen: '#f1eee8', giay: '#1c1c22' }, 'gian'],
    ['co_dau', 'Cô dâu', { nu: 1, son: '#d3405a', ao: '#ffffff', vay: '#ffffff', toc: 'dai', do: 'dam', tay0: 1, voan: 1, xoe: 1, ngoc: 1 }, 'cuoi'],
    ['bao_mau', 'Bảo mẫu', { nu: 1, ao: '#5f7fa8', vay: '#5f7fa8', toc: 'bui', do: 'tapde', td: '#fff', giay: '#222' }, 'n'],
    ['y_ta', 'Y tá', { nu: 1, ao: '#cfe8f2', quan: '#cfe8f2', toc: 'bob', mau: '#3b2a24', do: 'nut', muyta: 1, giay: '#fff' }, 'ngo'],
    ['me_que', 'Mẹ quê', { ...AI.me }, 'cuoi'],
  ]],
  ['TRẺ EM · CAO THỦ', [
    ['be_trai', 'Bé trai thiên tài', { be: .72, ao: '#2f4a7a', quan: '#8a6a45', toc: 'nam', do: 'vest', cavat: '#c8202c' }, 'vua'],
    ['be_gai', 'Bé gái', { be: .7, nu: 1, ao: '#f6c84a', vay: '#f6c84a', toc: 'haibim', do: 'dam', xoe: 1, giay: '#e0607a' }, 'yeu'],
    ['than_y', 'Thầy thuốc Đông y', { ao: '#f4f1ea', quan: '#334155', toc: 'nguoc', do: 'blouse', gio: 1, giay: '#3b332f' }, 'vua'],
    ['su_phu', 'Thầy cố vấn', { da: '#f6dfc6', ao: '#334155', quan: '#f1f5f9', vien: '#d97706', toc: 'hoi', mau: '#e9e5dd', do: 'aodai', rau: 1, giay: '#292524' }, 'cuoi'],
    ['chien_than', 'Chiến thần', { ao: '#3d4a37', quan: '#2f3a2b', toc: 'cua', do: 'linh', choang: '#1d231b', seo: 1, giay: '#17130f', to: 1.1 }, 'lanh'],
    ['sat_thu', 'Sát thủ', { ao: '#1c1c22', quan: '#17171c', toc: 'trum', do: 'dai', khau: 1, giay: '#111' }, 'gian'],
    ['bao_ve', 'Bảo vệ', { ao: '#7fa8cf', quan: '#26365a', toc: 'mu', do: 'nut', bung: 1.15 }, 'ngo'],
    ['co_hang_xom', 'Cô hàng xóm', { ...AI.colanh }, 'ngo'],
    ['ong_hang_xom', 'Ông hàng xóm', { ...AI.ongtu }, 'ngo'],
  ]],
  ['TRUYỀN THỐNG & NGHỀ NGHIỆP VIỆT NAM', [
    ['ao_dai_nam', 'Áo dài nam Việt Nam', { ao: '#1e3a8a', quan: '#f8fafc', vien: '#facc15', toc: 'khan_dong', do: 'aodai', theu: '#facc15', giay: '#1e1b18' }, 'vua'],
    ['ao_dai_nu', 'Áo dài nữ Việt Nam', { nu: 1, son: '#d3222f', ao: '#dc2626', quan: '#f8fafc', vien: '#fde047', toc: 'dai', do: 'aodai', theu: '#fde047', khuyen: '#fde047', giay: '#b91c1c' }, 'cuoi'],
    ['ao_dai_trang', 'Nữ sinh áo dài trắng', { nu: 1, son: '#e0607a', ao: '#ffffff', quan: '#ffffff', vien: '#e2e8f0', toc: 'dai', do: 'aodai', giay: '#334155' }, 'cuoi'],
    ['co_gai_non_la', 'Cô gái nón lá Việt Nam', { nu: 1, son: '#d3405a', ao: '#f472b6', quan: '#ffffff', vien: '#fbcfe8', toc: 'non', do: 'aodai', giay: '#475569' }, 'cuoi'],
    ['doanh_nhan_nu', 'Doanh nhân áo dài gấm', { nu: 1, son: '#b3162a', ao: '#0f766e', quan: '#f8fafc', vien: '#fbbf24', toc: 'bui', do: 'aodai', ngoc: 1, theu: '#fbbf24', giay: '#1c1c22' }, 'lanh'],
    ['cong_an', 'Cảnh sát / Công an', { ao: '#4d6b3c', quan: '#3d5630', toc: 'mu', do: 'linh', to: 1.08, giay: '#17130f' }, 'lanh'],
    ['tham_phan', 'Thẩm phán', { ao: '#18181b', quan: '#09090b', toc: 'nguoc', do: 'vest', cavat: '#991b1b', kinh: 1 }, 'lanh'],
    ['tai_xe', 'Tài xế công nghệ', { ao: '#16a34a', quan: '#1f2937', toc: 'mu', do: 'nut', giay: '#f4f4f0' }, 'cuoi'],
    ['nong_dan', 'Nông dân Việt Nam', { da: '#efcfa8', ao: '#7c5c3e', quan: '#292524', toc: 'non', do: 'nut', giay: '#57534e' }, 'cuoi'],
  ]],
  ['KINH DOANH · CÔNG NGHỆ · ĐỜI SỐNG', [
    ['ceo_cong_nghe', 'CEO Công nghệ', { ao: '#1e293b', quan: '#0f172a', toc: 'nguoc', do: 'vestmo', so: '#38bdf8', kinh: 1, mic_cai: 1, the_nv: '#38bdf8', ghim_ao: '#38bdf8' }, 'lanh'],
    ['mc_ban_tin', 'MC Bản tin', { nu: 1, son: '#d3405a', ao: '#1d4ed8', vay: '#1d4ed8', toc: 'bob', do: 'vestmo', so: '#fff', giay: '#1e293b', mic_cai: 1, the_nv: '#2563eb' }, 'cuoi'],
    ['chuyen_gia_tai_chinh', 'Chuyên gia tài chính', { ao: '#0f4c5c', quan: '#1f2937', toc: 'nam', do: 'vest', cavat: '#f59e0b', kinh: 1, ghim_ao: '#facc15' }, 'vua'],
    ['streamer', 'Streamer / Reviewer', { ao: '#7c3aed', quan: '#1f2937', toc: 'roi', mau: '#312e81', do: 'hoodie', giay: '#f4f4f0', tainghe: '#22d3ee' }, 'cuoi'],
    ['hlv_gym', 'HLV Gym', { ao: '#ef4444', quan: '#111827', toc: 'cua', do: 'nut', to: 1.12, giay: '#fff', bang_dau: '#ef4444', coi_co: 1 }, 'vua'],
    ['luat_su', 'Luật sư', { ao: '#18181b', quan: '#18181b', toc: 'nguoc', do: 'vest', cavat: '#3f3f46', kinh: 1 }, 'lanh'],
    ['nha_khoa_hoc', 'Nhà khoa học', { ao: '#f8fafc', quan: '#475569', toc: 'nam', mau: '#64748b', do: 'blouse', kinh_tron: 1, the_nv: '#0284c7' }, 'ngo'],
    ['dau_bep', 'Đầu bếp trưởng', { ao: '#ffffff', quan: '#1f2937', toc: 'mu_bep', do: 'tapde', td: '#b91c1c', khan: '#b91c1c', bung: 1.1 }, 'cuoi'],
  ]],
  ['SÁNG TẠO · TRUYỀN THÔNG · CHUYÊN GIA', [
    ['nha_dau_tu', 'Nhà đầu tư', { ao: '#0f172a', quan: '#090d16', toc: 'nguoc', mau: '#3f3a36', do: 'vest', cavat: '#d97706', kinh: 1, ghim_ao: '#facc15' }, 'vua'],
    ['co_giao_tre', 'Cô giáo trẻ', { nu: 1, son: '#e0607a', ao: '#f4f0e8', vay: '#2d4a6e', toc: 'dai', do: 'nut', kinh: 1, khan: '#3b82f6', giay: '#334155' }, 'cuoi'],
    ['ky_su_ai', 'Kỹ sư AI', { ao: '#0284c7', quan: '#1e293b', toc: 'roi', do: 'hoodie', kinh_tron: 1, tainghe: '#38bdf8', the_nv: '#0ea5e9', giay: '#f4f4f0' }, 'n'],
    ['bac_si_tam_ly', 'Chuyên gia tâm lý', { nu: 1, son: '#c95a6e', ao: '#d8f3dc', vay: '#2d6a4f', toc: 'bob', do: 'vestmo', so: '#ffffff', kinh_tron: 1, khan: '#10b981' }, 'cuoi'],
    ['ca_si', 'Ca sĩ thần tượng', { nu: 1, son: '#e11d48', ao: '#ec4899', vay: '#be185d', toc: 'xoan', mau: '#6d28d9', do: 'dam', tay0: 1, khuyen: '#fde047', giay: '#ec4899', mic_tai: 1, sao_ao: 1 }, 'cuoi'],
    ['nha_thiet_ke', 'Nhà thiết kế', { nu: 1, son: '#be123c', ao: '#111827', quan: '#1f2937', toc: 'bui', do: 'vestmo', so: '#f59e0b', khuyen: '#fbbf24', khan: '#f59e0b', kinh_tron: 1 }, 'vua'],
    ['nha_bao', 'Phóng viên điều tra', { ao: '#78350f', quan: '#292524', toc: 'nam', do: 'vestmo', so: '#f5f5f4', kinh: 1, the_nv: '#dc2626', mic_cai: 1 }, 'lanh'],
    ['phi_cong', 'Cơ trưởng phi công', { ao: '#172554', quan: '#0f172a', toc: 'mu_pc', do: 'vest', cavat: '#facc15', cau_vai: 1, to: 1.06 }, 'lanh'],
    ['kien_truc_su', 'Kiến trúc sư', { ao: '#334155', quan: '#1e293b', toc: 'nguoc', do: 'vestmo', so: '#e2e8f0', kinh_tron: 1, the_nv: '#475569' }, 'n'],
    ['chu_shop', 'Chủ shop thời trang', { nu: 1, son: '#e11d48', ao: '#fb923c', vay: '#ea580c', toc: 'duoi', do: 'dam', no: '#ffffff', khan: '#fb7185', giay: '#1e293b' }, 'cuoi'],
  ]],
  ['CUNG ĐÌNH & CỔ TRANG ĐẠI VIỆT', [
    ['hoang_de', 'Hoàng đế', { ao: '#d99b1c', quan: '#991b1b', vien: '#fef08a', toc: 'khan_dong', do: 'aodai', theu: '#fef08a', ghim_ao: '#fde047', giay: '#1c1917' }, 'lanh'],
    ['hoang_hau', 'Hoàng hậu', { nu: 1, son: '#b91c1c', ao: '#b91c1c', quan: '#fef2f2', vien: '#facc15', toc: 'bui', do: 'aodai', theu: '#facc15', ngoc: 1, khuyen: '#fde047', giay: '#7f1d1d' }, 'vua'],
    ['vuong_gia', 'Vương gia lạnh lùng', { ao: '#1e293b', quan: '#0f172a', vien: '#cbd5e1', toc: 'khan_dong', do: 'aodai', theu: '#e2e8f0', ghim_ao: '#e2e8f0', giay: '#0f172a' }, 'lanh'],
    ['tieu_thu', 'Tiểu thư xuyên không', { nu: 1, son: '#e11d48', ao: '#fbcfe8', quan: '#ffffff', vien: '#f472b6', toc: 'dai', do: 'aodai', khuyen: '#fde047', giay: '#be185d' }, 'cuoi'],
    ['quy_phi', 'Quý phi độc ác', { nu: 1, son: '#9f1239', ao: '#581c87', quan: '#faf5ff', vien: '#fbbf24', toc: 'xoan', do: 'aodai', theu: '#fbbf24', ngoc: 1, khuyen: '#facc15', giay: '#3b0764' }, 'vua'],
    ['thai_tu', 'Thái tử', { ao: '#0369a1', quan: '#f0f9ff', vien: '#fde047', toc: 'khan_dong', do: 'aodai', theu: '#fde047', giay: '#0c4a6e' }, 'vua'],
    ['cung_nu', 'Cung nữ / Thị nữ', { nu: 1, son: '#e0607a', ao: '#6ee7b7', quan: '#ffffff', vien: '#ecfdf5', toc: 'haibim', do: 'aodai', giay: '#065f46' }, 'n'],
    ['thai_giam', 'Thái giám / Quan hầu', { ao: '#475569', quan: '#1e293b', vien: '#94a3b8', toc: 'khan_dong', do: 'aodai', giay: '#1e293b' }, 'ngo'],
    ['tuong_quan', 'Tướng quân / Thị vệ', { ao: '#7f1d1d', quan: '#292524', toc: 'cua', do: 'linh', choang: '#1c1917', to: 1.1, giay: '#17130f' }, 'lanh'],
  ]],
];
KHO.forEach(([, L]) => L.forEach(([ma, ten, c, e]) => { AI[ma] = { da: '#fdf3e6', giay: '#17171c', ...c, ten, e }; if (AI[ma].tay === undefined) AI[ma].tay = c.tay0 ? 0 : c.do === 'tapde' ? c.ao : c.ao; }));

const _ts = tocSau, _tt = tocTruoc, _mat = mat, _ng = nguoi;
const M = (c, d) => c.mau || d;
tocSau = function (g, k, c = {}) {
  _ts(g, k); const m = M(c, '#211a18');
  if (c.voan) duong(g, 'M-120 -90C-190 40 -200 250 -170 330L170 330C200 250 190 40 120 -90Z', 'rgba(255,255,255,.78)', 6);
  if (k === 'dai' || k === 'co_nu') duong(g, 'M-126 -40C-160 70 -150 170 -126 222L126 222C150 170 160 70 126 -40Z', m, 7);
  if (k === 'xoan') duong(g, 'M-122 -40C-176 0 -150 40 -168 80C-184 120 -146 140 -160 180C-150 214 -110 206 -92 190L92 190C110 206 150 214 160 180C146 140 184 120 168 80C150 40 176 0 122 -40Z', m, 7);
  if (k === 'duoi') duong(g, 'M-90 -100C-190 -130 -214 -20 -186 70C-172 30 -150 0 -112 -30Z', m, 7);
  if (k === 'bob' || k === 'phuong') duong(g, 'M-124 -40C-152 40 -146 90 -122 112L122 112C146 90 152 40 124 -40Z', m, 7);
  if (k === 'haibim') [-1, 1].forEach(s => { duong(g, `M${s * 112} -20C${s * 176} 10 ${s * 170} 80 ${s * 150} 130C${s * 128} 110 ${s * 116} 60 ${s * 104} 20Z`, m, 7); elip(g, s * 134, 0, 13, 13, '#e0607a', 5); });
  if (k === 'haibui') [-1, 1].forEach(s => elip(g, s * 84, -132, 38, 38, m, 7));
  if (k === 'bui_cao') elip(g, 0, -158, 46, 40, m, 7);
  if (k === 'tet_sam') { duong(g, 'M-118 -20C-150 50 -142 150 -108 214L-78 214C-104 146 -110 56 -96 -14Z', m, 7); for (let y = 36; y <= 186; y += 30) elip(g, -110 + Math.sin(y * 0.04) * 8, y, 22, 16, m, 5); elip(g, -104, 208, 12, 12, '#f43f5e', 3); }
  if (k === 'layer') duong(g, 'M-130 -36C-156 54 -146 140 -116 198L-84 180L-56 196L0 182L56 196L84 180L116 198C146 140 156 54 130 -36Z', m, 7);
  if (k === 'xoan_ngan') duong(g, 'M-128 -36C-164 4 -148 48 -162 82C-154 114 -120 120 -104 106L104 106C120 120 154 114 162 82C148 48 164 4 128 -36Z', m, 7);
  if (k === 'trum') duong(g, 'M-150 110C-184 -110 -80 -176 0 -186C80 -176 184 -110 150 110Z', '#2a2a32', 8);
};
const maiNu = (g, m) => { duong(g, 'M-130 14C-150 -104 -80 -150 0 -146C82 -148 150 -104 130 14C120 -26 92 -60 34 -100C4 -64 -78 -52 -106 -34C-118 -18 -122 0 -130 14Z', m, 6); co(g, -76, -92, -36, -122, 16, -122, 6, 'rgba(255,255,255,.28)'); };
tocTruoc = function (g, k, c = {}) {
  const m = M(c, '#211a18'); if (['vuot', 'bui', 'hoi', 'troc', 'non'].includes(k)) { _tt(g, k); }
  if (k === 'nam') { if (c.mau) { duong(g, 'M-130 6C-150 -110 -80 -152 4 -148C92 -148 146 -100 128 6C118 -10 112 -34 108 -52L-100 -50C-112 -32 -118 -12 -130 6Z', m, 6); co(g, -60, -48, -40, -80, -16, -100, 6, '#6d5f57'); co(g, 30, -50, 48, -78, 66, -92, 6, '#6d5f57'); } else _tt(g, k); }
  if (k === 'nguoc') { duong(g, 'M-128 -6C-146 -120 -70 -164 10 -160C92 -160 146 -110 128 -6C118 -44 100 -84 70 -98C20 -84 -50 -84 -86 -92C-104 -72 -118 -40 -128 -6Z', m, 6);[-70, -30, 12, 52].forEach(x => co(g, x, -92, x - 8, -126, x + 14, -150, 5, 'rgba(255,255,255,.3)')); }
  if (k === 'roi') { duong(g, 'M-130 0C-160 -100 -96 -150 -60 -146C-50 -176 -10 -180 4 -158C34 -182 74 -168 74 -146C130 -140 150 -70 128 -4C112 -20 110 -44 98 -60C86 -46 70 -46 58 -72C44 -48 14 -44 -4 -74C-20 -44 -50 -40 -62 -66C-80 -40 -104 -42 -110 -20Z', m, 6); co(g, -60, -110, -30, -134, 0, -128, 6, 'rgba(255,255,255,.4)'); }
  if (k === 'cua') { duong(g, 'M-124 -26C-126 -108 -66 -138 0 -138C70 -138 126 -108 122 -26C112 -70 80 -96 0 -98C-80 -96 -112 -70 -124 -26Z', m, 6); }
  if (k === 'side_part') { duong(g, 'M-130 4C-148 -114 -72 -156 12 -152C98 -150 148 -102 128 6C116 -36 92 -72 50 -86C2 -64 -48 -52 -106 -38C-118 -20 -122 -6 -130 4Z', m, 6); co(g, -46, -138, -28, -96, -18, -62, 5, 'rgba(255,255,255,0.34)'); co(g, 10, -110, 52, -108, 92, -78, 5, 'rgba(255,255,255,0.22)'); }
  if (['dai', 'xoan', 'xoan_ngan', 'layer', 'duoi', 'haibim', 'haibui', 'bui_cao', 'tet_sam', 'co_nu', 'phuong'].includes(k)) maiNu(g, m);
  if (k === 'bui_cao') { elip(g, 0, -152, 42, 34, m, 7); co(g, -30, -140, 0, -132, 30, -140, 5, c.vien || '#f43f5e'); }
  if (k === 'mu_luoi_trai') { const hm = c.mu_mau || c.ao || '#dc2626'; duong(g, 'M-124 -20C-126 -62 -110 -82 -96 -88L96 -88C110 -82 126 -62 124 -20L108 -70L-108 -70Z', m, 5); duong(g, 'M-122 -76Q-124 -168 0 -170Q124 -168 122 -76Z', hm, 7); co(g, -54, -84, -36, -144, 0, -168, 4, 'rgba(0,0,0,0.22)'); co(g, 54, -84, 36, -144, 0, -168, 4, 'rgba(0,0,0,0.22)'); duong(g, 'M-112 -80Q36 -104 162 -56Q92 -42 -112 -64Z', hm, 6); elip(g, 0, -168, 8, 6, '#fff', 3); }
  if (k === 'mu_len') { const hm = c.mu_mau || '#e11d48'; duong(g, 'M-124 -20C-124 -58 -108 -74 -92 -80L92 -80C108 -74 124 -58 124 -20L106 -68L-106 -68Z', m, 5); duong(g, 'M-118 -72Q-122 -184 0 -184Q122 -184 118 -72Z', hm, 7); elip(g, 0, -196, 26, 26, '#fef3c7', 5); duong(g, 'M-128 -68Q0 -92 128 -68L124 -42Q0 -64 -124 -42Z', '#fef3c7', 6); for (let x = -96; x <= 96; x += 24) co(g, x, -68, x, -56, x, -44, 3, 'rgba(0,0,0,0.2)'); }
  if (k === 'mu_noi') { const hm = c.mu_mau || '#7c2d12'; maiNu(g, m); duong(g, 'M-136 -96C-152 -156 -44 -184 44 -168C136 -152 162 -100 120 -68Q0 -106 -136 -96Z', hm, 7); elip(g, 18, -166, 8, 12, hm, 4); co(g, -96, -104, 0, -124, 96, -88, 4, 'rgba(255,255,255,0.24)'); }
  if (k === 'bob') { duong(g, 'M-132 60C-156 -100 -84 -150 0 -146C84 -150 156 -100 132 60C116 40 112 0 104 -46L-100 -46C-112 0 -116 40 -132 60Z', m, 6);[-54, -10, 40].forEach(x => co(g, x, -46, x + 4, -74, x + 14, -96, 5, 'rgba(255,255,255,.25)')); }
  if (k === 'khan_dong' || k === 'vua' || k === 'mu_quan' || k === 'mu_tru') { // Khăn đóng truyền thống Việt Nam
    const km = c.ao && c.ao !== '#ffffff' ? c.ao : '#1e3a8a';
    const v = c.vien || '#facc15';
    duong(g, 'M-124 -18C-126 -62 -106 -86 -88 -94L88 -94C106 -86 126 -62 124 -18L106 -68L-106 -68Z', m, 5);
    duong(g, 'M-130 -68Q0 -174 130 -68L116 -46Q0 -72 -116 -46Z', km, 7);
    co(g, -118, -64, 0, -124, 118, -64, 7, v);
    co(g, -102, -88, 0, -138, 102, -88, 5, 'rgba(255,255,255,0.28)');
    co(g, -82, -110, 0, -148, 82, -110, 4, 'rgba(0,0,0,0.25)');
    elip(g, 0, -100, 12, 12, v, 4);
  }
  if (k === 'bui_nam' || k === 'dai_nam') { duong(g, 'M-128 -6C-146 -120 -70 -164 10 -160C92 -160 146 -110 128 -6C118 -44 100 -84 70 -98C20 -84 -50 -84 -86 -92C-104 -72 -118 -40 -128 -6Z', m, 6); }
  if (k === 'co_nu' || k === 'haibui' || k === 'phuong') maiNu(g, m);
  if (k === 'trum') duong(g, 'M-134 60C-160 -96 -80 -158 0 -162C80 -158 160 -96 134 60C120 -40 90 -78 0 -84C-90 -78 -120 -40 -134 60Z', '#2a2a32', 8);
  if (k === 'mu') { duong(g, 'M-124 -20C-124 -60 -112 -78 -100 -84L100 -84C112 -78 124 -60 124 -20L108 -70L-108 -70Z', '#2a2320', 5); duong(g, 'M-122 -74Q-128 -160 0 -166Q128 -160 122 -74Z', '#26365a', 7); duong(g, 'M-116 -78Q20 -104 150 -62Q90 -50 -116 -62Z', '#17203a', 6); elip(g, 8, -124, 17, 17, '#ffcf33', 5); }
  if (k === 'mu_bep') { // Mũ đầu bếp trắng phồng cao (toque)
    duong(g, 'M-120 -24C-120 -58 -106 -76 -92 -82L92 -82C106 -76 120 -58 120 -24L104 -68L-104 -68Z', '#2a2320', 5);
    duong(g, 'M-112 -118C-164 -138 -154 -206 -88 -204C-64 -248 64 -248 88 -204C154 -206 164 -138 112 -118Z', '#ffffff', 7);
    co(g, -48, -132, -52, -168, -42, -196, 4, '#cbd5e1');
    co(g, 0, -132, 0, -172, 0, -206, 4, '#cbd5e1');
    co(g, 48, -132, 52, -168, 42, -196, 4, '#cbd5e1');
    duong(g, 'M-112 -74L112 -74L116 -122Q0 -138 -116 -122Z', '#f8fafc', 7);
    co(g, -96, -86, 0, -98, 96, -86, 4, '#e2e8f0');
  }
  if (k === 'mu_pc') { // Mũ cơ trưởng hải quân có băng vàng & cánh chim vàng
    duong(g, 'M-124 -18C-124 -56 -110 -74 -96 -82L96 -82C110 -74 124 -56 124 -18L108 -68L-108 -68Z', '#211b18', 5);
    duong(g, 'M-136 -104Q0 -198 136 -104L116 -78Q0 -96 -116 -78Z', '#172554', 7);
    duong(g, 'M-118 -78Q0 -98 118 -78L114 -98Q0 -116 -114 -98Z', '#facc15', 5);
    duong(g, 'M-118 -76Q22 -104 152 -60Q88 -44 -118 -58Z', '#0f172a', 6);
    duong(g, 'M-34 -128L0 -134L34 -128L18 -116L0 -122L-18 -116Z', '#facc15', 4);
    elip(g, 0, -128, 10, 10, '#fde047', 4);
  }
  if (c.bang_dau) { // Băng đô thể thao ôm trán
    duong(g, 'M-122 -78Q0 -106 122 -78L120 -54Q0 -82 -120 -54Z', c.bang_dau, 6);
    co(g, -110, -78, 0, -96, 110, -78, 5, '#ffffff');
  }
  if (c.tainghe) { // Tai nghe chụp tai gaming / creator
    const led = typeof c.tainghe === 'string' ? c.tainghe : '#22d3ee';
    g.lineCap = 'round';
    duong(g, 'M-132 -12C-146 -178 146 -178 132 -12', 0, 26, DEN);
    duong(g, 'M-132 -12C-146 -178 146 -178 132 -12', 0, 14, '#334155');
    [-132, 132].forEach(x => {
      elip(g, x, 6, 22, 46, '#1e293b', 7);
      elip(g, x + (x < 0 ? -4 : 4), 6, 11, 29, led, 3);
    });
  }
  if (c.muyta) { duong(g, 'M-66 -116L-54 -170Q0 -184 54 -170L66 -116Q0 -134 -66 -116Z', '#fff', 6); g.fillStyle = '#d3222f'; g.fillRect(-6, -164, 12, 34); g.fillRect(-17, -153, 34, 12); }
  if (c.voan) { duong(g, 'M-72 -120Q0 -158 72 -120L58 -150L34 -138L0 -168L-34 -138L-58 -150Z', '#eef3f8', 5); [-34, 0, 34].forEach(x => elip(g, x, -138, 5, 5, '#8fd0f5', 2)); }
  if (c.bong_hoa) { const fc = typeof c.bong_hoa === 'string' ? c.bong_hoa : '#f472b6'; g.save(); g.translate(-86, -102); for (let i = 0; i < 5; i++) { const a = i * TAU / 5; elip(g, Math.cos(a) * 14, Math.sin(a) * 14, 11, 11, fc, 3); } elip(g, 0, 0, 8, 8, '#fde047', 2); g.restore(); }
};
mat = function (g, e, m, c, t) {
  if (e === 'lanh' && !c.kinhden) { // lạnh lùng sắc bén
    g.save(); g.translate(20, 6); for (const p of [{ x: -46, y: -16 }, { x: 42, y: -16 }]) { g.save(); g.beginPath(); g.rect(p.x - 40, p.y - 8, 80, 40); g.clip(); elip(g, p.x, p.y, 27, 19, '#fff', 6); elip(g, p.x + 2, p.y + 2, 10, 11, DEN); elip(g, p.x - 2, p.y - 2, 3.5, 3.5, '#fff'); g.restore(); co(g, p.x - 32, p.y - 5, p.x, p.y - 14, p.x + 32, p.y - 5, 10); } co(g, -82, -56, -50, -58, -16, -38, 16); co(g, 80, -56, 48, -58, 14, -38, 16); co(g, 4, 2, 20, 26, 2, 30, 7); if (m < .12) co(g, -18, 62, 6, 58, 30, 62, 9); g.restore(); if (m >= .12) _mieng(g, m, e);
  } else if (e === 'deu') { // cười đểu / mưu mô
    g.save(); g.translate(20, 6);
    for (const [x, dy] of [[-46, 0], [42, -3]]) {
      g.save(); g.beginPath(); g.rect(x - 38, -22 + dy, 76, 30); g.clip();
      elip(g, x, -16 + dy, 26, 17, '#fff', 6);
      elip(g, x + 8, -14 + dy, 9, 10, DEN);
      elip(g, x + 11, -18 + dy, 3, 3, '#fff');
      g.restore();
      co(g, x - 30, -21 + dy, x, -26 + dy, x + 30, -19 + dy, 9);
    }
    co(g, -80, -48, -48, -50, -16, -36, 14);
    co(g, 14, -48, 48, -86, 82, -56, 15);
    co(g, 4, 2, 20, 26, 2, 30, 7);
    if (m < .12) {
      co(g, -22, 62, 12, 76, 54, 42, 9);
      duong(g, 'M28 54L40 48L36 62Z', '#fff', 2.5);
    }
    g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else if (e === 'am_anh') { // ám ảnh / độc ác / sát khí
    g.save(); g.translate(20, 6);
    const sh = g.createLinearGradient(0, -135, 0, 22);
    sh.addColorStop(0, 'rgba(12,10,26,0.82)');
    sh.addColorStop(0.68, 'rgba(18,14,38,0.52)');
    sh.addColorStop(1, 'rgba(18,14,38,0)');
    g.fillStyle = sh; g.beginPath(); g.ellipse(0, -56, 128, 78, 0, 0, TAU); g.fill();
    for (const x of [-46, 42]) {
      elip(g, x, -12, 24, 15, '#171324', 4);
      const pr = 4.5 + Math.sin(t * 24) * 0.8;
      elip(g, x + 2, -12, pr, pr, '#fde047');
      elip(g, x + 2, -12, 2, 2, '#fff');
    }
    co(g, -80, -48, -48, -32, -18, -28, 12, '#09070f');
    co(g, 80, -48, 48, -32, 18, -28, 12, '#09070f');
    co(g, 4, 4, 18, 24, 2, 28, 6);
    if (m < .12) { co(g, -28, 62, 6, 78, 44, 52, 8); }
    g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else if (e === 'so_hai') { // sợ hãi / hoảng loạn / tái mặt
    g.save(); g.translate(20, 6);
    const pt = g.createLinearGradient(0, -130, 0, 8);
    pt.addColorStop(0, 'rgba(147,197,253,0.40)');
    pt.addColorStop(1, 'rgba(147,197,253,0)');
    g.fillStyle = pt; g.beginPath(); g.ellipse(0, -58, 124, 72, 0, 0, TAU); g.fill();
    const vib = Math.sin(t * 46) * 1.6;
    for (const x of [-46, 42]) {
      elip(g, x, -16, 29, 31, '#fff', 6);
      elip(g, x + vib, -14, 5.2, 5.2, DEN);
      elip(g, x - 1 + vib, -16, 2, 2, '#fff');
      g.globalAlpha = 0.65; elip(g, x, 9, 17, 5, '#7dd3fc'); g.globalAlpha = 1;
    }
    co(g, -84, -44, -52, -74, -20, -78, 11);
    co(g, 20, -78, 52, -74, 84, -44, 11);
    co(g, 4, 4, 18, 24, 2, 28, 6);
    duong(g, `M-108 -38C-120 -18 -120 -4 -108 -4C-96 -4 -96 -18 -108 -38Z`, '#7dd3fc', 4);
    duong(g, `M104 -32C94 -14 94 -2 104 -2C114 -2 114 -14 104 -32Z`, '#7dd3fc', 4);
    if (m < .12) {
      g.strokeStyle = DEN; g.lineWidth = 7; g.lineCap = 'round';
      g.beginPath(); g.moveTo(-26, 62); g.quadraticCurveTo(-14, 50, -4, 62); g.quadraticCurveTo(6, 74, 16, 60); g.quadraticCurveTo(26, 48, 36, 62); g.stroke();
    }
    g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else if (e === 'khinh') { // khinh bỉ / liếc
    g.save(); g.translate(20, 6);
    for (const x of [-46, 42]) {
      g.save(); g.beginPath(); g.rect(x - 36, -16, 72, 34); g.clip();
      elip(g, x, -16, 26, 18, '#fff', 6);
      elip(g, x - 12, -13, 9, 10, DEN);
      g.restore();
      co(g, x - 30, -16, x, -20, x + 30, -14, 11);
    }
    co(g, -80, -48, -48, -56, -16, -44, 13);
    co(g, 16, -44, 48, -58, 82, -48, 13);
    co(g, 4, 2, 20, 26, 2, 30, 7);
    if (m < .12) co(g, -18, 66, 6, 52, 34, 64, 9);
    g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else if (e === 'ngai') { // ngại / đỏ mặt
    g.save(); g.translate(20, 6);
    for (const x of [-46, 42]) {
      elip(g, x, -16, 24, 25, '#fff', 6);
      elip(g, x + 7, -14, 12, 13, DEN);
      elip(g, x + 3, -20, 4.5, 4.5, '#fff');
    }
    co(g, -74, -56, -48, -68, -20, -60, 9);
    co(g, 18, -60, 46, -68, 74, -56, 9);
    co(g, 4, 4, 18, 22, 2, 26, 6);
    g.globalAlpha = 0.62;
    elip(g, -74, 24, 26, 14, '#fb7185');
    elip(g, 74, 24, 26, 14, '#fb7185');
    g.globalAlpha = 0.85;
    [-84, -74, -64, 64, 74, 84].forEach(hx => co(g, hx - 3, 18, hx, 24, hx + 3, 30, 3, '#e11d48'));
    g.globalAlpha = 1;
    if (m < .12) {
      g.strokeStyle = DEN; g.lineWidth = 7; g.lineCap = 'round';
      g.beginPath(); g.moveTo(-14, 58); g.quadraticCurveTo(-4, 68, 6, 58); g.quadraticCurveTo(16, 68, 26, 58); g.stroke();
    }
    g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else if (e === 'quyet_tam') { // quyết tâm / rực lửa
    g.save(); g.translate(20, 6);
    for (const x of [-46, 42]) {
      elip(g, x, -16, 26, 22, '#fff', 6);
      elip(g, x + 2, -16, 13, 13, DEN);
      elip(g, x + 2, -16, 6.5, 6.5, '#fbbf24');
      elip(g, x - 3, -22, 4, 4, '#fff');
    }
    duong(g, 'M-84 -54L-14 -26L-16 -42L-80 -72Z', DEN);
    duong(g, 'M82 -54L12 -26L14 -42L78 -72Z', DEN);
    co(g, 4, 2, 20, 26, 2, 30, 7);
    if (m < .12) co(g, -24, 60, 6, 52, 36, 58, 10);
    g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else if (e === 'khoc' || e === 'yeu') {
    g.save(); g.translate(20, 6); const y = e === 'yeu'; const flow = (t * 36) % 24;
    for (const x of [-46, 42]) {
      elip(g, x, -18, 27, 30, '#fff', 6); elip(g, x + 2, -14, 18, 21, DEN); elip(g, x - 5, -23, 7, 8, '#fff'); elip(g, x + 8, -6, 4, 4, '#fff');
      if (!y) {
        duong(g, `M${x - 14} 14C${x - 18} 50 ${x - 14} 84 ${x - 12} 100L${x + 10} 100C${x + 12} 80 ${x + 14} 44 ${x + 12} 14Z`, '#8fd0f5', 4);
        elip(g, x - 2, 26 + flow, 5, 8, 'rgba(255,255,255,.75)');
      }
    }
    if (y) { co(g, -76, -62, -48, -76, -20, -64, 9); co(g, 18, -64, 44, -76, 72, -62, 9); }
    else { co(g, -80, -46, -50, -72, -20, -74, 11); co(g, 18, -74, 46, -72, 76, -46, 11); }
    co(g, 4, 4, 18, 24, 2, 28, 6);
    if (m < .12) y ? co(g, -16, 54, 6, 74, 28, 54, 8) : co(g, -20, 68, 6, 46, 32, 68, 9);
    g.globalAlpha = .48; elip(g, -76, 26, 20, 12, '#f08a7c'); elip(g, 74, 26, 20, 12, '#f08a7c'); g.globalAlpha = 1; g.restore();
    if (m >= .12) _mieng(g, m, e);
  } else {
    _mat(g, e, m, c, t);
    // Live micro-animation accents on existing base expressions
    if (e === 'gian') {
      g.save(); g.translate(20, 6);
      const tw = Math.sin(t * 28) * 2.5;
      g.globalAlpha = 0.25; elip(g, -74, 24 + tw * 0.2, 20, 11, '#ef4444'); elip(g, 74, 24 - tw * 0.2, 20, 11, '#ef4444');
      g.restore();
    } else if (e === 'soc') {
      g.save(); g.translate(20, 6);
      const pr = 5.5 + Math.sin(t * 45) * 1.2;
      elip(g, -46, -18, pr, pr, DEN); elip(g, 42, -18, pr, pr, DEN);
      g.restore();
    }
  }
  if (c.kinh_tron) {
    g.save(); g.translate(20, 6);
    g.lineWidth = 6; g.strokeStyle = '#1e293b';
    [-46, 42].forEach(x => {
      g.beginPath(); g.arc(x, -16, 33, 0, TAU);
      g.fillStyle = 'rgba(186,230,253,0.18)'; g.fill(); g.stroke();
      co(g, x - 18, -32, x - 10, -38, x - 2, -32, 3.5, 'rgba(255,255,255,0.7)');
    });
    g.beginPath(); g.moveTo(-13, -18); g.lineTo(9, -18); g.stroke();
    g.restore();
  }
  if (c.mic_tai) { // Micro đeo tai biểu diễn
    g.save(); g.translate(20, 6);
    co(g, -132, 4, -84, 58, -18, 62, 5, '#334155');
    elip(g, -12, 62, 9, 7, '#0f172a', 3);
    g.restore();
  }
  if (c.nu && !['cuoi'].includes(e)) { for (const [x, s] of [[-26, -1], [62, 1]]) { co(g, x + s * 24, -18, x + s * 34, -24, x + s * 44, -38, 8); co(g, x + s * 26, -10, x + s * 38, -12, x + s * 46, -22, 7); } }
  if (c.son && m < .12 && ['lanh', 'n', 'vua', 'thuong', 'khinh'].includes(e)) { const v = e === 'vua' ? 4 : 0; duong(g, `M8 ${68 - v}Q18 ${60 - v} 26 ${65 - v}Q34 ${60 - v} 44 ${66 - v * 2}Q26 ${82 - v} 8 ${68 - v}Z`, c.son, 3); }
  if (c.khau) { duong(g, 'M-104 22Q20 6 122 20L100 84Q20 128 -76 92Z', '#2a2a32', 7); co(g, -60, 46, 20, 34, 96, 44, 5, '#4a4a55'); }
  if (c.ria) duong(g, 'M-22 50C-4 34 14 38 24 44C34 38 52 34 70 50C52 54 38 52 24 50C10 52 -4 54 -22 50Z', c.ria, 4);
  if (c.seo) { co(g, 74, -62, 66, -30, 84, 30, 9, '#c2604f'); co(g, 64, -10, 74, -14, 86, -16, 5, '#c2604f'); }
};
function _mieng(g, m, e) {
  g.save(); g.translate(20, 6);
  if (e === 'gian' || e === 'quyet_tam') {
    const h = 11 + 17 * m;
    duong(g, `M-24 ${62 - h * .55}Q6 ${54 - h * .7} 36 ${62 - h * .55}L32 ${64 + h * .75}Q6 ${72 + h * .5} -20 ${64 + h * .75}Z`, '#5d1420', 6);
    duong(g, `M-18 ${62 - h * .4}L30 ${62 - h * .4}L28 ${62 - h * .05}L-16 ${62 - h * .05}Z`, '#fff', 2);
    duong(g, `M-15 ${64 + h * .28}L27 ${64 + h * .28}L25 ${64 + h * .6}L-13 ${64 + h * .6}Z`, '#fff', 2);
  } else if (e === 'khoc' || e === 'so_hai') {
    const w = 24 + 8 * m, h = 10 + 22 * m;
    g.beginPath(); g.ellipse(6, 66, w, h, 0, Math.PI, 0, true);
    g.quadraticCurveTo(6, 54, 6 - w, 66);
    g.fillStyle = '#5d1420'; g.fill(); g.lineWidth = 6; g.strokeStyle = DEN; g.stroke();
  } else if (e === 'deu' || e === 'vua') {
    const b = 5 + 16 * m;
    g.rotate(-0.14);
    g.beginPath(); g.ellipse(8, 62, 27, b, 0, 0, TAU);
    g.fillStyle = '#5d1420'; g.fill(); g.lineWidth = 6; g.strokeStyle = DEN; g.stroke();
  } else {
    const b = (e === 'soc' ? 12 : 6) + 28 * m;
    g.beginPath(); g.ellipse(6, 62, e === 'soc' ? 31 : 27, b, 0, 0, TAU);
    g.fillStyle = '#5d1420'; g.fill(); g.save(); g.clip();
    elip(g, 8, 62 + b * .95, 20, b * .6, '#e0616b');
    g.fillStyle = '#fff'; g.fillRect(-21, 62 - b, 54, Math.min(9, b * .45));
    g.restore();
    g.beginPath(); g.ellipse(6, 62, e === 'soc' ? 31 : 27, b, 0, 0, TAU);
    g.lineWidth = 6; g.strokeStyle = DEN; g.stroke();
  }
  g.restore();
}
function aoThem(g, c, bung) { // chạy khi đã cắt theo thân
  const V = c.vien || '#fff', cx = 6;
  if (c.do === 'vestmo') { duong(g, 'M-26 -224L6 -110L40 -224Z', c.so, 5); duong(g, 'M-10 -224L6 -180L24 -224Z', c.da, 4); duong(g, 'M6 -112L6 -70', 0, 5); co(g, -30, -214, -20, -160, 4, -112, 6); co(g, 44, -214, 34, -160, 8, -112, 6); }
  if (c.do === 'vestno') { duong(g, 'M-24 -224L6 -120L36 -224Z', '#fff', 5); duong(g, 'M6 -196L-16 -208L-16 -184ZM6 -196L28 -208L28 -184Z', '#17171c', 4); duong(g, 'M6 -120L6 -70', 0, 5); [-108, -92].forEach(y => elip(g, 16, y, 4, 4, '#e9c25a')); }
  if (c.do === 'tapde') { duong(g, 'M-16 -222L6 -198L28 -222', 0, 5); duong(g, 'M-34 -178L46 -178L56 -60L-46 -60Z', c.td, 6); duong(g, 'M-34 -178L-26 -222M46 -178L36 -222', 0, 7); duong(g, 'M-14 -132h40v30h-40z', 0, 4); }
  if (c.do === 'hoodie') { duong(g, 'M-50 -222Q6 -176 58 -222L50 -204Q6 -158 -42 -204Z', c.ao, 5); duong(g, 'M-6 -186L-8 -150', 0, 5, '#fff'); duong(g, 'M20 -186L22 -150', 0, 5, '#fff'); duong(g, 'M-30 -118L40 -118L52 -84L-42 -84Z', 0, 5); if (c.balo) { duong(g, 'M-46 -224L-52 -110', 0, 17); duong(g, 'M-46 -224L-52 -110', 0, 9, c.balo); duong(g, 'M54 -224L58 -110', 0, 17); duong(g, 'M54 -224L58 -110', 0, 9, c.balo); } }
  if (c.do === 'aodai' || c.do === 'tau' || c.do === 'bao' || c.do === 'giap') { // Áo dài truyền thống Việt Nam (cổ đứng, vạt chéo, khuy ngọc/vàng & hoa sen)
    const trim = c.vien || '#fde047';
    duong(g, 'M-22 -224L32 -224L30 -198L-20 -198Z', c.ao, 5);
    co(g, -22, -200, 6, -192, 32, -200, 5, trim);
    co(g, 14, -202, 42, -172, 48, -110, 6, trim);
    elip(g, 20, -192, 5.5, 5.5, trim, 2);
    elip(g, 38, -166, 5.5, 5.5, trim, 2);
    if (c.theu) {
      elip(g, -18, -138, 12, 12, c.theu, 2);
      elip(g, -18, -138, 6, 6, c.ao, 1);
      co(g, -36, -124, -18, -118, 0, -124, 3, c.theu);
    }
  }
  if (c.do === 'blouse') { duong(g, 'M-20 -222L6 -150L32 -222Z', '#8fc4d8', 5); duong(g, 'M6 -150L6 -70', 0, 5); duong(g, 'M24 -130h28v26h-28z', 0, 4); duong(g, 'M-22 -214C-30 -150 -6 -140 -4 -124', 0, 6, '#33414f'); elip(g, -4, -118, 9, 9, '#aeb8c2', 4); }
  if (c.do === 'dam') { if (c.tay0) { duong(g, 'M-70 -230L-70 -178Q-30 -196 6 -172Q42 -196 76 -178L76 -230Z', c.da, 6); } else duong(g, 'M-24 -226Q6 -178 36 -226Z', c.da, 5); duong(g, 'M-70 -104Q6 -90 76 -104', 0, 9, 'rgba(0,0,0,.22)'); if (c.no) duong(g, 'M6 -166L-20 -180L-20 -152ZM6 -166L32 -180L32 -152Z', c.no, 5); }
  if (c.do === 'long') { duong(g, 'M-24 -226L6 -160L36 -226Z', c.da, 5); duong(g, 'M-24 -226L6 -160L36 -226', 0, 13, '#ffcf33'); duong(g, 'M6 -158L6 -100', 0, 4); elip(g, -34, -170, 9, 9, '#4fc0a0', 4); duong(g, 'M-70 -96Q6 -84 76 -96', 0, 8, '#ffcf33'); }
  if (c.do === 'linh') { duong(g, 'M-20 -222L6 -186L32 -222', 0, 6); duong(g, 'M6 -186L6 -70', 0, 5); [[-32, -164], [42, -164]].forEach(([x, y]) => duong(g, `M${x - 15} ${y}h30v26h-30z`, 0, 5)); ['#d3222f', '#ffcf33', '#5fa8d8'].forEach((m, i) => { g.fillStyle = m; g.fillRect(29 + i * 9, -182, 8, 10); }); duong(g, 'M-80 -100h170v18h-170z', '#17130f'); duong(g, 'M-6 -102h26v22h-26z', '#e8b42e', 4); }
  if (c.do === 'dai') { duong(g, 'M6 -222L6 -70', 0, 5, '#4a4a55'); duong(g, 'M-60 -212L58 -100', 0, 13, '#4a3a30'); duong(g, 'M-80 -100h170v16h-170z', '#4a3a30', 4); }
  if (c.do === 'ao_ba_ba') { // Áo bà ba Nam Bộ cổ tròn xẻ giữa + túi hai bên
    duong(g, 'M-22 -224Q6 -196 34 -224', 0, 5);
    duong(g, 'M6 -204L6 -70', 0, 4);
    [-188, -162, -136, -110].forEach(y => elip(g, 6, y, 4.5, 4.5, '#fef3c7', 2));
    [[-46, -126], [26, -126]].forEach(([x, y]) => duong(g, `M${x} ${y}h28v26q-14 6 -28 0Z`, 0, 4));
  }
  if (c.do === 'so_mi') { // Sơ mi công sở cổ bẻ + hàng cúc gọn
    duong(g, 'M-28 -222L6 -184L-6 -170L-34 -200Z', '#fff', 4);
    duong(g, 'M40 -222L6 -184L18 -170L46 -200Z', '#fff', 4);
    duong(g, 'M6 -184L6 -70', 0, 4);
    [-162, -136, -110, -86].forEach(y => elip(g, 14, y, 3.8, 3.8, '#e2e8f0', 2));
    duong(g, 'M-42 -156h26v24h-26z', 0, 3);
  }
  if (c.do === 'ao_khoac') { // Áo khoác bomber / jacket mở khóa lộ áo trong
    const inner = c.so || '#f8fafc';
    duong(g, 'M-22 -224L34 -224L30 -70L-18 -70Z', inner, 5);
    duong(g, 'M-62 -218L-22 -218L-18 -70L-66 -70Z', c.ao, 5);
    duong(g, 'M46 -218L34 -218L30 -70L54 -70Z', c.ao, 5);
    co(g, -20, -214, -20, -142, -18, -74, 5, '#cbd5e1');
    co(g, 32, -214, 32, -142, 30, -74, 5, '#cbd5e1');
    [[-50, -134], [42, -134]].forEach(([x, y]) => co(g, x - 6, y - 10, x, y, x + 6, y + 10, 4, 'rgba(0,0,0,0.32)'));
  }
  if (c.do === 'ao_len') { // Áo len cổ lọ đan sọc ấm áp
    duong(g, 'M-30 -226L42 -226L38 -188Q6 -178 -26 -188Z', c.ao, 5);
    for (let x = -46; x <= 56; x += 20) co(g, x, -196, x + 2, -140, x, -80, 3, 'rgba(255,255,255,0.22)');
    co(g, -54, -92, 6, -82, 64, -92, 10, 'rgba(0,0,0,0.16)');
  }
  if (c.do === 'the_thao') { // Áo thể thao sọc vai & số ngực
    duong(g, 'M-24 -224Q6 -188 36 -224', 0, 5, c.vien || '#facc15');
    duong(g, 'M-52 -214L-38 -74', 0, 8, c.vien || '#facc15');
    duong(g, 'M64 -214L50 -74', 0, 8, c.vien || '#facc15');
    co(g, -22, -158, 6, -158, 34, -158, 6, c.vien || '#fff');
    co(g, -16, -138, 6, -138, 28, -138, 5, c.vien || '#fff');
  }
  if (c.do === 'dong_phuc') { // Đồng phục học sinh/công sở cổ thủy thủ & cà vạt/nơ
    const dv = c.vien || '#1d4ed8';
    duong(g, 'M-44 -222L6 -166L56 -222L48 -204L6 -148L-36 -204Z', '#f8fafc', 5);
    co(g, -40, -214, 6, -160, 52, -214, 4, dv);
    duong(g, 'M6 -164L-14 -146L6 -124L26 -146Z', c.cavat || '#dc2626', 4);
    elip(g, -30, -142, 8, 9, dv, 3);
  }
  if (c.do === 'yem_jean') { // Yếm jean năng động bên ngoài áo thun sáng
    const jm = c.quan || '#2563eb';
    duong(g, 'M-36 -178L48 -178L58 -72L-48 -72Z', jm, 6);
    duong(g, 'M-34 -224L-22 -178', 0, 14); duong(g, 'M-34 -224L-22 -178', 0, 8, jm);
    duong(g, 'M46 -224L34 -178', 0, 14); duong(g, 'M46 -224L34 -178', 0, 8, jm);
    elip(g, -22, -174, 5.5, 5.5, '#facc15', 2); elip(g, 34, -174, 5.5, 5.5, '#facc15', 2);
    duong(g, 'M-16 -148h44v30h-44z', jm, 4);
  }
  if (c.do === 'ao_choang_sang') { // Áo choàng dạ dài sang trọng có đai eo
    const tr = c.vien || '#fde047';
    duong(g, 'M-34 -222L6 -138L46 -222Z', c.so || '#1e293b', 5);
    co(g, -38, -216, -24, -158, 6, -134, 8, c.ao);
    co(g, 50, -216, 36, -158, 6, -134, 8, c.ao);
    duong(g, 'M-68 -108h148v16h-148z', tr, 4);
    elip(g, 6, -100, 12, 12, '#fef08a', 4);
  }
  if (c.khan_ran) { // Khăn rằn Nam Bộ sọc caro truyền thống
    duong(g, 'M-42 -214Q6 -166 54 -214L48 -184Q6 -146 -36 -184Z', '#ffffff', 5);
    for (let x = -28; x <= 44; x += 12) co(g, x, -206, x, -182, x, -162, 3.2, '#1f2937');
    co(g, -34, -186, 6, -162, 48, -186, 3.2, '#1f2937');
    duong(g, 'M-32 -176L-44 -116L-18 -110L-8 -166Z', '#ffffff', 5);
    for (let y = -162; y <= -116; y += 12) co(g, -40, y, -26, y, -12, y, 3, '#1f2937');
  }
  if (c.tui_cheo) { // Dây đeo túi chéo vai sành điệu
    const tc = typeof c.tui_cheo === 'string' ? c.tui_cheo : '#92400e';
    duong(g, 'M-42 -220L52 -84', 0, 15, DEN);
    duong(g, 'M-42 -220L52 -84', 0, 9, tc);
    elip(g, 18, -132, 6, 6, '#facc15', 2);
  }
  if (c.ngoc) for (let i = 0; i < 9; i++) elip(g, -30 + i * 9, -204 + Math.sin(i / 8 * Math.PI) * 24, 6, 6, '#fff', 3);
  if (c.cau_vai) { // Cầu vai 4 vạch vàng + huy hiệu cánh phi công
    [[-54, -208], [24, -208]].forEach(([x, y]) => {
      duong(g, `M${x} ${y}h30v22h-30z`, '#0f172a', 3);
      [0, 5, 10, 15].forEach(d => co(g, x + 4, y + 4 + d, x + 15, y + 4 + d, x + 26, y + 4 + d, 2.6, '#facc15'));
    });
    duong(g, 'M-44 -152L-28 -157L-12 -152L-20 -144L-28 -148L-36 -144Z', '#facc15', 3);
  }
  if (c.khan) { // Khăn choàng cổ mềm thời trang
    const km = typeof c.khan === 'string' ? c.khan : '#e11d48';
    duong(g, 'M-36 -212Q6 -172 48 -212L42 -184Q6 -152 -32 -184Z', km, 5);
    duong(g, 'M-24 -178L-38 -114L-14 -108L-4 -168Z', km, 5);
    co(g, -22, -168, -28, -140, -24, -114, 3, 'rgba(255,255,255,0.45)');
  }
  if (c.the_nv) { // Thẻ nhân viên / Báo chí đeo cổ
    const tm = typeof c.the_nv === 'string' ? c.the_nv : '#2563eb';
    duong(g, 'M-18 -214L6 -136L30 -214', 0, 5, tm);
    duong(g, 'M-14 -136h40v48h-40z', '#ffffff', 4);
    duong(g, 'M-14 -136h40v14h-40z', tm, 0);
    elip(g, -2, -110, 7, 7, '#cbd5e1', 2);
    co(g, 9, -112, 16, -112, 22, -112, 3, '#64748b');
    co(g, 9, -102, 16, -102, 22, -102, 3, '#64748b');
  }
  if (c.mic_cai) { // Micro cài ve áo truyền hình
    duong(g, 'M-22 -164h14v16h-14z', '#0f172a', 3);
    elip(g, -15, -168, 7, 6, '#94a3b8', 3);
  }
  if (c.coi_co) { // Còi huấn luyện viên đeo cổ
    duong(g, 'M-16 -212L6 -144L28 -212', 0, 4, '#0f172a');
    duong(g, 'M-4 -146h22l4 10h-16l-10 4z', '#e2e8f0', 4);
    elip(g, 0, -138, 7, 7, '#cbd5e1', 3);
  }
  if (c.ghim_ao) { // Ghim cài ve áo sang trọng
    const gm = typeof c.ghim_ao === 'string' ? c.ghim_ao : '#facc15';
    elip(g, -24, -168, 7, 7, gm, 3);
    elip(g, -26, -170, 2.2, 2.2, '#ffffff', 0);
  }
  if (c.sao_ao) { // Chi tiết lấp lánh trên trang phục ca sĩ
    [[-24, -158], [32, -142], [-10, -112]].forEach(([x, y]) => elip(g, x, y, 4.5, 4.5, '#fde047', 1));
  }
}
// bản mở rộng của nguoi(): cùng cách gọi, thêm váy, áo choàng, đạo cụ, cỡ người
nguoi = function (g, ten, p) {
  const c = AI[ten]; _ng(g, ten, { ...p, s: (p.s || 1) * (c.be || c.to || 1) });
};
