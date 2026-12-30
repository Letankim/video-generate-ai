// MÁY ĐỌC KỊCH BẢN: chữ -> cảnh, góc quay, cử chỉ, phụ đề. Dùng nhan_vat.js + kho.js. Khung ngang và dọc dùng chung.
const C = document.getElementById('c'), G = C.getContext('2d', { alpha: false }), BW = 2420, BH = 1351; let W = 1080, H = 1920, NG = 0, VU = 0; // VU: kiểu một người kể, khung dọc, hình nằm giữa hai dải tên phim
const CHU = (s, w = 900) => `${w} ${s}px T`;
const vien = (g, s, x, y, co_, f, w = 14, v = DEN, cn = 'center') => { g.font = CHU(co_); g.textAlign = cn; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = v; g.strokeText(s, x, y); g.fillStyle = f; g.fillText(s, x, y); };
const bo = s => s.normalize('NFC').toLowerCase().trim();
const themNoi = ds => (ds || []).forEach(n => { if (n && /^[a-z0-9_]+$/.test(n.id || '') && n.ten) NOI['cu/' + n.id] = [bo(n.ten)]; }); // hình nền anh tự tải lên (dùng chung kho với Kể chuyện)
const NOI = { // tên gọi trong kịch bản -> hình nền (100% Việt Nam, không chứa biển hiệu/cảnh nước ngoài)
  phong_tong_tai: ['phòng tổng tài', 'phòng làm việc', 'văn phòng'], biet_thu_trong: ['biệt thự', 'phòng khách biệt thự'], cong_biet_thu_mua: ['cổng biệt thự', 'đêm mưa'], phong_hop: ['phòng họp', 'công ty'],
  le_duong: ['lễ đường', 'đám cưới'], sanh_tiec: ['sảnh tiệc', 'tiệc'], phong_co_dau: ['phòng cô dâu', 'phòng trang điểm'], cua_khach_san: ['khách sạn', 'cửa khách sạn'],
  dai_dien: ['đại điện hoàng cung', 'đại điện', 'triều đình', 'ngai vàng', 'hoàng cung', 'điện thái hòa', 'cung điện'],
  ngu_hoa_vien: ['ngự hoa viên', 'vườn thượng uyển', 'vườn hoa cung đình', 'vườn hoa cổ', 'hồ sen cung đình', 'hậu hoa viên'],
  nha_lao_co: ['nhà lao', 'ngục tối', 'nhà ngục', 'đại lao', 'thiên lao', 'nhà tù', 'trại giam', 'phòng giam'],
  khue_phong: ['khuê phòng', 'tẩm cung', 'phòng ngủ cổ', 'phòng tiểu thư', 'phòng quý phi', 'hậu cung', 'phủ đường'],
  san_hoang_cung: ['sân hoàng cung', 'cổng hoàng thành', 'ngọ môn', 'sân rồng', 'hoàng thành', 'kinh thành'],
  pho_co: ['phố cổ xưa', 'chợ cổ', 'kinh thành xưa', 'phố đèn lồng xưa', 'tửu lầu', 'trấn cổ'],
  dao_quan: ['đạo quán', 'chùa cổ', 'đền cổ', 'thiền viện', 'am nhỏ trên núi', 'miếu cổ'],
  hieu_thuoc_nam: ['hiệu thuốc nam', 'tiệm thuốc bắc', 'tiệm thuốc đông y', 'y quán', 'phòng bắt mạch', 'nhà thầy thuốc'],
  phong_benh_vip: ['phòng bệnh', 'bệnh viện'], quan_ca_phe: ['quán cà phê', 'cà phê'], ham_xe: ['hầm xe', 'hầm để xe'], nha_kho_hoang: ['nhà kho hoang', 'nhà kho'],
  'cu/nha_que': ['nhà quê'], 'cu/lang_que': ['làng quê', 'cổng làng'], 'cu/cho': ['chợ'], 'cu/cong_truong': ['công trường'], 'cu/xom_tro': ['xóm trọ', 'phòng trọ'], 'cu/pho_viet': ['phố', 'đường phố', 'phố việt nam'], 'cu/san_thuong': ['sân thượng'], 'cu/ruong_lua': ['ruộng lúa'], 'cu/bep_nha': ['bếp nhà', 'bếp'],
  'cu/san_bay': ['sân bay'], 'cu/cua_hang': ['cửa hàng tiện lợi', 'siêu thị'], 'cu/bep_quan': ['bếp quán', 'bếp nhà hàng'], 'cu/ben_xe': ['bến xe'], 'cu/san_truong': ['sân trường', 'cổng trường', 'trường đại học'], 'cu/truong_cap3': ['trường cấp ba', 'trường cấp 3'],
  'cu/phong_khach': ['phòng khách', 'nhà riêng', 'nhà chung cư'], 'cu/phong_ngu': ['phòng ngủ', 'giường ngủ'], 'cu/benh_vien': ['hành lang bệnh viện', 'phòng khám'], 'cu/cong_vien': ['công viên', 'ghế đá', 'vườn cây'], 'cu/quan_nhau': ['quán nhậu', 'quán bia', 'nhà hàng bình dân'], 'cu/kho_hang': ['kho hàng', 'xưởng'],
  'cu/bien_dai': ['bãi biển', 'bờ biển', 'biển'], 'cu/doi_che': ['đồi núi', 'đà lạt', 'rừng thông', 'đồi chè'], 'cu/pho_mua_bao': ['phố mưa bão', 'trời mưa', 'đường mưa'], 'cu/nong_trai': ['nông trại', 'trang trại'], 'cu/bo_ke_ngang': ['bờ sông', 'bờ kè', 'bờ hồ'], 'cu/cau_vuot': ['cầu vượt'],
  // 11 bối cảnh 100% Việt Nam (thay thế hoàn toàn ảnh Trung/Đài/Hàn/Nhật)
  'proc/quan_an_viet': ['quán ăn việt', 'quán phở', 'quán bún', 'quán mì', 'quán ăn', 'ẩm thực việt', 'nhà hàng việt', 'quán cơm'],
  'proc/pho_dem_viet': ['phố đêm việt nam', 'phố đêm', 'đường phố đêm', 'phố sài gòn đêm', 'phố hà nội đêm'],
  'proc/cho_dem_viet': ['chợ đêm việt nam', 'chợ đêm', 'chợ đêm sài gòn', 'phố ẩm thực đêm'],
  'proc/pho_co_hoi_an': ['phố cổ hội an', 'hội an', 'phố cổ', 'phố đèn lồng', 'đèn lồng hội an'],
  'proc/trung_tam_sai_gon': ['trung tâm sài gòn', 'trung tâm thành phố', 'tòa nhà chọc trời', 'quảng trường', 'quận 1'],
  'proc/quan_tra_sua_viet': ['quán trà sữa', 'tiệm trà sữa', 'trà chanh', 'trà đào'],
  'proc/sanh_hanh_chinh_vn': ['sảnh hành chính', 'cơ quan nhà nước', 'văn phòng hành chính', 'phòng công chứng', 'ủy ban'],
  'proc/toa_tau_metro_vn': ['tàu điện metro', 'tàu điện', 'toa tàu', 'ga metro', 'sân ga', 'ga tàu'],
  'proc/nha_thuoc_viet': ['nhà thuốc', 'hiệu thuốc', 'tiệm thuốc tây', 'dược phẩm'],
  'proc/ky_tuc_xa_viet': ['ký túc xá', 'ký túc xá sinh viên', 'phòng trọ sinh viên', 'phòng trọ đêm'],
  'proc/ngan_hang_viet': ['ngân hàng', 'phòng giao dịch ngân hàng', 'quầy ngân hàng'],
  'proc/van_phong_hien_dai': ['văn phòng hiện đại', 'startup', 'workspace', 'văn phòng nhân viên', 'công sở', 'bàn làm việc'], 'proc/studio_quay_phim': ['studio quay phim', 'studio', 'podcast', 'phòng thu'], 'proc/san_giao_dich': ['sàn giao dịch', 'chứng khoán', 'tài chính'], 'proc/phong_lab_ai': ['phòng lab', 'ai lab', 'phòng thí nghiệm', 'khoa học'], 'proc/san_khau_dien_thuyet': ['sân khấu diễn thuyết', 'diễn thuyết', 'hội thảo', 'keynote', 'sân khấu'], 'proc/phong_livestream': ['phòng livestream', 'livestream', 'bán hàng online'],
  'proc/toa_an': ['tòa án', 'pháp đình', 'phiên tòa'], 'proc/khoang_may_bay': ['khoang máy bay', 'trên máy bay', 'máy bay'], 'proc/cua_hang_thoi_trang': ['cửa hàng thời trang', 'shop thời trang', 'boutique', 'cửa hàng quần áo'], 'proc/phong_tam_ly': ['phòng tâm lý', 'phòng tư vấn', 'tư vấn tâm lý'], 'proc/phong_gym': ['phòng gym', 'gym', 'phòng tập'], 'proc/truong_quay_thoi_su': ['trường quay thời sự', 'trường quay', 'bản tin', 'truyền hình'], 'proc/nha_hang_sang': ['nhà hàng sang', 'nhà hàng cao cấp', 'tiệc tối'], 'proc/penthouse': ['penthouse', 'căn hộ cao cấp', 'căn hộ sang trọng'],
  // 34 bối cảnh nhiều góc quay (chống trùng lặp bối cảnh)
  'proc/van_phong_dem': ['văn phòng đêm', 'văn phòng tăng ca', 'tăng ca đêm', 'công ty đêm'],
  'proc/van_phong_open_space': ['văn phòng mở', 'open space', 'khu làm việc nhóm', 'văn phòng startup', 'khu nhân viên'],
  'proc/van_phong_hanh_lang': ['hành lang văn phòng', 'hành lang công ty', 'cửa thang máy văn phòng', 'thang máy công ty'],
  'proc/van_phong_le_tan': ['sảnh lễ tân', 'lễ tân công ty', 'sảnh công ty', 'quầy lễ tân'],
  'proc/van_phong_pantry': ['pantry văn phòng', 'góc cà phê văn phòng', 'khu nghỉ văn phòng', 'pantry'],
  'proc/van_phong_ban_cong': ['ban công văn phòng', 'sân vườn văn phòng', 'ban công công ty'],
  'proc/phong_giam_doc_goc_nghieng': ['phòng giám đốc', 'phòng sếp', 'văn phòng giám đốc', 'phòng điều hành'],
  'proc/phong_hop_kinh': ['phòng họp kính', 'phòng họp startup', 'phòng họp nhóm', 'phòng họp sáng'],
  'proc/phong_hop_hoi_dong': ['phòng họp hội đồng', 'phòng họp vip', 'phòng họp lớn', 'phòng họp ban giám đốc'],
  'proc/phong_hop_nho': ['phòng họp nhỏ', 'phòng phỏng vấn', 'phòng trao đổi', 'phòng họp 1-1'],
  'proc/cafe_cua_so_mua': ['quán cà phê mưa', 'cà phê ngày mưa', 'góc cửa sổ cà phê', 'cà phê đêm mưa'],
  'proc/cafe_san_vuon': ['cà phê sân vườn', 'quán cà phê sân vườn', 'cà phê ngoài trời', 'vườn cà phê'],
  'proc/cafe_quay_bar': ['quầy cà phê', 'quầy pha chế', 'quán bánh cà phê', 'tiệm bánh'],
  'proc/hanh_lang_benh_vien_dem': ['hành lang bệnh viện đêm', 'bệnh viện đêm', 'cấp cứu đêm'],
  'proc/phong_kham_bac_si': ['phòng khám bác sĩ', 'phòng bác sĩ', 'bàn khám bệnh', 'phòng tư vấn y tế'],
  'proc/phong_cap_cuu': ['phòng cấp cứu', 'phòng hồi sức', 'phòng icu', 'khu cấp cứu'],
  'proc/chung_cu_hien_dai': ['chung cư hiện đại', 'phòng khách chung cư', 'căn hộ hiện đại', 'nhà chung cư sáng'],
  'proc/phong_bep_hien_dai': ['bếp hiện đại', 'phòng bếp hiện đại', 'nhà bếp sáng', 'đảo bếp'],
  'proc/phong_lam_viec_tai_nha': ['phòng làm việc tại nhà', 'góc làm việc tại nhà', 'home office', 'phòng máy tính'],
  'proc/ban_cong_chung_cu_dem': ['ban công chung cư', 'ban công đêm', 'ban công nhà'],
  'proc/hanh_lang_chung_cu': ['hành lang chung cư', 'cửa căn hộ', 'trước cửa nhà chung cư', 'thang máy chung cư'],
  'proc/trong_xe_hoi': ['trong xe hơi', 'trong ô tô', 'trên xe hơi', 'ghế sau ô tô', 'trong xe'],
  'proc/san_thuong_hoang_hon': ['sân thượng hoàng hôn', 'tầng thượng chiều', 'sân thượng chiều', 'sân thượng thành phố'],
  'proc/hem_nho_dem': ['hẻm nhỏ đêm', 'con hẻm đêm', 'ngõ hẻm tối', 'hẻm cụt'],
  'proc/bai_do_xe_ngam': ['bãi đỗ xe ngầm', 'tầng hầm b2', 'hầm xe tòa nhà', 'bãi xe tầng hầm'],
  'proc/cong_vien_chieu': ['công viên chiều', 'công viên nắng vàng', 'lối đi công viên'],
  'proc/bo_bien_hoang_hon': ['bờ biển hoàng hôn', 'bãi biển chiều', 'hoàng hôn biển'],
  'proc/phong_tham_van': ['phòng thẩm vấn', 'phòng điều tra', 'phòng hỏi cung', 'đồn công an'],
  'proc/hanh_lang_toa_an': ['sảnh tòa án', 'hành lang tòa án', 'bên ngoài phòng xử án'],
  'proc/van_phong_luat_su': ['văn phòng luật sư', 'phòng luật sư', 'công ty luật'],
  'proc/sanh_khach_san': ['sảnh khách sạn', 'khách sạn 5 sao', 'lễ tân khách sạn'],
  'proc/phong_khach_san_dem': ['phòng khách sạn', 'phòng khách sạn đêm', 'phòng suite'],
  'proc/lop_hoc_hien_dai': ['lớp học hiện đại', 'giảng đường đại học', 'phòng học sáng', 'lớp học'],
  'proc/showroom_oto': ['showroom ô tô', 'showroom xe', 'đại lý siêu xe', 'triển lãm xe'],
  'proc/nha_sach_hien_dai': ['nhà sách hiện đại', 'hiệu sách', 'thư viện hiện đại', 'thư viện'] };
// Chuyển hướng mọi mã bối cảnh cũ có chữ Trung/Hàn/Nhật/cổ trang sang cảnh Việt Nam 100%
const LEGACY_REDIRECT = {
  'cu/quan_an_dai': 'proc/quan_an_viet', 'cu/van_phong_trong': 'proc/van_phong_open_space', 'cu/lop_hoc': 'proc/lop_hoc_hien_dai',
  'cu/ky_tuc_xa': 'proc/ky_tuc_xa_viet', 'cu/phong_tro_dai': 'proc/ky_tuc_xa_viet', 'cu/phong_tro_dai_dem': 'proc/ky_tuc_xa_viet',
  'cu/cho_dem': 'proc/cho_dem_viet', 'cu/pho_dai': 'proc/pho_dem_viet', 'cu/pho_dai_ngay': 'cu/pho_viet',
  'cu/quan_tra_sua': 'proc/quan_tra_sua_viet', 'cu/han_pho_dem': 'proc/pho_dem_viet', 'cu/han_san_thuong': 'proc/san_thuong_hoang_hon',
  'cu/han_quan_thit': 'proc/quan_an_viet', 'cu/dai_bac_101': 'proc/trung_tam_sai_gon', 'cu/so_di_dan': 'proc/sanh_hanh_chinh_vn',
  'cu/tau_dien': 'proc/toa_tau_metro_vn', 'cu/san_ga': 'proc/toa_tau_metro_vn', 'cu/thu_vien': 'proc/nha_sach_hien_dai',
  'cu/ngan_hang': 'proc/ngan_hang_viet', 'cu/cong_dai_hoc': 'cu/san_truong', 'cu/can_tin': 'proc/quan_an_viet',
  'cu/kho_dong_hang': 'cu/kho_hang', 'proc/nha_hang_nhat': 'proc/quan_an_viet',
};
// VÙNG ĐỨNG của từng nền: [x trái, x phải, y bàn chân, cỡ người]. Chỉ gồm chỗ sàn trống (thảm, đường, sân), không có đồ đạc.
const DUNG = { biet_thu_trong: [660, 1760, 1080, .82], cong_biet_thu_mua: [640, 1780, 1100, .84], cua_khach_san: [730, 1690, 1110, .8], dai_dien: [690, 1730, 1120, .8], dao_quan: [560, 1860, 1120, .82], ham_xe: [640, 1780, 1080, .82], hieu_thuoc_nam: [640, 1800, 1150, .88], khue_phong: [660, 1720, 1140, .88], le_duong: [780, 1640, 1110, .78], ngu_hoa_vien: [600, 1820, 1140, .84], nha_kho_hoang: [640, 1780, 1110, .84], nha_lao_co: [640, 1780, 1100, .84], pho_co: [660, 1600, 1110, .82], phong_benh_vip: [1090, 1690, 1120, .84], phong_co_dau: [640, 1780, 1130, .86], phong_hop: [620, 1780, 1120, .84], phong_tong_tai: [620, 1800, 1120, .86], quan_ca_phe: [640, 1780, 1110, .85], san_hoang_cung: [600, 1820, 1130, .78], sanh_tiec: [720, 1700, 1110, .8],
  'cu/nha_que': [900, 1760, 1120, .84], 'cu/lang_que': [560, 1300, 1190, .8], 'cu/cho': [700, 1740, 1130, .84], 'cu/cong_truong': [520, 1800, 1130, .84], 'cu/xom_tro': [980, 1580, 1210, .92], 'cu/pho_viet': [580, 1840, 1130, .84], 'cu/san_thuong': [480, 1880, 1090, .84], 'cu/ruong_lua': [640, 1700, 1140, .8], 'cu/ngan_hang': [520, 1740, 1120, .84], 'cu/bep_nha': [540, 1760, 1130, .92],
  'cu/san_bay': [600, 1820, 1120, .84], 'cu/ky_tuc_xa': [860, 1560, 1200, .86], 'cu/phong_tro_dai': [900, 1800, 1150, .88], 'cu/phong_tro_dai_dem': [900, 1800, 1150, .88], 'cu/lop_hoc': [640, 1780, 1130, .84], 'cu/cong_dai_hoc': [620, 1800, 1140, .82], 'cu/thu_vien': [860, 1560, 1150, .82], 'cu/bep_quan': [640, 1780, 1130, .86], 'cu/quan_an_dai': [760, 1660, 1140, .86], 'cu/quan_tra_sua': [560, 1860, 1150, .86], 'cu/cua_hang': [660, 1700, 1130, .86], 'cu/kho_dong_hang': [700, 1720, 1130, .82], 'cu/cho_dem': [720, 1700, 1130, .82], 'cu/pho_dai': [640, 1780, 1140, .82], 'cu/pho_dai_ngay': [640, 1780, 1140, .82], 'cu/san_ga': [440, 1180, 1140, .82],
  'cu/van_phong_trong': [620, 1800, 1130, .84], 'cu/phong_khach': [640, 1780, 1130, .85], 'cu/phong_ngu': [660, 1760, 1140, .86], 'cu/benh_vien': [640, 1780, 1130, .84], 'cu/cong_vien': [580, 1840, 1130, .84], 'cu/quan_nhau': [620, 1800, 1130, .84], 'cu/can_tin': [640, 1780, 1130, .84], 'cu/han_pho_dem': [600, 1820, 1130, .84], 'cu/han_san_thuong': [580, 1840, 1120, .84], 'cu/han_quan_thit': [640, 1780, 1130, .85], 'cu/dai_bac_101': [580, 1840, 1130, .82], 'cu/bien_dai': [560, 1860, 1140, .84], 'cu/doi_che': [580, 1840, 1140, .82], 'cu/pho_mua_bao': [600, 1820, 1130, .84], 'cu/tau_dien': [620, 1800, 1140, .84], 'cu/so_di_dan': [600, 1820, 1130, .84],
  'proc/van_phong_hien_dai': [600, 1820, 1135, .86], 'proc/studio_quay_phim': [600, 1820, 1135, .86], 'proc/san_giao_dich': [600, 1820, 1135, .86], 'proc/phong_lab_ai': [600, 1820, 1135, .86], 'proc/san_khau_dien_thuyet': [600, 1820, 1135, .86], 'proc/phong_livestream': [600, 1820, 1135, .86],
  'proc/toa_an': [600, 1820, 1135, .86], 'proc/khoang_may_bay': [660, 1760, 1145, .84], 'proc/cua_hang_thoi_trang': [600, 1820, 1135, .86], 'proc/phong_tam_ly': [620, 1800, 1135, .86], 'proc/phong_gym': [600, 1820, 1135, .86], 'proc/truong_quay_thoi_su': [600, 1820, 1135, .86], 'proc/nha_hang_sang': [600, 1820, 1135, .86], 'proc/penthouse': [600, 1820, 1135, .86],
  'proc/van_phong_dem': [600, 1820, 1135, .86], 'proc/van_phong_open_space': [600, 1820, 1135, .86], 'proc/van_phong_hanh_lang': [600, 1820, 1135, .86], 'proc/van_phong_le_tan': [600, 1820, 1135, .86], 'proc/van_phong_pantry': [600, 1820, 1135, .86], 'proc/van_phong_ban_cong': [600, 1820, 1135, .86], 'proc/phong_giam_doc_goc_nghieng': [600, 1820, 1135, .86],
  'proc/phong_hop_kinh': [600, 1820, 1135, .86], 'proc/phong_hop_hoi_dong': [600, 1820, 1135, .86], 'proc/phong_hop_nho': [600, 1820, 1135, .86],
  'proc/cafe_cua_so_mua': [600, 1820, 1135, .86], 'proc/cafe_san_vuon': [600, 1820, 1135, .86], 'proc/cafe_quay_bar': [600, 1820, 1135, .86], 'proc/quan_an_viet': [600, 1820, 1135, .86], 'proc/nha_hang_nhat': [600, 1820, 1135, .86],
  'proc/pho_dem_viet': [600, 1820, 1135, .86], 'proc/cho_dem_viet': [600, 1820, 1135, .86], 'proc/pho_co_hoi_an': [600, 1820, 1135, .86], 'proc/trung_tam_sai_gon': [600, 1820, 1135, .86], 'proc/quan_tra_sua_viet': [600, 1820, 1135, .86], 'proc/sanh_hanh_chinh_vn': [600, 1820, 1135, .86], 'proc/toa_tau_metro_vn': [600, 1820, 1135, .86], 'proc/nha_thuoc_viet': [600, 1820, 1135, .86], 'proc/ky_tuc_xa_viet': [600, 1820, 1135, .86], 'proc/ngan_hang_viet': [600, 1820, 1135, .86], 'cu/ben_xe': [600, 1820, 1135, .84], 'cu/san_truong': [600, 1820, 1135, .84], 'cu/truong_cap3': [600, 1820, 1135, .84], 'cu/kho_hang': [640, 1780, 1130, .84], 'cu/nong_trai': [600, 1820, 1135, .84], 'cu/bo_ke_ngang': [600, 1820, 1135, .84], 'cu/cau_vuot': [600, 1820, 1135, .84],
  'proc/hanh_lang_benh_vien_dem': [600, 1820, 1135, .86], 'proc/phong_kham_bac_si': [600, 1820, 1135, .86], 'proc/phong_cap_cuu': [600, 1820, 1135, .86],
  'proc/chung_cu_hien_dai': [600, 1820, 1135, .86], 'proc/phong_bep_hien_dai': [600, 1820, 1135, .86], 'proc/phong_lam_viec_tai_nha': [600, 1820, 1135, .86], 'proc/ban_cong_chung_cu_dem': [600, 1820, 1135, .86], 'proc/hanh_lang_chung_cu': [600, 1820, 1135, .86],
  'proc/trong_xe_hoi': [680, 1740, 1160, .88], 'proc/san_thuong_hoang_hon': [600, 1820, 1135, .86], 'proc/hem_nho_dem': [600, 1820, 1135, .86], 'proc/bai_do_xe_ngam': [600, 1820, 1135, .86], 'proc/cong_vien_chieu': [600, 1820, 1135, .86], 'proc/bo_bien_hoang_hon': [600, 1820, 1135, .86],
  'proc/phong_tham_van': [600, 1820, 1135, .86], 'proc/hanh_lang_toa_an': [600, 1820, 1135, .86], 'proc/van_phong_luat_su': [600, 1820, 1135, .86], 'proc/sanh_khach_san': [600, 1820, 1135, .86], 'proc/phong_khach_san_dem': [600, 1820, 1135, .86], 'proc/lop_hoc_hien_dai': [600, 1820, 1135, .86], 'proc/showroom_oto': [600, 1820, 1135, .86], 'proc/nha_sach_hien_dai': [600, 1820, 1135, .86] };
const TOI = { cong_biet_thu_mua: .3, cua_khach_san: .16, ham_xe: .2, nha_kho_hoang: .24, nha_lao_co: .24, khue_phong: .08, 'cu/san_thuong': .28, 'cu/pho_mua_bao': .26, 'cu/bo_ke_ngang': .24, 'cu/cau_vuot': .22, 'proc/pho_dem_viet': .18, 'proc/cho_dem_viet': .14, 'proc/van_phong_dem': .14, 'proc/phong_hop_hoi_dong': .10, 'proc/cafe_cua_so_mua': .12, 'proc/hanh_lang_benh_vien_dem': .18, 'proc/ban_cong_chung_cu_dem': .18, 'proc/trong_xe_hoi': .14, 'proc/hem_nho_dem': .24, 'proc/bai_do_xe_ngam': .18, 'proc/phong_tham_van': .16, 'proc/phong_khach_san_dem': .14 };
const TIENG = { cong_biet_thu_mua: 'mua', cua_khach_san: 'pho', ngu_hoa_vien: 'que', san_hoang_cung: 'que', pho_co: 'pho', dao_quan: 'que', nha_lao_co: 'dem', 'cu/pho_viet': 'pho', 'cu/nha_que': 'que', 'cu/lang_que': 'que', 'cu/ruong_lua': 'que', 'cu/cho': 'pho', 'cu/san_truong': 'que', 'cu/truong_cap3': 'que', 'cu/san_thuong': 'dem', 'cu/bo_ke_ngang': 'dem', 'cu/cau_vuot': 'dem', 'cu/san_bay': 'san_bay', 'cu/bep_quan': 'bep', 'cu/pho_mua_bao': 'mua', 'cu/doi_che': 'que', 'cu/bien_dai': 'que', 'cu/cong_vien': 'que', 'cu/nong_trai': 'que', quan_ca_phe: 'cafe', 'proc/quan_an_viet': 'cafe', 'proc/pho_dem_viet': 'pho', 'proc/cho_dem_viet': 'pho', 'proc/pho_co_hoi_an': 'que', 'proc/trung_tam_sai_gon': 'pho', 'proc/quan_tra_sua_viet': 'cafe', 'proc/khoang_may_bay': 'may_bay', 'proc/san_khau_dien_thuyet': 'hoi_truong', 'proc/nha_hang_sang': 'cafe', 'proc/van_phong_pantry': 'cafe', 'proc/van_phong_ban_cong': 'pho', 'proc/cafe_cua_so_mua': 'mua', 'proc/cafe_san_vuon': 'que', 'proc/cafe_quay_bar': 'cafe', 'proc/phong_bep_hien_dai': 'bep', 'proc/ban_cong_chung_cu_dem': 'dem', 'proc/trong_xe_hoi': 'pho', 'proc/san_thuong_hoang_hon': 'pho', 'proc/hem_nho_dem': 'dem', 'proc/cong_vien_chieu': 'que', 'proc/bo_bien_hoang_hon': 'que' };
const MAT = [
  ['am_anh', ['ám ảnh', 'độc ác', 'nguy hiểm', 'sát khí', 'tối sầm', 'nham hiểm', 'lạnh gáy']],
  ['deu', ['cười đểu', 'nhếch mép', 'mưu mô', 'gian xảo', 'khẩy', 'cười khẩy']],
  ['so_hai', ['sợ hãi', 'hoảng loạn', 'tái mặt', 'kinh hãi', 'run sợ']],
  ['khinh', ['khinh bỉ', 'khinh', 'liếc', 'coi thường', 'ghê tởm', 'bĩu môi']],
  ['ngai', ['ngại', 'đỏ mặt', 'xấu hổ', 'bối rối', 'e thẹn']],
  ['quyet_tam', ['quyết tâm', 'rực lửa', 'mạnh mẽ', 'kiên cường', 'bản lĩnh']],
  ['soc', ['sốc', 'hoảng', 'giật mình', 'sợ', 'kinh ngạc', 'bàng hoàng']],
  ['gian', ['giận', 'tức', 'quát', 'gằn', 'phẫn nộ', 'căm phẫn']],
  ['khoc', ['khóc', 'đau', 'nức nở', 'rưng rưng']],
  ['vua', ['vênh', 'nhếch', 'kiêu', 'mỉa', 'đắc ý', 'tự hào']],
  ['cuoi', ['cười', 'vui', 'hào hứng', 'phấn khích', 'rạng rỡ', 'tươi']],
  ['lanh', ['lạnh', 'nghiêm', 'bình tĩnh', 'điềm tĩnh', 'tự tin', 'kiên quyết', 'dứt khoát']],
  ['ngo', ['ngơ', 'khó hiểu', 'ngạc nhiên', 'tò mò', 'nghi ngờ']],
  ['thuong', ['ái ngại', 'lo', 'buồn', 'thương', 'mệt', 'thở dài', 'tiếc']],
  ['yeu', ['yêu', 'xao xuyến', 'dịu dàng', 'ấm áp', 'ấm']],
  ['n', ['bình thường', 'nhẹ nhàng']],
];
const S_ = Math.sin;
const CU = { // 32+ cử chỉ toàn thân & đạo cụ cầm tay: hàm theo giờ t, trả về dáng tay, thân, dx/dy, di, flip, camKey
  'chỉ tay': t => ({ tayP: [tron(.3, 1.5, mem(t / .22)) + S_(t * 7) * .05, .08], nghieng: .05 }),
  'che miệng': t => ({ tayP: [.75, 2.15], dau: -.04 }),
  'nhìn tay': t => ({ tayP: [.75, 1.55], tayT: [.75, 1.55], dau: .07 }),
  'đưa tay': t => ({ tayP: [tron(.3, 1.15, mem(t / .3)), .35] }),
  'đút túi': t => ({ tayP: [.45, -1.2], tayT: [.45, -1.2] }),
  'khoanh tay': t => ({ tayP: [.5, -1.8], tayT: [.5, -1.8], tayTruoc: 1 }),
  'chống nạnh': t => ({ tayP: [1, -1.75], tayT: [1, -1.75] }),
  'giơ tay': t => ({ tayP: [2.5 + S_(t * 8) * .12, .2], tayT: [2.5 - S_(t * 8) * .12, .2] }),
  'ôm đầu': t => ({ tayP: [2.2, 1], tayT: [2.2, 1], dau: S_(t * 22) * .02 }),
  'cúi chào': t => ({ nghieng: mem(t / .4) * .27, dau: .1 }),
  'quỳ': t => ({ quy: mem(t / .3) }),
  'nằm': t => ({ nam: 1 }),
  'run': t => ({ rung: 1 }),
  'nói': () => ({}),
  'bước tới': t => ({ dx: 95 * mem(t / .55), di: t < .55 ? 12 : 0, nghieng: .08, tayP: [tron(.3, 1.25, mem(t / .35)), .25] }),
  'lùi lại': t => ({ dx: -85 * mem(t / .35), nghieng: -.12, tayP: [1.1, .9], tayT: [1.0, .85] }),
  'vỗ tay': t => ({ tayP: [.65 + S_(t * 14) * .16, 1.45], tayT: [.65 - S_(t * 14) * .16, 1.45], dy: -Math.abs(S_(t * 8)) * 10, tayTruoc: 1 }),
  'nhảy lên': t => ({ dy: -Math.abs(S_(t * 6.5)) * 48, tayP: [2.4 + S_(t * 9) * .12, .2], tayT: [2.4 - S_(t * 9) * .12, .2] }),
  'quay lưng': () => ({ flip: 1, tayP: [.5, -1.8], tayT: [.5, -1.8], tayTruoc: 1, dau: -.05 }),
  'cười lớn': t => ({ dau: -.14 + S_(t * 14) * .05, dy: Math.abs(S_(t * 14)) * 7, tayP: [1.2 + S_(t * 10) * .12, .8], tayT: [.6, -1.4] }),
  'thì thầm': t => ({ nghieng: .18, dau: .06, tayP: [.85, 2.0 + S_(t * 4) * .04] }),
  'đập bàn': t => ({ tayP: t < .25 ? [tron(.5, 2.45, mem(t / .25)), .3] : [tron(2.45, 1.12, mem((t - .25) / .12)), .1], nghieng: t < .25 ? -.06 : .14, rung: t >= .25 && t < .5 ? 1 : 0 }),
  'gật đầu': t => ({ dau: .06 + S_(t * 7) * .11, tayP: [.65, .85] }),
  'lắc đầu': t => ({ dx: S_(t * 11) * 6, dau: S_(t * 11) * .06, tayP: [1.05 + S_(t * 8) * .18, .55] }),
  'nhún vai': t => ({ tayP: [1.1, -.6], tayT: [1.1, -.6], dy: -8 * mem(t / .25) }),
  'gãi đầu': t => ({ tayP: [2.1, 1.35 + S_(t * 9) * .12], dau: .08, nghieng: -.04 }),
  'lau nước mắt': t => ({ tayP: [.9, 2.05 + S_(t * 6) * .14], dau: .06 }),
  'vẫy tay': t => ({ tayP: [2.35 + S_(t * 9) * .22, .35], nghieng: .04 }),
  'chắp tay': () => ({ tayP: [.55, -1.6], tayT: [.55, -1.6], tayTruoc: 1, nghieng: .14, dau: .08 }),
  'bái lạy': t => ({ nghieng: mem(t / .4) * .38, dau: .16, tayP: [.55, -1.6], tayT: [.55, -1.6], tayTruoc: 1 }),
  'gọi điện': () => ({ tayP: [1.1, 1.95], dau: -.04, camKey: 'dien_thoai' }),
  'xem điện thoại': () => ({ tayP: [.85, 1.25], dau: .12, camKey: 'dien_thoai' }),
  'uống trà': t => ({ tayP: [.95, 1.65 + S_(t * 2.5) * .18], dau: -.05 + S_(t * 2.5) * .04, camKey: 'coc_tra' }),
  'nâng ly': () => ({ tayP: [1.25, .85], nghieng: .04, camKey: 'ly_ruou' }),
  'đưa giấy': t => ({ tayP: [tron(.4, 1.25, mem(t / .3)), .35], camKey: 'ho_so' }),
  'đọc giấy': () => ({ tayP: [.85, 1.25], dau: .1, camKey: 'ho_so' }),
  'đưa tiền': t => ({ tayP: [tron(.4, 1.25, mem(t / .3)), .4], camKey: 'tien' }),
  'cầm thuốc': () => ({ tayP: [1.05, 1.15], camKey: 'thuoc' }),
  'cầm usb': () => ({ tayP: [1.1, 1.2], camKey: 'usb' }),
  'cầm mic': () => ({ tayP: [.95, 1.65], camKey: 'micro' }),
  'cầm quạt': t => ({ tayP: [.85 + S_(t * 5) * .15, 1.35], camKey: 'quat' }),
};
const NOI_TAY = [
  t => ({ tayP: [.75 + S_(t * 6) * .12, .95 + S_(t * 6 + 1) * .15] }),
  t => ({ tayP: [.55, 1.25 + S_(t * 5) * .18], tayT: [.45, .6] }),
  t => ({ tayT: [.7 + S_(t * 5) * .1, .8], tayP: [.7 - S_(t * 5) * .1, .8] }),
  t => ({ tayP: [1.05 + S_(t * 5.5) * .14, .5 + S_(t * 5) * .12], dau: S_(t * 4) * .04 }),
  t => ({ tayP: [.65, 1.05 + S_(t * 4.5) * .14], tayT: [.9 + S_(t * 4) * .12, .35], nghieng: .04 }),
  t => ({ tayP: [.45, -1.2], tayT: [.78 + S_(t * 5.2) * .16, .88] }),
  t => ({ tayP: [.85, 1.45 + S_(t * 6.2) * .16], dau: -.03 + S_(t * 5) * .05 }),
  t => ({ tayP: [1.2 + S_(t * 4.8) * .1, .75], tayT: [.55, -1.1], nghieng: .05 }),
];
function tuChonCuChi(loiText, e, roleKey, dem, prevCu) {
  const s = bo(loiText || '');
  const kwRules = [
    [/\b(uống trà|chén trà|cà phê|trà nóng|tách trà)\b/, 'uống trà'],
    [/\b(rượu|nâng ly|chúc mừng|cạn ly|ly rượu)\b/, 'nâng ly'],
    [/\b(điện thoại|gọi điện|nghe máy|gọi ngay|đầu dây|bấm số|alo)\b/, 'gọi điện'],
    [/\b(nhắn tin|xem tin|lướt mạng|màn hình)\b/, 'xem điện thoại'],
    [/\b(hợp đồng|hồ sơ|bằng chứng|giấy tờ|chữ ký|sao kê|hóa đơn|danh sách)\b/, 'đưa giấy'],
    [/\b(tiền|tỷ|triệu|chuyển khoản|đầu tư|thẻ đen|thẻ vip|cọc|bồi thường)\b/, 'đưa tiền'],
    [/\b(thuốc|chất độc|thạch tín|ống tiêm|giải độc|viên thuốc|bỏ độc)\b/, 'cầm thuốc'],
    [/\b(usb|chip|giải mã|file|dữ liệu)\b/, 'cầm usb'],
    [/\b(bản tin|phát biểu|hội trường|micro|sân khấu|trực tiếp|phóng sự)\b/, 'cầm mic'],
    [/\b(câm mồm|đứng lại|khốn nạn|vô dụng|độc ác|đừng hòng|biến ngay|im ngay)\b/, dem % 2 ? 'đập bàn' : 'bước tới'],
    [/\b(không thể nào|cái gì|trời ơi|chết rồi|hả|thật sao|sốc quá)\b/, 'lùi lại'],
    [/\b(xin tha|xin tòa|tham kiến|bẩm|làm ơn|tha cho|đầu thú)\b/, 'chắp tay'],
    [/\b(vỗ tay|tuyệt vời|xuất sắc|quá đỉnh|chúc mừng)\b/, 'vỗ tay'],
    [/\b(cảm ơn|chào mừng|tạm biệt|chào buổi sáng|xin chào)\b/, 'vẫy tay'],
  ];
  for (const [rx, act] of kwRules) {
    if (rx.test(s) && act !== prevCu && CU[act]) return act;
  }
  const royal = /^(hoang_de|hoang_hau|vuong_gia|quy_phi|thai_tu|tieu_thu)/.test(roleKey || '');
  const pools = {
    gian: ['chỉ tay', 'bước tới', 'đập bàn', 'chống nạnh'],
    am_anh: ['quay lưng', 'cầm quạt', 'khoanh tay', 'thì thầm'],
    deu: ['cầm quạt', 'khoanh tay', 'nhún vai', 'bước tới'],
    so_hai: ['lùi lại', 'run', 'ôm đầu', 'che miệng'],
    khinh: ['khoanh tay', 'quay lưng', 'nhún vai', 'lắc đầu'],
    ngai: ['gãi đầu', 'che miệng', 'nhún vai', 'đưa tay'],
    quyet_tam: ['bước tới', 'chỉ tay', 'đưa tay', 'chống nạnh'],
    soc: ['lùi lại', 'che miệng', 'ôm đầu', 'giơ tay'],
    cuoi: ['cười lớn', 'vẫy tay', 'vỗ tay', 'gật đầu'],
    vua: royal ? ['cầm quạt', 'khoanh tay', 'chống nạnh', 'nhún vai'] : ['khoanh tay', 'chống nạnh', 'nhún vai', 'bước tới'],
    lanh: royal ? ['cầm quạt', 'quay lưng', 'khoanh tay', 'bước tới'] : ['khoanh tay', 'đút túi', 'quay lưng', 'bước tới'],
    khoc: ['lau nước mắt', 'ôm đầu', 'lắc đầu', 'run'],
    thuong: ['lau nước mắt', 'ôm đầu', 'lắc đầu', 'nhún vai'],
    ngo: ['gãi đầu', 'nhún vai', 'lắc đầu', 'đưa tay'],
    yeu: ['gật đầu', 'đưa tay', 'vẫy tay', 'chắp tay'],
  };
  const pool = (pools[e] || ['đưa tay', 'gật đầu', 'nhún vai', 'khoanh tay']).filter(a => a !== prevCu && CU[a]);
  return pool.length ? pool[dem % pool.length] : 'gật đầu';
}
const GIONG = { ao_dai_nam: 'Thiện Minh', ao_dai_nu: 'Ngọc Huyền', ao_dai_trang: 'Trúc Ly', co_gai_non_la: 'Quỳnh Anh', doanh_nhan_nu: 'Mai Anh', cong_an: 'Phạm Tuyên', tham_phan: 'Xuân Vĩnh', tai_xe: 'Hải Đăng', nong_dan: 'Thanh Bình', dhs_nam: 'Hải Đăng', dhs_nu: 'Trúc Ly', dhs_nam_nha: 'Hải Đăng', dhs_nu_nha: 'Trúc Ly', ban_cung_phong: 'Quốc Tuấn', tu_van_vien: 'Minh Đức', chu_quan: 'Phạm Tuyên', bo_que: 'Thanh Bình', tong_tai: 'Thiện Minh', thieu_gia: 'Hải Đăng', chang_re: 'Quốc Tuấn', tro_ly: 'Minh Đức', ve_si: 'Phạm Tuyên', quan_gia: 'Xuân Vĩnh', lao_gia: 'Thanh Bình', bac_si: 'Minh Đức', dai_ca: 'Phạm Tuyên', nu_ngheo: 'Ngọc Huyền', nu_lot_xac: 'Ngọc Huyền', co_dau: 'Ngọc Huyền', tra_xanh: 'Trúc Ly', nu_tong_tai: 'Mai Anh', me_chong: 'Đoan Trang', bao_mau: 'Quỳnh Anh', y_ta: 'Quỳnh Anh', me_que: 'Đoan Trang', be_trai: 'Quỳnh Anh', be_gai: 'Quỳnh Anh', than_y: 'Quốc Tuấn', su_phu: 'Thanh Bình', chien_than: 'Thiện Minh', sat_thu: 'Phạm Tuyên', bao_ve: 'Adam bựa', co_hang_xom: 'Trúc Ly', ong_hang_xom: 'Xuân Vĩnh', hoang_de: 'Thiện Minh', hoang_hau: 'Ngọc Huyền', vuong_gia: 'Thiện Minh', tieu_thu: 'Trúc Ly', quy_phi: 'Mai Anh', cung_nu: 'Quỳnh Anh', thai_giam: 'Xuân Vĩnh', tuong_quan: 'Phạm Tuyên', thai_tu: 'Hải Đăng', ceo_cong_nghe: 'Thiện Minh', mc_ban_tin: 'Ngọc Huyền', chuyen_gia_tai_chinh: 'Minh Đức', streamer: 'Hải Đăng', hlv_gym: 'Phạm Tuyên', luat_su: 'Xuân Vĩnh', nha_khoa_hoc: 'Thanh Bình', dau_bep: 'Quốc Tuấn', nha_dau_tu: 'Xuân Vĩnh', co_giao_tre: 'Ngọc Huyền', ky_su_ai: 'Hải Đăng', bac_si_tam_ly: 'Mai Anh', ca_si: 'Trúc Ly', nha_thiet_ke: 'Quỳnh Anh', nha_bao: 'Thiện Minh', phi_cong: 'Phạm Tuyên', kien_truc_su: 'Minh Đức', chu_shop: 'Ngọc Linh' };
const VAI_ALIAS = [
  // Cung đình & cổ trang Đại Việt
  [/hoàng đế|nhà vua|\bvua\b|bệ hạ|hoàng thượng/, 'hoang_de'],
  [/hoàng hậu|mẫu hậu|thái hậu/, 'hoang_hau'],
  [/quý phi|phi tần|nương nương|hoàng phi|ái phi/, 'quy_phi'],
  [/vương gia|thân vương|hoàng tử|quận công|công tử/, 'vuong_gia'],
  [/thái tử|đông cung/, 'thai_tu'],
  [/tiểu thư|công chúa|quận chúa|nữ hiệp|xuyên không/, 'tieu_thu'],
  [/cung nữ|thị nữ|nha hoàn|a hoàn|tỳ nữ/, 'cung_nu'],
  [/thái giám|công công|quan hầu|nội thị/, 'thai_giam'],
  [/tướng quân|thị vệ|lính gác|ngự lâm|võ tướng|đại tướng/, 'tuong_quan'],
  [/thần y|thầy thuốc|lang y|đông y|đại phu|thái y/, 'than_y'],
  // Hiện đại & đời thường (kiểm tra vai nữ đặc thù trước vai chung)
  [/nữ tổng tài|nữ chủ tịch|nữ giám đốc|sếp nữ|chị sếp/, 'nu_tong_tai'],
  [/bác sĩ tâm lý|chuyên gia tâm lý|nhà tâm lý/, 'bac_si_tam_ly'],
  [/cô giáo|nữ giáo viên|nữ giảng viên/, 'co_giao_tre'],
  [/thẩm phán|chủ tọa|quan tòa|quan phủ|tri phủ/, 'tham_phan'],
  [/luật sư|công tố|kiểm sát|biện hộ/, 'luat_su'],
  [/tổng tài|giám đốc|chủ tịch|trưởng phòng|tổng giám đốc|\bsếp\b/, 'tong_tai'],
  [/nhà đầu tư|cá mập|cổ đông|đại gia/, 'nha_dau_tu'],
  [/cảnh sát|công an|an ninh|thanh tra|đặc vụ|điều tra viên|trinh sát/, 'cong_an'],
  [/kỹ sư|lập trình|developer|hacker|\bit\b/, 'ky_su_ai'],
  [/kiến trúc|xây dựng|công nhân/, 'kien_truc_su'],
  [/đầu bếp|bếp trưởng|phụ bếp/, 'dau_bep'],
  [/phi công|cơ trưởng|tiếp viên/, 'phi_cong'],
  [/streamer|reviewer|tiktoker|youtuber|kol|koc|blogger|influencer/, 'streamer'],
  [/ca sĩ|thần tượng|idol|diễn viên|người mẫu|nghệ sĩ/, 'ca_si'],
  [/nhà thiết kế|stylist|họa sĩ|designer/, 'nha_thiet_ke'],
  [/chủ shop|bán hàng|thu ngân|lễ tân|phục vụ|bồi bàn/, 'chu_shop'],
  [/tài xế|shipper|grab|lái xe|xe ôm/, 'tai_xe'],
  [/áo dài|nữ sinh áo dài/, 'ao_dai_nu'],
  [/nông dân|lão nông|ngư dân/, 'nong_dan'],
  [/\bhlv\b|huấn luyện viên|vận động viên|cầu thủ|võ sĩ/, 'hlv_gym'],
  [/bác sĩ|y sĩ|dược sĩ/, 'bac_si'],
  [/y tá|điều dưỡng/, 'y_ta'],
  [/phóng viên|nhà báo|biên tập|\bmc\b|người dẫn|phát thanh/, 'mc_ban_tin'],
  [/giáo sư|tiến sĩ|giảng viên|thầy giáo|sư phụ|cố vấn|chuyên gia/, 'nha_khoa_hoc'],
  [/doanh nhân|nhà sáng lập|founder|startup|\bceo\b/, 'ceo_cong_nghe'],
  [/quản gia|giám tuyển|quản lý/, 'quan_gia'],
  [/bảo vệ|vệ sĩ|gác cổng/, 've_si'],
  [/sát thủ|kẻ trộm|tên cướp|kẻ xấu|giang hồ|côn đồ|đại ca/, 'sat_thu'],
  [/bé trai|cậu bé|con trai nhỏ|thiếu niên/, 'be_trai'],
  [/bé gái|cô bé|con gái nhỏ/, 'be_gai'],
  [/mẹ chồng|phu nhân|quý bà|bà chủ/, 'me_chong'],
  [/cô dâu/, 'co_dau'],
  [/trà xanh|tiểu tam|tình địch|ác nữ|phản diện nữ/, 'tra_xanh'],
  [/bà ngoại|bà nội|bà lão|bà bán|\bmẹ\b/, 'me_que'],
  [/ông ngoại|ông nội|ông lão|lão gia|\bbố\b|\bcha\b/, 'lao_gia'],
  [/nhân viên|thư ký|kế toán|chuyên viên|trợ lý|thực tập/, 'tro_ly'],
  [/nữ sinh|sinh viên nữ|bạn gái|\bvợ\b|chị gái|em gái|cô gái|phụ nữ|\bnữ\b/, 'nu_ngheo'],
  [/học sinh|sinh viên|nghiên cứu sinh|bạn trai|chồng|anh trai|em trai|chàng trai|thanh niên|khách hàng|bệnh nhân|nạn nhân/, 'dhs_nam'],
];
const _vaiNuFallbackRx = /(?:^|\s)(?:nữ|cô|chị|bà|mẹ|vợ|gái|nàng|tiểu thư|phi|hậu|nương|công chúa)(?=\s|$)/i;
const maVai = (s, allowFallback = false) => {
  s = bo(s);
  let b = null, d = 0, bIsVar = true;
  for (const [, L] of KHO) {
    for (const [ma, ten] of L) {
      const n = bo(ten);
      if (n === s && !ma.includes('__')) return ma;
      const isVar = ma.includes('__');
      const k = n === s ? s.length + 100 : (n.startsWith(s) || s.startsWith(n) || n.includes(s) ? s.length : 0);
      if (k > d || (k === d && k > 0 && bIsVar && !isVar)) { d = k; b = ma; bIsVar = isVar; }
    }
  }
  if (b) return b;
  const sd = boDau(s);
  for (const [rx, target] of VAI_ALIAS) {
    if (rx.test(s)) return target;
  }
  for (const [, L] of KHO) {
    for (const [ma, ten] of L) {
      const nd = boDau(ten);
      const isVar = ma.includes('__');
      if (nd === sd || (sd.length >= 3 && (nd.includes(sd) || sd.includes(nd)))) {
        if (!b || (bIsVar && !isVar)) { b = ma; bIsVar = isVar; if (!isVar && nd === sd) return ma; }
      }
    }
  }
  if (b) return b;
  if (allowFallback) return _vaiNuFallbackRx.test(s) ? 'nu_ngheo' : 'tro_ly';
  return null;
};
const maNoi = s => {
  s = bo(s);
  let b = null, d = 0, bIsVar = true;
  for (const [ma, L] of Object.entries(NOI)) {
    const isVar = ma.includes('__');
    for (const n of [ma, ...L]) {
      if (n && s.includes(n) && (n.length > d || (n.length === d && bIsVar && !isVar))) { d = n.length; b = ma; bIsVar = isVar; }
    }
  }
  if (b) return b;
  const sd = boDau(s);
  for (const [ma, L] of Object.entries(NOI)) {
    const isVar = ma.includes('__');
    for (const n of [ma, ...L]) {
      const nd = boDau(n);
      if (nd && nd.length >= 3 && sd.includes(nd) && (nd.length > d || (nd.length === d && bIsVar && !isVar))) { d = nd.length; b = ma; bIsVar = isVar; }
    }
  }
  if (b) return b;
  const toks = sd.split(/[^a-z0-9]+/).filter(w => w.length >= 2);
  if (toks.length >= 2) {
    let bestScore = 0;
    for (const [ma, L] of Object.entries(NOI)) {
      const isVar = ma.includes('__');
      for (const n of L) {
        const ntoks = boDau(n).split(/[^a-z0-9]+/).filter(w => w.length >= 2);
        if (!ntoks.length) continue;
        const hit = ntoks.filter(w => toks.includes(w)).length;
        const ratio = hit / ntoks.length;
        const sc = hit * 10 + ratio + (isVar ? 0 : 0.05);
        if (hit >= 2 && ratio >= 0.65 && sc > bestScore) {
          bestScore = sc;
          b = ma;
        }
      }
    }
  }
  return b;
};
const NEN_XOAY = [
  'proc/van_phong_hien_dai', 'proc/van_phong_open_space', 'proc/phong_hop_kinh',
  'proc/cafe_cua_so_mua', 'proc/chung_cu_hien_dai', 'proc/van_phong_pantry',
  'proc/penthouse', 'proc/van_phong_hanh_lang', 'proc/studio_quay_phim', 'proc/van_phong_dem',
];
const NEN_NHOM = {
  van_phong: ['proc/van_phong_hien_dai', 'proc/van_phong_open_space', 'proc/van_phong_hanh_lang', 'proc/van_phong_le_tan', 'proc/van_phong_pantry', 'proc/phong_giam_doc_goc_nghieng', 'proc/van_phong_ban_cong', 'proc/van_phong_dem', 'phong_tong_tai'],
  phong_hop: ['phong_hop', 'proc/phong_hop_kinh', 'proc/phong_hop_hoi_dong', 'proc/phong_hop_nho'],
  cafe: ['quan_ca_phe', 'proc/cafe_cua_so_mua', 'proc/cafe_san_vuon', 'proc/cafe_quay_bar', 'proc/quan_tra_sua_viet'],
  nha_hang: ['proc/nha_hang_sang', 'proc/quan_an_viet', 'cu/quan_nhau', 'cu/bep_quan'],
  benh_vien: ['phong_benh_vip', 'cu/benh_vien', 'proc/hanh_lang_benh_vien_dem', 'proc/phong_kham_bac_si', 'proc/phong_cap_cuu', 'proc/nha_thuoc_viet'],
  nha_o: ['biet_thu_trong', 'proc/chung_cu_hien_dai', 'proc/penthouse', 'proc/phong_bep_hien_dai', 'proc/phong_lam_viec_tai_nha', 'proc/ban_cong_chung_cu_dem', 'proc/hanh_lang_chung_cu', 'cu/phong_khach', 'proc/ky_tuc_xa_viet'],
  toa_an: ['proc/toa_an', 'proc/hanh_lang_toa_an', 'proc/van_phong_luat_su', 'proc/phong_tham_van', 'proc/sanh_hanh_chinh_vn'],
  khach_san: ['cua_khach_san', 'proc/sanh_khach_san', 'proc/phong_khach_san_dem'],
  ham_xe: ['ham_xe', 'proc/bai_do_xe_ngam'],
  duong_pho: ['cu/pho_viet', 'proc/pho_dem_viet', 'proc/cho_dem_viet', 'proc/pho_co_hoi_an', 'proc/trung_tam_sai_gon', 'proc/hem_nho_dem', 'proc/cong_vien_chieu', 'cu/pho_mua_bao'],
  san_thuong: ['proc/san_thuong_hoang_hon', 'cu/san_thuong'],
  lop_hoc: ['proc/lop_hoc_hien_dai', 'proc/nha_sach_hien_dai', 'cu/san_truong', 'cu/truong_cap3'],
  cung_dinh: ['dai_dien', 'ngu_hoa_vien', 'khue_phong', 'san_hoang_cung', 'nha_lao_co', 'pho_co', 'dao_quan', 'hieu_thuoc_nam'],
};
function canonicalNen(id) {
  const k = String(id || '').trim();
  return (typeof LEGACY_REDIRECT !== 'undefined' && LEGACY_REDIRECT[k]) ? LEGACY_REDIRECT[k] : k;
}
function baseFamilyNen(id) {
  return canonicalNen(id).split('__')[0];
}
function makeLocLabel(raw, chosenKey) {
  const cleaned = String(raw || '').replace(/\s+/g, ' ').trim();
  if (cleaned) return cleaned.toUpperCase();
  if (typeof window !== 'undefined' && window.VP_SCENES) {
    const vp = window.VP_SCENES.get(chosenKey);
    if (vp && vp.ten) return String(vp.ten).toUpperCase();
  }
  const arr = NOI[chosenKey];
  return arr && arr[0] ? String(arr[0]).toUpperCase() : '';
}
function xoayNenTrung(q, usedList, usedBases) {
  const cq = canonicalNen(q);
  const usedRaw = Array.isArray(usedList) ? usedList : [];
  const usedCanonArr = usedRaw.map(canonicalNen);
  const usedCanonSet = new Set(usedCanonArr);
  const basesArr = Array.isArray(usedBases) ? usedBases : usedCanonArr.map(baseFamilyNen);
  const usedBaseSet = new Set(basesArr);
  const prevCanon = usedCanonArr.length ? usedCanonArr[usedCanonArr.length - 1] : '';
  const prevBase = basesArr.length ? basesArr[basesArr.length - 1] : '';
  const qBase = baseFamilyNen(cq);
  if (!usedCanonSet.has(cq) && qBase !== prevBase) return cq;

  const candSet = new Set();
  for (const pool of Object.values(NEN_NHOM)) {
    const has = pool.some(it => it === q || canonicalNen(it) === cq || baseFamilyNen(it) === qBase);
    if (!has) continue;
    pool.forEach(it => candSet.add(it));
  }
  if (typeof window !== 'undefined' && window.VP_SCENES) {
    const meta = window.VP_SCENES.get(q) || window.VP_SCENES.get(cq);
    const cat = meta && (meta.niche || meta.category);
    if (cat && typeof window.VP_SCENES.byCategory === 'function') {
      const sibs = window.VP_SCENES.byCategory(cat) || [];
      sibs.forEach(it => candSet.add(typeof it === 'string' ? (it.startsWith('proc/') ? it : 'proc/' + it) : 'proc/' + it.id));
    } else if (cat && Array.isArray(window.VP_SCENE_CATALOG)) {
      window.VP_SCENE_CATALOG.filter(sc => sc.niche === cat).forEach(sc => candSet.add('proc/' + sc.id));
    }
  }
  const cands = [...candSet].map(canonicalNen);
  const pool = cands.length ? cands : NEN_XOAY.map(canonicalNen);
  const uniq = [...new Set(pool)];

  // Tier 1: chưa dùng cả canonical lẫn base family
  const t1 = uniq.find(c => !usedCanonSet.has(c) && !usedBaseSet.has(baseFamilyNen(c)));
  if (t1) return t1;
  // Tier 2: chưa dùng canonical và khác base family liền trước
  const t2 = uniq.find(c => !usedCanonSet.has(c) && baseFamilyNen(c) !== prevBase);
  if (t2) return t2;
  // Tier 3: khác canonical liền trước và ít dùng gần đây nhất
  const t3Pool = uniq.filter(c => c !== prevCanon);
  if (t3Pool.length) {
    let best = t3Pool[0], bestIdx = Infinity;
    for (const c of t3Pool) {
      const li = usedCanonArr.lastIndexOf(c);
      if (li < bestIdx) { bestIdx = li; best = c; }
    }
    return best;
  }
  // Fallback cuối: lấy từ NEN_XOAY toàn cục khác liền trước
  const fb = NEN_XOAY.map(canonicalNen).find(c => c !== prevCanon && !usedCanonSet.has(c))
    || NEN_XOAY.map(canonicalNen).find(c => c !== prevCanon);
  return fb || cq;
}
const DOAN_NEN_MAP = [
  [/đại điện|hoàng cung|triều đình|ngai vàng|cung điện/, 'dai_dien'],
  [/ngự hoa viên|thượng uyển|hoa viên|vườn hoa/, 'ngu_hoa_vien'],
  [/nhà lao|nhà ngục|ngục tối|đại lao|thiên lao|nhà tù|trại giam|phòng giam/, 'nha_lao_co'],
  [/khuê phòng|tẩm cung|hậu cung|phủ đường/, 'khue_phong'],
  [/sân hoàng cung|ngọ môn|hoàng thành|sân rồng/, 'san_hoang_cung'],
  [/đạo quán|chùa cổ|đền cổ|thiền viện|miếu cổ/, 'dao_quan'],
  [/hiệu thuốc nam|tiệm thuốc bắc|thầy thuốc|y quán|thuốc đông y/, 'hieu_thuoc_nam'],
  [/thẩm vấn|hỏi cung|điều tra|đồn công an/, 'proc/phong_tham_van'],
  [/trong xe|trong ô tô|ghế sau|xe hơi/, 'proc/trong_xe_hoi'],
  [/hành lang văn phòng|thang máy công ty/, 'proc/van_phong_hanh_lang'],
  [/sảnh khách sạn|lễ tân khách sạn/, 'proc/sanh_khach_san'],
  [/showroom|siêu xe|đại lý xe/, 'proc/showroom_oto'],
  [/nhà sách|hiệu sách/, 'proc/nha_sach_hien_dai'],
  [/nhà thuốc|hiệu thuốc|dược phẩm/, 'proc/nha_thuoc_viet'],
  [/chợ đêm|phố ẩm thực/, 'proc/cho_dem_viet'],
  [/trà sữa|trà chanh|trà đào/, 'proc/quan_tra_sua_viet'],
  [/metro|tàu điện|sân ga/, 'proc/toa_tau_metro_vn'],
  [/ký túc xá|phòng trọ sinh viên/, 'proc/ky_tuc_xa_viet'],
  [/ngân hàng|quầy giao dịch/, 'proc/ngan_hang_viet'],
  [/chứng khoán|tài chính|cổ phiếu|tiền ảo|đầu tư|lãi suất/, 'proc/san_giao_dich'],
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
  [/quán ăn|quán phở|quán bún|quán mì|ẩm thực việt|nhà hàng việt/, 'proc/quan_an_viet'],
  [/nhà hàng|tiệc tối|đầu bếp|ẩm thực|rượu vang/, 'proc/nha_hang_sang'],
  [/startup|khởi nghiệp|gọi vốn|giám đốc|họp nhóm/, 'proc/van_phong_hien_dai'],
  [/hội an|phố cổ|áo dài|truyền thống|đèn lồng/, 'proc/pho_co_hoi_an'],
  [/sinh viên|lớp học|giảng viên|trường học|thi cử/, 'proc/lop_hoc_hien_dai'],
  [/mưa bão|bão|đêm mưa|sấm sét/, 'cong_biet_thu_mua'],
  [/biển|du lịch|nghỉ dưỡng|resort/, 'proc/bo_bien_hoang_hon'],
  [/đà lạt|rừng thông|núi|đồi chè/, 'cu/doi_che'],
];
const doanNen = (text, prev, idx = 0, usedList = []) => {
  const s = bo(text || '');
  const usedCanonArr = [...new Set([...(usedList || []), ...(prev ? [prev] : [])].map(canonicalNen).filter(Boolean))];
  const usedCanonSet = new Set(usedCanonArr);
  const usedBases = usedCanonArr.map(baseFamilyNen);
  const prevCanon = prev ? canonicalNen(prev) : (usedCanonArr[usedCanonArr.length - 1] || '');
  const prevBase = prevCanon ? baseFamilyNen(prevCanon) : '';
  if (typeof window !== 'undefined' && window.VP_SCENES) {
    const vp = window.VP_SCENES.match(text, usedCanonArr);
    if (vp) {
      const cand = canonicalNen('proc/' + vp.id);
      if (!usedCanonSet.has(cand) && baseFamilyNen(cand) !== prevBase) return cand;
    }
  }
  for (const [rx, target] of DOAN_NEN_MAP) {
    if (!rx.test(s)) continue;
    const ct = canonicalNen(target);
    if (!usedCanonSet.has(ct) && baseFamilyNen(ct) !== prevBase) return ct;
    const rot = xoayNenTrung(target, usedCanonArr, usedBases);
    if (rot !== prevCanon) return rot;
  }
  const xoayCanon = NEN_XOAY.map(canonicalNen);
  for (let i = 0; i < xoayCanon.length; i++) {
    const pick = xoayCanon[(idx + i) % xoayCanon.length];
    if (!usedCanonSet.has(pick) && baseFamilyNen(pick) !== prevBase) return pick;
  }
  for (let i = 0; i < xoayCanon.length; i++) {
    const pick = xoayCanon[(idx + i) % xoayCanon.length];
    if (pick !== prevCanon) return pick;
  }
  return xoayCanon[idx % xoayCanon.length] || 'proc/van_phong_hien_dai';
};
// Tự động nạp toàn bộ 28 bối cảnh tranh vẽ tay HD mới trong tong_tai/nen/ + nâng cấp proc/... tương ứng
const NEW_ART_SCENES = [
  ['vp_open_space', ['văn phòng mở tranh', 'văn phòng mở', 'open space', 'khu làm việc mở'], 'phong', 0, 'van_phong'],
  ['vp_tang_ca_dem', ['văn phòng tăng ca đêm', 'văn phòng đêm', 'tăng ca đêm'], 'phong', 0.14, 'van_phong'],
  ['vp_hanh_lang', ['hành lang văn phòng', 'hành lang thang máy công ty', 'hành lang tầng 18'], 'phong', 0, 'van_phong'],
  ['vp_pantry', ['pantry văn phòng', 'góc nghỉ pantry', 'góc cà phê văn phòng'], 'cafe', 0, 'van_phong'],
  ['vp_le_tan', ['sảnh lễ tân', 'sảnh lễ tân hạng a', 'quầy lễ tân công ty'], 'phong', 0, 'van_phong'],
  ['vp_hop_kinh', ['phòng họp kính', 'phòng họp vách kính trái', 'phòng họp nhóm sáng'], 'phong', 0, 'phong_hop'],
  ['vp_hop_hd_dem', ['phòng họp hội đồng đêm', 'phòng họp hội đồng vip', 'họp cổ đông đêm'], 'phong', 0.14, 'phong_hop'],
  ['vp_ban_cong', ['ban công văn phòng', 'ban công công ty chiều', 'sân vườn tầng 12'], 'pho', 0, 'van_phong'],
  ['cafe_mua_dem', ['quán cà phê mưa', 'cà phê góc kính mưa', 'cà phê đêm mưa'], 'mua', 0.16, 'cafe'],
  ['cafe_san_vuon', ['cà phê sân vườn', 'cà phê sân vườn sáng', 'quán cà phê cây xanh'], 'que', 0, 'cafe'],
  ['quan_pho_viet', ['quán phở việt', 'quán phở hà nội sáng', 'quán phở sáng', 'quán ăn việt'], 'cafe', 0, 'nha_hang'],
  ['nha_hang_sang', ['nhà hàng sang', 'nhà hàng việt sang trọng', 'tiệc tối nhà hàng'], 'cafe', 0.12, 'nha_hang'],
  ['chung_cu_sang', ['chung cư hiện đại', 'phòng khách chung cư sáng', 'phòng khách chung cư'], 'phong', 0, 'nha_o'],
  ['penthouse_dem', ['penthouse đêm', 'penthouse kính tràn đêm', 'căn hộ penthouse', 'penthouse'], 'phong', 0.14, 'nha_o'],
  ['bep_hien_dai', ['bếp hiện đại', 'phòng bếp có đảo bếp', 'nhà bếp hiện đại sáng'], 'bep', 0, 'nha_o'],
  ['home_office', ['phòng làm việc tại nhà', 'góc làm việc tại nhà', 'home office'], 'phong', 0, 'nha_o'],
  ['phong_ngu_hien_dai', ['phòng ngủ hiện đại', 'phòng ngủ tối giản', 'phòng ngủ master'], 'phong', 0, 'nha_o'],
  ['ban_cong_cc_dem', ['ban công chung cư đêm', 'ban công nhìn phố đêm', 'ban công đêm'], 'dem', 0.16, 'nha_o'],
  ['hanh_lang_cc', ['hành lang chung cư', 'hành lang chung cư tầng 15', 'trước cửa căn hộ'], 'phong', 0, 'nha_o'],
  ['san_nha_que_tet', ['sân nhà quê tết', 'phòng khách ngày tết', 'nhà quê đón tết', 'sân nhà tết'], 'que', 0, 'nha_o'],
  ['hanh_lang_bv_dem', ['hành lang bệnh viện đêm', 'hành lang trực đêm bệnh viện', 'hành lang khoa cấp cứu'], 'dem', 0.18, 'benh_vien'],
  ['phong_kham_bs', ['phòng khám bác sĩ', 'phòng khám tư vấn', 'phòng khám nội'], 'phong', 0, 'benh_vien'],
  ['phong_cap_cuu', ['phòng cấp cứu', 'phòng hồi sức icu', 'khu cấp cứu'], 'phong', 0.04, 'benh_vien'],
  ['nha_thuoc_spa', ['spa chăm sóc da', 'phòng spa trị liệu', 'nhà thuốc spa'], 'phong', 0, 'benh_vien'],
  ['lop_hoc_hien_dai', ['lớp học hiện đại', 'lớp học phổ thông', 'lớp 12a1'], 'phong', 0, 'lop_hoc'],
  ['thu_vien_sach', ['thư viện đại học', 'thư viện sách', 'không gian đọc sách', 'nhà sách hiện đại'], 'phong', 0, 'lop_hoc'],
  ['san_truong_vn', ['sân trường việt nam', 'sân trường ghế đá', 'khuôn viên trường chiều'], 'que', 0, 'lop_hoc'],
  ['ky_tuc_xa_sv', ['ký túc xá sinh viên', 'ký túc xá khu b', 'phòng ktx buổi tối'], 'phong', 0.12, 'nha_o'],
];
const JPG_UPGRADE = {
  'proc/van_phong_open_space': 'vp_open_space', 'proc/vp_mo_sang': 'vp_open_space',
  'proc/van_phong_dem': 'vp_tang_ca_dem', 'proc/vp_tang_ca_mua': 'vp_tang_ca_dem',
  'proc/van_phong_hanh_lang': 'vp_hanh_lang', 'proc/vp_hanh_lang_kinh': 'vp_hanh_lang',
  'proc/van_phong_pantry': 'vp_pantry', 'proc/vp_pantry_cafe': 'vp_pantry',
  'proc/van_phong_le_tan': 'vp_le_tan', 'proc/vp_le_tan_vip': 'vp_le_tan',
  'proc/phong_hop_kinh': 'vp_hop_kinh', 'proc/vp_hop_kinh_trai': 'vp_hop_kinh',
  'proc/phong_hop_hoi_dong': 'vp_hop_hd_dem', 'proc/vp_hop_hd_dem': 'vp_hop_hd_dem',
  'proc/van_phong_ban_cong': 'vp_ban_cong', 'proc/vp_ban_cong_chieu': 'vp_ban_cong',
  'proc/cafe_cua_so_mua': 'cafe_mua_dem', 'proc/at_cafe_mua': 'cafe_mua_dem',
  'proc/cafe_san_vuon': 'cafe_san_vuon', 'proc/at_cafe_san_vuon': 'cafe_san_vuon',
  'proc/quan_an_viet': 'quan_pho_viet', 'proc/at_pho_sang': 'quan_pho_viet',
  'proc/nha_hang_sang': 'nha_hang_sang', 'proc/at_nha_hang_tiec': 'nha_hang_sang',
  'proc/chung_cu_hien_dai': 'chung_cu_sang', 'proc/no_khach_sang': 'chung_cu_sang',
  'proc/penthouse': 'penthouse_dem', 'proc/no_penthouse_toi': 'penthouse_dem',
  'proc/phong_bep_hien_dai': 'bep_hien_dai', 'proc/no_bep_dao': 'bep_hien_dai',
  'proc/phong_lam_viec_tai_nha': 'home_office', 'proc/no_home_office': 'home_office',
  'proc/no_ngu_master': 'phong_ngu_hien_dai',
  'proc/ban_cong_chung_cu_dem': 'ban_cong_cc_dem', 'proc/no_ban_cong_dem': 'ban_cong_cc_dem',
  'proc/hanh_lang_chung_cu': 'hanh_lang_cc', 'proc/no_hanh_lang_cc': 'hanh_lang_cc',
  'proc/lt_nha_tet_sang': 'san_nha_que_tet',
  'proc/hanh_lang_benh_vien_dem': 'hanh_lang_bv_dem', 'proc/yt_hanh_lang_dem': 'hanh_lang_bv_dem',
  'proc/phong_kham_bac_si': 'phong_kham_bs', 'proc/yt_kham_bac_si': 'phong_kham_bs',
  'proc/phong_cap_cuu': 'phong_cap_cuu', 'proc/yt_cap_cuu_icu': 'phong_cap_cuu',
  'proc/yt_spa_thu_gian': 'nha_thuoc_spa',
  'proc/lop_hoc_hien_dai': 'lop_hoc_hien_dai', 'proc/gd_lop_thpt': 'lop_hoc_hien_dai',
  'proc/nha_sach_hien_dai': 'thu_vien_sach', 'proc/gd_thu_vien_sang': 'thu_vien_sach',
  'proc/gd_san_truong': 'san_truong_vn',
  'proc/ky_tuc_xa_viet': 'ky_tuc_xa_sv', 'proc/gd_ky_tuc_xa': 'ky_tuc_xa_sv',
};
for (const [id, kws, amb, dark, grp] of NEW_ART_SCENES) {
  NOI[id] = kws;
  DUNG[id] = [580, 1840, 1135, .86];
  TIENG[id] = amb;
  if (dark) TOI[id] = dark;
  NEN_NHOM[grp] = [id, ...(NEN_NHOM[grp] || [])];
}
Object.assign(LEGACY_REDIRECT, JPG_UPGRADE);
// Tự động nạp toàn bộ 320+ bối cảnh từ shared/scene_catalog.json (20 ngách đời sống × 16 góc/cảnh)
if (typeof window !== 'undefined' && Array.isArray(window.VP_SCENE_CATALOG)) {
  const _vpPools = {};
  for (const sc of window.VP_SCENE_CATALOG) {
    const key = 'proc/' + sc.id;
    const kws = [...new Set([bo(sc.ten), ...(sc.k || []).map(bo)].filter(Boolean))];
    if (!NOI[key]) NOI[key] = kws;
    else NOI[key] = [...new Set([...NOI[key], ...kws])];
    if (!DUNG[key]) DUNG[key] = [600, 1820, 1135, .86];
    if (!TIENG[key]) TIENG[key] = sc.amb || 'phong';
    if (sc.dark && !TOI[key]) TOI[key] = sc.dark;
    (_vpPools[sc.niche] = _vpPools[sc.niche] || []).push(key);
  }
  for (const [nid, keys] of Object.entries(_vpPools)) {
    NEN_NHOM['vp_' + nid] = keys;
  }
}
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
const TEN_NU_RX = /(?:^|\s)(?:mẹ|cô|chị|bà|nữ|vợ|y\s*tá|trang|linh|hà|lan|mai|vy|ngọc|thảo|nhung|hương|chi|my|ly|huyền|quỳnh|anh|thư|nga|hoa|diệu|trâm|yến|tuyết|ngân|nhi|hạnh|đào|oanh|liên|vân|thủy|dương|dung|liễu|phi|hậu|nương|công chúa|tiểu thư|diễm|nguyệt|chiêu|trinh)(?=\s|$)/i;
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
  const kb = { bai, kieu: /^\s*KIỂU\s*:.*(một|1)\s*người/im.test(s) ? 'ke' : 'thoai', khung: null,  ten: 'Phim', nhac: 'tram_lang', canh: [], loi: [], bao: [] }; let vai = {}, giong = {}, c = null, cho = [], nguoiKe = null, giongKe = null; const usedCanon = [], usedBases = []; // cho: dòng CHỮ, XOÁY viết trước CẢNH đầu tiên, để dành cho cảnh đó
  const tim = ten => { ten = ten.trim(); if (!vai[ten]) { const m = maVai(ten); if (!m) { kb.bao.push(`Chưa biết vai "${ten}", tạm dùng vai phù hợp giới tính`); } vai[ten] = m || maVai(ten, true); } return ten; };
  const them = o => { if (!c && ['chu', 'xoay', 'ke1'].includes(o.k)) { cho.push(o); return; } if (!c) { kb.bao.push('Có câu nằm trước dòng CẢNH'); const dn = doanNen(s, null, 0, usedCanon); usedCanon.push(canonicalNen(dn)); usedBases.push(baseFamilyNen(dn)); c = { nen: dn, locLabel: makeLocLabel('', dn), muc: [], vai: { ...vai }, co: {} }; kb.canh.push(c); } c.muc.push(o); };
  const noi = (o, loi) => { o.i = kb.loi.length; const camRole = o.e || (o.ai && AI[vai[o.ai]] ? AI[vai[o.ai]].e : ''); const isNu = o.ai ? isTenNu(o.ai, vai[o.ai]) : 0; kb.loi.push({ ai: o.ai || 'ke', ke: o.k === 'ke' ? 1 : 0, nu: isNu, e: camRole || '', giong: o.ai ? giongCua(o.ai, vai[o.ai]) : 'Xuân Vĩnh', loi: loi.replace(/^\s*,/, '').trim(), hien: loi }); them(o); };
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
    else if (m = l.match(/^VAI\s*:\s*(.+)/i)) m[1].split(';').forEach(p => { const [a, b = a] = p.split('=').map(x => x.trim()); if (!a) return; const gi = b.match(/giọng\s+([^,()]+)/i), pk = b.match(/\(([^)]+)\)/); const baseRole = b.replace(/\(.*?\)/g, '').replace(/,?\s*giọng.*/i, '').trim(); const k = maVai(baseRole); if (!k) kb.bao.push(`Chưa có kiểu nhân vật "${b}", tự khớp vai phù hợp`); let finalKey = k || maVai(baseRole + ' ' + a, true); if (pk) { const ov = parsePhuKien(pk[1]); if (Object.keys(ov).length) { finalKey = `${finalKey}__${boDau(a).replace(/[^a-z0-9]+/g, '_')}`; AI[finalKey] = { ...AI[k || maVai(baseRole + ' ' + a, true)], ...ov }; GIONG[finalKey] = GIONG[k || maVai(baseRole + ' ' + a, true)]; } } vai[a] = finalKey; if (gi) giong[a] = gi[1].trim(); });
    else if (m = l.match(/^CẢNH\s*:\s*(.+)/i)) { const prev = usedCanon.length ? usedCanon[usedCanon.length - 1] : null; const q = maNoi(m[1]); if (!q) kb.bao.push(`Dòng ${n + 1}: chưa có bối cảnh "${m[1]}", máy tự chọn bối cảnh gần chủ đề`); const picked = q ? xoayNenTrung(q, usedCanon, usedBases) : doanNen(m[1], prev, kb.canh.length, usedCanon); const cp = canonicalNen(picked); usedCanon.push(cp); usedBases.push(baseFamilyNen(cp)); c = { nen: cp, nenTuChon: !q, moRaw: m[1], locLabel: makeLocLabel(m[1], cp), muc: cho, vai: { ...vai }, co: {} }; cho = []; kb.canh.push(c); }
    else if (m = l.match(/^CÓ\s*:\s*(.+)/i)) m[1].split(/;|,(?![^(]*\))/).forEach(p => { const z = p.match(/^\s*([^(]+?)\s*(?:\((.+)\))?\s*$/); if (z && c) { c.co[tim(z[1])] = ngoac(z[2]); c.vai[z[1].trim()] = vai[z[1].trim()]; } });
    else if (m = l.match(/^(VÀO|RA)\s*:\s*(.+)/i)) m[2].split(',').forEach(p => them({ k: bo(m[1]) === 'ra' ? 'ra' : 'vao', ai: tim(p) }));
    else if (m = l.match(/^KỂ\s*(?:\(([^)]+)\))?\s*:\s*(.+)/i)) noi({ k: 'ke', ai: m[1] ? tim(m[1]) : null }, m[2]);
    else if (m = l.match(/^CHỮ\s*:\s*(.+)/i)) them({ k: 'chu', s: m[1] });
    else if (m = l.match(/^XOÁY\s*:\s*(.+)/i)) them({ k: 'xoay', s: m[1] });
    else if (m = l.match(/^THỜI GIAN\s*:\s*(.+)/i)) them({ k: 'thoigian', s: m[1].trim() });
    else if (m = l.match(/^HÌNH\s*:\s*([^(]+?)(?:\s*\((.+)\))?$/i)) { const hd = typeof maDo === 'function' ? maDo(m[1]) : null; if (!hd) kb.bao.push(`Dòng ${n + 1}: chưa có hình "${m[1]}"`); them({ k: 'hinh', hinh: hd || 'giấy tờ', chu: (m[2] || '').trim() }); }
    else if (m = l.match(/^CẮT ĐÔI\s*:\s*([^|]+)\|\s*(.+)$/i)) them({ k: 'tach_doi', ai: tim(m[1]), bi: tim(m[2]) });
    else if (m = l.match(/^KẾT\s*:\s*(.+)/i)) them({ k: 'ket', s: m[1].split('|').map(x => x.trim()) });
    else if (m = l.match(/^\*\s*(.+?)\s+tát\s+(.+)$/i)) them({ k: 'tat', ai: tim(m[1]), bi: tim(m[2]) });
    else if (m = l.match(/^([^:(]{1,30}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/)) { const g = ngoac(m[2]); if (g.la) kb.bao.push(`Dòng ${n + 1}: chưa hiểu "${g.la}"`); if (m[3].split(/\s+/).length > 32) kb.bao.push(`Dòng ${n + 1}: câu dài quá, nên tách làm hai`); noi({ k: 'noi', ai: tim(m[1]), ...g }, m[3].replace(/^"|"$/g, '')); }
    else if (m = l.match(/^([^:(]{1,30}?)\s*\(([^)]*)\)$/)) them({ k: 'mat', ai: tim(m[1]), ...ngoac(m[2]) }); else kb.bao.push(`Dòng ${n + 1}: không hiểu "${l.slice(0, 40)}"`);
    if (c) for (const o of c.muc) for (const a of [o.ai, o.bi]) if (a && !c.vai[a]) c.vai[a] = vai[a];
  }); const postCanon = [], postBases = []; kb.canh.forEach((sc, idx) => { const prev = postCanon.length ? postCanon[postCanon.length - 1] : null; if (sc.nenTuChon) { const txt = (sc.moRaw || '') + ' ' + sc.muc.filter(o => o.i !== undefined).map(o => kb.loi[o.i].loi).join(' '); sc.nen = doanNen(txt, prev, idx, postCanon); } else { sc.nen = xoayNenTrung(sc.nen, postCanon, postBases); } sc.nen = canonicalNen(sc.nen); if (!sc.locLabel) sc.locLabel = makeLocLabel(sc.moRaw || '', sc.nen); postCanon.push(sc.nen); postBases.push(baseFamilyNen(sc.nen)); delete sc.nenTuChon; delete sc.moRaw; }); for (const c of kb.canh) { const d = {}; for (const [a, m] of Object.entries(c.vai)) if (c.co[a] || c.muc.some(o => o.ai === a || o.bi === a)) { if (d[m]) kb.bao.push(`${a} và ${d[m]} cùng một kiểu nhân vật nên trông giống hệt nhau`); d[m] = a; } } kb.bao = [...new Set(kb.bao)]; return kb;
}
// Chiều rộng nửa thân thực tế của nhân vật (tính cả cỡ vai, bụng, nón lá, tai nghe, voan, chồng giấy cầu vồng 2.5D và cử chỉ vươn tay)
const rongVai = (ma, s, e, isPC, cu) => {
  const c = (typeof AI !== 'undefined' && AI[ma]) || {};
  const scale = (s || 0.84) * (c.be || c.to || 1);
  let hw = (isPC ? 168 : 160) * scale * (c.bung ? Math.min(1.18, c.bung === 1 ? 1.12 : 0.5 + 0.5 * c.bung) : 1);
  if (c.toc === 'non') hw += 34 * scale;
  if (c.tainghe) hw += 14 * scale;
  if (c.voan) hw += 20 * scale;
  if (isPC && (e === 'vua' || e === 'deu')) hw += 48 * scale;
  if (Array.isArray(cu) && cu.some(q => ['chỉ tay', 'đưa tay', 'đưa giấy', 'đưa tiền', 'đập bàn', 'cầm quạt'].includes(q))) hw += 18 * scale;
  return hw;
};
function xepHangKhongDe(names, vaiMap, cs, V, hasNam, ci) {
  const sl = names.length;
  if (!sl) return { P: {}, giua: (V[0] + V[1]) / 2, csFit: cs };
  const isPC = typeof window !== 'undefined' && window.TEMPLATE_STYLE === 'paper_cutout_25d';
  const leftSafe = hasNam ? Math.max(1080, V[0]) : Math.max(240, Math.min(V[0] - 120, 420));
  const rightSafe = Math.min(2180, Math.max(V[1] + 120, 2000));
  const availW = Math.max(700, rightSafe - leftSafe);
  const hws = names.map(a => rongVai(vaiMap[a], cs, 'n', isPC));
  const gapBase = 44 * cs;
  const reqW = hws.reduce((sum, hw) => sum + hw * 2, 0) + Math.max(0, sl - 1) * gapBase;
  const fit = reqW > availW ? Math.max(0.58, availW / reqW) : 1;
  const csFit = cs * fit;
  const gap = Math.max(24 * csFit, gapBase * fit);
  const totalW = hws.reduce((sum, hw) => sum + hw * 2 * fit, 0) + Math.max(0, sl - 1) * gap;
  const giuaRaw = (V[0] + V[1]) / 2 + (ci % 3 === 1 ? -30 : ci % 3 === 2 ? 30 : 0);
  const giua = totalW < availW ? kep(giuaRaw, leftSafe + totalW / 2, rightSafe - totalW / 2) : (leftSafe + rightSafe) / 2;
  const P = {};
  let curX = giua - totalW / 2;
  names.forEach((a, i) => {
    const hw = hws[i] * fit;
    curX += hw;
    P[a] = { x: curX, y: V[2] - (sl >= 4 && i % 2 ? 26 : 0), s: csFit };
    curX += hw + gap;
  });
  return { P, giua, csFit };
}
let KB, TL, ENV = [];
function dung(kb, dai) { // danh sách cú máy với giờ
  if (kb.kieu === 'ke') return dungKe(kb, dai); KB = kb; let t = 0; const tl = { canh: [], noi: [], am: [], shots: [], cu: [], phude: [] }, am = (t, ten, to = 1) => tl.am.push({ t, ten, to });
  const transPool = ['paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus'];
  let prevTrans = '';
  kb.canh.forEach((c, ci) => {
    const t0 = t, vao = c.muc.filter(o => o.k === 'vao').map(o => o.ai), ten = [...new Set([...Object.keys(c.co), ...c.muc.flatMap(o => [o.ai, o.bi]).filter(Boolean)])];
    // chỗ đứng: tính theo chiều rộng thực từng vai + co đều khi đông người để tuyệt đối không đè hình
    const nam = ten.filter(a => c.co[a]?.cu?.includes('nằm')), dung_ = ten.filter(a => !nam.includes(a)), V = DUNG[c.nen] || [640, 1780, 1110, .84], cs = V[3], sl = dung_.length;
    const lay = xepHangKhongDe(dung_, c.vai, cs, V, nam.length > 0, ci);
    const P = lay.P, giua = lay.giua, csFit = lay.csFit;
    nam.forEach((a, idx) => P[a] = { x: 450 + idx * 360, y: 1000, s: .8, nam: 1 });
    ten.forEach(a => { const d = AI[c.vai[a]].e; P[a] = { ...P[a], ma: c.vai[a], e: c.co[a]?.e || (['khoc', 'cuoi', 'soc', 'gian', 'yeu'].includes(d) ? 'n' : d), cu: c.co[a]?.cu || [], vao: vao.includes(a) ? 1e9 : -9, ra: 1e9, tg: 0 }; if (nam.includes(a)) P[a].e = c.co[a].e || 'thuong'; });
    let truoc = null, dem = 0, moi = 1, lastSplit = -9, prevE = null, prevKieu = '', prevCamMove = '', prevSpeaker = ''; const lastCuBy = {};
    let sceneTrans = '';
    if (ci > 0) {
      sceneTrans = transPool.find((tr, ti) => ti === (ci % transPool.length) && tr !== prevTrans) || transPool.find(tr => tr !== prevTrans) || 'paper_flip';
      prevTrans = sceneTrans;
    }
    const moves = ['in', 'out', 'panL', 'panR', 'punch'];
    const conDay = a => P[a] && P[a].vao < t && P[a].ra > t, ban = a => truoc && truoc !== a && conDay(truoc) ? truoc : ten.find(b => b !== a && conDay(b)); // người còn trong phòng để nói chuyện cùng
    const chup = nn => { const o = {}; for (const a of ten) { const p = P[a]; let nhin = nn && nn !== a ? nn : ban(a); const bx = nhin ? P[nhin].x : giua; o[a] = { ...p, lat: p.nam ? 0 : bx < p.x ? 1 : 0 }; } return o; };
    const them = (d, o) => {
      const isFirst = !!moi;
      const cm = o.camMove || moves[(ci * 3 + dem) % moves.length];
      tl.cu.push({ t0: t, t1: t + d, c, nen: c.nen, P: chup(o.ai), giua, cs: csFit, sanY: V[2], moi, isNewScene: isFirst, locLabel: isFirst ? (c.locLabel || '') : '', trans: isFirst ? sceneTrans : '', camMove: cm, ...o });
      if (o.kieu) prevKieu = o.kieu;
      prevCamMove = cm;
      moi = 0; t += d;
    };
    if (ci) am(t, sceneTrans === 'paper_flip' ? 'paper_flip' : sceneTrans === 'shutter_wipe' ? 'shutter' : 'vut', .78);
    if (c.nen === 'proc/toa_an') am(t + .12, 'bua_toa', .95);
    else if (c.nen === 'proc/truong_quay_thoi_su') am(t + .05, 'tin_tuc', .85);
    else if (c.nen === 'proc/san_khau_dien_thuyet') am(t + .15, 'vo_tay', .65);
    c.muc.forEach((o, oi) => {
      const p = o.ai && P[o.ai], d = o.i !== undefined ? dai[o.i] : 0;
      if (o.k === 'noi') {
        if (o.e) p.e = o.e;
        const explicitCu = o.cu.filter(q => q !== 'nói');
        if (explicitCu.length) {
          p.cu = explicitCu;
        } else if (p.nam) {
          p.cu = [];
        } else if (p.cu.includes('quỳ')) {
          p.cu = ['quỳ'];
        } else {
          const picked = tuChonCuChi(kb.loi[o.i]?.loi, p.e, p.ma, dem, lastCuBy[o.ai]);
          p.cu = [picked];
        }
        if (p.cu.length) lastCuBy[o.ai] = p.cu[0];
        p.tg = t; dem++;
        const clash = truoc && truoc !== o.ai && ['gian', 'vua', 'lanh', 'am_anh', 'deu', 'khinh'].includes(prevE) && ['gian', 'soc', 'cuoi', 'vua', 'am_anh', 'so_hai', 'quyet_tam'].includes(p.e) && dem >= 3 && (dem - lastSplit) >= 4;
        let kieu = moi || (dem % 7 === 0 && sl + nam.length > 2) ? 'toan' : ['soc', 'gian', 'am_anh', 'so_hai'].includes(p.e) ? ['nghieng', 'can', 'nghieng', 'trung'][dem % 4] : p.e === 'khoc' ? ['can', 'trung'][dem % 2] : ['doi', 'trung', 'can', 'doi', 'toan'][dem % 5];
        if (clash && P[truoc] && !p.nam && !P[truoc].nam) { kieu = ['can', 'doi', 'nghieng'][dem % 3]; lastSplit = dem; am(t, 'vut_nhe', .85); }
        else if (p.e === 'am_anh') am(t, 'cang_thang', .55);
        else if (p.e === 'soc' || p.e === 'so_hai') am(t, 'dau', .8);
        else if (p.cu.includes('đập bàn')) am(t + .26, 'dau', .95);
        else if (p.cu.includes('chỉ tay') || p.cu.includes('bước tới')) am(t, 'vut_nhe', 1.15);
        else if (p.cu.includes('vỗ tay')) am(t, 'vo_tay', .65);
        // Smart shot/reverse-shot camera move & framing alternation (zero consecutive identical (kieu, camMove))
        let cm = kieu === 'nghieng' ? 'punch' : moves[(ci * 2 + dem) % moves.length];
        if (prevSpeaker && prevSpeaker !== o.ai) {
          if (prevCamMove === 'panL') cm = 'panR';
          else if (prevCamMove === 'panR') cm = 'panL';
          else if (prevCamMove === 'in' && kieu !== 'nghieng') cm = 'out';
          else if (prevCamMove === 'out' && kieu !== 'nghieng') cm = 'in';
          if (kieu === prevKieu && !moi) {
            const altPool = ['can', 'trung', 'doi', 'toan'].filter(k => k !== prevKieu);
            kieu = altPool[dem % altPool.length];
          }
        }
        if (kieu === prevKieu && cm === prevCamMove) {
          cm = moves.find(m => m !== prevCamMove) || 'out';
          if (kieu !== 'nghieng' && kieu === prevKieu) {
            const alt = ['can', 'trung', 'doi', 'toan'].find(k => k !== prevKieu);
            if (alt) kieu = alt;
          }
        }
        const gap = ['gian', 'vua', 'cuoi', 'deu', 'quyet_tam'].includes(p.e) ? 0.04 : ['soc', 'am_anh', 'so_hai'].includes(p.e) ? 0.14 : ['khoc', 'yeu', 'thuong', 'ngai'].includes(p.e) ? 0.12 : 0.07;
        tl.noi.push({ i: o.i, t: t + .03 });
        them(d + gap, { k: 'noi', ai: o.ai, voi: ban(o.ai), i: o.i, kieu, dem, ci, camMove: cm, reframe: (d >= 4.2 ? 1 : 0) });
        truoc = o.ai; prevSpeaker = o.ai; prevE = p.e;
      } else if (o.k === 'ke') { tl.noi.push({ i: o.i, t: t + .03 }); them(d + .10, { k: 'ke', ai: o.ai, i: o.i, kieu: moi ? 'toan' : (dem % 2 ? 'trung' : 'toan'), dem: ++dem, ci }); }
      else if (o.k === 'mat') { if (o.e) p.e = o.e; p.cu = o.cu; p.tg = t; am(t, 'dau', 1.0); them(.72, { k: 'mat', ai: o.ai, kieu: p.e === 'soc' || p.e === 'gian' ? 'nghieng' : 'can', dem: ++dem, ci, camMove: 'punch' }); }
      else if (o.k === 'vao') { p.vao = t; [0, .22, .44, .66].forEach(z => am(t + z, 'buoc', 1.4)); them(.80, { k: 'vao', ai: o.ai, voi: ban(o.ai), kieu: 'doi', dem: ++dem, ci }); }
      else if (o.k === 'ra') { am(t, 'buoc'); p.ra = t; them(.75, { k: 'ra', ai: o.ai, voi: ban(o.ai), kieu: 'doi', dem: ++dem, ci }); }
      else if (o.k === 'tat') { p.e = 'gian'; p.cu = []; P[o.bi].cu = []; am(t + .1, 'vut', 1.1); am(t + .42, 'dau', 1.35); am(t + .42, 'chot', .82); P[o.bi].e = 'soc'; them(1.45, { k: 'tat', ai: o.ai, voi: o.bi, kieu: 'doi', dem: ++dem, ci }); P[o.bi].e = 'khoc'; P[o.bi].do_ = 1; truoc = o.bi; }
      else if (o.k === 'thoigian') { am(t, 'shutter', .65); them(1.15, { k: 'thoigian', s: o.s, dem: ++dem, ci }); }
      else if (o.k === 'hinh') { am(t, 'bup', 1.2); them(1.8, { k: 'hinh', hinh: o.hinh, chu: o.chu, dem: ++dem, ci }); }
      else if (o.k === 'tach_doi') { lastSplit = dem; am(t, 'vut', 1.1); am(t + .05, 'dau', 1.0); them(1.4, { k: 'tach_doi', ai: o.ai, voi: o.bi, kieu: 'tach_doi', dem: ++dem, ci }); }
      else if (o.k === 'chu') { tl.chuCho = o.s; }
      else if (o.k === 'xoay') { am(t, 'vut', 1.1); am(t + .6, 'vut_nhe', 1.1); am(t + 1.2, 'shutter', 1.1); am(t + 2, 'tram', 1); them(2.3, { k: 'xoay', s: o.s, ma: ten.map(a => P[a]).find(z => z.nam)?.ma || (P[truoc] || P[ten[0]] || { ma: 'tro_ly' }).ma, ci }); }
      else if (o.k === 'ket') { am(t, 'tram', 1.15); them(2.8, { k: 'ket', s: o.s, ai: (tl.cu[tl.cu.length - 1] && tl.cu[tl.cu.length - 1].ai) || ten[0], kieu: 'can', dem: ++dem, ci }); }
      const cuoi = tl.cu[tl.cu.length - 1]; if (tl.chuCho && o.k !== 'chu') { cuoi.chu = tl.chuCho; am(cuoi.t0 + .25, 'stamp', 1.0); tl.chuCho = null; }
    });
    tl.canh.push({ t0, t1: t, amb: TIENG[c.nen] || 'phong' });
  });
  tl.T = t; TL = tl; chiaPhude(kb, tl, dai); return tl;
}
const _VINA_TAG_RX = /\[[^\]\n]{1,48}\]/g;
function chiaPhude(kb, tl, dai) {
  for (const q of tl.noi) { const L0 = kb.loi[q.i], cleanHien = String(L0.hien || '').replace(_VINA_TAG_RX, ' ').replace(/\s+/g, ' ').trim(), tu = cleanHien ? cleanHien.split(/\s+/) : [], ve_ = []; let a = []; for (const w of tu) { a.push(w); if (/[.,!?]$/.test(w)) { ve_.push(a); a = []; } } if (a.length) ve_.push(a); for (let i = 0; i < ve_.length; i++) if (ve_[i].length < 3 && ve_[i + 1] && ve_[i + 1].length < 6) { ve_[i + 1].unshift(...ve_[i]); ve_.splice(i--, 1); } const cum = []; for (const x of ve_) { const n = Math.ceil(x.length / 7); let z = 0; for (let j = 1; j <= n; j++) { const y = Math.round(x.length * j / n); cum.push(x.slice(z, y)); z = y; } } const L = cum.reduce((z, x) => z + x.join(' ').length + 2, 0); let p = 0; for (const x of cum) { const n = x.join(' ').length + 2; tl.phude.push({ a: q.t + dai[q.i] * p / L, b: q.t + dai[q.i] * (p + n) / L, tu: x, ke: L0.ke }); p += n; } }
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
      const N = o.nguoi || cuoi || [{ ten: 'x', ma: 'tro_ly', cu: [] }]; cuoi = N;
      const dung_ = N.filter(p => !p.cu.includes('nằm')), namList = N.filter(p => p.cu.includes('nằm')), nam = namList.length > 0;
      const vaiMap = {}; N.forEach(p => { vaiMap[p.ten] = p.ma; });
      const lay = xepHangKhongDe(dung_.map(p => p.ten), vaiMap, cs, V, nam, ci);
      const P = lay.P, csKe = lay.csFit;
      namList.forEach((p, idx) => P[p.ten] = { x: 450 + idx * 360, y: 1000, s: .8 });
      N.forEach(p => { const nm = p.cu.includes('nằm'); P[p.ten] = { ...(P[p.ten] || { x: 450, y: 1000, s: .8 }), nam: nm ? 1 : 0, ma: p.ma, e: p.e || 'n', cu: p.cu.filter(x => x !== 'nằm'), noi: p.cu.includes('nói'), vao: o.vao ? t : -9, ra: 1e9, tg: t }; });
      N.forEach((p, i) => { const q = N[i ? 0 : 1]; P[p.ten].lat = q && !P[p.ten].nam ? (P[q.ten].x < P[p.ten].x ? 1 : 0) : 0; });
      if (N.every(p => p.cu.includes('cúi chào'))) N.forEach(p => P[p.ten].lat = 0); // cùng cúi về một phía
      const goc = { c, nen: c.nen, P, giua: lay.giua, cs: csKe, sanY: V[2], ai: N[0].ten, voi: N[1]?.ten, dem, i: o.i }, them = (a, b, q) => tl.cu.push({ ...goc, t0: a, t1: b, k: 'ke1', ...q }), soc = N.some(p => p.e === 'soc');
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
const cap = s => s.kieu === 'doi' && s.voi && s.P[s.ai] && s.P[s.voi] && !s.P[s.ai].nam && !s.P[s.voi].nam; // cú đôi: hai người đứng sát lại giữa cảnh nhưng vẫn cách nhau an toàn
const XX = (s, a) => {
  const P = s.P, x = P[a].x;
  if (!cap(s) || (a !== s.ai && a !== s.voi)) return x;
  const isPC = typeof window !== 'undefined' && window.TEMPLATE_STYLE === 'paper_cutout_25d';
  const b = a === s.ai ? s.voi : s.ai;
  const hwA = rongVai(P[s.ai].ma, s.cs, P[s.ai].e, isPC);
  const hwB = rongVai(P[s.voi].ma, s.cs, P[s.voi].e, isPC);
  const r = Math.max((NG ? 265 : 238) * s.cs, (hwA + hwB) / 2 + 34 * s.cs);
  return s.giua + (x < P[b].x ? -r : r);
};
const thay = (s, a) => {
  const isPC = typeof window !== 'undefined' && window.TEMPLATE_STYLE === 'paper_cutout_25d';
  if (isPC && s.k === 'ke') return 1;
  return ['can', 'trung'].includes(s.kieu) ? a === s.ai : cap(s) ? a === s.ai || a === s.voi : 1;
};
const ANH = {}, ANH_BLUR = {}; const LOP = document.createElement('canvas');
const _CUR_C = document.createElement('canvas'), _PREV_C = document.createElement('canvas');
window.STUDIO_LOOK = window.STUDIO_LOOK || 'studio_paint';
window.STUDIO_TRANS = window.STUDIO_TRANS || 'auto';
window.SUB_STYLE = window.SUB_STYLE || 'cinema_pill';
window.STUDIO_FX = window.STUDIO_FX !== false;
let _GRAIN_TILE = null;
function getGrainTile() {
  if (_GRAIN_TILE) return _GRAIN_TILE;
  const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d');
  const id = g.createImageData(256, 256), d = id.data;
  let sd = 1337; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < d.length; i += 4) {
    const v = Math.max(0, Math.min(255, Math.round(238 + (rnd() - 0.5) * 34)));
    d[i] = v; d[i + 1] = Math.max(0, v - 2); d[i + 2] = Math.max(0, v - 6); d[i + 3] = 255;
  }
  g.putImageData(id, 0, 0);
  // Subtle watercolor paper blotches
  for (let i = 0; i < 18; i++) {
    const bx = rnd() * 256, by = rnd() * 256, br = 24 + rnd() * 48;
    const gr = g.createRadialGradient(bx, by, 2, bx, by, br);
    gr.addColorStop(0, i % 2 ? 'rgba(214,200,178,0.16)' : 'rgba(255,250,238,0.18)');
    gr.addColorStop(1, 'rgba(240,234,220,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }
  return _GRAIN_TILE = c;
}
function paintFinishBg(src, key) {
  const cv = document.createElement('canvas'); cv.width = BW; cv.height = BH; const g = cv.getContext('2d');
  g.drawImage(src, 0, 0, BW, BH);
  // Warm paper / gouache surface texture so flat procedural walls feel painted
  g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = key.startsWith('proc/') ? 0.16 : 0.08;
  const pat = g.createPattern(getGrainTile(), 'repeat'); if (pat) { g.fillStyle = pat; g.fillRect(0, 0, BW, BH); }
  g.restore();
  // Atmospheric top-down light cone + soft ground depth falloff
  const gy = (DUNG[key] && DUNG[key][2]) || 1120;
  g.save(); g.globalCompositeOperation = 'screen';
  const topG = g.createRadialGradient(BW * 0.5, BH * 0.08, 80, BW * 0.5, BH * 0.25, BW * 0.62);
  topG.addColorStop(0, 'rgba(255,244,218,0.14)'); topG.addColorStop(1, 'rgba(255,244,218,0)');
  g.fillStyle = topG; g.fillRect(0, 0, BW, BH); g.restore();
  const botG = g.createLinearGradient(0, gy - 80, 0, BH);
  botG.addColorStop(0, 'rgba(20,16,28,0)'); botG.addColorStop(1, 'rgba(20,16,28,0.22)');
  g.fillStyle = botG; g.fillRect(0, gy - 80, BW, BH - (gy - 80));
  const corG = g.createRadialGradient(BW * 0.5, BH * 0.48, BH * 0.38, BW * 0.5, BH * 0.5, BW * 0.62);
  corG.addColorStop(0, 'rgba(18,14,26,0)'); corG.addColorStop(1, 'rgba(18,14,26,0.26)');
  g.fillStyle = corG; g.fillRect(0, 0, BW, BH);
  // Pre-cache soft-DOF half-res canvas for medium/close-up shots
  const bl = document.createElement('canvas'); bl.width = Math.round(BW / 2); bl.height = Math.round(BH / 2);
  const bg = bl.getContext('2d'); bg.imageSmoothingQuality = 'high'; bg.filter = 'blur(3px)';
  bg.drawImage(cv, 0, 0, bl.width, bl.height);
  ANH[key] = cv; ANH_BLUR[key] = bl;
}
function giaiChongDe(s, t) {
  const isPC = typeof window !== 'undefined' && window.TEMPLATE_STYLE === 'paper_cutout_25d' && !!window.PAPER_CUTOUT;
  const u = t - s.t0;
  const res = {};
  const standing = [];
  for (const a of Object.keys(s.P || {})) {
    const p = s.P[a];
    if (!(s.k === 'ke' && (a === s.ai || isPC)) && (p.vao > t + .001 || p.ra + 1 < t) || !thay(s, a)) continue;
    const lang = s.k !== 'ke1' && s.k !== 'vao' && (s.i === undefined || s.k === 'ke' || s.ai !== a);
    let e = !lang || s.k === 'mat' || s.k === 'tat' ? p.e : p.e === 'cuoi' ? 'n' : p.e === 'soc' ? (s.k === 'ke' ? 'thuong' : t - p.tg > 5 ? 'ngo' : 'soc') : p.e;
    const spP = s.ai && s.ai !== a ? s.P[s.ai] : null;
    const spE = spP ? spP.e : '';
    let listenNod = 0;
    if (lang && s.k === 'noi' && spP && !p.nam) {
      listenNod = Math.sin(t * 2.2 + p.x) * 0.015;
      if ((spE === 'gian' || spE === 'am_anh') && !p.cu.includes('quỳ')) {
        if (['lanh', 'vua', 'deu', 'quyet_tam'].includes(p.e)) e = 'khinh';
        else if (p.e === 'n') e = 'so_hai';
        listenNod -= 0.035;
      } else if (spE === 'soc' && p.e === 'n') e = 'ngo';
      else if (spE === 'khoc' && p.e === 'n') e = 'thuong';
    }
    const noi = (s.k === 'noi' && s.ai === a) || (s.k === 'ke1' && p.noi), m = noi ? kep((ENV[Math.floor(t * 60)] || 0) * 1.05) : 0;
    let d = {}, x = XX(s, a), y = cap(s) ? s.sanY : p.y, cs = cap(s) ? s.cs : p.s;
    if (noi && !p.cu.filter(q => q !== 'nói').length) d = NOI_TAY[s.dem % NOI_TAY.length](t);
    for (const q of p.cu) if (CU[q]) d = { ...d, ...CU[q](t - p.tg) };
    let di = d.di || 0, entering = 0, exiting = 0;
    if (s.k === 'vao' && s.ai === a) { const v = mem(u / .85); x = XX(s, a) + (1 - v) * (p.x <= s.giua ? -560 : 560); di = v < 1 ? 13 : 0; d = {}; entering = v < 1 ? 1 : 0; }
    if (s.k === 'ra' && s.ai === a) { x = XX(s, a) + mem(u) * (p.x <= s.giua ? -700 : 700); di = 13; exiting = 1; }
    if (s.k === 'tat') {
      if (a === s.ai) d = u < .3 ? { tayP: [tron(.3, 2.3, mem(u / .3)), .5], nghieng: -.08 } : { tayP: [tron(2.3, 1.1, mem((u - .3) / .12)), tron(.5, .2, mem((u - .3) / .12))], nghieng: tron(-.08, .16, mem((u - .3) / .12)) };
      else if (a === s.voi && u > .42) { const v = mem((u - .42) / .12); d = { dau: -.42 * v + .2 * mem((u - .9) / .4), nghieng: -.16 * v, tayP: [.5, 2.3 * v] }; }
    }
    if (d.dx && s.k !== 'vao' && s.k !== 'ra') x += d.dx * (p.lat ? -1 : 1) * cs;
    if (d.dy) y += d.dy * cs;
    if (d.rung) x += S_(t * 50) * 3;
    const hw = rongVai(p.ma, cs, e, isPC, p.cu);
    res[a] = { a, p, x, rawX: p.x, y, cs, hw, d, e, m, di, listenNod, entering, exiting, isPC };
    if (!p.nam && !exiting) standing.push(res[a]);
  }
  const hasNam = Object.values(s.P || {}).some(p => p && p.nam);
  const minStandingX = hasNam ? 1050 : 160;
  if (standing.length > 0) {
    standing.sort((u0, v0) => u0.x - v0.x || u0.rawX - v0.rawX);
    for (let pass = 0; pass < 8; pass++) {
      for (let i = 0; i < standing.length - 1; i++) {
        const L = standing[i], R = standing[i + 1];
        const avgS = (L.cs + R.cs) / 2;
        const isSlapPair = s.k === 'tat' && ((L.a === s.ai && R.a === s.voi) || (R.a === s.ai && L.a === s.voi));
        const minDist = isSlapPair ? (L.hw + R.hw - 12 * avgS) : (L.hw + R.hw + 26 * avgS);
        const curDist = R.x - L.x;
        if (curDist < minDist) {
          const push = minDist - curDist;
          if (L.entering && !R.entering) L.x -= push;
          else if (R.entering && !L.entering) R.x += push;
          else { L.x -= push / 2; R.x += push / 2; }
        }
      }
      for (const it of standing) {
        if (it.entering && (it.x < minStandingX + it.hw || it.x > BW - 160 - it.hw)) continue;
        it.x = kep(it.x, minStandingX + it.hw, BW - 160 - it.hw);
      }
    }
  }
  return res;
}
window._giaiChongDe = giaiChongDe;
window._rongVai = rongVai;
function quay(s, t, resolved) { // chọn khung: 6 kiểu cú máy & 5 hướng chuyển động để không lặp nhàm
  const res = resolved || giaiChongDe(s, t);
  const u = t - s.t0, k = kep(u / Math.max(0.1, s.t1 - s.t0)), P = s.P, min = Math.max(W / BW, H / BH) * 1.001; let L = Object.keys(P).filter(a => P[a].vao <= s.t1 && P[a].ra > s.t0);
  const kieu = (window.TEMPLATE_STYLE === 'paper_cutout_25d' && s.k === 'ke') ? 'toan' : (s.kieu === 'nghieng' ? 'trung' : s.kieu);
  if (kieu === 'doi') L = [s.ai, s.voi || L.filter(a => a !== s.ai).sort((a, b) => Math.abs(P[a].x - P[s.ai].x) - Math.abs(P[b].x - P[s.ai].x))[0]].filter(Boolean); if (['trung', 'can'].includes(kieu)) L = [s.ai || L[0]].filter(Boolean);
  if (!L.length) L = Object.keys(P); const RG = NG || VU, x = L.map(a => res[a] ? res[a].x : XX(s, a)), a = Math.min(...x), b = Math.max(...x), ph = P[s.ai] || P[L[0]], cs = s.cs || .84, cao = 470 * cs, le = (NG ? 340 : kieu === 'doi' ? 430 : 345) * cs, vua = W / (b - a + le); let cx = (a + b) / 2;
  const tl = { toan: RG ? .46 : .32, doi: RG ? .56 : .42, trung: RG ? .66 : .47, can: RG ? .86 : .58 }[kieu] || .5; let z = tl * H / cao, chan = RG ? .86 : .70; if (kieu === 'toan' || kieu === 'doi') z = Math.min(z, vua);
  if (kieu === 'toan' && (b - a + le) * Math.max(z, min) > W * 1.02) cx = s.ai && !ph.nam ? tron(res[s.ai] ? res[s.ai].x : XX(s, s.ai), (a + b) / 2, 0.25) : tron(a + W / 2 / min - le / 2, b - W / 2 / min + le / 2, mem(k));
  const cm = s.camMove || 'in';
  const eMove = mem(k);
  const settle = 1 - Math.pow(1 - kep(u / 0.22), 3);
  z = Math.max(z, min);
  // Subtle shot-entry push-in settle so every cut lands with editorial momentum
  z *= 1 + (1 - settle) * 0.022;
  if (cm === 'out') z *= tron(1.09, 1.0, eMove);
  else if (cm === 'punch') z *= tron(1.13, 1.01, mem(u / .22));
  else if (cm === 'panL') { z *= 1.045; cx += tron(42, -42, eMove); }
  else if (cm === 'panR') { z *= 1.045; cx += tron(-42, 42, eMove); }
  else z *= 1 + (kieu === 'toan' ? .052 : .068) * eMove;
  if (s.reframe && k > 0.45) {
    z *= 1 + 0.055 * mem((k - 0.45) / 0.55);
  }
  if (kieu === 'trung' && NG && !s.tia) cx += (ph.lat ? -1 : 1) * 110;
  else if ((kieu === 'can' || kieu === 'trung') && s.ai && !ph.nam) cx += (ph.lat ? -1 : 1) * 26;
  if (s.k === 'mat' || (s.k === 'noi' && ph.e === 'soc' && kieu === 'can')) z *= tron(1.12, 1, mem(u / .18));
  let cy = (ph.nam ? 1010 : cap(s) ? s.sanY : kieu === 'toan' ? Math.max(...L.map(a => P[a].y)) : ph.y) - (chan - .5) * H / z; if (kieu === 'can') cy = (ph.nam ? 740 : ph.y - 326 * ph.s) + (RG ? .06 : .06) * H / z; if (ph.nam && kieu !== 'toan') { cx = RG ? 600 : 540; if (!RG) { z = min * (1.12 + .05 * eMove); cy = 800; } }
  let rung = 0; if (s.k === 'tat' && u > .42 && u < .8) rung = 16 * (1 - (u - .42) / .38); if (s.k === 'mat' && u < .3) rung = 10 * (1 - u / .3); if (s.k === 'noi' && ph.cu && ph.cu.includes('đập bàn') && u > .25 && u < .55) rung = 12 * (1 - (u - .25) / .3);
  const driftAmp = kieu === 'can' ? 0.55 : 1.0;
  const driftX = window.STUDIO_FX !== false ? Math.sin(t * 0.85) * 1.6 * driftAmp : 0;
  const driftY = window.STUDIO_FX !== false ? Math.cos(t * 0.65) * 1.1 * driftAmp : 0;
  const rot = s.kieu === 'nghieng' ? (s.dem % 2 ? -0.055 : 0.055) : 0;
  z = Math.max(z, min); const hx = W / 2 / z, hy = H / 2 / z;
  return { z, rot, cx: kep(cx, hx, BW - hx) + (S_(t * 91) * rung + driftX) / z, cy: kep(cy, hy, BH - hy) + (S_(t * 113) * rung + driftY) / z };
}
function ngvai(g, s, a, t, resolved) { // một người trong cú máy (dùng kết quả giaiChongDe chống đè hình tuyệt đối)
  const r = resolved ? resolved[a] : giaiChongDe(s, t)[a];
  if (!r) return;
  const { p, x, y, cs, d, e, m, di, listenNod, isPC } = r;
  const lat = d.flip ? (p.lat ? 0 : 1) : p.lat;
  const cam = d.camKey && typeof CAM_DO !== 'undefined' ? CAM_DO[d.camKey] : undefined;
  const isSpeakerStart = s.k === 'noi' && s.ai === a;
  const popU = isSpeakerStart ? Math.max(0, t - s.t0) : 99;
  const o = { x, y, s: cs, e, m, t: t + p.x * .013, lat, di, ...d, dau: (d.dau || 0) + listenNod, cam, popU };
  if (!p.nam) {
    // Grounded ambient-occlusion contact shadow under standing character
    g.save();
    const ao = g.createRadialGradient(x, y + 4 * cs, 8 * cs, x, y + 4 * cs, 108 * cs);
    ao.addColorStop(0, 'rgba(12,16,28,0.34)');
    ao.addColorStop(0.55, 'rgba(12,16,28,0.16)');
    ao.addColorStop(1, 'rgba(12,16,28,0)');
    g.fillStyle = ao;
    g.beginPath(); g.ellipse(x, y + 4 * cs, 108 * cs, 24 * cs, 0, 0, TAU); g.fill();
    g.restore();
  }
  if (p.nam) {
    g.save(); g.translate(x - 10, 700); g.rotate(-1.3); g.translate(0, 326 * .8);
    if (isPC) window.PAPER_CUTOUT.drawChar(g, p.ma, { ...o, x: 0, y: 0, s: .8, bay: 1, lat: 0, tayP: [.2, .1], tayT: [.2, .1] });
    else nguoi(g, p.ma, { ...o, x: 0, y: 0, s: .8, bay: 1, lat: 0, tayP: [.2, .1], tayT: [.2, .1] });
    g.restore(); duong(g, `M${x + 110} 662C${x + 250} 640 ${x + 410} 690 ${x + 542} 748L${x + 560} 862C${x + 410} 884 ${x + 240} 866 ${x + 130} 838C${x + 106} 780 ${x + 98} 720 ${x + 110} 662Z`, '#f4f7fb', 8); co(g, x + 190, 700, x + 310, 726, x + 450, 744, 6, '#b9c4d2'); co(g, x + 200, 790, x + 330, 814, x + 460, 812, 6, '#b9c4d2'); return;
  }
  if (d.quy) {
    g.save(); g.beginPath(); g.rect(x - 400, 0, 800, y + 10); g.clip();
    if (isPC) window.PAPER_CUTOUT.drawChar(g, p.ma, { ...o, y: y + 60 * cs * d.quy });
    else nguoi(g, p.ma, { ...o, y: y + 60 * cs * d.quy });
    g.restore();
  } else if (isPC) {
    window.PAPER_CUTOUT.drawChar(g, p.ma, o);
  } else nguoi(g, p.ma, o);
  if (p.do_) { g.save(); g.globalAlpha = .55; g.translate(x + (lat ? 54 : -54) * cs, y - 304 * cs); g.scale(cs / 1.3, cs / 1.3); for (let i = 0; i < 4; i++) elip(g, -16 + i * 11, -14, 5, 17, '#e0485a'); elip(g, 0, 12, 21, 15, '#e0485a'); g.restore(); }
}
function vach(t, a = .7) { G.save(); G.globalAlpha = a; const R = Math.hypot(W, H); for (let i = 0; i < 46; i++) { const k = i / 46 * TAU + S_(i * 9 + Math.floor(t * 14) * 3) * .06, r = .36 + .08 * Math.abs(S_(i * 5 + Math.floor(t * 14))); G.fillStyle = i % 2 ? '#fff' : DEN; G.beginPath(); G.moveTo(W / 2 + Math.cos(k) * r * W * 1.15, H * .45 + S_(k) * r * H * 1.1); G.lineTo(W / 2 + Math.cos(k - .025) * R, H * .45 + S_(k - .025) * R); G.lineTo(W / 2 + Math.cos(k + .025) * R, H * .45 + S_(k + .025) * R); G.fill(); } G.restore(); }
function mua(t) { G.save(); G.strokeStyle = 'rgba(200,220,245,.4)'; G.lineWidth = 3; G.beginPath(); for (let i = 0; i < 110; i++) { const x = (i * 197.3) % (W + 200), y = ((i * 311.7 + t * 2300) % (H + 200)) - 100; G.moveTo(x - y * .1, y); G.lineTo(x - y * .1 - 7, y + 62); } G.stroke(); G.restore(); }
function dau(s, x, y, t, m = '#d3222f', co_ = 92, r = -.05) { if (t < 0) return; const k = tron(2.4, 1, mem(t / .16)); G.save(); G.translate(x, y); G.rotate(r); G.scale(k, k); G.globalAlpha = kep(t / .1); G.font = CHU(co_); let w = G.measureText(s).width + 70; if (w > W * .86) { co_ *= W * .86 / w; G.font = CHU(co_); w = G.measureText(s).width + 70; } G.fillStyle = '#fffdf4'; G.beginPath(); G.roundRect(-w / 2, -co_ * .78, w, co_ * 1.56, 18); G.fill(); G.lineWidth = 12; G.strokeStyle = m; G.stroke(); G.fillStyle = m; G.textAlign = 'center'; G.textBaseline = 'middle'; G.fillText(s, 0, 4); G.restore(); }
function viem(a) { const q = G.createRadialGradient(W / 2, H * .45, Math.min(W, H) * .35, W / 2, H * .45, Math.hypot(W, H) * .55); q.addColorStop(0, 'rgba(10,8,25,0)'); q.addColorStop(1, `rgba(10,8,25,${a})`); G.fillStyle = q; G.fillRect(0, 0, W, H); }
function xoay(s, t) { const u = t - s.t0; G.fillStyle = '#1a1046'; G.fillRect(0, 0, W, H); G.save(); G.translate(W / 2, H * .5); G.rotate(u * 2.4); for (let i = 26; i > 0; i--) { const r = i * i * 3.4; G.rotate(.33); G.fillStyle = ['#5b2bd6', '#ff5fa2', '#22c1ee', '#2a1878'][i % 4]; G.beginPath(); G.ellipse(0, 0, r, r * .82, 0, 0, TAU); G.fill(); } G.restore(); const z = tron(1.3, .3, kep(u / (s.dai || 2.3))) * (NG ? .8 : 1.1); nguoi(G, s.ma, { x: W / 2 + S_(u * 5) * 90, y: H * .5 + 230 * z, s: z, e: 'soc', t, bay: 1, xoay: u * 4.4, tayT: [2.3, .3], tayP: [2.3, .3], m: 1 }); const k = nay((u - .3) / .35); if (u > .3) { G.save(); G.translate(W / 2, H * (NG ? .2 : .24)); G.scale(k, k); let cx_ = 130; G.font = CHU(cx_); cx_ *= Math.min(1, W * .84 / G.measureText(s.s).width); vien(G, s.s, 0, 0, cx_, '#ffd93b', 28); G.restore(); } const het = (s.dai || 2.3) - .2; if (u > het) { G.fillStyle = `rgba(255,255,255,${kep((u - het) / .18)})`; G.fillRect(0, 0, W, H); } }
function phude(t) {
  const p = TL.phude.find(p => t >= p.a && t < p.b + .04); if (!p) return;
  if (window.TEMPLATE_STYLE === 'paper_cutout_25d' && window.PAPER_CUTOUT) {
    window.PAPER_CUTOUT.drawSub(G, p, t, W, H, NG, VU);
    return;
  }
  const style = window.SUB_STYLE || 'cinema_pill';
  const k = nay((t - p.a) / .14), co_ = NG ? 58 : VU ? 60 : 68, toi = NG ? 1480 : VU ? 980 : 910;
  G.font = CHU(co_); let D = [p.tu];
  if (G.measureText(p.tu.join(' ')).width > toi) {
    let b = 1e9;
    for (let i = 1; i < p.tu.length; i++) {
      const z = Math.max(G.measureText(p.tu.slice(0, i).join(' ')).width, G.measureText(p.tu.slice(i).join(' ')).width);
      if (z < b) { b = z; D = [p.tu.slice(0, i), p.tu.slice(i)]; }
    }
  }
  const tong = p.tu.join(' ').length, n_ = (t - p.a) / Math.max(.05, p.b - p.a) * tong; let dem = 0;
  const baseY = NG ? 980 : VU ? H - 84 : 1640;
  const lh = co_ * 1.28;
  const maxW = Math.max(...D.map(d => G.measureText(d.join(' ')).width));
  G.save();
  G.translate(W / 2, baseY);
  if (VU && D.length > 1) G.translate(0, -lh * .36);
  const sc = .92 + .08 * Math.min(1.06, k);
  G.scale(sc, sc);
  if (style === 'cinema_pill') {
    const px = 38, py = 20, bw = maxW + px * 2, bh = D.length * lh + py * 1.6;
    G.save();
    G.fillStyle = 'rgba(0,0,0,0.34)'; G.beginPath(); G.roundRect(-bw / 2 + 4, -bh / 2 + 8, bw, bh, 26); G.fill();
    G.fillStyle = 'rgba(12,16,28,0.82)'; G.beginPath(); G.roundRect(-bw / 2, -bh / 2, bw, bh, 26); G.fill();
    G.lineWidth = 2.5; G.strokeStyle = 'rgba(255,255,255,0.18)'; G.stroke();
    G.restore();
  }
  D.forEach((d, i) => {
    const y = (i - (D.length - 1) / 2) * lh;
    let x = -G.measureText(d.join(' ')).width / 2;
    for (const w of d) {
      const ww = G.measureText(w).width;
      const on = n_ >= dem && n_ < dem + w.length + 1;
      if (style === 'highlighter' && on) {
        G.save(); G.translate(x + ww / 2, y); G.rotate(-0.025);
        G.fillStyle = p.ke ? 'rgba(56,189,248,0.92)' : 'rgba(250,204,21,0.94)';
        G.beginPath();
        const hw = ww / 2 + 12, hh = co_ * 0.62;
        G.moveTo(-hw + 5, -hh); G.lineTo(hw + 4, -hh + 2); G.lineTo(hw - 3, hh); G.lineTo(-hw - 6, hh - 2);
        G.closePath(); G.fill();
        G.font = CHU(co_); G.textAlign = 'center'; G.textBaseline = 'middle';
        G.fillStyle = '#0f172a'; G.fillText(w, 0, 2);
        G.restore();
      } else if (style === 'cinema_pill') {
        G.save();
        G.font = CHU(co_); G.textAlign = 'left'; G.textBaseline = 'middle';
        if (on) {
          G.translate(x + ww / 2, y - 3); G.scale(1.06, 1.06);
          G.fillStyle = p.ke ? '#7dd3fc' : '#ffd93b';
          G.shadowColor = 'rgba(0,0,0,0.45)'; G.shadowBlur = 8;
          G.fillText(w, -ww / 2, 0);
        } else {
          G.fillStyle = '#f8fafc'; G.fillText(w, x, y);
        }
        G.restore();
      } else {
        G.save();
        G.font = CHU(co_); G.shadowColor = 'rgba(0,0,0,0.55)'; G.shadowBlur = 10; G.shadowOffsetY = 4;
        vien(G, w, x, y, co_, on ? (p.ke ? '#7dd3fc' : '#ffd93b') : '#ffffff', co_ * .22, DEN, 'left');
        G.restore();
      }
      x += G.measureText(w + ' ').width; dem += w.length + 1;
    }
  });
  G.restore();
}
function veStageFX(g, s, u, t, q) {
  if (window.TEMPLATE_STYLE === 'paper_cutout_25d' && window.PAPER_CUTOUT) {
    window.PAPER_CUTOUT.drawDioramaFX(g, s, u, t, W, H);
  }
  if (window.STUDIO_FX === false) return;
  const vpMeta = window.VP_SCENES ? window.VP_SCENES.get(s.nen) : null;
  const isRain = ['cong_biet_thu_mua', 'cafe_mua_dem', 'proc/cafe_cua_so_mua', 'cu/pho_mua_bao'].includes(s.nen) || (vpMeta && vpMeta.time === 'mua');
  const isLantern = ['proc/pho_co_hoi_an', 'proc/cho_dem_viet', 'proc/pho_dem_viet'].includes(s.nen) || (vpMeta && Array.isArray(vpMeta.props) && (vpMeta.props.includes('lantern_row') || vpMeta.props.includes('lantern_string')));
  g.save();
  if (isRain) {
    g.strokeStyle = 'rgba(205,228,255,0.36)'; g.lineWidth = 2.6; g.beginPath();
    for (let i = 0; i < 85; i++) {
      const rx = ((i * 197.3 + t * 140) % (W + 240)) - 120;
      const ry = ((i * 311.7 + t * 2100) % (H + 200)) - 100;
      g.moveTo(rx, ry); g.lineTo(rx - 14, ry + 58);
    }
    g.stroke();
    // Soft bokeh droplets
    for (let i = 0; i < 12; i++) {
      const bx = (i * 211 + S_(t * .4 + i) * 30) % W, by = (i * 167 + t * 18) % H;
      g.fillStyle = 'rgba(186,230,253,0.08)'; g.beginPath(); g.arc(bx, by, 14 + (i % 4) * 8, 0, TAU); g.fill();
    }
  }
  // Comic 8-ray impact burst & ground shockwave ring on slap or shock peak
  const isBurst = (s.k === 'tat' && u > 0.38 && u < 0.72) || ((s.k === 'mat' || (s.k === 'noi' && s.P[s.ai] && s.P[s.ai].e === 'soc')) && u < 0.28);
  if (isBurst) {
    const bt = s.k === 'tat' ? (u - 0.38) / 0.34 : u / 0.28;
    const tgtKey = s.k === 'tat' ? (s.voi || s.ai) : s.ai;
    const p = s.P[tgtKey];
    if (p) {
      const sx = W / 2 + (XX(s, tgtKey) - q.cx) * q.z;
      const sy = H / 2 + ((p.y - 290 * s.cs) - q.cy) * q.z;
      const gy = H / 2 + (p.y - q.cy) * q.z;
      g.globalAlpha = Math.max(0, 1 - bt);
      for (let i = 0; i < 8; i++) {
        const ang = i * TAU / 8 - 0.2;
        const r0 = (38 + bt * 95) * (s.cs || 0.84), r1 = r0 + (34 - 16 * bt);
        g.strokeStyle = i % 3 === 0 ? '#ef4444' : '#facc15'; g.lineWidth = i % 2 === 0 ? 7 : 4.5; g.lineCap = 'round';
        g.beginPath(); g.moveTo(sx + Math.cos(ang) * r0, sy + Math.sin(ang) * r0);
        g.lineTo(sx + Math.cos(ang) * r1, sy + Math.sin(ang) * r1); g.stroke();
      }
      if (s.k === 'tat') {
        g.strokeStyle = 'rgba(255,250,235,0.8)'; g.lineWidth = Math.max(2, 6 * (1 - bt));
        g.beginPath(); g.ellipse(sx, gy, (40 + 210 * bt), (8 + 26 * bt), 0, 0, TAU); g.stroke();
      }
    }
  }
  // Dramatic shock flash (1 beat) & ominous villain aura on am_anh
  const sp = s.ai && s.P[s.ai];
  if (sp && s.k === 'noi' && sp.e === 'soc' && u < 0.14) {
    g.fillStyle = `rgba(255,255,255,${((1 - u / 0.14) * 0.42).toFixed(3)})`;
    g.fillRect(0, 0, W, H);
  }
  if (sp && s.k === 'noi' && sp.e === 'am_anh') {
    const au = g.createRadialGradient(W / 2, H * 0.45, Math.min(W, H) * 0.25, W / 2, H * 0.45, Math.hypot(W, H) * 0.58);
    au.addColorStop(0, 'rgba(28,10,48,0)'); au.addColorStop(1, 'rgba(24,8,44,0.44)');
    g.fillStyle = au; g.fillRect(0, 0, W, H);
  }
  // Animated sweat drop for worried / sad active speaker
  if (sp && (s.k === 'noi' || s.k === 'mat') && ['thuong', 'lo', 'khoc', 'so_hai'].includes(sp.e)) {
    const outerSide = sp.lat ? 1 : -1;
    const sx = kep(W / 2 + (XX(s, s.ai) + outerSide * 80 * sp.s - q.cx) * q.z, 70, W - 70);
    const sy = kep(H / 2 + (sp.y - 365 * sp.s - q.cy) * q.z + (u % 1.4) * 28, 260, H - 410);
    const al = Math.max(0, Math.sin(Math.min(1, (u % 1.4) / 1.4) * Math.PI)) * 0.85;
    if (al > 0.05) {
      g.globalAlpha = al;
      duong(g, `M${sx} ${sy - 14}C${sx - 10} ${sy + 2} ${sx - 10} ${sy + 14} ${sx} ${sy + 14}C${sx + 10} ${sy + 14} ${sx + 10} ${sy + 2} ${sx} ${sy - 14}Z`, '#7dd3fc', 3.5);
    }
  }
  veCamXucFX(g, s, u, t, q);
  g.restore();
}
function veCamXucFX(g, s, u, t, q) {
  const sp = s.ai && s.P[s.ai];
  if (!sp || !['noi', 'mat'].includes(s.k) || sp.nam) return;
  // Always place comic badge on OUTER side away from neighbor & inside safe margins
  const outerSide = sp.lat ? 1 : -1;
  const bx = kep(W / 2 + (XX(s, s.ai) + outerSide * 135 * sp.s - q.cx) * q.z, 92, W - 92);
  const by = kep(H / 2 + (sp.y - 455 * sp.s - q.cy) * q.z, 275, H - 430);
  const sc = Math.max(0.75, Math.min(1.22, q.z * sp.s * 0.85));
  const pop = nay(Math.min(1, u / 0.25));
  g.save(); g.translate(bx, by); g.scale(sc * pop, sc * pop);
  if (sp.e === 'gian') {
    const pulse = 1 + S_(t * 14) * 0.14; g.scale(pulse, pulse);
    for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); co(g, 8, 22, 10, 10, 22, 8, 9, '#ef4444'); }
    g.globalAlpha = 0.65; elip(g, 24, -22 - (u % 0.8) * 28, 12, 9, '#f1f5f9', 2);
  } else if (sp.e === 'am_anh') {
    g.globalAlpha = 0.72; g.strokeStyle = '#a855f7'; g.lineWidth = 4; g.lineCap = 'round';
    for (let i = -2; i <= 2; i++) {
      const yy = ((t * 48 + i * 17) % 44) - 22;
      g.beginPath(); g.moveTo(i * 14, yy - 16); g.quadraticCurveTo(i * 14 + S_(t * 8 + i) * 7, yy, i * 14, yy + 18); g.stroke();
    }
  } else if (sp.e === 'so_hai') {
    g.rotate(S_(t * 24) * 0.12);
    g.strokeStyle = '#38bdf8'; g.lineWidth = 5; g.lineCap = 'round';
    for (const ox of [-14, 14]) { g.beginPath(); g.moveTo(ox, -20); g.quadraticCurveTo(ox + 8, 0, ox, 20); g.stroke(); }
  } else if (sp.e === 'khinh') {
    g.strokeStyle = '#334155'; g.lineWidth = 5; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-18, -14); g.lineTo(-4, 0); g.moveTo(-18, 12); g.lineTo(0, 8); g.stroke();
  } else if (sp.e === 'soc') {
    g.fillStyle = '#fef08a'; g.strokeStyle = '#dc2626'; g.lineWidth = 5;
    g.font = CHU(76); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.rotate(S_(t * 28) * 0.08);
    g.strokeText('!', 0, 0); g.fillText('!', 0, 0);
    g.strokeStyle = '#facc15'; g.lineWidth = 4; g.beginPath(); g.moveTo(22, -30); g.lineTo(38, -8); g.lineTo(28, -4); g.lineTo(42, 20); g.stroke();
  } else if (sp.e === 'ngo') {
    g.translate(0, S_(t * 6) * 8);
    g.font = CHU(68); g.textAlign = 'center'; g.textBaseline = 'middle';
    g.lineWidth = 9; g.strokeStyle = '#1e293b'; g.strokeText('?', 0, 0);
    g.fillStyle = '#38bdf8'; g.fillText('?', 0, 0);
  } else if (sp.e === 'yeu') {
    for (let i = 0; i < 2; i++) {
      const hy = -((t * 42 + i * 32) % 64), hx = i ? 24 : -10;
      g.save(); g.translate(hx, hy); g.scale(0.65, 0.65);
      duong(g, 'M0 12C-22 -4 -22 -24 0 -12C22 -24 22 -4 0 12Z', '#fb7185', 3);
      g.restore();
    }
  } else if (sp.e === 'khoc' || sp.e === 'thuong') {
    g.globalAlpha = 0.55; g.strokeStyle = '#475569'; g.lineWidth = 4; g.lineCap = 'round';
    for (let i = -1; i <= 1; i++) {
      const y0 = -24 + ((t * 28 + (i + 1) * 9) % 18);
      g.beginPath(); g.moveTo(i * 15, y0); g.lineTo(i * 15, y0 + 28); g.stroke();
    }
  }
  g.restore();
}
function veThoiGian(targetG, s, u) {
  targetG.resetTransform();
  const isPC = window.TEMPLATE_STYLE === 'paper_cutout_25d';
  // Giữ nguyên bối cảnh thật với Ken Burns mượt thay vì cắt sang màn hình đen thô!
  const bgImg = ANH_BLUR[s.nen] || ANH[s.nen];
  if (bgImg) {
    const z = (1.04 + 0.04 * kep(u / 1.15)) * Math.max(W / BW, H / BH);
    targetG.drawImage(bgImg, W / 2 - BW * z / 2, H / 2 - BH * z / 2, BW * z, BH * z);
  }
  const wash = targetG.createLinearGradient(0, 0, 0, H);
  if (isPC) {
    wash.addColorStop(0, 'rgba(255,247,230,0.42)');
    wash.addColorStop(1, 'rgba(253,230,138,0.34)');
  } else {
    wash.addColorStop(0, 'rgba(15,23,42,0.48)');
    wash.addColorStop(1, 'rgba(30,41,59,0.62)');
  }
  targetG.fillStyle = wash; targetG.fillRect(0, 0, W, H);
  const k = mem(u / 0.30);
  targetG.save();
  targetG.translate(W / 2, H * 0.48 + (1 - k) * 20);
  targetG.globalAlpha = kep(u / 0.22);
  let co_ = NG ? 48 : 46; targetG.font = CHU(co_);
  const label = String(s.s || '').trim();
  const tw = targetG.measureText(label).width;
  if (tw > W * 0.68) { co_ = Math.max(30, co_ * (W * 0.68) / tw); targetG.font = CHU(co_); }
  const pw = Math.min(W * 0.88, targetG.measureText(label).width + 132);
  const ph = co_ * 2.15;
  targetG.fillStyle = isPC ? 'rgba(255,253,246,0.96)' : 'rgba(15,23,42,0.88)';
  targetG.beginPath(); targetG.roundRect(-pw / 2, -ph / 2, pw, ph, ph / 2); targetG.fill();
  targetG.lineWidth = isPC ? 6 : 3.5;
  targetG.strokeStyle = isPC ? '#1c1613' : 'rgba(250,204,21,0.78)';
  targetG.stroke();
  // Biểu tượng đồng hồ tối giản chuyển động
  const cx = -pw / 2 + 56;
  targetG.save(); targetG.translate(cx, 0);
  targetG.beginPath(); targetG.arc(0, 0, 22, 0, TAU);
  targetG.fillStyle = isPC ? '#facc15' : '#1e293b'; targetG.fill();
  targetG.lineWidth = 4; targetG.strokeStyle = isPC ? '#1c1613' : '#facc15'; targetG.stroke();
  targetG.strokeStyle = isPC ? '#1c1613' : '#fde047'; targetG.lineWidth = 3.5; targetG.lineCap = 'round';
  const ang = u * 4.5;
  targetG.beginPath(); targetG.moveTo(0, 0); targetG.lineTo(Math.cos(ang) * 12, Math.sin(ang) * 12);
  targetG.moveTo(0, 0); targetG.lineTo(0, -11); targetG.stroke();
  targetG.restore();
  targetG.fillStyle = isPC ? '#1c1613' : '#fef3c7';
  targetG.textAlign = 'left'; targetG.textBaseline = 'middle';
  targetG.fillText(label, cx + 38, 2);
  targetG.restore();
}
function veTachDoi(targetG, s, t) {
  const u = t - s.t0, e = mem(u / 0.24);
  const pA = s.P[s.ai], pB = s.P[s.voi];
  if (!pA || !pB) return;
  const isPC = window.TEMPLATE_STYLE === 'paper_cutout_25d' && !!window.PAPER_CUTOUT;
  const drawHalf = (p, isLeft, tintCol, shift) => {
    targetG.save();
    targetG.beginPath();
    if (isLeft) { targetG.moveTo(0, 0); targetG.lineTo(W * 0.54, 0); targetG.lineTo(W * 0.46, H); targetG.lineTo(0, H); }
    else { targetG.moveTo(W * 0.54, 0); targetG.lineTo(W, 0); targetG.lineTo(W, H); targetG.lineTo(W * 0.46, H); }
    targetG.closePath(); targetG.clip();
    // Dùng bối cảnh thật có ánh sắc nhẹ thay vì nền đỏ/xanh thô
    const bg = ANH_BLUR[s.nen] || ANH[s.nen];
    if (bg) {
      const z = (1.06 + (isLeft ? 0 : 0.03)) * Math.max(W / BW, H / BH);
      targetG.drawImage(bg, W / 2 - BW * z / 2 + (isLeft ? -120 : 120), H / 2 - BH * z / 2, BW * z, BH * z);
    }
    targetG.fillStyle = tintCol; targetG.fillRect(0, 0, W, H);
    const cxRaw = isLeft ? W * 0.24 - (1 - e) * 140 + shift : W * 0.76 + (1 - e) * 140 - shift;
    const cx = isLeft ? Math.min(cxRaw, W * 0.24) : Math.max(cxRaw, W * 0.76);
    let sc = (NG ? 1.08 : 1.24) * (p.s || 0.84) / 0.84;
    const hw = rongVai(p.ma, sc, p.e || (isLeft ? 'lanh' : 'soc'), isPC);
    if (hw > W * 0.22) sc *= (W * 0.22) / hw;
    const charO = { x: cx, y: H * 0.74, s: sc, e: p.e || (isLeft ? 'lanh' : 'soc'), lat: isLeft ? 0 : 1, t, m: isLeft && s.k === 'noi' ? kep((ENV[Math.floor(t * 60)] || 0) * 1.05) : 0, tayP: isLeft ? [0.85, .25] : [.55, .9] };
    if (isPC) window.PAPER_CUTOUT.drawChar(targetG, p.ma, charO);
    else nguoi(targetG, p.ma, charO);
    // Thẻ tên gọn góc dưới
    const nameLbl = (s.ai && isLeft ? s.ai : (!isLeft && s.voi ? s.voi : (AI[p.ma]?.ten || ''))).toUpperCase();
    if (nameLbl) {
      targetG.font = CHU(26);
      const nw = Math.min(W * 0.36, targetG.measureText(nameLbl).width + 36);
      const nx = isLeft ? 34 : W - 34 - nw;
      targetG.fillStyle = isPC ? 'rgba(255,253,246,0.92)' : 'rgba(15,23,42,0.82)';
      targetG.beginPath(); targetG.roundRect(nx, H * 0.79, nw, 46, 23); targetG.fill();
      targetG.fillStyle = isPC ? '#1c1613' : '#f8fafc';
      targetG.textAlign = 'center'; targetG.textBaseline = 'middle';
      targetG.fillText(nameLbl, nx + nw / 2, H * 0.79 + 24);
    }
    targetG.restore();
  };
  drawHalf(pA, true, isPC ? 'rgba(255,244,214,0.18)' : 'rgba(15,23,42,0.22)', S_(t * 10) * 1.5);
  drawHalf(pB, false, isPC ? 'rgba(224,242,254,0.18)' : 'rgba(69,26,3,0.22)', S_(t * 10 + 1) * 1.5);
  // Đường cắt chéo giấy trắng điện ảnh thanh lịch (KHÔNG còn nút đỏ VS thô)
  targetG.save();
  targetG.shadowColor = 'rgba(0,0,0,0.38)'; targetG.shadowBlur = 14;
  targetG.strokeStyle = '#fffdf6'; targetG.lineWidth = 10;
  targetG.beginPath(); targetG.moveTo(W * 0.54, -20); targetG.lineTo(W * 0.46, H + 20); targetG.stroke();
  targetG.restore();
}
function veStudioGrade(g, t) {
  const look = window.STUDIO_LOOK || 'studio_paint';
  if (look === 'clean_broadcast') {
    viem(0.12);
    return;
  }
  if (look === 'studio_paint') {
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.07;
    const pat = g.createPattern(getGrainTile(), 'repeat'); if (pat) { g.fillStyle = pat; g.fillRect(0, 0, W, H); }
    g.restore();
    g.save(); g.globalCompositeOperation = 'screen';
    const b = g.createRadialGradient(W * 0.5, H * 0.08, 40, W * 0.5, H * 0.16, H * 0.52);
    b.addColorStop(0, 'rgba(255,232,190,0.09)'); b.addColorStop(1, 'rgba(255,232,190,0)');
    g.fillStyle = b; g.fillRect(0, 0, W, H); g.restore();
    viem(0.22);
  } else if (look === 'warm_cinema') {
    g.save(); g.globalCompositeOperation = 'screen';
    g.fillStyle = 'rgba(255,206,135,0.09)'; g.fillRect(0, 0, W, H); g.restore();
    g.save(); g.globalCompositeOperation = 'multiply';
    g.fillStyle = 'rgba(232,222,208,0.14)'; g.fillRect(0, 0, W, H); g.restore();
    if (window.STUDIO_FX !== false) {
      g.save(); g.globalCompositeOperation = 'overlay'; g.globalAlpha = 0.045;
      const ox = (Math.floor(t * 18) * 37) % 256, oy = (Math.floor(t * 18) * 53) % 256;
      g.translate(-ox, -oy);
      const pat = g.createPattern(getGrainTile(), 'repeat'); if (pat) { g.fillStyle = pat; g.fillRect(0, 0, W + 256, H + 256); }
      g.restore();
    }
    viem(0.30);
  } else if (look === 'noir_thriller') {
    g.save(); g.globalCompositeOperation = 'multiply';
    g.fillStyle = 'rgba(205,220,242,0.22)'; g.fillRect(0, 0, W, H); g.restore();
    g.save(); g.globalCompositeOperation = 'screen';
    const sp = g.createRadialGradient(W * 0.5, H * 0.44, 60, W * 0.5, H * 0.44, W * 0.58);
    sp.addColorStop(0, 'rgba(226,232,240,0.08)'); sp.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = sp; g.fillRect(0, 0, W, H); g.restore();
    viem(0.44);
  }
}
function pickTransKind(ci) {
  const tr = window.STUDIO_TRANS || 'auto';
  if (tr !== 'auto') return tr;
  return ['paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus'][Math.abs(ci || 0) % 5];
}
function drawTransition(outG, prevC, curC, u, kind) {
  const e = u * u * (3 - 2 * u);
  const eo = 1 - Math.pow(1 - u, 3);
  const midGlow = Math.sin(Math.PI * u);
  outG.resetTransform(); outG.globalAlpha = 1;
  if (kind === 'whip_pan') {
    const off = W * eo;
    const smear = 62 * midGlow;
    outG.fillStyle = '#090c14'; outG.fillRect(0, 0, W, H);
    // 5-step directional alpha motion-blur smear trail
    for (let i = 4; i >= 0; i--) {
      const f = i / 4;
      outG.save();
      outG.globalAlpha = i === 0 ? 1 : (0.18 * (1 - f) * midGlow);
      const sx = 1 + 0.045 * midGlow;
      outG.drawImage(prevC, -off - f * smear, 0, W * sx, H);
      outG.drawImage(curC, W - off + f * smear, 0, W * sx, H);
      outG.restore();
    }
    const gStreaks = outG.createLinearGradient(0, 0, W, 0);
    gStreaks.addColorStop(0, 'rgba(255,255,255,0)');
    gStreaks.addColorStop(0.5, `rgba(255,250,235,${(0.18 * midGlow).toFixed(3)})`);
    gStreaks.addColorStop(1, 'rgba(255,255,255,0)');
    outG.fillStyle = gStreaks; outG.fillRect(0, 0, W, H);
  } else if (kind === 'shutter_wipe') {
    outG.drawImage(prevC, 0, 0, W, H);
    const slant = 180, x = -slant + eo * (W + slant * 2);
    const sc = 1 + (1 - eo) * 0.024;
    outG.save();
    outG.beginPath();
    outG.moveTo(-20, -20); outG.lineTo(x + slant, -20); outG.lineTo(x - slant, H + 20); outG.lineTo(-20, H + 20);
    outG.closePath(); outG.clip();
    outG.drawImage(curC, W * (1 - sc) / 2, H * (1 - sc) / 2, W * sc, H * sc);
    outG.restore();
    // Feathered glowing cinema edge gleam (zero harsh yellow bar)
    const nx = x + slant, ny = 0, mx = x - slant, my = H;
    const dx = mx - nx, dy = my - ny, len = Math.hypot(dx, dy) || 1;
    const px = -dy / len, py = dx / len;
    const cxE = x, cyE = H / 2;
    outG.save();
    const gleam = outG.createLinearGradient(cxE - px * 64, cyE - py * 64, cxE + px * 64, cyE + py * 64);
    gleam.addColorStop(0, 'rgba(186,230,253,0)');
    gleam.addColorStop(0.45, `rgba(224,242,254,${(0.42 * midGlow).toFixed(3)})`);
    gleam.addColorStop(0.5, `rgba(255,255,255,${(0.75 * midGlow).toFixed(3)})`);
    gleam.addColorStop(0.55, `rgba(253,230,138,${(0.32 * midGlow).toFixed(3)})`);
    gleam.addColorStop(1, 'rgba(255,255,255,0)');
    outG.fillStyle = gleam;
    outG.beginPath();
    outG.moveTo(nx - px * 64, ny - py * 64); outG.lineTo(nx + px * 64, ny + py * 64);
    outG.lineTo(mx + px * 64, my + py * 64); outG.lineTo(mx - px * 64, my - py * 64);
    outG.closePath(); outG.fill();
    outG.restore();
  } else if (kind === 'paper_flip') {
    const sc = 1 + (1 - eo) * 0.02;
    outG.drawImage(curC, W * (1 - sc) / 2, H * (1 - sc) / 2, W * sc, H * sc);
    const cutX = W * (1 - eo);
    if (cutX > 2) {
      // Soft drop shadow cast by turning page onto incoming scene
      const cast = outG.createLinearGradient(cutX, 0, cutX + 95, 0);
      cast.addColorStop(0, 'rgba(12,10,20,0.44)');
      cast.addColorStop(0.5, 'rgba(12,10,20,0.16)');
      cast.addColorStop(1, 'rgba(12,10,20,0)');
      outG.fillStyle = cast; outG.fillRect(cutX, 0, 95, H);
      outG.save(); outG.beginPath(); outG.rect(0, 0, cutX, H); outG.clip();
      outG.drawImage(prevC, 0, 0, W, H);
      // Warm specular crease highlight along fold edge
      const fold = outG.createLinearGradient(cutX - 72, 0, cutX, 0);
      fold.addColorStop(0, 'rgba(255,250,235,0)');
      fold.addColorStop(0.7, `rgba(15,12,24,${(0.22 * midGlow).toFixed(3)})`);
      fold.addColorStop(0.92, `rgba(255,252,240,${(0.58 * midGlow).toFixed(3)})`);
      fold.addColorStop(1, 'rgba(255,255,255,0.22)');
      outG.fillStyle = fold; outG.fillRect(cutX - 72, 0, 72, H);
      outG.restore();
    }
  } else if (kind === 'iris_focus') {
    const sc = 1 + (1 - eo) * 0.025;
    outG.drawImage(prevC, 0, 0, W, H);
    const maxR = Math.hypot(W, H) * 0.65;
    const r = Math.max(8, maxR * eo);
    const feather = Math.max(40, r * 0.36);
    outG.save();
    outG.beginPath(); outG.arc(W / 2, H * 0.46, r, 0, TAU); outG.clip();
    outG.drawImage(curC, W * (1 - sc) / 2, H * (1 - sc) / 2, W * sc, H * sc);
    outG.restore();
    const ring = outG.createRadialGradient(W / 2, H * 0.46, Math.max(1, r - feather), W / 2, H * 0.46, r + feather * 0.35);
    ring.addColorStop(0, 'rgba(255,250,238,0)');
    ring.addColorStop(0.72, `rgba(255,244,214,${(0.32 * midGlow).toFixed(3)})`);
    ring.addColorStop(1, 'rgba(12,16,28,0)');
    outG.fillStyle = ring; outG.fillRect(0, 0, W, H);
  } else {
    // cinema_fade: smooth scale crossfade with gentle 0.18 exposure dip
    const scOut = 1 + e * 0.025;
    const scIn = 1.03 - e * 0.03;
    outG.drawImage(prevC, W * (1 - scOut) / 2, H * (1 - scOut) / 2, W * scOut, H * scOut);
    outG.save(); outG.globalAlpha = e;
    outG.drawImage(curC, W * (1 - scIn) / 2, H * (1 - scIn) / 2, W * scIn, H * scIn);
    outG.restore();
    outG.fillStyle = `rgba(10,12,20,${(midGlow * 0.18).toFixed(3)})`;
    outG.fillRect(0, 0, W, H);
  }
}
function veSceneCore(targetG, s, t) {
  const u = t - s.t0;
  targetG.resetTransform(); targetG.globalAlpha = 1;
  if (s.k === 'xoay') { xoay(s, t); return null; }
  if (s.k === 'thoigian') { veThoiGian(targetG, s, u); return null; }
  if (s.k === 'tach_doi' || s.kieu === 'tach_doi') { veTachDoi(targetG, s, t); return null; }
  if (s.k === 'hinh') {
    targetG.save(); const z = 1.25 * Math.max(W / BW, H / BH); targetG.filter = 'blur(7px) brightness(.62)';
    targetG.drawImage(ANH[s.nen], W / 2 - BW * z / 2, H / 2 - BH * z / 2, BW * z, BH * z); targetG.filter = 'none';
    targetG.translate(W / 2, H * .43);
    for (let i = 0; i < 14; i++) { targetG.rotate(TAU / 14); targetG.fillStyle = 'rgba(255,225,130,.13)'; targetG.beginPath(); targetG.moveTo(0, 0); targetG.lineTo(-90, -1400); targetG.lineTo(90, -1400); targetG.fill(); }
    const k = nay(u / .32) * (H / 1240) * (NG ? 1.25 : 1.35) * (1 + .03 * u); targetG.rotate(S_(t * 2.1) * .03); targetG.scale(k, k); DO[s.hinh](targetG, s.chu, u); targetG.restore();
    return null;
  }
  const res = giaiChongDe(s, t);
  const q = quay(s, t, res), T = g => {
    g.setTransform(1, 0, 0, 1, W / 2, H / 2);
    if (q.rot) g.rotate(q.rot);
    const rs = q.rot ? 1.07 : 1;
    g.scale(q.z * rs, q.z * rs);
    g.translate(-q.cx, -q.cy);
  }; T(targetG);
  if (s.tia) {
    targetG.resetTransform(); targetG.fillStyle = '#b3162a'; targetG.fillRect(0, 0, W, H); targetG.save(); targetG.translate(W / 2, H * .5); targetG.rotate(t * .2);
    for (let i = 0; i < 16; i++) { targetG.rotate(TAU / 16); targetG.fillStyle = '#ffb52e'; targetG.beginPath(); targetG.moveTo(0, 0); targetG.lineTo(-170, -1800); targetG.lineTo(170, -1800); targetG.fill(); }
    targetG.restore(); T(targetG);
  } else {
    const useDof = window.STUDIO_FX !== false && ANH_BLUR[s.nen] && !(window.TEMPLATE_STYLE === 'paper_cutout_25d' && s.k === 'ke') && ['can', 'trung'].includes(s.kieu);
    if (useDof) {
      targetG.save();
      targetG.filter = s.kieu === 'can' ? 'blur(2px) brightness(0.95)' : 'blur(1px) brightness(0.97)';
      targetG.drawImage(ANH_BLUR[s.nen], 0, 0, BW, BH);
      targetG.filter = 'none';
      targetG.restore();
    } else {
      targetG.drawImage(ANH[s.nen], 0, 0, BW, BH);
    }
  }
  const A = Object.keys(s.P).sort((a, b) => s.P[a].y - s.P[b].y || (a === s.ai) - (b === s.ai)), toi = TOI[s.nen];
  if (toi) {
    if (LOP.width !== W || LOP.height !== H) { LOP.width = W; LOP.height = H; }
    const g = LOP.getContext('2d'); g.globalCompositeOperation = 'source-over'; g.resetTransform(); g.clearRect(0, 0, W, H); T(g);
    A.forEach(a => ngvai(g, s, a, t, res)); g.resetTransform(); g.globalCompositeOperation = 'source-atop'; g.fillStyle = `rgba(16,20,48,${toi})`; g.fillRect(0, 0, W, H);
    targetG.resetTransform(); targetG.drawImage(LOP, 0, 0);
  } else A.forEach(a => ngvai(targetG, s, a, t, res));
  targetG.resetTransform();
  veStageFX(targetG, s, u, t, q);
  if (s.k === 'ke') viem(.54);
  if (s.k === 'mat' || (s.k === 'tat' && u > .42 && u < .95) || (s.k === 'noi' && s.kieu !== 'toan' && ['soc', 'gian'].includes(s.P[s.ai].e) && u < .45)) vach(t, .46);
  return q;
}
function ve(t, ng) {
  NG = ng; VU = KB.kieu === 'ke' && !ng ? 1 : 0; W = ng ? 1920 : 1080; H = ng ? 1080 : VU ? 1240 : 1920; try { ve_(t, ng); } finally { if (VU) { const h = 1240; H = 1920; dai(h); } }
}
const DAI_T = 290;
function dai(h) { // hai dải tên phim trên và dưới
  G.resetTransform(); G.globalAlpha = 1; G.drawImage(C, 0, 0, W, h, 0, DAI_T, W, h); const K = KB.khung || [KB.ten, ''], ve1 = (y0, y1, s, f, yc) => { const q = G.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, '#2a1018'); q.addColorStop(1, '#5e0f1c'); G.fillStyle = y0 ? '#17130f' : q; if (y0) { const q2 = G.createLinearGradient(0, y0, 0, y1); q2.addColorStop(0, '#5e0f1c'); q2.addColorStop(1, '#17130f'); G.fillStyle = q2; } G.fillRect(0, y0, W, y1 - y0); if (!s) return; const tu = s.toUpperCase().split(' '); let D = [tu.join(' ')], z = 88; G.font = CHU(z); if (G.measureText(D[0]).width > W * 1.12 && tu.length > 3) { let b = 1e9; for (let i = 1; i < tu.length; i++) { const a = [tu.slice(0, i).join(' '), tu.slice(i).join(' ')], w = Math.max(...a.map(x => G.measureText(x).width)); if (w < b) { b = w; D = a; } } } const w = Math.max(...D.map(x => G.measureText(x).width)); z = Math.min(z, z * W * .93 / w); D.forEach((x, i) => vien(G, x, W / 2, yc + (i - (D.length - 1) / 2) * z * 1.16, z, f, 16)); };
  ve1(0, DAI_T, K[0], '#ffd93b', DAI_T - 104); ve1(DAI_T + h, 1920, K[1], '#fff', DAI_T + h + 118); G.fillStyle = '#ffd93b'; G.fillRect(0, DAI_T - 6, W, 6); G.fillRect(0, DAI_T + h, W, 6);
}
function ve_(t, ng) {
  t = Math.max(0, Math.min(t, TL.T - .001));
  const sIdx = TL.cu.findIndex(s => t >= s.t0 && t < s.t1);
  const idx = sIdx >= 0 ? sIdx : TL.cu.length - 1;
  const s = TL.cu[idx], u = t - s.t0;
  const transDur = 0.36;
  if (s.moi && idx > 0 && u < transDur && s.k !== 'xoay' && TL.cu[idx - 1].k !== 'xoay') {
    if (_CUR_C.width !== W || _CUR_C.height !== H) { _CUR_C.width = W; _CUR_C.height = H; }
    if (_PREV_C.width !== W || _PREV_C.height !== H) { _PREV_C.width = W; _PREV_C.height = H; }
    const prevS = TL.cu[idx - 1];
    veSceneCore(_PREV_C.getContext('2d'), prevS, Math.max(prevS.t0, prevS.t1 - 0.01));
    veSceneCore(_CUR_C.getContext('2d'), s, t);
    drawTransition(G, _PREV_C, _CUR_C, kep(u / transDur), s.trans || pickTransKind(s.ci || idx));
  } else {
    veSceneCore(G, s, t);
  }
  G.resetTransform();
  if (window.TEMPLATE_STYLE !== 'paper_cutout_25d' && s.k !== 'xoay' && s.k !== 'hinh' && s.k !== 'thoigian' && s.k !== 'tach_doi' && s.kieu !== 'tach_doi') veStudioGrade(G, t);
  if (s.chu && s.k !== 'hinh') dau(s.chu, W / 2, NG ? 150 : 430, u - .25, '#d3222f', NG ? 84 : 100);
  if (s.k === 'ket') {
    const c = kep((u - .2) / .4);
    const kg = G.createLinearGradient(0, 0, 0, H);
    kg.addColorStop(0, `rgba(10,12,24,${c * .78})`); kg.addColorStop(1, `rgba(18,12,28,${c * .90})`);
    G.fillStyle = kg; G.fillRect(0, 0, W, H);
    const lw = Math.min(W * .6, 560) * mem((u - .25) / .45);
    G.save(); G.globalAlpha = c;
    G.fillStyle = '#fbbf24'; G.beginPath(); G.roundRect(W / 2 - lw / 2, H * .41 - 4, lw, 6, 3); G.fill();
    s.s.forEach((x, i) => {
      const eu = mem((u - .28 - i * .12) / .4);
      let z = i ? (NG ? 50 : 48) : (NG ? 88 : 80); G.font = CHU(z);
      const w = G.measureText(x).width; if (w > W * .88) z *= W * .88 / w;
      G.save(); G.globalAlpha = c * eu;
      vien(G, x, W / 2, H * .46 + i * (NG ? 106 : 114) + (1 - eu) * 28, z, i ? '#f8fafc' : '#ffd93b', z * .18);
      G.restore();
    });
    G.restore();
  }
  if (window.SHOW_BRAND !== false && KB.ten.trim() && !VU) {
    G.save();
    const rawT = KB.ten.trim().replace(/\s+/g, ' ');
    const maxW = W - 64;
    let z = NG ? 28 : 34;
    G.font = CHU(z);
    while (G.measureText(rawT).width + 78 > maxW && z > 22) { z -= 2; G.font = CHU(z); }
    let lines = [rawT];
    if (G.measureText(rawT).width + 78 > maxW) {
      const ws = rawT.split(' ');
      let best = [rawT], bestDiff = 1e9;
      for (let i = 1; i < ws.length; i++) {
        const a = ws.slice(0, i).join(' '), b = ws.slice(i).join(' ');
        const wa = G.measureText(a).width, wb = G.measureText(b).width;
        const sc = Math.max(0, Math.max(wa, wb) + 78 - maxW) * 100 + Math.abs(wa - wb);
        if (sc < bestDiff) { bestDiff = sc; best = [a, b]; }
      }
      lines = best;
      while (Math.max(...lines.map(l => G.measureText(l).width)) + 78 > maxW && z > 18) { z -= 2; G.font = CHU(z); }
    }
    const maxTw = Math.max(...lines.map(l => G.measureText(l).width));
    const w = Math.min(maxW, maxTw + 74);
    const lh = z * 1.24;
    const h = lines.length > 1 ? lh * lines.length + z * 0.62 : z * 1.84;
    const x = NG ? 42 + w / 2 : W / 2;
    const y = NG ? (lines.length > 1 ? 66 : 58) : (lines.length > 1 ? 188 : 196);
    G.fillStyle = 'rgba(10,14,26,0.80)'; G.beginPath(); G.roundRect(x - w / 2, y - h / 2, w, h, Math.min(h / 2, 34)); G.fill();
    G.lineWidth = 2; G.strokeStyle = 'rgba(250,204,21,0.45)'; G.stroke();
    G.fillStyle = '#facc15'; G.beginPath(); G.arc(x - w / 2 + 26, y, 7, 0, TAU); G.fill();
    G.fillStyle = '#fef3c7'; G.textAlign = 'left'; G.textBaseline = 'middle';
    lines.forEach((ln, li) => G.fillText(ln, x - w / 2 + 46, y + (li - (lines.length - 1) / 2) * lh + 1));
    G.restore();
  }
  // Minimalist Scene Location Lower-Third Pill (first 2.4s of every new CẢNH)
  if (s.isNewScene && s.locLabel && u < 2.4 && s.k !== 'ket' && s.k !== 'xoay') {
    const pIn = mem(u / 0.28);
    const pOut = u > 1.98 ? kep((2.4 - u) / 0.42) : 1;
    const al = kep(pIn * pOut);
    if (al > 0.02) {
      G.save();
      G.globalAlpha = al;
      const fs = NG ? 22 : 24;
      G.font = CHU(fs);
      const maxLw = Math.min(W - 96, 560);
      let lbl = s.locLabel;
      while (G.measureText(lbl).width + 44 > maxLw && lbl.length > 8) lbl = lbl.slice(0, -2) + '…';
      const pw = Math.min(maxLw, G.measureText(lbl).width + 48);
      const ph = fs * 1.9;
      const lx = (NG ? 42 : 46) - (1 - pIn) * 34;
      const ly = NG ? (window.SHOW_BRAND !== false && !VU ? 128 : 44) : (VU ? 48 : 268);
      G.fillStyle = 'rgba(10,14,26,0.78)';
      G.beginPath(); G.roundRect(lx, ly, pw, ph, 12); G.fill();
      G.lineWidth = 1.5; G.strokeStyle = 'rgba(255,255,255,0.16)'; G.stroke();
      G.fillStyle = '#38bdf8';
      G.beginPath(); G.roundRect(lx + 10, ly + 9, 5, ph - 18, 3); G.fill();
      G.fillStyle = '#f8fafc'; G.textAlign = 'left'; G.textBaseline = 'middle';
      G.fillText(lbl, lx + 26, ly + ph / 2 + 1);
      G.restore();
    }
  }
  if (s.k !== 'xoay' || KB.kieu === 'ke') phude(t);
  // Sleek 4px cinema progress bar along bottom edge
  if (TL && TL.T > 0) {
    const prog = kep(t / TL.T);
    G.save();
    G.fillStyle = 'rgba(255,255,255,0.18)'; G.fillRect(0, H - 4, W, 4);
    const pg = G.createLinearGradient(0, 0, W, 0);
    pg.addColorStop(0, '#38bdf8'); pg.addColorStop(0.55, '#facc15'); pg.addColorStop(1, '#f97316');
    G.fillStyle = pg; G.fillRect(0, H - 4, W * prog, 4);
    G.restore();
  }
}
let DUONG = n => n.startsWith('cu/') ? `../ke_chuyen/nen/${n.slice(3)}.jpg` : `nen/${n}.jpg`;
function bia(ng) { const s = TL.cu.find(s => s.k === 'tat') || TL.cu.find(s => s.k === 'mat') || TL.cu.find(s => s.k === 'noi' && s.P[s.ai].e === 'soc' && s.t0 > 3) || TL.cu.find(s => s.P) || TL.cu[0], pd = TL.phude, ten = KB.ten; TL.phude = []; KB.ten = ' '; ve(s.t0 + Math.min(.62, (s.t1 - s.t0) * .5), ng); TL.phude = pd; KB.ten = ten; if (KB.kieu === 'ke' && !ng) return; const q = G.createLinearGradient(0, H * .55, 0, H); q.addColorStop(0, 'rgba(10,8,20,0)'); q.addColorStop(1, 'rgba(10,8,20,.9)'); G.fillStyle = q; G.fillRect(0, 0, W, H); let co_ = ng ? 124 : 116; const tu = ten.trim().toUpperCase().split(/\s+/); let D = []; for (; co_ >= 58; co_ -= 6) { G.font = CHU(co_); D = []; for (const w of tu) { const d = D[D.length - 1]; if (d && G.measureText([...d, w].join(' ')).width < W * .88) d.push(w); else D.push([w]); } if (D.length <= 3 && Math.max(...D.map(d => G.measureText(d.join(' ')).width)) <= W * .90) break; } D.forEach((d, i) => vien(G, d.join(' '), W / 2, H * (ng ? .9 : .84) - (D.length - 1 - i) * co_ * 1.15, co_, i % 2 ? '#fff' : '#ffd93b', Math.max(14, co_ * .24))); }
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

  if (n === 'proc/van_phong_dem') {
    // Văn phòng tăng ca đêm: cửa sổ thành phố lung linh, đèn bàn vàng ấm, bảng trắng & ghế công thái học
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#132038'], [1, '#1e3050']); g.fillRect(0, 0, BW, 1020);
    citySky(300, 110, 1820, 650, 1);
    g.strokeStyle = '#0f172a'; g.lineWidth = 12; [905, 1515].forEach(x => { g.beginPath(); g.moveTo(x, 110); g.lineTo(x, 760); g.stroke(); });
    box(0, 0, 300, 1020, '#1a2740', 5); box(2120, 0, 300, 1020, '#1a2740', 5);
    box(55, 250, 195, 360, '#f8fafc', 6, 8); g.strokeStyle = '#38bdf8'; g.lineWidth = 4; g.beginPath(); g.moveTo(80, 320); g.lineTo(220, 320); g.moveTo(80, 390); g.lineTo(185, 390); g.moveTo(80, 460); g.lineTo(210, 460); g.stroke();
    box(2170, 260, 195, 680, '#2a364e', 6, 8); for (let r = 0; r < 4; r++) { box(2190, 310 + r * 140, 155, 90, r % 2 ? '#334155' : '#475569', 3, 6); }
    // Bàn làm việc đêm + đèn bàn tỏa quầng vàng ấm ở hai cánh
    [70, 1890].forEach(dx => {
      box(dx, 780, 460, 235, '#2b3952', 6, 8); box(dx - 16, 755, 492, 34, '#3e4f6e', 6, 8);
      box(dx + 145, 610, 175, 118, '#0f172a', 5, 6); g.fillStyle = '#38bdf8'; g.fillRect(dx + 157, 622, 151, 94);
      g.fillStyle = 'rgba(254,240,138,.18)'; g.beginPath(); g.arc(dx + 85, 680, 160, 0, Math.PI * 2); g.fill();
      g.strokeStyle = '#fbbf24'; g.lineWidth = 6; g.beginPath(); g.moveTo(dx + 60, 755); g.lineTo(dx + 60, 650); g.lineTo(dx + 100, 650); g.stroke();
      box(dx + 76, 636, 48, 22, '#f59e0b', 4, 6);
    });
    denTreo(820, 120, 180, '#fde68a'); denTreo(1600, 120, 180, '#fde68a');
    cay(520, 995, .95); cay(1900, 995, .95);
    san(1015, '#28344b', '#141c2c', 175, 'rgba(125,211,252,.10)');
    return cv;
  }

  if (n === 'proc/van_phong_open_space') {
    // Văn phòng mở Startup năng động: tường gạch sáng, bảng Kanban dán note màu, bàn dài màn hình kép 2 cánh
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f8fafc'], [1, '#e2e8f0']); g.fillRect(0, 0, BW, 1020);
    // Dải gạch trắng xám bên trái
    g.strokeStyle = '#cbd5e1'; g.lineWidth = 2;
    for (let y = 100; y < 820; y += 52) for (let x = (y % 104 ? 0 : -45); x < 640; x += 90) g.strokeRect(x, y, 90, 52);
    // Cửa kính lớn bên phải nhìn thành phố sáng
    citySky(1720, 130, 580, 640, 0);
    // Bảng trắng Kanban dán sticky note màu ở giữa
    box(760, 165, 900, 440, '#ffffff', 10, 14);
    const kCols = ['#f87171', '#fbbf24', '#34d399', '#60a5fa'];
    for (let c = 0; c < 3; c++) {
      g.strokeStyle = '#cbd5e1'; g.lineWidth = 4; if (c) { g.beginPath(); g.moveTo(760 + c * 300, 195); g.lineTo(760 + c * 300, 580); g.stroke(); }
      for (let r = 0; r < 3; r++) box(795 + c * 300 + (r % 2) * 115, 225 + r * 112, 102, 76, kCols[(c + r) % 4], 3, 6);
    }
    // Dãy bàn làm việc mở hai cánh
    [[70, '#38bdf8'], [1870, '#4ade80']].forEach(([dx, sc]) => {
      box(dx, 780, 480, 220, '#e2e8f0', 6, 8); box(dx - 12, 756, 504, 34, '#cbd5e1', 6, 8);
      box(dx + 60, 610, 168, 114, '#1e293b', 5, 6); g.fillStyle = sc; g.fillRect(dx + 72, 622, 144, 90);
      box(dx + 255, 610, 168, 114, '#1e293b', 5, 6); g.fillStyle = '#fef08a'; g.fillRect(dx + 267, 622, 144, 90);
    });
    // Đèn công nghiệp trần & cây xanh
    [680, 1210, 1740].forEach(lx => denTreo(lx, 95, 160, '#fef9c3'));
    cay(580, 995, 1.0); cay(1840, 995, 1.0);
    san(1015, '#cbd5e1', '#94a3b8', 175, 'rgba(30,41,59,.10)');
    g.beginPath(); g.roundRect(700, 1050, 1020, 220, 32); g.fillStyle = 'rgba(59,130,246,.16)'; g.fill();
    return cv;
  }

  if (n === 'proc/van_phong_hanh_lang') {
    // Hành lang công ty & cửa thang máy inox bóng, vách kính mờ chia phòng ban
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#e2e8f0'], [1, '#cbd5e1']); g.fillRect(0, 0, BW, 1020);
    // Trần thả ánh sáng LED dài
    for (let x = 220; x < 2200; x += 480) box(x, 42, 320, 24, '#fef9c3', 3, 12);
    // Vách kính phòng ban hai cánh
    [90, 1850].forEach(wx => {
      box(wx, 180, 480, 810, '#bae6fd', 7, 6);
      g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(wx + 24, 420, 432, 220);
      g.strokeStyle = '#334155'; g.lineWidth = 8; g.beginPath(); g.moveTo(wx + 240, 180); g.lineTo(wx + 240, 990); g.stroke();
    });
    // Cặp cửa thang máy kim loại xước ở giữa nền sau
    [820, 1240].forEach(ex => {
      box(ex, 260, 360, 755, '#64748b', 8, 8);
      box(ex + 22, 282, 152, 730, lin(ex, 282, ex + 152, 990, [0, '#cbd5e1'], [.5, '#e2e8f0'], [1, '#94a3b8']), 5);
      box(ex + 186, 282, 152, 730, lin(ex + 186, 282, ex + 338, 990, [0, '#cbd5e1'], [.5, '#e2e8f0'], [1, '#94a3b8']), 5);
      box(ex + 120, 190, 120, 48, '#0f172a', 4, 8); g.fillStyle = '#38bdf8'; g.beginPath(); g.arc(ex + 158, 214, 10, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#f59e0b'; g.fillRect(ex + 182, 204, 34, 20);
    });
    // Bảng nút bấm giữa 2 thang máy
    box(1192, 560, 36, 110, '#1e293b', 4, 6); g.fillStyle = '#4ade80'; g.beginPath(); g.arc(1210, 594, 8, 0, Math.PI * 2); g.fill();
    cay(660, 995, 1.0); cay(1760, 995, 1.0);
    san(1015, '#e5e7eb', '#9ca3af', 180, 'rgba(30,41,59,.12)');
    return cv;
  }

  if (n === 'proc/van_phong_le_tan') {
    // Sảnh lễ tân công ty hạng A: vách gỗ nan dọc sang trọng, quầy đá cẩm thạch cong, đèn chùm hiện đại
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f8f5f0'], [1, '#e7dfd3']); g.fillRect(0, 0, BW, 1020);
    // Vách lam gỗ dọc phía sau
    box(520, 90, 1380, 740, '#5b3a24', 7, 10);
    for (let x = 555; x < 1880; x += 56) box(x, 102, 28, 716, '#8b5e3c', 2);
    // Huy hiệu/biểu tượng vòng tròn vàng đồng trừu tượng (không chữ)
    g.save(); g.translate(1210, 360); g.beginPath(); g.arc(0, 0, 102, 0, Math.PI * 2); g.fillStyle = '#1e293b'; g.fill(); g.lineWidth = 10; g.strokeStyle = '#d4a373'; g.stroke();
    g.fillStyle = '#fbbf24'; g.beginPath(); g.moveTo(0, -56); g.lineTo(48, 36); g.lineTo(-48, 36); g.closePath(); g.fill(); g.restore();
    // Cửa kính sảnh hai bên
    citySky(70, 120, 380, 760, 0); citySky(1970, 120, 380, 760, 0);
    // Quầy lễ tân đá cẩm thạch ở phía sau giữa (thấp gọn)
    box(760, 710, 900, 305, '#e2e8f0', 7, 16); box(736, 686, 948, 38, '#f8fafc', 6, 12);
    g.fillStyle = '#d4a373'; g.fillRect(800, 756, 820, 16);
    // Đèn chùm vòng vàng tối giản & chậu cây lớn
    g.strokeStyle = '#d97706'; g.lineWidth = 8; g.beginPath(); g.ellipse(1210, 120, 290, 36, 0, 0, Math.PI * 2); g.stroke();
    cay(560, 995, 1.05); cay(1860, 995, 1.05);
    san(1015, '#ede8e0', '#c8beaf', 185, 'rgba(92,59,38,.12)');
    return cv;
  }

  if (n === 'proc/van_phong_pantry') {
    // Pantry văn phòng ấm cúng: tủ bếp xanh mint & gỗ sáng, máy pha cà phê, kệ cốc, cửa sổ nắng
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#fffbeb'], [1, '#fef3c7']); g.fillRect(0, 0, BW, 1020);
    // Tường gạch thẻ trắng giữa
    g.strokeStyle = '#e5e7eb'; g.lineWidth = 2;
    for (let y = 420; y < 740; y += 44) for (let x = 760 + (y % 88 ? 0 : -36); x < 1660; x += 72) g.strokeRect(x, y, 72, 44);
    // Cửa sổ nắng sáng bên trái
    g.save(); g.beginPath(); g.rect(120, 140, 520, 560); g.clip();
    g.fillStyle = lin(0, 140, 0, 700, [0, '#7dd3fc'], [1, '#fef9c3']); g.fillRect(120, 140, 520, 560);
    g.fillStyle = '#4ade80'; g.beginPath(); g.arc(240, 650, 190, 0, Math.PI * 2); g.arc(500, 680, 170, 0, Math.PI * 2); g.fill();
    g.restore(); box(120, 140, 520, 560, null, 10);
    // Hệ tủ bếp xanh sage & gỗ bên phải và sau
    box(760, 170, 880, 210, '#6b9080', 6, 10);
    box(760, 700, 880, 310, '#6b9080', 6, 8); box(740, 672, 920, 36, '#f8fafc', 6, 8);
    // Máy pha cà phê & ly sứ trên kệ
    box(920, 525, 160, 150, '#334155', 5, 10); box(955, 550, 90, 42, '#0ea5e9', 3, 4);
    [1220, 1320, 1420, 1520].forEach((cx, i) => box(cx, 622, 46, 52, ['#f43f5e', '#f59e0b', '#38bdf8', '#f8fafc'][i], 4, 8));
    // Tủ lạnh pastel xanh bên phải
    box(1780, 240, 420, 770, '#a4c3b2', 7, 26); g.strokeStyle = '#6b9080'; g.lineWidth = 6; g.beginPath(); g.moveTo(1780, 520); g.lineTo(2200, 520); g.stroke();
    box(1820, 360, 22, 110, '#e2e8f0', 4, 8); box(1820, 580, 22, 140, '#e2e8f0', 4, 8);
    [900, 1210, 1520].forEach(lx => denTreo(lx, 125, 170, '#fef08a'));
    cay(620, 995, .95);
    san(1015, '#e6ccb2', '#c8a27c', 165, 'rgba(92,59,38,.12)');
    return cv;
  }

  if (n === 'proc/van_phong_ban_cong') {
    // Ban công văn phòng tầng cao buổi chiều: trời cam vàng, tòa nhà kính phía xa, lan can kính & cây xanh
    g.fillStyle = lin(0, 0, 0, 860, [0, '#2563eb'], [.52, '#f97316'], [1, '#fde68a']); g.fillRect(0, 0, BW, 860);
    // Mặt trời chiều thấp
    g.fillStyle = '#fef08a'; g.beginPath(); g.arc(1210, 560, 120, 0, Math.PI * 2); g.fill();
    // Dãy cao ốc hoàng hôn
    for (let bx = 0; bx < BW; bx += 130) {
      const bh = 160 + Math.abs(Math.sin(bx * .013)) * 320;
      g.fillStyle = bx % 260 ? '#334155' : '#475569'; g.fillRect(bx, 860 - bh, 112, bh);
      for (let wy = 860 - bh + 22; wy < 820; wy += 36) for (let wx = bx + 14; wx < bx + 98; wx += 26) {
        if ((wx + wy) % 3 !== 0) { g.fillStyle = 'rgba(253,224,71,.7)'; g.fillRect(wx, wy, 14, 18); }
      }
    }
    // Lan can kính trong suốt
    g.fillStyle = 'rgba(224,242,254,.24)'; g.fillRect(0, 740, BW, 275);
    g.fillStyle = '#1e293b'; g.fillRect(0, 728, BW, 22);
    for (let x = 240; x < BW; x += 480) box(x, 740, 22, 275, '#334155', 4);
    // Bàn cocktail & ghế hai cánh + bồn cây
    [180, 1980].forEach(bx => {
      box(bx, 830, 260, 24, '#e2e8f0', 5, 6); box(bx + 116, 854, 28, 160, '#334155', 4);
      box(bx + 60, 995, 140, 22, '#1e293b', 4);
    });
    cay(480, 1005, 1.05); cay(1920, 1005, 1.05);
    san(1015, '#c4a484', '#9c7c5c', 170, 'rgba(69,26,3,.14)');
    return cv;
  }

  if (n === 'proc/phong_giam_doc_goc_nghieng') {
    // Phòng giám đốc góc nghiêng ấm sang: ốp tường gỗ óc chó, tranh trừu tượng vàng, kệ sách & bàn kính
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#3b2b20'], [1, '#241912']); g.fillRect(0, 0, BW, 1020);
    // Cửa kính lớn chếch bên trái nhìn thành phố xanh
    citySky(100, 100, 920, 740, 0);
    g.strokeStyle = '#1c1917'; g.lineWidth = 12; g.beginPath(); g.moveTo(560, 100); g.lineTo(560, 840); g.stroke();
    // Vách gỗ sọc bên phải + tranh trừu tượng lớn
    for (let x = 1120; x < BW; x += 68) box(x, 0, 42, 1020, '#4a3525', 2);
    box(1340, 170, 560, 390, '#fafaf9', 10, 8);
    g.fillStyle = '#0f172a'; g.beginPath(); g.arc(1540, 365, 110, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#d97706'; g.beginPath(); g.moveTo(1560, 210); g.lineTo(1820, 490); g.lineTo(1520, 490); g.closePath(); g.fill();
    // Kệ cúp & sách bên phải ngoài cùng
    box(1990, 210, 360, 780, '#291c14', 6, 8);
    [350, 530, 710].forEach(sy => { box(2005, sy, 330, 18, '#b48a3e', 3); box(2050, sy - 64, 42, 64, '#fbbf24', 3, 4); box(2130, sy - 86, 46, 86, '#3b82f6', 3, 4); box(2200, sy - 72, 46, 72, '#e2e8f0', 3, 4); });
    // Ghế sofa da nâu góc trái
    box(110, 780, 460, 230, '#78350f', 6, 26); box(95, 890, 490, 120, '#5c280b', 6, 18);
    cay(660, 995, 1.0); cay(1910, 995, .95);
    san(1015, '#6b4c35', '#3e2b1d', 175, 'rgba(251,191,36,.10)');
    g.beginPath(); g.ellipse(1210, 1145, 540, 82, 0, 0, Math.PI * 2); g.fillStyle = 'rgba(245,235,220,.24)'; g.fill();
    return cv;
  }

  if (n === 'proc/phong_hop_kinh') {
    // Phòng họp vách kính sáng kiểu startup: kính trong suốt nhìn ra văn phòng, màn hình biểu đồ tròn, bảng kính
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#e0f2fe'], [1, '#f1f5f9']); g.fillRect(0, 0, BW, 1020);
    // Dãy kính trong suốt mờ phía sau thấy dáng văn phòng
    box(120, 120, 2180, 760, 'rgba(186,230,253,.45)', 10, 8);
    for (let x = 560; x < 2100; x += 440) { g.strokeStyle = '#334155'; g.lineWidth = 10; g.beginPath(); g.moveTo(x, 120); g.lineTo(x, 880); g.stroke(); }
    // Màn hình TV trình chiếu biểu đồ ở giữa
    box(820, 210, 780, 430, '#0f172a', 10, 14); box(846, 236, 728, 378, '#f8fafc', 4, 6);
    g.fillStyle = '#3b82f6'; g.beginPath(); g.moveTo(1060, 425); g.arc(1060, 425, 110, 0, 4.1); g.closePath(); g.fill();
    g.fillStyle = '#10b981'; g.beginPath(); g.moveTo(1060, 425); g.arc(1060, 425, 110, 4.1, 5.5); g.closePath(); g.fill();
    g.fillStyle = '#f59e0b'; g.beginPath(); g.moveTo(1060, 425); g.arc(1060, 425, 110, 5.5, Math.PI * 2); g.closePath(); g.fill();
    [295, 365, 435, 505].forEach((by, i) => { box(1240, by, 260 - i * 32, 34, ['#3b82f6', '#10b981', '#f59e0b', '#cbd5e1'][i], 3, 6); });
    // Ghế & bàn kính nhẹ hai cánh
    box(40, 820, 480, 185, '#cbd5e1', 5, 10); box(1900, 820, 480, 185, '#cbd5e1', 5, 10);
    cay(580, 995, .95); cay(1840, 995, .95);
    san(1015, '#dbeafe', '#94a3b8', 175, 'rgba(30,58,138,.10)');
    return cv;
  }

  if (n === 'proc/phong_hop_hoi_dong') {
    // Phòng họp hội đồng VIP trầm uy nghiêm: tường gỗ sẫm, đèn chùm thanh vàng, màn hình rộng & rèm cao
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#1e293b'], [1, '#0f172a']); g.fillRect(0, 0, BW, 1020);
    box(0, 0, 320, 1020, '#3e2723', 6); box(2100, 0, 320, 1020, '#3e2723', 6);
    for (let x = 360; x < 2060; x += 180) { g.strokeStyle = 'rgba(212,163,115,.22)'; g.lineWidth = 4; g.strokeRect(x, 120, 150, 840); }
    // Màn chiếu rộng viền vàng đồng
    box(600, 180, 1220, 520, '#020617', 12, 12); g.strokeStyle = '#d97706'; g.lineWidth = 6; g.strokeRect(612, 192, 1196, 496);
    g.strokeStyle = '#22c55e'; g.lineWidth = 8; g.beginPath(); g.moveTo(700, 560); g.lineTo(940, 480); g.lineTo(1160, 520); g.lineTo(1440, 340); g.lineTo(1720, 260); g.stroke();
    // Đèn thanh vàng sang trọng trên trần
    box(660, 72, 1100, 26, '#fde68a', 4, 13);
    // Hàng ghế da đen hai cánh
    [130, 340, 1910, 2120].forEach(gx => { box(gx, 690, 165, 290, '#111827', 6, 22); box(gx + 16, 708, 133, 60, '#1f2937', 3, 12); });
    san(1015, '#334155', '#0f172a', 180, 'rgba(251,191,36,.12)');
    return cv;
  }

  if (n === 'proc/phong_hop_nho') {
    // Phòng họp nhỏ / phỏng vấn 1-1: tường xanh pastel dịu, đèn thả gỗ ấm, kệ cây & bảng ghim tròn
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#e0f2fe'], [1, '#bae6fd']); g.fillRect(0, 0, BW, 1020);
    // Bảng gỗ tròn & tranh nhỏ giữa tường
    box(860, 180, 700, 430, '#fffdf5', 10, 16);
    g.fillStyle = '#0284c7'; g.fillRect(920, 260, 260, 34); g.fillStyle = '#94a3b8'; g.fillRect(920, 330, 460, 22); g.fillRect(920, 382, 420, 22); g.fillRect(920, 434, 340, 22);
    g.fillStyle = '#f59e0b'; g.beginPath(); g.arc(1460, 450, 56, 0, Math.PI * 2); g.fill();
    // Cửa sổ rèm sáo gỗ bên trái
    box(130, 170, 480, 560, '#f8fafc', 10, 8);
    for (let y = 200; y < 710; y += 36) box(142, y, 456, 18, '#e2e8f0', 2);
    // Kệ trang trí bên phải
    box(1810, 220, 450, 760, '#8d6e63', 6, 10);
    [390, 570, 750].forEach(sy => { box(1830, sy, 410, 20, '#5d4037', 3); box(1880, sy - 92, 62, 92, '#38bdf8', 4, 8); box(1980, sy - 74, 140, 74, '#f59e0b', 4, 6); });
    denTreo(1210, 90, 160, '#fef9c3');
    cay(660, 995, .95); cay(1740, 995, .95);
    san(1015, '#e8d5bd', '#c7ad8d', 165, 'rgba(92,59,38,.12)');
    return cv;
  }

  if (n === 'proc/cafe_cua_so_mua') {
    // Quán cà phê ngày mưa lãng mạn: khung cửa kính vòm lớn nhìn ra mưa rơi, ánh đèn Edison vàng ấm
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#2c221e'], [1, '#443229']); g.fillRect(0, 0, BW, 1020);
    // Khung kính rộng nhìn phố mưa mờ
    g.save(); g.beginPath(); g.roundRect(220, 90, 1980, 680, [48, 48, 8, 8]); g.clip();
    g.fillStyle = lin(0, 90, 0, 770, [0, '#0f172a'], [.6, '#1e3a5f'], [1, '#334155']); g.fillRect(220, 90, 1980, 680);
    // Bokeh đèn đường ấm ngoài kính
    [[480, 520, '#fbbf24'], [900, 440, '#fb7185'], [1420, 490, '#fde047'], [1820, 540, '#38bdf8']].forEach(([bx, by, c]) => {
      g.fillStyle = c; g.globalAlpha = .35; g.beginPath(); g.arc(bx, by, 72, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
    });
    // Vệt mưa trên kính
    g.strokeStyle = 'rgba(224,242,254,.45)'; g.lineWidth = 4;
    for (let i = 0; i < 65; i++) { const rx = 240 + (i * 97) % 1940, ry = 100 + (i * 151) % 620; g.beginPath(); g.moveTo(rx, ry); g.lineTo(rx - 14, ry + 58); g.stroke(); }
    g.restore(); g.beginPath(); g.roundRect(220, 90, 1980, 680, [48, 48, 8, 8]); g.lineWidth = 14; g.strokeStyle = '#1c1917'; g.stroke();
    [880, 1540].forEach(x => { g.strokeStyle = '#1c1917'; g.lineWidth = 12; g.beginPath(); g.moveTo(x, 90); g.lineTo(x, 770); g.stroke(); });
    // Đèn thả Edison vàng ấm
    [540, 1210, 1880].forEach(lx => denTreo(lx, 180, 210, '#fbbf24'));
    // Ghế gỗ & chậu cây hai cánh
    cay(400, 995, 1.0); cay(2020, 995, 1.0);
    san(1015, '#6b4730', '#3d2518', 170, 'rgba(251,191,36,.12)');
    return cv;
  }

  if (n === 'proc/cafe_san_vuon') {
    // Quán cà phê sân vườn xanh mát: mái gỗ giàn cây, dây đèn vàng, tường gạch cổ & bồn hoa hai bên
    g.fillStyle = lin(0, 0, 0, 820, [0, '#38bdf8'], [.7, '#bae6fd'], [1, '#fef9c3']); g.fillRect(0, 0, BW, 820);
    // Dàn mái gỗ & dây đèn trang trí
    for (let x = 0; x < BW; x += 180) box(x, 0, 48, 120, '#78350f', 4);
    g.strokeStyle = '#1e293b'; g.lineWidth = 5; g.beginPath(); g.moveTo(0, 120); g.quadraticCurveTo(605, 250, 1210, 130); g.quadraticCurveTo(1815, 250, BW, 120); g.stroke();
    for (let i = 1; i <= 11; i++) { const bx = i * 200, by = 140 + Math.sin(i * .6) * 48; g.fillStyle = '#fef08a'; g.beginPath(); g.arc(bx, by, 14, 0, Math.PI * 2); g.fill(); }
    // Tường gạch thấp & hàng rào cây xanh xen kẽ hai tông
    box(0, 620, BW, 400, '#e6ccb2', 6);
    for (let i = 0; i < 11; i++) { const bx = 120 + i * 220; g.beginPath(); g.arc(bx, 620, i % 2 ? 104 : 88, 0, Math.PI * 2); g.fillStyle = i % 2 ? '#2d7a47' : '#40916c'; g.fill(); g.lineWidth = 5; g.strokeStyle = OL; g.stroke(); }
    // Bàn ô gỗ hai cánh
    [220, 1940].forEach(tx => {
      g.strokeStyle = '#78350f'; g.lineWidth = 10; g.beginPath(); g.moveTo(tx + 120, 400); g.lineTo(tx + 120, 990); g.stroke();
      g.beginPath(); g.moveTo(tx - 60, 440); g.quadraticCurveTo(tx + 120, 300, tx + 300, 440); g.closePath(); g.fillStyle = '#f8fafc'; g.fill(); g.lineWidth = 5; g.strokeStyle = OL; g.stroke();
      box(tx + 30, 820, 180, 26, '#a47148', 5, 6);
    });
    san(1015, '#c9b79c', '#9c8a70', 160, 'rgba(69,26,3,.14)');
    return cv;
  }

  if (n === 'proc/cafe_quay_bar') {
    // Quầy pha chế cà phê / tiệm bánh ấm áp: kệ ly cốc, máy espresso, tủ bánh ngọt & bảng menu đen tinh tế
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#44322a'], [1, '#2c1e18']); g.fillRect(0, 0, BW, 1020);
    // Kệ gỗ treo tường phía sau
    [280, 460].forEach(sy => {
      box(360, sy, 1700, 24, '#a47148', 5);
      for (let i = 0; i < 8; i++) box(430 + i * 200, sy - 68, 54, 68, ['#fef3c7', '#e0f2fe', '#f43f5e', '#d97706'][i % 4], 4, 8);
    });
    // Quầy gỗ pha chế dài phía sau giữa
    box(300, 680, 1820, 335, '#6c4830', 7, 10); box(270, 650, 1880, 40, '#ddb892', 6, 8);
    // Máy pha Espresso bóng
    box(760, 470, 290, 182, '#94a3b8', 6, 14); box(790, 510, 230, 48, '#334155', 4);
    // Tủ kính bánh ngọt bên phải
    box(1440, 480, 420, 175, 'rgba(224,242,254,.55)', 6, 10);
    [1485, 1610, 1735].forEach((bx, i) => { box(bx, 595, 76, 48, ['#f59e0b', '#ec4899', '#8b5cf6'][i], 4, 18); });
    [560, 1000, 1440, 1880].forEach(lx => denTreo(lx, 120, 170, '#fde68a'));
    san(1015, '#9c6644', '#6c4228', 165, 'rgba(44,30,24,.22)');
    return cv;
  }

  if (n === 'proc/quan_an_viet' || n === 'proc/nha_hang_nhat') {
    // Quán ăn Việt Nam ấm cúng: tường vàng kem Hội An, đèn lồng lụa vàng/đỏ, tranh hoa sen, bàn gỗ hai cánh & biển PHỞ · BÚN · CƠM
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f4d58d'], [1, '#d9a05b']); g.fillRect(0, 0, BW, 1020);
    // Ốp lam gỗ nâu ấm chân tường & hai bên
    g.fillStyle = '#5c3317'; g.fillRect(0, 690, BW, 330);
    g.strokeStyle = '#3b1d0c'; g.lineWidth = 4;
    for (let x = 0; x < BW; x += 68) { g.beginPath(); g.moveTo(x, 690); g.lineTo(x, 1020); g.stroke(); }
    [80, 1980].forEach(px => {
      box(px, 140, 360, 520, '#6b3e1f', 7, 8);
      for (let gx = px + 60; gx < px + 360; gx += 60) { g.strokeStyle = '#8b5a2b'; g.lineWidth = 5; g.beginPath(); g.moveTo(gx, 140); g.lineTo(gx, 660); g.stroke(); }
    });
    // Biển gỗ tên quán ở chính giữa trên cao
    box(760, 130, 900, 132, '#7f1d1d', 8, 14);
    g.strokeStyle = '#facc15'; g.lineWidth = 4; g.strokeRect(778, 148, 864, 96);
    g.fillStyle = '#fef08a'; g.font = '900 58px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('PHỞ · BÚN · CƠM', 1210, 198);
    // Tranh hoa sen Việt Nam giữa tường
    box(990, 315, 440, 290, '#fffdf5', 8, 8);
    g.fillStyle = '#bae6fd'; g.fillRect(1006, 331, 408, 258);
    g.fillStyle = '#15803d'; g.beginPath(); g.ellipse(1150, 520, 74, 24, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.ellipse(1290, 535, 62, 20, 0, 0, Math.PI * 2); g.fill();
    [[1210, 445, '#ec4899'], [1175, 465, '#f472b6'], [1245, 465, '#f472b6'], [1210, 468, '#fbcfe8']].forEach(([lx, ly, c]) => {
      g.fillStyle = c; g.beginPath(); g.ellipse(lx, ly, 24, 42, lx < 1210 ? -.35 : lx > 1210 ? .35 : 0, 0, Math.PI * 2); g.fill();
    });
    // Đèn lồng Hội An vàng & đỏ-vàng
    [[590, 230, '#f59e0b'], [1830, 230, '#dc2626'], [730, 310, '#dc2626'], [1690, 310, '#f59e0b']].forEach(([lx, ly, c]) => {
      g.strokeStyle = '#3b1d0c'; g.lineWidth = 5; g.beginPath(); g.moveTo(lx, 0); g.lineTo(lx, ly - 70); g.stroke();
      g.beginPath(); g.ellipse(lx, ly, 58, 72, 0, 0, Math.PI * 2); g.fillStyle = c; g.fill(); g.lineWidth = 5; g.strokeStyle = OL; g.stroke();
      g.fillStyle = '#fde047'; g.fillRect(lx - 22, ly - 74, 44, 14); g.fillRect(lx - 22, ly + 62, 44, 14);
      g.fillRect(lx - 6, ly + 76, 12, 34);
    });
    // Bàn ghế gỗ quán ăn Việt hai bên (giữa thoáng cho nhân vật đứng)
    [130, 1910].forEach(tx => {
      box(tx, 770, 380, 245, '#8b5a2b', 6, 8); box(tx - 16, 745, 412, 32, '#d4a373', 5, 8);
      g.fillStyle = '#fef3c7'; g.fillRect(tx + 60, 700, 62, 46); g.fillRect(tx + 240, 692, 48, 54);
    });
    san(1015, '#c87d55', '#9a5330', 165, 'rgba(59,29,12,.22)');
    return cv;
  }

  if (n === 'proc/pho_dem_viet') {
    // Phố đêm Việt Nam rực rỡ: nhà ống đặc trưng, đèn đường vàng ấm & biển hiệu thuần Việt
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#0f172a'], [.55, '#1e293b'], [1, '#334155']); g.fillRect(0, 0, BW, 1020);
    g.fillStyle = '#fef3c7'; g.beginPath(); g.arc(1980, 160, 54, 0, Math.PI * 2); g.fill();
    const shops = [
      [0, 340, 680, '#fde68a', '#b91c1c', 'PHỞ BÒ'],
      [340, 300, 760, '#bbf7d0', '#0f766e', 'NHÀ THUỐC'],
      [640, 330, 640, '#fecdd3', '#1d4ed8', 'CÀ PHÊ'],
      [970, 480, 720, '#fef9c3', '#991b1b', 'BÁNH MÌ'],
      [1450, 320, 670, '#fed7aa', '#c2410c', 'BÚN CHẢ'],
      [1770, 330, 780, '#ddd6fe', '#6d28d9', 'TRÀ SỮA'],
      [2100, 320, 660, '#bae6fd', '#0369a1', 'TẠP HÓA'],
    ];
    shops.forEach(([x, w, h, wall, sign, txt], i) => {
      const y = 1015 - h;
      box(x, y, w, h, wall, 6);
      g.fillStyle = 'rgba(15,23,42,.38)'; g.fillRect(x, y, w, h);
      for (let wy = y + 60; wy < 680; wy += 140) {
        box(x + 42, wy, w * .34, 86, (i + wy) % 3 === 0 ? '#fde68a' : '#1e293b', 4);
        box(x + w * .52, wy, w * .34, 86, (i + wy) % 2 === 0 ? '#fde68a' : '#1e293b', 4);
      }
      box(x + 14, 710, w - 28, 72, sign, 5, 8);
      g.fillStyle = '#fff'; g.font = `900 ${txt.length > 8 ? 28 : 32}px T`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(txt, x + w / 2, 747);
      box(x + 24, 790, w - 48, 225, '#fef3c7', 4);
    });
    // Hai cột đèn đường đặt gọn giữa ranh giới các gian nhà để không che biển hiệu
    [340, 2100].forEach(lx => {
      g.strokeStyle = '#475569'; g.lineWidth = 10; g.beginPath(); g.moveTo(lx, 260); g.lineTo(lx, 1015); g.stroke();
      g.fillStyle = 'rgba(254,240,138,.20)'; g.beginPath(); g.arc(lx, 260, 180, 0, Math.PI * 2); g.fill();
      box(lx - 44, 244, 88, 28, '#fef08a', 4, 8);
    });
    san(1015, '#334155', '#0f172a', 170, 'rgba(254,240,138,.12)');
    return cv;
  }

  if (n === 'proc/cho_dem_viet') {
    // Chợ đêm Việt Nam nhộn nhịp: mái bạt sọc đỏ-vàng, dây đèn lung linh & bảng hiệu thuần Việt
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#1e1b4b'], [.6, '#312e81'], [1, '#4c1d95']); g.fillRect(0, 0, BW, 1020);
    // Dây đèn lễ hội giăng ngang
    g.strokeStyle = '#1e293b'; g.lineWidth = 4;
    [220, 340].forEach((y0, ri) => {
      g.beginPath(); g.moveTo(0, y0); g.quadraticCurveTo(1210, y0 + 130, BW, y0); g.stroke();
      for (let i = 1; i < 14; i++) {
        const u = i / 14, px = u * BW, py = y0 + 4 * 130 * u * (1 - u);
        g.fillStyle = ['#fef08a', '#fb923c', '#f472b6', '#38bdf8'][(i + ri) % 4];
        g.beginPath(); g.arc(px, py + 12, 16, 0, Math.PI * 2); g.fill();
      }
    });
    // Cổng bảng hiệu chợ đêm giữa trên cao
    box(760, 110, 900, 116, '#b91c1c', 7, 16);
    g.fillStyle = '#fef08a'; g.font = '900 58px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('CHỢ ĐÊM VIỆT NAM', 1210, 168);
    // Hai gian hàng sọc đỏ-trắng & vàng-đỏ hai cánh
    [[40, 'BÚN NƯỚNG', '#dc2626'], [1780, 'TRÀ CHANH', '#f59e0b']].forEach(([sx, txt, col]) => {
      box(sx + 20, 620, 560, 395, '#fef3c7', 6);
      for (let q = 0; q < 8; q++) box(sx + q * 75, 495, 75, 86, q % 2 ? '#fffdf5' : col, 4);
      box(sx + 60, 586, 480, 64, col, 5, 8);
      g.fillStyle = '#fff'; g.font = '900 34px T'; g.fillText(txt, sx + 300, 619);
      box(sx + 10, 760, 580, 255, '#92400e', 6, 8);
    });
    cay(680, 995, .85); cay(1740, 995, .85);
    san(1015, '#475569', '#1e293b', 160, 'rgba(254,240,138,.12)');
    return cv;
  }

  if (n === 'proc/pho_co_hoi_an') {
    // Phố cổ Hội An: tường vàng nghệ đặc trưng, mái ngói rêu phong, giàn hoa giấy & đèn lồng lụa Việt Nam
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#38bdf8'], [.55, '#bae6fd'], [1, '#fef3c7']); g.fillRect(0, 0, BW, 1020);
    // Dãy nhà cổ tường vàng rực nắng
    [[0, 720, 620], [720, 980, 540], [1700, 720, 640]].forEach(([x, w, h]) => {
      const y = 1015 - h;
      box(x, y, w, h, '#f5c542', 6);
      // Mái ngói âm dương nâu sẫm
      g.beginPath(); g.moveTo(x - 24, y + 10); g.lineTo(x + 48, y - 104); g.lineTo(x + w - 48, y - 104); g.lineTo(x + w + 24, y + 10); g.closePath();
      g.fillStyle = '#78350f'; g.fill(); g.lineWidth = 6; g.strokeStyle = OL; g.stroke();
      // Cửa gỗ nâu cổ điển
      box(x + w * .2, y + 200, w * .22, h - 200, '#5c3317', 6);
      box(x + w * .58, y + 200, w * .22, h - 200, '#5c3317', 6);
    });
    // Biển gỗ "PHỐ CỔ HỘI AN"
    box(910, 510, 600, 94, '#5c3317', 7, 10);
    g.fillStyle = '#fde047'; g.font = '900 44px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('PHỐ CỔ HỘI AN', 1210, 558);
    // Giàn hoa giấy hồng tươi hai góc trên
    [[140, 290], [280, 250], [420, 310], [2020, 280], [2160, 250], [2290, 315]].forEach(([bx, by], i) => {
      g.fillStyle = i % 2 ? '#ec4899' : '#f43f5e'; g.beginPath(); g.arc(bx, by, 72, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#15803d'; g.beginPath(); g.arc(bx + 24, by + 26, 26, 0, Math.PI * 2); g.fill();
    });
    // Dây đèn lồng lụa nhiều màu đặc trưng Hội An
    g.strokeStyle = '#3b1d0c'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 210); g.quadraticCurveTo(1210, 360, BW, 210); g.stroke();
    const lc = ['#dc2626', '#f59e0b', '#ec4899', '#10b981', '#0ea5e9', '#facc15'];
    for (let i = 1; i < 12; i++) {
      const u = i / 12, lx = u * BW, ly = 210 + 4 * 150 * u * (1 - u) + 38;
      g.beginPath(); g.ellipse(lx, ly, 36, 48, 0, 0, Math.PI * 2); g.fillStyle = lc[i % lc.length]; g.fill(); g.lineWidth = 4; g.strokeStyle = OL; g.stroke();
    }
    san(1015, '#d6b48e', '#a3805c', 155, 'rgba(92,51,23,.18)');
    return cv;
  }

  if (n === 'proc/trung_tam_sai_gon') {
    // Trung tâm thành phố hiện đại Việt Nam (lấy cảm hứng skyline TP.HCM / Landmark 81)
    g.fillStyle = lin(0, 0, 0, 880, [0, '#1d4ed8'], [.55, '#60a5fa'], [1, '#fef3c7']); g.fillRect(0, 0, BW, 880);
    g.fillStyle = '#fef08a'; g.beginPath(); g.arc(1850, 220, 96, 0, Math.PI * 2); g.fill();
    // Dãy cao ốc hiện đại hai bên
    for (let bx = 0; bx < BW; bx += 140) {
      if (bx > 960 && bx < 1380) continue;
      const bh = 210 + Math.abs(Math.sin(bx * .014)) * 310;
      box(bx, 900 - bh, 120, bh, '#334155', 4);
      for (let wy = 920 - bh; wy < 880; wy += 36) for (let wx = bx + 16; wx < bx + 104; wx += 28) {
        g.fillStyle = 'rgba(186,230,253,.55)'; g.fillRect(wx, wy, 16, 20);
      }
    }
    // Tòa tháp chóp kính trung tâm (cảm hứng Landmark 81)
    const tiers = [[1090, 240, 240, 660], [1120, 210, 180, 560], [1148, 175, 124, 420], [1174, 130, 72, 280], [1196, 70, 28, 160]];
    tiers.forEach(([tx, ty, tw, th]) => box(tx, 900 - th, tw, th, lin(tx, 0, tx + tw, 0, [0, '#38bdf8'], [.5, '#e0f2fe'], [1, '#0284c7']), 4));
    g.strokeStyle = '#e0f2fe'; g.lineWidth = 8; g.beginPath(); g.moveTo(1210, 130); g.lineTo(1210, 38); g.stroke();
    // Công viên bờ sông & đại lộ sạch đẹp
    g.fillStyle = '#16a34a'; g.fillRect(0, 880, BW, 135);
    cay(320, 1005, 1.15); cay(2100, 1005, 1.15);
    san(1015, '#cbd5e1', '#94a3b8', 175, 'rgba(15,23,42,.12)');
    return cv;
  }

  if (n === 'proc/quan_tra_sua_viet') {
    // Quán trà sữa & trà trái cây hiện đại Việt Nam: pastel kem-mint, quầy gỗ sáng & menu thuần Việt
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#fef9ee'], [1, '#d1fae5']); g.fillRect(0, 0, BW, 1020);
    // Bảng menu trung tâm
    box(740, 170, 940, 320, '#0f766e', 8, 18);
    g.fillStyle = '#fef08a'; g.font = '900 54px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('TRÀ SỮA · TRÀ ĐÀO', 1210, 268);
    g.fillStyle = '#ffffff'; g.font = '700 36px T';
    g.fillText('TRÀ SỮA TRÂN CHÂU  ·  TRÀ CHANH  ·  CÀ PHÊ', 1210, 368);
    g.fillStyle = '#fde68a'; g.font = '700 32px T';
    g.fillText('25K  –  35K  –  45K', 1210, 434);
    // Cửa kính lớn trái & kệ cốc phải
    citySky(120, 210, 460, 560, 0);
    box(1840, 220, 460, 520, '#fef3c7', 6, 12);
    for (let i = 0; i < 4; i++) {
      box(1885 + i * 96, 360, 58, 84, ['#fbbf24', '#f472b6', '#34d399', '#fb923c'][i], 4, 8);
      box(1885 + i * 96, 540, 58, 84, ['#60a5fa', '#a78bfa', '#f87171', '#facc15'][i], 4, 8);
    }
    // Quầy order hai bên để giữa thoáng
    [60, 1800].forEach(qx => { box(qx, 770, 560, 245, '#fffbeb', 6, 10); box(qx - 14, 742, 588, 34, '#d4a373', 5, 8); });
    [620, 1210, 1800].forEach(lx => denTreo(lx, 110, 150, '#fef3c7'));
    san(1015, '#f5ebe0', '#d6ccc2', 165, 'rgba(15,118,110,.1)');
    return cv;
  }

  if (n === 'proc/sanh_hanh_chinh_vn') {
    // Sảnh hành chính công Việt Nam: trang nghiêm, sáng thoáng, tường kem-đá, quầy số 1 & số 2
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f8fafc'], [1, '#e2e8f0']); g.fillRect(0, 0, BW, 1020);
    box(660, 115, 1100, 116, '#b91c1c', 7, 10);
    g.fillStyle = '#fde047'; g.font = '900 48px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('BỘ PHẬN TIẾP NHẬN & TRẢ KẾT QUẢ', 1210, 174);
    // Cờ đỏ sao vàng trang trí nhỏ gọn trên tường giữa
    box(1090, 280, 240, 160, '#dc2626', 4, 4);
    g.fillStyle = '#facc15'; g.beginPath();
    for (let i = 0; i < 10; i++) {
      const r = i % 2 === 0 ? 44 : 18, a = -Math.PI / 2 + i * Math.PI / 5;
      const sx = 1210 + Math.cos(a) * r, sy = 360 + Math.sin(a) * r;
      if (i === 0) g.moveTo(sx, sy); else g.lineTo(sx, sy);
    } g.closePath(); g.fill();
    // Hai quầy phục vụ hai bên
    [[100, 'QUẦY SỐ 1'], [1780, 'QUẦY SỐ 2']].forEach(([qx, txt]) => {
      box(qx, 340, 540, 82, '#1d4ed8', 5, 8);
      g.fillStyle = '#fff'; g.font = '900 36px T'; g.fillText(txt, qx + 270, 382);
      box(qx, 520, 540, 240, 'rgba(186,230,253,.45)', 5, 6);
      box(qx, 760, 540, 255, '#1e3a8a', 6);
    });
    san(1015, '#e2e8f0', '#cbd5e1', 180, 'rgba(15,23,42,.1)');
    return cv;
  }

  if (n === 'proc/toa_tau_metro_vn') {
    // Toa tàu điện Metro Việt Nam hiện đại: cửa sổ kính sáng, tay vịn vàng & màn hình GA BẾN THÀNH
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f1f5f9'], [1, '#cbd5e1']); g.fillRect(0, 0, BW, 1020);
    // Dải đèn trần LED dài
    [340, 1210, 2080].forEach(lx => box(lx - 210, 48, 420, 24, '#e0f2fe', 3, 10));
    // Màn hình LED lộ trình chính giữa
    box(780, 130, 860, 96, '#0f172a', 6, 12);
    g.fillStyle = '#38bdf8'; g.font = '900 38px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('GA TIẾP THEO: BẾN THÀNH', 1210, 178);
    // 4 cửa sổ nhìn ra phố Việt
    [110, 680, 1250, 1820].forEach(wx => citySky(wx, 280, 490, 390, 0));
    // Ghế xanh Metro chạy dưới cửa sổ
    box(0, 740, BW, 145, '#2563eb', 6);
    box(0, 885, BW, 60, '#1d4ed8', 5);
    // Thanh tay vịn dọc & ngang
    g.strokeStyle = '#facc15'; g.lineWidth = 14;
    g.beginPath(); g.moveTo(0, 245); g.lineTo(BW, 245); g.stroke();
    [540, 1880].forEach(px => { g.beginPath(); g.moveTo(px, 90); g.lineTo(px, 1015); g.stroke(); });
    for (let x = 220; x < BW; x += 220) {
      g.strokeStyle = '#475569'; g.lineWidth = 5; g.beginPath(); g.moveTo(x, 245); g.lineTo(x, 325); g.stroke();
      g.beginPath(); g.arc(x, 345, 22, 0, Math.PI * 2); g.strokeStyle = '#0ea5e9'; g.lineWidth = 7; g.stroke();
    }
    san(1015, '#94a3b8', '#64748b', 175, 'rgba(15,23,42,.15)');
    return cv;
  }

  if (n === 'proc/nha_thuoc_viet') {
    // Nhà thuốc Việt Nam hiện đại: tông trắng - xanh ngọc sạch sẽ, chữ thập xanh & kệ thuốc ngay ngắn
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f0fdfa'], [1, '#ccfbf1']); g.fillRect(0, 0, BW, 1020);
    box(760, 120, 900, 126, '#0d9488', 7, 14);
    g.fillStyle = '#fff'; g.font = '900 58px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('NHÀ THUỐC ĐẠT CHUẨN', 1210, 183);
    // Dấu thập xanh y tế ở chính giữa
    g.fillStyle = '#059669';
    g.fillRect(1176, 310, 68, 196); g.fillRect(1112, 374, 196, 68);
    // Hai tủ thuốc gọn gàng ở hai cánh
    [90, 1790].forEach(bx => {
      box(bx, 220, 540, 600, '#ffffff', 6, 10);
      for (let r = 0; r < 4; r++) {
        const sy = 270 + r * 136; box(bx + 18, sy + 96, 504, 14, '#cbd5e1', 2);
        for (let k = 0; k < 6; k++) box(bx + 30 + k * 80, sy + 20, 62, 74, ['#38bdf8', '#34d399', '#fbbf24', '#f87171', '#a78bfa', '#94a3b8'][(r + k) % 6], 3, 6);
      }
      box(bx - 10, 770, 560, 245, '#0f766e', 6, 8);
    });
    san(1015, '#e2e8f0', '#cbd5e1', 165, 'rgba(13,148,136,.12)');
    return cv;
  }

  if (n === 'proc/ky_tuc_xa_viet') {
    // Ký túc xá / phòng trọ sinh viên Việt Nam sáng gọn: giường tầng gỗ, bàn học, lịch Việt & cửa sổ phố
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f5f0e6'], [1, '#e6dcc8']); g.fillRect(0, 0, BW, 1020);
    // Giường tầng bên trái
    box(80, 260, 560, 755, '#8b5a2b', 7, 8);
    box(106, 460, 508, 92, '#bae6fd', 5, 10); box(116, 420, 140, 48, '#fff', 4, 12);
    box(106, 820, 508, 92, '#fecdd3', 5, 10); box(116, 780, 140, 48, '#fff', 4, 12);
    // Cửa sổ giữa cao nhìn ra thành phố
    citySky(880, 190, 660, 440, 0);
    // Lịch treo tường Việt Nam cạnh bàn
    box(1640, 220, 180, 240, '#fff', 5, 6); box(1640, 220, 180, 64, '#dc2626', 4, 4);
    g.fillStyle = '#fff'; g.font = '900 32px T'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TẾT', 1730, 253);
    g.fillStyle = '#dc2626'; g.font = '900 84px T'; g.fillText('15', 1730, 365);
    // Bàn học bên phải
    box(1880, 730, 460, 34, '#c89b6e', 5, 6); box(1910, 764, 34, 250, '#8b5a2b', 4); box(2270, 764, 34, 250, '#8b5a2b', 4);
    box(1980, 580, 220, 150, '#1e293b', 5, 8); g.fillStyle = '#38bdf8'; g.fillRect(1994, 594, 192, 122);
    san(1015, '#d6c3a5', '#b39972', 165, 'rgba(92,51,23,.14)');
    return cv;
  }

  if (n === 'proc/ngan_hang_viet') {
    // Sảnh ngân hàng hiện đại Việt Nam: đá hoa cương sáng, quầy giao dịch xanh-vàng & bảng tỷ giá
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#eff6ff'], [1, '#dbeafe']); g.fillRect(0, 0, BW, 1020);
    box(760, 120, 900, 122, '#1e3a8a', 7, 14);
    g.fillStyle = '#facc15'; g.font = '900 54px T'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('NGÂN HÀNG VIỆT NAM', 1210, 182);
    // Bảng điện tử tỷ giá ở giữa
    box(860, 290, 700, 260, '#0f172a', 7, 12);
    g.fillStyle = '#38bdf8'; g.font = '700 30px T'; g.fillText('TỶ GIÁ & LÃI SUẤT HÔM NAY', 1210, 346);
    g.fillStyle = '#4ade80'; g.font = '900 36px T'; g.fillText('USD  25.450   ·   EUR  27.680', 1210, 422);
    g.fillStyle = '#fde047'; g.font = '900 34px T'; g.fillText('TIẾT KIỆM  6,2% / NĂM', 1210, 488);
    // Hai quầy giao dịch xanh-vàng
    [90, 1790].forEach(qx => {
      box(qx, 730, 540, 285, '#1e40af', 6, 8);
      box(qx - 12, 702, 564, 34, '#facc15', 5, 6);
      box(qx + 60, 560, 420, 142, 'rgba(186,230,253,.45)', 5, 6);
    });
    san(1015, '#e2e8f0', '#cbd5e1', 180, 'rgba(30,58,138,.12)');
    return cv;
  }

  if (n === 'proc/hanh_lang_benh_vien_dem') {
    // Hành lang bệnh viện ca đêm: đèn huỳnh quang xanh lạnh, cửa phòng cấp cứu & băng ghế chờ
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#cbd5e1'], [1, '#94a3b8']); g.fillRect(0, 0, BW, 1020);
    g.fillStyle = '#0f766e'; g.fillRect(0, 640, BW, 380);
    // Dải đèn huỳnh quang lạnh trên trần
    [400, 1210, 2020].forEach(lx => box(lx - 180, 56, 360, 22, '#e0f2fe', 3, 10));
    // Cửa phòng bệnh 2 bên + dấu thập xanh
    [160, 1860].forEach(dx => {
      box(dx, 260, 380, 755, '#e2e8f0', 7, 6);
      box(dx + 100, 350, 180, 210, '#64748b', 5, 6);
      g.fillStyle = '#0d9488'; g.fillRect(dx + 168, 286, 44, 14); g.fillRect(dx + 183, 271, 14, 44);
    });
    // Cửa kính cuối hành lang ở giữa
    box(860, 240, 700, 775, '#475569', 8, 8); box(890, 270, 310, 740, '#64748b', 5); box(1220, 270, 310, 740, '#64748b', 5);
    box(1060, 155, 300, 54, '#dc2626', 5, 8);
    san(1015, '#cbd5e1', '#64748b', 180, 'rgba(15,23,42,.14)');
    return cv;
  }

  if (n === 'proc/phong_kham_bac_si') {
    // Phòng khám bác sĩ ban ngày sáng sạch: phim X-quang trên hộp đèn, tủ thuốc kính & bàn tư vấn
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f0fdfa'], [1, '#ccfbf1']); g.fillRect(0, 0, BW, 1020);
    // Hộp đèn xem phim X-quang ở giữa tường
    box(860, 210, 700, 410, '#e0f2fe', 10, 12);
    g.fillStyle = '#0f172a'; g.fillRect(920, 250, 260, 330); g.fillRect(1240, 250, 260, 330);
    g.strokeStyle = '#e2e8f0'; g.lineWidth = 6;
    for (let i = 0; i < 4; i++) { g.beginPath(); g.ellipse(1050, 340 + i * 48, 82 - i * 8, 16, 0, 0, Math.PI * 2); g.stroke(); }
    // Biểu tượng chữ thập y tế đỏ nhẹ
    g.fillStyle = '#ef4444'; g.fillRect(1345, 385, 50, 16); g.fillRect(1362, 368, 16, 50);
    // Tủ kính đựng dụng cụ y tế bên trái
    box(110, 220, 420, 780, '#f8fafc', 7, 10); box(136, 250, 368, 420, '#bae6fd', 4, 6);
    [390, 520].forEach(sy => { box(142, sy, 356, 12, '#64748b', 2); box(200, sy - 62, 38, 62, '#0ea5e9', 3, 6); box(290, sy - 76, 48, 76, '#f43f5e', 3, 6); });
    // Cửa sổ nắng bên phải
    box(1890, 170, 410, 490, '#bae6fd', 8, 8);
    cay(620, 995, .95);
    san(1015, '#e2e8f0', '#cbd5e1', 165, 'rgba(13,148,136,.12)');
    return cv;
  }

  if (n === 'proc/phong_cap_cuu') {
    // Phòng cấp cứu / ICU kịch tính: màn hình nhịp tim ECG xanh sáng, rèm y tế & đèn phẫu thuật trên trần
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#1e293b'], [1, '#334155']); g.fillRect(0, 0, BW, 1020);
    // Đèn mổ tròn lớn trên trần
    g.strokeStyle = '#94a3b8'; g.lineWidth = 10; g.beginPath(); g.moveTo(1210, 0); g.lineTo(1210, 165); g.stroke();
    box(990, 160, 440, 62, '#e2e8f0', 6, 30); g.fillStyle = '#fef9c3'; g.fillRect(1020, 198, 380, 18);
    // Màn hình theo dõi nhịp tim ECG bên phải
    box(1740, 260, 540, 360, '#0f172a', 10, 16);
    g.strokeStyle = '#22c55e'; g.lineWidth = 7;
    g.beginPath(); g.moveTo(1775, 440); g.lineTo(1890, 440); g.lineTo(1920, 350); g.lineTo(1960, 520); g.lineTo(1995, 390); g.lineTo(2030, 440); g.lineTo(2245, 440); g.stroke();
    // Rèm y tế xanh nhạt bên trái
    box(80, 120, 420, 890, '#67e8f9', 6, 10);
    for (let x = 150; x < 480; x += 70) { g.strokeStyle = '#0891b2'; g.lineWidth = 4; g.beginPath(); g.moveTo(x, 120); g.lineTo(x, 1010); g.stroke(); }
    // Giường cấp cứu thấp ở nền sau
    box(760, 740, 900, 190, '#f8fafc', 7, 14); box(780, 720, 220, 70, '#e0f2fe', 5, 16);
    san(1015, '#475569', '#1e293b', 175, 'rgba(34,197,94,.12)');
    return cv;
  }

  if (n === 'proc/chung_cu_hien_dai') {
    // Phòng khách chung cư hiện đại ấm sáng: cửa kính ban công, sofa kem & TV treo tường
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f8f6f2'], [1, '#eae3d8']); g.fillRect(0, 0, BW, 1020);
    citySky(110, 130, 780, 740, 0);
    box(90, 110, 86, 905, '#e7e5e4', 4, 8); box(825, 110, 86, 905, '#e7e5e4', 4, 8);
    // Kệ TV ốp gỗ giữa phải
    box(1140, 240, 780, 420, '#0f172a', 10, 14); g.fillStyle = '#38bdf8'; g.fillRect(1168, 268, 724, 364);
    g.fillStyle = 'rgba(255,255,255,.22)'; g.beginPath(); g.moveTo(1220, 268); g.lineTo(1380, 268); g.lineTo(1168, 560); g.closePath(); g.fill();
    box(1060, 790, 940, 210, '#8d6e63', 6, 10);
    cay(2120, 995, 1.05); cay(970, 995, .9);
    san(1015, '#dfc5a8', '#be9b75', 165, 'rgba(92,59,38,.12)');
    g.beginPath(); g.ellipse(1210, 1150, 560, 86, 0, 0, Math.PI * 2); g.fillStyle = 'rgba(255,255,255,.55)'; g.fill();
    return cv;
  }

  if (n === 'proc/phong_bep_hien_dai') {
    // Bếp hiện đại sáng sạch: tủ bếp chữ I màu trắng & gỗ, máy hút mùi, đảo bếp đá marble
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f8fafc'], [1, '#e2e8f0']); g.fillRect(0, 0, BW, 1020);
    // Hệ tủ trên & máy hút mùi
    box(220, 150, 620, 250, '#ffffff', 6, 8); box(1580, 150, 620, 250, '#ffffff', 6, 8);
    box(1020, 0, 380, 360, '#cbd5e1', 6, 8); box(920, 340, 580, 64, '#94a3b8', 6, 8);
    // Mặt bếp dưới & tủ lạnh âm
    box(220, 700, 1980, 315, '#d4a373', 6, 8); box(200, 668, 2020, 38, '#f8fafc', 6, 8);
    // Cửa kính ngoài vườn bên trái
    g.fillStyle = lin(0, 420, 0, 660, [0, '#bae6fd'], [1, '#86efac']); g.fillRect(310, 420, 420, 240); box(310, 420, 420, 240, null, 6);
    [760, 1210, 1660].forEach(lx => denTreo(lx, 110, 150, '#fef08a'));
    san(1015, '#f1f5f9', '#cbd5e1', 175, 'rgba(30,41,59,.10)');
    return cv;
  }

  if (n === 'proc/phong_lam_viec_tai_nha') {
    // Home office ấm áp của creator/developer: bàn gỗ màn hình kép, kệ đèn LED, bảng pegboard & ghế gaming
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#1e293b'], [1, '#0f172a']); g.fillRect(0, 0, BW, 1020);
    // Đèn lục giác LED trên tường
    [[1020, 240, '#38bdf8'], [1140, 240, '#a855f7'], [1260, 240, '#ec4899'], [1380, 240, '#38bdf8']].forEach(([hx, hy, c]) => {
      g.beginPath(); g.arc(hx, hy, 48, 0, Math.PI * 2); g.fillStyle = c; g.globalAlpha = .35; g.fill(); g.globalAlpha = 1; g.lineWidth = 6; g.strokeStyle = c; g.stroke();
    });
    // Cửa sổ đêm bên trái
    citySky(120, 140, 560, 560, 1);
    // Kệ sách + decor bên phải
    box(1760, 180, 520, 790, '#334155', 6, 10);
    [340, 520, 700].forEach(sy => { box(1780, sy, 480, 18, '#fbbf24', 3); box(1820, sy - 76, 48, 76, '#38bdf8', 3, 4); box(1920, sy - 64, 140, 64, '#ec4899', 3, 6); });
    // Màn hình kép trên bàn gỗ phía sau
    box(800, 760, 820, 250, '#78350f', 6, 8); box(770, 735, 880, 34, '#a47148', 6, 8);
    box(860, 520, 320, 196, '#020617', 6, 8); g.fillStyle = '#38bdf8'; g.fillRect(876, 536, 288, 164);
    box(1230, 520, 320, 196, '#020617', 6, 8); g.fillStyle = '#4ade80'; g.fillRect(1246, 536, 288, 164);
    cay(620, 995, .9);
    san(1015, '#334155', '#1e293b', 165, 'rgba(56,189,248,.12)');
    return cv;
  }

  if (n === 'proc/ban_cong_chung_cu_dem') {
    // Ban công chung cư đêm đầy sao & trăng, đèn dây vàng & đường chân trời thành phố
    g.fillStyle = lin(0, 0, 0, 860, [0, '#020617'], [.55, '#0f172a'], [1, '#1e3a8a']); g.fillRect(0, 0, BW, 860);
    g.fillStyle = '#fef08a'; g.beginPath(); g.arc(1820, 210, 84, 0, Math.PI * 2); g.fill();
    for (let i = 0; i < 48; i++) { g.fillStyle = 'rgba(255,255,255,.78)'; g.fillRect((i * 197) % BW, (i * 73) % 340, 4, 4); }
    for (let bx = 0; bx < BW; bx += 120) {
      const bh = 180 + Math.abs(Math.sin(bx * .02)) * 280;
      g.fillStyle = '#0f172a'; g.fillRect(bx, 860 - bh, 102, bh);
      for (let wy = 860 - bh + 22; wy < 820; wy += 34) for (let wx = bx + 12; wx < bx + 90; wx += 24) if ((wx * wy) % 3 === 0) { g.fillStyle = '#fde68a'; g.fillRect(wx, wy, 12, 16); }
    }
    g.fillStyle = '#1e293b'; g.fillRect(0, 740, BW, 24);
    for (let x = 160; x < BW; x += 260) box(x, 764, 18, 250, '#334155', 4);
    g.strokeStyle = '#fbbf24'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 140); g.quadraticCurveTo(1210, 310, BW, 140); g.stroke();
    for (let i = 1; i < 12; i++) { const bx = i * 200; g.fillStyle = '#fef08a'; g.beginPath(); g.arc(bx, 180 + Math.sin(i * .28) * 58, 12, 0, Math.PI * 2); g.fill(); }
    cay(400, 1005, 1.0); cay(2020, 1005, 1.0);
    san(1015, '#475569', '#1e293b', 170, 'rgba(255,255,255,.08)');
    return cv;
  }

  if (n === 'proc/hanh_lang_chung_cu') {
    // Hành lang chung cư sang: cửa gỗ căn hộ hai bên, thảm chạy giữa & đèn áp tường ấm
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f3ede4'], [1, '#dcd1c2']); g.fillRect(0, 0, BW, 1020);
    [220, 1840].forEach(dx => {
      box(dx, 240, 360, 775, '#78350f', 7, 6); box(dx + 40, 290, 280, 320, '#92400e', 4, 4);
      g.fillStyle = '#fbbf24'; g.beginPath(); g.arc(dx + 300, 620, 14, 0, Math.PI * 2); g.fill();
    });
    // Cửa sổ cuối hành lang
    citySky(980, 190, 460, 620, 0);
    [680, 1740].forEach(lx => { box(lx - 24, 340, 48, 96, '#fef08a', 4, 16); });
    san(1015, '#d6c3ad', '#b0987c', 175, 'rgba(69,26,3,.12)');
    g.fillStyle = '#7f1d1d'; g.beginPath(); g.moveTo(960, 1015); g.lineTo(1460, 1015); g.lineTo(1760, BH); g.lineTo(660, BH); g.closePath(); g.fill();
    return cv;
  }

  if (n === 'proc/trong_xe_hoi') {
    // Nội thất ghế sau xe hơi sang trọng nhìn ra đường phố đêm bokeh lung linh
    g.fillStyle = '#0f172a'; g.fillRect(0, 0, BW, 1020);
    // Kính chắn gió rộng & đường đêm mờ
    g.save(); g.beginPath(); g.roundRect(140, 120, 2140, 640, [80, 80, 20, 20]); g.clip();
    g.fillStyle = lin(0, 120, 0, 760, [0, '#020617'], [.55, '#1e293b'], [1, '#334155']); g.fillRect(140, 120, 2140, 640);
    [[340, 440, '#f87171', 56], [620, 410, '#fbbf24', 44], [1180, 470, '#fef08a', 68], [1640, 420, '#38bdf8', 52], [2020, 460, '#fb7185', 60]].forEach(([bx, by, c, r]) => {
      g.fillStyle = c; g.globalAlpha = .42; g.beginPath(); g.arc(bx, by, r, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;
    });
    // Dải đường phố chạy vào giữa & ánh đèn pha
    g.fillStyle = '#334155'; g.beginPath(); g.moveTo(920, 470); g.lineTo(1500, 470); g.lineTo(2220, 760); g.lineTo(200, 760); g.closePath(); g.fill();
    g.strokeStyle = '#fbbf24'; g.lineWidth = 6; g.setLineDash([36, 28]); g.beginPath(); g.moveTo(1210, 480); g.lineTo(1210, 760); g.stroke(); g.setLineDash([]);
    g.restore(); g.beginPath(); g.roundRect(140, 120, 2140, 640, [80, 80, 20, 20]); g.lineWidth = 22; g.strokeStyle = '#18181b'; g.stroke();
    // Khung trần xe & viền cửa da
    box(0, 0, BW, 120, '#18181b', 0); box(0, 760, BW, 260, '#1e1b24', 6);
    // Vô lăng nhẹ phía trước & tựa đầu ghế da nâu sang hai bên
    g.strokeStyle = '#475569'; g.lineWidth = 10; g.beginPath(); g.arc(720, 760, 88, Math.PI, 0); g.stroke();
    [220, 1860].forEach(sx => { box(sx, 670, 340, 340, '#3f2e21', 8, 42); box(sx + 54, 575, 232, 108, '#5c4331', 6, 30); });
    // Sàn xe tối có đường LED ambient xanh tinh tế
    san(1015, '#1f2937', '#09090b', 180, 'rgba(56,189,248,.16)');
    g.fillStyle = '#38bdf8'; g.globalAlpha = .4; g.fillRect(160, 778, 2100, 10); g.globalAlpha = 1;
    return cv;
  }

  if (n === 'proc/san_thuong_hoang_hon') {
    // Sân thượng hoàng hôn rực rỡ: mây hồng cam tím, skyline xa, đèn dây & bàn gỗ nhỏ
    g.fillStyle = lin(0, 0, 0, 860, [0, '#4c1d95'], [.45, '#db2777'], [.78, '#fb923c'], [1, '#fef08a']); g.fillRect(0, 0, BW, 860);
    g.fillStyle = '#fef08a'; g.beginPath(); g.arc(1210, 640, 150, 0, Math.PI * 2); g.fill();
    for (let bx = 0; bx < BW; bx += 135) {
      const bh = 160 + Math.abs(Math.sin(bx * .018)) * 300;
      g.fillStyle = '#1e1b4b'; g.fillRect(bx, 860 - bh, 118, bh);
    }
    box(0, 770, BW, 20, '#1e293b', 4);
    for (let x = 220; x < BW; x += 320) box(x, 790, 18, 225, '#334155', 4);
    cay(380, 1005, 1.0); cay(2040, 1005, 1.0);
    san(1015, '#5b4b5c', '#2e2530', 170, 'rgba(251,146,60,.16)');
    return cv;
  }

  if (n === 'proc/hem_nho_dem') {
    // Hẻm nhỏ đêm kịch tính: tường gạch cũ hai bên, cột đèn đường vàng hắt xuống mặt nhựa ẩm
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#020617'], [1, '#1e293b']); g.fillRect(0, 0, BW, 1020);
    // Tường nhà hẹp hai cánh tạo chiều sâu
    box(0, 80, 560, 940, '#334155', 8); box(1860, 80, 560, 940, '#273449', 8);
    // Cửa sổ sáng vàng lác đác
    [[140, 260], [340, 480], [1980, 280], [2180, 520]].forEach(([wx, wy]) => box(wx, wy, 90, 120, '#fde68a', 5, 4));
    // Cột đèn đường giữa hẻm tỏa sáng vàng ấm
    g.strokeStyle = '#64748b'; g.lineWidth = 14; g.beginPath(); g.moveTo(760, 175); g.lineTo(760, 1015); g.stroke();
    g.fillStyle = 'rgba(254,240,138,.24)'; g.beginPath(); g.moveTo(760, 200); g.lineTo(1160, 1020); g.lineTo(560, 1020); g.closePath(); g.fill();
    box(714, 156, 94, 34, '#fef08a', 4, 8);
    san(1015, '#1e293b', '#09090b', 170, 'rgba(253,224,71,.12)');
    return cv;
  }

  if (n === 'proc/bai_do_xe_ngam') {
    // Tầng hầm đỗ xe ngầm B2: cột bê tông vạch sọc vàng đen, đèn huỳnh quang & dáng xe phía sau
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#1e293b'], [1, '#334155']); g.fillRect(0, 0, BW, 1020);
    // Ống kỹ thuật trần & dải đèn lạnh
    box(0, 62, BW, 28, '#475569', 4);
    [420, 1210, 2000].forEach(lx => box(lx - 170, 96, 340, 24, '#e0f2fe', 3, 8));
    // Hai cột bê tông sọc vàng đen cảnh báo
    [220, 2020].forEach(cx => {
      box(cx, 120, 180, 900, '#64748b', 7);
      for (let sy = 760; sy < 980; sy += 44) box(cx, sy, 180, 22, '#facc15', 2);
    });
    // Hai chiếc xe đỗ mờ hai bên xa
    [[540, '#991b1b'], [1560, '#1e3a8a']].forEach(([vx, vc]) => {
      box(vx, 790, 320, 160, vc, 6, 26); box(vx + 46, 730, 228, 72, '#94a3b8', 5, 22);
      g.fillStyle = '#fef08a'; g.fillRect(vx + 18, 860, 44, 24); g.fillRect(vx + 258, 860, 44, 24);
    });
    san(1015, '#475569', '#1e293b', 180, 'rgba(250,204,21,.22)');
    return cv;
  }

  if (n === 'proc/cong_vien_chieu') {
    // Công viên nắng chiều vàng ấm: hàng cây lá vàng, đường dạo bộ lát đá, ghế gỗ & đèn công viên
    g.fillStyle = lin(0, 0, 0, 820, [0, '#60a5fa'], [.65, '#fde68a'], [1, '#fed7aa']); g.fillRect(0, 0, BW, 820);
    g.fillStyle = '#fef08a'; g.beginPath(); g.arc(1780, 260, 110, 0, Math.PI * 2); g.fill();
    // Hàng cây xanh vàng xen kẽ tự nhiên phía sau
    for (let i = 0; i < 8; i++) {
      const tx = 160 + i * 300, ty = i % 2 ? 430 : 475, tr = i % 2 ? 142 : 122;
      g.fillStyle = '#78350f'; g.fillRect(tx - 18, ty + 60, 36, 990 - ty - 60);
      g.beginPath(); g.arc(tx, ty, tr, 0, Math.PI * 2); g.fillStyle = i % 2 ? '#f59e0b' : '#22c55e'; g.fill(); g.lineWidth = 6; g.strokeStyle = OL; g.stroke();
    }
    // Bãi cỏ xanh & ghế gỗ hai cánh
    g.fillStyle = '#65a30d'; g.fillRect(0, 820, BW, 195);
    [180, 1920].forEach(bx => { box(bx, 850, 320, 110, '#92400e', 6, 8); box(bx - 10, 910, 340, 26, '#b45309', 5, 6); });
    san(1015, '#e7d5be', '#cbb08e', 175, 'rgba(92,59,38,.12)');
    return cv;
  }

  if (n === 'proc/bo_bien_hoang_hon') {
    // Bờ biển hoàng hôn rực rỡ: mặt trời lặn, sóng ánh cam, hai hàng dừa & cát mịn
    g.fillStyle = lin(0, 0, 0, 620, [0, '#4f46e5'], [.5, '#f97316'], [1, '#fef08a']); g.fillRect(0, 0, BW, 620);
    g.fillStyle = '#fef08a'; g.beginPath(); g.arc(1210, 560, 160, 0, Math.PI * 2); g.fill();
    g.fillStyle = lin(0, 620, 0, 980, [0, '#f97316'], [.4, '#0284c7'], [1, '#0ea5e9']); g.fillRect(0, 620, BW, 360);
    for (let i = 0; i < 12; i++) { g.fillStyle = 'rgba(254,240,138,.55)'; g.fillRect(1020 + (i % 4) * 32, 650 + i * 24, 380 - (i % 4) * 64, 12); }
    // Cây dừa nghiêng hai mép
    [[260, 1], [2160, -1]].forEach(([px, d]) => {
      g.strokeStyle = '#78350f'; g.lineWidth = 34; g.beginPath(); g.moveTo(px, 1020); g.quadraticCurveTo(px + d * 60, 680, px + d * 120, 390); g.stroke();
      for (const a of [-120, -50, 40, 110]) { g.strokeStyle = '#15803d'; g.lineWidth = 24; g.beginPath(); g.moveTo(px + d * 120, 390); g.lineTo(px + d * 120 + a * 1.4, 340 + Math.abs(a) * .55); g.stroke(); }
    });
    san(980, '#fde68a', '#eab308', 180, 'rgba(180,83,9,.12)');
    return cv;
  }

  if (n === 'proc/phong_tham_van') {
    // Phòng thẩm vấn / điều tra căng thẳng: tường bê tông xám lạnh, kính một chiều & đèn treo rọi thẳng
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#374151'], [1, '#1f2937']); g.fillRect(0, 0, BW, 1020);
    // Kính một chiều tối phản sáng
    box(660, 210, 1100, 480, '#111827', 12, 8);
    g.fillStyle = 'rgba(255,255,255,.08)'; g.beginPath(); g.moveTo(760, 210); g.lineTo(940, 210); g.lineTo(680, 690); g.lineTo(660, 690); g.closePath(); g.fill();
    // Đèn rọi thẳng ở giữa
    denTreo(1210, 140, 260, '#fef08a');
    // Cửa sắt bên trái
    box(110, 230, 340, 785, '#4b5563', 8, 6); box(180, 340, 200, 120, '#111827', 5);
    // Bàn sắt nhỏ phía sau
    box(860, 770, 700, 235, '#4b5563', 6, 6);
    san(1015, '#374151', '#111827', 180, 'rgba(255,255,255,.08)');
    return cv;
  }

  if (n === 'proc/hanh_lang_toa_an') {
    // Sảnh/Hành lang tòa án cẩm thạch trang nghiêm: cột đá cổ điển, cửa gỗ lớn & cửa sổ vòm cao
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f3ede4'], [1, '#d8cbb8']); g.fillRect(0, 0, BW, 1020);
    [260, 740, 1600, 2080].forEach(cx => { box(cx, 80, 96, 935, '#e7dfd3', 6); box(cx - 18, 60, 132, 36, '#d6c7b2', 5); });
    // Cặp cửa gỗ nặng giữa sảnh
    box(940, 260, 540, 755, '#5c3317', 10, 12);
    box(972, 292, 224, 690, '#783f1d', 5); box(1224, 292, 224, 690, '#783f1d', 5);
    g.fillStyle = '#fbbf24'; g.beginPath(); g.arc(1165, 650, 14, 0, Math.PI * 2); g.arc(1255, 650, 14, 0, Math.PI * 2); g.fill();
    san(1015, '#ede4d8', '#c8b8a2', 180, 'rgba(92,51,23,.14)');
    return cv;
  }

  if (n === 'proc/van_phong_luat_su') {
    // Văn phòng luật sư uy tín: kệ sách luật đầy ắp gỗ gụ, cửa sổ rèm tối & đèn bàn xanh lá cổ điển
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#2c1d16'], [1, '#422c20']); g.fillRect(0, 0, BW, 1020);
    // Kệ sách luật cao 2 bên
    [80, 1780].forEach(bx => {
      box(bx, 130, 560, 880, '#261710', 7, 8);
      const bkC = ['#7f1d1d', '#1e3a8a', '#14532d', '#78350f', '#44403c'];
      for (let r = 0; r < 5; r++) {
        const sy = 180 + r * 155; box(bx + 20, sy + 120, 520, 18, '#5c3a24', 3);
        for (let b = 0; b < 9; b++) box(bx + 32 + b * 54, sy + 20, 42, 100, bkC[(r + b) % 5], 3, 4);
      }
    });
    // Cửa sổ vòm ở giữa & tượng cân công lý vàng
    citySky(820, 120, 780, 620, 0);
    box(860, 770, 700, 235, '#4a2f1d', 7, 8);
    g.fillStyle = '#15803d'; g.fillRect(960, 710, 120, 52);
    cay(730, 995, .95); cay(1690, 995, .95);
    san(1015, '#5c3a24', '#332014', 175, 'rgba(251,191,36,.12)');
    return cv;
  }

  if (n === 'proc/sanh_khach_san') {
    // Sảnh khách sạn 5 sao lộng lẫy: đèn chùm pha lê lớn, cột đá cẩm thạch vàng & cầu thang đôi phía sau
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#fef9c3'], [1, '#e7d5be']); g.fillRect(0, 0, BW, 1020);
    [220, 1980].forEach(cx => { box(cx, 0, 150, 1015, '#f5ebe0', 6); box(cx - 18, 0, 186, 48, '#d4a373', 5); });
    // Cổng vòm trung tâm
    g.beginPath(); g.roundRect(780, 180, 860, 835, [430, 430, 0, 0]); g.fillStyle = '#d6c2a8'; g.fill(); g.lineWidth = 10; g.strokeStyle = '#b48a3e'; g.stroke();
    // Đèn chùm pha lê tỏa sáng rực
    g.save(); g.translate(1210, 140);
    g.fillStyle = 'rgba(254,240,138,.28)'; g.beginPath(); g.arc(0, 40, 260, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#d97706'; g.lineWidth = 8; g.beginPath(); g.ellipse(0, 0, 240, 42, 0, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.ellipse(0, 72, 160, 32, 0, 0, Math.PI * 2); g.stroke();
    g.restore();
    cay(540, 995, 1.05); cay(1880, 995, 1.05);
    san(1015, '#f5efe6', '#cbb69d', 180, 'rgba(180,138,62,.20)');
    return cv;
  }

  if (n === 'proc/phong_khach_san_dem') {
    // Phòng suite khách sạn đêm: cửa sổ thành phố đêm, đầu giường bọc nệm kem & đèn ngủ ấm
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#1e293b'], [1, '#334155']); g.fillRect(0, 0, BW, 1020);
    citySky(1380, 120, 860, 700, 1);
    box(1330, 90, 90, 920, '#cbd5e1', 5, 10); box(2200, 90, 90, 920, '#cbd5e1', 5, 10);
    // Giường lớn đầu giường bọc nệm sang trọng bên trái
    box(180, 420, 980, 390, '#475569', 7, 16);
    box(220, 680, 900, 240, '#f8fafc', 6, 14);
    box(280, 620, 340, 84, '#e2e8f0', 5, 20); box(660, 620, 340, 84, '#e2e8f0', 5, 20);
    // Đèn ngủ vàng hai bên đầu giường
    [120, 1190].forEach(lx => { box(lx, 560, 74, 86, '#fde68a', 5, 10); box(lx + 10, 646, 54, 150, '#1e293b', 5); });
    san(1015, '#4c3e35', '#2a211b', 170, 'rgba(253,224,71,.12)');
    return cv;
  }

  if (n === 'proc/lop_hoc_hien_dai') {
    // Giảng đường / lớp học hiện đại sáng sủa: bảng xanh rộng, cửa sổ nắng & kệ sách góc lớp
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#fefce8'], [1, '#e7e5e4']); g.fillRect(0, 0, BW, 1020);
    box(520, 170, 1380, 560, '#14532d', 12, 12);
    g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 4; g.beginPath(); g.moveTo(620, 310); g.lineTo(1320, 310); g.moveTo(620, 410); g.lineTo(1220, 410); g.stroke();
    g.strokeStyle = '#fde047'; g.lineWidth = 5; g.beginPath(); g.arc(1580, 440, 110, 0, Math.PI * 2); g.stroke();
    // Cửa sổ nắng bên trái
    g.fillStyle = lin(0, 150, 0, 700, [0, '#bae6fd'], [1, '#fef9c3']); g.fillRect(80, 150, 340, 560); box(80, 150, 340, 560, null, 8);
    // Kệ tủ gỗ bên phải
    box(2000, 260, 340, 740, '#a47148', 6, 8);
    for (let r = 0; r < 3; r++) box(2030, 350 + r * 180, 280, 90, ['#3b82f6', '#ef4444', '#f59e0b'][r], 4, 6);
    cay(470, 995, .95);
    san(1015, '#e6ccb2', '#c8a27c', 170, 'rgba(92,59,38,.12)');
    return cv;
  }

  if (n === 'proc/showroom_oto') {
    // Showroom siêu xe hiện đại: sàn gương sáng, dải đèn lục giác trên trần & siêu xe đỏ phía sau
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#f1f5f9'], [1, '#cbd5e1']); g.fillRect(0, 0, BW, 1020);
    citySky(120, 110, 2180, 620, 0);
    // Dải đèn LED showroom bóng trên trần
    [420, 940, 1480, 2000].forEach(lx => box(lx - 180, 58, 360, 24, '#ffffff', 4, 12));
    // Chiếc xe thể thao đỏ bóng nổi bật giữa nền sau
    g.beginPath(); g.moveTo(640, 930); g.lineTo(740, 760); g.lineTo(1060, 700); g.lineTo(1420, 700); g.lineTo(1700, 800); g.lineTo(1820, 930); g.closePath();
    g.fillStyle = '#dc2626'; g.fill(); g.lineWidth = 8; g.strokeStyle = OL; g.stroke();
    g.fillStyle = '#0f172a'; g.beginPath(); g.moveTo(960, 790); g.lineTo(1090, 720); g.lineTo(1380, 720); g.lineTo(1540, 790); g.closePath(); g.fill();
    [880, 1580].forEach(wx => { g.beginPath(); g.arc(wx, 940, 86, 0, Math.PI * 2); g.fillStyle = '#18181b'; g.fill(); g.lineWidth = 8; g.strokeStyle = OL; g.stroke(); g.beginPath(); g.arc(wx, 940, 44, 0, Math.PI * 2); g.fillStyle = '#cbd5e1'; g.fill(); });
    san(1015, '#e2e8f0', '#94a3b8', 180, 'rgba(15,23,42,.12)');
    return cv;
  }

  if (n === 'proc/nha_sach_hien_dai') {
    // Nhà sách / thư viện hiện đại ấm cúng: kệ sách vòm gỗ cao & đèn thả đọc sách vàng ấm
    g.fillStyle = lin(0, 0, 0, 1020, [0, '#faf5ee'], [1, '#e8dccb']); g.fillRect(0, 0, BW, 1020);
    const bkC = ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#0f766e'];
    [100, 620, 1440, 1960].forEach(bx => {
      box(bx, 180, 360, 830, '#6c4228', 7, 10);
      for (let r = 0; r < 4; r++) {
        const sy = 240 + r * 185; box(bx + 18, sy + 130, 324, 18, '#4a2c16', 3);
        for (let b = 0; b < 6; b++) box(bx + 26 + b * 51, sy + 20, 40, 110, bkC[(r + b) % 6], 3, 4);
      }
    });
    // Cửa sổ vòm tròn ở giữa trên cao
    g.beginPath(); g.arc(1210, 320, 130, 0, Math.PI * 2); g.fillStyle = '#bae6fd'; g.fill(); g.lineWidth = 10; g.strokeStyle = '#6c4228'; g.stroke();
    [1210].forEach(lx => denTreo(lx, 110, 190, '#fde68a'));
    cay(520, 995, .95); cay(1900, 995, .95);
    san(1015, '#d6b48e', '#b08968', 165, 'rgba(92,59,38,.12)');
    return cv;
  }

  if (n.startsWith('proc/') && window.VP_SCENES && window.VP_SCENES.has(n)) {
    const vpCv = window.VP_SCENES.render(n, BW, BH);
    if (vpCv) return vpCv;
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
async function nap(kb) { await document.fonts.load('900 40px T', 'Ắ'); for (const c of kb.canh) { if (LEGACY_REDIRECT[c.nen]) c.nen = LEGACY_REDIRECT[c.nen]; } if (typeof TL !== 'undefined' && TL && Array.isArray(TL.cu)) { for (const cu of TL.cu) { if (LEGACY_REDIRECT[cu.nen]) cu.nen = LEGACY_REDIRECT[cu.nen]; } } for (const n of new Set(kb.canh.map(c => c.nen))) { if (ANH[n]) continue; let raw; if (n.startsWith('proc/')) { raw = veNenProc(n); } else { try { const i = new Image(); i.src = DUONG(n); await i.decode(); raw = i; } catch (e) { raw = veNenProc(n); } } paintFinishBg(raw, n); } }
