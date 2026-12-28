// MÁY ĐỌC KỊCH BẢN: chữ -> cảnh, góc quay, cử chỉ, phụ đề. Dùng nhan_vat.js + kho.js. Khung ngang và dọc dùng chung.
const C = document.getElementById('c'), G = C.getContext('2d', { alpha: false }), BW = 2420, BH = 1351; let W = 1080, H = 1920, NG = 0, VU = 0; // VU: kiểu một người kể, khung dọc, hình nằm giữa hai dải tên phim
const CHU = (s, w = 900) => `${w} ${s}px T`;
const vien = (g, s, x, y, co_, f, w = 14, v = DEN, cn = 'center') => { g.font = CHU(co_); g.textAlign = cn; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = v; g.strokeText(s, x, y); g.fillStyle = f; g.fillText(s, x, y); };
const bo = s => s.normalize('NFC').toLowerCase().trim();
const themNoi = ds => (ds || []).forEach(n => { if (n && /^[a-z0-9_]+$/.test(n.id || '') && n.ten) NOI['cu/' + n.id] = [bo(n.ten)]; }); // hình nền anh tự tải lên (dùng chung kho với Kể chuyện)
const NOI = { // tên gọi trong kịch bản -> hình nền
  phong_tong_tai: ['phòng tổng tài', 'phòng làm việc', 'văn phòng'], biet_thu_trong: ['biệt thự', 'phòng khách biệt thự'], cong_biet_thu_mua: ['cổng biệt thự', 'đêm mưa'], phong_hop: ['phòng họp', 'công ty'],
  le_duong: ['lễ đường', 'đám cưới'], sanh_tiec: ['sảnh tiệc', 'tiệc'], phong_co_dau: ['phòng cô dâu', 'phòng trang điểm'], cua_khach_san: ['khách sạn', 'cửa khách sạn'],
  phong_benh_vip: ['phòng bệnh', 'bệnh viện'], quan_ca_phe: ['quán cà phê', 'cà phê'], ham_xe: ['hầm xe', 'hầm để xe'], nha_kho_hoang: ['nhà kho hoang', 'nhà kho'],
  dao_quan: ['đạo quán', 'trên núi'], hieu_thuoc_nam: ['hiệu thuốc'], dai_dien: ['đại điện', 'hoàng cung'], ngu_hoa_vien: ['ngự hoa viên'], khue_phong: ['khuê phòng', 'phòng cổ trang'], pho_co: ['phố cổ'], san_hoang_cung: ['sân hoàng cung', 'cổng hoàng cung'], nha_lao_co: ['nhà lao', 'ngục'],
  'cu/nha_que': ['nhà quê'], 'cu/lang_que': ['làng quê', 'cổng làng'], 'cu/cho': ['chợ'], 'cu/cong_truong': ['công trường'], 'cu/xom_tro': ['xóm trọ'], 'cu/pho_viet': ['phố', 'đường phố'], 'cu/san_thuong': ['sân thượng'], 'cu/ruong_lua': ['ruộng lúa'], 'cu/ngan_hang': ['ngân hàng'], 'cu/bep_nha': ['bếp'],
  'cu/san_bay': ['sân bay'], 'cu/ky_tuc_xa': ['ký túc xá'], 'cu/phong_tro_dai': ['phòng trọ'], 'cu/phong_tro_dai_dem': ['phòng trọ đêm', 'phòng trọ, đêm'], 'cu/lop_hoc': ['lớp học'], 'cu/cong_dai_hoc': ['cổng trường', 'trường đại học'], 'cu/thu_vien': ['thư viện'], 'cu/bep_quan': ['bếp quán', 'bếp nhà hàng'], 'cu/quan_an_dai': ['quán mì', 'quán ăn'], 'cu/quan_tra_sua': ['quán trà sữa'], 'cu/cua_hang': ['cửa hàng tiện lợi', 'siêu thị'], 'cu/kho_dong_hang': ['kho hàng', 'xưởng'], 'cu/cho_dem': ['chợ đêm'], 'cu/pho_dai': ['phố đêm đài loan', 'phố đêm'], 'cu/pho_dai_ngay': ['phố đài loan'], 'cu/san_ga': ['sân ga', 'ga tàu'],
  'cu/van_phong_trong': ['văn phòng nhân viên', 'công sở', 'bàn làm việc'], 'cu/phong_khach': ['phòng khách', 'nhà riêng', 'nhà chung cư'], 'cu/phong_ngu': ['phòng ngủ', 'giường ngủ'], 'cu/benh_vien': ['hành lang bệnh viện', 'phòng khám'], 'cu/cong_vien': ['công viên', 'ghế đá', 'vườn cây'], 'cu/quan_nhau': ['quán nhậu', 'quán bia', 'nhà hàng bình dân'], 'cu/can_tin': ['căng tin', 'nhà ăn'], 'cu/han_pho_dem': ['phố đêm hàn quốc', 'phố mua sắm đêm'], 'cu/han_san_thuong': ['sân thượng thành phố', 'tầng thượng'], 'cu/han_quan_thit': ['quán nướng', 'nhà hàng hàn quốc'], 'cu/dai_bac_101': ['trung tâm thành phố', 'tòa nhà chọc trời', 'quảng trường'], 'cu/bien_dai': ['bãi biển', 'bờ biển', 'biển'], 'cu/doi_che': ['đồi núi', 'đà lạt', 'rừng thông', 'đồi chè'], 'cu/pho_mua_bao': ['phố mưa bão', 'trời mưa', 'đường mưa'], 'cu/tau_dien': ['tàu điện', 'toa tàu'], 'cu/so_di_dan': ['cơ quan nhà nước', 'sảnh hành chính', 'văn phòng hành chính'],
  'proc/van_phong_hien_dai': ['văn phòng hiện đại', 'startup', 'workspace'], 'proc/studio_quay_phim': ['studio quay phim', 'studio', 'podcast', 'phòng thu'], 'proc/san_giao_dich': ['sàn giao dịch', 'chứng khoán', 'tài chính'], 'proc/phong_lab_ai': ['phòng lab', 'ai lab', 'phòng thí nghiệm', 'khoa học'], 'proc/san_khau_dien_thuyet': ['sân khấu diễn thuyết', 'diễn thuyết', 'hội thảo', 'keynote', 'sân khấu'], 'proc/phong_livestream': ['phòng livestream', 'livestream', 'bán hàng online'],
  'proc/toa_an': ['tòa án', 'pháp đình', 'phiên tòa'], 'proc/khoang_may_bay': ['khoang máy bay', 'trên máy bay', 'máy bay'], 'proc/cua_hang_thoi_trang': ['cửa hàng thời trang', 'shop thời trang', 'boutique', 'cửa hàng quần áo'], 'proc/phong_tam_ly': ['phòng tâm lý', 'phòng tư vấn', 'tư vấn tâm lý'], 'proc/phong_gym': ['phòng gym', 'gym', 'phòng tập'], 'proc/truong_quay_thoi_su': ['trường quay thời sự', 'trường quay', 'bản tin', 'truyền hình'], 'proc/nha_hang_sang': ['nhà hàng sang', 'nhà hàng cao cấp', 'tiệc tối'], 'proc/penthouse': ['penthouse', 'căn hộ cao cấp', 'căn hộ sang trọng'] };
// VÙNG ĐỨNG của từng nền: [x trái, x phải, y bàn chân, cỡ người]. Chỉ gồm chỗ sàn trống (thảm, đường, sân), không có đồ đạc.
const DUNG = { biet_thu_trong: [660, 1760, 1080, .82], cong_biet_thu_mua: [640, 1780, 1100, .84], cua_khach_san: [730, 1690, 1110, .8], dai_dien: [690, 1730, 1120, .8], dao_quan: [560, 1860, 1120, .82], ham_xe: [640, 1780, 1080, .82], hieu_thuoc_nam: [640, 1800, 1150, .88], khue_phong: [660, 1720, 1140, .88], le_duong: [780, 1640, 1110, .78], ngu_hoa_vien: [600, 1820, 1140, .84], nha_kho_hoang: [640, 1780, 1110, .84], nha_lao_co: [640, 1780, 1100, .84], pho_co: [660, 1600, 1110, .82], phong_benh_vip: [1090, 1690, 1120, .84], phong_co_dau: [640, 1780, 1130, .86], phong_hop: [620, 1780, 1120, .84], phong_tong_tai: [620, 1800, 1120, .86], quan_ca_phe: [640, 1780, 1110, .85], san_hoang_cung: [600, 1820, 1130, .78], sanh_tiec: [720, 1700, 1110, .8],
  'cu/nha_que': [900, 1760, 1120, .84], 'cu/lang_que': [560, 1300, 1190, .8], 'cu/cho': [700, 1740, 1130, .84], 'cu/cong_truong': [520, 1800, 1130, .84], 'cu/xom_tro': [980, 1580, 1210, .92], 'cu/pho_viet': [580, 1840, 1130, .84], 'cu/san_thuong': [480, 1880, 1090, .84], 'cu/ruong_lua': [640, 1700, 1140, .8], 'cu/ngan_hang': [520, 1740, 1120, .84], 'cu/bep_nha': [540, 1760, 1130, .92],
  'cu/san_bay': [600, 1820, 1120, .84], 'cu/ky_tuc_xa': [860, 1560, 1200, .86], 'cu/phong_tro_dai': [900, 1800, 1150, .88], 'cu/phong_tro_dai_dem': [900, 1800, 1150, .88], 'cu/lop_hoc': [640, 1780, 1130, .84], 'cu/cong_dai_hoc': [620, 1800, 1140, .82], 'cu/thu_vien': [860, 1560, 1150, .82], 'cu/bep_quan': [640, 1780, 1130, .86], 'cu/quan_an_dai': [760, 1660, 1140, .86], 'cu/quan_tra_sua': [560, 1860, 1150, .86], 'cu/cua_hang': [660, 1700, 1130, .86], 'cu/kho_dong_hang': [700, 1720, 1130, .82], 'cu/cho_dem': [720, 1700, 1130, .82], 'cu/pho_dai': [640, 1780, 1140, .82], 'cu/pho_dai_ngay': [640, 1780, 1140, .82], 'cu/san_ga': [440, 1180, 1140, .82],
  'cu/van_phong_trong': [620, 1800, 1130, .84], 'cu/phong_khach': [640, 1780, 1130, .85], 'cu/phong_ngu': [660, 1760, 1140, .86], 'cu/benh_vien': [640, 1780, 1130, .84], 'cu/cong_vien': [580, 1840, 1130, .84], 'cu/quan_nhau': [620, 1800, 1130, .84], 'cu/can_tin': [640, 1780, 1130, .84], 'cu/han_pho_dem': [600, 1820, 1130, .84], 'cu/han_san_thuong': [580, 1840, 1120, .84], 'cu/han_quan_thit': [640, 1780, 1130, .85], 'cu/dai_bac_101': [580, 1840, 1130, .82], 'cu/bien_dai': [560, 1860, 1140, .84], 'cu/doi_che': [580, 1840, 1140, .82], 'cu/pho_mua_bao': [600, 1820, 1130, .84], 'cu/tau_dien': [620, 1800, 1140, .84], 'cu/so_di_dan': [600, 1820, 1130, .84],
  'proc/van_phong_hien_dai': [600, 1820, 1135, .86], 'proc/studio_quay_phim': [600, 1820, 1135, .86], 'proc/san_giao_dich': [600, 1820, 1135, .86], 'proc/phong_lab_ai': [600, 1820, 1135, .86], 'proc/san_khau_dien_thuyet': [600, 1820, 1135, .86], 'proc/phong_livestream': [600, 1820, 1135, .86],
  'proc/toa_an': [600, 1820, 1135, .86], 'proc/khoang_may_bay': [660, 1760, 1145, .84], 'proc/cua_hang_thoi_trang': [600, 1820, 1135, .86], 'proc/phong_tam_ly': [620, 1800, 1135, .86], 'proc/phong_gym': [600, 1820, 1135, .86], 'proc/truong_quay_thoi_su': [600, 1820, 1135, .86], 'proc/nha_hang_sang': [600, 1820, 1135, .86], 'proc/penthouse': [600, 1820, 1135, .86] };
const TOI = { cong_biet_thu_mua: .3, cua_khach_san: .16, ham_xe: .2, nha_kho_hoang: .24, nha_lao_co: .22, 'cu/san_thuong': .28, 'cu/pho_mua_bao': .26 };
const TIENG = { cong_biet_thu_mua: 'mua', cua_khach_san: 'pho', 'cu/pho_viet': 'pho', pho_co: 'que', ngu_hoa_vien: 'que', dao_quan: 'que', 'cu/nha_que': 'que', 'cu/lang_que': 'que', 'cu/ruong_lua': 'que', 'cu/cho': 'pho', 'cu/cho_dem': 'pho', 'cu/pho_dai': 'pho', 'cu/pho_dai_ngay': 'pho', 'cu/cong_dai_hoc': 'que', 'cu/phong_tro_dai_dem': 'dem', 'cu/san_thuong': 'dem', 'cu/san_bay': 'san_bay', 'cu/bep_quan': 'bep', 'cu/pho_mua_bao': 'mua', 'cu/doi_che': 'que', 'cu/bien_dai': 'que', 'cu/cong_vien': 'que', 'cu/han_pho_dem': 'pho', 'cu/han_san_thuong': 'dem', 'cu/dai_bac_101': 'pho', quan_ca_phe: 'cafe', 'proc/khoang_may_bay': 'may_bay', 'proc/san_khau_dien_thuyet': 'hoi_truong', 'proc/nha_hang_sang': 'cafe' };
const MAT = [['soc', ['sốc', 'hoảng', 'giật mình', 'sợ', 'kinh ngạc', 'bàng hoàng']], ['gian', ['giận', 'tức', 'quát', 'gằn', 'độc ác', 'phẫn nộ', 'căm phẫn']], ['khoc', ['khóc', 'đau', 'nức nở', 'rưng rưng']], ['vua', ['vênh', 'nhếch', 'khinh', 'kiêu', 'mỉa', 'đắc ý', 'tự hào']], ['cuoi', ['cười', 'vui', 'hào hứng', 'phấn khích', 'rạng rỡ', 'tươi']], ['lanh', ['lạnh', 'nghiêm', 'bình tĩnh', 'điềm tĩnh', 'tự tin', 'kiên quyết', 'dứt khoát']], ['ngo', ['ngơ', 'khó hiểu', 'ngạc nhiên', 'tò mò', 'nghi ngờ']], ['thuong', ['ái ngại', 'lo', 'buồn', 'thương', 'mệt', 'thở dài', 'tiếc']], ['yeu', ['yêu', 'xao xuyến', 'dịu dàng', 'ấm áp', 'ấm']], ['n', ['bình thường', 'nhẹ nhàng']]];
const S_ = Math.sin;
const CU = { // cử chỉ: hàm theo giờ t, trả về dáng tay, thân
  'chỉ tay': t => ({ tayP: [tron(.3, 1.5, mem(t / .22)) + S_(t * 7) * .05, .08], nghieng: .05 }), 'che miệng': t => ({ tayP: [.75, 2.15], dau: -.04 }), 'nhìn tay': t => ({ tayP: [.75, 1.55], tayT: [.75, 1.55], dau: .07 }), 'đưa tay': t => ({ tayP: [tron(.3, 1.15, mem(t / .3)), .35] }), 'đút túi': t => ({ tayP: [.45, -1.2], tayT: [.45, -1.2] }), 'khoanh tay': t => ({ tayP: [.5, -1.8], tayT: [.5, -1.8], tayTruoc: 1 }), 'chống nạnh': t => ({ tayP: [1, -1.75], tayT: [1, -1.75] }), 'giơ tay': t => ({ tayP: [2.5 + S_(t * 8) * .12, .2], tayT: [2.5 - S_(t * 8) * .12, .2] }), 'ôm đầu': t => ({ tayP: [2.2, 1], tayT: [2.2, 1], dau: S_(t * 22) * .02 }), 'cúi chào': t => ({ nghieng: mem(t / .4) * .27, dau: .1 }), 'quỳ': t => ({ quy: mem(t / .3) }), 'nằm': t => ({ nam: 1 }), 'run': t => ({ rung: 1 }), 'nói': t => ({}) };
const NOI_TAY = [t => ({ tayP: [.75 + S_(t * 6) * .12, .95 + S_(t * 6 + 1) * .15] }), t => ({ tayP: [.55, 1.25 + S_(t * 5) * .18], tayT: [.45, .6] }), t => ({ tayT: [.7 + S_(t * 5) * .1, .8], tayP: [.7 - S_(t * 5) * .1, .8] })];
const GIONG = { dhs_nam: 'Hải Đăng', dhs_nu: 'Trúc Ly', dhs_nam_nha: 'Hải Đăng', dhs_nu_nha: 'Trúc Ly', ban_cung_phong: 'Quốc Tuấn', tu_van_vien: 'Minh Đức', chu_quan: 'Phạm Tuyên', bo_que: 'Thanh Bình', tong_tai: 'Thiện Minh', thieu_gia: 'Hải Đăng', chang_re: 'Quốc Tuấn', tro_ly: 'Minh Đức', ve_si: 'Phạm Tuyên', quan_gia: 'Xuân Vĩnh', lao_gia: 'Thanh Bình', bac_si: 'Minh Đức', dai_ca: 'Phạm Tuyên', nu_ngheo: 'Ngọc Huyền', nu_lot_xac: 'Ngọc Huyền', co_dau: 'Ngọc Huyền', tra_xanh: 'Trúc Ly', nu_tong_tai: 'Mai Anh', me_chong: 'Đoan Trang', bao_mau: 'Quỳnh Anh', y_ta: 'Quỳnh Anh', me_que: 'Đoan Trang', be_trai: 'Quỳnh Anh', be_gai: 'Quỳnh Anh', than_y: 'Quốc Tuấn', su_phu: 'Thanh Bình', chien_than: 'Thiện Minh', sat_thu: 'Phạm Tuyên', bao_ve: 'Adam bựa', co_hang_xom: 'Trúc Ly', ong_hang_xom: 'Xuân Vĩnh', hoang_de: 'Phạm Tuyên', hoang_hau: 'Mai Anh', vuong_gia: 'Thiện Minh', tieu_thu: 'Ngọc Huyền', quy_phi: 'Đoan Trang', cung_nu: 'Quỳnh Anh', thai_giam: 'Adam bựa', tuong_quan: 'Xuân Vĩnh', thai_tu: 'Hải Đăng', ceo_cong_nghe: 'Thiện Minh', mc_ban_tin: 'Ngọc Huyền', chuyen_gia_tai_chinh: 'Minh Đức', streamer: 'Hải Đăng', hlv_gym: 'Phạm Tuyên', luat_su: 'Xuân Vĩnh', nha_khoa_hoc: 'Thanh Bình', dau_bep: 'Quốc Tuấn', nha_dau_tu: 'Xuân Vĩnh', co_giao_tre: 'Ngọc Huyền', ky_su_ai: 'Hải Đăng', bac_si_tam_ly: 'Mai Anh', ca_si: 'Trúc Ly', nha_thiet_ke: 'Quỳnh Anh', nha_bao: 'Thiện Minh', phi_cong: 'Phạm Tuyên', kien_truc_su: 'Minh Đức', chu_shop: 'Ngọc Linh' };
const VAI_ALIAS = [
  [/công tố viên|thẩm phán|kiểm sát|biện hộ/, 'luat_su'],
  [/giám đốc|chủ tịch|trưởng phòng|tổng giám đốc/, 'tong_tai'],
  [/cảnh sát|công an|an ninh|thanh tra|đặc vụ/, 've_si'],
  [/nhân viên|thư ký|kế toán|chuyên viên/, 'tro_ly'],
  [/học sinh|sinh viên|nghiên cứu sinh/, 'dhs_nam'],
  [/doanh nhân|nhà sáng lập|founder|startup/, 'ceo_cong_nghe'],
  [/bệnh nhân|nạn nhân/, 'chang_re'],
  [/phóng viên|biên tập viên|\bmc\b|người dẫn/, 'mc_ban_tin'],
  [/giáo sư|tiến sĩ|giảng viên|chuyên gia/, 'nha_khoa_hoc'],
  [/bảo tàng|giám tuyển|quản lý/, 'quan_gia'],
];
const maVai = s => { s = bo(s); let b = null, d = 0; for (const [, L] of KHO) for (const [ma, ten] of L) { const n = bo(ten); if (n === s) return ma; const k = n.startsWith(s) || s.startsWith(n) || n.includes(s) ? s.length : 0; if (k > d) { d = k; b = ma; } } if (b) return b; for (const [rx, target] of VAI_ALIAS) if (rx.test(s)) return target; return null; };
const maNoi = s => { s = bo(s); let b = null, d = 0; for (const [ma, L] of Object.entries(NOI)) for (const n of [ma, ...L]) if (s.includes(n) && n.length > d) { d = n.length; b = ma; } return b; };
const NEN_XOAY = ['proc/van_phong_hien_dai', 'quan_ca_phe', 'cu/phong_khach', 'proc/penthouse', 'phong_hop', 'proc/studio_quay_phim'];
const DOAN_NEN_MAP = [
  [/chứng khoán|tài chính|cổ phiếu|tiền ảo|đầu tư|lãi suất|ngân hàng/, 'proc/san_giao_dich'],
  [/trí tuệ nhân tạo|\bai\b|robot|máy chủ|lập trình|công nghệ|phòng lab/, 'proc/phong_lab_ai'],
  [/tòa án|pháp đình|kiện tụng|luật sư|thẩm phán|bồi thường/, 'proc/toa_an'],
  [/bệnh viện|bác sĩ|khám bệnh|nhập viện|cấp cứu|y tá/, 'phong_benh_vip'],
  [/máy bay|chuyến bay|cơ trưởng|tiếp viên|sân bay/, 'proc/khoang_may_bay'],
  [/thời trang|shop quần áo|bán áo|váy|boutique|thử đồ/, 'proc/cua_hang_thoi_trang'],
  [/\bgym\b|tập tạ|thể hình|fitness|hlv|giảm cân/, 'proc/phong_gym'],
  [/bản tin|thời sự|truyền hình|phóng sự|trường quay/, 'proc/truong_quay_thoi_su'],
  [/livestream|chốt đơn|bán hàng online|tiktok shop/, 'proc/phong_livestream'],
  [/podcast|thu âm|studio|ghi hình|ca sĩ/, 'proc/studio_quay_phim'],
  [/tâm lý|trầm cảm|áp lực|tư vấn|chữa lành/, 'proc/phong_tam_ly'],
  [/nhà hàng|tiệc tối|đầu bếp|ẩm thực|rượu vang/, 'proc/nha_hang_sang'],
  [/startup|khởi nghiệp|gọi vốn|giám đốc|họp nhóm/, 'proc/van_phong_hien_dai'],
  [/hoàng cung|bệ hạ|hoàng thượng|vương gia|cung nữ|phi tần|cổ trang/, 'dai_dien'],
  [/sinh viên|lớp học|giảng viên|trường học|thi cử/, 'cu/lop_hoc'],
  [/mưa bão|bão|đêm mưa|sấm sét/, 'cong_biet_thu_mua'],
  [/biển|du lịch|nghỉ dưỡng|resort/, 'cu/bien_dai'],
  [/đà lạt|rừng thông|núi|đồi chè/, 'cu/doi_che'],
];
const doanNen = (text, prev, idx = 0) => {
  const s = bo(text || '');
  for (const [rx, target] of DOAN_NEN_MAP) {
    if (rx.test(s) && target !== prev) return target;
  }
  for (let i = 0; i < NEN_XOAY.length; i++) {
    const pick = NEN_XOAY[(idx + i) % NEN_XOAY.length];
    if (pick !== prev) return pick;
  }
  return 'proc/van_phong_hien_dai';
};
const boDau = s => bo(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');
function parsePhuKien(spec) {
  const ov = {};
  if (!spec) return ov;
  for (const raw of String(spec).split(/[,;]/)) {
    const p = boDau(raw).trim();
    if (!p) continue;
    if (/tai nghe/.test(p)) ov.tainghe = '#22d3ee';
    else if (/kinh den|kinh ram/.test(p)) { ov.kinhden = 1; ov.kinh = 0; ov.kinh_tron = 0; }
    else if (/kinh tron/.test(p)) { ov.kinh_tron = 1; ov.kinh = 0; ov.kinhden = 0; }
    else if (/kinh/.test(p)) ov.kinh = 1;
    else if (/khan/.test(p)) ov.khan = '#e11d48';
    else if (/the nhan vien|the bao chi|the press|deo the|\bthe\b/.test(p)) ov.the_nv = '#2563eb';
    else if (/mic tai/.test(p)) ov.mic_tai = 1;
    else if (/mic|micro/.test(p)) ov.mic_cai = 1;
    else if (/bang dau|bang do/.test(p)) ov.bang_dau = '#ef4444';
    else if (/mu bep/.test(p)) ov.toc = 'mu_bep';
    else if (/mu phi cong/.test(p)) { ov.toc = 'mu_pc'; ov.cau_vai = 1; }
    else if (/ao choang/.test(p)) ov.choang = '#1e293b';
    else if (/khau trang/.test(p)) ov.khau = 1;
    else if (/vong ngoc|vong co/.test(p)) ov.ngoc = 1;
    else if (/ghim|huy hieu/.test(p)) ov.ghim_ao = '#facc15';
    else if (/coi/.test(p)) ov.coi_co = 1;
  }
  return ov;
}
function ngoac(s) { const r = { cu: [] }; for (const p of (s || '').split(',').map(bo).filter(Boolean)) { const m = MAT.find(([, L]) => L.some(x => p.startsWith(x) || p.includes(x))); if (CU[p]) r.cu.push(p); else if (m) r.e = m[0]; else r.la = r.la ? r.la + ', ' + p : p; } return r; }

const NAM_ = ['Xuân Vĩnh', 'Hải Đăng', 'Quốc Tuấn', 'Thiện Minh', 'Thanh Bình', 'Phạm Tuyên', 'Minh Đức', 'Adam bựa'], NU_ = ['Ngọc Huyền', 'Trúc Ly', 'Quỳnh Anh', 'Mai Anh', 'Ngọc Linh', 'Đoan Trang'];
const TEN_NU_RX = /(?:^|\s)(?:mẹ|cô|chị|bà|nữ|vợ|y\s*tá|trang|linh|hà|lan|mai|vy|ngọc|thảo|nhung|hương|chi|my|ly|huyền|quỳnh|anh|thư|nga|hoa|diệu|trâm|yến|tuyết|ngân|nhi|hạnh|đào|oanh|liên|vân|thủy|dương|dung)(?=\s|$)/i;
const TEN_NAM_RX = /(?:^|\s)(?:bố|ông|anh|chú|thầy|nam|hùng|sơn|kiệt|tùng|lộc|phong|khôi|minh|tuấn|đức|hoàng|long|hải|quang|dũng|cường|huy|đạt|bình|thành|trung|khánh|phúc|tâm|toàn|hậu|lâm|vũ|khoa|quân|thịnh|bảo)(?=\s|$)/i;
function isTenNu(ten, ma) {
  const b = bo(ten || '');
  if (TEN_NU_RX.test(b) && !/(?:^|\s)(?:bố|ông|chú|thầy|hùng|sơn|kiệt|tùng|lộc|phong|khôi|tuấn|đức|hoàng|long|hải|quang|dũng|cường|huy|đạt|bình|thành|trung|khánh|phúc|toàn|lâm|vũ|khoa|quân|thịnh|bảo)(?=\s|$)/i.test(b)) return 1;
  if (TEN_NAM_RX.test(b)) return 0;
  return AI[ma] && AI[ma].nu ? 1 : 0;
}
function doc(s) { // kịch bản chữ -> danh sách cảnh
  s = s.normalize('NFC').replace(/\*\*|__|`{3}\w*|`/g, '').replace(/[“”]/g, '"'); const bd = s.search(/^\s*BÀI ĐĂNG\s*:/im); let bai = ''; if (bd >= 0) { bai = s.slice(bd).replace(/^\s*BÀI ĐĂNG\s*:\s*/i, '').trim(); s = s.slice(0, bd); }
  const giongCua = (ten, ma) => { if (giong[ten]) return giong[ten]; const nuFlag = isTenNu(ten, ma); const rawG = GIONG[ma] || (nuFlag ? 'Ngọc Huyền' : 'Xuân Vĩnh'); const g = (nuFlag && !NU_.includes(rawG)) ? NU_[0] : (!nuFlag && NU_.includes(rawG)) ? NAM_[0] : rawG; const da = new Set(Object.values(giong)); return giong[ten] = da.has(g) ? (nuFlag ? NU_ : NAM_).find(x => !da.has(x)) || g : g; }; // mỗi vai một giọng đúng giới tính, đổi áo vẫn giữ giọng
  const kb = { bai, kieu: /^\s*KIỂU\s*:.*(một|1)\s*người/im.test(s) ? 'ke' : 'thoai', khung: null,  ten: 'Phim', nhac: 'tram_lang', canh: [], loi: [], bao: [] }; let vai = {}, giong = {}, c = null, cho = [], nguoiKe = null, giongKe = null; // cho: dòng CHỮ, XOÁY viết trước CẢNH đầu tiên, để dành cho cảnh đó
  const tim = ten => { ten = ten.trim(); if (!vai[ten]) { const m = maVai(ten); if (!m) { kb.bao.push(`Chưa biết vai "${ten}", tạm dùng Trợ lý`); } vai[ten] = m || 'tro_ly'; } return ten; };
  const them = o => { if (!c && ['chu', 'xoay', 'ke1'].includes(o.k)) { cho.push(o); return; } if (!c) { kb.bao.push('Có câu nằm trước dòng CẢNH'); c = { nen: doanNen(s, null, 0), muc: [], vai: { ...vai }, co: {} }; kb.canh.push(c); } c.muc.push(o); };
  const noi = (o, loi) => { o.i = kb.loi.length; const camRole = o.e || (o.ai && AI[vai[o.ai]] ? AI[vai[o.ai]].e : ''); const isNu = o.ai ? isTenNu(o.ai, vai[o.ai]) : 0; kb.loi.push({ ai: o.ai || 'ke', ke: o.k === 'ke' ? 1 : 0, nu: isNu, e: camRole || '', giong: o.ai ? giongCua(o.ai, vai[o.ai]) : 'Xuân Vĩnh', loi: loi.replace(/\.\.\./g, ',').replace(/^\s*,/, '').trim(), hien: loi }); them(o); };
  s.split(/\r?\n/).forEach((l, n) => {
    l = l.trim().replace(/^(?:[-•–]|\d+[.)])\s+/, ''); if (!l || l.startsWith('#') || /^[-=_]{3,}$/.test(l)) return; let m;
    if (m = l.match(/^TÊN\s*:\s*(.+)/i)) kb.ten = m[1]; else if (m = l.match(/^NHẠC\s*:\s*(.+)/i)) kb.nhac = m[1].trim();
    else if (/^KIỂU\s*:/i.test(l)) ; else if (m = l.match(/^KHUNG\s*:\s*(.+)/i)) kb.khung = m[1].split('|').map(x => x.trim());
    else if (m = l.match(/^NGƯỜI KỂ\s*:\s*(.+)/i)) { const g = m[1].match(/giọng\s+(.+)/i); nguoiKe = g ? null : m[1].trim(); if (g) giongKe = g[1].trim(); }
    else if (kb.kieu === 'ke' && (m = l.match(/^KỂ\s*(?:\([^)]*\))?\s*:\s*([^|]+?)\s*(?:\|\s*(.+))?$/i))) {
      const o = { k: 'ke1', maKe: nguoiKe && vai[nguoiKe], i: kb.loi.length }, h = m[2] || ''; let z;
      if (m[1].split(/\s+/).length > 20) kb.bao.push(`Dòng ${n + 1}: câu kể dài quá, nên tách làm hai để đổi hình`);
      if (nguoiKe) tim(nguoiKe); kb.loi.push({ ai: nguoiKe || 'ke', ke: 1, nu: nguoiKe ? isTenNu(nguoiKe, vai[nguoiKe]) : 0, e: '', giong: giongKe || (nguoiKe ? giongCua(nguoiKe, vai[nguoiKe]) : 'Xuân Vĩnh'), loi: m[1].replace(/\.\.\./g, ',').trim(), hien: m[1] });
      const nguoi_ = t => t.split(/;|,(?![^(]*\))/).map(p => p.match(/^\s*([^(]+?)\s*(?:\((.+)\))?\s*$/)).filter(Boolean).map(z => { const g = ngoac(z[2]); if (g.la) kb.bao.push(`Dòng ${n + 1}: chưa hiểu "${g.la}"`); tim(z[1]); return { ten: z[1].trim(), ma: vai[z[1].trim()], e: g.e, cu: g.cu }; });
      if (z = h.match(/^HÌNH\s*:\s*([^(]+?)\s*(?:\((.+)\))?$/i)) { o.hinh = maDo(z[1]); o.chu = z[2]; if (!o.hinh) { kb.bao.push(`Dòng ${n + 1}: chưa có hình "${z[1]}"`); o.hinh = 'giấy tờ'; } }
      else if (z = h.match(/^XOÁY\s*:\s*(.+)$/i)) o.xoay = z[1]; else if (z = h.match(/^NỔI BẬT\s*:\s*(.+)$/i)) { o.nguoi = nguoi_(z[1]).slice(0, 1); o.tia = 1; }
      else if (z = h.match(/^VÀO\s*:\s*(.+)$/i)) { o.nguoi = nguoi_(z[1]); o.vao = 1; } else if (z = h.match(/^\*?\s*(.+?)\s+tát\s+(.+)$/i)) { o.nguoi = [...nguoi_(z[1]), ...nguoi_(z[2])]; o.tat = 1; } else if (h) o.nguoi = nguoi_(h);
      if (o.nguoi && o.nguoi.length > 3) kb.bao.push(`Dòng ${n + 1}: ${o.nguoi.length} người trong một hình, chỉ nên tối đa 3`);
      them(o); }
    else if (m = l.match(/^VAI\s*:\s*(.+)/i)) m[1].split(';').forEach(p => { const [a, b = a] = p.split('=').map(x => x.trim()); if (!a) return; const gi = b.match(/giọng\s+([^,()]+)/i), pk = b.match(/\(([^)]+)\)/); const baseRole = b.replace(/\(.*?\)/g, '').replace(/,?\s*giọng.*/i, '').trim(); const k = maVai(baseRole); if (!k) kb.bao.push(`Dòng ${n + 1}: chưa có kiểu nhân vật "${b}"`); let finalKey = k || 'tro_ly'; if (pk) { const ov = parsePhuKien(pk[1]); if (Object.keys(ov).length) { finalKey = `${finalKey}__${boDau(a).replace(/[^a-z0-9]+/g, '_')}`; AI[finalKey] = { ...AI[k || 'tro_ly'], ...ov }; GIONG[finalKey] = GIONG[k || 'tro_ly']; } } vai[a] = finalKey; if (gi) giong[a] = gi[1].trim(); });
    else if (m = l.match(/^CẢNH\s*:\s*(.+)/i)) { const prev = kb.canh.length ? kb.canh[kb.canh.length - 1].nen : null; const q = maNoi(m[1]); if (!q) kb.bao.push(`Dòng ${n + 1}: chưa có bối cảnh "${m[1]}", máy tự chọn bối cảnh gần chủ đề`); c = { nen: q || doanNen(m[1], prev, kb.canh.length), nenTuChon: !q, moRaw: m[1], muc: cho, vai: { ...vai }, co: {} }; cho = []; kb.canh.push(c); }
    else if (m = l.match(/^CÓ\s*:\s*(.+)/i)) m[1].split(/;|,(?![^(]*\))/).forEach(p => { const z = p.match(/^\s*([^(]+?)\s*(?:\((.+)\))?\s*$/); if (z && c) { c.co[tim(z[1])] = ngoac(z[2]); c.vai[z[1].trim()] = vai[z[1].trim()]; } });
    else if (m = l.match(/^(VÀO|RA)\s*:\s*(.+)/i)) m[2].split(',').forEach(p => them({ k: bo(m[1]) === 'ra' ? 'ra' : 'vao', ai: tim(p) }));
    else if (m = l.match(/^KỂ\s*(?:\(([^)]+)\))?\s*:\s*(.+)/i)) noi({ k: 'ke', ai: m[1] ? tim(m[1]) : null }, m[2]);
    else if (m = l.match(/^CHỮ\s*:\s*(.+)/i)) them({ k: 'chu', s: m[1] }); else if (m = l.match(/^XOÁY\s*:\s*(.+)/i)) them({ k: 'xoay', s: m[1] }); else if (m = l.match(/^KẾT\s*:\s*(.+)/i)) them({ k: 'ket', s: m[1].split('|').map(x => x.trim()) });
    else if (m = l.match(/^\*\s*(.+?)\s+tát\s+(.+)$/i)) them({ k: 'tat', ai: tim(m[1]), bi: tim(m[2]) });
    else if (m = l.match(/^([^:(]{1,30}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/)) { const g = ngoac(m[2]); if (g.la) kb.bao.push(`Dòng ${n + 1}: chưa hiểu "${g.la}"`); if (m[3].split(/\s+/).length > 32) kb.bao.push(`Dòng ${n + 1}: câu dài quá, nên tách làm hai`); noi({ k: 'noi', ai: tim(m[1]), ...g }, m[3].replace(/^"|"$/g, '')); }
    else if (m = l.match(/^([^:(]{1,30}?)\s*\(([^)]*)\)$/)) them({ k: 'mat', ai: tim(m[1]), ...ngoac(m[2]) }); else kb.bao.push(`Dòng ${n + 1}: không hiểu "${l.slice(0, 40)}"`);
    if (c) for (const o of c.muc) for (const a of [o.ai, o.bi]) if (a && !c.vai[a]) c.vai[a] = vai[a];
  }); kb.canh.forEach((sc, idx) => { if (sc.nenTuChon) { const prev = idx > 0 ? kb.canh[idx - 1].nen : null; const txt = (sc.moRaw || '') + ' ' + sc.muc.filter(o => o.i !== undefined).map(o => kb.loi[o.i].loi).join(' '); sc.nen = doanNen(txt, prev, idx); } delete sc.nenTuChon; delete sc.moRaw; }); for (const c of kb.canh) { const d = {}; for (const [a, m] of Object.entries(c.vai)) if (c.co[a] || c.muc.some(o => o.ai === a || o.bi === a)) { if (d[m]) kb.bao.push(`${a} và ${d[m]} cùng một kiểu nhân vật nên trông giống hệt nhau`); d[m] = a; } } kb.bao = [...new Set(kb.bao)]; return kb;
}
let KB, TL, ENV = [];
function dung(kb, dai) { // danh sách cú máy với giờ
  if (kb.kieu === 'ke') return dungKe(kb, dai); KB = kb; let t = 0; const tl = { canh: [], noi: [], am: [], shots: [], cu: [], phude: [] }, am = (t, ten, to = 1) => tl.am.push({ t, ten, to });
  kb.canh.forEach((c, ci) => {
    const t0 = t, vao = c.muc.filter(o => o.k === 'vao').map(o => o.ai), P = {}, ten = [...new Set([...Object.keys(c.co), ...c.muc.flatMap(o => [o.ai, o.bi]).filter(Boolean)])];
    // chỗ đứng: người nằm ở giường, người khác cách đều quanh giữa cảnh
    const nam = ten.filter(a => c.co[a]?.cu?.includes('nằm')), dung_ = ten.filter(a => !nam.includes(a)), V = DUNG[c.nen] || [640, 1780, 1110, .84], cs = V[3], giua = (V[0] + V[1]) / 2, sl = dung_.length;
    let kc = 345 * cs, hai = 0; if ((sl - 1) * kc + 250 * cs > V[1] - V[0]) { hai = 1; kc = Math.min(kc * .72, (V[1] - V[0] - 250 * cs) / (sl - 1)); } // đông quá thì đứng so le hai hàng, không tràn ra ngoài vùng trống
    dung_.forEach((a, i) => { const sau = hai && i % 2; P[a] = { x: giua + (i - (sl - 1) / 2) * kc, y: V[2] - (sau ? 85 : 0), s: cs * (sau ? .92 : 1) }; }); nam.forEach(a => P[a] = { x: 450, y: 1000, s: .8, nam: 1 });
    ten.forEach(a => { const d = AI[c.vai[a]].e; P[a] = { ...P[a], ma: c.vai[a], e: c.co[a]?.e || (['khoc', 'cuoi', 'soc', 'gian', 'yeu'].includes(d) ? 'n' : d), cu: c.co[a]?.cu || [], vao: vao.includes(a) ? 1e9 : -9, ra: 1e9, tg: 0 }; if (nam.includes(a)) P[a].e = c.co[a].e || 'thuong'; });
    let truoc = null, dem = 0, moi = 1;
    const conDay = a => P[a] && P[a].vao < t && P[a].ra > t, ban = a => truoc && truoc !== a && conDay(truoc) ? truoc : ten.find(b => b !== a && conDay(b)); // người còn trong phòng để nói chuyện cùng
    const chup = nn => { const o = {}; for (const a of ten) { const p = P[a]; let nhin = nn && nn !== a ? nn : ban(a); const bx = nhin ? P[nhin].x : giua; o[a] = { ...p, lat: p.nam ? 0 : bx < p.x ? 1 : 0 }; } return o; };
    const them = (d, o) => { tl.cu.push({ t0: t, t1: t + d, c, nen: c.nen, P: chup(o.ai), giua, cs, sanY: V[2], moi, ...o }); moi = 0; t += d; };
    if (ci) am(t, 'vut', .8);
    if (c.nen === 'proc/toa_an') am(t + .12, 'bua_toa', .95);
    else if (c.nen === 'proc/truong_quay_thoi_su') am(t + .05, 'tin_tuc', .85);
    else if (c.nen === 'proc/san_khau_dien_thuyet') am(t + .15, 'vo_tay', .65);
    c.muc.forEach((o, oi) => {
      const p = o.ai && P[o.ai], d = o.i !== undefined ? dai[o.i] : 0, sau = c.muc[oi + 1], q = c.muc.slice(0, oi).reverse().find(z => z.k === 'noi' && z.ai !== o.ai);
      if (o.k === 'noi') {
        if (o.e) p.e = o.e; p.cu = o.cu.length ? o.cu : p.nam ? [] : p.cu.includes('quỳ') ? ['quỳ'] : []; p.tg = t; const manh = ['soc', 'gian', 'khoc'].includes(p.e); dem++;
        const kieu = moi || (dem % 7 === 0 && sl + nam.length > 2) ? 'toan' : p.e === 'soc' || p.e === 'khoc' ? ['can', 'trung'][dem % 2] : ['doi', 'trung', 'doi'][dem % 3]; if (p.e === 'soc') am(t, 'dau', .7); else if (o.cu.includes('chỉ tay')) am(t, 'vut_nhe', 1.2);
        tl.noi.push({ i: o.i, t: t + .05 }); them(d + .14, { k: 'noi', ai: o.ai, voi: ban(o.ai), i: o.i, kieu, dem }); truoc = o.ai;
      } else if (o.k === 'ke') { tl.noi.push({ i: o.i, t: t + .06 }); them(d + .16, { k: 'ke', ai: o.ai, i: o.i, kieu: moi ? 'toan' : 'trung', dem: ++dem }); }
      else if (o.k === 'mat') { if (o.e) p.e = o.e; p.cu = o.cu; p.tg = t; am(t, 'dau', 1.1); them(.72, { k: 'mat', ai: o.ai, kieu: 'can', dem: ++dem }); }
      else if (o.k === 'vao') { p.vao = t; [0, .22, .44, .66].forEach(z => am(t + z, 'buoc', 1.4)); them(.80, { k: 'vao', ai: o.ai, voi: ban(o.ai), kieu: 'doi', dem: ++dem }); }
      else if (o.k === 'ra') { am(t, 'buoc'); p.ra = t; them(.75, { k: 'ra', ai: o.ai, voi: ban(o.ai), kieu: 'doi', dem: ++dem }); }
      else if (o.k === 'tat') { p.e = 'gian'; p.cu = []; P[o.bi].cu = []; am(t + .1, 'vut', 1.2); am(t + .42, 'dau', 1.5); am(t + .42, 'chot', .8); P[o.bi].e = 'soc'; them(1.45, { k: 'tat', ai: o.ai, voi: o.bi, kieu: 'doi', dem: ++dem }); P[o.bi].e = 'khoc'; P[o.bi].do_ = 1; truoc = o.bi; }
      else if (o.k === 'chu') { tl.chuCho = o.s; }
      else if (o.k === 'xoay') { am(t, 'vut', 1.3); am(t + .6, 'vut', 1.2); am(t + 1.2, 'vut', 1.3); am(t + 2, 'tram', 1); them(2.3, { k: 'xoay', s: o.s, ma: ten.map(a => P[a]).find(z => z.nam)?.ma || (P[truoc] || P[ten[0]] || { ma: 'tro_ly' }).ma }); }
      else if (o.k === 'ket') { am(t, 'tram', 1.2); them(2.8, { k: 'ket', s: o.s, ai: tl.cu[tl.cu.length - 1].ai, kieu: 'can', dem: ++dem }); }
      const cuoi = tl.cu[tl.cu.length - 1]; if (tl.chuCho && o.k !== 'chu') { cuoi.chu = tl.chuCho; am(cuoi.t0 + .25, 'dau', 1); tl.chuCho = null; }
    });
    tl.canh.push({ t0, t1: t, amb: TIENG[c.nen] || 'phong' });
  });
  tl.T = t; TL = tl; chiaPhude(kb, tl, dai); return tl;
}
function chiaPhude(kb, tl, dai) {
  for (const q of tl.noi) { const L0 = kb.loi[q.i], tu = L0.hien.split(/\s+/), ve_ = []; let a = []; for (const w of tu) { a.push(w); if (/[.,!?]$/.test(w)) { ve_.push(a); a = []; } } if (a.length) ve_.push(a); for (let i = 0; i < ve_.length; i++) if (ve_[i].length < 3 && ve_[i + 1] && ve_[i + 1].length < 6) { ve_[i + 1].unshift(...ve_[i]); ve_.splice(i--, 1); } const cum = []; for (const x of ve_) { const n = Math.ceil(x.length / 7); let z = 0; for (let j = 1; j <= n; j++) { const y = Math.round(x.length * j / n); cum.push(x.slice(z, y)); z = y; } } const L = cum.reduce((z, x) => z + x.join(' ').length + 2, 0); let p = 0; for (const x of cum) { const n = x.join(' ').length + 2; tl.phude.push({ a: q.t + dai[q.i] * p / L, b: q.t + dai[q.i] * (p + n) / L, tu: x, ke: L0.ke }); p += n; } }
}
// KIỂU MỘT NGƯỜI KỂ: lời kể liền mạch, mỗi câu một hình, câu dài thì tự đổi góc giữa chừng
function dungKe(kb, dai) {
  KB = kb; let t = 0, dem = 0, cuoi = null; const tl = { canh: [], noi: [], am: [], shots: [], cu: [], phude: [] }, am = (t, ten, to = 1) => tl.am.push({ t, ten, to });
  kb.canh.forEach((c, ci) => { const t0 = t; if (ci) am(t, 'vut_nhe', 1.2);
    const V = DUNG[c.nen] || [640, 1780, 1110, .84], cs = V[3], giua = (V[0] + V[1]) / 2;
    c.muc.forEach((o, oi) => {
      if (o.k === 'ket') { am(t, 'tram', 1.2); const z = tl.cu.findLast(q => q.P) || { nen: c.nen, giua, cs, sanY: V[2], ai: 'x', P: { x: { x: giua, y: V[2], s: cs, ma: cuoi ? cuoi[0].ma : 'nu_ngheo', e: 'n', cu: [], vao: -9, ra: 1e9, tg: t } } }; tl.cu.push({ ...z, t0: t, t1: t + 2.6, k: 'ket', s: o.s, kieu: 'can', tia: 0, hinh: 0, xoay: 0 }); t += 2.6; return; }
      if (o.k !== 'ke1') return; const d = dai[o.i] + .06; tl.noi.push({ i: o.i, t: t + .03 }); dem++;
      if (o.xoay) { am(t, 'vut', 1.2); am(t + .7, 'vut', 1.2); tl.cu.push({ t0: t, t1: t + d, k: 'xoay', s: o.xoay, ma: o.maKe || (cuoi ? cuoi[0].ma : 'nu_ngheo'), dai: d, nen: c.nen }); t += d; return; }
      if (o.hinh) { am(t, 'bup', 1.3); tl.cu.push({ t0: t, t1: t + d, k: 'hinh', hinh: o.hinh, chu: o.chu, nen: c.nen, dem }); t += d; return; }
      const N = o.nguoi || cuoi || [{ ten: 'x', ma: 'tro_ly', cu: [] }]; cuoi = N; const P = {}, dung_ = N.filter(p => !p.cu.includes('nằm')), nam = N.some(p => p.cu.includes('nằm')), x0 = nam ? V[0] + 160 : giua, kc = Math.min(345 * cs, (V[1] - V[0] - 250 * cs) / Math.max(1, dung_.length - 1));
      dung_.forEach((p, i) => P[p.ten] = { x: x0 + (nam ? i : i - (dung_.length - 1) / 2) * kc, y: V[2], s: cs }); N.forEach(p => { const nm = p.cu.includes('nằm'); P[p.ten] = { ...(P[p.ten] || { x: 450, y: 1000, s: .8 }), nam: nm ? 1 : 0, ma: p.ma, e: p.e || 'n', cu: p.cu.filter(x => x !== 'nằm'), noi: p.cu.includes('nói'), vao: o.vao ? t : -9, ra: 1e9, tg: t }; });
      N.forEach((p, i) => { const q = N[i ? 0 : 1]; P[p.ten].lat = q && !P[p.ten].nam ? (P[q.ten].x < P[p.ten].x ? 1 : 0) : 0; });
      if (N.every(p => p.cu.includes('cúi chào'))) N.forEach(p => P[p.ten].lat = 0); // cùng cúi về một phía
      const goc = { c, nen: c.nen, P, giua, cs, sanY: V[2], ai: N[0].ten, voi: N[1]?.ten, dem, i: o.i }, them = (a, b, q) => tl.cu.push({ ...goc, t0: a, t1: b, k: 'ke1', ...q }), soc = N.some(p => p.e === 'soc');
      if (soc) am(t, 'dau', .55); if (o.vao) [0, .22, .44, .66].forEach(z => am(t + z, 'buoc', 1.3));
      const rong = N.length > 1 && !nam ? (N.length > 2 ? 'toan' : 'doi') : nam && N.length > 1 ? 'toan' : 'trung';
      if (o.tia) { am(t, 'ting', .8); them(t, t + d, { tia: 1, kieu: 'trung' }); }
      else if (o.tat) { const m = Math.max(.35, d - 1.15); goc.P[N[0].ten].e = 'gian'; goc.P[N[1].ten].e = 'soc'; them(t, t + m, { kieu: 'doi' }); them(t + m, t + d + .12, { k: 'tat', kieu: 'doi' }); am(t + m + .1, 'vut', 1.2); am(t + m + .42, 'dau', 1.5); am(t + m + .42, 'chot', .8); t += .12; }
      else if (o.vao) them(t, t + d, { k: 'vao', kieu: 'trung' });
      else if (d > 2.7) { const m = d * .54, k2 = N.length > 1 ? N[dem % 2].ten : N[0].ten; them(t, t + m, { kieu: oi || dem % 2 ? rong : 'toan' }); them(t + m, t + d, { kieu: N.length > 1 ? 'trung' : 'can', ai: k2, voi: N.find(p => p.ten !== k2)?.ten }); }
      else them(t, t + d, { kieu: dem % 3 === 2 && N.length === 1 ? 'toan' : rong });
      t += d; });
    tl.canh.push({ t0, t1: t, amb: TIENG[c.nen] || 'phong' }); });
  tl.T = t; TL = tl; chiaPhude(kb, tl, dai); return tl;
}

// ---- vẽ
const cap = s => s.kieu === 'doi' && s.voi && !s.P[s.ai].nam && !s.P[s.voi].nam; // cú đôi: hai người đứng sát lại giữa cảnh
const XX = (s, a) => { const P = s.P, x = P[a].x; if (!cap(s) || (a !== s.ai && a !== s.voi)) return x; const b = a === s.ai ? s.voi : s.ai, r = (NG ? 200 : 168) * s.cs; return s.giua + (x < P[b].x ? -r : r); };
const thay = (s, a) => ['can', 'trung'].includes(s.kieu) ? a === s.ai : cap(s) ? a === s.ai || a === s.voi : 1;
const ANH = {}; const LOP = document.createElement('canvas');
function quay(s, t) { // chọn khung: tính theo phần người chiếm trong màn hình, để luôn thấy bối cảnh
  const u = t - s.t0, k = u / (s.t1 - s.t0), P = s.P, min = Math.max(W / BW, H / BH) * 1.001; let L = Object.keys(P).filter(a => P[a].vao <= s.t1 && P[a].ra > s.t0), kieu = s.kieu;
  if (kieu === 'doi') L = [s.ai, s.voi || L.filter(a => a !== s.ai).sort((a, b) => Math.abs(P[a].x - P[s.ai].x) - Math.abs(P[b].x - P[s.ai].x))[0]].filter(Boolean); if (['trung', 'can'].includes(kieu)) L = [s.ai || L[0]].filter(Boolean);
  if (!L.length) L = Object.keys(P); const RG = NG || VU, x = L.map(a => XX(s, a)), a = Math.min(...x), b = Math.max(...x), ph = P[s.ai] || P[L[0]], cs = s.cs || .84, cao = 470 * cs, le = (NG ? 310 : 335) * cs, vua = W / (b - a + le); let cx = (a + b) / 2;
  const tl = { toan: RG ? .46 : .32, doi: RG ? .56 : .42, trung: RG ? .66 : .47, can: RG ? .86 : .58 }[kieu] || .5; let z = tl * H / cao, chan = RG ? .86 : .76; if (kieu === 'toan' || kieu === 'doi') z = Math.min(z, vua);
  if (kieu === 'toan' && (b - a + le) * Math.max(z, min) > W * 1.05) cx = s.ai && !s.moi && !ph.nam ? XX(s, s.ai) :  tron(a + W / 2 / min - le / 2, b - W / 2 / min + le / 2, mem(k)); // khung dọc mà đông người: lia ngang
  z = Math.max(z, min); z *= 1 + (kieu === 'toan' ? .04 : .05) * k; if (kieu === 'trung' && NG && !s.tia) cx += (ph.lat ? -1 : 1) * 110;
  if (s.k === 'mat' || (s.k === 'noi' && ph.e === 'soc' && kieu === 'can')) z *= tron(1.12, 1, mem(u / .18));
  let cy = (ph.nam ? 1010 : cap(s) ? s.sanY : kieu === 'toan' ? Math.max(...L.map(a => P[a].y)) : ph.y) - (chan - .5) * H / z; if (kieu === 'can') cy = (ph.nam ? 740 : ph.y - 326 * ph.s) + (RG ? .06 : .1) * H / z; if (ph.nam && kieu !== 'toan') { cx = RG ? 600 : 540; if (!RG) { z = min * (1.12 + .05 * k); cy = 800; } }
  let rung = 0; if (s.k === 'tat' && u > .42 && u < .8) rung = 16 * (1 - (u - .42) / .38); if (s.k === 'mat' && u < .3) rung = 10 * (1 - u / .3);
  z = Math.max(z, min); const hx = W / 2 / z, hy = H / 2 / z; return { z, cx: kep(cx, hx, BW - hx) + S_(t * 91) * rung / z, cy: kep(cy, hy, BH - hy) + S_(t * 113) * rung / z };
}
function ngvai(g, s, a, t) { // một người trong cú máy
  const p = s.P[a], u = t - s.t0; if (!(s.k === 'ke' && a === s.ai) && (p.vao > t + .001 || p.ra + 1 < t) || !thay(s, a)) return; const lang = s.k !== 'ke1' && s.k !== 'vao' && (s.i === undefined || s.k === 'ke' || s.ai !== a), e = !lang || s.k === 'mat' || s.k === 'tat' ? p.e : p.e === 'cuoi' ? 'n' : p.e === 'soc' ? (s.k === 'ke' ? 'thuong' : t - p.tg > 5 ? 'ngo' : 'soc') : p.e, noi = (s.k === 'noi' && s.ai === a) || (s.k === 'ke1' && p.noi), m = noi ? kep((ENV[Math.floor(t * 60)] || 0) * 1.05) : 0; let d = {}, x = XX(s, a), y = cap(s) ? s.sanY : p.y, cs = cap(s) ? s.cs : p.s;
  if (noi && !p.cu.filter(q => q !== 'nói').length) d = NOI_TAY[s.dem % 3](t); for (const q of p.cu) d = { ...d, ...CU[q](t - p.tg) }; let di = 0;
  if (s.k === 'vao' && s.ai === a) { const v = mem(u / .85); x = XX(s, a) + (1 - v) * (p.lat ? 520 : -520); di = v < 1 ? 13 : 0; d = {}; } if (s.k === 'ra' && s.ai === a) { x = XX(s, a) + mem(u) * (p.x > s.giua ? 700 : -700); di = 13; }
  if (s.k === 'tat') { if (a === s.ai) d = u < .3 ? { tayP: [tron(.3, 2.3, mem(u / .3)), .5], nghieng: -.08 } : { tayP: [tron(2.3, 1.1, mem((u - .3) / .12)), tron(.5, .2, mem((u - .3) / .12))], nghieng: tron(-.08, .16, mem((u - .3) / .12)) }; else if (a === s.voi && u > .42) { const v = mem((u - .42) / .12); d = { dau: -.42 * v + .2 * mem((u - .9) / .4), nghieng: -.16 * v, tayP: [.5, 2.3 * v] }; } }
  if (d.rung) x += S_(t * 50) * 3;
  const o = { x, y, s: cs, e, m, t: t + p.x * .013, lat: p.lat, di, ...d };
  if (p.nam) { g.save(); g.translate(440, 700); g.rotate(-1.3); g.translate(0, 326 * .8); nguoi(g, p.ma, { ...o, x: 0, y: 0, s: .8, bay: 1, lat: 0, tayP: [.2, .1], tayT: [.2, .1] }); g.restore(); duong(g, 'M560 662C700 640 860 690 992 748L1010 862C860 884 690 866 580 838C556 780 548 720 560 662Z', '#f4f7fb', 8); co(g, 640, 700, 760, 726, 900, 744, 6, '#b9c4d2'); co(g, 650, 790, 780, 814, 910, 812, 6, '#b9c4d2'); return; }
  if (d.quy) { g.save(); g.beginPath(); g.rect(x - 400, 0, 800, y + 10); g.clip(); nguoi(g, p.ma, { ...o, y: y + 60 * cs * d.quy }); g.restore(); } else nguoi(g, p.ma, o);
  if (p.do_) { g.save(); g.globalAlpha = .55; g.translate(x + (p.lat ? 54 : -54) * cs, y - 304 * cs); g.scale(cs / 1.3, cs / 1.3); for (let i = 0; i < 4; i++) elip(g, -16 + i * 11, -14, 5, 17, '#e0485a'); elip(g, 0, 12, 21, 15, '#e0485a'); g.restore(); }
}
function vach(t, a = .7) { G.save(); G.globalAlpha = a; const R = Math.hypot(W, H); for (let i = 0; i < 46; i++) { const k = i / 46 * TAU + S_(i * 9 + Math.floor(t * 14) * 3) * .06, r = .36 + .08 * Math.abs(S_(i * 5 + Math.floor(t * 14))); G.fillStyle = i % 2 ? '#fff' : DEN; G.beginPath(); G.moveTo(W / 2 + Math.cos(k) * r * W * 1.15, H * .45 + S_(k) * r * H * 1.1); G.lineTo(W / 2 + Math.cos(k - .025) * R, H * .45 + S_(k - .025) * R); G.lineTo(W / 2 + Math.cos(k + .025) * R, H * .45 + S_(k + .025) * R); G.fill(); } G.restore(); }
function mua(t) { G.save(); G.strokeStyle = 'rgba(200,220,245,.4)'; G.lineWidth = 3; G.beginPath(); for (let i = 0; i < 110; i++) { const x = (i * 197.3) % (W + 200), y = ((i * 311.7 + t * 2300) % (H + 200)) - 100; G.moveTo(x - y * .1, y); G.lineTo(x - y * .1 - 7, y + 62); } G.stroke(); G.restore(); }
function dau(s, x, y, t, m = '#d3222f', co_ = 92, r = -.05) { if (t < 0) return; const k = tron(2.4, 1, mem(t / .16)); G.save(); G.translate(x, y); G.rotate(r); G.scale(k, k); G.globalAlpha = kep(t / .1); G.font = CHU(co_); let w = G.measureText(s).width + 70; if (w > W * .86) { co_ *= W * .86 / w; G.font = CHU(co_); w = G.measureText(s).width + 70; } G.fillStyle = '#fffdf4'; G.beginPath(); G.roundRect(-w / 2, -co_ * .78, w, co_ * 1.56, 18); G.fill(); G.lineWidth = 12; G.strokeStyle = m; G.stroke(); G.fillStyle = m; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText(s, 0, 4); G.restore(); }
function viem(a) { const q = G.createRadialGradient(W / 2, H * .45, Math.min(W, H) * .35, W / 2, H * .45, Math.hypot(W, H) * .55); q.addColorStop(0, 'rgba(10,8,25,0)'); q.addColorStop(1, `rgba(10,8,25,${a})`); G.fillStyle = q; G.fillRect(0, 0, W, H); }
function xoay(s, t) { const u = t - s.t0; G.fillStyle = '#1a1046'; G.fillRect(0, 0, W, H); G.save(); G.translate(W / 2, H * .5); G.rotate(u * 2.4); for (let i = 26; i > 0; i--) { const r = i * i * 3.4; G.rotate(.33); G.fillStyle = ['#5b2bd6', '#ff5fa2', '#22c1ee', '#2a1878'][i % 4]; G.beginPath(); G.ellipse(0, 0, r, r * .82, 0, 0, TAU); G.fill(); } G.restore(); const z = tron(1.3, .3, kep(u / (s.dai || 2.3))) * (NG ? .8 : 1.1); nguoi(G, s.ma, { x: W / 2 + S_(u * 5) * 90, y: H * .5 + 230 * z, s: z, e: 'soc', t, bay: 1, xoay: u * 4.4, tayT: [2.3, .3], tayP: [2.3, .3], m: 1 }); const k = nay((u - .3) / .35); if (u > .3) { G.save(); G.translate(W / 2, H * (NG ? .2 : .24)); G.scale(k, k); let cx_ = 130; G.font = CHU(cx_); cx_ *= Math.min(1, W * .84 / G.measureText(s.s).width); vien(G, s.s, 0, 0, cx_, '#ffd93b', 28); G.restore(); } const het = (s.dai || 2.3) - .2; if (u > het) { G.fillStyle = `rgba(255,255,255,${kep((u - het) / .18)})`; G.fillRect(0, 0, W, H); } }
function phude(t) { const p = TL.phude.find(p => t >= p.a && t < p.b + .04); if (!p) return; const k = nay((t - p.a) / .14), co_ = NG ? 60 : VU ? 62 : 72, toi = NG ? 1500 : VU ? 1000 : 940; G.font = CHU(co_); let D = [p.tu]; if (G.measureText(p.tu.join(' ')).width > toi) { let b = 1e9; for (let i = 1; i < p.tu.length; i++) { const z = Math.max(G.measureText(p.tu.slice(0, i).join(' ')).width, G.measureText(p.tu.slice(i).join(' ')).width); if (z < b) { b = z; D = [p.tu.slice(0, i), p.tu.slice(i)]; } } } const tong = p.tu.join(' ').length, n_ = (t - p.a) / (p.b - p.a) * tong; let dem = 0; G.save(); G.translate(W / 2, NG ? 985 : VU ? H - 78 : 1580); if (VU && D.length > 1) G.translate(0, -34); G.scale(.88 + .12 * k, .88 + .12 * k); D.forEach((d, i) => { const y = (i - (D.length - 1) / 2) * co_ * 1.25; let x = -G.measureText(d.join(' ')).width / 2; for (const w of d) { const on = n_ >= dem && n_ < dem + w.length + 1; vien(G, w, x, y, co_, on ? (p.ke ? '#8fe3ff' : '#ffd93b') : '#fff', co_ * .24, DEN, 'left'); x += G.measureText(w + ' ').width; dem += w.length + 1; } }); G.restore(); }
function ve(t, ng) {
  NG = ng; VU = KB.kieu === 'ke' && !ng ? 1 : 0; W = ng ? 1920 : 1080; H = ng ? 1080 : VU ? 1240 : 1920; try { ve_(t, ng); } finally { if (VU) { const h = 1240; H = 1920; dai(h); } }
}
const DAI_T = 290;
function dai(h) { // hai dải tên phim trên và dưới
  G.resetTransform(); G.globalAlpha = 1; G.drawImage(C, 0, 0, W, h, 0, DAI_T, W, h); const K = KB.khung || [KB.ten, ''], ve1 = (y0, y1, s, f, yc) => { const q = G.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, '#2a1018'); q.addColorStop(1, '#5e0f1c'); G.fillStyle = y0 ? '#17130f' : q; if (y0) { const q2 = G.createLinearGradient(0, y0, 0, y1); q2.addColorStop(0, '#5e0f1c'); q2.addColorStop(1, '#17130f'); G.fillStyle = q2; } G.fillRect(0, y0, W, y1 - y0); if (!s) return; const tu = s.toUpperCase().split(' '); let D = [tu.join(' ')], z = 88; G.font = CHU(z); if (G.measureText(D[0]).width > W * 1.12 && tu.length > 3) { let b = 1e9; for (let i = 1; i < tu.length; i++) { const a = [tu.slice(0, i).join(' '), tu.slice(i).join(' ')], w = Math.max(...a.map(x => G.measureText(x).width)); if (w < b) { b = w; D = a; } } } const w = Math.max(...D.map(x => G.measureText(x).width)); z = Math.min(z, z * W * .93 / w); D.forEach((x, i) => vien(G, x, W / 2, yc + (i - (D.length - 1) / 2) * z * 1.16, z, f, 16)); };
  ve1(0, DAI_T, K[0], '#ffd93b', DAI_T - 104); ve1(DAI_T + h, 1920, K[1], '#fff', DAI_T + h + 118); G.fillStyle = '#ffd93b'; G.fillRect(0, DAI_T - 6, W, 6); G.fillRect(0, DAI_T + h, W, 6);
}
function ve_(t, ng) { t = Math.max(0, Math.min(t, TL.T - .001)); const s = TL.cu.find(s => t >= s.t0 && t < s.t1) || TL.cu[TL.cu.length - 1], u = t - s.t0; G.resetTransform(); G.globalAlpha = 1; if (s.k === 'xoay') { xoay(s, t); if (KB.kieu === 'ke') phude(t); return; }
  if (s.k === 'hinh') { G.save(); const z = 1.25 * Math.max(W / BW, H / BH); G.filter = 'blur(7px) brightness(.62)'; G.drawImage(ANH[s.nen], W / 2 - BW * z / 2, H / 2 - BH * z / 2, BW * z, BH * z); G.filter = 'none'; G.translate(W / 2, H * .43); for (let i = 0; i < 14; i++) { G.rotate(TAU / 14); G.fillStyle = 'rgba(255,225,130,.13)'; G.beginPath(); G.moveTo(0, 0); G.lineTo(-90, -1400); G.lineTo(90, -1400); G.fill(); } const k = nay(u / .32) * (H / 1240) * (NG ? 1.25 : 1.35) * (1 + .03 * u); G.rotate(S_(t * 2.1) * .03); G.scale(k, k); DO[s.hinh](G, s.chu, u); G.restore(); phude(t); return; }
  const q = quay(s, t), T = g => g.setTransform(q.z, 0, 0, q.z, W / 2 - q.cx * q.z, H / 2 - q.cy * q.z); T(G); if (s.tia) { G.resetTransform(); G.fillStyle = '#b3162a'; G.fillRect(0, 0, W, H); G.save(); G.translate(W / 2, H * .5); G.rotate(t * .2); for (let i = 0; i < 16; i++) { G.rotate(TAU / 16); G.fillStyle = '#ffb52e'; G.beginPath(); G.moveTo(0, 0); G.lineTo(-170, -1800); G.lineTo(170, -1800); G.fill(); } G.restore(); T(G); } else G.drawImage(ANH[s.nen], 0, 0, BW, BH);
  const A = Object.keys(s.P).sort((a, b) => s.P[a].y - s.P[b].y || (a === s.ai) - (b === s.ai)), toi = TOI[s.nen]; if (toi) { if (LOP.width !== W || LOP.height !== H) { LOP.width = W; LOP.height = H; } const g = LOP.getContext('2d'); g.globalCompositeOperation = 'source-over'; g.resetTransform(); g.clearRect(0, 0, W, H); T(g); A.forEach(a => ngvai(g, s, a, t)); g.resetTransform(); g.globalCompositeOperation = 'source-atop'; g.fillStyle = `rgba(16,20,48,${toi})`; g.fillRect(0, 0, W, H); G.resetTransform(); G.drawImage(LOP, 0, 0); } else A.forEach(a => ngvai(G, s, a, t));
  if (s.k === 'tat' && u > .4 && u < .75) { const p = s.P[s.voi]; T(G); G.translate(XX(s, s.voi) + (p.lat ? -85 : 85) * s.cs, s.sanY - 323 * s.cs); G.scale(s.cs / 1.3, s.cs / 1.3); G.rotate(u * 3); const z = nay((u - .4) / .15); G.scale(z, z); G.beginPath(); for (let i = 0; i < 16; i++) { const r = i % 2 ? 52 : 120, k = i / 16 * TAU; G.lineTo(Math.cos(k) * r, S_(k) * r); } G.closePath(); G.fillStyle = '#ffd93b'; G.fill(); G.lineWidth = 9; G.strokeStyle = DEN; G.stroke(); }
  G.resetTransform(); if (s.nen === 'cong_biet_thu_mua') mua(t); if (s.k === 'ke') viem(.62); if (s.k === 'mat' || (s.k === 'tat' && u > .42 && u < 1) || (s.k === 'noi' && s.kieu !== 'toan' && ['soc', 'gian'].includes(s.P[s.ai].e) && u < .55)) vach(t, .6);
  if (s.moi && u < .22) { G.fillStyle = `rgba(255,255,255,${1 - u / .22})`; G.fillRect(0, 0, W, H); } if (s.chu) dau(s.chu, W / 2, NG ? 150 : 430, u - .25, '#d3222f', NG ? 84 : 100);
  if (s.k === 'ket') { const c = kep((u - .25) / .35); G.fillStyle = `rgba(12,10,26,${c * .7})`; G.fillRect(0, 0, W, H); G.save(); G.globalAlpha = c; s.s.forEach((x, i) => { let z = i ? (NG ? 54 : 52) : (NG ? 92 : 82); G.font = CHU(z); const w = G.measureText(x).width; if (w > W * .9) z *= W * .9 / w; vien(G, x, W / 2, H * .45 + i * (NG ? 110 : 120), z, i ? '#fff' : '#ffd93b', z * .2); }); G.restore(); }
  if (window.SHOW_BRAND !== false && KB.ten.trim() && !VU) { G.save(); const z = NG ? 30 : 38; G.font = CHU(z); const w = G.measureText(KB.ten).width + 56, x = NG ? 40 + w / 2 : W / 2, y = NG ? 62 : 200; G.fillStyle = 'rgba(18,14,12,.78)'; G.beginPath(); G.roundRect(x - w / 2, y - z, w, z * 2, z); G.fill(); vien(G, KB.ten, x, y + 2, z, "#ffd93b", .1); G.restore(); } phude(t);
}
let DUONG = n => n.startsWith('cu/') ? `../ke_chuyen/nen/${n.slice(3)}.jpg` : `nen/${n}.jpg`;
function bia(ng) { const s = TL.cu.find(s => s.k === 'tat') || TL.cu.find(s => s.k === 'mat') || TL.cu.find(s => s.k === 'noi' && s.P[s.ai].e === 'soc' && s.t0 > 3) || TL.cu.find(s => s.P) || TL.cu[0], pd = TL.phude, ten = KB.ten; TL.phude = []; KB.ten = ' '; ve(s.t0 + Math.min(.62, (s.t1 - s.t0) * .5), ng); TL.phude = pd; KB.ten = ten; if (KB.kieu === 'ke' && !ng) return; const q = G.createLinearGradient(0, H * .55, 0, H); q.addColorStop(0, 'rgba(10,8,20,0)'); q.addColorStop(1, 'rgba(10,8,20,.9)'); G.fillStyle = q; G.fillRect(0, 0, W, H); const co_ = ng ? 130 : 124; G.font = CHU(co_); const tu = ten.toUpperCase().split(' '), D = []; for (const w of tu) { const d = D[D.length - 1]; if (d && G.measureText([...d, w].join(' ')).width < W * .88) d.push(w); else D.push([w]); } D.forEach((d, i) => vien(G, d.join(' '), W / 2, H * (ng ? .9 : .84) - (D.length - 1 - i) * co_ * 1.15, co_, i % 2 ? '#fff' : '#ffd93b', 30)); }
function veNenProc(n) {
  const cv = document.createElement('canvas'); cv.width = BW; cv.height = BH; const g = cv.getContext('2d');
  const OL = '#1e1b24';
  const box = (x, y, w, h, f, lw = 5, r = 0) => {
    g.beginPath(); if (r) g.roundRect(x, y, w, h, r); else g.rect(x, y, w, h);
    if (f) { g.fillStyle = f; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = OL; g.stroke(); }
  };
  const lin = (x0, y0, x1, y1, ...st) => {
    const q = g.createLinearGradient(x0, y0, x1, y1); st.forEach(([p, c]) => q.addColorStop(p, c)); return q;
  };
  const san = (y0, c1, c2, tile = 160, line = 'rgba(0,0,0,.12)') => {
    g.fillStyle = lin(0, y0, 0, BH, [0, c1], [1, c2]); g.fillRect(0, y0, BW, BH - y0);
    g.strokeStyle = line; g.lineWidth = 3;
    for (let i = -8; i <= 8; i++) { g.beginPath(); g.moveTo(BW / 2 + i * tile, y0); g.lineTo(BW / 2 + i * tile * 2.15, BH); g.stroke(); }
    for (let y = y0 + 55; y < BH; y += 78) { g.beginPath(); g.moveTo(0, y); g.lineTo(BW, y); g.stroke(); }
    g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, y0, BW, 12);
    g.strokeStyle = OL; g.lineWidth = 5; g.beginPath(); g.moveTo(0, y0); g.lineTo(BW, y0); g.stroke();
  };
  const cay = (x, y, s = 1) => {
    g.save(); g.translate(x, y); g.scale(s, s);
    box(-38, -76, 76, 76, '#b06d46', 5, 10); box(-44, -88, 88, 18, '#c87e52', 5, 6);
    g.lineWidth = 10; g.strokeStyle = '#6b4226'; g.beginPath(); g.moveTo(0, -86); g.lineTo(0, -210); g.stroke();
    [[-36, -180, 44, '#2d7a47'], [34, -172, 42, '#349154'], [0, -238, 52, '#3da35d'], [-22, -218, 36, '#4cb86e'], [28, -220, 34, '#2c7545']].forEach(([cx, cy, r, c]) => {
      g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.fillStyle = c; g.fill(); g.lineWidth = 5; g.strokeStyle = OL; g.stroke();
    }); g.restore();
  };
  const citySky = (x, y, w, h, night = 0) => {
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    g.fillStyle = night ? lin(0, y, 0, y + h, [0, '#091126'], [.65, '#1d2b57'], [1, '#314075']) : lin(0, y, 0, y + h, [0, '#4fa2df'], [.7, '#9dd5f7'], [1, '#ffe6be']);
    g.fillRect(x, y, w, h);
    if (night) {
      g.fillStyle = '#fef3c7'; g.beginPath(); g.arc(x + w * .78, y + h * .22, 42, 0, Math.PI * 2); g.fill();
      for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(255,255,255,.7)'; g.fillRect(x + (i * 197) % w, y + (i * 73) % (h * .45), 4, 4); }
    } else {
      g.fillStyle = 'rgba(255,255,255,.78)';
      [[.2, .22, 110], [.56, .18, 90], [.82, .3, 85]].forEach(([px, py, r]) => {
        g.beginPath(); g.arc(x + w * px, y + h * py, r * .45, 0, Math.PI * 2); g.arc(x + w * px + 40, y + h * py - 10, r * .55, 0, Math.PI * 2); g.arc(x + w * px + 88, y + h * py + 4, r * .4, 0, Math.PI * 2); g.fill();
      });
    }
    for (let bx = x - 20; bx < x + w + 20; bx += 92) {
      const bh = 160 + Math.abs(Math.sin(bx * .017)) * 310, bw = 72 + (bx % 30);
      g.fillStyle = night ? '#0f172a' : '#7b9ab8'; g.fillRect(bx, y + h - bh, bw, bh);
      g.strokeStyle = night ? '#1e293b' : '#587491'; g.lineWidth = 3; g.strokeRect(bx, y + h - bh, bw, bh);
      for (let wy = y + h - bh + 20; wy < y + h - 18; wy += 30) for (let wx = bx + 12; wx < bx + bw - 14; wx += 22) {
        g.fillStyle = night ? (((wx + wy) * 7) % 5 === 0 ? '#fde68a' : '#1e3a5f') : 'rgba(235,248,255,.65)';
        g.fillRect(wx, wy, 12, 16);
      }
    }
    g.restore();
    box(x, y, w, h, null, 10);
  };
  const denTreo = (x, y, l = 190, c = '#fef3c7') => {
    g.lineWidth = 5; g.strokeStyle = OL; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, y); g.stroke();
    g.fillStyle = lin(x, y, x, y + l, [0, 'rgba(255,245,190,.35)'], [1, 'rgba(255,245,190,0)']);
    g.beginPath(); g.moveTo(x - 28, y + 18); g.lineTo(x + 28, y + 18); g.lineTo(x + 150, y + l + 240); g.lineTo(x - 150, y + l + 240); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(x - 42, y + 26); g.quadraticCurveTo(x, y - 16, x + 42, y + 26); g.closePath(); g.fillStyle = '#334155'; g.fill(); g.stroke();
    g.beginPath(); g.arc(x, y + 26, 14, 0, Math.PI); g.fillStyle = c; g.fill();
  };

  if (n === 'proc/khoang_may_bay') {
    // Nội thất khoang máy bay hiện đại nhìn dọc lối đi sạch thoáng, ngoài cửa sổ là mây giông kịch tính
    g.fillStyle = lin(0, 0, 0, 1000, [0, '#cbd5e1'], [.5, '#e2e8f0'], [1, '#b8c4d4']); g.fillRect(0, 0, BW, 1020);
    // Hộc hành lý cong hai bên trần
    g.fillStyle = '#f1f5f9'; g.strokeStyle = OL; g.lineWidth = 6;
    g.beginPath(); g.moveTo(0, 0); g.lineTo(BW, 0); g.lineTo(BW, 250); g.quadraticCurveTo(BW / 2, 110, 0, 250); g.closePath(); g.fill(); g.stroke();
    // Đèn trần dọc khoang
    g.fillStyle = '#38bdf8'; g.globalAlpha = .42; g.beginPath(); g.moveTo(560, 165); g.lineTo(1860, 165); g.lineTo(1760, 220); g.lineTo(660, 220); g.closePath(); g.fill(); g.globalAlpha = 1;
    // Đường phân chia hộc hành lý
    for (let i = 1; i <= 7; i++) { const xx = i * BW / 8; g.beginPath(); g.moveTo(xx, 110); g.lineTo(xx, 238); g.strokeStyle = '#64748b'; g.lineWidth = 4; g.stroke(); }
    // Cửa sổ máy bay bầu dục ngoài trời mây giông
    [130, 340, 2000, 2210].forEach(wx => {
      box(wx - 14, 340, 128, 196, '#94a3b8', 6, 56);
      g.save(); g.beginPath(); g.roundRect(wx, 354, 100, 168, 46); g.clip();
      g.fillStyle = lin(0, 354, 0, 522, [0, '#1e3a5f'], [.55, '#475569'], [1, '#cbd5e1']); g.fillRect(wx, 354, 100, 168);
      g.fillStyle = '#f8fafc'; g.beginPath(); g.arc(wx + 20, 480, 42, 0, Math.PI * 2); g.arc(wx + 75, 490, 48, 0, Math.PI * 2); g.fill();
      g.restore(); box(wx, 354, 100, 168, null, 5, 46);
    });
    // Cửa buồng lái phía sau giữa
    box(970, 290, 480, 690, '#64748b', 7, 16); box(998, 318, 424, 650, '#475569', 5, 8);
    box(1135, 380, 150, 96, '#1e293b', 4, 8); g.fillStyle = '#ef4444'; g.fillRect(1152, 412, 116, 16); g.fillStyle = '#f8fafc'; g.fillRect(1162, 438, 96, 10);
    // Dải ghế máy bay xanh navy hai bên (không chắn vùng đứng giữa 660..1760)
    const seat = (x, y, s = 1) => {
      g.save(); g.translate(x, y); g.scale(s, s);
      box(0, 0, 230, 360, '#1e3a8a', 6, 26); box(18, 22, 194, 78, '#f8fafc', 4, 16);
      box(-14, 240, 258, 125, '#172554', 6, 20); box(-22, 260, 28, 110, '#334155', 4, 8); box(224, 260, 28, 110, '#334155', 4, 8);
      g.restore();
    };
    [70, 320, 1870, 2120].forEach((sx, idx) => seat(sx, 540, idx === 1 || idx === 2 ? .96 : 1));
    [10, 240, 1940, 2170].forEach(sx => seat(sx, 670, 1.06));
    // Thảm lối đi máy bay
    san(980, '#334155', '#1e293b', 180, 'rgba(255,255,255,.06)');
    g.fillStyle = '#1e40af'; g.beginPath(); g.moveTo(860, 980); g.lineTo(1560, 980); g.lineTo(1820, BH); g.lineTo(600, BH); g.closePath(); g.fill();
    g.strokeStyle = '#60a5fa'; g.lineWidth = 6; g.beginPath(); g.moveTo(890, 980); g.lineTo(660, BH); g.moveTo(1530, 980); g.lineTo(1760, BH); g.stroke();
    return cv;
  }

  if (n === 'proc/toa_an') {
    // Pháp đình uy nghiêm ốp gỗ gụ, cửa sổ vòm ánh sáng xiên, bàn thẩm phán & cán cân đồng
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f3e7d3'], [1, '#dfcfb4']); g.fillRect(0, 0, BW, 1020);
    // Ốp tường gỗ bên dưới
    g.fillStyle = '#5c3317'; g.fillRect(0, 560, BW, 460); g.strokeStyle = OL; g.lineWidth = 5; g.strokeRect(0, 560, BW, 460);
    for (let x = 60; x < BW; x += 210) box(x, 600, 170, 360, '#6e3d1d', 4, 8);
    // Cửa sổ vòm hai bên
    [190, 1960].forEach(wx => {
      g.save(); g.beginPath(); g.roundRect(wx, 110, 270, 420, [135, 135, 8, 8]); g.clip();
      g.fillStyle = lin(0, 110, 0, 530, [0, '#bae6fd'], [1, '#fef9c3']); g.fillRect(wx, 110, 270, 420);
      g.strokeStyle = '#451a03'; g.lineWidth = 10; g.beginPath(); g.moveTo(wx + 135, 110); g.lineTo(wx + 135, 530); g.moveTo(wx, 310); g.lineTo(wx + 270, 310); g.stroke();
      g.restore(); g.beginPath(); g.roundRect(wx, 110, 270, 420, [135, 135, 8, 8]); g.lineWidth = 10; g.strokeStyle = '#451a03'; g.stroke();
    });
    // Cột gỗ trang trí
    [620, 1740].forEach(cx => { box(cx, 60, 68, 960, '#7c431f', 5); box(cx - 12, 48, 92, 34, '#924f25', 5); });
    // Huy hiệu cán cân công lý bằng đồng trên tường giữa
    g.save(); g.translate(1210, 250);
    g.beginPath(); g.arc(0, 0, 96, 0, Math.PI * 2); g.fillStyle = '#451a03'; g.fill(); g.lineWidth = 10; g.strokeStyle = '#d97706'; g.stroke();
    g.strokeStyle = '#fbbf24'; g.lineWidth = 8;
    g.beginPath(); g.moveTo(0, -56); g.lineTo(0, 52); g.moveTo(-48, -28); g.lineTo(48, -28); g.moveTo(-26, 52); g.lineTo(26, 52); g.stroke();
    [-48, 48].forEach(sx => { g.beginPath(); g.moveTo(sx, -28); g.lineTo(sx - 18, 12); g.moveTo(sx, -28); g.lineTo(sx + 18, 12); g.stroke(); g.beginPath(); g.arc(sx, 12, 18, 0, Math.PI); g.stroke(); });
    g.restore();
    // Bục thẩm phán chính diện phía sau (thấp gọn để không che nhân vật)
    box(760, 620, 900, 390, '#783f1d', 6, 8); box(730, 595, 960, 40, '#9a5324', 6, 8);
    box(810, 670, 370, 280, '#5e2f13', 4, 6); box(1240, 670, 370, 280, '#5e2f13', 4, 6);
    // Cái búa gỗ trên mặt bàn thẩm phán
    box(1165, 578, 86, 18, '#451a03', 3, 4); box(1180, 540, 22, 42, '#92400e', 3, 4);
    // Lan can hai bên & sàn đá cẩm thạch
    box(40, 810, 480, 210, '#6e3d1d', 5); box(20, 790, 520, 28, '#9a5324', 5, 6);
    box(1900, 810, 480, 210, '#6e3d1d', 5); box(1880, 790, 520, 28, '#9a5324', 5, 6);
    san(1015, '#e7d9c6', '#c9b69c', 175, 'rgba(69,26,3,.14)');
    return cv;
  }

  if (n === 'proc/cua_hang_thoi_trang') {
    // Boutique thời trang sáng sang trọng với giá treo quần áo hai bên, vòm tường kem & quầy kính
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#fff7ed'], [1, '#f3e5d8']); g.fillRect(0, 0, BW, 1020);
    // Vòm tường kem trang trí
    [220, 860, 1560].forEach(ax => {
      g.fillStyle = '#ede0d4'; g.beginPath(); g.roundRect(ax, 140, 520, 880, [260, 260, 0, 0]); g.fill();
      g.lineWidth = 4; g.strokeStyle = '#d6b89c'; g.stroke();
    });
    // Giá treo quần áo vàng đồng bên trái & phải
    const rack = (x, cols) => {
      g.strokeStyle = '#b48a3e'; g.lineWidth = 10;
      g.beginPath(); g.moveTo(x, 340); g.lineTo(x + 420, 340); g.moveTo(x + 20, 340); g.lineTo(x + 20, 990); g.moveTo(x + 400, 340); g.lineTo(x + 400, 990); g.stroke();
      cols.forEach((c, i) => {
        const cx = x + 65 + i * 74;
        g.strokeStyle = OL; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, 340); g.lineTo(cx, 376); g.stroke();
        g.beginPath(); g.moveTo(cx - 26, 378); g.lineTo(cx + 26, 378); g.lineTo(cx + 34, 650 + (i % 2) * 80); g.lineTo(cx - 34, 650 + (i % 2) * 80); g.closePath();
        g.fillStyle = c; g.fill(); g.stroke();
      });
    };
    rack(90, ['#be123c', '#f59e0b', '#1e293b', '#f8fafc', '#ec4899']);
    rack(1910, ['#0f766e', '#7c3aed', '#fda4af', '#334155', '#fef3c7']);
    // Gương vòm sang trọng giữa nền sau
    g.save(); g.beginPath(); g.roundRect(1040, 210, 340, 740, [170, 170, 10, 10]); g.clip();
    g.fillStyle = lin(1040, 210, 1380, 950, [0, '#e0f2fe'], [.5, '#f8fafc'], [1, '#e2e8f0']); g.fillRect(1040, 210, 340, 740);
    g.fillStyle = 'rgba(255,255,255,.55)'; g.beginPath(); g.moveTo(1060, 210); g.lineTo(1160, 210); g.lineTo(1040, 560); g.closePath(); g.fill();
    g.restore(); g.beginPath(); g.roundRect(1040, 210, 340, 740, [170, 170, 10, 10]); g.lineWidth = 10; g.strokeStyle = '#b48a3e'; g.stroke();
    // Đèn thả tròn & cây xanh
    [660, 1210, 1760].forEach(lx => denTreo(lx, 170, 190, '#fef9c3'));
    cay(650, 995, .95); cay(1770, 995, .95);
    san(1015, '#e6cfb5', '#cfa982', 160, 'rgba(92,51,23,.13)');
    g.beginPath(); g.ellipse(1210, 1140, 480, 82, 0, 0, Math.PI * 2); g.fillStyle = 'rgba(255,247,237,.65)'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#d6b89c'; g.stroke();
    return cv;
  }

  if (n === 'proc/phong_tam_ly') {
    // Phòng tư vấn tâm lý ấm áp tông xanh xô thơm & kem, cửa sổ rèm voan, tủ sách & ghế bành
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#dcebe1'], [1, '#b9d6c4']); g.fillRect(0, 0, BW, 1020);
    // Cửa sổ nắng dịu bên trái
    g.save(); g.beginPath(); g.rect(180, 160, 580, 560); g.clip();
    g.fillStyle = lin(0, 160, 0, 720, [0, '#bae6fd'], [1, '#fef9c3']); g.fillRect(180, 160, 580, 560);
    g.fillStyle = '#4ade80'; g.beginPath(); g.arc(280, 660, 180, 0, Math.PI * 2); g.arc(540, 690, 210, 0, Math.PI * 2); g.fill();
    g.restore(); box(180, 160, 580, 560, null, 10);
    // Rèm voan kem hai mép cửa sổ
    g.fillStyle = 'rgba(255,253,245,.88)'; box(150, 145, 96, 760, 'rgba(255,253,245,.88)', 4, 16); box(694, 145, 96, 760, 'rgba(255,253,245,.88)', 4, 16);
    // Tủ sách gỗ ấm bên phải
    box(1700, 200, 520, 790, '#7c5338', 6, 8);
    const bkC = ['#ef4444', '#f59e0b', '#3b82f6', '#10b981', '#fef3c7', '#6366f1', '#ec4899'];
    for (let r = 0; r < 4; r++) {
      const sy = 250 + r * 175; box(1725, sy + 125, 470, 22, '#5c3b26', 4);
      for (let b = 0; b < 9; b++) box(1738 + b * 48, sy + 20 + (b % 3) * 14, 38, 105 - (b % 3) * 14, bkC[(b + r * 2) % bkC.length], 3, 4);
    }
    // Tranh lá cây tối giản giữa tường
    box(990, 230, 440, 340, '#fffdf7', 8, 8);
    g.fillStyle = '#4d7c5f'; g.beginPath(); g.ellipse(1150, 400, 70, 115, -.3, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#84a98c'; g.beginPath(); g.ellipse(1260, 420, 62, 102, .35, 0, Math.PI * 2); g.fill();
    // Ghế bành êm ái hai góc & cây xanh
    box(150, 740, 300, 250, '#d97757', 6, 36); box(130, 860, 340, 130, '#c86446', 6, 26);
    box(1970, 740, 300, 250, '#d97757', 6, 36); box(1950, 860, 340, 130, '#c86446', 6, 26);
    cay(560, 995, 1.0); cay(1610, 995, .95);
    san(1015, '#e8d5bd', '#c7ad8d', 160, 'rgba(92,59,38,.12)');
    g.beginPath(); g.ellipse(1210, 1145, 560, 90, 0, 0, Math.PI * 2); g.fillStyle = '#f5ebe0'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#d4a373'; g.stroke();
    return cv;
  }

  if (n === 'proc/phong_gym') {
    // Phòng tập gym hiện đại: tường gương sáng, gạch xám công nghiệp, giá tạ & bao cát hai bên
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#27272a'], [1, '#18181b']); g.fillRect(0, 0, BW, 1020);
    // Dải gạch công nghiệp bên trên
    g.strokeStyle = '#3f3f46'; g.lineWidth = 2;
    for (let y = 0; y < 240; y += 40) for (let x = (y % 80 ? 0 : -45); x < BW; x += 90) g.strokeRect(x, y, 90, 40);
    // Mảng gương lớn ở giữa tường
    box(460, 210, 1500, 770, lin(460, 210, 1960, 980, [0, '#334155'], [.45, '#64748b'], [1, '#1e293b']), 10);
    g.fillStyle = 'rgba(255,255,255,.1)'; g.beginPath(); g.moveTo(640, 210); g.lineTo(860, 210); g.lineTo(520, 980); g.lineTo(460, 980); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(1440, 210); g.lineTo(1560, 210); g.lineTo(1220, 980); g.lineTo(1100, 980); g.closePath(); g.fill();
    // Đèn LED lục giác / thanh sáng trên trần
    [400, 950, 1470, 2020].forEach(lx => { box(lx - 130, 80, 260, 18, '#fef08a', 0, 9); });
    // Giá tạ đơn bên trái
    box(80, 620, 340, 380, '#27272a', 6, 8);
    for (let r = 0; r < 2; r++) {
      const ry = 690 + r * 140;
      for (let i = 0; i < 4; i++) { box(105 + i * 76, ry, 54, 42, '#09090b', 4, 8); box(122 + i * 76, ry + 14, 20, 14, '#71717a', 2); }
    }
    // Bao cát đỏ & khung tạ bên phải
    g.lineWidth = 8; g.strokeStyle = '#71717a'; g.beginPath(); g.moveTo(2120, 0); g.lineTo(2120, 260); g.stroke();
    box(2050, 260, 140, 470, '#dc2626', 7, 36); box(2050, 340, 140, 30, '#18181b', 4);
    box(1960, 740, 300, 260, '#3f3f46', 6, 10);
    // Sàn cao su tập gym + vạch đỏ thể thao
    san(1015, '#27272a', '#09090b', 180, 'rgba(255,255,255,.06)');
    g.fillStyle = '#dc2626'; g.globalAlpha = .5; g.fillRect(0, 1018, BW, 16); g.globalAlpha = 1;
    return cv;
  }

  if (n === 'proc/truong_quay_thoi_su') {
    // Trường quay bản tin truyền hình: màn hình LED bản đồ thế giới rực sáng, ánh đèn studio & sàn bóng
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#0b1938'], [.6, '#132f6b'], [1, '#09152e']); g.fillRect(0, 0, BW, 1020);
    // Màn hình cong LED bản đồ thế giới cách điệu
    box(180, 150, 2060, 690, lin(180, 150, 2240, 840, [0, '#0c4a6e'], [.5, '#0284c7'], [1, '#1e3a8a']), 10, 22);
    g.strokeStyle = 'rgba(186,230,253,.22)'; g.lineWidth = 2;
    for (let x = 260; x < 2200; x += 95) { g.beginPath(); g.moveTo(x, 155); g.lineTo(x, 835); g.stroke(); }
    for (let y = 210; y < 835; y += 78) { g.beginPath(); g.moveTo(185, y); g.lineTo(2235, y); g.stroke(); }
    // Các mảng lục địa cách điệu & vòng tròn radar
    g.fillStyle = 'rgba(125,211,252,.28)';
    [[540, 360, 220, 110], [1180, 350, 290, 130], [1760, 410, 210, 120], [820, 600, 130, 140], [1560, 620, 160, 95]].forEach(([x, y, rx, ry]) => {
      g.beginPath(); g.ellipse(x, y, rx, ry, -.15, 0, Math.PI * 2); g.fill();
    });
    g.strokeStyle = 'rgba(248,113,113,.8)'; g.lineWidth = 6; g.beginPath(); g.arc(1210, 495, 220, 0, Math.PI * 2); g.stroke();
    g.strokeStyle = 'rgba(56,189,248,.75)'; g.lineWidth = 4; g.beginPath(); g.arc(1210, 495, 295, -.4, 2.2); g.stroke();
    // Dải đỏ truyền hình chạy ngang phía dưới màn LED
    g.fillStyle = '#dc2626'; g.fillRect(184, 780, 2052, 34);
    // Đèn studio trần
    [420, 820, 1210, 1600, 2000].forEach(lx => denTreo(lx, 65, 160, '#7dd3fc'));
    // Sàn bóng phản chiếu ánh xanh
    san(1015, '#1e3a5f', '#091124', 180, 'rgba(125,211,252,.18)');
    return cv;
  }

  if (n === 'proc/nha_hang_sang') {
    // Nhà hàng fine dining ấm áp: cửa sổ đêm lung linh, đèn chùm pha lê, bàn trải khăn trắng hai bên
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#2a1215'], [1, '#4c1d24']); g.fillRect(0, 0, BW, 1020);
    // Ốp gỗ nâu sẫm chân tường
    g.fillStyle = '#361519'; g.fillRect(0, 620, BW, 400); g.strokeStyle = '#92400e'; g.lineWidth = 4; g.strokeRect(0, 620, BW, 400);
    // Cửa sổ phố đêm hai bên
    [130, 1650].forEach(wx => citySky(wx, 120, 640, 560, 1));
    // Đèn chùm pha lê giữa trần
    g.save(); g.translate(1210, 0);
    g.lineWidth = 6; g.strokeStyle = '#d97706'; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 160); g.stroke();
    g.fillStyle = '#fde68a'; g.globalAlpha = .16; g.beginPath(); g.arc(0, 210, 320, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
    [-160, -80, 0, 80, 160].forEach((dx, i) => {
      g.strokeStyle = '#f59e0b'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 140); g.quadraticCurveTo(dx * .5, 225, dx, 185); g.stroke();
      g.fillStyle = '#fef3c7'; g.beginPath(); g.arc(dx, 175 - (i === 2 ? 12 : 0), 14, 0, Math.PI * 2); g.fill();
    });
    g.restore();
    // Bàn ăn khăn trắng + nến & ly rượu ở hai cánh (vùng giữa 600..1820 để thoáng)
    [110, 1930].forEach(tx => {
      box(tx, 760, 380, 250, '#fafaf9', 5, 10); box(tx - 16, 745, 412, 34, '#ffffff', 5, 10);
      box(tx + 178, 695, 24, 52, '#fef08a', 3); g.fillStyle = '#fb923c'; g.beginPath(); g.ellipse(tx + 190, 682, 8, 16, 0, 0, Math.PI * 2); g.fill();
      // 2 ly rượu vang
      [tx + 90, tx + 290].forEach(gx => { g.strokeStyle = '#e2e8f0'; g.lineWidth = 4; g.beginPath(); g.moveTo(gx, 745); g.lineTo(gx, 712); g.stroke(); g.fillStyle = '#9f1239'; g.beginPath(); g.arc(gx, 700, 15, 0, Math.PI); g.fill(); });
    });
    cay(620, 995, .9); cay(1800, 995, .9);
    san(1015, '#4c2c24', '#271512', 175, 'rgba(251,191,36,.12)');
    return cv;
  }

  if (n === 'proc/penthouse') {
    // Penthouse tầng cao về đêm: kính panorama nhìn toàn cảnh thành phố, đèn chùm hiện đại & kệ rượu
    g.fillStyle = '#0f172a'; g.fillRect(0, 0, BW, 1020);
    citySky(300, 90, 1820, 900, 1);
    // Rèm cao cấp sang trọng hai mép kính
    box(240, 60, 120, 960, '#cbd5e1', 5, 14); box(2060, 60, 120, 960, '#cbd5e1', 5, 14);
    // Đèn chùm vòng vàng giữa trần
    g.save(); g.translate(1210, 130); g.strokeStyle = '#fbbf24'; g.lineWidth = 8;
    g.beginPath(); g.ellipse(0, 40, 260, 34, 0, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.ellipse(0, 110, 150, 24, 0, 0, Math.PI * 2); g.stroke();
    g.restore();
    // Khung tường đá cẩm thạch & kệ rượu hai bên
    box(0, 0, 260, 1020, '#1e293b', 5); box(2160, 0, 260, 1020, '#1e293b', 5);
    [250, 410, 570, 730].forEach(sy => { box(32, sy, 196, 16, '#fbbf24', 3); box(2192, sy, 196, 16, '#fbbf24', 3); });
    cay(500, 995, 1.0); cay(1920, 995, 1.0);
    san(1015, '#334155', '#0f172a', 190, 'rgba(255,255,255,.12)');
    g.beginPath(); g.ellipse(1210, 1150, 580, 92, 0, 0, Math.PI * 2); g.fillStyle = 'rgba(241,245,249,.22)'; g.fill();
    return cv;
  }

  if (n === 'proc/san_giao_dich') {
    // Sàn giao dịch tài chính: bảng biểu đồ nến xanh/đỏ trực quan lớn (không chữ banner thô)
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#071326'], [1, '#0f2547']); g.fillRect(0, 0, BW, 1020);
    box(160, 110, 2100, 680, '#081a33', 10, 18);
    g.strokeStyle = 'rgba(56,189,248,.16)'; g.lineWidth = 2;
    for (let x = 250; x < 2220; x += 110) { g.beginPath(); g.moveTo(x, 120); g.lineTo(x, 780); g.stroke(); }
    for (let y = 180; y < 780; y += 85) { g.beginPath(); g.moveTo(170, y); g.lineTo(2250, y); g.stroke(); }
    // Biểu đồ nến tăng giảm & đường trung bình
    let py = 560; g.beginPath();
    for (let i = 0; i < 34; i++) {
      const cx = 240 + i * 58, up = (i * 7 + 3) % 5 !== 0 && (i < 14 || i > 20), dy = up ? -26 : 32;
      const ny = Math.max(190, Math.min(700, py + dy * (0.7 + Math.abs(Math.sin(i)))));
      const col = ny < py ? '#22c55e' : '#ef4444';
      g.strokeStyle = col; g.lineWidth = 4; g.beginPath(); g.moveTo(cx, Math.min(py, ny) - 24); g.lineTo(cx, Math.max(py, ny) + 24); g.stroke();
      g.fillStyle = col; g.fillRect(cx - 14, Math.min(py, ny), 28, Math.max(16, Math.abs(ny - py)));
      py = ny;
    }
    // Đường trendline vàng rực
    g.strokeStyle = '#fbbf24'; g.lineWidth = 6; g.beginPath(); g.moveTo(240, 600); g.lineTo(960, 420); g.lineTo(1350, 560); g.lineTo(2160, 230); g.stroke();
    // Bàn giao dịch hai bên
    box(80, 810, 440, 205, '#1e293b', 5, 10); box(1900, 810, 440, 205, '#1e293b', 5, 10);
    [130, 260, 1950, 2080].forEach(mx => box(mx, 730, 110, 72, '#0ea5e9', 4, 6));
    san(1015, '#1e293b', '#090f1d', 180, 'rgba(34,197,94,.16)');
    return cv;
  }

  if (n === 'proc/san_khau_dien_thuyet') {
    // Sân khấu Keynote: rèm xanh navy, màn hình vòm ánh sáng vàng/xanh, đèn spotlight rọi chéo
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#090d24'], [.55, '#172554'], [1, '#0c1938']); g.fillRect(0, 0, BW, 1020);
    // Rèm hai cánh gà
    g.fillStyle = '#0f172a'; g.fillRect(0, 0, 240, 1020); g.fillRect(2180, 0, 240, 1020);
    g.strokeStyle = '#1e3a8a'; g.lineWidth = 6; [60, 120, 180, 2240, 2300, 2360].forEach(x => { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1020); g.stroke(); });
    // Màn LED cong trung tâm ánh sáng gradient sang trọng
    box(300, 120, 1820, 740, lin(300, 120, 2120, 860, [0, '#0369a1'], [.5, '#1d4ed8'], [1, '#4f46e5']), 10, 28);
    g.strokeStyle = 'rgba(255,255,255,.16)'; g.lineWidth = 4;
    for (let i = 1; i <= 5; i++) { g.beginPath(); g.arc(1210, 500, i * 160, 0, Math.PI * 2); g.stroke(); }
    // Luồng đèn spotlight rọi chéo
    [[480, '#fde047'], [1210, '#38bdf8'], [1940, '#fde047']].forEach(([lx, col]) => {
      g.fillStyle = lin(lx, 0, lx, 1020, [0, col], [1, 'rgba(255,255,255,0)']); g.globalAlpha = .16;
      g.beginPath(); g.moveTo(lx - 26, 0); g.lineTo(lx + 26, 0); g.lineTo(lx + 340, 1040); g.lineTo(lx - 340, 1040); g.closePath(); g.fill(); g.globalAlpha = 1;
    });
    san(1015, '#1e293b', '#070b14', 190, 'rgba(56,189,248,.18)');
    return cv;
  }

  if (n === 'proc/studio_quay_phim') {
    // Studio Podcast & Quay phim: tường tiêu âm hình thoi, đèn softbox hai bên, micro boom & đèn ON AIR nhỏ tinh tế
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#18181b'], [1, '#27272a']); g.fillRect(0, 0, BW, 1020);
    // Mảng mút tiêu âm xám hình thoi
    for (let y = 140; y < 860; y += 110) for (let x = 220; x < 2200; x += 120) {
      box(x, y, 102, 92, (x + y) % 240 ? '#2f2f37' : '#3a3a45', 3, 12);
    }
    // Dải LED tím/hồng dọc hai cột
    box(150, 90, 22, 900, '#ec4899', 0, 11); box(2248, 90, 22, 900, '#38bdf8', 0, 11);
    // Hai đèn Softbox trên chân tripod hai góc
    const softbox = (x, dir) => {
      g.strokeStyle = OL; g.lineWidth = 10; g.beginPath(); g.moveTo(x, 420); g.lineTo(x, 995); g.moveTo(x, 900); g.lineTo(x - 85, 1010); g.moveTo(x, 900); g.lineTo(x + 85, 1010); g.stroke();
      g.save(); g.translate(x, 360); g.rotate(dir * .22); box(-75, -110, 150, 220, '#fef9c3', 8, 14); g.restore();
    };
    softbox(340, 1); softbox(2080, -1);
    // Kệ nhỏ trang trí & đèn neon đỏ tròn
    g.fillStyle = '#dc2626'; g.beginPath(); g.arc(1210, 200, 38, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#fca5a5'; g.lineWidth = 6; g.stroke();
    cay(560, 995, .9); cay(1860, 995, .9);
    san(1015, '#3f3f46', '#18181b', 165, 'rgba(255,255,255,.08)');
    return cv;
  }

  if (n === 'proc/phong_lab_ai') {
    // Phòng Lab AI tương lai: tủ server phát sáng hai bên, màn hologram mạng nơ-ron giữa tường
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#0c2340'], [1, '#103558']); g.fillRect(0, 0, BW, 1020);
    // Tủ máy chủ hai cánh
    [90, 290, 1950, 2150].forEach(sx => {
      box(sx, 140, 170, 860, '#1e293b', 6, 10);
      for (let y = 185; y < 940; y += 64) {
        box(sx + 18, y, 134, 44, '#0f172a', 3, 6);
        g.fillStyle = (y + sx) % 128 ? '#22d3ee' : '#4ade80'; g.fillRect(sx + 32, y + 16, 14, 12); g.fillRect(sx + 56, y + 16, 52, 8);
      }
    });
    // Màn kính Hologram mạng neural network ở giữa
    box(640, 170, 1140, 560, 'rgba(14,116,144,.32)', 6, 20);
    g.strokeStyle = 'rgba(125,211,252,.65)'; g.lineWidth = 3;
    const pts = [[790, 310], [790, 460], [790, 610], [1060, 270], [1060, 440], [1060, 600], [1360, 270], [1360, 450], [1360, 600], [1630, 360], [1630, 530]];
    for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) if (Math.abs(pts[i][0] - pts[j][0]) < 340) {
      g.beginPath(); g.moveTo(pts[i][0], pts[i][1]); g.lineTo(pts[j][0], pts[j][1]); g.stroke();
    }
    pts.forEach(([x, y]) => { g.beginPath(); g.arc(x, y, 16, 0, Math.PI * 2); g.fillStyle = '#38bdf8'; g.fill(); g.strokeStyle = '#e0f2fe'; g.lineWidth = 4; g.stroke(); });
    san(1015, '#1e3a5f', '#0a192f', 180, 'rgba(56,189,248,.22)');
    return cv;
  }

  if (n === 'proc/phong_livestream') {
    // Phòng Livestream creator năng động: tường pastel tím hồng, đèn ring light & kệ trưng bày sản phẩm
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#3b0764'], [1, '#6b21a8']); g.fillRect(0, 0, BW, 1020);
    // Rèm nhung hồng góc trái & dải neon tím
    box(0, 0, 260, 1020, '#831843', 5); box(270, 80, 16, 860, '#f472b6', 0, 8);
    // Kệ trưng bày sản phẩm bên phải
    box(1860, 210, 440, 740, '#fdf2f8', 6, 14);
    const boxC = ['#ec4899', '#38bdf8', '#fbbf24', '#a855f7', '#34d399'];
    for (let r = 0; r < 3; r++) {
      const sy = 260 + r * 220; box(1876, sy + 140, 408, 18, '#f9a8d4', 3);
      for (let i = 0; i < 3; i++) box(1905 + i * 124, sy + 42, 92, 98, boxC[(r + i) % boxC.length], 4, 10);
    }
    // Đèn Ring Light bên trái
    g.strokeStyle = OL; g.lineWidth = 10; g.beginPath(); g.moveTo(430, 560); g.lineTo(430, 995); g.moveTo(430, 880); g.lineTo(340, 1010); g.moveTo(430, 880); g.lineTo(520, 1010); g.stroke();
    g.beginPath(); g.arc(430, 450, 112, 0, Math.PI * 2); g.lineWidth = 28; g.strokeStyle = '#ffffff'; g.stroke(); g.lineWidth = 5; g.strokeStyle = '#f472b6'; g.stroke();
    // Khung LED trang trí giữa tường
    box(760, 210, 900, 460, 'rgba(255,255,255,.08)', 6, 28);
    san(1015, '#4c1d95', '#2e1065', 165, 'rgba(244,114,182,.2)');
    return cv;
  }

  // Mặc định: proc/van_phong_hien_dai — Văn phòng hiện đại tràn ngập ánh sáng, kính panorama, cây xanh & kệ sách
  g.fillStyle = lin(0, 0, 0, 1020, [0, '#f1f5f9'], [1, '#dce5f0']); g.fillRect(0, 0, BW, 1020);
  citySky(420, 120, 1580, 680, 0);
  // Thanh chia khung kính hiện đại
  g.strokeStyle = '#334155'; g.lineWidth = 12; [945, 1475].forEach(x => { g.beginPath(); g.moveTo(x, 120); g.lineTo(x, 800); g.stroke(); });
  // Kệ sách gỗ bên trái
  box(60, 240, 300, 740, '#8b5a2b', 5, 8);
  ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#e2e8f0'].forEach((c, i) => {
    for (let j = 0; j < 4; j++) box(86 + j * 62, 300 + i * 130, 48, 96, c, 3, 4);
  });
  // Tranh tối giản bên phải
  box(2070, 220, 280, 360, '#fff', 7, 6); g.fillStyle = '#2563eb'; g.beginPath(); g.arc(2210, 380, 76, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#f59e0b'; g.fillRect(2130, 480, 160, 48);
  [760, 1210, 1660].forEach(lx => denTreo(lx, 120, 180, '#fff7ed'));
  cay(500, 995, 1.0); cay(1950, 995, 1.05);
  san(1015, '#d6b48e', '#b58d63', 165, 'rgba(92,59,38,.14)');
  return cv;
}
async function nap(kb) { await document.fonts.load('900 40px T', 'Ắ'); for (const n of new Set(kb.canh.map(c => c.nen))) { if (ANH[n]) continue; if (n.startsWith('proc/')) { ANH[n] = veNenProc(n); continue; } try { const i = new Image(); i.src = DUONG(n); await i.decode(); ANH[n] = i; } catch (e) { ANH[n] = veNenProc(n); } } }
