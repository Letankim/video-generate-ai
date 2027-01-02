/* MÁY DIỄN NGƯỜI QUE – AI Video Studio Pro.
   Một file dùng chung cho máy dựng video (GitHub) và xem trước trên trang web.
   KC.parse(chữ) -> kịch bản; KC.build(kịch bản, độ dài lời) -> dòng thời gian; KC.draw(g, dòng thời gian, giây). */
(function () {
'use strict';
const INK = '#1f1b1a', PAPER = '#faf7f0', RED = '#d8432b', GREEN = '#1f7a4a', YEL = '#f5b82e', BLUE = '#3b7fb5';
const W = 1080, H = 1920, PY = 250, PH = 1350, WW = 2420, WH = 1351;
let FT = '"KC Chu", Montserrat, Inter, Arial, sans-serif';

/* ================= tiện ích ================= */
const bo = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase();
const boThe = s => String(s || '').replace(/\[[^\]\n]{1,48}\]/g, ' ').replace(/\s+([,.;:!?…])/g, '$1').replace(/\s+/g, ' ').trim();
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ez = x => { x = cl(x); return x * x * (3 - 2 * x); };
const back = x => { x = cl(x); const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const mix = (a, b, k) => Array.isArray(a) ? a.map((v, i) => mix(v, b[i], k)) : a + (b - a) * k;
const hash = s => { let h = 7; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h; };
const nhanCua = (o, ten) => { if (!o || !ten) return ''; const b = bo(ten).trim(); for (const k in o) if (bo(k).trim() === b) return o[k]; return ''; };
const has = (t, w) => new RegExp('(^|[^a-z0-9])(' + w + ')(?![a-z0-9])').test(t);

/* ================= BỐI CẢNH ================= */
// fx: giữa sân khấu, gy: mặt đất, s: cỡ người, tint: ánh sáng phủ lên người, amb: tiếng nền
const NEN = {
  nha_que: { ten: 'Sân nhà quê', k: 'nhà quê|sân nhà|quê nhà|ở nhà|về nhà|ở quê|gia đình|bố mẹ|làm ruộng|giấc mơ', fx: 1120, gy: 1225, s: 1.5, amb: 'que' },
  nha_que_tet: { ten: 'Nhà quê ngày Tết', k: 'tết|giao thừa|năm mới|hoa đào', fx: 960, gy: 1235, s: 1.5, amb: 'que' },
  san_khau: { ten: 'Sân khấu tối', k: 'sân khấu|sân khấu tối|ánh đèn sân khấu|đèn rọi', fx: 1210, gy: 1180, s: 1.5, amb: 'phong' },
  lang_que: { ten: 'Cổng làng chiều', k: 'đầu ngõ|cổng làng|làng quê|cánh đồng|đường làng|làng|rời quê|lên đường|lời nhắn gửi', fx: 1180, gy: 1225, s: 1.45, tint: 'rgba(255,170,60,.10)', amb: 'que' },
  phong_khach: { ten: 'Phòng khách nhà mình', k: 'phòng khách|mâm cơm|bữa cơm|trong nhà|cơm tối|gian nhà|tủ cũ|chiếc tủ|mở tủ|dành dụm', fx: 900, gy: 1290, s: 1.55, tint: 'rgba(255,170,70,.12)', amb: 'phong' },
  phong_ngu: { ten: 'Phòng ngủ đêm', k: 'phòng ngủ|nửa đêm|mất ngủ|đêm khuya', fx: 1150, gy: 1300, s: 1.5, tint: 'rgba(40,80,170,.22)', amb: 'dem' },
  ky_tuc_xa: { ten: 'Ký túc xá', k: 'ký túc xá|ký túc|kí túc xá|ktx|phòng trọ|cùng phòng|giường tầng|đồng lương|tháng lương|tiền lương|cuộc điện thoại|gọi điện', fx: 1240, gy: 1285, s: 1.5, tint: 'rgba(255,190,100,.08)', amb: 'phong' },
  xom_tro: { ten: 'Xóm trọ', k: 'xóm trọ|khu trọ|dãy trọ', fx: 1330, gy: 1260, s: 1.45, tint: 'rgba(255,170,70,.10)', amb: 'pho' },
  van_phong: { file: 'van_phong_trong', ten: 'Văn phòng tư vấn', k: 'trung tâm|văn phòng|tư vấn|nộp tiền|đặt cọc|hợp đồng|hồ sơ|công ty', fx: 1700, gy: 1255, s: 1.5, amb: 'phong' },
  xuong_dai_loan: { ten: 'Xưởng sản xuất Việt Nam', k: 'xưởng|nhà máy|công xưởng|tăng ca|tan ca|ca đêm|làm thêm|đi làm', fx: 1180, gy: 1265, s: 1.5, tint: 'rgba(50,90,90,.22)', amb: 'xuong' },
  xuong_nhat: { ten: 'Dây chuyền lắp ráp Việt Nam', k: 'xưởng lắp ráp|lắp ráp|dây chuyền|cơ khí', fx: 1230, gy: 1275, s: 1.5, tint: 'rgba(40,70,100,.24)', amb: 'xuong' },
  benh_vien: { ten: 'Bệnh viện', k: 'bệnh viện|nhập viện|bác sĩ|phòng khám', fx: 1760, gy: 1270, s: 1.5, tint: 'rgba(90,190,180,.10)', amb: 'phong' },
  bo_song: { file: 'bo_ke_ngang', ten: 'Bờ sông đêm', k: 'bờ sông|bờ kè|bờ hồ|bờ biển|một mình trong đêm', fx: 1050, gy: 1225, s: 1.5, tint: 'rgba(40,60,140,.30)', amb: 'dem' },
  quan_an: { file: 'quan_nhau', ten: 'Quán ăn vỉa hè', k: 'quán nhậu|vỉa hè|quán ăn việt|quán cóc', fx: 900, gy: 1320, s: 1.5, tint: 'rgba(80,50,120,.20)', amb: 'pho' },
  nha_kho: { file: 'kho_hang', ten: 'Nhà kho', k: 'nhà kho|kho hàng|bốc vác', fx: 1150, gy: 1310, s: 1.5, tint: 'rgba(50,40,40,.28)', amb: 'xuong' },
  // vẽ bằng code
  san_bay: { ve: 1, ten: 'Sân bay', k: 'sân bay|ra sân bay|tiễn đi|ngày đi|cất cánh|ngày bay', fx: 1210, gy: 1240, s: 1.5, amb: 'san_bay' },
  may_bay: { ve: 1, ten: 'Bầu trời, máy bay', k: 'máy bay|chuyến bay|bầu trời|bay qua|trên máy bay', fx: 1210, gy: 1700, s: 1.5, amb: 'may_bay' },
  cua_hang: { ve: 1, ten: 'Cửa hàng tiện lợi', k: 'cửa hàng tiện lợi|cửa hàng|mua đồ|siêu thị|tiện lợi', fx: 1150, gy: 1250, s: 1.5, amb: 'phong' },
  lop_hoc: { ve: 1, ten: 'Lớp học', k: 'lớp học|giảng đường|trường học|đến trường|lên lớp|thầy giáo|cô giáo|học tiếng|đại học', fx: 1180, gy: 1250, s: 1.5, amb: 'phong' },
  pho_dai: { ve: 1, ten: 'Phố đêm Việt Nam', k: 'phố đêm việt nam|phố đêm|chợ đêm|đất khách|xứ người', fx: 1210, gy: 1245, s: 1.5, tint: 'rgba(70,50,140,.08)', amb: 'pho' },
  pho_viet: { ve: 1, ten: 'Phố Việt Nam', k: 'phố|phố xá|phố phường|đường phố|ngoài phố|ra phố|góc phố|con phố|dãy phố|mặt phố|thành phố|ngoài đường|ngõ|ngõ phố|ngõ nhỏ|con ngõ|trong ngõ|hà nội|sài gòn|hải phòng', fx: 1210, gy: 1245, s: 1.5, tint: 'rgba(255,190,120,.06)', amb: 'pho' },
  cho: { ve: 1, ten: 'Chợ dân sinh', k: 'chợ|chợ dân sinh|chợ cóc|chợ phiên|chợ quê|sạp chợ|hàng chợ|ra chợ|đi chợ|ngoài chợ|trong chợ|bán hàng ở chợ|bán rau', fx: 1210, gy: 1245, s: 1.5, tint: 'rgba(255,190,120,.05)', amb: 'pho' },
  cong_truong: { ve: 1, ten: 'Công trường', k: 'công trường|công trình|xây dựng|phụ hồ|làm hồ|thợ xây|thợ hồ|giàn giáo|đổ bê tông|khuân gạch', fx: 1210, gy: 1245, s: 1.5, tint: 'rgba(255,200,120,.05)', amb: 'xuong' },
  tra_da: { ve: 1, ten: 'Quán trà đá', k: 'quán trà đá|trà đá|hàng nước|quán nước|quán nước vỉa hè|hàng trà đá|ghế nhựa|gốc cây', fx: 1210, gy: 1245, s: 1.5, tint: 'rgba(255,190,120,.06)', amb: 'pho' },
  bep_quan: { ve: 1, ten: 'Bếp quán ăn', k: 'bếp quán ăn|bếp|rửa bát|rửa chén|nhà hàng|quán ăn|phụ bếp', fx: 1150, gy: 1260, s: 1.5, amb: 'bep' },
  // Các bối cảnh tương thích ngược (100% hiển thị cảnh Việt Nam thuần túy)
  han_pho_dem: { moi: 1, an: 1, gan: 'pho_dai', ten: 'Phố đêm Việt Nam', k: 'phố đêm thành phố|phố mua sắm đêm', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'dem', den: 1 }] },
  han_pho_ngay: { moi: 1, an: 1, gan: 'pho_viet', ten: 'Phố Việt Nam ban ngày', k: 'phố ban ngày|đường phố ban ngày', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'ngay', xe: 1 }] },
  han_ngo_doc: { moi: 1, an: 1, gan: 'pho_viet', ten: 'Ngõ nhỏ Việt Nam', k: 'ngõ dốc|con ngõ nhỏ', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'ngay', xe: 1 }] },
  han_cho: { moi: 1, an: 1, gan: 'cho', ten: 'Chợ truyền thống Việt Nam', k: 'chợ truyền thống', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'ngay' }] },
  han_phong_tro: { moi: 1, an: 1, gan: 'ky_tuc_xa', ten: 'Phòng trọ sinh viên', k: 'phòng thuê nhỏ', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'dem' }] },
  han_ky_tuc_xa: { moi: 1, an: 1, gan: 'ky_tuc_xa', ten: 'Ký túc xá sinh viên', k: 'phòng ký túc xá', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay' }] },
  han_goshiwon: { moi: 1, an: 1, gan: 'ky_tuc_xa', ten: 'Phòng trọ nhỏ', k: 'phòng siêu nhỏ|phòng bé xíu', fx: 1308, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay' }] },
  han_san_thuong: { moi: 1, an: 1, gan: 'pho_dai', ten: 'Sân thượng đêm Việt Nam', k: 'sân thượng đêm|phòng tầng thượng|phòng áp mái', fx: 1210, gy: 1250, s: 1.5, amb: 'dem', tam: ['canh', { troi: 'dem', lop: ['pho', 'lancan'] }] },
  han_cong_dai_hoc: { moi: 1, an: 1, gan: 'lop_hoc', ten: 'Cổng trường đại học', k: 'cổng trường đại học', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'ngay', lop: ['truong', 'cong', 'cay'], chu: 'ĐẠI HỌC' }] },
  han_san_truong: { moi: 1, an: 1, gan: 'lop_hoc', ten: 'Sân trường mùa xuân', k: 'sân trường hoa đào|sân trường đại học', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'ngay', lop: ['truong', 'cay', 'gheda'] }] },
  han_lop_hoc: { moi: 1, an: 1, gan: 'lop_hoc', ten: 'Lớp học sáng', k: 'lớp học sáng', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay' }] },
  han_thu_vien: { moi: 1, an: 1, gan: 'lop_hoc', ten: 'Thư viện Việt Nam', k: 'thư viện lớn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay', bien: 'THƯ VIỆN', do: [['tuSach', 60], ['tuSach', 500], ['ban', 1560]] }] },
  han_san_ga: { moi: 1, an: 1, gan: 'san_bay', ten: 'Ga tàu điện Metro', k: 'ga tàu điện ngầm|sân ga metro', fx: 1210, gy: 1250, s: 1.5, amb: 'san_bay', tam: ['tau', { chu: 'GA BẾN THÀNH' }] },
  han_tau_dien: { moi: 1, an: 1, gan: 'san_bay', ten: 'Tàu điện Metro', k: 'trong tàu metro', fx: 1210, gy: 1260, s: 1.5, amb: 'san_bay', tam: ['tau', { chu: 'GA BẾN THÀNH' }] },
  han_tram_xe_buyt: { moi: 1, an: 1, gan: 'pho_viet', ten: 'Trạm xe buýt', k: 'chờ xe buýt', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'chieu', lop: ['pho', 'cay', 'gheda'] }] },
  han_san_bay: { moi: 1, an: 1, gan: 'san_bay', ten: 'Sân bay Việt Nam', k: 'sân bay quốc tế', fx: 1210, gy: 1250, s: 1.5, amb: 'san_bay', tam: ['phong', { bien: 'SÂN BAY', do: [['gheHang', 780]] }] },
  han_cua_hang: { moi: 1, an: 1, gan: 'cua_hang', ten: 'Cửa hàng tiện lợi 24H', k: 'cửa hàng tiện lợi đêm', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'dem', bien: 'TIỆN LỢI 24H' }] },
  han_quan_thit: { moi: 1, an: 1, gan: 'bep_quan', ten: 'Quán nướng Việt Nam', k: 'quán thịt nướng|quán nướng', fx: 1210, gy: 1250, s: 1.5, amb: 'bep', tam: ['phong', { troi: 'ngay', bien: 'QUÁN NƯỚNG VIỆT', do: [['banAn', 60], ['banAn', 1560]] }] },
  han_leu_an_dem: { moi: 1, an: 1, gan: 'pho_dai', ten: 'Quán vỉa hè đêm', k: 'quán ăn khuya|quán bạt đêm', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'dem', quay: 1 }] },
  han_bep_quan: { moi: 1, an: 1, gan: 'bep_quan', ten: 'Bếp quán ăn Việt', k: 'bếp quán ăn', fx: 1210, gy: 1250, s: 1.5, amb: 'bep', tam: ['phong', { troi: 'ngay' }] },
  han_xuong: { moi: 1, an: 1, gan: 'xuong_dai_loan', ten: 'Nhà máy sản xuất', k: 'nhà máy sản xuất', fx: 1210, gy: 1250, s: 1.5, amb: 'xuong', tam: ['phong', { troi: 'ngay', bien: 'AN TOÀN LAO ĐỘNG' }] },
  han_nha_kinh: { moi: 1, an: 1, gan: 'cho', ten: 'Nhà kính trồng rau Đà Lạt', k: 'nhà kính trồng dâu|nhà kính|vườn dâu', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'ngay', lop: ['cay'] }] },
  han_kho_hang: { moi: 1, an: 1, gan: 'nha_kho', ten: 'Kho hàng Việt Nam', k: 'kho giao hàng', fx: 1210, gy: 1250, s: 1.5, amb: 'xuong', tam: ['phong', { troi: 'dem', bien: 'KHO HÀNG', do: [['thung', 60], ['thung', 1420]] }] },
  han_cong_truong: { moi: 1, an: 1, gan: 'cong_truong', ten: 'Công trường xây dựng', k: 'công trường lớn', fx: 1210, gy: 1250, s: 1.5, amb: 'xuong', tam: ['phong', { troi: 'ngay' }] },
  han_pho_tuyet: { moi: 1, an: 1, gan: 'pho_dai', ten: 'Phố mùa đông', k: 'phố mùa đông', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'dem' }] },
  han_song: { moi: 1, an: 1, gan: 'bo_song', ten: 'Bờ sông chiều', k: 'công viên bờ sông', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'chieu', lop: ['bien', 'cay'] }] },
  han_cung_dien: { moi: 1, an: 1, gan: 'cho', ten: 'Chùa cổ Việt Nam', k: 'đình chùa cổ', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'ngay', lop: ['chua'] }] },
  han_lang_co: { moi: 1, an: 1, gan: 'pho_viet', ten: 'Làng cổ Việt Nam', k: 'làng cổ|nhà cổ', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'ngay', lop: ['chua', 'cay'] }] },
  han_di_tru: { moi: 1, an: 1, gan: 'cua_hang', ten: 'Sảnh hành chính công', k: 'cục xuất nhập cảnh|làm giấy tờ', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay', bien: 'HÀNH CHÍNH CÔNG', mauBien: '#b91c1c' }] },
  han_ngan_hang: { moi: 1, an: 1, gan: 'cua_hang', ten: 'Ngân hàng Việt Nam', k: 'ngân hàng lớn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay', bien: 'NGÂN HÀNG', mauBien: '#1e3a8a' }] },
  han_benh_vien: { moi: 1, an: 1, gan: 'benh_vien', ten: 'Bệnh viện Việt Nam', k: 'bệnh viện lớn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'ngay' }] },
  han_tiem_giat: { moi: 1, an: 1, gan: 'cua_hang', ten: 'Tiệm giặt sấy Việt Nam', k: 'tiệm giặt sấy', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'dem', bien: 'GIẶT SẤY 24H' }] },
  // nơi mới của kiểu phim (100% Việt Nam, không chứa chữ Trung/Hàn/Nhật)
  cho_dem: { moi: 1, gan: 'pho_dai', ten: 'Chợ đêm Việt Nam', k: 'chợ đêm việt nam|chợ đêm|dạo chợ đêm', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tint: 'rgba(255,140,60,.10)', tam: ['pho', { troi: 'dem', den: 1, quay: 1, bien: ['CHỢ ĐÊM', 'PHỞ BÒ', 'TRÀ SỮA', 'BÚN CHẢ', 'ĂN VẶT'] }] },
  pho_dai_ngay: { moi: 1, gan: 'pho_viet', ten: 'Phố Việt Nam ban ngày', k: 'phố ban ngày|đường phố việt nam', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'ngay', xe: 1 }] },
  ngo_dai: { moi: 1, gan: 'pho_viet', ten: 'Con hẻm Việt Nam', k: 'con hẻm|ngõ nhỏ việt nam|hẻm nhỏ', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'chieu', xe: 1, nghe: 1, bien: ['ĂN SÁNG', 'GIẶT LÀ', 'PHỞ BÒ'] }] },
  dai_bac_101: { moi: 1, gan: 'pho_dai', ten: 'Trung tâm thành phố', k: 'trung tâm thành phố|tòa nhà cao tầng|landmark|quận 1', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'chieu', thap: 1 }] },
  pho_mua_bao: { moi: 1, gan: 'pho_dai', ten: 'Phố ngày mưa bão', k: 'ngày bão|mưa bão|bão về|phố mưa', fx: 1210, gy: 1250, s: 1.5, amb: 'mua', tam: ['pho', { troi: 'mua', rem: 0, nghe: 1 }] },
  ga_dai_bac: { moi: 1, gan: 'san_bay', ten: 'Sảnh ga tàu', k: 'ga hà nội|sảnh ga|nhà ga|ga tàu', fx: 1210, gy: 1250, s: 1.5, amb: 'san_bay', tam: ['phong', { tuong: '#d8dedb', tuong2: '#b9c4c2', san: '#c9ccc6', san2: '#9aa09c', bien: 'GA HÀ NỘI', mauBien: '#22305c', cua: [160, 1740], do: [['gheHang', 780]] }] },
  san_ga: { moi: 1, gan: 'san_bay', ten: 'Sân ga Metro', k: 'sân ga|chờ tàu|lên tàu|ga metro', fx: 1000, gy: 1250, s: 1.5, amb: 'san_bay', tam: ['tau', { chu: 'SÂN GA 2' }] },
  tau_dien: { moi: 1, gan: 'san_bay', ten: 'Trong tàu điện Metro', k: 'trong tàu điện|tàu điện ngầm|tàu điện|trên tàu|metro', fx: 1210, gy: 1260, s: 1.5, amb: 'san_bay', tam: ['tau', { chu: 'GA BẾN THÀNH' }] },
  tau_dem: { moi: 1, gan: 'san_bay', ten: 'Chuyến tàu đêm', k: 'chuyến tàu đêm|tàu đêm|chuyến tàu cuối', fx: 1210, gy: 1260, s: 1.5, amb: 'san_bay', tint: 'rgba(60,70,130,.14)', tam: ['tau', { troi: 'dem', chu: 'CHUYẾN TÀU ĐÊM' }] },
  xe_buyt: { moi: 1, gan: 'san_bay', ten: 'Trong xe buýt', k: 'trong xe buýt|trên xe buýt|xe buýt', fx: 1210, gy: 1260, s: 1.5, amb: 'san_bay', tam: ['tau', { ghe: '#3f8f6b', ghe2: '#2f6b57', chu: 'TRẠM TỚI: ĐẠI HỌC' }] },
  tram_xe_buyt: { moi: 1, gan: 'pho_viet', ten: 'Trạm xe buýt', k: 'trạm xe buýt|bến xe buýt|chờ xe buýt|đợi xe buýt', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'chieu', lop: ['pho', 'cay', 'gheda'] }] },
  cong_dai_hoc: { moi: 1, gan: 'lop_hoc', ten: 'Cổng trường đại học', k: 'cổng trường đại học|cổng trường|trước cổng trường|trường đại học', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'ngay', lop: ['truong', 'cong', 'cay'], chu: 'ĐẠI HỌC' }] },
  san_truong: { moi: 1, gan: 'lop_hoc', ten: 'Sân trường đại học', k: 'sân trường|khuôn viên trường|khuôn viên', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'ngay', lop: ['truong', 'cay', 'gheda'] }] },
  thu_vien: { moi: 1, gan: 'lop_hoc', ten: 'Thư viện', k: 'thư viện', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#dcd2b8', bien: 'THƯ VIỆN', do: [['tuSach', 60], ['tuSach', 500], ['ban', 1560]], cua: [1060] }] },
  can_tin: { moi: 1, gan: 'bep_quan', ten: 'Căn tin trường', k: 'căn tin|nhà ăn|canteen', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#dfe6d4', tuong2: '#c4d0b6', bien: 'CĂNG TIN', mauBien: '#b0482f', do: [['banAn', 60], ['banAn', 1560]] }] },
  hanh_lang_ktx: { moi: 1, gan: 'ky_tuc_xa', ten: 'Hành lang ký túc xá', k: 'hành lang ký túc|hành lang', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#cfd8d2', tuong2: '#b4c1ba', troi: 'dem', cua: [200, 1700], bien: 'KÝ TÚC XÁ 3F' }] },
  phong_tro_dai: { moi: 1, hinhDem: 1, gan: 'ky_tuc_xa', ten: 'Phòng trọ sinh viên', k: 'phòng trọ sinh viên|phòng thuê|căn phòng thuê|phòng trọ nhỏ', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { troi: 'dem', tuong: '#d9c6a4', do: [['giuong', 90], ['tuLanh', 2080], ['ban', 1560]] }] },
  tiem_giat: { moi: 1, gan: 'cua_hang', ten: 'Tiệm giặt sấy 24H', k: 'tiệm giặt|giặt tự động|máy giặt|giặt sấy', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#d5e6ea', tuong2: '#b8d0d6', san: '#c4cfd2', san2: '#98a7ab', bien: 'GIẶT SẤY 24H', mauBien: '#2f7f8f', cua: [1660], do: [['mayGiat', 60], ['mayGiat', 860]] }] },
  quan_tra_sua: { moi: 1, gan: 'cua_hang', ten: 'Quán trà sữa Việt Nam', k: 'quán trà sữa|tiệm trà sữa|bán trà sữa|trà sữa', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#f0dcc0', tuong2: '#dcc09a', bien: 'TRÀ SỮA · TRÀ ĐÀO', mauBien: '#0f766e', do: [['quay', 60], ['quay', 1560]] }] },
  quan_an_dai: { moi: 1, gan: 'bep_quan', ten: 'Quán phở Việt Nam', k: 'quán phở|quán bún|quán ăn việt|quán mì bò|quán cơm', fx: 1210, gy: 1250, s: 1.5, amb: 'bep', tam: ['phong', { tuong: '#e6c79a', tuong2: '#c99f6c', bien: 'PHỞ BÒ · CƠM TẤM', mauBien: '#b0482f', do: [['banAn', 60], ['banAn', 1560]] }] },
  xuong_thuc_pham: { moi: 1, gan: 'bep_quan', ten: 'Xưởng thực phẩm', k: 'xưởng thực phẩm|xưởng bánh|xưởng chế biến|xưởng cơm hộp', fx: 1210, gy: 1260, s: 1.5, amb: 'xuong', tam: ['phong', { tuong: '#dbe6e6', tuong2: '#b7c9ca', san: '#b9c4c4', san2: '#8c999a', cua: [], bien: 'XƯỞNG THỰC PHẨM', do: [['bangChuyen', 40], ['bangChuyen', 1400]] }] },
  kho_dong_hang: { moi: 1, gan: 'bep_quan', ten: 'Kho đóng hàng', k: 'kho đóng hàng|kho giao hàng|kho logistics|phân loại hàng', fx: 1210, gy: 1260, s: 1.5, amb: 'xuong', tam: ['phong', { tuong: '#b9b7a8', tuong2: '#97968a', san: '#9c988c', san2: '#74716a', cua: [], bien: 'KHO GIAO HÀNG', mauBien: '#22305c', do: [['thung', 60], ['thung', 560], ['thung', 1420], ['thung', 1900]] }] },
  nong_trai: { moi: 1, gan: 'nha_que', ten: 'Nông trại xanh Việt Nam', k: 'nông trại|vườn rau|trang trại|hái rau', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'ngay', lop: ['nui', 'che'] }] },
  doi_che: { moi: 1, gan: 'nha_que', ten: 'Đồi chè Đà Lạt / Tây Nguyên', k: 'đồi chè|đà lạt|tây nguyên|vùng núi|lên núi', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'chieu', lop: ['nui', 'che'] }] },
  den_dai: { moi: 1, gan: 'cho', ten: 'Chùa cổ Việt Nam', k: 'đền chùa|ngôi chùa|ngôi đền|đi chùa|miếu', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'chieu', lop: ['chua'] }] },
  bien_dai: { moi: 1, gan: 'cho', ten: 'Bờ biển Việt Nam', k: 'bờ biển|bãi biển|ra biển|ngắm biển', fx: 1210, gy: 1260, s: 1.5, amb: 'que', tam: ['canh', { troi: 'chieu', lop: ['bien'], dat: ['#ecd9a6', '#cfb37a'] }] },
  thap_phan: { moi: 1, gan: 'pho_dai', ten: 'Phố cổ Hội An', k: 'hội an|phố cổ hội an|thả đèn lồng|phố cổ', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tint: 'rgba(255,140,60,.12)', tam: ['pho', { troi: 'dem', den: 1, bien: ['HỘI AN', 'ĐÈN LỒNG', 'PHỐ CỔ'] }] },
  san_thuong: { moi: 1, gan: 'pho_dai', ten: 'Sân thượng đêm', k: 'sân thượng|tầng thượng', fx: 1210, gy: 1250, s: 1.5, amb: 'dem', tam: ['canh', { troi: 'dem', lop: ['pho', 'lancan'] }] },
  cau_vuot: { moi: 1, gan: 'pho_dai', ten: 'Cầu vượt đêm', k: 'cầu vượt|trên cầu', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['canh', { troi: 'dem', lop: ['pho', 'lancan'] }] },
  cong_vien: { moi: 1, gan: 'nha_que', ten: 'Công viên', k: 'công viên|ghế đá', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'ngay', lop: ['pho', 'cay', 'gheda'], dat: ['#a9bf7a', '#7f9a55'] }] },
  buu_dien: { moi: 1, gan: 'cua_hang', ten: 'Bưu điện', k: 'bưu điện|gửi hàng về|gửi đồ về', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#d9e4d2', tuong2: '#bccbb4', bien: 'BƯU ĐIỆN', mauBien: '#2f8f5f', do: [['quay', 40], ['thung', 1740]] }] },
  ngan_hang: { moi: 1, gan: 'cua_hang', ten: 'Ngân hàng', k: 'ngân hàng|mở tài khoản|chuyển khoản tại quầy', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#dfe3e6', tuong2: '#c2cace', bien: 'NGÂN HÀNG', mauBien: '#22305c', do: [['quay', 40], ['gheHang', 1500]] }] },
  so_di_dan: { moi: 1, gan: 'cua_hang', ten: 'Sảnh hành chính công', k: 'sảnh hành chính|thẻ cư trú|làm giấy tờ|cơ quan hành chính', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { bien: 'HÀNH CHÍNH CÔNG', mauBien: '#b91c1c', do: [['quay', 40], ['gheHang', 1500]] }] },
  dai_su_quan: { moi: 1, gan: 'cua_hang', ten: 'Phòng phỏng vấn', k: 'phỏng vấn|phòng phỏng vấn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#e4dcc8', bien: 'PHÒNG PHỎNG VẤN', mauBien: '#22305c', do: [['quay', 60], ['gheHang', 1500]] }] },
  lop_tieng_viet: { moi: 1, gan: 'lop_hoc', ten: 'Lớp học ngoại ngữ', k: 'lớp ngoại ngữ|trung tâm tiếng|lớp tiếng', fx: 1210, gy: 1250, s: 1.5, amb: 'phong', tam: ['phong', { tuong: '#d9e6c9', tuong2: '#bccfa8', cua: [1760], do: [['bang', 800], ['ban', 90], ['ban', 1700]] }] },
  truong_cap3: { moi: 1, gan: 'lop_hoc', ten: 'Trường cấp ba', k: 'trường cấp ba|trường cấp 3|trường làng|lễ tốt nghiệp cấp ba', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'ngay', lop: ['truong', 'cay'], chu: 'TRƯỜNG THPT' }] },
  bep_nha: { moi: 1, gan: 'nha_que', ten: 'Bếp nhà quê', k: 'bếp nhà quê|bếp nhà|gian bếp|trong bếp nhà', fx: 1210, gy: 1250, s: 1.5, amb: 'bep', tam: ['phong', { tuong: '#d8b98a', tuong2: '#b08a5c', san: '#a8765a', san2: '#7c5442', cua: [900], do: [['bepNha', 1530], ['tuLanh', 40], ['khungAnh', 520]] }] },
  ruong_lua: { moi: 1, gan: 'nha_que', ten: 'Ruộng lúa', k: 'ruộng lúa|đồng lúa|ngoài đồng|ngoài ruộng|gặt lúa', fx: 1210, gy: 1250, s: 1.5, amb: 'que', tam: ['canh', { troi: 'chieu', lop: ['nui', 'lua'] }] },
  ben_xe: { moi: 1, gan: 'pho_viet', ten: 'Bến xe khách', k: 'bến xe khách|bến xe|xe khách|lên xe ra hà nội', fx: 1210, gy: 1250, s: 1.5, amb: 'pho', tam: ['pho', { troi: 'ngay', rem: 1, nghe: 1, bien: ['BẾN', 'PHỞ', 'VÉ'] }] },
  // Thương mại, công nghệ & đời sống hiện đại (12 bối cảnh mới)
  van_phong_hien_dai: { ve: 1, ten: 'Văn phòng hiện đại / Startup', k: 'văn phòng hiện đại|startup|công ty công nghệ|làm việc nhóm|văn phòng mở|workspace', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  studio_quay_phim: { ve: 1, ten: 'Studio quay phim / Podcast', k: 'studio|phòng thu|quay phim|podcast|ghi hình|máy quay', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  quan_ca_phe_hien_dai: { ve: 1, ten: 'Quán cà phê hiện đại', k: 'quán cà phê|cà phê|coffee|cafe|tiệm cà phê|hẹn gặp cà phê', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  san_giao_dich: { ve: 1, ten: 'Sàn giao dịch / Tài chính', k: 'sàn giao dịch|chứng khoán|tài chính|cổ phiếu|tiền ảo|đầu tư|biểu đồ nến', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_hop_lon: { ve: 1, ten: 'Phòng họp hội đồng / Thuyết trình', k: 'phòng họp|hội đồng|họp công ty|pitching|gọi vốn|ban giám đốc', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_gym: { ve: 1, ten: 'Phòng gym / Tập luyện', k: 'phòng gym|gym|tập tạ|fitness|thể hình|tập luyện|chạy bộ', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  nha_hang_sang: { ve: 1, ten: 'Nhà hàng sang trọng', k: 'nhà hàng sang|nhà hàng|tiệc tối|ẩm thực|hẹn hò tối|fine dining', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  san_khau_dien_thuyet: { ve: 1, ten: 'Sân khấu diễn thuyết / TED', k: 'diễn thuyết|hội thảo|sự kiện|ra mắt sản phẩm|khóa học|sân khấu lớn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_lab_ai: { ve: 1, ten: 'Phòng lab AI / Công nghệ tương lai', k: 'phòng lab|trí tuệ nhân tạo|robot|máy chủ|server|ai lab|khoa học', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  cua_hang_thoi_trang: { ve: 1, ten: 'Cửa hàng thời trang / Boutique', k: 'thời trang|shop quần áo|cửa hàng quần áo|mua sắm|mall|trung tâm thương mại', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  bai_bien_hoang_hon: { ve: 1, ten: 'Bãi biển hoàng hôn', k: 'hoàng hôn biển|bãi biển|du lịch biển|nghỉ dưỡng|resort|biển đẹp', fx: 1210, gy: 1255, s: 1.5, amb: 'que' },
  phong_livestream: { ve: 1, ten: 'Phòng Livestream bán hàng', k: 'livestream|live bán hàng|bán hàng online|chốt đơn|tiktok shop|review sản phẩm', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  // 10 bối cảnh mở rộng đa lĩnh vực (đợt 2)
  truong_quay_thoi_su: { ve: 1, ten: 'Trường quay thời sự / Bản tin', k: 'trường quay|bản tin|thời sự|tin tức|phóng sự|truyền hình|mc dẫn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  toa_an: { ve: 1, ten: 'Tòa án / Pháp đình', k: 'tòa án|pháp đình|phiên tòa|xét xử|thẩm phán|tranh tụng|luật pháp', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_kham_nha_khoa: { ve: 1, ten: 'Phòng khám hiện đại / Nha khoa', k: 'phòng khám|nha khoa|thẩm mỹ viện|chăm sóc sức khỏe|bác sĩ tư vấn', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  showroom_oto: { ve: 1, ten: 'Showroom Ô tô / Xe sang', k: 'showroom|ô tô|xe hơi|xe sang|xe điện|lái thử|đại lý xe', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  khu_du_lich_nui: { ve: 1, ten: 'Rừng thông / Đà Lạt', k: 'đà lạt|rừng thông|du lịch núi|cắm trại|camping|săn mây|núi rừng', fx: 1210, gy: 1255, s: 1.5, amb: 'que' },
  san_bong_da: { ve: 1, ten: 'Sân vận động / Thể thao', k: 'sân bóng|bóng đá|thể thao|trận đấu|chung kết|cầu thủ|sân vận động', fx: 1210, gy: 1255, s: 1.5, amb: 'que' },
  nha_sach_hien_dai: { ve: 1, ten: 'Nhà sách / Không gian đọc', k: 'nhà sách|hiệu sách|đọc sách|tủ sách|tri thức|tác giả', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_nhac: { ve: 1, ten: 'Phòng thu âm / Âm nhạc', k: 'phòng thu âm|thu âm|âm nhạc|ca sĩ|guitar|piano|sáng tác', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  khu_cong_nghe_cao: { ve: 1, ten: 'Thành phố tương lai / Smart City', k: 'thành phố tương lai|tương lai|đô thị|cao tầng|skyline|công nghệ cao|smart city', fx: 1210, gy: 1250, s: 1.5, amb: 'pho' },
  can_ho_penthouse: { ve: 1, ten: 'Căn hộ Penthouse sang trọng', k: 'penthouse|căn hộ cao cấp|chung cư cao cấp|nội thất|nhà đẹp|bất động sản', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  // 20 bối cảnh nhiều góc quay (chống trùng lặp trong Kể Chuyện 2D)
  van_phong_dem: { ve: 1, ten: 'Văn phòng tăng ca đêm', k: 'văn phòng đêm|văn phòng tăng ca|tăng ca đêm|công ty đêm', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  van_phong_open_space: { ve: 1, ten: 'Văn phòng mở Startup', k: 'văn phòng mở|open space|khu làm việc nhóm|khu nhân viên', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  van_phong_hanh_lang: { ve: 1, ten: 'Hành lang văn phòng & thang máy', k: 'hành lang văn phòng|hành lang công ty|thang máy công ty', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  van_phong_le_tan: { ve: 1, ten: 'Sảnh lễ tân công ty', k: 'sảnh lễ tân|lễ tân công ty|sảnh công ty|quầy lễ tân', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  van_phong_pantry: { ve: 1, ten: 'Pantry văn phòng', k: 'pantry văn phòng|góc cà phê văn phòng|khu nghỉ văn phòng|pantry', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  van_phong_ban_cong: { ve: 1, ten: 'Ban công văn phòng chiều', k: 'ban công văn phòng|sân vườn văn phòng|ban công công ty', fx: 1210, gy: 1250, s: 1.5, amb: 'pho' },
  phong_hop_kinh: { ve: 1, ten: 'Phòng họp vách kính sáng', k: 'phòng họp kính|phòng họp startup|phòng họp nhóm|phòng họp sáng', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_hop_hoi_dong: { ve: 1, ten: 'Phòng họp hội đồng VIP', k: 'phòng họp hội đồng|phòng họp vip|phòng họp ban giám đốc', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_hop_nho: { ve: 1, ten: 'Phòng họp nhỏ / Phỏng vấn 1-1', k: 'phòng họp nhỏ|phòng phỏng vấn|phòng trao đổi|phòng họp 1-1', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  cafe_cua_so_mua: { ve: 1, ten: 'Quán cà phê cửa sổ mưa', k: 'quán cà phê mưa|cà phê ngày mưa|góc cửa sổ cà phê|cà phê đêm mưa', fx: 1210, gy: 1250, s: 1.5, amb: 'mua' },
  cafe_san_vuon: { ve: 1, ten: 'Cà phê sân vườn ngoài trời', k: 'cà phê sân vườn|quán cà phê sân vườn|cà phê ngoài trời|vườn cà phê', fx: 1210, gy: 1250, s: 1.5, amb: 'que' },
  cafe_quay_bar: { ve: 1, ten: 'Quầy pha chế cà phê', k: 'quầy cà phê|quầy pha chế|quán bánh cà phê|tiệm bánh', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  hanh_lang_benh_vien_dem: { ve: 1, ten: 'Hành lang bệnh viện đêm', k: 'hành lang bệnh viện đêm|bệnh viện đêm|cấp cứu đêm', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_kham_bac_si: { ve: 1, ten: 'Phòng khám bác sĩ', k: 'phòng khám bác sĩ|phòng bác sĩ|bàn khám bệnh|phòng tư vấn y tế', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  chung_cu_hien_dai: { ve: 1, ten: 'Phòng khách chung cư hiện đại', k: 'chung cư hiện đại|phòng khách chung cư|căn hộ hiện đại|nhà chung cư sáng', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  phong_bep_hien_dai: { ve: 1, ten: 'Phòng bếp hiện đại', k: 'bếp hiện đại|phòng bếp hiện đại|nhà bếp sáng|đảo bếp', fx: 1210, gy: 1250, s: 1.5, amb: 'bep' },
  phong_lam_viec_tai_nha: { ve: 1, ten: 'Phòng làm việc tại nhà', k: 'phòng làm việc tại nhà|góc làm việc tại nhà|home office|phòng máy tính', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  trong_xe_hoi: { ve: 1, ten: 'Trong xe hơi đêm', k: 'trong xe hơi|trong ô tô|trên xe hơi|ghế sau ô tô|trong xe', fx: 1210, gy: 1250, s: 1.5, amb: 'pho' },
  hem_nho_dem: { ve: 1, ten: 'Hẻm nhỏ đêm', k: 'hẻm nhỏ đêm|con hẻm đêm|ngõ hẻm tối|hẻm cụt', fx: 1210, gy: 1250, s: 1.5, amb: 'dem' },
  phong_tham_van: { ve: 1, ten: 'Phòng thẩm vấn / Điều tra', k: 'phòng thẩm vấn|phòng điều tra|phòng hỏi cung|đồn công an', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
  // 7 bối cảnh hoạt hình giải thích sáng tạo (phong cách minh họa sống động)
  khoang_may_bay: { ve: 1, ten: 'Khoang máy bay (Wi-Fi)', k: 'khoang máy bay|lối đi máy bay|ghế máy bay|hành khách|ngồi trên máy bay|chế độ máy bay', fx: 1210, gy: 1250, s: 1.5, amb: 'may_bay' },
  buong_lai: { ve: 1, ten: 'Buồng lái phi công', k: 'buồng lái|buồng lái phi công|phi công|cơ trưởng|cockpit|bảng điều khiển', fx: 1210, gy: 1250, s: 1.5, amb: 'may_bay' },
  vu_tru: { ve: 1, ten: 'Vũ trụ & Vệ tinh', k: 'vũ trụ|không gian|vệ tinh|quỹ đạo|trái đất|mặt trăng|ngoài không gian', fx: 1210, gy: 1250, s: 1.5, amb: 'dem' },
  may_bay_cat_lop: { ve: 1, ten: 'Mặt cắt máy bay trên mây', k: 'mặt cắt máy bay|thân máy bay|bay trên mây|ăng ten máy bay|truyền sóng', fx: 1210, gy: 1250, s: 1.5, amb: 'may_bay' },
  tram_phat_song: { ve: 1, ten: 'Trạm phát sóng & Đồi xanh', k: 'trạm phát sóng|cột sóng|mạng di động|đồi xanh|trạm viễn thông|sóng điện thoại', fx: 1210, gy: 1250, s: 1.5, amb: 'que' },
  xom_nha_cua_so: { ve: 1, ten: 'Khu xóm nhiều cửa sổ', k: 'xóm nhà cửa sổ|khu xóm|nhiều cửa sổ|hàng xóm|khu phố vui|khu dân cư', fx: 1210, gy: 1250, s: 1.5, amb: 'pho' },
  nen_tia_sang: { ve: 1, ten: 'Nền tia sáng truyện tranh', k: 'nền tia sáng|tia sáng|truyện tranh|nền nổi bật|giải thích|hook nổi bật', fx: 1210, gy: 1250, s: 1.5, amb: 'phong' },
};

/* ================= NHÂN VẬT ================= */
const DANG = {
  nam: { toc: 'dung', ao: '#d8432b', quan: '#2f4a6b', giong: 'Hải Đăng' },
  me: { toc: 'bui', tocMau: '#4b4542', ao: '#8d5a86', quan: '#2d2a33', nu: 1, gia: 1, giong: 'Đoan Trang' },
  bo: { toc: 'ngan', tocMau: '#77706b', ao: '#5f7f58', quan: '#3d3a38', ria: 1, gia: 1, giong: 'Xuân Vĩnh' },
  ba: { toc: 'bui', tocMau: '#d9d4cf', ao: '#7a5540', quan: '#2d2a33', nu: 1, gia: 1, giong: 'Ngọc Linh' },
  ong: { toc: 'hoi', tocMau: '#d9d4cf', ao: '#8b8170', quan: '#3d3a38', ria: 1, gia: 1, giong: 'Thanh Bình' },
  co: { toc: 'non', ao: '#f0b93a', cham: RED, quan: '#2d2a33', nu: 1, giong: 'Trúc Ly' },
  em_gai: { toc: 'haibim', ao: '#f08fa6', quan: '#4f6fa3', nu: 1, be: .78, giong: 'Quỳnh Anh' },
  ban_nam: { toc: 'mu', muMau: BLUE, ao: '#e88b3a', quan: '#3d4656', giong: 'Quốc Tuấn' },
  ban_nu: { toc: 'dai', tocMau: '#3a2a24', ao: '#57b0a0', quan: '#3d4656', nu: 1, giong: 'Ngọc Huyền' },
  tu_van: { toc: 're', ao: '#f7f7f4', quan: '#23334d', cavat: '#2046aa', giong: 'Minh Đức' },
  tu_van_nu: { toc: 'bob', ao: '#f7f7f4', quan: '#23334d', cavat: RED, nu: 1, giong: 'Mai Anh' },
  thay: { toc: 're', tocMau: '#4b4542', ao: '#6b7f9e', quan: '#2f3440', kinh: 1, giong: 'Phạm Tuyên' },
  co_giao: { toc: 'bob', ao: '#4b79b8', quan: '#2f3440', kinh: 1, nu: 1, giong: 'Ngọc Huyền' },
  chu: { toc: 'hoi', ao: '#4b5563', quan: '#2b2f38', ria: 1, giong: 'Phạm Tuyên' },
  cho_vang: { cho: 1, long: '#e3a43f', bung: '#f8e2b0', tai: '#b06d24', vong: RED, be: .86, giong: 'Minh Đức' },
  cho_muc: { cho: 1, long: '#3f3735', bung: '#9a887b', tai: '#221d1c', vong: '#2f7fd0', be: .9, giong: 'Thiền Tâm Đức' },
  nhan_vien: { toc: 'mu', muMau: '#3f8f6b', ao: '#3f8f6b', quan: '#3d4656', giong: 'Adam bựa' },
  giang_ho: { toc: 'troc', tocMau: '#3b3633', ao: '#26262b', quan: '#1d1d22', kinhDen: 1, dayVang: 1, seo: 1, giong: 'Thanh Bình' }, // người đòi nợ, cho vay nặng lãi
  ceo: { toc: 're', ao: '#1e293b', quan: '#0f172a', cavat: '#38bdf8', kinh: 1, ghim: '#facc15', giong: 'Thiện Minh' },
  mc: { toc: 'bob', ao: '#1d4ed8', quan: '#1e3a8a', cavat: '#f43f5e', nu: 1, mic_cai: 1, giong: 'Ngọc Huyền' },
  chuyen_gia: { toc: 're', ao: '#0f4c5c', quan: '#1f2937', cavat: '#f59e0b', kinh: 1, ghim: '#f59e0b', giong: 'Minh Đức' },
  bac_si_2d: { toc: 're', ao: '#f8fafc', quan: '#475569', kinh: 1, ong_nghe: 1, giong: 'Xuân Vĩnh' },
  luat_su_2d: { toc: 're', ao: '#18181b', quan: '#09090b', cavat: '#71717a', kinh: 1, ghim: '#e2e8f0', giong: 'Phạm Tuyên' },
  streamer_2d: { toc: 'dung', ao: '#7c3aed', quan: '#1f2937', tainghe: '#38bdf8', giong: 'Hải Đăng' },
  hlv_2d: { toc: 'ngan', ao: '#dc2626', quan: '#111827', bang_dau: '#fef08a', giong: 'Phạm Tuyên' },
  nghe_si_2d: { toc: 'dai', tocMau: '#4c1d95', ao: '#db2777', quan: '#831843', nu: 1, khan: '#fde047', giong: 'Trúc Ly' },
  host_tai_nghe: { toc: 'dung', tocMau: '#26211f', ao: '#facc15', quan: '#1e293b', tainghe: '#ef4444', giong: 'Nam Minh' },
  nu_no: { toc: 'bob', tocMau: '#2d1f1a', ao: '#f8fafc', quan: '#3b82f6', nu: 1, no_dau: '#ef4444', giong: 'Hoài My' },
  phi_cong: { toc: 'ngan', tocMau: '#2b2826', ao: '#f8fafc', quan: '#0f172a', cavat: '#1e3a8a', mu_phi_cong: '#0f172a', tainghe: '#38bdf8', giong: 'Thiện Minh' },
  tiep_vien: { toc: 'bui', tocMau: '#2d1f1a', ao: '#0f766e', quan: '#0f172a', nu: 1, khan: '#fbbf24', mu_tiep_vien: '#0f766e', giong: 'Lan Anh' },
};
const VAI = [['cho muc|muc|cho den', 'cho_muc'], ['cho vang|vang|cho|cun', 'cho_vang'], ['em gai|be gai|chau be|con gai nho', 'em_gai'], ['ba noi|ba ngoai|ba cu|^ba$', 'ba'], ['ong noi|ong ngoai|ong cu|^ong$', 'ong'],
  ['hoang hau|quy phi|tieu thu|cong chua|cung nu|thi nu|phi tan|nuong nuong', 'nghe_si_2d'], ['hoang de|nha vua|^vua$|be ha|vuong gia|thai tu|tuong quan|thai giam', 'ceo'], ['than y|thay thuoc|lang y|dong y|thai y', 'bac_si_2d'],
  ['host|tai nghe|dan chuyen|giai thich|review', 'host_tai_nghe'], ['phi cong|co truong|co pho', 'phi_cong'], ['tiep vien|hang khong', 'tiep_vien'], ['nu no|ban nu no|co ban|thac mac', 'nu_no'],
  ['ceo|chu tich|nha dau tu|sep lon', 'ceo'], ['mc|bien tap|phong vien|nha bao|phat thanh vien', 'mc'], ['chuyen gia|co van|dien gia|kien truc su', 'chuyen_gia'],
  ['bac si|duoc si|nha si|nha khoa hoc', 'bac_si_2d'], ['luat su|tham phan|cong to vien', 'luat_su_2d'], ['streamer|creator|reviewer|ky su|coder|lap trinh', 'streamer_2d'],
  ['hlv|huan luyen vien|van dong vien|cau thu', 'hlv_2d'], ['ca si|nghe si|nha thiet ke|chu shop|co giao tre', 'nghe_si_2d'],
  ['nu tu van|chi tu van|co tu van', 'tu_van_nu'], ['tu van|anh tu van|giam doc|trung tam', 'tu_van'], ['co giao|giang vien nu', 'co_giao'], ['thay|giang vien|giao su', 'thay'],
  ['doi no|giang ho|chu no|xa hoi den|dan anh|cho vay nang lai|tin dung den', 'giang_ho'], ['ong chu|chu quan|chu xuong|quan doc|sep|moi gioi', 'chu'], ['nhan vien|thu ngan|phuc vu', 'nhan_vien'],
  ['me|ma|u', 'me'], ['bo|ba|cha|thay u', 'bo'], ['co tam|co hang xom|hang xom|ba tam|thim|di|co', 'co'],
  ['ban nu|ban gai|chi|lan|hoa|mai|huong|linh|trang|thao|ngoc|nhung|yen|vy', 'ban_nu'], ['nam|em|toi|con|hien|bac', 'nam'], ['ban|tuan|hung|dung|anh|long|minh|duc|tung|nguoi di truoc', 'ban_nam']];
function dangCua(ten) {
  const b = bo(ten).trim();
  if (/^bà/i.test(ten.trim())) return b.includes('tam') ? 'co' : 'ba';
  if (/^ba$/i.test(ten.trim())) return 'bo';
  for (const [k, v] of VAI) if (has(b, k.replace(/\^|\$/g, ''))) return v;
  return hash(b) % 2 ? 'ban_nam' : 'ban_nu';
}

/* ================= TỪ KHOÁ: cảm xúc, hành động, đồ vật, cỡ cảnh ================= */
// viết CÓ DẤU để không nhầm "cuối" với "cười", "về" với "vé"
const CAM = [['khóc|rơi nước mắt|nước mắt|nghẹn|nức nở|rưng rưng', 'khoc'], ['cười|vui|hạnh phúc|phấn khởi|mừng|tươi|tự hào', 'cuoi'], ['buồn|tủi thân|tủi|thất vọng|nhớ nhà|cô đơn|chán nản|chán|thở dài', 'buon'], ['lo|lo lắng|băn khoăn|bối rối|sợ|hoảng|run|ngại', 'lo'],
  ['giận|cáu|tức|quát|bực', 'gian'], ['ngạc nhiên|bất ngờ|giật mình|hét|sốc|há hốc', 'ngac'], ['mệt|mệt mỏi|kiệt sức|uể oải', 'met'], ['thương|ấm áp|ấm|dịu dàng|nhẹ nhàng|trăn trở', 'am'], ['nghiêm|nghiêm túc|lạnh', 'nghiem'], ['bình thường|thường', 'thuong']];
const HANH = [['đi vào|bước vào|chạy vào', 'vao'], ['đi ra|bước ra|rời đi|quay đi|chạy ra', 'ra'], ['mở tủ|mở chiếc tủ|mở hòm|lục tủ', 'motu'], ['mở tủ lạnh|cất vào tủ lạnh|cất tủ lạnh|lấy trong tủ lạnh|lục tủ lạnh', 'motulanh'], ['ngồi viết|ngồi vẽ|viết thư|viết|vẽ|cầm bút|ghi chép', 'viet'], ['đếm tiền|cầm tiền|đếm đi', 'demtien'], ['đưa tiền|dúi tiền|dúi vào tay|đưa phong bì|giao tiền', 'duatien'],
  ['nhận tiền|nhận phong bì', 'nhan'], ['gọi điện|nghe điện thoại|nghe máy|gọi về|gọi điện thoại', 'goidien'], ['xem điện thoại|bấm điện thoại|lướt điện thoại|cầm điện thoại|nhìn điện thoại|nhắn tin|lướt app|bấm app|xem app|xem kèo|lướt mạng', 'xemdt'], ['ngồi xem điện thoại|ngồi bấm điện thoại|ngồi lướt điện thoại|ngồi nhìn điện thoại|ngồi nhắn tin|ngồi xem kèo|ngồi lướt app', 'ngoidt'], ['dắt xe|dắt xe máy|dắt chiếc xe|giữ xe|vịn xe', 'datxe'], ['dắt xe đi|dắt xe ra|đẩy xe đi|dắt xe máy đi', 'datxedi'], ['kéo vali|xách vali|kéo va li', 'keovali'], ['kéo vali đi|kéo vali chạy', 'keovalidi'], ['vẫy tay|vẫy|tạm biệt', 'vay'], ['ôm đầu|vò đầu', 'omdau'], ['ôm nhau|ôm con|ôm mẹ|ôm chầm|ôm', 'om'],
  ['cúi đầu|cúi mặt|gằm mặt', 'cuidau'], ['bật khóc|khóc|lau nước mắt|gạt nước mắt|rơm rớm', 'khoc'], ['học bài|đọc sách|mở sách|học', 'hoc'], ['đọc hồ sơ|xem giấy|ký giấy|đọc hợp đồng|cầm giấy|đọc thư|ký hợp đồng', 'doc'], ['ăn mì|ăn cơm|ăn', 'an'],
  ['rửa bát|rửa chén', 'ruabat'], ['bốc vác|khuân|bê thùng|bê đồ|bưng đồ|vác', 'vac'], ['quét nhà|quét sân|quét dọn|lau nhà|cầm chổi', 'quet'], ['làm việc|làm máy|lắp ráp|tăng ca|đứng máy', 'lamviec'], ['chỉ tay|chỉ vào', 'chitay'], ['khoanh tay', 'khoanhtay'], ['chống nạnh', 'chongnanh'],
  ['nhảy cẫng|reo|mừng rỡ|giơ tay', 'mung'], ['giật mình', 'giatminh'], ['lắc đầu', 'lacdau'], ['gật đầu|gật gù', 'gatdau'], ['đạp xe đạp|đạp xe|đi xe đạp', 'dapxe'], ['đi xe máy|chạy xe máy|lái xe máy|phóng xe', 'laixe'], ['phơi quần áo|phơi đồ|phơi khăn|treo quần áo|kẹp khăn', 'phoido'], ['nấu ăn|nấu cơm|xào nấu|đứng bếp|nấu', 'nauan'], ['uống trà sữa', 'uongts'], ['uống nước|cầm cốc|uống trà|uống cà phê|uống', 'uong'], ['lau mồ hôi|quệt mồ hôi', 'laumohoi'], ['nằm ngủ|đi ngủ|nằm trên giường|ngủ|nằm', 'ngu'], ['gõ máy tính|làm bài trên máy|mở máy tính|dùng máy tính', 'maytinh'], ['che ô|cầm ô|bung ô|che dù', 'cheo'], ['nắm tay vịn|đứng trên tàu|đứng trên xe buýt', 'dungtau'], ['chụp ảnh|tự chụp|tự sướng', 'chupanh'], ['đẩy xe hàng|đẩy hàng', 'dayxe'], ['bưng khay|bưng bê|bưng trà', 'bungkhay'], ['xếp vali|soạn vali|xếp đồ vào vali|sắp vali', 'xepvali'], ['vỗ vai|khoác vai|đặt tay lên vai', 'vovai'], ['ngồi gục|gục đầu|gục', 'guc'], ['ngồi', 'ngoi'], ['xin lỗi|cúi người|cúi chào', 'cuinguoi'], ['nhìn xa|ngắm|nhìn trời|nhìn lên', 'nhinxa'], ['nhảy lên|nhảy', 'nhay'], ['đứng', 'dung'], ['đi bộ|đi dọc phố|đi dạo|đi', 'dibo'], ['chạy', 'chay']];
const VAT = [['hộp trứng|vỉ trứng', 'hop_trung'], ['quả trứng|trứng gà', 'trung'], ['quả trứng mặt cười|trứng mặt cười|mặt cười lên từng quả trứng|mặt cười lên quả trứng|một mặt cười|vẽ mặt cười', 'trung_cuoi'], ['bánh mì trứng|bánh mì kẹp', 'banh_mi'], ['bút dạ|cây bút|cái bút', 'but'], ['sổ nợ|sổ vay|đi vay|khoản nợ|trả nợ|vay nợ', 'so_no'], ['phong bì', 'phong_bi'], ['vali mở|vali đồ ăn|vali của mẹ', 'vali_mo'], ['hũ ruốc|lọ ruốc|ruốc|giò|xúc xích', 'ruoc'], ['công thức', 'cong_thuc'], ['lá thư|tờ giấy|mảnh giấy|thư tay|thư', 'thu'], ['tiền|đồng lương|tháng lương', 'tien'], ['vé máy bay|tấm vé|vé', 've'], ['hộ chiếu|visa', 'ho_chieu'], ['hợp đồng|hồ sơ|giấy tờ|văn bản', 'giay'], ['vali|va li', 'vali'], ['điện thoại|cuộc gọi', 'dien_thoai'],
  ['sách|vở', 'sach'], ['bát mì|mì tôm|mì gói|mì', 'mi'], ['đồng hồ', 'dong_ho'], ['tờ lịch|lịch', 'lich'], ['ảnh gia đình|bức ảnh|tấm ảnh', 'anh'], ['chìa khóa|chìa khoá', 'chia_khoa'], ['xe máy|chiếc xe máy|con xe|xe ôm|xe số|xe ga', 'xe_may'], ['tấm bằng|bằng tốt nghiệp', 'bang']];
// khi máy tự đoán từ văn xuôi thì bỏ các từ quá chung (học, ăn, đi...) để khỏi diễn sai
const HANH_DOAN = HANH.map(([k, v]) => [k.split('|').filter(w => /\s/.test(w) || ['khóc', 'khuân', 'vẫy'].includes(w)).join('|'), v]).filter(x => x[0]);
const coDau = t => bo(t) !== t;
const tim = (ds, t) => { const x = String(t).normalize('NFC').toLowerCase(), d = coDau(x); let best = null, bi = 1e9, bl = 0; for (const [k, v] of ds) for (const w of k.split('|')) { const y = d ? w : bo(w), z = d ? x : bo(x), m = z.match(new RegExp('(^|[^\\p{L}])' + y + '(?![\\p{L}])', 'u')); if (m && (y.length > bl || (y.length === bl && m.index < bi))) { best = v; bl = y.length; bi = m.index; } } return best; };
const timNen = t => { const b = bo(t).split(/[,|]/)[0].trim(); for (const [id, n] of Object.entries(NEN)) if (bo(n.ten) === b || id === b.replace(/ /g, '_')) return id; return tim(Object.entries(NEN).map(([id, n]) => [n.k, id]), t); };

/* ================= ĐỌC KỊCH BẢN ================= */
const DAU = /^(KỂ|KE|DẪN|LỜI KỂ|NGƯỜI KỂ)\s*(?:\(([^)]*)\))?\s*:\s*(.*)$/i;
/* Hình AI vẽ kèm kịch bản:  HÌNH nồi cơm: <svg viewBox="0 0 600 600">…</svg>
   Tự đọc một phần nhỏ của SVG rồi vẽ bằng cọ của máy: không chạy mã, không tải gì từ ngoài. */
const HINH_CHO = ['rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon', 'path', 'text'];
function docSvg(ma) {
  const goc = new DOMParser().parseFromString(ma, 'text/html').querySelector('svg'); if (!goc) return null;
  const so = (e, k, d = 0) => { const v = parseFloat(e.getAttribute(k)); return isFinite(v) ? v : d; }, vb = (goc.getAttribute('viewBox') || '').split(/[\s,]+/).map(Number), kh = vb.length === 4 && vb.every(isFinite) && vb[2] > 0 && vb[3] > 0 ? vb : [0, 0, so(goc, 'width', 600) || 600, so(goc, 'height', 600) || 600], ds = [];
  const kieu = (e, cha) => { const o = { ...cha }, st = {}; (e.getAttribute('style') || '').split(';').forEach(x => { const [a, b] = x.split(':'); if (b) st[a.trim()] = b.trim(); }); for (const k of ['fill', 'stroke', 'stroke-width', 'stroke-linecap', 'font-size', 'font-weight', 'text-anchor']) { const v = st[k] || e.getAttribute(k); if (v) o[k] = v; } const op = parseFloat(st.opacity || e.getAttribute('opacity')); if (isFinite(op)) o.op = (o.op == null ? 1 : o.op) * op; const tf = e.getAttribute('transform'); if (tf) o.tf = [...(cha.tf || []), ...[...tf.matchAll(/(translate|rotate|scale|matrix)\s*\(([^)]*)\)/g)].map(m => [m[1], m[2].split(/[\s,]+/).filter(Boolean).map(Number)])].filter(x => x[1].every(isFinite)); return o; };
  const di = (e, cha, sau) => { if (ds.length >= 200 || sau > 12) return; const t = e.tagName.toLowerCase(), k = kieu(e, cha); if (t === 'svg' || t === 'g') { [...e.children].forEach(c => di(c, k, sau + 1)); return; } if (!HINH_CHO.includes(t)) return; const q = { t, k }; if (t === 'path') { q.d = e.getAttribute('d') || ''; } else if (t === 'polyline' || t === 'polygon') q.p = (e.getAttribute('points') || '').match(/-?[\d.]+/g)?.map(Number) || []; else if (t === 'text') { q.s = e.textContent.trim().slice(0, 60); q.x = so(e, 'x'); q.y = so(e, 'y'); q.giua = /middle|central/.test(e.getAttribute('dominant-baseline') || ''); } else for (const a of ['x', 'y', 'width', 'height', 'rx', 'ry', 'cx', 'cy', 'r', 'x1', 'y1', 'x2', 'y2']) q[a] = so(e, a); ds.push(q); };
  di(goc, { fill: '#000', stroke: 'none', 'stroke-width': '1' }, 0); return ds.length ? { kh, ds } : null; }
function veSvg(h) { const [vx, vy, vw, vh] = h.kh, z = Math.min(660 / vw, 620 / vh), mau = v => !v || v === 'none' || v === 'transparent' ? null : /^url/i.test(v) ? '#d9cfbb' : /^currentcolor$/i.test(v) ? INK : v; g.save(); g.scale(z, z); g.translate(-vx - vw / 2, -vy - vh / 2); g.lineJoin = 'round';
  for (const q of h.ds) { const k = q.k, f = mau(k.fill), st = mau(k.stroke); g.save(); if (k.op != null) g.globalAlpha *= cl(k.op); g.translate(j(.7) / z, j(.7) / z); for (const [a, v] of k.tf || []) { if (a === 'translate') g.translate(v[0] || 0, v[1] || 0); else if (a === 'scale') g.scale(v[0] || 1, v[1] || v[0] || 1); else if (a === 'rotate') { g.translate(v[1] || 0, v[2] || 0); g.rotate((v[0] || 0) * Math.PI / 180); g.translate(-(v[1] || 0), -(v[2] || 0)); } else if (v.length === 6) g.transform(...v); }
    g.fillStyle = '#888'; if (f) g.fillStyle = f; g.strokeStyle = INK; if (st) g.strokeStyle = st; g.lineWidth = Math.max(4 / z, parseFloat(k['stroke-width']) || 1); g.lineCap = k['stroke-linecap'] === 'butt' ? 'butt' : 'round';
    if (q.t === 'text') { g.font = `${/bold|[6-9]00/.test(k['font-weight'] || '') ? 800 : 600} ${parseFloat(k['font-size']) || 40}px ${FT}`; g.textAlign = k['text-anchor'] === 'middle' ? 'center' : k['text-anchor'] === 'end' ? 'right' : 'left'; g.textBaseline = q.giua ? 'middle' : 'alphabetic'; if (f) g.fillText(q.s, q.x, q.y); g.restore(); continue; }
    let d = new Path2D(); if (q.t === 'path') d = new Path2D(q.d); else if (q.t === 'rect') { const rr = Math.min(q.rx || q.ry || 0, Math.abs(q.width) / 2, Math.abs(q.height) / 2); d.roundRect(q.x, q.y, Math.abs(q.width), Math.abs(q.height), Math.max(0, rr)); } else if (q.t === 'circle') d.ellipse(q.cx, q.cy, Math.abs(q.r), Math.abs(q.r), 0, 0, 7); else if (q.t === 'ellipse') d.ellipse(q.cx, q.cy, Math.abs(q.rx), Math.abs(q.ry), 0, 0, 7); else if (q.t === 'line') { d.moveTo(q.x1, q.y1); d.lineTo(q.x2, q.y2); } else { for (let i = 0; i + 1 < q.p.length; i += 2) i ? d.lineTo(q.p[i], q.p[i + 1]) : d.moveTo(q.p[0], q.p[1]); if (q.t === 'polygon') d.closePath(); }
    if (f && q.t !== 'line') g.fill(d); if (st) g.stroke(d); g.restore(); } g.restore(); }
const veHinh = (ctx, id, w) => { g = ctx; boil = 0; sd = 0; HALO = 0; FT = FTQ; g.setTransform(1, 0, 0, 1, 0, 0); FR(0, 0, w, w, '#f3dfb4'); g.translate(w / 2, w / 2); g.scale(w / 760, w / 760); if (VE_VAT[id]) VE_VAT[id](); g.setTransform(1, 0, 0, 1, 0, 0); };
// Hai cuộc đời. Chụp trạng thái ở từng câu để tua ngược và xuất từng khung độc lập.
function haiDoi(lines, kb) {
  if (!lines.some(l => /^KIỂU\s*:\s*(song song|hai cuộc đời)$/i.test(l))) return null;
  const ben = ['TRÁI', 'PHẢI'].map((side, i) => {
    const row = lines.find(l => l.split(':')[0].trim().toUpperCase() === side && l.includes(':'));
    const [ten, vai = '', mau = ''] = (row || ':').split(':')[1].split('|').map(x => x.trim());
    if (!ten) kb.bao.push('Thiếu tên bên ' + side);
    return { ten: ten || (i ? 'Tuấn' : 'Nam'), vai, mau: ({xanh:'#176199',cam:'#b6491b','xanh la':'#147563',tim:'#674095'})[bo(mau)] || (i ? '#b6491b' : '#176199'),
      tien:0, no:0, goc:0, hoc:null };
  });
  if (ben[0].ten === ben[1].ten) kb.bao.push('Hai bên cần hai tên khác nhau.');
  const nen = ['Ký túc xá','Ký túc xá'];
  let canh = -1, cot = -1, moc = '', zoom = -1, tong = '', phi = '', truoc;
  const side = s => bo(s) === 'trai' ? 0 : 1;
  const sua = (i, k, raw, cong) => {
    const a = ben[i], v = raw.trim().replace(/(đ|%|VND)$/i,'').trim();
    const n = Number(v.replace(/\./g,''));
    const x = cong ? a[k] + n : n;
    if (!/^[+-]?(\d+|\d{1,3}(\.\d{3})+)$/.test(v) || !Number.isSafeInteger(x) ||
        (k !== 'tien' && x < 0) || (k === 'hoc' && x > 100)) {
      kb.bao.push('Giá trị không hợp lệ cho ' + a.ten + ': ' + raw);
      return;
    }
    a[k] = x;
    if (k === 'no') a.goc = Math.max(a.goc, x);
  };
  const clear = i => { lines[i] = ''; };
  lines.forEach((l,i) => {
    let m;
    if (/^(TRÁI|PHẢI)\s*:/i.test(l)) clear(i);
    else if ((m = l.match(/^CẢNH (TRÁI|PHẢI)\s*:\s*(.+)$/i))) {
      nen[side(m[1])] = m[2];
      if (canh < 0) canh = i;
      clear(i);
      lines[canh] = 'CẢNH: ' + nen.join(' + ') + ' | ' + ben.map(a=>a.ten).join(', ');
    } else if (/^CẢNH\s*:/.test(l)) canh = -1;
    else if (/^(KỂ|KẾT|[\p{L} ]+\s*\([^)]*\))\s*:/iu.test(l) || ben.some(a=>l.startsWith(a.ten+':'))) canh = -1;
  });
  const copy = () => ben.map(a=>({...a}));
  truoc = copy();
  return {
    doc(l) {
      let m;
      if (/^CẢNH\s*:/i.test(l)) { zoom = -1; tong = ''; cot = -1; return false; }
      if ((m = l.match(/^THỜI GIAN\s*:\s*(.+)$/i))) moc = m[1];
      else if ((m = l.match(/^TÀI CHÍNH (TRÁI|PHẢI)\s*:/i))) cot = side(m[1]);
      else if ((m = l.match(/^(Tiết kiệm|Nợ|Học tập)\s*=\s*(.*)$/i))) {
        if (cot < 0) kb.bao.push('Thiếu bên tài chính cho ' + l);
        else sua(cot, {'tiet kiem':'tien',no:'no','hoc tap':'hoc'}[bo(m[1])], m[2], false);
      } else if ((m = l.match(/^(TIỀN|NỢ|HỌC) (TRÁI|PHẢI)\s*:\s*(.*)$/i))) {
        sua(side(m[2]), {tien:'tien',no:'no',hoc:'hoc'}[bo(m[1])], m[3], /^[+-]/.test(m[3]));
      } else if ((m = l.match(/^CHI PHÍ (TRÁI|PHẢI)\s*:\s*([^|]+)\|\s*(.*)$/i))) {
        phi = m[2].trim(); sua(side(m[1]), 'tien', '-' + m[3], true);
      } else if ((m = l.match(/^PHÓNG TO\s*:\s*(TRÁI|PHẢI|CẢ HAI)$/i))) zoom = bo(m[1]) === 'ca hai' ? -1 : side(m[1]);
      else if ((m = l.match(/^SO KẾT\s*:\s*(.+)$/i))) tong = m[1];
      else if (/^(CHI PHÍ|PHÓNG TO|TÀI CHÍNH|TIỀN |NỢ |HỌC |SO KẾT|THỜI GIAN)/i.test(l)) kb.bao.push('Kiểm tra lệnh: ' + l);
      else return false;
      return true;
    },
    snap(sc,o) {
      const sau = copy();
      if (o.loai === 'noi' && zoom >= 0 && ben[zoom].ten !== o.ai) zoom = -1;
      const dungCap = sc.doi && ben.every((a,i) => sc.co[i] === a.ten);
      if (sc.doi && !dungCap) kb.bao.push('Thứ tự nhân vật cảnh đôi phải trùng TRÁI và PHẢI.');
      if (dungCap || tong) o.hai = {truoc, sau, moc, zoom, tong, phi, noi:o.loai === 'noi'};
      truoc = sau; phi = ''; cot = -1;
    }
  };
}

function veHai(S,t) {
  const {truoc,sau,moc,tong,phi,noi} = S.hai;
  const k = ez(cl((t-S.tb)/Math.min(.8, Math.max(.1,S.te-S.tb))));
  const fmt = n => n.toLocaleString('vi-VN') + ' đ';
  const box = (x,y,w,h,r,c) => { g.fillStyle=c; g.beginPath(); g.roundRect(x,y,w,h,r); g.fill(); };
  g.save();
  if (tong) FR(0,0,QW,QH,'#f5ecd7');
  const cap = tong || (phi ? phi + '  •  ' + moc : moc);
  if (cap && (!noi || tong)) {
    const w = Math.min(QW-80, Math.max(310, cap.length*25+96));
    box(QM-w/2,24,w,78,39,INK);
    TX(cap,QM,65,42,{col:PAPER,mw:w-44});
  }
  sau.forEach((a,i)=>{
    const old = truoc[i], val = key => Math.round(old[key] + (a[key]-old[key])*k);
    const h = tong ? Math.min(740,QH-184) : NG ? 180 : 232;
    const w = QM-40, x = i*QM+20, y = tong ? (QH-h)/2+50 : QH-h-16;
    const delta = a.tien-old.tien;
    g.save(); g.translate(x,y);
    box(0,0,w,h,25,'#fffdf6');
    box(0,0,w,60,[25,25,0,0],a.mau);
    TX(a.ten+(a.vai ? ' · '+a.vai : ''),w/2,32,36,{col:'#fff',mw:w-30});
    const row = (label,value,yy,col) => {
      TX(label,22,yy,30,{al:'left',col:'#514d49',mw:w*.27});
      TX(value,w-22,yy,38,{al:'right',col,w:800,mw:w*.61});
    };
    const bar = (yy,r,c,width=w-44) => {
      box(22,yy,width,12,6,'#dfdfda');
      if (r>0) box(22,yy,width*cl(r),12,6,c);
    };
    row('Số dư',fmt(val('tien')),tong?h*.24:NG?88:100,val('tien')<0?RED:GREEN);
    row('Nợ',fmt(val('no')),tong?h*.42:NG?130:155,RED);
    bar(tong?h*.48:h-28,a.goc?val('no')/a.goc:0,RED,!tong && a.hoc!=null ? w*.43 : w-44);
    if (a.hoc!=null) {
      if (tong) { row('Đã học',val('hoc')+'%',h*.61,a.mau); bar(h*.67,val('hoc')/100,a.mau); }
      else { const r = val('hoc')/100;
        box(w*.5,h-37,w*.5-16,31,9,'#e1ebf6');
        if (r>0) box(w*.5,h-37,(w*.5-16)*r,31,9,'#96c6f1');
        TX('Học '+val('hoc')+'%',w*.75-6,h-21,26,{col:INK}); }
    }
    if (tong) {
      TX('Số dư trừ nợ',w/2,h*.79,32);
      const net = val('tien')-val('no');
      TX(fmt(net),w/2,h*.91,49,{col:net<0?RED:GREEN,mw:w-40});
    } else if(delta && t-S.tb<1.6) {
      box(38,-74,w-76,62,30,delta>0?GREEN:RED);
      TX((delta>0?'+':'')+fmt(delta),w/2,-41,37,{col:'#fff',mw:w-100});
    }
    g.restore();
  });
  g.restore();
}

function parse(src) {
  src = String(src || '').normalize('NFC').replace(/\r/g, '').replace(/[\u200b-\u200f\u2060\ufeff]/g, '').replace(/\*\*/g, '').replace(/\\(?=[<>"'=#_\/*`-])/g, ''); const hinh = [], loiHinh = []; // lấy phần HÌNH ra trước khi đọc kịch bản
  src = src.replace(/^[ \t]*HÌNH\s+([^\n:：<]{1,40}?)\s*[:：]([\s`a-z]{0,30}?)\\?(<svg[\s\S]*?<\\?\/svg\\?>)\s*`{0,3}/gimu, (_, ten, __, ma) => { ten = ten.trim(); let h = null; if (ma.length < 20000) try { h = docSvg(ma.replace(/\\(?=[^\w\s])/g, '').replace(/[“”]/g, '"').replace(/[‘’]/g, "'")); } catch (e) { /* hình hỏng */ } if (h) { let id = 7; for (const c of ten + ma) id = (id * 31 + c.charCodeAt(0)) >>> 0; id = 'h' + id; VE_VAT[id] = () => veSvg(h); hinh.push({ ten, id }); } else loiHinh.push(`Không đọc được hình "${ten}". Nhờ AI vẽ lại đơn giản hơn.`); return '\n'; });
  src = src.replace(/^[ \t]*HÌNH\s+([^\n:：]{1,40}?)\s*[:：][^\n]*(?:\n[ \t]*<[^\n]*)*/gimu, (_, ten) => { loiHinh.push(`Hình "${ten.trim()}" bị thiếu hoặc chép chưa hết. Nhờ AI viết lại phần HÌNH này.`); return '\n'; });
  const tv = t => { const b = ' ' + bo(t).replace(/[^\p{L}\d]+/gu, ' ') + ' ', h = hinh.find(x => b.includes(' ' + bo(x.ten).replace(/[^\p{L}\d]+/gu, ' ').trim() + ' ')); return h ? h.id : tim(VAT, t); };
  let khung = null; const kb = { hinh, sk: SKC ? 1 : 0, kieu: CP ? 'phim' : 'que', ten: '', nhac: '', ke: '', vai: {}, canh: [], bao: [...loiHinh] };
  // dọn rác khi chép từ ChatGPT / Gemini: dấu \ cuối dòng, \[ \], khung ```, ký tự vô hình, dấu hai chấm kiểu Trung
  const L = String(src || '').normalize('NFC').replace(/\r/g, '').replace(/[\u200b-\u200f\u2060\ufeff]/g, '').replace(/\u00a0/g, ' ').replace(/：/g, ':').split('\n').map(l => l.replace(/\\+\s*$/, '').replace(/\\(?=[^\p{L}\d\s])/gu, '').replace(/^\s*```.*$/, '').replace(/<br\s*\/?>/gi, '').replace(/^\s*>\s?/, '')).map(l => l.replace(/\*\*|__/g, '').replace(/^\s*#{1,6}\s+/, '# ').replace(/^\s*[-•]\s+/, '').trim());
  kb.dang = {}; // phần bài đăng AI viết kèm: CHỮ BÌA, BÀI FACEBOOK, BÀI TIKTOK, BÀI YOUTUBE, BÌNH LUẬN GHIM
  { const D = /^(?:#\s*)?(CHỮ BÌA|BÀI FACEBOOK|BÀI FB|BÀI TIKTOK|BÀI YOUTUBE|BÀI YT|BÌNH LUẬN GHIM)\s*:?\s*(.*)$/i, TEN = { 'chu bia': 'bia', 'bai facebook': 'fb', 'bai fb': 'fb', 'bai tiktok': 'tt', 'bai youtube': 'yt', 'bai yt': 'yt', 'binh luan ghim': 'ghim' };
    let o = null; for (let i = 0; i < L.length; i++) { const m = L[i].match(D); if (m) { const k = TEN[bo(m[1])]; kb.dang[k] = m[2]; o = k === 'bia' ? null : k; L[i] = ''; continue; } if (o) { if (/^(CẢNH|KỂ|TÊN)\s*:/i.test(L[i])) { o = null; continue; } kb.dang[o] += '\n' + L[i]; L[i] = ''; } } for (const k in kb.dang) kb.dang[k] = kb.dang[k].replace(/\n{3,}/g, '\n\n').trim(); }
  const hai = haiDoi(L, kb);
  let sc = null, cho = [], bang = 0, tuDo = 0, noiTiep = null, het = false, phanCho = null, soPhan = 0;
  const datPhan = () => { if (phanCho && sc) { sc.y.push({ loai: 'chu', chu: boThe(phanCho.ten), phan: phanCho.so, loi: '', d: mods(''), truoc: [] }); phanCho = null; } }; // PHẦN: tấm thẻ tên phần, chèn vào đầu cảnh ngay sau
  const vai = ten => { ten = ten.trim(); if (!kb.vai[ten]) { const d = dangCua(ten); kb.vai[ten] = { dang: d, giong: DANG[d].giong }; } return ten; };
  const canh = (mo, tieu) => { const [a0, b] = mo.split('|'), [a, a2] = a0.split(/\s+\+\s+/); khung = null; const nen = timNen(a), doi = a2 ? timNen(a2) : null; const x = bo(a); sc = { nhan: kb.nhan ? { ...kb.nhan } : null, mo: a.trim(), tieu: tieu || '', nen, doi, gio: /dem|toi/.test(x) ? 'dem' : /chieu|hoang hon/.test(x) ? 'chieu' : '', mua: has(x, 'mua') && !/hoa anh dao|mua (dong|thu|xuan|he)|dau mua/.test(x) ? 1 : 0, tuyet: has(x, 'tuyet') ? 1 : 0, ban: has(x, 'ban an|mam com') ? 1 : 0, den: has(x, 'den roi|ngon den|den vang|den dau') ? 1 : 0, cat: has(x, 'cat thang|cat') ? 1 : 0, co: [], y: [] }; if (b) b.split(/[,+]/).map(s => s.trim()).filter(Boolean).forEach(t => sc.co.push(vai(t))); sc.khai = b ? sc.co.slice() : null; kb.canh.push(sc); datPhan(); };
  const can = () => { if (!sc) canh('', ''); };
  const mods = (s, ai) => { // "mẹ: buồn, mở tủ, cận" -> chỉ dẫn
    const o = { ai: ai || null, cam: null, hanh: null, co: null, vat: null, lang: 0, chot: 0 };
    String(s || '').split(/[,;.]/).forEach(m => { m = m.trim(); if (!m) return; const b = bo(m);
      if (/^(toan|toan canh|xa)$/.test(b)) o.co = 'toan'; else if (/^(trung|trung canh)$/.test(b)) o.co = 'trung'; else if (/^(can|can mat|can canh)$/.test(b)) o.co = 'can';
      else if (/^can /.test(b)) { const v = tv(m); if (v) { o.co = 'vat'; o.vat = v; } else kb.bao.push(`Chưa có hình đồ vật "${m.trim()}", phim bỏ qua cảnh cận này. Nhờ AI viết thêm phần HÌNH cho món đó là có.`); } else if (/^(lang|im lang|ngung|dung hinh)/.test(b)) o.lang = 1.3; else if (/^chot( cau| hai| cau hai)?$/.test(b)) o.chot = 1; else if (/^(mo di|mo dan|bi quen|vo hinh|bi lang quen)$/.test(b)) o.mo = 1; else if (/^(ro lai|ro dan|hien lai|hien ro)$/.test(b)) o.mo = 0;
      else if (/^(di ngang|sang ngang|ngang)$/.test(b)) { o.huong = 'ngang'; if (b === 'di ngang') o.hanh = 'dibo'; }
      else { const H = /(^|\s)(ra xa|di xa|xa dan|quay lung)(\s|$)/.test(b) ? 'xa' : /(^|\s)(lai gan|di toi|ve phia may|tien lai)(\s|$)/.test(b) ? 'lai' : /(^|\s)(sang ngang|di ngang|ngang qua)(\s|$)/.test(b) ? 'ngang' : null; if (H) { o.huong = H; const con = m.replace(/(ra xa|đi xa|xa dần|quay lưng|lại gần|đi tới|về phía máy|tiến lại|sang ngang|đi ngang|ngang qua)/iu, '').trim(); if (!con || !tim(HANH, con)) { o.hanh = o.hanh || 'dibo'; return; } m = con; }
        const h = tim(HANH, m), c = tim(CAM, m); if (h && kb.kieu === 'phim' && o.hanh && h === 'giatminh') o.cam = 'ngac'; else if (h && !(o.hanh && h === 'khoc')) o.hanh = h; if (c && o.cam !== 'khoc') o.cam = c; if (!h && !c) kb.bao.push('Chưa hiểu chỉ dẫn "' + m + '" (bỏ qua)'); } });
    return o; };
  const hangK = x => { const k = x.lastIndexOf('='), a0 = (k < 0 ? x : x.slice(0, k)).trim(), b = k < 0 ? '' : boThe(x.slice(k + 1)), m = a0.match(/^(.*\S)\s*\(([^)]+)\)$/), a = boThe(m ? m[1] : a0); return { a: a.replace(/^\*/, ''), sub: m ? boThe(m[2]) : '', b: b.replace(/^-/, '−'), dam: /^\*/.test(a) || /^(còn lại|tổng|kết quả|thực nhận)/i.test(a) }; };
  const tenTrong = t => { const r = []; for (const n of Object.keys(kb.vai)) if (new RegExp('(^|[^\\p{L}])' + n.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![\\p{L}])', 'iu').test(t)) r.push(n); return r; };
  const day = o => { can(); datPhan(); if (hai) hai.snap(sc,o); o.truoc = cho; cho = []; for (const d of o.truoc) if (d.ai && !sc.co.includes(d.ai)) sc.co.push(d.ai); if (o.ai && !sc.co.includes(o.ai)) sc.co.push(o.ai); sc.y.push(o); };
  // lượt 1: tìm vai có lời hoặc khai báo
  for (const l of L) { let m = l.match(/^VAI\s*:\s*(.+)$/i); if (m) m[1].split(/[;|]/).forEach(p => { const [t, r] = p.split('='); if (!t.trim()) return; vai(t); if (r) { const g = r.match(/giọng\s+([^,]+)/i); const d = r.replace(/giọng\s+[^,]+/i, '').replace(/,/g, ' ').trim(); if (d) { kb.vai[t.trim()].dang = DANG[bo(d).replace(/ /g, '_')] ? bo(d).replace(/ /g, '_') : dangCua(d); kb.vai[t.trim()].giong = DANG[kb.vai[t.trim()].dang].giong; } if (g) { kb.vai[t.trim()].giong = g[1].trim(); kb.vai[t.trim()].rieng = 1; } } }); }
  const RN = /^([\p{Lu}][\p{L} ]{0,24}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/u;
  const CAM_TU = /^(RƠI|NHÃN|LEO|ĐÁ RƠI|HẤT ĐÁ|LỊCH|NGÃ RẼ|CHỌN|BẬC THANG|HÓA ĐƠN|HOÁ ĐƠN|SO SÁNH|DANH SÁCH|BIỂU ĐỒ|MỐC|CÂN BẰNG|VÒNG TRÒN|PHỄU|TRÍCH DẪN|TIN NHẮN|KIM TỰ THÁP|ĐỒNG HỒ|SƠ ĐỒ|ĐIỆN THOẠI|NHÂN HÓA|NHÂN HOÁ|PHÁT SÓNG|MẶT CẮT|BÓNG NGHĨ|HỎI ĐÁP|THẺ|DẤU|SỐ|NGHĨ|ĐẾM|KẾT|HẾT BẢNG|KIỂU|TÊN|TIÊU ĐỀ|CẢNH|KỂ|KE|DẪN|LỜI KỂ|NGƯỜI KỂ|BẢNG|CHỮ|CẬN|VAI|NHẠC|GIỌNG KỂ|NGUỒN|KIỂM TRA|GHI CHÚ|THỂ LOẠI|KỊCH BẢN.*|THỜI LƯỢNG|THÔNG ĐIỆP|LỜI MỜI|PHẦN)$/iu;
  const daC = L.findIndex(l => /^#?\s*Cảnh\s+\d+(\s*[–—:.-]|\s*$)/i.test(l)); if (daC > 0) { for (let i = 0; i < daC; i++) { const q = L[i].match(/^#?\s*(?:kịch bản|tập)[^:]*:\s*(.+)/i) || L[i].match(/^(?:TÊN|TIÊU ĐỀ)\s*:\s*(.+)$/i); if (q) kb.ten = q[1].trim(); L[i] = ''; } }
  const coCanh = L.some(l => /^CẢNH\s*:/i.test(l)), coVai = L.some(l => DAU.test(l) || /^VAI\s*:/i.test(l));
  if (!coVai) { const t = L.join('\n'); for (const n of ['Nam', 'Mẹ', 'Bố', 'Lan', 'Tuấn']) if (new RegExp('(^|[^\\p{L}])' + n + '(?![\\p{L}])', 'u').test(t)) vai(n); }
  for (let i = 0; i < L.length; i++) {
    let l = L[i], m; if (!l || /^-{3,}$/.test(l)) { noiTiep = null; continue; }
    if (hai && hai.doc(l)) continue;
    if ((m = l.match(/^(?:TÊN|TIÊU ĐỀ)\s*:\s*(.+)$/i))) { kb.ten = boThe(m[1]); continue; }
    if ((m = l.match(/^NHẠC\s*:\s*(.+)$/i))) { const b = bo(m[1]); kb.nhac = /tuoi|vui/.test(b) ? 'tuoi_sang' : /tat|khong/.test(b) ? 'tat' : /nhe/.test(b) ? 'nhe_nhang' : 'tram_lang'; continue; }
    if ((m = l.match(/^GIỌNG KỂ\s*:\s*(.+)$/i))) { kb.ke = m[1].trim(); continue; }
    if (/^VAI\s*:/i.test(l)) continue;
    if ((m = l.match(/^KIỂU\s*:\s*(.+)$/i))) { kb.kieu = /tranh|chi tiet/.test(bo(m[1])) ? 'tranh' : /phim|dien anh/.test(bo(m[1])) ? 'phim' : 'que'; if (/san khau/.test(bo(m[1]))) kb.sk = 1; continue; }
    if ((m = l.match(/^NHÃN\s*:\s*(.*)$/i))) { if (/^(tắt|bỏ|không)?$/i.test(m[1].trim())) kb.nhan = {}; else { kb.nhan = { ...(kb.nhan || {}) }; m[1].split(/[|;]/).forEach(p => { const k = p.indexOf('='); if (k < 0) return; const a = p.slice(0, k).trim(), v = boThe(p.slice(k + 1)); if (!a) return; if (v) kb.nhan[a] = v.toUpperCase(); else delete kb.nhan[a]; }); } if (sc) sc.nhan = { ...kb.nhan }; continue; } // nhãn chữ trên đầu: NHÃN: Nam = BẠN | Hùng = BẠN THÂN
    if ((m = l.match(/^LỜI MỜI\s*:\s*(.+)$/i))) { kb.moi = m[1].trim(); continue; } // câu đọc mời lưu, theo dõi ở cuối; "LỜI MỜI: tắt" để bỏ
    if ((m = l.match(/^KẾT\s*:\s*(.+)$/i))) { const q = m[1].split('|').map(x => x.trim()).filter(Boolean); can(); khung = null; day({ loai: 'ket', ket: q.map(boThe).filter(Boolean), loi: q.join('. ').replace(/([?!.,…])\.\s/g, '$1 '), d: mods('') }); noiTiep = null; continue; }
    if ((m = l.match(/^RƠI\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/i))) { cho.roi = { ai: m[1] ? vai(m[1]) : null, mon: monRoi(m[2]) || 'coc' }; continue; } // đồ trên tay rơi vỡ đúng lúc đọc chữ rơi
    if ((m = l.match(/^THẺ\s*:\s*(.+)$/i))) { cho.the = m[1].split('|').map(x => boThe(x)).filter(Boolean); continue; }
    if ((m = l.match(/^SỐ\s*:\s*(.+)$/i))) { cho.so = boThe(m[1]); continue; }
    if ((m = l.match(/^ĐẾM\s*:?\s*(\d)/i))) { cho.dem = Math.min(5, +m[1]); continue; }
    if ((m = l.match(/^NGHĨ\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/i))) { cho.nghi = { ai: m[1] ? vai(m[1]) : null, s: boThe(m[2]), v: tv(m[2]) }; continue; }
    if ((m = l.match(/^(ĐÁ RƠI|LỊCH|NGÃ RẼ|BẬC THANG)\s*(?:\([^)]*\))?\s*(?::\s*(.*))?$/i))) { const k = { 'da roi': 'da', 'lich': 'lich', 'nga re': 're', 'bac thang': 'thang' }[bo(m[1])]; let p = (m[2] || '').split('|').map(x => x.trim()).filter(Boolean); khung = { kieu: k, ten: '', ghichu: '', d: [], dau: [], moc: [] }; if (k === 'thang') khung.ten = boThe(p.shift() || '');
      if (k === 'lich' && p.length === 1) { const q = p[0].split(/\s*(?:→|->|=>|⟶|➜|\bđến\b|\btới\b)\s*/), a = (q[0] || '').match(/^(.*?)(\d+)(.*)$/), b = (q[1] || '').match(/^(.*?)(\d+)(.*)$/); if (a && b) { const u = +a[2], v = +b[2], n = Math.min(12, Math.abs(v - u)); p = Array.from({ length: n + 1 }, (_, i) => (b[1] || a[1]) + Math.round(u + (v - u) * i / Math.max(1, n)) + (b[3].trim() ? b[3] : a[3])); } else if (q.length > 1) p = q; }
      p.forEach(x => khung.d.push(hangK(x))); can(); cho.khMoi = khung; cho.hang = khung.d.map((_, q) => q); continue; }
    if ((m = l.match(/^LEO\s*:\s*(.+)$/i))) { if (khung && khung.kieu === 'thang') { khung.leo = []; m[1].split(/[|;,]/).forEach(p => { const q = p.match(/^(.+?)\s*(?:=|:|đến|tới)\s*(?:bậc\s*)?(\d+)\s*$/i); if (q) khung.leo.push({ ten: vai(q[1]), den: +q[2] }); else if (p.trim()) khung.leo.push({ ten: vai(p), den: 99 }); }); } else kb.bao.push('Dòng LEO phải nằm sau BẬC THANG, trong cùng một cảnh.'); continue; } // ai leo tới bậc mấy
    if (/^HẤT ĐÁ\s*:?/i.test(l)) { if (khung && khung.kieu === 'da') cho.hat = 1; else kb.bao.push('Dòng HẤT ĐÁ phải nằm sau ĐÁ RƠI, trong cùng một cảnh.'); continue; }
    if ((m = l.match(/^CHỌN\s*:\s*(.+)$/i))) { if (khung && khung.kieu === 're') { const x = bo(m[1]).trim(), i = khung.d.findIndex(r => bo(r.a) === x || bo(r.a).includes(x) || x.includes(bo(r.a))); cho.chon = { i: i < 0 ? 1 : i }; } else kb.bao.push('Dòng CHỌN phải nằm sau NGÃ RẼ, trong cùng một cảnh.'); continue; }
    if (/^HẾT BẢNG/i.test(l)) { khung = null; continue; }
    if ((m = l.match(/^DẤU\s*:\s*(.+)$/i))) { cho.dau = boThe(m[1]); continue; }
    if (khung && (m = l.match(/^\+\s*(.+)$/))) { khung.d.push(hangK(m[1])); (cho.hang = cho.hang || []).push(khung.d.length - 1); continue; }
    if (/^CÒN (NỮA|TIẾP)/i.test(l)) { kb.con = 1; continue; }
    if ((m = l.match(/^PHẦN\s*(?:\d+|[IVX]+)?\s*[:.\-–]\s*(.+)$/iu))) { khung = null; noiTiep = null; phanCho = { so: ++soPhan, ten: boThe(m[1]) }; if (sc && sc.y.length && !/^CẢNH\s*:/i.test(L.slice(i + 1).find(Boolean) || '')) datPhan(); continue; }
    if (/^(NGUỒN|KIỂM TRA|GHI CHÚ|THỂ LOẠI|THỜI LƯỢNG|THÔNG ĐIỆP)/i.test(l)) { if (/^KIỂM TRA/i.test(l)) het = true; if (/^NGUỒN/i.test(l) && /chuyện thật|thực tế|có thật/i.test(l)) kb.that = 1; continue; }
    if (het) continue;
    if ((m = l.match(/^CẢNH\s*:\s*(.+)$/i))) { canh(m[1]); if (!sc.nen) kb.bao.push('Chưa có bối cảnh "' + sc.mo + '", máy tạm chọn bối cảnh gần nhất.'); continue; }
    if ((m = l.match(/^#?\s*Cảnh\s+\d+\s*(?:[–—:.-]\s*(.*))?$/i))) { canh(m[1] || '', m[1] || ''); sc.tuDoan = 1; tuDo = 1; continue; }
    if ((m = l.match(/^\[([^\]]+)\]$/))) { const p = m[1].split(':'); let ai, s; if (p.length > 1) { ai = vai(p[0]); s = p.slice(1).join(':'); } else { ai = tenTrong(m[1])[0]; s = m[1].replace(ai || '', ''); } if (ai) cho.push(mods(s, ai)); continue; }
    if ((m = l.match(/^(BẢNG|HÓA ĐƠN|HOÁ ĐƠN|SO SÁNH|DANH SÁCH|BIỂU ĐỒ|MỐC|CÂN BẰNG|VÒNG TRÒN|PHỄU|TRÍCH DẪN|TIN NHẮN|KIM TỰ THÁP|ĐỒNG HỒ|SƠ ĐỒ|ĐIỆN THOẠI|NHÂN HÓA|NHÂN HOÁ|PHÁT SÓNG|MẶT CẮT|BÓNG NGHĨ|HỎI ĐÁP)\s*(?:\([^)]*\))?\s*:\s*(.+)$/i))) { // khung giải thích; các dòng bắt đầu bằng "+" hiện dần theo lời kể
      const k = { 'bang': 'bang', 'hoa don': 'hoadon', 'so sanh': 'sosanh', 'danh sach': 'ds', 'bieu do': 'cot', 'moc': 'moc', 'can bang': 'canbang', 'vong tron': 'vongtron', 'pheu': 'pheu', 'trich dan': 'trichdan', 'tin nhan': 'tinnhan', 'kim tu thap': 'kimtuthap', 'dong ho': 'dongho', 'so do': 'sodo', 'dien thoai': 'dienthoai', 'nhan hoa': 'mascot', 'phat song': 'phatsong', 'mat cat': 'matcat', 'bong nghi': 'bongnghi', 'hoi dap': 'hoidap' }[bo(m[1])], p = m[2].split('|').map(x => x.trim()).filter(Boolean); khung = { kieu: k, ten: '', ghichu: '', d: [], dau: [], moc: [] };
      p.forEach((x, q) => { const gc = x.match(/^ghi chú\s*:?\s*(.+)$/i); if (gc) khung.ghichu = boThe(gc[1]); else if (q === 0 && !/=/.test(x)) khung.ten = boThe(x); else khung.d.push(hangK(x)); }); can(); cho.khMoi = khung; cho.hang = khung.d.map((_, q) => q); continue; }
    if ((m = l.match(/^CHỮ\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/i))) { const ai = m[1] && m[1].trim(); const d = mods(''); if (ai && !kb.vai[ai]) vai(ai); day({ loai: 'chu', chu: boThe(m[2]), loi: ai ? m[2] : '', doc: ai || null, d }); noiTiep = null; continue; }
    if ((m = l.match(/^CẬN\s*:\s*(.+)$/i))) { cho.vat = tv(m[1]); if (!cho.vat) { delete cho.vat; kb.bao.push(`Chưa có hình đồ vật "${m[1].trim()}", phim bỏ qua cảnh cận này. Nhờ AI viết thêm phần HÌNH cho món đó là có.`); } continue; }
    const nhan = (o) => { for (const k of ['the', 'so', 'dem', 'nghi', 'roi']) if (cho[k]) o[k] = cho[k]; if (o.nghi && !o.nghi.ai) o.nghi.ai = o.ai || sc && sc.co[0];
      const giuK = cho.hang || cho.dau || cho.hat || cho.chon; if (cho.vat || o.the || cho.length && !cho.khMoi && !giuK) khung = cho.khMoi || null; if (o.loai === 'noi') { if (!giuK) khung = null; } if (khung) { o.khung = khung; o.hang = cho.hang || []; o.dau = cho.dau || null; o.hat = cho.hat; o.chon = cho.chon; } if (cho.vat) { o.d.co = 'vat'; o.d.vat = cho.vat; } day(o); noiTiep = o; };
    if ((m = l.match(DAU))) { let d = mods(''), mm = m[2] || ''; mm.split(',').forEach(p => { const q = p.split(':'); if (q.length > 1 && kb.vai[q[0].trim()]) cho.push(mods(q[1], q[0].trim())); else { const x = mods(p); for (const k in x) if (x[k]) d[k] = x[k]; } }); if (m[3]) nhan({ loai: 'ke', loi: m[3], d }); continue; }
    if ((m = l.match(RN)) && !CAM_TU.test(m[1].trim()) && (coCanh || kb.vai[m[1].trim()])) { const ai = vai(m[1]);
      if (sc && sc.khai && !sc.khai.includes(ai) && sc.y.concat(cho.map(d => ({ d }))).some(y => y.d && y.d.hanh === 'goidien' || (y.truoc || []).some(q => q.hanh === 'goidien'))) { // đang gọi điện: cắt sang nơi của người kia, không để hai người đứng chung phòng
        const cu = kb.canh.filter(c => c !== sc && c.co.includes(ai) && (!c.co.some(x => sc.khai.includes(x)))).pop(), moi = { ...sc, khai: [ai], co: [ai], y: [], cat: 1, nen: cu ? cu.nen : 'ky_tuc_xa', gio: cu ? cu.gio : '', mua: 0 }; if (kb.kieu !== 'tranh') { moi.nen = sc.nen; moi.gio = sc.gio; moi.doi = cu ? cu.nen : 'ky_tuc_xa'; moi.khai = [sc.khai[0], ai]; moi.co = moi.khai.slice(); } kb.canh.push(moi); sc = moi; cho = []; if (kb.kieu !== 'tranh') cho.push(mods('gọi điện', moi.co[0])); const d = mods(m[2], ai); if (!d.hanh) d.hanh = 'goidien'; nhan({ loai: 'noi', ai, loi: m[3].replace(/^["“]|["”]$/g, ''), d }); continue; }
      nhan({ loai: 'noi', ai, loi: m[3].replace(/^["“]|["”]$/g, ''), d: mods(m[2], ai) }); continue; }
    // ---- văn xuôi dán thẳng: máy tự hiểu ----
    if (/^\|/.test(l) || /^https?:/.test(l)) continue;
    if (l.startsWith('# ')) { const q = l.slice(2).match(/(?:kịch bản|tập)[^:]*:\s*(.+)/i); if (q && !kb.canh.some(c => c.y.length)) { kb.ten = boThe(q[1]); kb.canh = []; sc = null; } else if (kb.canh.some(c => c.y.length)) { het = true; } continue; }
    if ((m = l.match(/^["“](.+?)["”]$/))) { const tr = L.slice(0, i).filter(Boolean).pop() || ''; const ai = tenTrong(tr)[0] || sc && sc.co[0]; if (ai) { can(); const y = sc.y; if (y.length && /[:]$/.test(y[y.length - 1].loi) && y[y.length - 1].loi.split(/\s+/).length <= 6) y.pop(); nhan({ loai: 'noi', ai, loi: m[1], d: mods('', ai) }); continue; } }
    if (!coCanh && !tuDo && !kb.canh.length && !/[.!?…:]$/.test(l)) { if (!kb.ten) kb.ten = boThe(l); continue; }
    can(); if (noiTiep && coVai) { noiTiep.loi += ' ' + l; continue; }
    const cuoi = sc.y[sc.y.length - 1];
    if (!coVai && cuoi && cuoi.loai === 'ke' && !cuoi.dong && (cuoi.loi + ' ' + l).length < 92) { cuoi.loi += ' ' + l; if (/[:]$/.test(l)) cuoi.dong = 1; }
    else { const o = { loai: 'ke', loi: l, d: mods('') }; day(o); if (/[:]$/.test(l)) o.dong = 1; }
  }
  // ---- máy tự điền phần còn thiếu ----
  kb.canh.forEach(c => c.y = c.y.filter(y => ['chu', 'ket'].includes(y.loai) || /[\p{L}\d]/u.test(y.loi)));
  kb.canh.forEach(c => c.y.forEach(y => { if (y.loi && y.loi.includes('*')) { y.nhan = [...y.loi.matchAll(/\*([^*]+)\*/g)].map(m => m[1].trim()).filter(Boolean); y.loi = y.loi.replace(/\*/g, '').replace(/\s{2,}/g, ' '); } })); // *từ khoá* để tô màu phụ đề
  kb.canh = kb.canh.filter(c => c.y.length);
  { // câu mời ở màn kết: đọc sau câu hỏi, lúc thẻ thương hiệu hiện ra
    const k = kb.canh.flatMap(c => c.y).filter(y => y.loai === 'ket').pop(), tat = kb.moi && /^(tắt|tat|không|khong|bỏ|bo)$/i.test(kb.moi);
    if (k && !tat && !/theo dõi|follow|lưu lại/i.test(k.loi)) { k.cta = kb.moi || (kb.con ? 'Nếu thấy hay, nhớ lưu lại và theo dõi để nghe phần tiếp theo nhé.' : 'Nếu thấy hay, nhớ lưu lại và theo dõi để nghe chuyện tiếp nhé.'); k.loi = k.loi.replace(/[^?!.…]$/, '$&.') + ' ' + k.cta; } }
  kb.canh.forEach(c => c.y.forEach((y, i) => { if (y.khung && !y.hang.length && !y.dau && !y.hat && !y.chon && !c.y.slice(i + 1).some(z => z.khung === y.khung && (z.hang.length || z.dau || z.hat || z.chon))) { const dau = c.y.findIndex(z => z.khung === y.khung); if (dau !== i) y.khung = null; } }));
  const dem = {}; kb.canh.forEach(c => c.y.forEach(y => { if (y.ai) dem[y.ai] = (dem[y.ai] || 0) + 1; }));
  const tatCa = kb.canh.flatMap(c => c.y.map(y => y.loi)).join(' ');
  const tuKe = kb.ke ? Object.keys(kb.vai).filter(n => kb.vai[n].rieng && kb.vai[n].giong === kb.ke) : []; // người tự kể: vai được khai cùng giọng với GIỌNG KỂ
  const chinh = (tuKe.length === 1 && tuKe[0]) || Object.keys(kb.vai).find(n => kb.vai[n].dang === 'nam') || Object.keys(kb.vai)[0] || vai('Nam');
  { // soát phép tính trong HÓA ĐƠN: các khoản cộng trừ phải ra đúng dòng chốt
    const so = x => { const m = String(x).replace(/\s/g, '').match(/^([−–+-]?)(\d{1,3}(?:\.\d{3})+|\d+)(?![\d,.]|tr|k)/i); return m ? (/[−–-]/.test(m[1]) ? -1 : 1) * +m[2].replace(/\./g, '') : null; }, viet = v => (v < 0 ? '-' : '') + String(Math.abs(v)).replace(/\B(?=(\d{3})+$)/g, '.');
    new Set(kb.canh.flatMap(c => c.y.map(y => y.khung)).filter(B => B && B.kieu === 'hoadon')).forEach(B => { const q = B.d.findIndex(r => r.dam); if (q < 1) return; const v = B.d.slice(0, q).map(r => so(r.b)), chot = so(B.d[q].b); if (chot == null || v.includes(null)) return; const tong = v.reduce((x, y) => x + y, 0); if (tong !== chot) kb.bao.push(`Hóa đơn "${B.ten}" tính chưa khớp: cộng trừ ra ${viet(tong)} nhưng dòng "${B.d[q].a}" ghi ${B.d[q].b}. Hãy xem lại số.`); }); }
  kb.chinh = chinh; kb.toi = /(^|[^\p{L}])tôi(?![\p{L}])/iu.test(kb.canh.flatMap(c => c.y.filter(y => y.loai === 'ke').map(y => y.loi)).join(' '));
  if (!kb.ke) kb.ke = kb.toi ? kb.vai[chinh].giong : 'Thiện Minh';
  if (!kb.ten) kb.ten = 'AI Video Studio';
  if (!kb.nhac) kb.nhac = /buồn|khóc|mẹ|nhớ|nợ/i.test(tatCa) ? 'tram_lang' : 'nhe_nhang';
  let truoc = null;
  const NEN_2D_XOAY = [
    'van_phong_hien_dai', 'van_phong_open_space', 'phong_hop_kinh', 'quan_ca_phe_hien_dai',
    'chung_cu_hien_dai', 'van_phong_pantry', 'phong_khach', 'pho_viet', 'studio_quay_phim',
    'phong_hop_lon', 'van_phong_dem', 'cafe_cua_so_mua', 'cafe_san_vuon', 'nha_hang_sang',
    'toa_an', 'truong_quay_thoi_su', 'phong_lab_ai', 'can_ho_penthouse', 'san_giao_dich',
    'nha_sach_hien_dai', 'san_khau_dien_thuyet', 'cong_vien', 'hem_nho_dem', 'trong_xe_hoi',
    'khoang_may_bay', 'buong_lai', 'vu_tru', 'may_bay_cat_lop', 'tram_phat_song',
    'xom_nha_cua_so', 'nen_tia_sang',
  ];
  const NEN_NHOM_2D = {
    van_phong: ['van_phong_hien_dai', 'van_phong_open_space', 'van_phong_hanh_lang', 'van_phong_le_tan', 'van_phong_pantry', 'van_phong_ban_cong', 'van_phong_dem', 'van_phong', 'vp_open_space', 'vp_tang_ca_dem', 'vp_hanh_lang', 'vp_pantry', 'vp_le_tan', 'vp_ban_cong'],
    phong_hop: ['phong_hop_lon', 'phong_hop_kinh', 'phong_hop_hoi_dong', 'phong_hop_nho', 'vp_hop_kinh', 'vp_hop_hd_dem'],
    cafe: ['quan_ca_phe_hien_dai', 'cafe_cua_so_mua', 'cafe_san_vuon', 'cafe_quay_bar', 'quan_tra_sua', 'cafe_mua_dem'],
    nha_hang: ['nha_hang_sang', 'quan_an', 'quan_an_dai', 'quan_pho_viet', 'bep_quan', 'can_tin'],
    benh_vien: ['benh_vien', 'hanh_lang_benh_vien_dem', 'phong_kham_bac_si', 'phong_kham_nha_khoa', 'hanh_lang_bv_dem', 'phong_kham_bs', 'phong_cap_cuu', 'nha_thuoc_spa'],
    nha_o: ['phong_khach', 'chung_cu_hien_dai', 'can_ho_penthouse', 'phong_bep_hien_dai', 'phong_lam_viec_tai_nha', 'phong_ngu', 'ky_tuc_xa', 'xom_tro', 'nha_que', 'chung_cu_sang', 'penthouse_dem', 'bep_hien_dai', 'home_office', 'phong_ngu_hien_dai', 'ban_cong_cc_dem', 'hanh_lang_cc'],
    toa_an: ['toa_an', 'phong_tham_van', 'ngan_hang', 'so_di_dan', 'dai_su_quan', 'buu_dien'],
    truong_hoc: ['lop_hoc', 'lop_hoc_hien_dai', 'thu_vien', 'thu_vien_sach', 'san_truong', 'san_truong_vn', 'cong_dai_hoc', 'truong_cap3', 'lop_tieng_viet', 'nha_sach_hien_dai', 'ky_tuc_xa_sv'],
    duong_pho: ['pho_viet', 'pho_dai', 'pho_dai_ngay', 'ngo_dai', 'cho_dem', 'pho_mua_bao', 'hem_nho_dem', 'cho', 'tra_da', 'ben_xe', 'tram_xe_buyt', 'trong_xe_hoi'],
    cong_vien: ['cong_vien', 'bai_bien_hoang_hon', 'bien_dai', 'bo_song', 'khu_du_lich_nui', 'doi_che', 'nong_trai', 'ruong_lua', 'lang_que', 'san_thuong', 'cau_vuot'],
    cung_dinh: ['dai_dien', 'ngu_hoa_vien', 'khue_phong', 'san_hoang_cung', 'nha_lao_co', 'pho_co', 'dao_quan', 'hieu_thuoc_nam', 'den_dai'],
    nha_kho: ['nha_kho', 'kho_dong_hang', 'xuong_dai_loan', 'xuong_nhat', 'xuong_thuc_pham', 'cong_truong'],
    khach_san: ['can_ho_penthouse', 'penthouse_dem', 'nha_hang_sang', 'san_bay', 'ga_dai_bac', 'san_ga', 'tau_dien', 'showroom_oto'],
    san_khau: ['san_khau_dien_thuyet', 'san_khau', 'truong_quay_thoi_su', 'studio_quay_phim', 'phong_livestream', 'phong_nhac', 'san_bong_da', 'nen_tia_sang'],
    cong_nghe: ['phong_lab_ai', 'khu_cong_nghe_cao', 'san_giao_dich', 'studio_quay_phim', 'van_phong_hien_dai', 'phong_lam_viec_tai_nha', 'phong_hop_kinh', 'vu_tru', 'tram_phat_song', 'nen_tia_sang'],
    giai_thich: ['khoang_may_bay', 'buong_lai', 'vu_tru', 'may_bay_cat_lop', 'tram_phat_song', 'xom_nha_cua_so', 'nen_tia_sang'],
    ...(window.VP_SCENES ? window.VP_SCENES.nichePools() : {}),
  };
  const baseNen2D = id => String(id || '').split('__')[0];
  const used2D = [], usedBases2D = [];
  const xoay2D = (q, hintText) => {
    const prev = used2D.length ? used2D[used2D.length - 1] : '';
    const prevBase = usedBases2D.length ? usedBases2D[usedBases2D.length - 1] : '';
    const qb = baseNen2D(q);
    if (q && !used2D.includes(q) && qb !== prevBase) return q;
    const candSet = new Set();
    for (const pool of Object.values(NEN_NHOM_2D)) {
      if (!pool.some(it => it === q || baseNen2D(it) === qb)) continue;
      pool.forEach(it => { if (NEN[it]) candSet.add(it); });
    }
    const cands = [...candSet];
    const t1 = cands.find(it => !used2D.includes(it) && !usedBases2D.includes(baseNen2D(it)));
    if (t1) return t1;
    const t2 = cands.find(it => !used2D.includes(it) && baseNen2D(it) !== prevBase);
    if (t2) return t2;
    if (window.VP_SCENES && hintText) {
      const vp = window.VP_SCENES.match(hintText, used2D);
      if (vp && NEN[vp.id] && !used2D.includes(vp.id) && baseNen2D(vp.id) !== prevBase) return vp.id;
    }
    const t3 = cands.filter(it => it !== prev);
    if (t3.length) {
      let best = t3[0], bestIdx = Infinity;
      for (const it of t3) {
        const li = used2D.lastIndexOf(it);
        if (li < bestIdx) { bestIdx = li; best = it; }
      }
      return best;
    }
    const fb = NEN_2D_XOAY.find(it => NEN[it] && !used2D.includes(it) && baseNen2D(it) !== prevBase)
      || NEN_2D_XOAY.find(it => NEN[it] && it !== prev);
    return fb || q || 'van_phong_hien_dai';
  };
  kb.canh.forEach((c, i) => {
    const hintText = [c.mo, c.tieu, c.y.map(y => y.loi).join(' ')].filter(Boolean).join(' ');
    if (!c.nen) {
      const hit = timNen(c.tieu) || timNen(c.y.map(y => y.loi).join(' '));
      if (hit) c.nen = xoay2D(hit, hintText);
      else {
        const fresh = NEN_2D_XOAY.find(it => NEN[it] && !used2D.includes(it) && baseNen2D(it) !== (usedBases2D[usedBases2D.length - 1] || ''));
        c.nen = fresh || NEN_2D_XOAY[(i + (NEN_2D_XOAY[i % NEN_2D_XOAY.length] === truoc ? 1 : 0)) % NEN_2D_XOAY.length];
      }
    } else {
      c.nen = xoay2D(c.nen, hintText);
    }
    const rawLbl = String(c.mo || c.tieu || (NEN[c.nen] && NEN[c.nen].ten) || '').replace(/\s+/g, ' ').trim();
    c.locLabel = boThe(rawLbl).toUpperCase();
    used2D.push(c.nen);
    usedBases2D.push(baseNen2D(c.nen));
    truoc = c.nen;
    c.y.forEach(y => { if (y.loai === 'ke') { const t = tenTrong(y.loi); if (!coCanh) t.slice(0, 3).forEach(n => { if (!c.co.includes(n) && c.co.length < 3) c.co.push(n); }); y.chu = t[0] || ((/(^|\s)(tôi|em|mình)(\s|,|$)/i.test(y.loi)) ? chinh : null); if (y.chu === chinh && !c.co.includes(chinh) && c.co.length < 3 && !coCanh) c.co.push(chinh); } });
    if (!c.co.length) c.co.push(chinh);
    c.co = c.co.slice(0, 4);
    let daVat = 0;
    c.y.forEach(y => {
      const ai = y.ai || y.chu;
      if (!y.d.cam) { const k = tim(CAM.slice(0, 8), y.loi); if (k && (y.loai === 'noi' || ai)) y.d.cam = k; }
      if (y.loai === 'ke' && ai && c.co.includes(ai)) { if (!y.d.ai) y.d.ai = ai; if (!coCanh && !y.d.hanh && !y.truoc.some(q => q.ai === ai)) y.d.hanh = tim(HANH_DOAN, y.loi); }
      if (!coCanh && y.loai === 'noi' && !y.d.hanh && /điện thoại|gọi điện|gọi về/i.test(c.tieu + ' ' + c.y.map(q => q.loi).join(' '))) y.d.hanh = 'goidien';
      if (!coCanh && !daVat && !y.d.co && y.loai === 'ke') { const v = tim(VAT, y.loi); if (v) { y.d.co = 'vat'; y.d.vat = v; daVat = 1; } }
    });
  });
  if (kb.kieu === 'phim') hopCanh(kb, tenTrong); else kb.canh.forEach(c => { for (const k of ['nen', 'doi']) while (c[k] && NEN[c[k]].moi) c[k] = NEN[c[k]].gan || 'pho_viet'; }); // kiểu cũ chưa có nền mới: dùng nơi gần nhất
  if (kb.sk) { kb.kieu = 'que'; kb.canh.forEach(c => { c.nen = 'san_khau'; if (c.doi) c.doi = 'san_khau'; c.gio = ''; c.mua = 0; }); kb.bao = kb.bao.filter(b => !/^Chưa có bối cảnh/.test(b)); } // sân khấu: mọi cảnh trên cùng một sân khấu tối
  else if (kb.canh.some(c => c.nen === 'san_khau' || c.doi === 'san_khau')) kb.kieu = 'que';
  return kb;
}

/* Kiểu phim: cho diễn xuất khớp lời. Lời kể nhắc việc gì thì người trong lời làm đúng việc đó; cảnh nào chưa giao việc thì làm việc hợp với nơi đó. */
const MON = [['coc', /(cốc|ly|tách|chén trà)/i], ['bat', /(bát|chén|đĩa|tô)/i], ['dt', /điện thoại/i], ['hop', /(hộp cơm|cặp lồng)/i]], monRoi = t => (MON.find(x => x[1].test(t)) || [])[0];
const VIEC = { xuong_dai_loan: 'lamviec', xuong_nhat: 'lamviec', xuong_thuc_pham: 'lamviec', kho_dong_hang: 'vac', nha_kho: 'vac', cong_truong: 'vac', bep_quan: 'ruabat', bep_nha: 'nauan', lop_hoc: 'hoc', lop_tieng_viet: 'hoc', thu_vien: 'hoc', san_bay: 'keovali', ga_dai_bac: 'keovali', ben_xe: 'keovali', tau_dien: 'dungtau', tau_dem: 'dungtau', xe_buyt: 'dungtau', lang_que: 'dapxe', ruong_lua: 'dapxe', pho_dai: 'dibo', pho_dai_ngay: 'dibo', ngo_dai: 'dibo', cho_dem: 'dibo', pho_mua_bao: 'cheo', cong_dai_hoc: 'dibo', can_tin: 'an', quan_an_dai: 'an', phong_tro_dai: 'maytinh', quan_tra_sua: 'uongts', han_pho_dem: 'dibo', han_pho_ngay: 'dibo', han_ngo_doc: 'dibo', han_cho: 'dibo', han_phong_tro: 'maytinh', han_ky_tuc_xa: 'hoc', han_goshiwon: 'hoc', han_san_thuong: 'nhinxa', han_cong_dai_hoc: 'dibo', han_san_truong: 'dibo', han_lop_hoc: 'hoc', han_thu_vien: 'hoc', han_san_ga: 'dibo', han_tau_dien: 'dungtau', han_san_bay: 'keovali', han_cua_hang: 'an', han_quan_thit: 'an', han_leu_an_dem: 'an', han_bep_quan: 'ruabat', han_xuong: 'lamviec', han_nha_kinh: 'dibo', han_kho_hang: 'vac', han_cong_truong: 'vac', han_pho_tuyet: 'dibo', han_song: 'dapxe', han_cung_dien: 'dibo', han_lang_co: 'dibo' };
const PHU_DINH = /(không|chưa|chẳng|đừng|khỏi|hết|thôi|ngừng|quên|cấm)(\s+[\p{L}]+){0,1}\s*$/iu;
function viecTrong(loi) { const x = loi.normalize('NFC').toLowerCase(), h = tim(HANH_DOAN, x); if (!h) return null; const w = (HANH_DOAN.find(z => z[1] === h) || [''])[0].split('|').find(z => x.includes(z)); return w && PHU_DINH.test(x.slice(0, x.indexOf(w))) ? null : h; }
function hopCanh(kb, tenTrong) { kb.canh.forEach(c => { const co = {}; c.y.forEach(y => { [...(y.truoc || []), y.d].forEach(d => { if (d && (d.hanh || d.mo != null)) co[d.ai || y.ai || y.chu || c.co[0]] = 1; }); });
  c.y.forEach(y => { if (y.loai !== 'ke' || y.khung || y.d.hanh) return; const ai = y.d.ai || (c.co.length === 1 ? c.co[0] : null); if (!ai || !c.co.includes(ai) || y.truoc.some(q => q.hanh && (!q.ai || q.ai === ai))) return; const h = viecTrong(y.loi); if (h && !['ra', 'vao'].includes(h)) { y.d.ai = ai; y.d.hanh = h; co[ai] = 1; } });
  c.y.forEach(y => { if (y.roi || !y.loi || y.loai !== 'ke') return; const x = y.loi.normalize('NFC'), i = x.search(/(rơi|tuột)(?![\p{L}])/iu); if (i < 0 || PHU_DINH.test(x.slice(0, i))) return; const mon = monRoi(x.slice(0, i)); if (mon) y.roi = { ai: null, mon }; });
  c.y.forEach(y => { if (!y.roi) return; const x = bo(y.loi || ''); y.roi.ai = y.roi.ai || c.co.find(n => has(x, bo(n))) || y.ai || c.co[0]; y.d.hanh = null; y.d.co = 'toan'; });
  const h = VIEC[c.nen], ai = c.co.includes(kb.chinh) ? kb.chinh : c.co[0], y0 = c.y[0], ngan = ['dibo', 'dapxe', 'dayxe']; if (h && y0 && !c.doi && !y0.khung && !['ket', 'chu'].includes(y0.loai) && !co[ai] && !((ngan.includes(h) || h === 'maytinh') && c.co.length > 1) && !(DANG[kb.vai[ai].dang].cho)) y0.truoc.unshift({ ai, cam: null, hanh: h, co: null, vat: null, lang: 0, chot: 0 });
  if (!c.doi && y0 && !y0.khung && c.y.some(y => [...(y.truoc || []), y.d].some(d => d && d.hanh === 'an'))) c.co.forEach(n => { if (!co[n] && !DANG[kb.vai[n].dang].cho && !c.y.some(y => [...(y.truoc || []), y.d].some(d => d && d.hanh && (d.ai || y.ai) === n))) y0.truoc.unshift({ ai: n, cam: null, hanh: 'ngoi', co: null, vat: null, lang: 0, chot: 0 }); });
  if (!c.doi && c.co.length > 1) c.y.forEach(y => { const x = [...(y.truoc || []), y.d].find(d => d && ['dapxe', 'laixe'].includes(d.hanh)); if (!x) return; const ai = x.ai || y.ai || c.co[0]; c.co.forEach(n => { if (n !== ai && !DANG[kb.vai[n].dang].cho && !c.y.some(z => [...(z.truoc || []), z.d].some(d => d && d.hanh && (d.ai || z.ai) === n))) y.truoc.push({ ai: n, cam: null, hanh: x.hanh, huong: x.huong, co: null, vat: null, lang: 0, chot: 0 }); }); }); // một người đạp xe thì người đi cùng cũng có xe
  c.y.forEach(y => [...(y.truoc || []), y.d].forEach(d => { if (d && d.hanh === 'motu' && (/(trứng|tủ lạnh|sữa|rau|thịt|cơm|đồ ăn|nước ngọt|kim chi)/iu.test((y.loi || '').normalize('NFC')) || DUONG[c.nen] && (DUONG[c.nen].cho || {}).motulanh)) d.hanh = 'motulanh'; }));
  const nhac = {}; c.y.forEach(y => { if (y.loai !== 'ke' || !y.loi) return; const x = y.loi.toLowerCase(); for (const [id, n] of Object.entries(NEN)) if (id !== c.nen && id !== c.doi && !nhac[id]) { const w = n.k.split('|').find(z => z.split(' ').length > 1 && new RegExp('(ở|tại|trong|ngoài|đến|tới) ' + z + '(?![\\p{L}])', 'u').test(x)); if (w && !NEN[c.nen].k.includes(w)) { nhac[id] = 1; kb.bao.push(`Lời kể nhắc "${w}" nhưng cảnh đang ở ${NEN[c.nen].ten.toLowerCase()}. Nếu chuyện xảy ra ở đó, thêm dòng CẢNH: ${n.ten.toLowerCase()}.`); } } }); }); }

// chia phụ đề theo dấu câu, câu dài thì chẻ đều để không rớt chữ lẻ
/* tô từ khoá trong phụ đề: số và đơn vị đi kèm, tên nhân vật, vài từ đắt, và chữ đặt giữa *dấu sao* trong kịch bản */
const DON_VI = /^(tuổi|triệu|nghìn|ngàn|tỷ|tỉ|đồng|đô|tệ|man|vạn|năm|tháng|tuần|ngày|giờ|phút|km|cây|lần|người|kg|cân|điểm|%)$/;
const TU_DAT = ['tiền', 'nợ', 'giàu', 'nghèo', 'lừa', 'bí mật', 'sự thật', 'không bao giờ', 'duy nhất', 'lần đầu', 'cuối cùng'];
const tron = w => w.toLowerCase().replace(/[^\p{L}\d%]/gu, '');
function danhTuKhoa(ds, nhan, ten) { const tach = x => x.split(/\s+/).map(tron).filter(Boolean), cum = [...(nhan || []), ...TU_DAT].map(tach).concat(ten.filter(x => !/^(mẹ|má|bố|ba|bà|ông|em|anh|chị|cô|chú|bác|dì|cậu|mợ|thím)$/i.test(x.trim())).map(x => Object.assign(tach(x), { hoa: 1 }))).filter(x => x.length); // tên nhân vật chỉ tô khi viết hoa như tên riêng (Cô Tám, không tô chữ mẹ thường)
  ds.forEach(L => { let n = 0; for (let i = 0; i < L.length && n < 2; i++) { const w = tron(L[i].w); if (/\d/.test(w)) { L[i].k = 1; if (L[i + 1] && DON_VI.test(tron(L[i + 1].w))) L[++i].k = 1; n++; continue; }
    const c = cum.find(x => (!x.hoa || /^\p{Lu}/u.test(L[i].w) && !(L[i - 1] && /^\p{Lu}/u.test(L[i - 1].w))) && x.every((z, q) => L[i + q] && tron(L[i + q].w) === z)); if (c) { for (let q = 0; q < c.length; q++) L[i + q].k = 1; i += c.length - 1; n++; } } }); }
function chiaPhu(loi) { loi = boThe(loi); const MAX = 50, vu = loi.match(/[^.!?…,;:]+[.!?…,;:]*["”]?/g) || [loi], ra = []; for (let v of vu) { v = v.trim(); if (!v) continue; const c = ra[ra.length - 1]; if (c && (c + ' ' + v).length <= MAX && !/[.!?…]$/.test(c) || c && !/[.!?…]$/.test(c) && (v.length < 9 || c.length < 9) && (c + ' ' + v).length <= MAX + 6) { ra[ra.length - 1] = c + ' ' + v; continue; } if (v.length <= MAX) { ra.push(v); continue; } const t = v.split(/\s+/), n = Math.ceil(v.length / MAX), d = v.length / n; let cur = ''; for (const w of t) { if (cur && cur.length + w.length / 2 > d && ra.length >= 0) { ra.push(cur); cur = w; } else cur = cur ? cur + ' ' + w : w; } if (cur) { if (cur.length < 12 && ra.length) ra[ra.length - 1] += ' ' + cur; else ra.push(cur); } } return ra; }

/* ================= DÒNG THỜI GIAN ================= */
const soTieng = s => boThe(s).split(/\s+/).filter(Boolean).length;
const uoc = y => y.loi ? Math.max(.9, soTieng(y.loi) / 3.9) : 2;
function loiCua(kb) { // danh sách câu cần đọc
  const r = []; kb.canh.forEach((c, i) => c.y.forEach((y, j) => { if (y.loi) r.push({ i, j, loi: y.loi, ai: y.ai || null, nu: y.loai === 'noi' && DANG[kb.vai[y.ai]?.dang]?.nu ? 1 : 0, giong: y.loai === 'noi' ? kb.vai[y.ai].giong : y.doc ? kb.vai[y.doc].giong : kb.ke, loai: y.loai, cam: y.d.cam }); })); return r; }
const nangNhat = (B, hang) => { if (!B || B.kieu !== 'hoadon' || !hang || hang.length !== 1) return -1; let q = -1, v = 0; B.d.forEach((r, i) => { if (r.dam || !doSo(r.b)) return; const x = +String(r.b).replace(/\D/g, '') || 0; if (x > v) { v = x; q = i; } }); return hang[0] === q ? q : -1; };
/* phụ đề từng chữ: chia giờ cho từng từ theo tiếng thật.
   nh = các đoạn có tiếng [[đầu, cuối], …] (giây, tính từ đầu câu). Chỗ giọng ngắt được ghim vào dấu câu gần nhất. */
function chiaTu(cum, d, nh) { const tu = []; cum.forEach((c, q) => c.split(/\s+/).filter(Boolean).forEach(w => { const so = (w.match(/\d/g) || []).length; tu.push({ w, q, n: so ? so * 4 : 3 + .35 * Math.min(6, w.replace(/[^\p{L}]/gu, '').length), dau: /[.,;:!?…]["”]?$/.test(w) }); }));
  const D = nh && nh.length ? nh : [[0, d]], V = D.reduce((z, x) => z + x[1] - x[0], 0), tong = tu.reduce((z, x) => z + x.n, 0) || 1; let c = 0; tu.forEach(x => { c += x.n / tong; x.c = c; });
  const ghim = [[0, 0]]; let v = 0; for (let j = 0; j < D.length - 1; j++) { v += D[j][1] - D[j][0]; let hay = null; tu.slice(0, -1).forEach(x => { const l = Math.abs(x.c * V - v); if (x.dau && x.c > ghim[ghim.length - 1][0] + 1e-6 && l < .5 && (!hay || l < hay[0])) hay = [l, x.c]; }); if (hay) ghim.push([hay[1], v]); } ghim.push([1, V]);
  const sang = x => { let k = 1; while (k < ghim.length - 1 && ghim[k][0] < x - 1e-9) k++; const [a, va] = ghim[k - 1], [b, vb] = ghim[k]; return va + (vb - va) * (x - a) / Math.max(1e-9, b - a); };
  const gio = (x, dau) => { let z = 0; for (let j = 0; j < D.length; j++) { const l = D[j][1] - D[j][0]; if (j === D.length - 1 || (dau ? x < z + l - 1e-6 : x <= z + l + 1e-6)) return D[j][0] + Math.max(0, x - z); z += l; } };
  let tr = 0; tu.forEach(x => { x.a = gio(sang(tr), 1); x.b = gio(sang(x.c), 0); tr = x.c; }); return tu; }
const VAT_CHEN = VAT.map(([k, v]) => [k.split('|').filter(w => !['thư', 'lịch', 'mì', 'vé', 'vở', 'cuộc gọi', 'xe ôm'].includes(w)).join('|'), v]);
function vatTrong(loi) { const x = loi.normalize('NFC').toLowerCase(), v = tim(VAT_CHEN, x); if (!v || v === 'dien_thoai' && !/mẹ[^.]{0,14}gọi|gọi[^.]{0,8}mẹ/.test(x)) return null; const w = (VAT_CHEN.find(z => z[1] === v) || [''])[0].split('|').filter(z => x.includes(z)).sort((a, b) => b.length - a.length)[0]; return { v, k: w ? x.indexOf(w) / x.length : .4 }; }
function build(kb, dai, nhip) { let vatCu = null;
  const Q = kb.kieu !== 'tranh', Pm = kb.kieu === 'phim', tl = { kb, pk: [], shots: [], phu: [], bong: [], nguoi: [], am: [], noi: [], canh: [], phan: [], T: 0 }; let t = .25, n = 0;
  const am = (ten, luc, to) => tl.am.push({ ten, t: +luc.toFixed(3), to: to == null ? 1 : to });
  const khongKe = !kb.canh.some(c => c.y.some(y => y.loai === 'ke')); // kịch bản toàn lời thoại (như hai con chó): lời thoại cũng lên phụ đề
  const transPoolKC = ['whip_pan', 'shutter_wipe', 'paper_flip', 'cinema_fade'];
  let prevTransKC = '';
  kb.canh.forEach((c, ci) => {
    const N = NEN[c.nen], t0 = ci ? t : 0, k = c.co.length, kc = (k === 1 ? 0 : Pm ? (k === 2 ? 390 : k === 3 ? 320 : 285) : Q ? (k === 2 ? 600 : k === 3 ? 470 : 400) : k === 2 ? 490 : 380) * (c.co.some(x => DANG[kb.vai[x].dang].cho) ? 1.3 : 1);
    let transType = '';
    if (ci > 0 && !c.cat) {
      transType = transPoolKC.find((tr, idx) => idx === (ci % transPoolKC.length) && tr !== prevTransKC) || transPoolKC.find(tr => tr !== prevTransKC) || 'paper_flip';
      prevTransKC = transType;
    }
    const cs = { i: ci, nhan: c.nhan, nen: c.nen, locLabel: c.locLabel || '', transType, gio: c.gio, mua: c.mua, tuyet: c.tuyet, ban: c.ban, den: c.den, cat: c.cat, doi: Q && k > 1 ? c.doi : null, t0, t1: 0, amb: c.mua ? 'mua' : c.gio === 'dem' && N.amb === 'que' ? 'dem' : N.amb };
    const A = c.co.map((ten, q) => ({ ten, dang: kb.vai[ten].dang, x: Pm && c.doi && k > 1 ? NEN[q ? c.doi : c.nen].fx : (Q && !Pm ? QX : N.fx) + (q - (k - 1) / 2) * kc, f: k === 1 ? 1 : q < k / 2 ? 1 : -1, ci, ev: [{ t: t0 - 9, hanh: 'dung', cam: 'thuong' }] }));
    if (Pm && k > 2) { const mo = A.filter(a => c.y.some((y, i) => i < 1 && (y.truoc || []).some(d => d.mo === 1 && d.ai === a.ten))); mo.forEach(a => { a.x += (a.x < N.fx ? -1 : 1) * 95; }); if (mo.length) { const lech = A.reduce((z, a) => z + a.x, 0) / k - N.fx; A.forEach(a => { a.x -= lech; }); } } // người bị quên đứng tách ra
    cs.A = A; tl.canh.push(cs); const tim_ = x => A.find(a => a.ten === x); if (ci && !c.cat) { am('vut', t0 - .14, .75); t += .18; }
    let truocShot = null;
    const dat = (d, luc) => { const a = d.ai && tim_(d.ai); if (a && d.mo != null) (a.mo = a.mo || []).push({ t: luc - t0 < .7 ? t0 - 9 : luc, v: d.mo }); if (!a || !(d.hanh || d.cam)) return; const cu = a.ev[a.ev.length - 1]; const h = d.hanh || (GIU.has(cu.hanh) || Q && DI[cu.hanh] ? cu.hanh : 'dung');
      if (h === 'vao') { a.ev.forEach(e => e.an = 1); for (let s = 0; s < 4; s++) am('buoc', luc + s * .3, .6); } if (h === 'ra') { a.ra = luc; for (let s = 0; s < 4; s++) am('buoc', luc + s * .3, .6); }
      a.ev.push({ t: luc, hanh: h, cam: d.cam || (d.hanh ? (cu.cam === 'khoc' ? 'buon' : cu.cam) : 'thuong'), ...(d.huong ? { huong: d.huong } : {}) });
      if (h === 'goidien' && cu.hanh !== 'goidien') am('chuong', luc - .1, .7); if (h === 'demtien' || h === 'duatien') am('tien', luc + .25, .8); if (h === 'motu') am('tu', luc + .3, .9); if (h === 'giatminh') am('boong', luc, .5); if (h === 'ruabat') am('nuoc', luc, .5); if (h === 'vac' || h === 'lamviec') am('may', luc + .3, .5); if (h === 'keovali') am('vali', luc, .5); if (h === 'doc' || h === 'hoc') am('giay', luc + .15, .7);
      if (h === 'duatien' && A.length > 1) { const b = A.find(z => z !== a); const l = b.ev[b.ev.length - 1]; b.ev.push({ t: luc + .5, hanh: 'nhan', cam: l.cam }); }
      if (h === 'om' && A.length > 1) { const b = A.find(z => z !== a); b.ev.push({ t: luc + .1, hanh: 'om', cam: b.ev[b.ev.length - 1].cam }); } };
    c.y.forEach((y, yi) => {
      const d = y.loi ? (dai ? dai[n] : uoc(y)) : (y.loai === 'chu' ? (y.phan ? 2.8 : 1.9) : 1.5); if (y.loi) n++;
      const ro = (y.truoc || []).filter(q => !y.d.ai || q.ai === y.d.ai); if (y.loai === 'ke' && ro.length) y.d = { ...y.d, cam: ro.some(q => q.cam) ? null : y.d.cam, hanh: ro.some(q => q.hanh) ? null : y.d.hanh }; // chỉ dẫn [Tên: …] đứng trên lời máy tự đoán
      if (Pm && DUONG[c.nen]) [...(y.truoc || []), y.d].forEach(q => { if (q && !q.huong && DI_SAU.has(q.hanh) && XA_LOI.test((y.loi || '').normalize('NFC').toLowerCase())) q.huong = 'xa'; }); (y.truoc || []).forEach(q => dat(q, t - .1)); dat(y.d, t - .05);
      const a = y.ai && tim_(y.ai); if (a && !y.d.hanh && !GIU.has(a.ev[a.ev.length - 1].hanh) && !(Q && DI[a.ev[a.ev.length - 1].hanh])) a.ev.push({ t: t - .05, hanh: 'noi', cam: y.d.cam || a.ev[a.ev.length - 1].cam });
      y.t0 = t; y.t1 = t + d; const s0 = t, e0 = t + d, chot = Q && y.d.chot && y.loi ? .42 : 0, nghi = chot + (y.d.lang ? y.d.lang : (y.loai === 'noi' ? .10 : .09) + (yi === c.y.length - 1 ? .14 : 0) + (y.khung ? (y.khung.d.length && y.hang.some(q => y.khung.d[q].dam) || y.dau ? .55 : .26) : 0) + (y.dem ? y.dem * .9 : 0) + (y.hat || y.chon ? Math.max(.45, 2.2 - d) : 0) + (y.khung && y.khung.kieu === 'thang' && y.hang.includes(y.khung.d.length - 1) ? .55 : 0) + (y.the ? .48 : 0) + (y.so ? .22 : 0) + (y.nghi && !y.dem ? (y.loai === 'noi' ? .95 : .32) : 0) + (y.loai === 'ket' ? 1.0 : 0) + (nangNhat(y.khung, y.hang) >= 0 ? .48 : 0));
      if (y.loi) tl.noi.push({ t: s0, d, ai: y.ai, loai: y.loai });
      // cỡ cảnh
      let co = y.d.co, dich = y.ai || Pm && ((y.truoc || []).filter(q => q.hanh && tim_(q.ai)).pop() || {}).ai || (y.d.ai && tim_(y.d.ai) ? y.d.ai : null) || ((y.truoc || [])[0] || {}).ai || null;
      const manh = ['khoc', 'buon', 'ngac', 'lo', 'am'].includes(y.d.cam), ng = ['motu', 'keovali', 'vac', 'lamviec', 'ruabat', 'vao', 'ra', 'om', 'duatien', 'mung', 'guc'].includes(y.d.hanh) || (y.truoc || []).some(q => ['motu', 'keovali', 'vac', 'lamviec', 'ruabat', 'vao', 'ra', 'om', 'duatien', 'mung', 'guc'].includes(q.hanh));
      if (!co) {
        if (y.loai === 'chu') co = 'chu';
        else if (Q && !Pm) {
          if (!c.doi && !y.nghi && !y.the && !y.khung && y.loai !== 'ket') {
            const shotCycle = ['toan', 'trung', 'can'];
            if (yi === 0 || ng) co = 'toan';
            else if (y.loai === 'noi') co = manh ? 'can' : shotCycle[(yi + ci) % 3];
            else co = dich ? (manh ? 'can' : shotCycle[(yi + ci + 1) % 3]) : 'toan';
            if (truocShot && truocShot.ci === ci && truocShot.co === co && truocShot.dich === dich) {
              co = co === 'can' ? 'trung' : co === 'trung' ? (manh ? 'can' : 'toan') : (dich ? 'trung' : 'can');
            }
          } else {
            co = manh && y.loai === 'noi' && ['khoc', 'buon', 'am'].includes(y.d.cam) && !c.doi && !y.nghi && !y.the ? 'trung' : 'toan';
          }
        }
        else if (yi === 0 || ng) co = 'toan'; else if (y.loai === 'noi') co = manh ? 'can' : 'trung'; else co = dich ? (manh ? 'can' : 'trung') : 'toan';
        if ((!Q || Pm) && truocShot && truocShot.co === co && truocShot.dich === dich) co = co === 'can' ? 'trung' : co === 'trung' ? (manh ? 'can' : 'toan') : dich ? 'trung' : 'toan';
      }
      if (Pm && c.doi && y.loai === 'noi' && co === 'toan') co = 'trung';
      if (c.nen === 'may_bay' && co !== 'chu' && co !== 'vat') co = 'toan'; if (y.loai === 'ket') co = 'ket'; if (y.khung) co = 'khung'; if (Q && !Pm && c.doi && (co === 'can' || co === 'trung')) co = 'toan';
      let latDir = n % 2;
      if (truocShot && truocShot.ci === ci && !['chu', 'ket', 'khung', 'vat'].includes(co)) {
        if (truocShot.lat === latDir) latDir = truocShot.lat ? 0 : 1;
        if (truocShot.co === co && truocShot.lat === latDir) {
          co = co === 'can' ? 'trung' : co === 'trung' ? 'toan' : (dich ? 'trung' : 'toan');
        }
      }
      const S = { t0: yi === 0 ? t0 : s0 - .06, t1: 0, co, dich: dich || A[0].ten, ci, isNewScene: yi === 0, locLabel: yi === 0 ? (c.locLabel || '') : '', transType: yi === 0 ? (c.transType || '') : '', vat: y.d.vat, khung: y.khung, ket: y.ket, ...(() => { const w = x => x.split(/\s+/).filter(Boolean).length, db = y.cta ? d * (1 - w(y.cta) / w(y.loi)) : d; return { hoi: s0 + db * .6, moi: y.cta ? s0 + db : null }; })(), chu: y.chu, phan: y.phan, tb: s0, te: e0, lat: latDir }; if (y.phan) tl.phan.push({ t: +Math.max(0, S.t0).toFixed(2), so: y.phan, ten: y.chu });
      if (y.hai) {
        S.hai = y.hai;
        if (y.hai.sau.some((a,i) => a.tien !== y.hai.truoc[i].tien)) am(y.hai.phi ? 'dau' : 'tien', s0, .55);
      }
      if (y.khung) { const B = y.khung; B.het = e0 + nghi; if (B.t0 == null) { B.t0 = S.t0; B.ai = kb.vai[kb.chinh].dang; B.lv = (B.leo && B.leo.length ? B.leo : [{ ten: kb.chinh, den: 99 }]).map(l => ({ dang: (kb.vai[l.ten] || kb.vai[kb.chinh]).dang, den: Math.max(0, Math.min(B.d.length, l.den)), nhan: nhanCua(c.nhan, l.ten) })); } const m = y.hang.length, b0 = Math.min(1.25, (d - .15) / Math.max(1, m)); if (B.kieu === 'lich') { B.t1 = e0; const n = B.d.length - 1, per = Math.min(.55, Math.max(.8, e0 - B.t0 - .4) * .85 / Math.max(1, n)); for (let q = 0; q < n; q++) am('giay', B.t0 + .4 + q * per, .7); } if (y.hat) { B.hat = s0 + .05; am('tram', s0, .5); am('vut', s0 + 1.05, 1); am('ting', s0 + 1.15, .9); } if (y.chon) { B.chon = { ...y.chon, t: s0 + .1 }; am('ting', s0 + .1, .8); for (let q = 0; q < 6; q++) am('buoc', s0 + .25 + q * .35, .5); }
        y.hang.forEach((q, i) => { B.moc[q] = s0 + (B.kieu === 'da' ? .34 : .12) + i * b0; if (B.kieu === 'hoadon' && nangNhat(B, y.hang) === q) { B.tre = { i: q, d: 1.1 }; am('tien', B.moc[q] + 1.25, .9); } if (B.kieu === 'lich') return; if (B.kieu === 'da') { am('vut_nhe', B.moc[q] - .36, .9); am('dau', B.moc[q], 1); } else if (['re', 'thang', 'canbang', 'pheu', 'kimtuthap', 'sodo', 'tinnhan'].includes(B.kieu)) am('bup', B.moc[q], B.kieu === 'tinnhan' ? .55 : .85); else if (B.kieu === 'dongho' || B.kieu === 'vongtron' || B.kieu === 'trichdan') am(B.kieu === 'dongho' ? 'ting' : 'tach', B.moc[q], .75); else if (B.kieu === 'hoadon') { am('may_in', B.moc[q] - .04, .8); am(B.d[q].dam ? 'ting' : 'tach', B.moc[q] + .3, 1); if (doSo(B.d[q].b) || B.d[q].dam) am('but', B.moc[q] + .5, .9); } else am(B.d[q].dam ? 'ting' : B.kieu === 'cot' ? 'bup' : 'tach', B.moc[q], .7); }); if (y.dau) { const z = s0 + Math.max(.2, d * .42); B.dau.push({ s: y.dau, t: z }); am('dau', z, 1); } }
      const het = e0 + nghi * .85; if (y.the) { tl.pk.push({ loai: 'the', d: y.the, t0: s0 - .05, t1: het, ci }); am('dau', s0, .7); } if (y.so) { tl.pk.push({ loai: 'so', s: y.so, t0: s0 + .15, t1: het, ci }); am('ting', s0 + .15, .9); } if (y.nghi) { tl.pk.push({ loai: 'nghi', ai: y.nghi.ai, s: y.nghi.s, v: y.nghi.v, t0: y.loai === 'noi' ? e0 : s0 + .1, t1: het, ci }); if (/tầng|nhà lầu|biệt thự|xây nhà/i.test(y.nghi.s)) for (let q = 0; q < Math.min(7, +(y.nghi.s.match(/\d+/) || [4])[0]); q++) am('bup', (y.loai === 'noi' ? e0 : s0 + .1) + .3 + q * .34, .8); } if (y.dem) { tl.pk.push({ loai: 'dem', n: y.dem, t0: e0 + .1, t1: e0 + .1 + y.dem * .9, ci }); for (let q = 0; q < y.dem; q++) am('tach', e0 + .1 + q * .9, 1); }
      if (co === 'vat') am('vut_nhe', S.t0, .5); if (co === 'chu') am('tram', S.t0 + .1, .6);
      const cuoi = tl.shots[tl.shots.length - 1]; if (cuoi && cuoi.ci === ci) cuoi.t1 = S.t0; tl.shots.push(S); truocShot = S;
      if (Pm && y.roi) { const ng_ = tim_(y.roi.ai) || A[0], x = y.loi.normalize('NFC').toLowerCase(), i = x.search(/rơi|tuột|vỡ/), tr = s0 + d * cl(i < 0 ? .5 : i / x.length, .1, .9), cham = tr + .42; (tl.roi = tl.roi || []).push({ ci, ai: ng_.ten, mon: y.roi.mon, t0: tr, t1: cham }); am('vut_nhe', tr, .5); am('vo', cham, 1); if (!/^uong/.test(ng_.ev[ng_.ev.length - 1].hanh)) ng_.ev.push({ t: Math.max(t0 + .01, s0 - .05), hanh: 'uong', cam: ng_.ev[ng_.ev.length - 1].cam }); ng_.ev.push({ t: tr, hanh: 'dung', cam: 'ngac' }); A.forEach(b => { if (b !== ng_ && !DANG[b.dang].cho) { const l = b.ev[b.ev.length - 1]; b.ev.push({ t: cham + .06, hanh: l.hanh, cam: 'ngac' }); } }); }
      const lien = Pm && !y.roi && y.loai === 'ke' && !y.khung && !y.the && !y.so && !y.nghi && !y.dem && !y.d.co && d > 1.7 && co !== 'vat' ? vatTrong(y.loi) : null; // lời kể nhắc món đồ nào thì chen cảnh cận món đó, đúng lúc đọc tới
      if (lien && lien.v !== vatCu) { vatCu = lien.v; const L = tl.shots[tl.shots.length - 1], c0 = s0 + d * cl(lien.k, .22, .6), c1 = Math.min(e0 + nghi * .5, c0 + 1.7); L.t1 = c0; tl.shots.push({ ...L, co: 'vat', vat: lien.v, t0: c0, t1: c1 }); am('vut_nhe', c0, .5); const V = { ...L, co: co === 'toan' ? 'trung' : 'can', t0: c1, t1: 0, lat: !L.lat }; tl.shots.push(V); truocShot = V; }
      else if (Q && !Pm && co === 'vat' && d > 2.4) { const g2 = s0 + d * .5; S.t1 = g2; tl.shots.push({ ...S, co: 'toan', t0: g2, vat: null }); }
      if (!lien && !y.roi && d > (co === 'vat' ? 2.5 : Pm ? 3.2 : 3.6) && !c.doi && !y.nghi && !y.the && !['chu', 'khung', 'ket'].includes(co) && c.nen !== 'may_bay') { const ph = co === 'toan' ? 'trung' : co === 'vat' ? 'toan' : co === 'trung' ? 'can' : 'trung'; const g = s0 + d * .52; S.t1 = g; const S2 = { ...S, co: ph, t0: g, vat: null, lat: S.lat ? 0 : 1 }; tl.shots.push(S2); truocShot = S2; }
      if (chot && !['chu', 'khung', 'ket', 'vat'].includes(co)) { // khoảnh khắc chốt câu hài: đứng hình, máy dí sát mặt người nói, rồi trở lại
        const L = tl.shots[tl.shots.length - 1]; L.t1 = e0; const C = { ...L, co: 'chot', t0: e0, t1: e0 + .8, dich: y.ai || L.dich, vat: null }, V = { ...L, t0: e0 + .8, t1: 0 }; tl.shots.push(C, V); truocShot = V; am('chot', e0, 1); }
      // phụ đề / bong bóng
      if (y.loai === 'ke' || y.loai === 'noi' && khongKe) { const cum = chiaPhu(y.loi), tu = chiaTu(cum, d, nhip && nhip[n - 1]), ds = cum.map((c, q) => tu.filter(x => x.q === q).map(x => ({ w: x.w, a: s0 + x.a, b: s0 + x.b }))); danhTuKhoa(ds, y.nhan, Object.keys(kb.vai)); cum.forEach((c, q) => { if (ds[q].length) tl.phu.push({ t0: q ? ds[q][0].a : s0, t1: q < cum.length - 1 && ds[q + 1].length ? ds[q + 1][0].a : e0 + nghi * .7, s: c, tu: ds[q] }); }); }
      if (y.loai === 'noi') { const bs = boThe(y.loi); if (bs) { tl.bong.push({ t0: s0 - .08, t1: y.nghi ? e0 + .05 : e0 + nghi * .75, ai: y.ai, s: bs, ci, dt: !!(c.doi && A.length > 1 && y.ai === A[1].ten) }); am('bup', s0 - .08, .5); } }
      if (Pm && a && a.ev[a.ev.length - 1].hanh === 'noi') a.ev.push({ t: e0 + .08, hanh: 'dung', cam: a.ev[a.ev.length - 1].cam }); // nói xong thì thôi khua tay
      t = e0 + nghi;
    });
    const l = tl.shots[tl.shots.length - 1]; l.t1 = t; cs.t1 = t;
    if (Q && !cs.doi && c.nen !== 'may_bay') { const dc = [], truoc = tl.canh[ci - 1]; A.forEach(a => a.ev.forEach((e, i) => { if (DI[e.hanh]) dc.push({ ai: a.ten, t0: e.t, t1: (a.ev[i + 1] || { t: 1e9 }).t, v: DI[e.hanh] * a.f, cung: e.hanh !== 'chay', h: e.hanh, huong: e.huong }); })); if (Pm && DUONG[c.nen]) diSau(tl, cs, dc, A, t);
      A.forEach(a => { a.dc = dc; const e = a.ev.filter(z => z.t < t0 + 1.2).pop(), cu = truoc && truoc.nen === c.nen && truoc.A.some(z => z.ten === a.ten); if (!c.cat && !cu && a.x && ['dung', 'noi', 'chitay', 'gatdau', 'lacdau', 'nhinxa', 'vay'].includes(e.hanh) && !dc.some(d => d.t0 < t0 + 1.4)) { a.vt = ci ? t0 + .05 : -.25; if (ci) for (let q = 0; q < 2; q++) am('buoc', t0 + .25 + q * .3, .35); } }); if (Pm && dc.length) { const xa = dc.reduce((z, d) => z + d.v * (Math.min(t, d.t1) - d.t0), 0), kk = Math.min(1, 1150 / Math.max(1, Math.abs(xa))); dc.forEach(d => { d.v *= kk; }); A.forEach(a => { a.x -= xa * kk / 2; }); dc.forEach(d => { if (d.h === 'dapxe') am('chuongxe', d.t0 + .5, .8); }); }
      dc.filter(d => !['dapxe', 'laixe'].includes(d.h)).forEach(d => { for (let q = 0; q < Math.min(14, (Math.min(d.t1, t) - d.t0) / .38); q++) am('buoc', d.t0 + .1 + q * .38, .35); }); }
  });
  tl.shots.forEach((s, i) => { if (!s.t1) s.t1 = (tl.shots[i + 1] || { t0: t }).t0; });
  new Set(tl.shots.map(s => s.khung).filter(Boolean)).forEach(B => mocQuay(B).slice(1).forEach(([m, v]) => { if (v === 'mat' || v === 'toan') am('vut_nhe', m, .45); }));
  tl.T = t + .7; tl.shots[tl.shots.length - 1].t1 = tl.T + 9; tl.canh[tl.canh.length - 1].t1 = tl.T + 9;
  tl.canh.forEach(c => { if (!c.mua && c.t1) return; }); return tl;
}

/* ================= CỌ VẼ ================= */
let g, T = 0, boil = 0, sd = 0, HALO = 0;
const rnd = n => { const x = Math.sin(n * 127.1 + boil * 311.7) * 43758.5; return x - Math.floor(x) - .5; };
const j = (a = 1.8) => HALO ? 0 : rnd(++sd) * a;
const HC0 = 'rgba(255,248,230,.62)'; let HC = HC0;
function P(p, { close, fill, w = 7, col = INK, jit = 1.6 } = {}) { g.beginPath(); p.forEach((q, i) => { const x = q[0] + j(jit), y = q[1] + j(jit); i ? g.lineTo(x, y) : g.moveTo(x, y); }); if (close) g.closePath(); g.lineJoin = g.lineCap = 'round'; if (HALO) { g.lineWidth = (w || 2) + 9; g.strokeStyle = HC; g.stroke(); return; } if (fill) { g.fillStyle = fill; g.fill(); } if (w) { g.lineWidth = w; g.strokeStyle = col; g.stroke(); } }
function E(x, y, rx, ry, fill, w = 6, col = INK, rot = 0) { g.beginPath(); g.ellipse(x + j(1), y + j(1), Math.max(.1, rx), Math.max(.1, ry), rot, 0, 7); if (HALO) { g.lineWidth = w + 9; g.strokeStyle = HC; g.stroke(); return; } if (fill) { g.fillStyle = fill; g.fill(); } if (w) { g.lineWidth = w; g.strokeStyle = col; g.stroke(); } }
const R = (x, y, w, h, fill, lw = 6, col = INK) => P([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], { close: 1, fill, w: lw, col });
function TX(s, x, y, size, { w = 700, col = INK, al = 'center', vien = 0, vm = INK, mw } = {}) { g.font = `${w} ${size}px ${FT}`; g.textAlign = al; g.textBaseline = 'middle'; if (vien) { g.lineJoin = 'round'; g.lineWidth = vien; g.strokeStyle = vm; g.strokeText(s, x, y, mw); } g.fillStyle = col; if (mw) g.fillText(s, x, y, mw); else g.fillText(s, x, y); }
function goi(s, size, maxw, w = 700) { g.font = `${w} ${size}px ${FT}`; const o = []; let c = ''; for (const t of s.split(/\s+/)) { const n = c ? c + ' ' + t : t; if (g.measureText(n).width > maxw && c) { o.push(c); c = t; } else c = n; } if (c) o.push(c); if (o.length > 1) { // cân hai dòng cuối cho đẹp
    const a = o[o.length - 2].split(' '), b = o[o.length - 1]; if (b.length < o[o.length - 2].length * .45 && a.length > 2) { const x = a.pop(); if (g.measureText(x + ' ' + b).width < maxw) { o[o.length - 2] = a.join(' '); o[o.length - 1] = x + ' ' + b; } } } return o; }

/* ================= ĐỒ VẬT CẦM TAY / ĐỒ VẬT CẬN CẢNH ================= */
function toTien(x, y, s, r = 0, mau = '#8fc3a0') { g.save(); g.translate(x, y); g.rotate(r); R(-46 * s, -22 * s, 92 * s, 44 * s, mau, 4.5 * Math.min(1.6, s)); E(0, 0, 13 * s, 13 * s, 'rgba(255,255,255,.55)', 3 * Math.min(1.6, s)); if (!HALO) { g.strokeStyle = 'rgba(31,27,26,.35)'; g.lineWidth = 2 * s; g.strokeRect(-39 * s, -16 * s, 78 * s, 32 * s); } g.restore(); }
const CAM_DO = {
  but: h => { P([[h[0] - 6, h[1] + 14], [h[0] + 16, h[1] - 26]], { w: 11 }); if (!HALO) P([[h[0] - 4, h[1] + 10], [h[0] + 14, h[1] - 22]], { w: 5, col: BLUE }); },
  xeng: h => { P([[h[0], h[1]], [h[0] + 30, h[1] + 34]], { w: 9, col: '#8a5a34' }); }, coc: h => { R(h[0] - 13, h[1] - 30, 28, 34, '#fffdf6', 5); g.beginPath(); g.arc(h[0] + 17, h[1] - 14, 8, -1.4, 1.4); g.lineWidth = HALO ? 13 : 4.5; g.strokeStyle = HALO ? HC : INK; g.stroke(); if (!HALO) for (let i = 0; i < 2; i++) { const q = (T * .5 + i / 2) % 1; g.globalAlpha = .6 * Math.sin(q * Math.PI); P([[h[0] - 5 + i * 10, h[1] - 38 - q * 24], [h[0] - 1 + i * 10, h[1] - 48 - q * 24]], { w: 4, col: '#fff' }); g.globalAlpha = 1; } }, cocts: h => { P([[h[0] - 14, h[1] - 34], [h[0] + 16, h[1] - 34], [h[0] + 12, h[1] + 12], [h[0] - 10, h[1] + 12]], { close: 1, fill: '#e9c9a0', w: 5 }); P([[h[0] + 4, h[1] - 34], [h[0] + 10, h[1] - 56]], { w: 6, col: RED }); }, khan: h => P([[h[0] - 18, h[1] - 14], [h[0] + 20, h[1] - 10], [h[0] + 16, h[1] + 26], [h[0] - 14, h[1] + 20]], { close: 1, fill: '#fffdf6', w: 5 }),
  khay: h => { R(h[0] - 50, h[1] - 14, 120, 14, '#a5774a', 5); for (const [q, c] of [[-24, RED], [22, '#e9c9a0']]) P([[h[0] + q - 16, h[1] - 44], [h[0] + q + 18, h[1] - 44], [h[0] + q + 12, h[1] - 16], [h[0] + q - 10, h[1] - 16]], { close: 1, fill: c, w: 5 }); },
  o: h => { P([[h[0], h[1] + 16], [h[0], h[1] - 262]], { w: 8 }); g.beginPath(); g.moveTo(h[0] - 170, h[1] - 190); g.quadraticCurveTo(h[0], h[1] - 380, h[0] + 170, h[1] - 190); for (let i = 0; i < 4; i++) g.quadraticCurveTo(h[0] + 127 - i * 85, h[1] - 214, h[0] + 85 - i * 85, h[1] - 190); g.closePath(); g.lineWidth = HALO ? 16 : 7; g.lineJoin = 'round'; g.strokeStyle = HALO ? HC : INK; if (!HALO) { g.fillStyle = '#d8604a'; g.fill(); } g.stroke(); if (!HALO) for (const q of [-85, 0, 85]) P([[h[0], h[1] - 284], [h[0] + q, h[1] - 192]], { w: 3 }); },
  choi: h => { const d = h[0] < 0 ? -1 : 1, x = h[0] + d * 46; P([[h[0] - d * 30, h[1] - 74], [x, -46]], { w: 9, col: '#8a5a34' }); P([[x - 12, -50], [x + 12, -50], [x + 40, -2], [x - 34, -2]], { close: 1, fill: '#e8c56a', w: 6 }); P([[x - 8, -30], [x - 12, -6]], { w: 4 }); P([[x + 8, -30], [x + 14, -6]], { w: 4 }); },
  dien_thoai: h => { g.save(); g.translate(h[0], h[1]); R(-13, -36, 26, 54, '#2c2a2e', 5); if (!HALO) { g.fillStyle = '#9fd0ea'; g.fillRect(-8, -29, 16, 38); } g.restore(); },
  dt_xem: h => { g.save(); g.translate(h[0], h[1] - 6); g.rotate((h[0] < 0 ? 1 : -1) * .5); if (!HALO) { const q = g.createRadialGradient(0, -20, 4, 0, -20, 120); q.addColorStop(0, 'rgba(170,220,255,.45)'); q.addColorStop(1, 'rgba(170,220,255,0)'); g.fillStyle = q; g.fillRect(-120, -140, 240, 240); } R(-12, -34, 24, 50, '#2c2a2e', 5); if (!HALO) { g.fillStyle = '#bfe6ff'; g.fillRect(-7, -28, 14, 36); } g.restore(); },
  tien: h => { for (let i = 0; i < 3; i++) toTien(h[0] + 10 + i * 5, h[1] - 14 - i * 6, .74, -.25 + i * .16); },
  phong_bi: h => { g.save(); g.translate(h[0] + 16, h[1] - 8); g.rotate(-.12); R(-36, -24, 72, 48, '#f3dfb0', 5); P([[-36, -24], [0, 6], [36, -24]], { w: 4 }); g.restore(); },
  giay: h => { g.save(); g.translate(h[0] + 14, h[1] - 26); g.rotate(-.1); R(-30, -40, 60, 80, '#fffdf6', 5); if (!HALO) { g.strokeStyle = '#9b938a'; g.lineWidth = 3; for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(-20, -26 + i * 13); g.lineTo(i == 4 ? 4 : 20, -26 + i * 13); g.stroke(); } } g.restore(); },
  sach: h => { P([[h[0] - 42, h[1] - 44], [h[0] + 4, h[1] - 32], [h[0] + 50, h[1] - 44], [h[0] + 50, h[1] + 12], [h[0] + 4, h[1] + 24], [h[0] - 42, h[1] + 12]], { close: 1, fill: '#fffdf6', w: 5 }); P([[h[0] + 4, h[1] - 32], [h[0] + 4, h[1] + 24]], { w: 4 }); },
  bat: h => { P([[h[0] - 34, h[1] - 22], [h[0] + 34, h[1] - 22], [h[0] + 20, h[1] + 10], [h[0] - 20, h[1] + 10]], { close: 1, fill: RED, w: 5 }); if (!HALO) for (let i = 0; i < 2; i++) { const q = (T * .6 + i / 2) % 1; g.globalAlpha = .7 * (1 - q); P([[h[0] - 10 + i * 20, h[1] - 30 - q * 34], [h[0] - 4 + i * 20, h[1] - 42 - q * 34]], { w: 4, col: '#fff' }); g.globalAlpha = 1; } },
  thung: h => { R(h[0] - 18, h[1] - 74, 104, 84, '#c99358', 6); R(h[0] + 22, h[1] - 74, 24, 84, '#e0b57f', 3); },
  dia: h => E(h[0] + 24, h[1] - 8, 38, 32, '#fff', 5),
};
// xe máy số kiểu Việt Nam, nhìn ngang; (x, y) là điểm chạm đất ở giữa, f = 1 đầu xe quay phải, -1 quay trái
function xeMay(x, y, s, c = '#d8432b', f = 1) { bongDo(x, y + 4 * s, 250 * s, 26 * s); g.save(); g.translate(x, y); g.scale(s * f, s);
  for (const X of [-165, 170]) { E(X, -72, 72, 72, '#2b2b33', 10); E(X, -72, 30, 30, '#b9c4c8', 7); } P([[170, -72], [122, -270]], { w: 15 });
  P([[-40, -84], [-250, -96]], { w: 24 }); P([[-40, -84], [-250, -96]], { w: 12, col: '#b9c4c8' }); E(-40, -98, 54, 36, '#8d979b', 8);
  P([[-252, -150], [-215, -205], [-30, -212], [40, -160], [10, -116], [-200, -118]], { close: 1, fill: c, w: 9 });
  R(-212, -244, 210, 36, '#2b2b33', 8); R(-262, -194, 54, 34, '#fffdf6', 5); R(-268, -150, 26, 22, RED, 5);
  P([[10, -116], [78, -128], [118, -262]], { w: 24 }); P([[10, -116], [78, -128], [118, -262]], { w: 12, col: c });
  P([[64, -126], [100, -256], [150, -266], [134, -146]], { close: 1, fill: c, w: 8 });
  const vanh = (w, col) => { g.beginPath(); g.arc(170, -72, 92, -2.75, -.45); g.lineWidth = w; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); }; vanh(26, INK); vanh(12, c); // chắn bùn trước
  P([[94, -294], [156, -280]], { w: 13 }); E(166, -268, 22, 18, '#ffe9a0', 6); P([[122, -284], [104, -336]], { w: 6 }); E(100, -346, 17, 12, '#cfe0f5', 5);
  g.restore(); }
const VE_VAT = {
  xe_may: () => { g.rotate(Math.sin(T * 2) * .01); xeMay(0, 190, 1.2, '#d8432b'); },
  vali_mo() { R(-330, -300, 660, 270, '#2f6f9f', 12); R(-296, -268, 592, 206, '#e9dcc0', 6); for (let i = 1; i < 4; i++) P([[-296, -268 + i * 52], [296, -268 + i * 52]], { w: 3, col: '#cdbb94' }); // nắp
    const lo = (x, y, c) => { R(x - 48, y - 130, 96, 130, '#f7efdc', 8); R(x - 42, y - 96, 84, 90, c, 0); R(x - 54, y - 154, 108, 30, RED, 8); }; lo(-212, 46, '#c98f55'); lo(-92, 30, '#c98f55'); lo(212, 46, '#c98f55');
    for (let i = 0; i < 4; i++) { g.save(); g.translate(36 + i * 34, 10 - (i % 2) * 22); g.rotate(-.25 + i * .16); g.beginPath(); g.roundRect(-17, -120, 34, 150, 17); g.fillStyle = '#d8604a'; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); g.restore(); }
    R(-330, 20, 660, 250, '#3d87bd', 12); P([[-330, 84], [330, 84]], { w: 6 }); R(-62, 122, 124, 56, '#f2c14e', 8); E(0, 150, 9, 9, INK, 0); for (const x of [-270, 270]) { E(x, 286, 28, 28, '#4d4a48', 9); } },
  ruoc() { R(-190, -190, 380, 440, '#fdf8ea', 13); g.save(); g.beginPath(); g.rect(-176, -90, 352, 326); g.clip(); FR(-176, -90, 352, 326, '#d39a58'); for (let i = 0; i < 90; i++) { const x = -176 + (i * 137) % 352, y = -84 + (i * 71) % 316, a = i * 1.7; P([[x, y], [x + Math.cos(a) * 34, y + Math.sin(a) * 18]], { w: 6, col: i % 3 ? '#b87a3c' : '#e8ba7c', jit: 1 }); } g.restore(); R(-214, -272, 428, 88, RED, 13); P([[-190, -228], [190, -228]], { w: 5 }); R(-130, -20, 260, 130, '#fff', 9); TX('RUỐC MẸ', 0, 24, 46, { w: 800 }); TX('rang', 0, 74, 38, { w: 600, col: '#6d6660' }); },
  thu() { g.save(); g.rotate(-.03); FR(-236, -286, 500, 610, INK); R(-250, -300, 500, 610, '#fffdf2', 11); for (let i = 0; i < 9; i++) P([[-196, -200 + i * 54], [i === 8 ? -40 : 196 - (i * 37) % 60, -200 + i * 54]], { w: 8, col: '#2046aa', jit: 5 }); g.restore(); },
  cong_thuc() { g.save(); g.rotate(-.03); FR(-236, -286, 500, 610, INK); R(-250, -300, 500, 610, '#fffdf2', 11); for (let i = 0; i < 9; i++) P([[-216, -176 + i * 52], [216, -176 + i * 52]], { w: 2.5, col: '#b9cfe0', jit: 1 }); TX('Cách rang ruốc', 0, -232, 54, { w: 800, col: '#2046aa' }); ['1. Thịt nạc, luộc chín', '2. Xé cho thật nhỏ', '3. Nước mắm, vừa thôi', '4. Lửa nhỏ, đảo đều tay', '5. Nhớ ăn cơm đầy đủ'].forEach((q, i) => TX(q, -212, -142 + i * 82, 39, { al: 'left', w: 700, col: i === 4 ? RED : '#2046aa' })); g.restore(); }, // cận cảnh, gốc toạ độ ở giữa khung, rộng ~700
  tien: () => { for (let i = 0; i < 9; i++) toTien(Math.sin(i * 2.4) * 120 - 10, 170 - i * 34, 4.1, Math.sin(i * 1.7) * .16, ['#8fc3a0', '#e6a9a0', '#a7bfe0', '#cdb88f'][i % 4]); P([[-210, 10], [210, -30]], { w: 24, col: '#b4553a' }); },
  phong_bi: () => { g.rotate(-.06); R(-300, -190, 600, 380, '#f3dfb0', 11); P([[-300, -190], [0, 50], [300, -190]], { w: 10 }); toTien(60, -200, 3, .08); R(-300, -120, 600, 310, '#efd59c', 11); P([[-300, -120], [0, 80], [300, -120]], { w: 9 }); },
  ve: () => { g.rotate(-.08); R(-340, -160, 680, 320, '#fffdf6', 11); R(-340, -160, 680, 86, BLUE, 9); TX('THẺ LÊN MÁY BAY', -20, -115, 46, { w: 800, col: '#fff' }); TX('HAN', -210, 10, 92, { w: 800 }); TX('SGN', 60, 10, 92, { w: 800 }); P([[-120, 10], [-40, 10]], { w: 9 }); P([[-60, -10], [-38, 10], [-60, 30]], { w: 9 }); TX('Hà Nội', -210, 84, 34, { w: 600, col: '#6d6660' }); TX('Sài Gòn', 60, 84, 34, { w: 600, col: '#6d6660' }); g.setLineDash([16, 14]); P([[190, -74], [190, 160]], { w: 6, jit: 0 }); g.setLineDash([]); for (let i = 0; i < 9; i++) R(222 + i * 11, -40, i % 3 ? 4 : 8, 160, INK, 0); },
  ho_chieu: () => { g.rotate(.06); R(-200, -270, 400, 540, '#2f6b4f', 12); E(0, -40, 92, 92, null, 9, '#e8c56a'); P([[0, -110], [20, -56], [78, -56], [32, -22], [50, 34], [0, 0], [-50, 34], [-32, -22], [-78, -56], [-20, -56]], { close: 1, fill: '#e8c56a', w: 0 }); TX('HỘ CHIẾU', 0, 130, 54, { w: 800, col: '#e8c56a' }); TX('PASSPORT', 0, 190, 34, { w: 700, col: '#e8c56a' }); },
  giay: () => { g.rotate(-.04); R(-230, -320, 460, 640, '#fffdf6', 11); TX('HỢP ĐỒNG', 0, -250, 54, { w: 800 }); for (let i = 0; i < 8; i++) P([[-170, -180 + i * 46], [i % 3 == 2 ? 60 : 170, -180 + i * 46]], { w: 8, col: '#b9b0a4' }); P([[40, 250], [80, 215], [100, 262], [140, 222], [172, 250]], { w: 8, col: BLUE }); },
  so_no: () => { g.rotate(-.05); R(-280, -300, 560, 600, '#fffdf6', 11); R(-280, -300, 560, 96, '#b4553a', 9); TX('SỔ VAY', 0, -252, 56, { w: 800, col: '#fff' }); for (let i = 0; i < 6; i++) { P([[-230, -120 + i * 70], [60, -120 + i * 70]], { w: 7, col: '#b9b0a4' }); P([[110, -120 + i * 70], [230, -120 + i * 70]], { w: 9, col: RED }); } },
  vali: () => { P([[-70, -230], [-70, -330], [70, -330], [70, -230]], { w: 16 }); R(-230, -230, 460, 520, BLUE, 13); for (const x of [-120, 0, 120]) P([[x, -190], [x, 250]], { w: 8, col: '#24577f' }); R(-120, -60, 240, 110, '#fffdf6', 8); TX('NAM', 0, -2, 64, { w: 800 }); E(-160, 304, 24, 24, INK, 0); E(160, 304, 24, 24, INK, 0); },
  dien_thoai: () => { g.rotate(Math.sin(T * 34) * .018); R(-190, -350, 380, 700, '#2c2a2e', 14); R(-160, -310, 320, 600, '#33507a', 6); E(0, -130, 84, 84, '#f3e6d2', 8); g.save(); g.translate(0, -126); g.scale(.95, .95); P([[-22, 2], [-14, 2]], { w: 9 }); P([[14, 2], [22, 2]], { w: 9 }); g.beginPath(); g.arc(0, 18, 18, .3, 2.84); g.lineWidth = 8; g.strokeStyle = INK; g.stroke(); g.restore(); E(34, -214, 34, 30, '#4b4542', 6); TX('Mẹ', 0, 20, 72, { w: 800, col: '#fff' }); TX('đang gọi…', 0, 84, 36, { w: 600, col: '#cfe0f5' }); E(-76, 196, 48, 48, RED, 7); E(76, 196, 48 + Math.sin(T * 9) * 4, 48 + Math.sin(T * 9) * 4, '#3fae6a', 7); },
  sach: () => { g.scale(5.2, 5.2); CAM_DO.sach([-4, 10]); g.scale(1 / 5.2, 1 / 5.2); for (let i = 0; i < 4; i++) { P([[-210, -120 + i * 46], [-40, -80 + i * 46]], { w: 6, col: '#b9b0a4' }); P([[50, -80 + i * 46], [210, -120 + i * 46]], { w: 6, col: '#b9b0a4' }); } },
  mi: () => { P([[-250, -60], [250, -60], [160, 190], [-160, 190]], { close: 1, fill: RED, w: 12 }); E(0, -60, 250, 66, '#f4d58a', 11); for (let i = 0; i < 6; i++) { g.beginPath(); g.ellipse(-120 + i * 48, -60 + Math.sin(i * 2) * 14, 52, 18, i, 0, 7); g.lineWidth = 7; g.strokeStyle = '#d19b3a'; g.stroke(); } P([[60, -70], [300, -330]], { w: 14, col: '#8a5a34' }); P([[100, -60], [340, -310]], { w: 14, col: '#8a5a34' }); for (let i = 0; i < 3; i++) { const q = (T * .4 + i / 3) % 1; g.globalAlpha = .55 * (1 - q); P([[-100 + i * 80, -140 - q * 130], [-80 + i * 80, -180 - q * 130], [-100 + i * 80, -220 - q * 130]], { w: 13, col: '#fff' }); g.globalAlpha = 1; } },
  dong_ho: () => { E(0, 0, 260, 260, '#fffdf6', 16); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; P([[Math.sin(a) * 210, -Math.cos(a) * 210], [Math.sin(a) * 232, -Math.cos(a) * 232]], { w: 10 }); } const a = T * .9; P([[0, 0], [Math.sin(2.1 + a / 12) * 120, -Math.cos(2.1 + a / 12) * 120]], { w: 18 }); P([[0, 0], [Math.sin(a) * 185, -Math.cos(a) * 185]], { w: 12 }); E(0, 0, 16, 16, RED, 6); },
  lich: () => { R(-230, -280, 460, 560, '#fffdf6', 12); R(-230, -280, 460, 130, RED, 11); TX('THÁNG', 0, -212, 56, { w: 800, col: '#fff' }); const k = Math.floor(T * 5) % 12 + 1; TX('' + k, 0, 60, 260, { w: 800 }); },
  anh: () => { g.rotate(-.05); R(-310, -240, 620, 480, '#8a5a34', 12); R(-260, -190, 520, 380, '#dcecf2', 8); [['bo', -150], ['nam', 0], ['me', 150]].forEach(([d, x]) => { g.save(); g.translate(x, 250); g.scale(.8, .8); nguoi({ dang: d, f: 1, p: { ...GOC, look: 0 }, cam: 'cuoi', noi: 0 }); g.restore(); }); R(-310, 190, 620, 52, '#8a5a34', 0); P([[-310, 240], [310, 240]], { w: 12 }); },
  trung_cuoi: () => VE_VAT.trung(1), trung: cuoi => { g.rotate(-.04); const v = () => { g.beginPath(); g.moveTo(0, -270); g.bezierCurveTo(150, -270, 215, -40, 215, 70); g.bezierCurveTo(215, 215, 110, 285, 0, 285); g.bezierCurveTo(-110, 285, -215, 215, -215, 70); g.bezierCurveTo(-215, -40, -150, -270, 0, -270); g.closePath(); }; v(); g.fillStyle = '#fbe3c2'; g.fill(); g.save(); v(); g.clip(); g.fillStyle = 'rgba(170,100,60,.20)'; g.beginPath(); g.ellipse(120, 210, 210, 330, .3, 0, 7); g.ellipse(-30, 30, 190, 290, .1, 0, 7, true); g.fill('evenodd'); g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.ellipse(-100, -110, 34, 70, .5, 0, 7); g.fill(); g.restore(); v(); g.lineWidth = 13; g.strokeStyle = INK; g.stroke(); if (cuoi !== 1) return; for (const x of [-72, 72]) E(x, 10, 17, 26, INK, 0); g.beginPath(); g.arc(0, 60, 92, .35, 2.79); g.lineWidth = 15; g.lineCap = 'round'; g.strokeStyle = INK; g.stroke(); },
  hop_trung: () => { R(-330, 20, 660, 190, '#c9b49a', 13); for (let i = 0; i < 5; i++) { const x = -260 + i * 130; g.beginPath(); g.ellipse(x, 0, 54, 80, 0, 0, 7); g.fillStyle = '#fbe3c2'; g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke(); } P([[-330, 20], [-290, 66], [-260, 30], [-200, 66], [-130, 30], [-66, 66], [0, 30], [66, 66], [130, 30], [200, 66], [260, 30], [290, 66], [330, 20], [330, 210], [-330, 210]], { close: 1, fill: '#d9c6ad', w: 12 }); TX('TRỨNG', 0, 140, 76, { w: 800, col: '#8a4a2f' }); },
  banh_mi: () => { g.rotate(-.06); P([[-240, 90], [240, 90], [220, 200], [-220, 200]], { close: 1, fill: '#e2a75e', w: 13 }); P([[-270, 60], [-190, 100], [-90, 62], [0, 102], [100, 62], [190, 100], [270, 60], [250, 30], [-250, 30]], { close: 1, fill: '#7fb04f', w: 10 }); P([[-260, 40], [-150, -6], [0, 14], [150, -6], [260, 40], [120, 66], [-120, 66]], { close: 1, fill: '#fffdf6', w: 10 }); E(0, 14, 74, 34, '#f5b82e', 9); g.beginPath(); g.moveTo(-250, -10); g.bezierCurveTo(-260, -190, -130, -220, 0, -220); g.bezierCurveTo(130, -220, 260, -190, 250, -10); g.closePath(); g.fillStyle = '#e8b26a'; g.fill(); g.lineWidth = 13; g.lineJoin = 'round'; g.strokeStyle = INK; g.stroke(); for (const [x, y] of [[-120, -120], [-30, -160], [70, -130], [140, -80], [-60, -80], [20, -90]]) E(x, y, 10, 6, '#fff3d6', 0); },
  but: () => { g.rotate(.7); R(-46, -300, 92, 130, '#3a3532', 12); R(-46, -170, 92, 340, '#4d4a48', 12); R(-46, 40, 92, 60, '#fffdf6', 9); P([[-34, 170], [34, 170], [16, 240], [-16, 240]], { close: 1, fill: '#d9d4cf', w: 11 }); P([[-11, 240], [11, 240], [6, 280], [-6, 280]], { close: 1, fill: INK, w: 8 }); },
  chia_khoa: () => { g.rotate(-.6); E(-150, 0, 90, 90, '#e8c56a', 14); E(-150, 0, 36, 36, '#fffdf6', 11); R(-60, -22, 300, 44, '#e8c56a', 12); R(150, 22, 30, 50, '#e8c56a', 11); R(204, 22, 30, 40, '#e8c56a', 11); },
  bang: () => { R(-320, -220, 640, 440, '#fff6df', 13); R(-290, -190, 580, 380, null, 6, '#c9a24a'); TX('BẰNG TỐT NGHIỆP', 0, -110, 54, { w: 800, col: '#b32a16' }); for (let i = 0; i < 3; i++) P([[-200, -30 + i * 48], [200, -30 + i * 48]], { w: 7, col: '#cfc2a2' }); E(190, 150, 52, 52, RED, 9); },
};

/* ================= DÁNG ĐIỆU ================= */
const GOC = { aF: [14, 24], aB: [-14, -4], l1: [10, 6], l2: [-10, -6], hip: 0, lean: 0, tilt: 0, look: 1, ly: 0, dx: 0, dy: 0 };
const GIU = new Set(['xemdt', 'ngoidt', 'datxe', 'goidien', 'hoc', 'an', 'ngoi', 'ruabat', 'vac', 'lamviec', 'keovali', 'guc', 'om', 'doc', 'demtien', 'khoanhtay', 'chongnanh', 'ra', 'quet', 'dapxe', 'laixe', 'phoido', 'nauan', 'uong', 'uongts', 'ngu', 'maytinh', 'cheo', 'dungtau', 'dayxe', 'bungkhay', 'xepvali', 'motulanh', 'viet']), DI = { dibo: 250, dapxe: 330, laixe: 430, dayxe: 150, keovalidi: 290, chay: 540, datxedi: 170 }; // px mỗi giây khi đi trong cảnh
const NGOI = { hip: 104, l1: [82, 3], l2: [72, -5] };
const s_ = (f, p = 0) => Math.sin(T * f + p);
const buoc = v => { const a = Math.sin(T * v) * 30, c = Math.cos(T * v); return { l1: [a, a - Math.max(0, -c) * 34], l2: [-a, -a - Math.max(0, c) * 34], dy: -Math.abs(Math.sin(T * v)) * 8, aF: [-a * .8, -a * .8 + 16], aB: [a * .8, a * .8 + 12] }; };
// góc hai đốt tay hoặc chân để bàn tay, bàn chân chạm đúng điểm cần chạm
const gIK = (ax, ay, bx, by, l1, l2, s) => { const dx = bx - ax, dy = by - ay, d = Math.min(Math.hypot(dx, dy), l1 + l2 - 1), a = Math.atan2(dx, dy) + s * Math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), k = 180 / Math.PI; return [a * k, Math.atan2(bx - ax - Math.sin(a) * l1, by - ay - Math.cos(a) * l1) * k]; };
const voi = (o, F1, B1, s = -1) => { const r = (o.lean || 0) * Math.PI / 180, hy = -150 + (o.hip || 0), sx = Math.sin(r) * 114, sy = hy - Math.cos(r) * 132 + 20; if (F1) o.aF = gIK(sx, sy, F1[0], F1[1], 68, 64, s); if (B1) o.aB = gIK(sx, sy, B1[0], B1[1], 68, 64, s); return o; };
const dapChan = (o, c, r, v) => { const y = -150 + o.hip, q = T * v; o.dap = q; o.l1 = gIK(0, y, c[0] + Math.cos(q) * r, c[1] + Math.sin(q) * r - 7, 78, 72, 1); o.l2 = gIK(0, y, c[0] - Math.cos(q) * r, c[1] - Math.sin(q) * r - 7, 78, 72, 1); return o; };
let VN = null; // cách vẽ người đang dùng (kiểu phim thay nguoiQ bằng nguoiP)
const HD = {
  dapxe: () => voi(dapChan({ hip: -46, lean: 16, xedap: 1, gio: 1 }, [26, -72], 20, 6), [100, -214], [100, -212]), laixe: () => voi({ hip: -44, lean: 6, l1: gIK(0, -194, 44, -72, 78, 72, 1), l2: gIK(0, -194, 34, -74, 78, 72, 1), xemay: 1, gio: 1 }, [78, -262], [80, -258]),
  phoido: u => { const q = (u % 3.4) / 3.4, k = q < .3 ? ez(q / .3) : 1, b = Math.sin(cl((q - .4) / .4) * Math.PI * 4) * 7; return voi({ ly: -8 * k, tilt: -5 * k, day: k, dayb: q > .62 ? 1 : 0 }, [96, mix(-196, -340 + b, k)], [44, mix(-196, -340, k)]); }, nauan: () => voi({ ly: 11, tilt: 7, bep: 1, do: 'xeng' }, [104 + s_(6) * 16, -176 + s_(6, 1.4) * 8], [62, -168]),
  uongts: u => ({ ...HD.uong(u), do: 'cocts' }), uong: u => { const k = ez(Math.sin(u * 1.3) * 1.6 + .3); return voi({ tilt: -7 * k, do: 'coc' }, [mix(58, 46, k), mix(-196, -264, k)], null); }, laumohoi: () => voi({ tilt: 4, do: 'khan' }, [84 + s_(5) * 5, -346 + s_(5, 1) * 12], null), ngu: () => VN ? { nam: 1, dy: -74, nham: 1, look: .2, aF: [16, 40], aB: [-6, 20], l1: [8, 4], l2: [-6, -4] } : { ...NGOI, lean: 34, tilt: 34, ly: 13, aF: [58, 40], aB: [46, 34], ghe: 1, nham: 1 },
  maytinh: () => voi({ ...NGOI, ghe: 1, ly: 10, tilt: 7, maytinh: 1, lean: 5 }, [82 + s_(13) * 3, -124 + s_(17) * 3], [74 + s_(15) * 3, -122]), cheo: () => voi({ do: 'o' }, [82, -214], null), dungtau: () => voi({ lean: s_(1.7) * 3.5, tilt: s_(1.7, .6) * 3 }, [108, -330], null),
  chupanh: () => voi({ tilt: 5, ly: -4, do: 'dien_thoai' }, [104, -318], null), dayxe: () => voi({ ...buoc(6), lean: 12, xehang: 1 }, [104, -172], [98, -168]), bungkhay: () => voi({ do: 'khay' }, [62, -196 + s_(3) * 3], [44, -194 + s_(3) * 3]), xepvali: u => ({ ...NGOI, hip: 84, lean: 26, tilt: 12, ly: 13, aF: [62 + s_(3) * 16, 52 + s_(3) * 20], aB: [44 - s_(3) * 14, 44], va: 1 }), vovai: u => voi({ lean: 5 }, [100, -262 - Math.abs(s_(6)) * 16 * (u < 1.4 ? 1 : 0)], null),
  motulanh: u => voi({ lean: 9, tilt: 8, ly: 10, tulanh: ez((u - .15) / .5) }, [96, -206 + s_(2.4) * 6], null), viet: () => voi({ ...NGOI, ghe: 1, ly: 13, tilt: 11, lean: 7, do: 'but' }, [92 + s_(6) * 7, -124 + s_(9) * 4], [70, -118]),
  dung: () => ({}), nghe: () => ({ tilt: s_(1.6) * 3 }),
  noi: (u, w, sd) => { const k = sd % 3; return k == 0 ? { aF: [38 + w * 22, 112 + s_(4.2) * 14 + w * 16] } : k == 1 ? { aF: [30 + w * 14, 96 + s_(3.6) * 16], aB: [-30 - w * 12, 34 + s_(3.6, 1) * 12] } : { aF: [58 + w * 14, 128 + s_(3.2) * 12], lean: 5 }; },
  vay: () => ({ aF: [124, 166 + s_(11) * 22] }), cuidau: () => ({ tilt: 15, ly: 13, look: .6, lean: 7, aF: [6, 4], aB: [-6, 2] }),
  khoc: () => ({ aF: [62, 168 + s_(7) * 5], tilt: 12, ly: 11, lean: 6, dy: Math.abs(s_(5)) * 4 }), omdau: () => ({ aF: [112, 214], aB: [-112, -214], tilt: 6, lean: 4 }),
  goidien: () => ({ aF: [50, 172], do: 'dien_thoai' }), xemdt: () => ({ aF: [26, 146 + s_(.9) * 3], aB: [18, 138], tilt: 15, ly: 14, look: .25, do: 'dt_xem' }),
  ngoidt: () => ({ ...NGOI, aF: [30, 134 + s_(.9) * 3], aB: [22, 126], tilt: 17, ly: 14, look: .25, lean: 6, ghe: 1, do: 'dt_xem' }),
  datxe: () => ({ aF: [55, 80], aB: [48, 84], xe: 1 }), datxedi: () => ({ ...buoc(6), aF: [55, 80], aB: [48, 84], lean: 5, xe: 1 }), demtien: () => ({ aF: [44, 100 + s_(8) * 7], aB: [34, 92], ly: 13, tilt: 9, do: 'tien' }),
  duatien: u => ({ aF: [30 + 54 * ez(u / .5), 40 + 52 * ez(u / .5)], lean: 9 * ez(u / .5), do: 'phong_bi' }), nhan: u => ({ aF: [72, 96], aB: [58, 92], tilt: 8, ly: 7 }),
  keovali: () => ({ aB: [-34, -16], keo: 1 }), om: u => ({ aF: [72, 64], aB: [66, 78], lean: 12, tilt: 12, dx: 1, nham: 1 }),
  ngoi: () => ({ ...NGOI, aF: [34, 70], aB: [24, 66], ghe: 1 }), hoc: () => ({ ...NGOI, aF: [44, 98], aB: [34, 92], ly: 14, tilt: 10, ghe: 1, do: 'sach' }),
  an: () => ({ ...NGOI, aB: [42, 112], aF: [60, 128 + s_(4) * 22], ly: 7, ghe: 1, doB: 'bat' }), guc: () => ({ ...NGOI, lean: 34, tilt: 34, ly: 13, aF: [58, 40], aB: [46, 34], ghe: 1 }),
  doc: () => ({ aF: [44, 112], aB: [34, 100], ly: 13, tilt: 9, do: 'giay' }), vac: () => ({ aF: [64, 94 + s_(3) * 4], aB: [52, 94 + s_(3) * 4], lean: -6, dy: s_(3) * 4, do: 'thung' }),
  lamviec: () => ({ aF: [52 + s_(4) * 12, 94 + s_(4, 1) * 14], aB: [40 + s_(4, 2) * 12, 88 + s_(4, 3) * 14], ly: 12, tilt: 8, ban: 1 }), ruabat: () => ({ aF: [56 + s_(9) * 8, 98], aB: [46 - s_(9) * 8, 92], ly: 11, tilt: 7, bon: 1, do: 'dia' }),
  chitay: u => ({ aF: [88, 90 + s_(3) * 3], lean: 5 }), khoanhtay: () => ({ aF: [34, 118], aB: [28, 112] }), chongnanh: () => ({ aF: [42, -44], aB: [-42, 44] }),
  mung: u => ({ aF: [150, 172 + s_(9) * 9], aB: [-150, -172 - s_(9) * 9], dy: -Math.abs(s_(7)) * 34, ly: -7 }), giatminh: u => ({ aF: [112, 160], aB: [-112, -160], dy: u < .4 ? -Math.sin(u / .4 * Math.PI) * 60 : 0 }),
  lacdau: () => ({ look: s_(8) * 1.1 }), gatdau: () => ({ tilt: 6 + s_(8) * 8, ly: 4 + s_(8) * 5 }), cuinguoi: u => ({ lean: 46 * ez(u / .5), tilt: 30 * ez(u / .5), ly: 11, aF: [40, 20], aB: [30, 14] }),
  nhinxa: () => ({ ly: -13, tilt: -7 }), motu: u => ({ lean: 24, tilt: 10, ly: 13, aF: [78, 84], aB: [60, 74], tu: ez((u - .35) / .6) }), quet: () => ({ aF: [44 + s_(5) * 16, 62 + s_(5) * 20], aB: [20 + s_(5) * 14, 66 + s_(5) * 18], lean: 12 + s_(5) * 4, ly: 13, tilt: 7, do: 'choi' }), nhay: () => ({ aF: [120, 160], aB: [-120, -160], dy: -Math.max(0, s_(8)) * 80, ly: -6 }), keovalidi: () => ({ ...buoc(8.6), aB: [-38, -18], keo: 1 }), dibo: () => buoc(8), chay: () => ({ ...buoc(13), lean: 14 }), vao: () => ({}), ra: () => ({}),
};
const CT = { buon: { tilt: 7, ly: 8 }, met: { tilt: 8, ly: 6, lean: 6 }, khoc: { tilt: 9, ly: 9 }, lo: { tilt: 2, lean: -2 }, gian: { lean: 5 }, cuoi: {}, ngac: { lean: -5 }, am: { tilt: 5, ly: 3 }, nghiem: {}, thuong: {} };
const SO = ['aF', 'aB', 'l1', 'l2', 'hip', 'lean', 'tilt', 'look', 'ly', 'dy', 'dx'];
function dang(ev, t, w, sd) { const o = { ...GOC }, h = (HD[ev.hanh] || HD.dung)(Math.max(0, t - ev.t), w, sd), c = CT[ev.cam] || {}; Object.assign(o, h); for (const k in c) o[k] = (o[k] || 0) + c[k] * (h[k] ? .4 : 1); return o; }
const dangDi = (a, t) => a.dc.find(d => t >= d.t0 && t < d.t1 && (d.cung || d.ai === a.ten)), xaDi = (a, t) => a.dc.reduce((z, d) => z + (t > d.t0 && (d.cung || d.ai === a.ten || t >= d.t1) ? d.v * (Math.min(t, d.t1) - d.t0) : 0), 0);
// nhịp riêng: động tác mạnh chuyển nhanh, buồn chuyển chậm (giây)
const CHUYEN = { giatminh: .14, mung: .2, nhay: .2, chitay: .22, vay: .22, duatien: .3, omdau: .4, cuidau: .6, khoc: .6, guc: .65, om: .55, cuinguoi: .6 }, CHAM = { buon: .55, khoc: .6, met: .55, am: .5 };
const daiChuyen = (e, c) => CHUYEN[e.hanh] || (e.cam !== c.cam && CHAM[e.cam]) || (e.cam === 'ngac' ? .18 : .34);
// lấy đà: nhún người xuống trước khi bật, hoặc kéo tay ra sau trước khi chỉ, vẫy
const DA = .16, NHUN = new Set(['giatminh', 'mung', 'nhay']), VUNG = new Set(['chitay', 'vay', 'duatien']);
const DA_P = { nhun: { hip: 24, l1: [40, -24], l2: [30, -36], aF: [-26, 6], aB: [-36, -4], lean: 9, tilt: 7, ly: 5 }, vung: { aF: [-18, 34], lean: -4, tilt: -3 } };
const DI_XE = new Set(['dapxe', 'laixe', 'dayxe']);
const kieuDa = (e, c) => !c || GIU.has(c.hanh) || DI[c.hanh] || ['vao', 'ra', 'ngoi', 'hoc', 'an', 'guc'].includes(c.hanh) ? null : NHUN.has(e.hanh) || e.cam === 'ngac' && e.hanh !== c.hanh ? 'nhun' : VUNG.has(e.hanh) && e.hanh !== c.hanh ? 'vung' : null;
const layDa = (p, kd, k) => { if (!kd || k <= 0 || p.ghe) return p; const o = { ...p }, D = DA_P[kd]; for (const z in D) o[z] = Array.isArray(D[z]) ? mix(p[z], D[z], k) : (p[z] || 0) + D[z] * k; return o; };
function chongDeKC(DS, getScale, minBound, maxBound) {
  if (!DS || DS.length < 2) return DS;
  const active = DS.filter(z => z && z.st && !z.st.an);
  if (active.length < 2) return DS;
  const meta = active.map((z, idx) => {
    const p = z.st.p || {};
    const isDog = !!(z.a && DANG[z.a.dang] && DANG[z.a.dang].cho) || !!p.cho;
    const s = typeof getScale === 'function' ? getScale(z) : (z.s || 1);
    const hw = (isDog ? 148 : p.nam ? 158 : (p.xedap || p.xemay || p.xe) ? 132 : 98) * s;
    const offscreen = !!(z.a && (z.a.ra != null || (z.a.ev && z.a.ev.some(e => e.hanh === 'vao'))) && (z.st.x < minBound || z.st.x > maxBound));
    return { z, idx, s, hw, offscreen, hanh: z.st.hanh || '' };
  }).filter(m => !m.offscreen);
  if (meta.length < 2) return DS;
  // Tách nhẹ nếu hai nhân vật bị trùng đúng một toạ độ (ví dụ cùng st.rieng)
  meta.sort((a, b) => a.z.st.x - b.z.st.x || a.idx - b.idx);
  for (let i = 0; i < meta.length - 1; i++) {
    if (Math.abs(meta[i + 1].z.st.x - meta[i].z.st.x) < 2) {
      meta[i].z.st.x -= 4;
      meta[i + 1].z.st.x += 4;
    }
  }
  const isClose = h => h === 'om' || h === 'duatien' || h === 'nhan';
  for (let pass = 0; pass < 8; pass++) {
    for (let i = 0; i < meta.length - 1; i++) {
      const L = meta[i], R = meta[i + 1];
      const avgS = (L.s + R.s) / 2;
      const closePair = isClose(L.hanh) || isClose(R.hanh);
      const minDist = closePair ? 0.78 * (L.hw + R.hw) : (L.hw + R.hw + 26 * avgS);
      const curDist = R.z.st.x - L.z.st.x;
      if (curDist < minDist) {
        const half = (minDist - curDist) / 2;
        L.z.st.x -= half;
        R.z.st.x += half;
      }
    }
    for (const m of meta) {
      if (minBound + m.hw <= maxBound - m.hw) {
        m.z.st.x = cl(m.z.st.x, minBound + m.hw, maxBound - m.hw);
      }
    }
  }
  return DS;
}
function tinh(a, t, w) { // trạng thái một người ở giây t
  let i = 0; while (i + 1 < a.ev.length && a.ev[i + 1].t <= t) i++; const e = a.ev[i], sd = hash(a.ten) + i; let p = dang(e, t, w, sd); const u = t - e.t, n = a.ev[i + 1];
  if (i) { const c = a.ev[i - 1], du = daiChuyen(e, c); if (u < du) { const q = layDa(dang(c, t, 0, sd - 1), kieuDa(e, c), 1), k = back(u / du); for (const z of SO) p[z] = mix(q[z], p[z], k); if (k < .5) { p.do = q.do; p.doB = q.doB; } } }
  if (n && t > n.t - DA) p = layDa(p, kieuDa(n, e), ez((t - n.t + DA) / DA));
  let x = a.x, an = false, f = a.f; const ev = a.ev.find(z => z.hanh === 'vao'); if (ev) { const d = 1.25, v = (t - ev.t) / d, tu = a.x <= (Q ? QX : 1210) ? a.x - 900 : a.x + 900; if (v < 0) an = true; else if (v < 1) { x = mix(tu, a.x, 1 - Math.pow(1 - v, 1.6)); Object.assign(p, buoc(9)); } }
  if (a.ra != null && t > a.ra) { const v = t - a.ra; f = -a.f; x = a.x + f * v * 520; const q = p.keo; Object.assign(p, buoc(9)); p.keo = q || a.ev.some(z => z.hanh === 'keovali'); if (p.keo) p.aB = [-34, -16]; if (v > 2.2) an = true; }
  if (a.dc) { const di = dangDi(a, t); x += xaDi(a, t); if (di && DI_XE.has(e.hanh)) f = di.v > 0 ? 1 : -1; if (di && !GIU.has(e.hanh) && !p.ghe) { const keo = p.keo; Object.assign(p, di.h === 'chay' ? { ...buoc(13), lean: 14 } : buoc(8)); if (keo) { p.keo = 1; p.aB = [-38, -18]; } f = di.v > 0 ? 1 : -1; }
    if (a.vt != null && t < a.vt + .95) { const v = cl((t - a.vt) / .95); if (!a.sau) x -= a.f * 430 * Math.pow(1 - v, 1.7); if (!DI_XE.has(e.hanh)) Object.assign(p, buoc(10)); }
    else if (!p.ghe && !p.nam) { if (w) { p.dy -= w * 8; p.tilt += s_(9) * w * 3.5; } if (i && e.cam === 'ngac' && u > 0 && u < .36) p.dy -= Math.sin(u / .36 * Math.PI) * 44; else if (e.cam === 'cuoi' && ['dung', 'noi'].includes(e.hanh)) p.dy -= Math.abs(s_(7)) * 5; } }
  if (DANG[a.dang] && DANG[a.dang].cho) p.cho = 1;
  return { x, f, p, cam: e.cam, u, an, hanh: e.hanh }; }

/* ================= VẼ NGƯỜI ================= */
const RH = 72;
function dauO(p, f) { if (p.nam) return [-172 * f, -104]; if (p.cho) return p.ghe ? [118 * f, -110] : [112 * f, -200]; const hip = [0, -150 + p.hip], r = p.lean * Math.PI / 180, neck = [Math.sin(r) * 132 * f, hip[1] - Math.cos(r) * 132]; return [neck[0] + 4 * f + Math.sin(r) * 60 * f, neck[1] - 64]; }
function nguoi(o) {
  const c = DANG[o.dang], f = o.f, p = o.p, t = T + (o.ph || 0), m = o.cam, br = s_(2.4, o.ph || 0) * 2.4, LW = 15;
  const D = (q, a, l) => [q[0] + Math.sin(a * Math.PI / 180) * l * f, q[1] + Math.cos(a * Math.PI / 180) * l];
  const hip = [0, -150 + p.hip], r = p.lean * Math.PI / 180, neck = [Math.sin(r) * 132 * f, hip[1] - Math.cos(r) * 132 + br], sh = [neck[0] - Math.sin(r) * 18 * f, neck[1] + 20];
  const tay = (a, ao) => { const e = D(sh, a[0], 68), h = D(e, a[1], 62); P([sh, e, h], { w: LW }); const q = [sh[0] + (e[0] - sh[0]) * .62, sh[1] + (e[1] - sh[1]) * .62]; if (!HALO) { P([sh, q], { w: 31 }); P([sh, q], { w: 20, col: ao, jit: 0 }); } E(h[0], h[1], 12.5, 12.5, '#fff', 5.5); return h; };
  const chan = a => { const k = D(hip, a[0], 78), q = D(k, a[1], 72); P([hip, k, q], { w: LW }); if (!HALO) { const z = [hip[0] + (k[0] - hip[0]) * .8, hip[1] + (k[1] - hip[1]) * .8]; P([hip, z], { w: 29 }); P([hip, z], { w: 18, col: c.quan, jit: 0 }); } P([[q[0] - 5 * f, q[1]], [q[0] + 24 * f, q[1]]], { w: 18 }); };
  if (p.ghe) { const y = hip[1] + 12; R(-52, y, 104, 18, '#a8703f', 6); P([[-40, y + 18], [-46, 0]], { w: 10 }); P([[40, y + 18], [46, 0]], { w: 10 }); }
  const hB = tay(p.aB, c.ao); if (p.doB) CAM_DO[p.doB](hB);
  if (p.keo) { const x = hB[0] - 22 * f; P([[hB[0], hB[1]], [x - 6 * f, -112]], { w: 7 }); R(x - 46 * (f > 0 ? 1 : .6) - 10, -112, 84, 100, BLUE, 7); P([[x - 22, -98], [x - 22, -26]], { w: 4, col: '#24577f' }); P([[x + 4, -98], [x + 4, -26]], { w: 4, col: '#24577f' }); E(x - 34, -6, 8, 8, INK, 0); E(x + 14, -6, 8, 8, INK, 0); }
  if (o.balo) P([[neck[0] - 18 * f, sh[1] + 2], [neck[0] - 62 * f, sh[1] + 14], [hip[0] - 62 * f, hip[1] - 20], [hip[0] - 18 * f, hip[1] - 14]], { close: 1, fill: '#3d6b8f', w: 7 });
  chan(p.l2); chan(p.l1);
  // thân áo
  const n = [Math.cos(r), Math.sin(r) * f], v = c.nu ? 25 : 30, e = c.nu ? 40 : 34, day = c.nu ? 24 : 12;
  const than = [[neck[0] - v * n[0], neck[1] + 8 - v * n[1]], [neck[0] + v * n[0], neck[1] + 8 + v * n[1]], [hip[0] + e, hip[1] + day], [hip[0] - e, hip[1] + day]];
  P(than, { close: 1, fill: c.ao, w: 8 });
  if (!HALO) { g.save(); g.beginPath(); than.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.clip(); g.fillStyle = 'rgba(20,10,30,.15)'; g.beginPath(); g.moveTo(neck[0] - 60 * f, neck[1] - 20); g.lineTo(neck[0] - 8 * f, neck[1]); g.lineTo(hip[0] - 4 * f, hip[1] + 40); g.lineTo(hip[0] - 80 * f, hip[1] + 40); g.fill(); if (c.cham) for (const [a, b] of [[-14, 34], [14, 56], [-18, 84], [16, 104], [-2, 128]]) { g.fillStyle = c.cham; g.beginPath(); g.arc(neck[0] + a, neck[1] + b, 7, 0, 7); g.fill(); } g.restore(); if (c.cavat) P([[neck[0] + 4 * f, neck[1] + 10], [neck[0] + 13 * f, neck[1] + 56], [neck[0] + 4 * f, neck[1] + 72], [neck[0] - 5 * f, neck[1] + 56]], { close: 1, fill: c.cavat, w: 4 }); if (c.ong_nghe) { P([[neck[0] - 18, neck[1] + 8], [neck[0] - 22, neck[1] + 48], [neck[0] + 18, neck[1] + 54], [neck[0] + 20, neck[1] + 8]], { w: 5, col: '#334155' }); E(neck[0] + 18 * f, neck[1] + 58, 9, 9, '#94a3b8', 4); } if (c.khan) { R(neck[0] - 24, neck[1] + 6, 48, 16, c.khan, 4); P([[neck[0] - 10 * f, neck[1] + 20], [neck[0] - 18 * f, neck[1] + 58], [neck[0] - 2 * f, neck[1] + 54], [neck[0] + 2 * f, neck[1] + 20]], { close: 1, fill: c.khan, w: 4 }); } if (c.mic_cai) { R(neck[0] + 8 * f, neck[1] + 34, 9, 12, '#0f172a', 2); E(neck[0] + 12.5 * f, neck[1] + 32, 4, 4, '#94a3b8', 2); } if (c.ghim) E(neck[0] - 14 * f, neck[1] + 34, 5, 5, c.ghim, 2); }
  // đầu
  const noi = o.noi || 0, tl = (p.tilt + (noi ? s_(9) * 2 * noi : s_(1.7, o.ph || 0) * 1.3)) * f, dx = neck[0] + 4 * f + Math.sin(r) * 60 * f, dy = neck[1] - 64;
  P([[neck[0], neck[1] + 8], [dx, dy + 40]], { w: LW });
  g.save(); g.translate(dx, dy); g.rotate(tl * Math.PI / 180); const tm = c.tocMau || INK;
  if (c.toc == 'bui') E(-52 * f, -48, 27, 25, tm, 8); if (c.toc == 'dai') P([[-50 * f, -40], [-84 * f, 10], [-78 * f, 92], [-26 * f, 96], [-10 * f, 40], [40 * f, -40]], { close: 1, fill: tm, w: 8 }); if (c.toc == 'haibim') { for (const s of [-1, 1]) E(s * 74, 18, 17, 30, tm, 7, INK, s * -.3); } if (c.toc == 'bob') P([[-70, -20], [-80, 40], [-60, 62], [60, 62], [80, 40], [70, -20]], { close: 1, fill: tm, w: 8 });
  E(0, 0, RH, RH * .97, '#fffdf8', 9);
  if (!HALO) { g.save(); g.beginPath(); g.arc(0, 0, RH - 4, 0, 7); g.clip(); g.fillStyle = 'rgba(120,90,110,.16)'; g.beginPath(); g.rect(-100, -100, 200, 200); g.moveTo(15 * f + RH + 1, -12); g.arc(15 * f, -12, RH + 1, 0, Math.PI * 2, true); g.fill('evenodd'); g.restore(); }
  const mai = (a0, a1, dy2) => { if (HALO) return; g.beginPath(); g.arc(0, 0, RH, Math.PI * a0, Math.PI * a1); g.quadraticCurveTo(12 * f, dy2, -RH * .97, -10); g.closePath(); g.fillStyle = tm; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); };
  if (c.toc == 'dung') P([[-50, -50], [-58, -84], [-34, -70], [-22, -106], [-4, -76], [14, -108], [26, -74], [50, -90], [50, -50], [30, -60], [10, -54], [-12, -62], [-30, -54]], { close: 1, fill: tm, w: 7 });
  if (['bui', 'dai', 'haibim', 'bob'].includes(c.toc)) mai(1.03, 1.97, -44); if (c.toc == 'ngan') mai(1.06, 1.94, -58); if (c.toc == 're') { if (!HALO) { g.beginPath(); g.arc(0, 0, RH + 2, Math.PI * 1.04, Math.PI * 1.97); g.quadraticCurveTo(40 * f, -44, 18 * f, -56); g.quadraticCurveTo(-20 * f, -30, -70 * f, -16); g.closePath(); g.fillStyle = tm; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); } P([[10 * f, -70], [30 * f, -92], [52 * f, -66]], { fill: tm, w: 7 }); }
  if (c.toc == 'troc') mai(1.12, 1.88, -64);
  if (c.toc == 'hoi') { E(-66 * f, -4, 13, 22, tm, 6); E(64 * f, -8, 8, 16, tm, 5); P([[-8, -72], [2, -86], [14, -72]], { w: 5 }); }
  const L = cl(p.look, -1.15, 1.15), ex = L * 17 * f, ey = p.ly + 2, chop = p.nham || ((t * .31 + (o.ph || 0)) % 1) > .968;
  if (!HALO) {
    if (m == 'cuoi' || m == 'am') { g.fillStyle = 'rgba(240,120,110,.32)'; for (const q of [-38, 38]) { g.beginPath(); g.ellipse(ex + q, ey + 20, 12, 8, 0, 0, 7); g.fill(); } }
    const mo = m == 'ngac' ? 1.5 : m == 'lo' ? 1.2 : 1; for (const q of [-21, 21]) { if (chop || m == 'khoc' && !noi) P([[ex + q - 11, ey + 1], [ex + q, ey + 5], [ex + q + 11, ey + 1]], { w: 6, jit: .5 }); else if (m == 'cuoi') P([[ex + q - 11, ey + 5], [ex + q, ey - 7], [ex + q + 11, ey + 5]], { w: 6.5, jit: .5 }); else { E(ex + q, ey, 8 * mo, (m == 'met' ? 6 : 11) * mo, INK, 0); g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + q + 3 * f, ey - 4, 3, 0, 7); g.fill(); if (m == 'met') P([[ex + q - 12, ey - 6], [ex + q + 12, ey - 6]], { w: 6, jit: .5 }); } }
    const lm = { buon: [-19, -30], khoc: [-17, -30], lo: [-20, -31], am: [-25, -29], gian: [-29, -16], nghiem: [-24, -22], ngac: [-38, -38], met: [-21, -25] }[m]; if (lm) { P([[ex - 35, ey + lm[0]], [ex - 12, ey + lm[1]]], { w: 6.5, jit: .6 }); P([[ex + 35, ey + lm[0]], [ex + 12, ey + lm[1]]], { w: 6.5, jit: .6 }); }
    if (c.kinhDen) { for (const q of [-21, 21]) R(ex + q - 19, ey - 13, 38, 26, '#151517', 7); P([[ex - 3, ey - 6], [ex + 3, ey - 6]], { w: 5 }); }
    if (c.seo) P([[ex + 36 * f, ey + 18], [ex + 50 * f, ey + 36]], { w: 4, col: '#b4574e' });
    if (c.kinh) { E(ex - 21, ey + 1, 19, 18, 'rgba(200,225,240,.35)', 5); E(ex + 21, ey + 1, 19, 18, 'rgba(200,225,240,.35)', 5); P([[ex - 3, ey], [ex + 3, ey]], { w: 5 }); }
    if (c.gia) { g.strokeStyle = 'rgba(31,27,26,.4)'; g.lineWidth = 3; for (const q of [-1, 1]) { g.beginPath(); g.arc(ex + q * 38, ey + 10, 8, q > 0 ? -.9 : Math.PI - .9, q > 0 ? .9 : Math.PI + .9); g.stroke(); } }
    const my = ey + 34; if (noi > .05) { E(ex, my, 11 + noi * 4, 3 + noi * 15, '#7c2018', 5.5); if (noi > .5) { g.fillStyle = '#e2766b'; g.beginPath(); g.ellipse(ex, my + noi * 8, 7, noi * 5, 0, 0, 7); g.fill(); } } else { g.beginPath(); if (m == 'cuoi') { g.arc(ex, my - 9, 19, .15, Math.PI - .15); g.closePath(); g.fillStyle = '#7c2018'; g.fill(); } else if (m == 'ngac') { g.ellipse(ex, my + 4, 9, 13, 0, 0, 7); g.fillStyle = '#7c2018'; g.fill(); } else if (m == 'lo') for (let i = 0; i <= 8; i++) { const X = ex - 19 + i * 4.8, Y = my + (i % 2 ? 4 : -4); i ? g.lineTo(X, Y) : g.moveTo(X, Y); } else if (['buon', 'khoc', 'gian'].includes(m)) g.arc(ex, my + 13, 15, Math.PI + .35, -.35); else if (m == 'nghiem' || m == 'met') { g.moveTo(ex - 13, my); g.lineTo(ex + 13, my); } else if (m == 'am') g.arc(ex, my - 11, 16, .4, Math.PI - .4); else g.arc(ex, my - 25, 27, Math.PI * .5 - .42, Math.PI * .5 + .42); g.lineWidth = 6.5; g.strokeStyle = INK; g.lineCap = g.lineJoin = 'round'; g.stroke(); }
    if (c.ria) P([[ex - 18, my - 12], [ex, my - 17], [ex + 18, my - 12]], { w: 8, col: tm == '#d9d4cf' ? '#a39b94' : tm });
    if (m == 'khoc') for (const q of [-21, 21]) { const z = (t * .75 + (q > 0 ? .4 : 0)) % 1; g.globalAlpha = 1 - z * z; E(ex + q, ey + 14 + z * 44, 7, 10, '#6bb8ea', 3); g.globalAlpha = 1; }
    if (m == 'lo' || m == 'met') { const z = (t * .7) % 1; g.globalAlpha = 1 - z * z; const X = -54 * f, Y = -30 + z * 46; g.beginPath(); g.moveTo(X, Y - 20); g.quadraticCurveTo(X + 15, Y + 6, X, Y + 9); g.quadraticCurveTo(X - 15, Y + 6, X, Y - 20); g.fillStyle = '#6bb8ea'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.globalAlpha = 1; }
    if (m == 'gian') { g.save(); g.translate(50 * f, -50); for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); P([[4, 5], [6, 16], [17, 16]].map(q => q), { w: 5, col: RED, jit: .6 }); } g.restore(); }
  }
  if (c.toc == 'non') { P([[-112, -26], [0, -118], [112, -26]], { close: 1, fill: '#ecd9a0', w: 9 }); if (!HALO) { g.strokeStyle = 'rgba(120,90,40,.4)'; g.lineWidth = 3; for (const q of [.35, .68]) { g.beginPath(); g.moveTo(-112 * q, -118 + 92 * q); g.lineTo(112 * q, -118 + 92 * q); g.stroke(); } } }
  if (c.toc == 'mu') { if (!HALO) { g.beginPath(); g.arc(0, -8, RH + 4, Math.PI, 0); g.closePath(); g.fillStyle = c.muMau; g.fill(); g.lineWidth = 8; g.strokeStyle = INK; g.stroke(); } P([[30 * f, -10], [112 * f, -5]], { w: 15 }); }
  if (!HALO && c.bang_dau) { R(-RH + 4, -46, RH * 2 - 8, 16, c.bang_dau, 5); P([[-RH + 10, -38], [RH - 10, -38]], { w: 4, col: '#dc2626' }); }
  if (!HALO && c.no_dau) { g.beginPath(); g.arc(0, -10, RH + 5, Math.PI * 1.12, Math.PI * 1.88); g.lineWidth = 7; g.strokeStyle = c.no_dau; g.stroke(); const bx = -24 * f, by = -RH - 4; P([[bx, by], [bx - 22, by - 16], [bx - 20, by + 12]], { close: 1, fill: c.no_dau, w: 4.5 }); P([[bx, by], [bx + 22, by - 14], [bx + 20, by + 12]], { close: 1, fill: c.no_dau, w: 4.5 }); E(bx, by, 7, 7, '#fef08a', 3); }
  if (!HALO && c.mu_phi_cong) { P([[-RH - 6, -24], [-RH + 4, -84], [RH - 4, -84], [RH + 6, -24]], { close: 1, fill: c.mu_phi_cong, w: 6 }); R(-RH - 10, -28, RH * 2 + 20, 12, '#020617', 4); P([[22 * f, -18], [94 * f, -14]], { w: 12, col: '#020617' }); E(0, -56, 13, 10, '#facc15', 3); }
  if (!HALO && c.mu_tiep_vien) { P([[-RH * .68, -42], [-RH * .52, -82], [RH * .52, -82], [RH * .68, -42]], { close: 1, fill: c.mu_tiep_vien, w: 5.5 }); R(-RH * .7, -50, RH * 1.4, 9, '#fbbf24', 3); }
  if (!HALO && c.tainghe) { g.beginPath(); g.arc(0, -4, RH + 9, Math.PI * 1.05, Math.PI * 1.95); g.lineWidth = 10; g.strokeStyle = '#1e293b'; g.stroke(); for (const s of [-1, 1]) { E(s * (RH + 4), 2, 13, 24, '#0f172a', 5); E(s * (RH + 6), 2, 6, 14, c.tainghe, 2); } }
  g.restore();
  const hF = tay(p.aF, c.ao); if (p.do) { CAM_DO[p.do](p.do == 'thung' && f < 0 ? [hF[0] - 70, hF[1]] : p.do == 'dien_thoai' ? hF : [hF[0] - (f < 0 ? 26 : 0), hF[1]]); E(hF[0], hF[1], 12.5, 12.5, '#fff', 5.5); }
}
function doSau(p, f) { // đồ đạc nằm sau lưng người: xe, dây phơi, giường
  if (p.xemay) xeMay(8 * f, 0, .74, '#3f6fb0', f); if (!p.xedap && !p.day && p.day !== 0 && !p.nam && p.tulanh == null) return; g.save(); g.scale(f, 1);
  if (p.xedap) { const a = p.dap, C = [26, -72], b = -86, v = 126, Y = -58, banh = x => { g.beginPath(); g.arc(x, Y, 55, 0, 7); g.lineWidth = HALO ? 18 : 8; g.strokeStyle = HALO ? HC : '#26221f'; g.stroke(); if (HALO) return; g.beginPath(); g.arc(x, Y, 48, 0, 7); g.lineWidth = 2.5; g.strokeStyle = '#cfc7b8'; g.stroke(); g.lineWidth = 1.5; g.strokeStyle = 'rgba(50,44,40,.75)'; g.beginPath(); for (let i = 0; i < 12; i++) { const q = a * 1.2 + i * .5236; g.moveTo(x + Math.cos(q) * 6, Y + Math.sin(q) * 6); g.lineTo(x + Math.cos(q + .15) * 48, Y + Math.sin(q + .15) * 48); } g.stroke(); E(x, Y, 6, 6, '#8d979b', 3); };
    banh(b); banh(v); const kh = [[[b, Y], C], [C, [-18, -178]], [C, [88, -162]], [[b, Y], [-14, -164]], [[84, -172], [v, Y]], [[84, -172], [100, -212]]]; for (const q of kh) P(q, { w: 10, jit: .3 }); if (!HALO) for (const q of kh.slice(0, 5)) P(q, { w: 5, col: '#3f7f86', jit: .3 }); P([[-44, -190], [14, -190]], { w: 14, col: '#5a3a2a', jit: .3 }); P([[88, -216], [116, -210]], { w: 8, jit: .3 }); R(112, -196, 54, 40, '#c99f6c', 4); P([[b - 26, -122], [-30, -122]], { w: 7, jit: .3 }); if (!HALO) { g.beginPath(); g.arc(C[0], C[1], 13, 0, 7); g.fillStyle = '#c9c3b5'; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); } for (const k of [0, Math.PI]) P([C, [C[0] + Math.cos(a + k) * 20, C[1] + Math.sin(a + k) * 20]], { w: 5, jit: .2 }); }
  if (p.tulanh != null) { const q = p.oTu || [138, -330, 330, 0]; tuLanh(q[0], q[1], q[2] - q[0], q[3] - q[1], p.tulanh, !!p.oTu); }
  if (p.day != null && !p.nam) { const k = p.day, vai = (x, y, w, h, c) => { const G = s_(2.1, x) * 7; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.quadraticCurveTo(x + w + G * .4, y + h * .5, x + w + G, y + h + s_(3, x) * 5); g.quadraticCurveTo(x + w / 2 + G, y + h + 9 + s_(3, x + 1) * 6, x + G, y + h - s_(3, x) * 5); g.quadraticCurveTo(x + G * .4, y + h * .5, x, y); g.closePath(); g.lineJoin = 'round'; if (!HALO) { g.fillStyle = c; g.fill(); } g.lineWidth = HALO ? 14 : 5; g.strokeStyle = HALO ? HC : INK; g.stroke(); if (!HALO) { g.strokeStyle = 'rgba(40,16,20,.16)'; g.lineWidth = 9; for (const q of [.3, .65]) { g.beginPath(); g.moveTo(x + w * q, y + 4); g.lineTo(x + w * q + G * .8, y + h - 6); g.stroke(); } } }, kep = x => R(x - 4, -356, 9, 26, '#f0c14b', 3);
    P([[-230, -352], [40, -340], [330, -352]], { w: 5, jit: .4 }); for (const x of [-230, 330]) P([[x, -366], [x, 0]], { w: 12, jit: .4 }); vai(-190, -346, 78, 120, '#eef2ea'); vai(-98, -343, 56, 96, BLUE); vai(182, -344, 100, 130, '#f2c14e'); for (const x of [-180, -122, -92, -50, 192, 272]) kep(x); vai(44, mix(-196, -340, k), 104, 138, '#d8432b'); if (p.dayb) for (const x of [54, 138]) kep(x); P([[150, -56], [170, 0], [262, 0], [282, -56]], { close: 1, fill: '#b9c4c8', w: 6 }); E(216, -56, 66, 15, '#6d94ad', 5); }
  if (p.nam && !p.giuongSan) { R(-262, -64, 500, 40, '#e9dfca', 6); R(-272, -30, 520, 22, '#8a6b4e', 6); for (const x of [-254, 230]) P([[x, -10], [x, 74]], { w: 14 }); P([[-272, -150], [-272, 74]], { w: 16, col: '#7a5b40' }); g.beginPath(); g.ellipse(-196, -72, 74, 25, 0, 0, 7); g.fillStyle = '#fffdf6'; if (!HALO) g.fill(); g.lineWidth = 5; g.strokeStyle = HALO ? HC : INK; g.stroke(); }
  g.restore(); }
/* tủ lạnh mở cửa: k = độ mở; san = tủ đã có trong tranh nên chỉ vẽ phần mở */
function tuLanh(x, y, w, h, k, san) { if (!san) { R(x, y, w, h, '#eef1ef', 7); } if (k < .05) { if (!san) P([[x + 14, y + 40], [x + 14, y + 90]], { w: 8 }); return; } const a = x + w * (san ? .24 : .05), b = x + w * (san ? .97 : .95), t = y + h * (san ? .06 : .03), d = y + h * .965; R(a, t, b - a, d - t, '#fff3cf', 6); if (!HALO) { const q = g.createRadialGradient((a + b) / 2, t + 20, 10, (a + b) / 2, t + 20, h); q.addColorStop(0, 'rgba(255,240,180,.75)'); q.addColorStop(1, 'rgba(255,240,180,0)'); g.fillStyle = q; g.fillRect(a - h * .5, t - h * .3, h * 1.5, h * 1.5); } const H = d - t; for (const v of [.3, .56, .8]) P([[a, t + H * v], [b, t + H * v]], { w: 5, jit: .3 }); const W0 = b - a; for (let i = 0; i < 4; i++) E(a + W0 * (.18 + i * .2), t + H * .3 - 15, 9, 13, '#fbe3c2', 3.5); R(a + W0 * .12, t + H * .56 - 44, W0 * .26, 42, '#7cae5c', 4); R(a + W0 * .56, t + H * .56 - 54, W0 * .16, 52, '#e88b3a', 4); R(a + W0 * .16, t + H * .8 - 40, W0 * .5, 38, '#d8604a', 4); R(a + W0 * .12, t + H * .85, W0 * .76, H * .11, '#bfe0c4', 4); const o = W0 * .62 * k; P([[b, t], [b + o, t - H * .07], [b + o, d + H * .07], [b, d]], { close: 1, fill: '#dfe5e3', w: 6 }); for (const v of [.3, .62]) P([[b + 8, t + H * v], [b + o - 8, t + H * (v - .03)]], { w: 5, col: '#9aa7ad' }); }
function doSan(p, x, gy, s, f) { // đồ đạc đi kèm hành động
  g.save(); g.translate(x, gy); g.scale(s, s);
  if (p.tu != null) { const X = 118 * f, k = p.tu; g.translate(X, 0); P([[-84, -104], [-84 - 14 * k, -104 - 78 * k], [84 - 14 * k, -104 - 78 * k], [84, -104]], { close: 1, fill: '#7a4a28', w: 8 }); if (k > .2 && !HALO) { g.fillStyle = 'rgba(255,220,130,' + .5 * k + ')'; g.beginPath(); g.moveTo(-76, -104); g.lineTo(-120, -240); g.lineTo(120, -240); g.lineTo(76, -104); g.fill(); for (let i = 0; i < 4; i++) toTien(-40 + i * 26, -110 - k * 12 - (i % 2) * 8, .7, -.3 + i * .2); } R(-84, -104, 168, 104, '#94602f', 8); R(-84, -70, 168, 12, '#6b4020', 4); R(-14, -84, 28, 34, '#e8c56a', 5); }
  if (p.nam && !p.giuongSan && !HALO) { g.save(); g.scale(f, 1); g.translate(0, -74); const h = s_(1.6) * 4; g.beginPath(); g.moveTo(-92, -62); g.quadraticCurveTo(-90, -138 - h, -30, -140 - h); g.quadraticCurveTo(60, -136 - h * .6, 150, -124); g.quadraticCurveTo(236, -116, 240, -30); g.lineTo(-92, -34); g.closePath(); g.fillStyle = '#5d87a6'; g.fill(); g.lineWidth = 6; g.lineJoin = 'round'; g.strokeStyle = INK; g.stroke(); g.strokeStyle = 'rgba(20,30,60,.25)'; g.lineWidth = 7; for (const q of [-30, 60, 150]) { g.beginPath(); g.moveTo(q, -118); g.quadraticCurveTo(q + 18, -80, q + 6, -40); g.stroke(); } g.restore(); }
  if (p.bep) { const X = 118 * f; R(X - 92, -128, 190, 128, '#b9a890', 7); R(X - 100, -146, 206, 20, '#8d979b', 6); if (!HALO) for (let i = 0; i < 5; i++) { const q = 10 + 6 * s_(14, i); P([[X - 30 + i * 14, -146], [X - 26 + i * 14, -152 - q], [X - 20 + i * 14, -146]], { close: 1, fill: '#f0803a', w: 0 }); } P([[X - 56, -182], [X + 56, -182], [X + 34, -152], [X - 34, -152]], { close: 1, fill: '#3b3a40', w: 6 }); P([[X + 56 * f, -178], [X + 96 * f, -192]], { w: 9 }); if (!HALO) for (let i = 0; i < 4; i++) { const q = (T * .5 + i / 4) % 1; g.globalAlpha = .55 * (1 - q); E(X - 26 + i * 18 + s_(2, i) * 6, -196 - q * 110, 10 + q * 18, 9 + q * 14, '#fff', 0); g.globalAlpha = 1; } }
  if (p.maytinh) { const X = 120 * f; R(X - 78, -112, 200 * 1, 15, '#c98f55', 6); for (const q of [-66, 108]) P([[X + q, -98], [X + q, 0]], { w: 10 }); P([[X - 30 * f, -116], [X + 30 * f, -116], [X + 50 * f, -176], [X - 6 * f, -176]], { close: 1, fill: '#4a5560', w: 5 }); if (!HALO) { const q = g.createRadialGradient(X - 10 * f, -150, 6, X - 10 * f, -150, 120); q.addColorStop(0, 'rgba(190,225,255,.4)'); q.addColorStop(1, 'rgba(190,225,255,0)'); g.fillStyle = q; g.fillRect(X - 130, -270, 240, 240); } P([[X - 62 * f, -114], [X + 26 * f, -114]], { w: 7, col: '#8d979b' }); }
  if (p.xehang) { const X = 176 * f; P([[104 * f, -178], [112 * f, -30], [250 * f, -30]], { w: 10, col: '#59646b' }); for (const [a, b, c] of [[-46, -122, '#c99358'], [24, -108, '#d6a56c'], [-30, -200, '#bd8649']]) R(X + a, b + (b === -200 ? 4 : 4), 72, b === -108 ? 74 : 78, c, 5); for (const q of [126, 236]) E(q * f, -14, 14, 14, '#2b2b33', 5); }
  if (p.va) { const X = 116 * f; P([[X - 80, -40], [X - 96, -130], [X + 64, -130], [X + 80, -40]], { close: 1, fill: '#93382a', w: 6 }); R(X - 80, -46, 160, 46, '#b8432f', 6); for (const [q, c] of [[-56, BLUE], [-8, '#f2c14e'], [40, '#eef2ea']]) R(X + q - 22, -62, 44, 24, c, 4); }
  if (p.xe) { g.restore(); g.save(); g.translate(x, gy); g.scale(s, s); xeMay(20 * f, 0, .78, '#3f6fb0', f); }
  if (p.ban) { const X = 112 * f; R(X - 92, -132, 184, 20, '#8d979b', 7); P([[X - 74, -112], [X - 74, 0]], { w: 11 }); P([[X + 74, -112], [X + 74, 0]], { w: 11 }); const q = (T * .35) % 1; R(X - 60 + q * 70 * f, -170, 52, 38, '#c99358', 5); }
  if (p.bon) { const X = 116 * f; R(X - 96, -134, 192, 24, '#d3dadd', 7); R(X - 84, -110, 168, 110, '#b9c4c8', 7); for (let i = 0; i < 5; i++) E(X + 44 * f, -142 - i * 13, 40, 9, '#fff', 4.5); if (!HALO) for (let i = 0; i < 5; i++) { const q = (T * .6 + i / 5) % 1; g.globalAlpha = 1 - q; E(X - 40 * f + i * 14, -146 - q * 110, 6 + i % 3 * 4, 6 + i % 3 * 4, 'rgba(255,255,255,.75)', 3, '#58a9e0'); g.globalAlpha = 1; } }
  g.restore(); }

/* ================= BỐI CẢNH VẼ BẰNG CODE ================= */
const grad = (x0, y0, x1, y1, ...c) => { const q = g.createLinearGradient(x0, y0, x1, y1); c.forEach((z, i) => q.addColorStop(i / (c.length - 1), z)); return q; };
const FR = (x, y, w, h, c) => { g.fillStyle = c; g.fillRect(x, y, w, h); };
const bongDo = (x, y, rx, ry) => { const q = g.createRadialGradient(x, y, 0, x, y, rx); q.addColorStop(0, 'rgba(20,12,20,.35)'); q.addColorStop(1, 'rgba(20,12,20,0)'); g.save(); g.translate(x, y); g.scale(1, ry / rx); g.translate(-x, -y); g.fillStyle = q; g.fillRect(x - rx, y - rx, 2 * rx, 2 * rx); g.restore(); };
const tia = (x, y, w, h, l, a) => { g.fillStyle = `rgba(255,244,205,${a})`; g.beginPath(); g.moveTo(x, y); g.lineTo(x + w, y); g.lineTo(x + w + l, y + h); g.lineTo(x + l - 60, y + h); g.fill(); };
const may = (x, y, s, c = '#fff') => { g.fillStyle = c; g.beginPath(); for (const [a, b, r] of [[0, 8, 48], [70, -26, 78], [160, -14, 66], [230, 10, 46]]) { g.moveTo(x + a * s + r * s, y + b * s); g.arc(x + a * s, y + b * s, r * s, 0, 7); } g.rect(x, y - 4 * s, 230 * s, 60 * s); g.fill(); };
const VE_NEN = {
  san_bay() {
    FR(0, 0, WW, WH, grad(0, 0, 0, 900, '#e9d9bd', '#d9c19a')); FR(0, 120, WW, 720, grad(0, 120, 0, 840, '#6fb4dd', '#f7dcb4')); may(260, 330, 1.2, 'rgba(255,255,255,.85)'); may(1500, 260, 1.5, 'rgba(255,255,255,.8)'); may(900, 420, .8, 'rgba(255,255,255,.6)');
    FR(0, 690, WW, 150, grad(0, 690, 0, 840, '#b9b6a4', '#9d9a8c')); for (let i = 0; i < 12; i++) FR(i * 220 + 30, 770, 110, 8, '#f2efdc');
    // máy bay đỗ
    g.save(); g.translate(690, 560); P([[-330, 30], [-250, -50], [300, -50], [420, -150], [476, -150], [430, 0], [390, 50], [-260, 60]], { close: 1, fill: '#f4f5f3', w: 7 }); P([[-40, 30], [120, 150], [200, 150], [110, 24]], { close: 1, fill: '#c9d0d4', w: 6 }); P([[420, -150], [476, -150], [452, -70], [372, -110]], { close: 1, fill: RED, w: 5 }); for (let i = 0; i < 13; i++) E(-200 + i * 38, -12, 8, 10, '#3d5a73', 3); P([[-318, 10], [-276, -26], [-246, -22], [-256, 12]], { close: 1, fill: '#3d5a73', w: 4 }); R(-120, 60, 12, 60, '#555', 3); R(150, 60, 12, 60, '#555', 3); E(-114, 126, 18, 18, INK, 0); E(156, 126, 18, 18, INK, 0); g.restore();
    for (let x = 0; x <= WW; x += 403) R(x - 14, 110, 28, 735, '#6d6257', 5); R(-20, 440, WW + 40, 14, '#6d6257', 4); R(-20, 100, WW + 40, 30, '#5b5048', 6); R(-20, 828, WW + 40, 32, '#5b5048', 6);
    FR(0, 860, WW, 500, grad(0, 860, 0, 1351, '#cdb894', '#a98f6a')); g.strokeStyle = 'rgba(90,70,40,.28)'; g.lineWidth = 4; for (let i = -10; i < 24; i++) { g.beginPath(); g.moveTo(1210 + (i - 7) * 150, 860); g.lineTo(1210 + (i - 7) * 420, 1351); g.stroke(); } for (const y of [920, 1010, 1140, 1310]) { g.beginPath(); g.moveTo(0, y); g.lineTo(WW, y); g.stroke(); }
    for (let i = 0; i < 6; i++) tia(i * 403 + 40, 862, 300, 470, -260, .13);
    R(860, -10, 700, 186, '#26313d', 8); TX('GA ĐI QUỐC TẾ', 1240, 90, 58, { w: 800, col: YEL }); TX('INTERNATIONAL DEPARTURES', 1240, 142, 28, { w: 700, col: '#e8e4d8' }); P([[884, 104], [916, 72], [916, 92], [950, 92], [950, 116], [916, 116], [916, 136]], { close: 1, fill: YEL, w: 0 });
    // hàng ghế chờ
    for (const X of [60, 1900]) { bongDo(X + 230, 1075, 300, 40); for (let i = 0; i < 3; i++) { R(X + i * 150, 900, 132, 96, '#3f6f8f', 7); R(X + i * 150 - 4, 996, 140, 26, '#335b76', 6); } P([[X, 1030], [X + 440, 1030]], { w: 12 }); P([[X + 50, 1030], [X + 40, 1080]], { w: 11 }); P([[X + 390, 1030], [X + 400, 1080]], { w: 11 }); }
    g.save(); g.translate(1790, 850); R(-90, -380, 180, 240, '#1d2a36', 7); for (let i = 0; i < 5; i++) { TX(['HAN  SGN', 'HAN  DAD', 'SGN  PQC', 'HAN  CXR', 'DAD  SGN'][i], -14, -345 + i * 44, 24, { w: 700, col: i ? '#e6dca8' : '#8fe0a8' }); E(66, -345 + i * 44, 6, 6, i ? YEL : '#5fd07f', 0); } P([[0, -140], [0, 60]], { w: 13 }); g.restore();
  },
  may_bay() {
    FR(0, 0, WW, WH, grad(0, 0, 0, WH, '#33508f', '#8c7fb8', '#f2a678', '#ffd9a0')); E(1880, 930, 110, 110, '#ffe9b0', 0); const q = g.createRadialGradient(1880, 930, 60, 1880, 930, 620); q.addColorStop(0, 'rgba(255,235,180,.75)'); q.addColorStop(1, 'rgba(255,235,180,0)'); g.fillStyle = q; g.fillRect(1200, 300, 1220, 1051);
    for (let i = 0; i < 16; i++) may((i * 331) % 2500 - 120, 1130 + (i * 67) % 190, 1.1 + (i % 4) * .35, i % 2 ? 'rgba(255,226,205,.9)' : 'rgba(214,170,190,.85)'); for (let i = 0; i < 7; i++) may((i * 503) % 2300, 260 + (i * 131) % 420, .5 + (i % 3) * .2, 'rgba(255,215,205,.5)');
  },
  cua_hang() {
    FR(0, 0, WW, 870, grad(0, 0, 0, 870, '#f4f1e2', '#dfe9dc')); R(-20, -20, WW + 40, 150, '#2f8f6b', 8); FR(0, 100, WW, 12, '#f5b82e'); TX('CỬA HÀNG TIỆN LỢI', 1190, 46, 66, { w: 800, col: '#fff' }); TX('24H', 1660, 46, 66, { w: 800, col: YEL });
    for (let i = 0; i < 5; i++) { FR(150 + i * 480, 160, 300, 18, '#fff'); const q = g.createLinearGradient(0, 178, 0, 520); q.addColorStop(0, 'rgba(255,255,240,.6)'); q.addColorStop(1, 'rgba(255,255,240,0)'); g.fillStyle = q; g.beginPath(); g.moveTo(150 + i * 480, 178); g.lineTo(450 + i * 480, 178); g.lineTo(540 + i * 480, 520); g.lineTo(60 + i * 480, 520); g.fill(); }
    // cửa kính đêm
    R(40, 240, 420, 640, '#1d2c50', 10); for (const [a, b, r] of [[120, 420, 30], [330, 350, 22], [260, 560, 40], [390, 610, 26]]) { g.globalAlpha = .35; E(a, b, r, r, ['#f5b82e', '#e2766b', '#7fc6ef', '#f5b82e'][a % 4], 0); g.globalAlpha = 1; } P([[250, 240], [250, 880]], { w: 10 }); P([[226, 540], [226, 640]], { w: 9 }); P([[274, 540], [274, 640]], { w: 9 }); g.fillStyle = 'rgba(255,255,255,.1)'; g.beginPath(); g.moveTo(60, 860); g.lineTo(200, 260); g.lineTo(240, 260); g.lineTo(110, 860); g.fill();
    // kệ hàng
    const C = [RED, YEL, BLUE, '#3f8f6b', '#e88b3a', '#8d5a86', '#57b0a0', '#f0a0a8']; for (const X of [540, 1010]) { R(X, 330, 420, 545, '#fffaf0', 9); for (let r = 0; r < 4; r++) { const y = 452 + r * 132; FR(X + 6, y - 112, 408, 112, 'rgba(90,110,100,.18)'); for (let i = 0; i < 9; i++) { const h = 58 + (i * 7 + r * 5) % 4 * 11; R(X + 14 + i * 44, y - h, 37, h, C[(i * 3 + r * 5 + (X > 600 ? 2 : 0)) % 8], 4); FR(X + 20 + i * 44, y - h * .62, 25, 12, 'rgba(255,255,255,.75)'); } R(X - 4, y, 428, 14, '#cfd8cf', 5); for (let i = 0; i < 4; i++) FR(X + 24 + i * 104, y + 2, 50, 10, '#f5b82e'); } }
    // tủ lạnh
    R(1480, 300, 360, 575, '#c9d9de', 9); for (let k = 0; k < 2; k++) { R(1496 + k * 168, 320, 158, 540, '#e6f5fa', 7); for (let r = 0; r < 4; r++) { for (let i = 0; i < 4; i++) { R(1506 + k * 168 + i * 36, 366 + r * 130, 26, 74, C[(i + r + k * 3) % 8], 4); R(1512 + k * 168 + i * 36, 350 + r * 130, 14, 18, '#fff', 3); } R(1496 + k * 168, 442 + r * 130, 158, 8, '#b7c8ce', 3); } g.fillStyle = 'rgba(255,255,255,.25)'; g.beginPath(); g.moveTo(1500 + k * 168, 850); g.lineTo(1580 + k * 168, 325); g.lineTo(1610 + k * 168, 325); g.lineTo(1540 + k * 168, 850); g.fill(); }
    FR(0, 875, WW, 480, grad(0, 875, 0, 1351, '#cfdad3', '#9fb3aa')); P([[0, 875], [WW, 875]], { w: 8 }); g.strokeStyle = 'rgba(40,70,60,.2)'; g.lineWidth = 4; for (let i = -10; i < 24; i++) { g.beginPath(); g.moveTo(1210 + (i - 7) * 170, 875); g.lineTo(1210 + (i - 7) * 440, 1351); g.stroke(); } for (const y of [940, 1030, 1160, 1320]) { g.beginPath(); g.moveTo(0, y); g.lineTo(WW, y); g.stroke(); }
    // quầy
    bongDo(2120, 1180, 420, 60); R(1860, 820, 600, 350, '#c98f55', 9); R(1836, 780, 640, 50, '#e7b87c', 9); R(1900, 880, 180, 220, '#b57c44', 6); R(2120, 880, 180, 220, '#b57c44', 6); R(2080, 620, 190, 130, '#3c4146', 8); R(2098, 636, 154, 96, '#9fe0b8', 5); R(2150, 750, 50, 32, '#3c4146', 6); R(1890, 700, 110, 80, '#fffaf0', 6); for (let i = 0; i < 3; i++) E(1915 + i * 30, 720, 12, 12, C[i], 4);
  },
  lop_hoc() {
    FR(0, 0, WW, 880, grad(0, 0, 0, 880, '#f0e4c8', '#e3d2ac')); FR(0, 640, WW, 240, '#9fb89a'); P([[0, 640], [WW, 640]], { w: 8 });
    R(640, 180, 1080, 420, '#8a5a34', 11); R(664, 204, 1032, 372, '#2f5d4d', 7); g.globalAlpha = .9; TX('XIN CHÀO!', 900, 310, 64, { w: 700, col: '#f4f1e2' }); TX('Học tốt nhé', 900, 410, 42, { w: 600, col: '#f4f1e2' }); TX('SÁNG TẠO', 1350, 310, 60, { w: 700, col: '#f4f1e2' }); TX('Mỗi ngày', 1350, 410, 42, { w: 600, col: '#f4f1e2' }); TX('Tri thức là sức mạnh', 1180, 510, 48, { w: 600, col: '#f7dd8a' }); g.globalAlpha = 1; R(1080, 586, 260, 18, '#8a5a34', 5); R(1120, 576, 46, 12, '#fff', 3);
    for (const X of [60, 2000]) { R(X, 190, 380, 420, '#fffdf6', 10); FR(X + 14, 204, 352, 392, grad(0, 204, 0, 596, '#8fcbe8', '#fbe6bd')); may(X + 60, 340, .7, 'rgba(255,255,255,.85)'); g.fillStyle = '#7fae6c'; g.beginPath(); g.arc(X + 90, 610, 90, Math.PI, 0); g.arc(X + 250, 620, 120, Math.PI, 0); g.fill(); R(X + 182, 190, 14, 420, '#fffdf6', 5); R(X, 390, 380, 14, '#fffdf6', 5); R(X - 14, 606, 408, 22, '#fffdf6', 6); }
    E(1860, 250, 62, 62, '#fff', 8); P([[1860, 250], [1860, 212]], { w: 7 }); P([[1860, 250], [1888, 262]], { w: 8 }); R(500, 220, 110, 150, '#fff', 6); FR(512, 232, 86, 70, '#f0b0a0'); R(500, 390, 110, 150, '#fff', 6); FR(512, 402, 86, 70, '#a7bfe0');
    FR(0, 880, WW, 480, grad(0, 880, 0, 1351, '#c79a63', '#9a6f42')); P([[0, 880], [WW, 880]], { w: 8 }); g.strokeStyle = 'rgba(70,40,10,.3)'; g.lineWidth = 4; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(0, 915 + i * i * 6 + i * 10); g.lineTo(WW, 915 + i * i * 6 + i * 10); g.stroke(); } tia(70, 884, 360, 460, 420, .2); tia(1990, 884, 360, 460, -420, .16);
    for (const [X, Y, s] of [[60, 1130, 1.25], [480, 960, .95], [1600, 960, .95], [1930, 1130, 1.25]]) { bongDo(X + 170 * s, Y + 150 * s, 240 * s, 34 * s); R(X, Y - 30 * s, 340 * s, 34 * s, '#dca963', 8); P([[X + 30 * s, Y], [X + 18 * s, Y + 150 * s]], { w: 12 }); P([[X + 310 * s, Y], [X + 322 * s, Y + 150 * s]], { w: 12 }); R(X + 60 * s, Y - 62 * s, 110 * s, 32 * s, BLUE, 6); R(X + 70 * s, Y - 88 * s, 96 * s, 26 * s, RED, 6); R(X + 230 * s, Y - 84 * s, 34 * s, 54 * s, '#57b0a0', 6); }
  },
  pho_dai() {
    FR(0, 0, WW, WH, grad(0, 0, 0, 900, '#161f45', '#3a3470', '#7d4f86')); for (let i = 0; i < 60; i++) { g.globalAlpha = .3 + (i % 5) * .14; FR((i * 397) % WW, (i * 173) % 330, 4, 4, '#fff'); } g.globalAlpha = 1;
    // tháp và nhà xa
    g.fillStyle = '#3d3a78'; for (let i = 0; i < 20; i++) { const h = 180 + (i * 97) % 220; g.fillRect(i * 126, 760 - h, 118, h); } for (let i = 0; i < 130; i++) { g.globalAlpha = .6; FR((i * 211) % WW, 420 + (i * 89) % 320, 9, 13, '#f5cf7a'); } g.globalAlpha = 1; g.save(); g.translate(1230, 760); for (let i = 0; i < 8; i++) P([[-46 + i * 2, -i * 62], [-58 + i * 2, -(i + 1) * 62], [58 - i * 2, -(i + 1) * 62], [46 - i * 2, -i * 62]], { close: 1, fill: i % 2 ? '#5a66a6' : '#4e5a98', w: 5 }); P([[0, -496], [0, -610]], { w: 12 }); R(-30, -530, 60, 36, '#4e5a98', 5); g.restore();
    // dãy cửa hàng hai bên (biển hiệu 100% tiếng Việt)
    const bien = [['PHỞ BÒ', RED, '#fff3c4'], ['TRÀ SỮA', '#2f8f6b', '#fff'], ['BÚN CHẢ', '#e88b3a', '#fff'], ['TRÁI CÂY', '#8d3f8a', '#ffe9a0'], ['CƠM TẤM', BLUE, '#fff']];
    const nha = (X, w, h, c, k) => { FR(X, 880 - h, w, h, c); P([[X, 880], [X, 880 - h], [X + w, 880 - h], [X + w, 880]], { w: 8 }); for (let r = 0; r < Math.floor((h - 330) / 130); r++) for (let i = 0; i < Math.floor(w / 130); i++) { const on = (i + r + k) % 3; R(X + 26 + i * 130, 880 - h + 34 + r * 130, 84, 84, on ? '#f5d58a' : '#2b2f55', 6); P([[X + 68 + i * 130, 880 - h + 34 + r * 130], [X + 68 + i * 130, 880 - h + 118 + r * 130]], { w: 4 }); R(X + 92 + i * 130, 880 - h + 96 + r * 130, 34, 26, '#8d93a8', 4); } const q = g.createLinearGradient(0, 600, 0, 880); q.addColorStop(0, '#ffdf9a'); q.addColorStop(1, '#e8a45a'); g.fillStyle = q; g.fillRect(X + 12, 640, w - 24, 240); R(X + 12, 640, w - 24, 240, null, 7); for (let i = 0; i < 5; i++) R(X + 30 + i * (w - 70) / 5, 780, (w - 90) / 5, 100, ['#a8552f', '#8f4a2c'][i % 2], 5); for (let i = 0; i < 4; i++) { P([[X + 40 + i * (w - 80) / 4, 640], [X + 40 + i * (w - 80) / 4, 676]], { w: 4 }); E(X + 40 + i * (w - 80) / 4, 694, 17, 20, RED, 5); } P([[X - 10, 640], [X + 20, 572], [X + w - 20, 572], [X + w + 10, 640]], { close: 1, fill: k % 2 ? '#d8432b' : '#2f8f6b', w: 7 }); for (let i = 1; i < 8; i += 2) { g.fillStyle = 'rgba(255,255,255,.75)'; const a = (w - 40) / 8; g.beginPath(); g.moveTo(X + 20 + i * a, 575); g.lineTo(X + 20 + (i + 1) * a, 575); g.lineTo(X + (i + 1) * (w + 0) / 8, 637); g.lineTo(X + i * w / 8, 637); g.fill(); } };
    nha(-40, 420, 780, '#5d4a78', 1); nha(400, 400, 640, '#6d5482', 2); nha(1500, 420, 690, '#5b5488', 3); nha(1940, 520, 820, '#6a4c74', 4);
    const bh = (X, Y, i) => { const [s, c, d] = bien[i]; const w = 240; R(X, Y, w, 82, c, 8); TX(s, X + w / 2, Y + 42, 42, { w: 800, col: d }); const q = g.createRadialGradient(X + 120, Y + 42, 20, X + 120, Y + 42, 290); q.addColorStop(0, 'rgba(255,210,140,.28)'); q.addColorStop(1, 'rgba(255,210,140,0)'); g.fillStyle = q; g.fillRect(X - 180, Y - 220, 600, 560); };
    bh(100, 320, 0); bh(520, 340, 1); bh(1540, 320, 3); bh(1980, 260, 4); bh(470, 470, 2); bh(1980, 470, 2);
    FR(0, 880, WW, 480, grad(0, 880, 0, 1351, '#6a5a86', '#3c3560')); P([[0, 880], [WW, 880]], { w: 8 }); for (let i = 0; i < 18; i++) { g.globalAlpha = .16; E((i * 293) % WW, 960 + (i * 71) % 330, 120 + i % 4 * 40, 12 + i % 3 * 5, ['#ffd58a', '#ff9a7a', '#8fe0c0'][i % 3], 0); } g.globalAlpha = 1; for (let i = 0; i < 7; i++) FR(120 + i * 350, 1110, 170, 14, 'rgba(255,255,255,.35)');
    // xe máy đậu
    for (const X of [150, 2090]) { bongDo(X + 120, 1048, 190, 26); E(X + 30, 1010, 38, 38, '#2b2b33', 9); E(X + 210, 1010, 38, 38, '#2b2b33', 9); P([[X + 20, 990], [X + 60, 930], [X + 170, 930], [X + 200, 880], [X + 226, 990]], { close: 1, fill: X > 900 ? '#57b0a0' : '#e8e4d8', w: 8 }); P([[X + 196, 880], [X + 180, 850], [X + 214, 846]], { w: 9 }); R(X + 66, 912, 96, 20, '#2b2b33', 6); }
  },
  pho_viet() { FR(0, 0, WW, WH, '#c9c0b2'); g.save(); g.translate(0, 880 - QN); NQ.pho_viet('ngay'); g.restore(); },
  cho() { FR(0, 0, WW, WH, '#c9c0b2'); g.save(); g.translate(0, 880 - QN); NQ.cho('ngay'); g.restore(); },
  cong_truong() { FR(0, 0, WW, WH, '#c9c0b2'); g.save(); g.translate(0, 880 - QN); NQ.cong_truong('ngay'); g.restore(); },
  tra_da() { FR(0, 0, WW, WH, '#c9c0b2'); g.save(); g.translate(0, 880 - QN); NQ.tra_da('ngay'); g.restore(); },
  bep_quan() {
    FR(0, 0, WW, 880, grad(0, 0, 0, 880, '#dfe9ea', '#c4d4d6')); g.strokeStyle = 'rgba(90,130,140,.28)'; g.lineWidth = 4; for (let y = 60; y < 880; y += 82) { g.beginPath(); g.moveTo(0, y); g.lineTo(WW, y); g.stroke(); } for (let x = 0; x < WW; x += 110) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 880); g.stroke(); }
    // chụp hút, bếp
    P([[1560, 0], [1560, 190], [1440, 330], [2280, 330], [2160, 190], [2160, 0]], { close: 1, fill: '#b4bec1', w: 9 }); R(1440, 330, 840, 40, '#95a1a5', 8); R(1440, 700, 860, 300, '#9aa6aa', 9); R(1420, 670, 900, 40, '#c6ced0', 8); for (let i = 0; i < 4; i++) { E(1530 + i * 210, 850, 24, 24, '#4b5357', 6); } for (const X of [1560, 2000]) { E(X + 90, 662, 120, 22, '#2d2f33', 8); for (let i = 0; i < 5; i++) P([[X + 20 + i * 34, 690], [X + 32 + i * 34, 664], [X + 44 + i * 34, 690]], { close: 1, fill: '#f5902e', w: 0 }); P([[X - 20, 560], [X + 200, 560], [X + 184, 650], [X - 4, 650]], { close: 1, fill: X > 1800 ? '#d8d2c4' : '#4b5357', w: 8 }); } for (let i = 0; i < 5; i++) { g.globalAlpha = .22; E(1640 + i * 130, 480 - i % 3 * 46, 70, 46, '#fff', 0); g.globalAlpha = 1; }
    // kệ chén bát
    for (const Y of [270, 470]) { R(120, Y, 1120, 20, '#8d979b', 7); for (let i = 0; i < 7; i++) { const X = 160 + i * 156; if ((i + Y) % 3) for (let k = 0; k < 4; k++) E(X + 50, Y - 10 - k * 15, 54, 11, '#fff', 5); else R(X, Y - 110, 96, 104, ['#e2766b', '#57b0a0', '#f5b82e'][i % 3], 7); } } for (let i = 0; i < 6; i++) { P([[1290, 250 + i * 64], [1390, 250 + i * 64]], { w: 0 }); R(1288, 226 + i * 64, 104, 46, '#fffdf6', 5); FR(1300, 240 + i * 64, 70, 6, '#b9b0a4'); FR(1300, 254 + i * 64, 50, 6, '#b9b0a4'); }
    FR(0, 880, WW, 480, grad(0, 880, 0, 1351, '#8fa0a3', '#64757a')); P([[0, 880], [WW, 880]], { w: 8 }); g.strokeStyle = 'rgba(30,50,55,.25)'; g.lineWidth = 4; for (let i = -10; i < 24; i++) { g.beginPath(); g.moveTo(1210 + (i - 7) * 160, 880); g.lineTo(1210 + (i - 7) * 430, 1351); g.stroke(); } for (const y of [945, 1035, 1165, 1325]) { g.beginPath(); g.moveTo(0, y); g.lineTo(WW, y); g.stroke(); }
    bongDo(330, 1150, 420, 50); R(40, 760, 620, 40, '#d3dadd', 8); R(60, 800, 580, 340, '#aab6ba', 8); P([[350, 800], [350, 1140]], { w: 7 }); P([[300, 760], [300, 660], [370, 660], [370, 700]], { w: 14, col: '#6f7b80' }); for (let i = 0; i < 7; i++) E(540, 748 - i * 13, 66, 12, '#fff', 5);
  },
  khoang_may_bay() { NQ.khoang_may_bay(); },
  buong_lai() { NQ.buong_lai(); },
  vu_tru() { NQ.vu_tru(); },
  may_bay_cat_lop() { NQ.may_bay_cat_lop(); },
  tram_phat_song() { NQ.tram_phat_song(); },
  xom_nha_cua_so() { NQ.xom_nha_cua_so(); },
  nen_tia_sang() { NQ.nen_tia_sang(); },
};

/* ================= NẠP NỀN (CHỈ DÙNG ẢNH SẠCH 100% VIỆT NAM) ================= */
const CLEAN_JPGS = new Set(['nha_que', 'nha_que_tet', 'lang_que', 'phong_khach', 'phong_ngu', 'bep_nha', 'ruong_lua', 'pho_viet', 'cho', 'cong_truong', 'xom_tro', 'ben_xe', 'benh_vien', 'bo_ke_ngang', 'quan_nhau', 'kho_hang', 'truong_cap3', 'cong_vien', 'san_bay', 'cua_hang', 'bep_quan', 'pho_mua_bao', 'san_thuong', 'cau_vuot', 'san_truong', 'bien_dai', 'doi_che', 'nong_trai']);
const KHO = {};
async function load(ids, base) {
  const x = ids[0]; if (x && x.kb) { const tl = x; if (tl.kb.kieu === 'phim') return napP(tl, base); if (tl.kb.kieu !== 'tranh') { const jobs = []; tl.canh.forEach(c => { [c.nen, c.doi].filter(Boolean).forEach(id => { const N = NEN[id]; if (N && N.art && !KHO[khoaQ(id, c.gio)]) { jobs.push((async () => { try { const prefix = (base && base.startsWith('/kc/')) ? '/kt/nen/' : '../tong_tai/nen/'; const im = new Image(); im.src = prefix + N.art + '.jpg'; await im.decode(); const cv = document.createElement('canvas'); cv.width = WW; cv.height = WH; const cg = cv.getContext('2d'); cg.drawImage(im, 0, 0, WW, WH); KHO[khoaQ(id, c.gio)] = { c: cv }; } catch (e) { napQ(id, c.gio); } })()); } else napQ(id, c.gio); }); }); if (jobs.length) await Promise.all(jobs); return; } ids = tl.canh.map(c => c.nen); }
  await Promise.all([...new Set(ids)].map(async id => { if (KHO[id]) return; const N = NEN[id], c = document.createElement('canvas'); c.width = WW; c.height = WH; const cg = c.getContext('2d');
    const jpgName = N.file || id;
    if (N.art) {
      try {
        const prefix = (base && base.startsWith('/kc/')) ? '/kt/nen/' : '../tong_tai/nen/';
        const im = new Image(); im.src = prefix + N.art + '.jpg'; await im.decode(); cg.drawImage(im, 0, 0, WW, WH);
      } catch (e) {
        const og = g; g = cg; boil = 0; sd = 0; HALO = 0; (VE_NEN[id] || VE_NEN[N.gan] || VE_NEN.pho_viet)(); g = og;
      }
    } else if (N.ve || (!N.tu && !CLEAN_JPGS.has(jpgName))) { const og = g; g = cg; boil = 0; sd = 0; HALO = 0; (VE_NEN[id] || VE_NEN[N.gan] || VE_NEN.pho_viet)(); g = og; const q = cg.createRadialGradient(WW / 2, WH * .45, 300, WW / 2, WH * .5, 1500); q.addColorStop(0, 'rgba(255,240,210,.05)'); q.addColorStop(1, 'rgba(30,15,40,.34)'); cg.fillStyle = q; cg.fillRect(0, 0, WW, WH); }
    else { const im = new Image(); im.src = (base || 'nen/') + jpgName + '.jpg'; await im.decode(); cg.drawImage(im, 0, 0, WW, WH); }
    const b = document.createElement('canvas'); b.width = WW / 4 | 0; b.height = WH / 4 | 0; const bg = b.getContext('2d'); bg.imageSmoothingQuality = 'high'; bg.filter = 'blur(2.6px)'; bg.drawImage(c, 0, 0, b.width, b.height); KHO[id] = { c, b }; })); }

/* ================= MÁY QUAY + DỰNG KHUNG ================= */
let lop = null;
function quay(s, cs, t) { const N = NEN[cs.nen], a = cs.A.find(z => z.ten === s.dich) || cs.A[0], u = cl((t - s.t0) / Math.max(.8, s.t1 - s.t0)), st = tinh(a, t, 0), S = N.s * (DANG[a.dang].be || 1), dh = dauO(st.p, st.f), ngo = a.x + dh[0] * S * .6, hy = N.gy + dh[1] * S; let z, cx, cy;
  if (s.co == 'trung') { z = 1.42 + .09 * ez(u); cx = ngo + a.f * 55; cy = hy + .13 * PH / z; } else if (s.co == 'can') { z = 2.02 + .16 * ez(u); cx = ngo + a.f * 22; cy = hy + .035 * PH / z; }
  else { z = cs.nen === 'may_bay' ? 1 + .07 * u : 1.02 + .075 * ez(u); cx = cs.A.reduce((q, b) => q + b.x, 0) / cs.A.length + (s.lat ? 1 : -1) * (26 - 52 * u); cy = WH / 2 + (N.gy - WH / 2) * .25 * (z - 1) * 4; }
  const hw = W / 2 / z, hh = PH / 2 / z; return { z, cx: cl(cx, hw + 2, WW - hw - 2), cy: cl(cy, hh, WH - hh) }; }
const MAYBAY = (t, t0) => { const u = t - t0; g.save(); g.translate(1010 + u * 62, 700 - u * 16 + Math.sin(t * 1.3) * 8); g.rotate(-.1); g.scale(1.15, 1.15); P([[-30, -30], [-110, -150], [-60, -150], [70, -34]], { close: 1, fill: '#c9d0d4', w: 7 }); P([[-250, 0], [-330, -120], [-270, -120], [-180, -44], [180, -44], [262, 0], [200, 44], [-190, 44]], { close: 1, fill: '#f7f7f4', w: 8 }); P([[-330, -120], [-270, -120], [-212, -70], [-292, -62]], { close: 1, fill: RED, w: 6 }); P([[-20, 14], [-130, 160], [-64, 160], [90, 16]], { close: 1, fill: '#dfe4e6', w: 7 }); for (let i = 0; i < 9; i++) E(-130 + i * 34, -10, 8, 10, '#3d5a73', 3); P([[192, -26], [230, -18], [242, -4], [196, -4]], { close: 1, fill: '#3d5a73', w: 4 }); g.restore(); };
function nenVa(cs, cam, mo) { const K = KHO[cs.nen], hw = W / 2 / cam.z, hh = PH / 2 / cam.z; if (!K) { FR(0, 0, W, PH, '#cbb'); return; } if (mo) { g.imageSmoothingQuality = 'high'; g.drawImage(K.b, (cam.cx - hw) / WW * K.b.width, (cam.cy - hh) / WH * K.b.height, 2 * hw / WW * K.b.width, 2 * hh / WH * K.b.height, 0, 0, W, PH); } else g.drawImage(K.c, cam.cx - hw, cam.cy - hh, 2 * hw, 2 * hh, 0, 0, W, PH); }
function troi(cs, t) { const toi = cs.gio == 'dem' && ['que', 'pho'].includes(NEN[cs.nen].amb) && !['bo_song', 'pho_dai', 'quan_an'].includes(cs.nen) || cs.gio == 'dem' && ['van_phong', 'lop_hoc', 'san_bay'].includes(cs.nen);
  if (toi) { g.globalCompositeOperation = 'multiply'; FR(0, 0, W, PH, grad(0, 0, 0, PH, '#33427e', '#6a6fa6')); g.globalCompositeOperation = 'screen'; const q = g.createRadialGradient(W * .5, PH * .62, 40, W * .5, PH * .62, 620); q.addColorStop(0, 'rgba(255,180,90,.34)'); q.addColorStop(1, 'rgba(255,180,90,0)'); g.fillStyle = q; g.fillRect(0, 0, W, PH); g.globalCompositeOperation = 'source-over'; }
  else if (cs.gio == 'chieu' && cs.nen !== 'lang_que') { g.globalCompositeOperation = 'multiply'; FR(0, 0, W, PH, grad(0, 0, 0, PH, '#ffc98a', '#f2b8a0')); g.globalCompositeOperation = 'source-over'; }
  if (cs.mua) { g.globalCompositeOperation = 'multiply'; FR(0, 0, W, PH, '#a9b4cc'); g.globalCompositeOperation = 'source-over'; g.strokeStyle = 'rgba(220,235,255,.55)'; g.lineWidth = 3.5; g.beginPath(); for (let i = 0; i < 110; i++) { const sp = 1500 + i % 5 * 260, y = (i * 197 + t * sp) % (PH + 120) - 60, x = (i * 331) % (W + 200) - y * .12; g.moveTo(x, y); g.lineTo(x - 7, y + 56); } g.stroke(); } }
const vien = () => { const q = g.createRadialGradient(W / 2, PH * .46, PH * .34, W / 2, PH * .5, PH * .82); q.addColorStop(0, 'rgba(20,8,24,0)'); q.addColorStop(1, 'rgba(20,8,24,.40)'); g.fillStyle = q; g.fillRect(0, 0, W, PH); };
function bongNoi(b, cs, cam, t, env) { const k = back((t - b.t0) / .26) * (1 - ez((t - b.t1 + .14) / .14)); if (k <= 0) return; const a = cs.A.find(z => z.ten === b.ai); if (!a) return; const bs = boThe(b.s); if (!bs) return; const N = NEN[cs.nen], S = N.s * (DANG[a.dang].be || 1), st = tinh(a, t, 0), dh = dauO(st.p, st.f), X = (a.x + dh[0] * S - cam.cx) * cam.z + W / 2, Yd = (N.gy + (dh[1] - 100) * S - cam.cy) * cam.z + PH / 2;
  const size = bs.length > 70 ? 43 : 48, dong = goi(bs, size, 660); let w = 0; g.font = `700 ${size}px ${FT}`; dong.forEach(l => w = Math.max(w, g.measureText(l).width)); w += 76; const h = dong.length * size * 1.28 + 46; let y = cl(Yd - h - 44, 26, PH - 400), x = cl(X - w * (a.f > 0 ? .4 : .6), 26, W - 26 - w), ty = cl(Yd, y + h + 18, y + h + 60), tx = cl(X, x + 56, x + w - 56);
  g.save(); g.translate(tx, ty); g.scale(k, k); g.translate(-tx, -ty); const hinh = () => { g.beginPath(); g.roundRect(x, y, w, h, 34); }; g.fillStyle = 'rgba(20,10,20,.25)'; g.save(); g.translate(7, 10); hinh(); g.fill(); g.restore(); hinh(); g.fillStyle = '#fffdf8'; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.moveTo(tx - 24, y + h - 5); g.lineTo(tx + (X > tx ? 10 : X < tx ? -10 : 0), ty); g.lineTo(tx + 24, y + h - 5); g.fillStyle = '#fffdf8'; g.fill(); g.beginPath(); g.moveTo(tx - 24, y + h); g.lineTo(tx + (X > tx ? 10 : X < tx ? -10 : 0), ty); g.lineTo(tx + 24, y + h); g.lineJoin = 'round'; g.stroke(); dong.forEach((l, i) => TX(l, x + w / 2, y + 25 + size * .64 + i * size * 1.28, size)); g.restore(); }
const GC0 = 'Nhân vật và câu chuyện được hư cấu'; let CH = 'AI Video Studio', GC = GC0;
function draw(ctx, tl, t, env, ngang) { // env(t) 0..1: độ to của giọng
  if (tl.kb.kieu === 'phim') return drawP(ctx, tl, t, env, ngang); if (tl.kb.kieu !== 'tranh') return drawQ(ctx, tl, t, env, ngang); datKhung(0); FT = FTT;
  g = ctx; T = t; boil = Math.floor(t * 6); sd = 0; HALO = 0; const bien = env || (x => { const n = tl.noi.find(q => x >= q.t && x < q.t + q.d); return n ? Math.abs(Math.sin(x * 13) + .4 * Math.sin(x * 23)) * .6 : 0; });
  if (!lop) { lop = document.createElement('canvas'); lop.width = W; lop.height = PH; } const LG = lop.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); FR(0, 0, W, H, PAPER);
  let sz = 72, dt = [];
  for (; sz >= 38; sz -= 4) { dt = goi(tl.kb.ten, sz, 960, 800); if (dt.length <= 2) break; }
  if (dt.length > 2) { sz = 36; dt = goi(tl.kb.ten, sz, 980, 800); }
  dt.forEach((l, i) => TX(l, W / 2, dt.length > 1 ? 94 + i * (sz * 1.16) : 140, sz, { w: 800, col: i == dt.length - 1 && dt.length > 1 ? RED : INK }));
  let i = tl.shots.length - 1; while (i > 0 && tl.shots[i].t0 > t) i--; const S = tl.shots[i], cs = tl.canh[S.ci], cam = quay(S, cs, t), N = NEN[cs.nen];
  g.save(); g.beginPath(); g.rect(0, PY, W, PH); g.clip(); g.translate(0, PY);
  if (S.co == 'chu') { FR(0, 0, W, PH, '#1d1a24'); const k = ez((t - S.t0) / .4); g.globalAlpha = k; const l = goi(S.chu, 92, 880, 800); l.forEach((s, q) => TX(s, W / 2, PH / 2 + (q - (l.length - 1) / 2) * 118, 92, { w: 800, col: '#f7efdc' })); if (S.phan) TX('PHẦN ' + S.phan, W / 2, PH / 2 - (l.length - 1) * 59 - 150, 46, { w: 800, col: YEL }); P([[W / 2 - 90 * k, PH / 2 + l.length * 62 + 40], [W / 2 + 90 * k, PH / 2 + l.length * 62 + 40]], { w: 9, col: YEL }); g.globalAlpha = 1; }
  else if (S.co == 'ket') { g.translate(0, (PH - QH) / 2); FR(0, -200, W, PH, YEL); ketQ(S, t, tl); g.translate(0, -(PH - QH) / 2); }
  else if (S.co == 'vat' || S.co == 'khung') { const c2 = { z: 1.5, cx: cl(N.fx, 400, WW - 400), cy: WH * .55 }; nenVa(cs, c2, 1); FR(0, 0, W, PH, S.co == 'khung' ? 'rgba(25,15,30,.45)' : 'rgba(25,15,30,.30)'); troi(cs, t);
    if (S.co == 'vat') { const q = g.createRadialGradient(W / 2, PH * .46, 60, W / 2, PH * .46, 640); q.addColorStop(0, 'rgba(255,232,170,.62)'); q.addColorStop(1, 'rgba(255,232,170,0)'); g.fillStyle = q; g.fillRect(0, 0, W, PH); const u = cl((t - S.t0) / (S.t1 - S.t0)), k = back((t - S.t0) / .3) * (1.16 + .12 * u); g.save(); g.translate(W / 2, PH * .46 + Math.sin(t * 1.5) * 6); g.scale(k, k); g.rotate(-.02 + u * .03); g.save(); g.shadowColor = 'rgba(20,10,20,.5)'; g.shadowBlur = 0; HALO = 0; (VE_VAT[S.vat] || VE_VAT.tien)(); g.restore(); g.restore(); } else { g.translate(0, (PH - QH) / 2); veKhung(S.khung, t); g.translate(0, -(PH - QH) / 2); } vien(); }
  else { nenVa(cs, cam, S.co == 'can'); troi(cs, t);
    if (cs.nen === 'may_bay') { g.save(); g.translate(W / 2, PH / 2); g.scale(cam.z, cam.z); g.translate(-cam.cx, -cam.cy); MAYBAY(t, cs.t0); g.restore(); }
    else { const og = g; g.save(); g.translate(W / 2, PH / 2); g.scale(cam.z, cam.z); g.translate(-cam.cx, -cam.cy); const nn = tl.noi.find(q => t >= q.t && t < q.t + q.d), DS = cs.A.map((a, q) => { const no = nn && (nn.ai === a.ten) ? cl(bien(t)) : 0; return { a, q, no, st: tinh(a, t, no) }; }).filter(z => !z.st.an);
      DS.forEach(z => { if (z.st.p.dx && cs.A.length > 1) z.st.x += (cs.A.reduce((q, b) => q + b.x, 0) / cs.A.length - z.a.x) * .5 * z.st.p.dx; });
      chongDeKC(DS, z => N.s * (DANG[z.a.dang].be || 1), 160, WW - 160);
      DS.forEach(z => { const S2 = N.s * (DANG[z.a.dang].be || 1); bongDo(z.st.x, N.gy + 4, 120 * S2, 17 * S2); }); g.restore();
      g = LG; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, PH); for (const h of [1, 0]) { HALO = h; DS.forEach(z => { const S2 = N.s * (DANG[z.a.dang].be || 1); g.setTransform(cam.z, 0, 0, cam.z, W / 2 - cam.cx * cam.z, PH / 2 - cam.cy * cam.z); g.save(); g.translate(z.st.x, N.gy + z.st.p.dy * S2); g.scale(S2, S2); sd = z.q * 500; doSau(z.st.p, z.st.f); nguoi({ dang: z.a.dang, f: z.st.f, p: z.st.p, cam: z.st.cam, noi: z.no, ph: z.q * .7 + .2, balo: z.a.dang === 'nam' && ['san_bay', 'pho_dai', 'lop_hoc', 'cua_hang'].includes(cs.nen) && !z.st.p.keo }); g.restore(); doSan(z.st.p, z.st.x, N.gy, S2, z.st.f); }); } HALO = 0;
      g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop'; let tint = N.tint; if (cs.gio == 'dem' && ['que'].includes(N.amb)) tint = 'rgba(40,55,130,.22)'; if (tint) FR(0, 0, W, PH, tint); g.globalCompositeOperation = 'source-over'; g = og; g.drawImage(lop, 0, 0); }
    vien(); tl.bong.filter(b => b.ci === S.ci && t >= b.t0 && t < b.t1).forEach(b => bongNoi(b, cs, cam, t)); }
  const ph = tl.phu.find(p => t >= p.t0 && t < p.t1); if (ph) phuDe(ph, t, W / 2, PH - 118, 54, 900, { trang: 1, cao: 74 });
  // chuyển cảnh
  for (const c of tl.canh.slice(1)) { if (c.cat) continue; const u = (t - c.t0 + .24) / .48; if (u > 0 && u < 1) { const x = -1650 + u * 3300; g.fillStyle = '#1d1a24'; g.beginPath(); g.moveTo(x - 120, 0); g.lineTo(x + 1420, 0); g.lineTo(x + 1240, PH); g.lineTo(x - 300, PH); g.fill(); g.fillStyle = YEL; g.beginPath(); g.moveTo(x + 1420, 0); g.lineTo(x + 1470, 0); g.lineTo(x + 1290, PH); g.lineTo(x + 1240, PH); g.fill(); } }
  g.restore(); sd = 9000; P([[-10, PY], [1090, PY]], { w: 9 }); P([[-10, PY + PH], [1090, PY + PH]], { w: 9 });
  if (CH) TX(CH, W / 2, PY + PH + 62, 42, { w: 800 }); if (GC) TX(GC === GC0 && tl.kb.that ? 'Dựa trên chuyện thật, tên nhân vật đã thay đổi' : GC, W / 2, PY + PH + 112, 28, { w: 500, col: '#857c73' });
  if (t > tl.T - .5) { g.globalAlpha = ez((t - tl.T + .5) / .5); FR(0, PY, W, PH, '#1d1a24'); g.globalAlpha = 1; }
}

/* ================= NÉT QUE (kiểu chính của kênh) ================= */
// Nền phẳng, người que mảnh, lời kể nằm dưới khung. Khung giải thích và mảng miếng là trung tâm.
let QY = 300, QH = 1140, QW = 1080, QF = 1920, QM = 540, NG = 0; // khung hình; bản ngang đổi các số này
let CHE = 'duhoc', SKC = 0, SK = 0, CP = 0; // SKC: chế độ Sân khấu ẩn dụ (nền tối, nhãn trên đầu) // chế độ: duhoc (TikTok chuyện du học) hoặc yt (YouTube chuyện đời, hai con chó)
let LOOK = 'studio_paint', TRANS = 'auto', SUB_STYLE = 'cinema_pill', STUDIO_FX = true;
let _KC_GRAIN = null;
function kcGrain() {
  if (_KC_GRAIN) return _KC_GRAIN;
  const c = document.createElement('canvas'); c.width = 256; c.height = 256; const cg = c.getContext('2d');
  const id = cg.createImageData(256, 256), d = id.data;
  let sd = 2027; const rnd = () => { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
  for (let i = 0; i < d.length; i += 4) {
    const v = Math.max(0, Math.min(255, Math.round(238 + (rnd() - 0.5) * 32)));
    d[i] = v; d[i + 1] = Math.max(0, v - 2); d[i + 2] = Math.max(0, v - 5); d[i + 3] = 255;
  }
  cg.putImageData(id, 0, 0);
  for (let i = 0; i < 14; i++) {
    const bx = rnd() * 256, by = rnd() * 256, br = 24 + rnd() * 44;
    const gr = cg.createRadialGradient(bx, by, 2, bx, by, br);
    gr.addColorStop(0, i % 2 ? 'rgba(216,202,180,0.16)' : 'rgba(255,250,240,0.18)');
    gr.addColorStop(1, 'rgba(240,234,220,0)'); cg.fillStyle = gr; cg.fillRect(0, 0, 256, 256);
  }
  return _KC_GRAIN = c;
}
function veGradeKC(w, h, t) {
  if (LOOK === 'clean_broadcast') return;
  if (LOOK === 'studio_paint') {
    g.save(); g.globalCompositeOperation = 'multiply'; g.globalAlpha = 0.08;
    const pat = g.createPattern(kcGrain(), 'repeat'); if (pat) { g.fillStyle = pat; g.fillRect(0, 0, w, h); }
    g.restore();
    g.save(); g.globalCompositeOperation = 'screen';
    const b = g.createRadialGradient(w * 0.5, h * 0.1, 30, w * 0.5, h * 0.16, h * 0.52);
    b.addColorStop(0, 'rgba(255,232,190,0.08)'); b.addColorStop(1, 'rgba(255,232,190,0)');
    g.fillStyle = b; g.fillRect(0, 0, w, h); g.restore();
  } else if (LOOK === 'warm_cinema') {
    g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = 'rgba(255,204,132,0.09)'; g.fillRect(0, 0, w, h); g.restore();
    g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(232,222,208,0.12)'; g.fillRect(0, 0, w, h); g.restore();
  } else if (LOOK === 'noir_thriller') {
    g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(202,218,240,0.22)'; g.fillRect(0, 0, w, h); g.restore();
    const vg = g.createRadialGradient(w / 2, h * 0.48, Math.min(w, h) * 0.25, w / 2, h * 0.5, Math.hypot(w, h) * 0.55);
    vg.addColorStop(0, 'rgba(10,12,24,0)'); vg.addColorStop(1, 'rgba(10,12,24,0.42)');
    g.fillStyle = vg; g.fillRect(0, 0, w, h);
  }
}
let _KC_PREV = null, _KC_CUR = null, _IN_KC_TRANS = 0;
function _ensureKCBuf(cv, w, h) {
  if (!cv) cv = document.createElement('canvas');
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  return cv;
}
function veTransKC(w, h, u, idx, prevCv, curCv, kindOverride) {
  if (u <= 0 || u >= 1) return;
  const kind = kindOverride || (TRANS === 'auto' ? ['whip_pan', 'shutter_wipe', 'paper_flip', 'cinema_fade'][Math.abs(idx || 0) % 4] : TRANS);
  const e = u * u * (3 - 2 * u);
  const eo = 1 - Math.pow(1 - u, 3);
  const mid = Math.sin(Math.PI * u);
  if (prevCv && curCv) {
    g.save();
    g.globalAlpha = 1;
    if (kind === 'whip_pan') {
      const off = w * eo;
      const smear = 48 * mid;
      FR(0, 0, w, h, '#090c14');
      for (let i = 4; i >= 0; i--) {
        const f = i / 4;
        g.globalAlpha = i === 0 ? 1 : (0.18 * (1 - f) * mid);
        g.drawImage(prevCv, -off - f * smear, 0, w, h);
        g.drawImage(curCv, w - off + f * smear, 0, w, h);
      }
      g.globalAlpha = 1;
      const gl = g.createLinearGradient(0, 0, w, 0);
      gl.addColorStop(0, 'rgba(255,255,255,0)');
      gl.addColorStop(0.5, `rgba(255,250,235,${(0.18 * mid).toFixed(3)})`);
      gl.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gl; g.fillRect(0, 0, w, h);
    } else if (kind === 'shutter_wipe') {
      g.drawImage(prevCv, 0, 0, w, h);
      const slant = 150, x = -slant + eo * (w + slant * 2);
      const sc = 1 + (1 - eo) * 0.022;
      g.save();
      g.beginPath(); g.moveTo(-20, -20); g.lineTo(x + slant, -20); g.lineTo(x - slant, h + 20); g.lineTo(-20, h + 20); g.closePath(); g.clip();
      g.drawImage(curCv, w * (1 - sc) / 2, h * (1 - sc) / 2, w * sc, h * sc);
      g.restore();
      const nx = x + slant, mx = x - slant, dx = mx - nx, dy = h + 40, ln = Math.hypot(dx, dy) || 1;
      const px = -dy / ln, py = dx / ln;
      const gleam = g.createLinearGradient(x - px * 56, h / 2 - py * 56, x + px * 56, h / 2 + py * 56);
      gleam.addColorStop(0, 'rgba(186,230,253,0)');
      gleam.addColorStop(0.5, `rgba(255,255,255,${(0.68 * mid).toFixed(3)})`);
      gleam.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gleam;
      g.beginPath(); g.moveTo(nx - px * 56, -20 - py * 56); g.lineTo(nx + px * 56, -20 + py * 56); g.lineTo(mx + px * 56, h + 20 + py * 56); g.lineTo(mx - px * 56, h + 20 - py * 56); g.closePath(); g.fill();
    } else if (kind === 'paper_flip') {
      const sc = 1 + (1 - eo) * 0.02;
      g.drawImage(curCv, w * (1 - sc) / 2, h * (1 - sc) / 2, w * sc, h * sc);
      const cutX = w * (1 - eo);
      if (cutX > 2) {
        const cast = g.createLinearGradient(cutX, 0, cutX + 82, 0);
        cast.addColorStop(0, 'rgba(12,10,20,0.42)'); cast.addColorStop(1, 'rgba(12,10,20,0)');
        g.fillStyle = cast; g.fillRect(cutX, 0, 82, h);
        g.save(); g.beginPath(); g.rect(0, 0, cutX, h); g.clip();
        g.drawImage(prevCv, 0, 0, w, h);
        const fold = g.createLinearGradient(cutX - 64, 0, cutX, 0);
        fold.addColorStop(0, 'rgba(255,250,235,0)'); fold.addColorStop(0.8, `rgba(15,12,24,${(0.20 * mid).toFixed(3)})`); fold.addColorStop(1, `rgba(255,252,240,${(0.55 * mid).toFixed(3)})`);
        g.fillStyle = fold; g.fillRect(cutX - 64, 0, 64, h);
        g.restore();
      }
    } else {
      const scOut = 1 + e * 0.022, scIn = 1.028 - e * 0.028;
      g.drawImage(prevCv, w * (1 - scOut) / 2, h * (1 - scOut) / 2, w * scOut, h * scOut);
      g.globalAlpha = e;
      g.drawImage(curCv, w * (1 - scIn) / 2, h * (1 - scIn) / 2, w * scIn, h * scIn);
      g.globalAlpha = 1;
      g.fillStyle = `rgba(12,14,22,${(0.16 * mid).toFixed(3)})`; g.fillRect(0, 0, w, h);
    }
    g.restore();
    return;
  }
  // Fallback overlay if offscreen buffers unavailable
  g.save();
  g.fillStyle = `rgba(18,14,24,${(0.28 * mid).toFixed(3)})`; g.fillRect(0, 0, w, h);
  g.restore();
}
function veLocPillKC(label, u, x, y, wMax) {
  if (!label || u < 0 || u >= 2.4) return;
  const pIn = ez(cl(u / 0.28));
  const pOut = u > 1.98 ? cl((2.4 - u) / 0.42) : 1;
  const al = cl(pIn * pOut);
  if (al < 0.02) return;
  g.save();
  g.globalAlpha = al;
  const fs = NG ? 22 : 24;
  g.font = `800 ${fs}px ${FTT}`;
  let s = String(label);
  while (g.measureText(s).width + 46 > wMax && s.length > 8) s = s.slice(0, -2) + '…';
  const pw = Math.min(wMax, g.measureText(s).width + 48);
  const ph = fs * 1.9;
  const lx = x - (1 - pIn) * 32;
  g.fillStyle = 'rgba(12,16,28,0.80)'; g.beginPath(); g.roundRect(lx, y, pw, ph, 12); g.fill();
  g.lineWidth = 1.5; g.strokeStyle = 'rgba(255,255,255,0.18)'; g.stroke();
  g.fillStyle = '#38bdf8'; g.beginPath(); g.roundRect(lx + 10, y + 9, 5, ph - 18, 3); g.fill();
  g.fillStyle = '#f8fafc'; g.textAlign = 'left'; g.textBaseline = 'middle';
  g.fillText(s, lx + 26, y + ph / 2 + 1);
  g.restore();
}
function veProgressKC(w, h, t, Ttot) {
  if (!Ttot || Ttot <= 0) return;
  const prog = cl(t / Ttot);
  g.save();
  g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(0, h - 4, w, 4);
  const pg = g.createLinearGradient(0, 0, w, 0);
  pg.addColorStop(0, '#38bdf8'); pg.addColorStop(0.55, '#facc15'); pg.addColorStop(1, '#f97316');
  g.fillStyle = pg; g.fillRect(0, h - 4, w * prog, 4);
  g.restore();
}
function veReactFX(vtri, cs, t) {
  if (!STUDIO_FX || !cs || !cs.A) return;
  cs.A.forEach(a => {
    const v = vtri[a.ten]; if (!v) return;
    const ev = (a.ev || []).filter(z => t >= z.t && t < z.t + 1.25).pop();
    if (!ev) return;
    const u = (t - ev.t) / 1.25;
    if (['ngac', 'gian'].includes(ev.cam)) {
      if (u < 0.42) {
        const bt = u / 0.42, cx = v[0], cy = v[1] - 20;
        g.save(); g.globalAlpha = Math.max(0, 1 - bt);
        for (let i = 0; i < 8; i++) {
          const ang = i * Math.PI / 4 - 0.15, r0 = 36 + bt * 58, r1 = r0 + (26 - 10 * bt);
          g.strokeStyle = i % 3 === 0 ? '#ef4444' : '#facc15'; g.lineWidth = i % 2 === 0 ? 6 : 4; g.lineCap = 'round';
          g.beginPath(); g.moveTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0); g.lineTo(cx + Math.cos(ang) * r1, cy + Math.sin(ang) * r1); g.stroke();
        }
        g.restore();
      }
      if (ev.cam === 'ngac') {
        const pop = back(cl(u / 0.22)) * (u > 0.78 ? cl((1 - u) / 0.22) : 1);
        if (pop > 0.05) {
          const qx = v[0] + (v[2] > 0 ? 68 : -68), qy = v[1] - 66 - Math.sin(u * Math.PI * 3) * 10;
          g.save(); g.translate(qx, qy); g.rotate((v[2] > 0 ? 0.12 : -0.12) + Math.sin(t * 10) * 0.06); g.scale(pop, pop);
          TX('???', 0, 0, 44, { w: 900, col: '#facc15', vien: 10, vm: INK });
          g.restore();
        }
      }
    } else if (['lo', 'met'].includes(ev.cam)) {
      const sx = v[0] + (v[2] > 0 ? -56 : 56), sy = v[1] - 18 + u * 44;
      const al = Math.sin(u * Math.PI) * 0.9;
      if (al > 0.05) {
        g.save(); g.globalAlpha = al; g.fillStyle = '#7dd3fc'; g.strokeStyle = INK; g.lineWidth = 3;
        g.beginPath(); g.moveTo(sx, sy - 14); g.quadraticCurveTo(sx - 10, sy + 4, sx, sy + 12); g.quadraticCurveTo(sx + 10, sy + 4, sx, sy - 14); g.fill(); g.stroke();
        g.restore();
      }
      if (ev.cam === 'met') {
        for (let zi = 0; zi < 2; zi++) {
          const zu = (u * 1.4 + zi * 0.45) % 1;
          const zal = Math.sin(zu * Math.PI);
          if (zal > 0.08) {
            g.save(); g.globalAlpha = zal;
            g.translate(v[0] + (v[2] > 0 ? 44 : -44) + zu * 28, v[1] - 48 - zu * 52);
            g.rotate(-0.18 + zi * 0.15);
            TX(zi === 0 ? 'Z' : 'z', 0, 0, zi === 0 ? 34 : 26, { w: 900, col: '#93c5fd', vien: 7, vm: INK });
            g.restore();
          }
        }
      }
      if (ev.cam === 'lo') {
        const sparkAl = cl(Math.sin(u * Math.PI * 2));
        if (sparkAl > 0.1) {
          g.save(); g.globalAlpha = sparkAl * 0.9;
          const lx = v[0] + (v[2] > 0 ? 64 : -64), ly = v[1] - 48;
          P([[lx, ly - 20], [lx - 10, ly - 2], [lx + 4, ly], [lx - 6, ly + 18]], { w: 5, col: '#facc15' });
          g.restore();
        }
      }
    }
  });
}
let NHAN = 'huy'; // nhãn kênh ở bản dọc: huy (huy hiệu nhỏ + màn kết thương hiệu, mặc định), cuoi (chỉ màn kết), cu (dòng tên kênh cũ), tren, goc
const ZQ = 1.12; // bản dọc: quay gần hơn để người que to hơn trên điện thoại
const datKhung = n => { NG = n ? 1 : 0; [QY, QH, QW, QF] = NG ? [92, 820, 1920, 1080] : [300, 1140, 1080, 1920]; QM = QW / 2; };
const QX = 1210, QG = 1180, QS = 1.5, QN = 1090; // khung hình, giữa sân khấu, chân người, cỡ người, vạch đất
const FTT = '"KC Chu", Montserrat, Arial, sans-serif', FTQ = '"KC Than", Inter, Arial, sans-serif';
const voiFont = (f, viec) => { const c = FT; FT = f; try { return viec(); } finally { FT = c; } };
const TT = (s, x, y, size, o) => voiFont(FTT, () => TX(s, x, y, size, { w: 800, ...o }));
/* vẽ phụ đề: từ đang đọc nằm trong ô vàng, từ đã đọc đậm, từ chưa đọc nhạt. mot = mỗi lúc chỉ hiện một dòng ngắn */
function phuDe(ph, t, x, y, size, rong, { mot, cao, trang } = {}) { const k = [x, size, rong].join(), L = (ph.xep = ph.xep || {})[k] || (ph.xep[k] = voiFont(FT, () => { g.font = `800 ${size}px ${FT}`; const ho = g.measureText(' ').width * 1.55, dai = a => a.reduce((z, u) => z + g.measureText(u.w).width + ho, -ho);
    const T = ph.tu, n = T.length, gia = [0], tu_ = [0]; for (let i = 1; i <= n; i++) { gia[i] = 1e9; for (let j = i - 1; j >= 0; j--) { const w = dai(T.slice(j, i)); if (w > rong && j < i - 1) break; const c = gia[j] + 1 + Math.pow(1 - Math.min(1, w / rong), 2) * 2 - (i < n && /[.,;:!?…]["”]?$/.test(T[i - 1].w) ? .7 : 0); if (c < gia[i]) { gia[i] = c; tu_[i] = j; } } }
    const ra = []; for (let i = n; i > 0; i = tu_[i]) ra.unshift(T.slice(tu_[i], i)); return ra; })); // chia dòng cân nhau, ưu tiên ngắt ở dấu câu
  let j = 0; ph.tu.forEach((u, i) => { if (t >= u.a) j = i; }); const nay = ph.tu[j], dang = t < nay.b + .12, dong = mot ? [L.find(l => l.includes(nay)) || L[0]] : L, vao = ez((t - (mot ? dong[0][0].a : ph.t0)) / .1 + (mot && dong[0] !== L[0] ? .4 : 0)); g.globalAlpha = vao;
  const subKind = SUB_STYLE || 'cinema_pill';
  dong.forEach((l, q) => {
    g.font = `800 ${size}px ${FT}`; const ho = g.measureText(' ').width * 1.55, r = l.map(u => g.measureText(u.w).width), totalW = r.reduce((z, v) => z + v, 0) + ho * (l.length - 1), Y = y + (q - (trang ? dong.length - 1 : (dong.length - 1) / 2)) * (cao || size * 1.22);
    if (subKind === 'cinema_pill') {
      const bw = Math.min(rong + 80, totalW + 64), bh = size * 1.48;
      g.save();
      g.fillStyle = 'rgba(0,0,0,0.28)'; g.beginPath(); g.roundRect(x - bw / 2 + 3, Y - bh / 2 + 6, bw, bh, 22); g.fill();
      g.fillStyle = 'rgba(12,16,28,0.82)'; g.beginPath(); g.roundRect(x - bw / 2, Y - bh / 2, bw, bh, 22); g.fill();
      g.lineWidth = 2; g.strokeStyle = 'rgba(255,255,255,0.18)'; g.stroke();
      g.restore();
    }
    let X = x - totalW / 2;
    l.forEach((u, i) => {
      const xong = t >= u.b, cx = X + r[i] / 2;
      if (subKind === 'highlighter' && u === nay && dang) {
        const z = (u.k ? .92 : .90) + .12 * back((t - u.a) / .16), hw = r[i] / 2 + size * .22, hh = size * .62;
        g.save(); g.translate(cx, Y); g.rotate(-0.025); g.scale(z, z);
        g.fillStyle = u.k ? 'rgba(220,38,38,0.92)' : 'rgba(250,204,21,0.94)';
        g.beginPath(); g.moveTo(-hw + 6, -hh); g.lineTo(hw + 4, -hh + 2); g.lineTo(hw - 4, hh); g.lineTo(-hw - 6, hh - 2); g.closePath(); g.fill();
        TX(u.w, 0, 1, size, { w: 800, col: u.k ? '#fff' : '#0f172a' }); g.restore();
      } else if (subKind === 'cinema_pill') {
        if (u === nay && dang) {
          const z = 1.0 + .08 * back((t - u.a) / .16);
          g.save(); g.translate(cx, Y - 2); g.scale(z, z);
          TX(u.w, 0, 0, size, { w: 800, col: u.k ? '#fb7185' : '#ffd93b' }); g.restore();
        } else {
          TX(u.w, cx, Y, size, { w: 800, col: u.k ? (t >= u.a || xong ? '#fb7185' : '#fda4af') : (t >= u.a || xong ? '#ffffff' : 'rgba(241,245,249,0.72)') });
        }
      } else if (u === nay && dang) {
        const z = (u.k ? .9 : .86) + (u.k ? .18 : .14) * back((t - u.a) / .16), h = size * 1.2, w = r[i] + size * .28;
        g.save(); g.translate(cx, Y); g.scale(z, z); g.fillStyle = u.k ? RED : YEL;
        g.beginPath(); g.roundRect(-w / 2, -h / 2 - size * .02, w, h, size * .22); g.fill();
        g.lineWidth = size * .075; g.strokeStyle = INK; g.stroke();
        TX(u.w, 0, 0, size, { w: 800, col: u.k ? '#fff' : INK }); g.restore();
      } else {
        TX(u.w, cx, Y, size, trang ? { w: 800, col: u.k ? YEL : '#fff', vien: 15 } : { w: 800, col: u.k ? (t >= u.a || xong ? RED : '#b85c4e') : t >= u.a || xong ? INK : '#665e56' });
      }
      X += r[i] + ho;
    });
  }); g.globalAlpha = 1; }
const coVua = (s, size, mw, w = 800, f) => voiFont(f || FT, () => { for (; size > 24; size -= 2) { g.font = `${w} ${size}px ${FT}`; if (g.measureText(s).width <= mw) break; } return size; });

/* ---------- người que ---------- */
function nguoiQ(o) {
  if (VN) return VN(o);
  if (DANG[o.dang].cho) return choQ(o);
  const c = DANG[o.dang], f = o.f, p = o.p, t = T + (o.ph || 0), m = o.cam, LW = 13, br = s_(2.5, o.ph || 0) * 2.6, noi = o.noi || 0;
  const D = (q, a, l) => [q[0] + Math.sin(a * Math.PI / 180) * l * f, q[1] + Math.cos(a * Math.PI / 180) * l];
  const hip = [0, -150 + p.hip], r = p.lean * Math.PI / 180, neck = [Math.sin(r) * 132 * f, hip[1] - Math.cos(r) * 132 + br], sh = [neck[0] - Math.sin(r) * 18 * f, neck[1] + 20];
  const tay = a => { const e = D(sh, a[0], 68), h = D(e, a[1], 64); P([sh, e, h], { w: LW, jit: 1.4 }); return h; };
  const chan = a => { const k = D(hip, a[0], 78), q = D(k, a[1], 72); P([hip, k, q, [q[0] + 20 * f, q[1]]], { w: LW, jit: 1.4 }); };
  if (p.ghe) { const y = hip[1] + 10; R(-78, y, 170, 20, '#c98f55', 7); P([[-60, y + 20], [-60, 0]], { w: 11 }); P([[74, y + 20], [74, 0]], { w: 11 }); }
  const hB = tay(p.aB); if (p.doB) CAM_DO[p.doB](hB);
  if (p.keo) { const x = hB[0] - 22 * f; P([[hB[0], hB[1]], [x, -112]], { w: 7 }); R(x - 46, -112, 92, 100, BLUE, 7); P([[x - 20, -98], [x - 20, -26]], { w: 4 }); P([[x + 20, -98], [x + 20, -26]], { w: 4 }); E(x - 28, -5, 8, 8, INK, 0); E(x + 28, -5, 8, 8, INK, 0); }
  if (o.balo) P([[neck[0] - 14 * f, sh[1] - 2], [neck[0] - 62 * f, sh[1] + 10], [hip[0] - 64 * f, hip[1] - 14], [hip[0] - 12 * f, hip[1] - 10]], { close: 1, fill: RED, w: 7 });
  chan(p.l2); chan(p.l1); P([hip, neck], { w: LW, jit: 1.4 });
  if (o.dang !== 'nam') { const a = c.nu ? 25 : 26, b = c.nu ? 45 : 31, dd = c.nu ? 28 : 8, n = [Math.cos(r), Math.sin(r) * f]; P([[neck[0] - a * n[0], sh[1] - 4 - a * n[1]], [neck[0] + a * n[0], sh[1] - 4 + a * n[1]], [hip[0] + b, hip[1] + dd], [hip[0] - b, hip[1] + dd]], { close: 1, fill: c.ao, w: 7 });
    if (c.cham) for (const [x, y] of [[-12, 30], [12, 52], [-20, 80], [16, 100], [-4, 122]]) E(neck[0] + x, sh[1] + y, 7, 7, c.cham, 0); if (c.cavat) P([[neck[0], sh[1]], [neck[0] + 9, sh[1] + 48], [neck[0], sh[1] + 64], [neck[0] - 9, sh[1] + 48]], { close: 1, fill: c.cavat, w: 4 });
    if (c.dayVang && !HALO) { g.save(); g.lineWidth = 6; g.strokeStyle = '#e8b93a'; g.beginPath(); g.ellipse(neck[0], sh[1] + 4, 24, 20, 0, .15, Math.PI - .15); g.stroke(); g.restore(); }
    if (!HALO && c.ong_nghe) { P([[neck[0] - 18, sh[1] - 4], [neck[0] - 22, sh[1] + 42], [neck[0] + 18, sh[1] + 48], [neck[0] + 20, sh[1] - 4]], { w: 5.5, col: '#334155', jit: .5 }); E(neck[0] + 18 * f, sh[1] + 52, 10, 10, '#cbd5e1', 4); }
    if (!HALO && c.khan) { R(neck[0] - 24, sh[1] - 8, 48, 17, c.khan, 4.5); P([[neck[0] - 12 * f, sh[1] + 8], [neck[0] - 22 * f, sh[1] + 54], [neck[0] - 4 * f, sh[1] + 50], [neck[0] + 2 * f, sh[1] + 8]], { close: 1, fill: c.khan, w: 4.5 }); }
    if (!HALO && c.mic_cai) { R(neck[0] + 10 * f, sh[1] + 28, 9, 13, '#0f172a', 2.5); E(neck[0] + 14.5 * f, sh[1] + 26, 4.5, 4.5, '#cbd5e1', 2); }
    if (!HALO && c.ghim) { E(neck[0] - 14 * f, sh[1] + 30, 5.5, 5.5, c.ghim, 2.5); } }
  const tl = (p.tilt + (noi ? s_(10) * 2.2 * noi : s_(1.7, o.ph || 0) * 1.4)) * f, dx = neck[0] + 4 * f + Math.sin(r) * 60 * f, dy = neck[1] - 62, tm = c.tocMau || INK;
  g.save(); g.translate(dx, dy); g.rotate(tl * Math.PI / 180);
  if (c.toc == 'bui') E(-46 * f, -46, 26, 25, tm, 7); if (c.toc == 'dai') P([[-46 * f, -36], [-76 * f, 10], [-70 * f, 84], [-24 * f, 86], [0, 30]], { close: 1, fill: tm, w: 7 }); if (c.toc == 'haibim') for (const s of [-1, 1]) E(s * 67, 16, 15, 28, tm, 7, INK, s * -.3); if (c.toc == 'bob') P([[-62, -16], [-72, 38], [-52, 58], [52, 58], [72, 38], [62, -16]], { close: 1, fill: tm, w: 7 });
  E(0, 0, 64, 64, '#fff', 9);
  if (c.toc == 'dung') P([[-30, -57], [-34, -88], [-12, -66], [-4, -96], [12, -66], [30, -86], [30, -57]], { fill: INK, w: 6 });
  const mai = (a0, a1, cy, cx2) => { if (HALO) return; g.beginPath(); g.arc(0, 0, 64, Math.PI * a0, Math.PI * a1); g.quadraticCurveTo(cx2 || 0, cy, -62, -8); g.fillStyle = tm; g.fill(); };
  if (['bui', 'dai', 'haibim', 'bob'].includes(c.toc)) mai(1.04, 1.96, -38); if (c.toc == 'ngan') mai(1.08, 1.92, -54); if (c.toc == 're') { mai(1.05, 1.95, -62, 34 * f); P([[8 * f, -62], [24 * f, -84], [42 * f, -58]], { fill: tm, w: 6 }); }
  if (c.toc == 'troc') { mai(1.13, 1.87, -58); if (!HALO) { g.fillStyle = 'rgba(255,255,255,.22)'; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(-36 + i * 12, -54 + Math.abs(i - 3) * 2.5, 2, 0, 7); g.fill(); } } }
  if (c.toc == 'hoi') { E(-60 * f, -2, 11, 19, tm, 6); E(58 * f, -6, 7, 14, tm, 5); P([[-8, -64], [2, -80], [12, -64]], { w: 5 }); }
  const L = cl(p.look, -1.1, 1.1), ex = L * 16 * f, ey = p.ly + (['mu', 'non'].includes(c.toc) ? 8 : 0), bl = p.nham || ((t * .37 + (o.ph || 0)) % 1) > .965;
  if (!HALO) {
    for (const q of [-19, 19]) { if (bl || m == 'khoc' && !noi) P([[ex + q - 9, ey], [ex + q + 9, ey]], { w: 6, jit: .5 }); else if (m == 'cuoi' || m == 'am') P([[ex + q - 10, ey + 4], [ex + q, ey - 6], [ex + q + 10, ey + 4]], { w: 6, jit: .5 }); else E(ex + q, ey, m == 'ngac' ? 10 : m == 'lo' ? 8.5 : 7, m == 'ngac' ? 10 : m == 'met' ? 4 : 8, INK, 0); }
    const lm = { buon: [-18, -28], khoc: [-16, -28], lo: [-18, -28], met: [-17, -22], gian: [-27, -15], ngac: [-32, -32], nghiem: [-21, -20] }[m]; if (lm) { P([[ex - 32, ey + lm[0]], [ex - 12, ey + lm[1]]], { w: 6, jit: .6 }); P([[ex + 32, ey + lm[0]], [ex + 12, ey + lm[1]]], { w: 6, jit: .6 }); }
    if (c.kinhDen) { for (const q of [-19, 19]) R(ex + q - 17, ey - 11, 34, 23, '#151517', 6); P([[ex - 3, ey - 5], [ex + 3, ey - 5]], { w: 5 }); g.fillStyle = 'rgba(255,255,255,.4)'; g.fillRect(ex - 30, ey - 7, 7, 4); g.fillRect(ex + 8, ey - 7, 7, 4); }
    if (c.seo) P([[ex + 34 * f, ey + 14], [ex + 46 * f, ey + 32]], { w: 4, col: '#b4574e' });
    if (c.kinh) { E(ex - 19, ey, 17, 16, null, 4.5); E(ex + 19, ey, 17, 16, null, 4.5); }
    const my = ey + 31; if (noi > .06) E(ex, my, 10 + noi * 3, 2 + noi * 15, '#7c2018', 5);
    else { g.beginPath(); if (m == 'ngac') g.ellipse(ex, my + 3, 8, 11, 0, 0, 7); else if (m == 'lo') for (let i = 0; i <= 8; i++) { const X = ex - 18 + i * 4.5, Y = my + (i % 2 ? 4 : -4); i ? g.lineTo(X, Y) : g.moveTo(X, Y); } else if (['buon', 'khoc', 'gian'].includes(m)) g.arc(ex, my + 12, 14, Math.PI + .3, -.3); else if (['nghiem', 'met'].includes(m)) { g.moveTo(ex - 12, my); g.lineTo(ex + 12, my); } else g.arc(ex, my - 9, 15, .25, Math.PI - .25); g.lineWidth = 6; g.strokeStyle = INK; g.lineCap = g.lineJoin = 'round'; g.stroke(); }
    if (c.ria) P([[ex - 15, my - 11], [ex, my - 15], [ex + 15, my - 11]], { w: 7, col: tm == '#d9d4cf' ? '#a39b94' : tm });
    if (m == 'khoc') for (const q of [-19, 19]) { const z = (t * .7 + (q > 0 ? .4 : 0)) % 1; g.globalAlpha = 1 - z * z; E(ex + q, ey + 12 + z * 44, 7, 10, '#58a9e0', 3.5); g.globalAlpha = 1; }
    if (m == 'lo' || m == 'met' || m == 'ngac') { const z = (t * 1) % 1, X = -50 * f, Y = -26 + z * 50; g.globalAlpha = 1 - z * z; g.beginPath(); g.moveTo(X, Y - 20); g.quadraticCurveTo(X + 15, Y + 6, X, Y + 9); g.quadraticCurveTo(X - 15, Y + 6, X, Y - 20); g.fillStyle = '#58a9e0'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); g.globalAlpha = 1; }
    if (m == 'gian') { g.save(); g.translate(46 * f, -44); for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); P([[4, 5], [6, 15], [16, 15]], { w: 5, col: RED, jit: .6 }); } g.restore(); }
  }
  if (c.toc == 'non') P([[-104, -22], [0, -112], [104, -22]], { close: 1, fill: '#ecd9a0', w: 8 });
  if (c.toc == 'mu') { if (!HALO) { g.beginPath(); g.arc(0, -6, 67, Math.PI, 0); g.closePath(); g.fillStyle = c.muMau; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); } P([[30 * f, -8], [100 * f, -4]], { w: 13 }); }
  if (!HALO && c.bang_dau) { R(-62, -40, 124, 17, c.bang_dau, 5); P([[-54, -31.5], [54, -31.5]], { w: 4.5, col: '#dc2626', jit: .4 }); }
  if (!HALO && c.no_dau) { g.beginPath(); g.arc(0, -10, 68, Math.PI * 1.12, Math.PI * 1.88); g.lineWidth = 7; g.strokeStyle = c.no_dau; g.stroke(); const bx = -22 * f, by = -68; P([[bx, by], [bx - 22, by - 16], [bx - 20, by + 12]], { close: 1, fill: c.no_dau, w: 4.5 }); P([[bx, by], [bx + 22, by - 14], [bx + 20, by + 12]], { close: 1, fill: c.no_dau, w: 4.5 }); E(bx, by, 7, 7, '#fef08a', 3); }
  if (!HALO && c.mu_phi_cong) { P([[-68, -22], [-58, -82], [58, -82], [68, -22]], { close: 1, fill: c.mu_phi_cong, w: 6 }); R(-72, -26, 144, 12, '#020617', 4); P([[22 * f, -16], [92 * f, -12]], { w: 12, col: '#020617' }); E(0, -54, 13, 10, '#facc15', 3); }
  if (!HALO && c.mu_tiep_vien) { P([[-44, -40], [-34, -80], [34, -80], [44, -40]], { close: 1, fill: c.mu_tiep_vien, w: 5.5 }); R(-46, -48, 92, 9, '#fbbf24', 3); }
  if (!HALO && c.tainghe) { g.beginPath(); g.arc(0, -4, 73, Math.PI * 1.05, Math.PI * 1.95); g.lineWidth = 11; g.strokeStyle = '#1e293b'; g.stroke(); for (const s of [-1, 1]) { E(s * 68, 4, 14, 25, '#0f172a', 5); E(s * 70, 4, 6.5, 15, c.tainghe, 2); } }
  g.restore();
  const hF = tay(p.aF); if (p.do) CAM_DO[p.do](p.do == 'thung' && f < 0 ? [hF[0] - 70, hF[1]] : p.do == 'dien_thoai' ? hF : [hF[0] - (f < 0 ? 20 : 0), hF[1]]);
}

function choQ(o) { // chó: "ngồi" trong kịch bản thì nằm bẹp; vui vẫy đuôi, buồn cụp đuôi cụp tai
  const c = DANG[o.dang], f = o.f, p = o.p, t = T + (o.ph || 0), m = o.cam, noi = o.noi || 0, nam = !!p.ghe, L = c.long, X = x => x * f;
  const vui = ['cuoi', 'am', 'ngac'].includes(m), buon = ['buon', 'khoc', 'lo', 'met'].includes(m);
  const by = nam ? -48 : -122, rx = nam ? 120 : 106, ry = nam ? 42 : 50;
  const w = Math.sin(t * (vui ? 15 : 5)) * (vui ? 26 : buon ? 4 : 12), goc = [X(-rx + 16), by - 12];
  const duoi = buon ? [goc, [X(-rx - 30), by + 8], [X(-rx - 48), by + 34 + w * .3]] : [goc, [X(-rx - 44 + w * .7), by - 40], [X(-rx - 40 + w * .4), by - 80 + Math.abs(w) * .2]];
  P(duoi, { w: 30, jit: .8 }); P(duoi, { w: 16, col: L, jit: .4 });
  const chanQ = (x, y0, mau) => { const q = [[X(x), y0], [X(x + 4), -8]]; P(q, { w: 34, jit: .6 }); P(q, { w: 20, col: mau, jit: .3 }); E(X(x + 12), -8, 21, 11, mau, 6); };
  if (!nam) { chanQ(-46, by + 20, c.tai); chanQ(80, by + 20, c.tai); }
  const hx = nam ? 118 : 112, hy = (nam ? -110 : -200) + (noi ? s_(10) * 4 * noi : s_(1.7, o.ph || 0) * 2.5) + (buon && !noi ? 10 : 0), cx = (hx + rx - 40) / 2, cy = (hy + by) / 2 + 8;
  E(X(cx), cy, 40, 52, L, 9, INK, -.5 * f);
  if (nam) E(X(-72), by - 4, 56, 44, L, 8);
  E(0, by, rx, ry, L, 9); E(X(14), by + ry * .38, rx * .55, ry * .38, c.bung, 0);
  if (nam) for (const d of [0, 36]) { const q = [[X(60 + d), -18], [X(152 + d), -14]]; P(q, { w: 34, jit: .5 }); P(q, { w: 20, col: L, jit: .3 }); E(X(160 + d), -13, 22, 13, L, 6); }
  else { chanQ(-80, by + 22, L); chanQ(46, by + 22, L); }
  P([[X(cx - 32), cy - 20], [X(cx - 4), cy - 2], [X(cx + 26), cy + 18]], { w: 13, col: c.vong, jit: .4 }); E(X(cx - 2), cy + 14, 10, 10, '#f2c94c', 4);
  g.save(); g.translate(X(hx), hy); g.rotate((p.tilt || 0) * f * Math.PI / 180 + (buon && !noi ? .12 * f : 0));
  P([[X(16), -50], [X(0), -68], [X(-12), -34]], { close: 1, fill: c.tai, w: 6 });
  E(0, 0, 62, 56, L, 9); E(X(54), 16, 42, 30, c.bung, 8); E(X(91), 4, 14, 11, INK, 0); P([[X(89), 14], [X(84), 30]], { w: 5, jit: .3 });
  if (!HALO) {
    if (noi > .06) E(X(60), 40 + noi * 4, 24, 5 + noi * 13, '#7c2018', 5);
    else if (vui) { P([[X(40), 34], [X(58), 44], [X(78), 34]], { w: 6, jit: .3 }); E(X(60), 50, 9, 12, '#e8798a', 4); }
    else if (buon) P([[X(40), 44], [X(60), 36], [X(80), 44]], { w: 6, jit: .3 }); else P([[X(42), 38], [X(76), 38]], { w: 6, jit: .3 });
    const lk = cl(p.look || 0, -1.1, 1.1) * 5 * f, bl = p.nham || ((t * .37 + (o.ph || 0)) % 1) > .965;
    for (const e of [4, 32]) { const x = X(e); if (bl || m === 'khoc' && !noi) P([[x - 9, -14], [x + 9, -14]], { w: 6, jit: .4 }); else if (m === 'cuoi' || m === 'am') P([[x - 10, -10], [x, -20], [x + 10, -10]], { w: 6, jit: .4 }); else { const to = m === 'ngac'; E(x, -14, to ? 14 : 11, to ? 15 : 12, '#fff', 4.5); E(x + lk, -12, to ? 5 : 6.5, to ? 5 : 7, INK, 0); } }
    if (buon || m === 'gian') { const h = m === 'gian' ? [-40, -30] : [-32, -42]; P([[X(-8), h[0]], [X(13), h[1]]], { w: 6, jit: .4 }); P([[X(45), h[0]], [X(24), h[1]]], { w: 6, jit: .4 }); }
    if (m === 'khoc') for (const e of [4, 32]) { const z = (t * .7 + (e > 10 ? .4 : 0)) % 1; g.globalAlpha = 1 - z * z; E(X(e), -2 + z * 44, 7, 10, '#58a9e0', 3.5); g.globalAlpha = 1; }
  }
  if (m === 'ngac') P([[X(-14), -40], [X(-40), -96], [X(-54), -28]], { close: 1, fill: c.tai, w: 7 });
  else P([[X(-16), -46], [X(-48), -54], [X(-64), 8 + (buon ? 16 : 0)], [X(-34), 6]], { close: 1, fill: c.tai, w: 7 });
  g.restore();
}

/* ---------- nền phẳng ---------- */
const TOI = '#24365a';
const troiQ = gio => { FR(0, 0, WW, WH, gio === 'dem' ? grad(0, 0, 0, QN, '#1b2748', '#5566a0') : gio === 'chieu' ? grad(0, 0, 0, QN, '#f6b37a', '#fde6bd') : grad(0, 0, 0, QN, '#a9d8ea', '#e8f5f0')); if (gio === 'dem') { for (let i = 0; i < 60; i++) { g.globalAlpha = .4 + (i % 5) * .12; FR((i * 397) % WW, (i * 83) % 480, 5, 5, '#fff'); } g.globalAlpha = 1; E(1780, 190, 62, 62, '#f7e6a6', 0); E(1752, 174, 52, 52, '#25335c', 0); } else E(1790, 190, 62, 62, YEL, 8); };
const mayQ = (x, y, s) => may(x, y, s, 'rgba(255,255,255,.92)');
const datQ = (c, y = QN) => { FR(0, y, WW, WH - y, c); P([[-20, y], [WW + 20, y]], { w: 8 }); };
const doiNui = gio => { g.fillStyle = gio === 'dem' ? '#4d6f78' : gio === 'chieu' ? '#b9b765' : '#9fd08a'; g.beginPath(); g.moveTo(0, 860); g.quadraticCurveTo(620, 640, 1180, 840); g.quadraticCurveTo(1760, 660, WW, 850); g.lineTo(WW, QN); g.lineTo(0, QN); g.fill(); };
const chuoi = x => { P([[x, QN], [x + 8, 740]], { w: 30 }); P([[x, QN - 4], [x + 8, 746]], { w: 16, col: '#7fae5c' }); for (const [a, b] of [[-150, 40], [-100, -110], [24, -170], [140, -100], [160, 50]]) { g.beginPath(); g.moveTo(x + 8, 740); g.quadraticCurveTo(x + 8 + a * .4, 740 + b * 1.2 - 50, x + 8 + a, 740 + b); g.quadraticCurveTo(x + 8 + a * .7, 740 + b * .4 + 24, x + 8, 740); g.fillStyle = '#6fae55'; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); } };
const nhaTon = (x, gio) => { R(x, 780, 500, 310, gio === 'dem' ? '#c9ad86' : '#f0d9b0', 8); P([[x - 56, 786], [x + 26, 620], [x + 474, 620], [x + 556, 786]], { close: 1, fill: '#9aa7ad', w: 9 }); for (let i = 1; i < 8; i++) P([[x - 56 + i * 76, 782], [x + 26 + i * 56, 624]], { w: 3, jit: 1 }); R(x + 130, 656, 92, 68, '#b96f4a', 6); R(x + 50, 870, 116, 220, '#8a5a34', 7); R(x + 250, 860, 160, 116, gio === 'dem' ? '#f5cf6a' : '#3d4f5c', 7); P([[x + 330, 860], [x + 330, 976]], { w: 6 }); R(x + 520, 940, 78, 150, '#4f7fa0', 7); };
const cuaSo = (x, y, w, h, gio) => { R(x, y, w, h, gio === 'ngay' ? '#a9d8ea' : TOI, 10); if (gio === 'ngay') mayQ(x + w * .2, y + h * .5, w / 620); else { E(x + w * .62, y + h * .3, 34, 34, '#f7e6a6', 0); for (const [a, b] of [[.2, .2], [.3, .6], [.8, .7], [.15, .8]]) E(x + w * a, y + h * b, 3.5, 3.5, '#fff', 0); } P([[x + w / 2, y], [x + w / 2, y + h]], { w: 8 }); P([[x, y + h / 2], [x + w, y + h / 2]], { w: 8 }); };
const banQ = (x, w, y = 900, c = '#e7b87c') => { R(x, y, w, 30, c, 8); P([[x + 44, y + 30], [x + 44, 1200]], { w: 13 }); P([[x + w - 44, y + 30], [x + w - 44, 1200]], { w: 13 }); };
const chongSach = (x, y, n = 4) => { for (let i = 0; i < n; i++) R(x - i * 5, y - 32 * (i + 1), 180, 32, [RED, BLUE, YEL, '#3f8f6b', '#8d5a86'][i % 5], 6); };
const soc = (a, b) => { FR(0, 0, WW, WH, a); g.fillStyle = b; for (let i = -4; i < 24; i++) { g.beginPath(); g.moveTo(i * 130, 0); g.lineTo(i * 130 + 65, 0); g.lineTo(i * 130 - 360, WH); g.lineTo(i * 130 - 425, WH); g.fill(); } };
const gach = (a, b, n = 100) => { FR(0, 0, WW, WH, a); g.strokeStyle = b; g.lineWidth = 4; g.beginPath(); for (let x = 0; x < WW; x += n) { g.moveTo(x, 0); g.lineTo(x, QN); } for (let y = 0; y < QN; y += n * .8) { g.moveTo(0, y); g.lineTo(WW, y); } g.stroke(); };
const dongHo = (x, y) => { E(x, y, 92, 92, '#fff', 10); P([[x, y], [x, y - 62]], { w: 8 }); P([[x, y], [x + 40, y + 16]], { w: 10 }); };
const thungQ = (x, y, w, h) => { R(x, y, w, h, '#c99358', 7); R(x + w * .38, y, w * .24, h, '#e0b57f', 4); };
const NQ = {
  nha_que(q) { troiQ(q); if (q !== 'dem') mayQ(820, 250, .9); doiNui(q); datQ(q === 'dem' ? '#a08a66' : '#d8bd86'); chuoi(620); nhaTon(1400, q); },
  nha_que_tet(q) { NQ.nha_que(q); P([[1010, QN], [1020, 800], [960, 680]], { w: 14, col: '#6b4a32' }); P([[1020, 800], [1090, 660]], { w: 11, col: '#6b4a32' }); for (let i = 0; i < 26; i++) E(950 + (i * 53) % 170, 600 + (i * 37) % 190, 13, 13, i % 4 ? '#f5a3b5' : '#e2607f', 3); for (const x of [1440, 1860]) { P([[x, 786], [x, 830]], { w: 5 }); E(x, 862, 30, 34, RED, 7); P([[x, 896], [x, 930]], { w: 5, col: YEL }); } },
  lang_que(q) { troiQ(q || 'chieu'); doiNui(q || 'chieu'); datQ('#d8bd86'); g.fillStyle = '#b7a94e'; for (let i = 0; i < 60; i++) { g.fillRect(i * 42, QN - 34 - i % 3 * 9, 8, 40); } for (const x of [760, 1580]) { R(x, 560, 90, 530, '#e8d2a6', 9); R(x - 16, 530, 122, 36, '#b96f4a', 8); } P([[700, 530], [760, 420], [1670, 420], [1730, 530]], { close: 1, fill: '#b96f4a', w: 9 }); R(900, 440, 630, 80, '#8a3a24', 7); TT('LÀNG TA', 1215, 482, 54, { col: YEL }); chuoi(480); },
  phong_khach(q) { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f6dfb2', '#f0cf98')); datQ('#b5834f'); cuaSo(560, 260, 250, 300, q === 'dem' ? 'dem' : 'ngay'); R(1060, 270, 300, 210, '#fff', 9); E(1210, 350, 42, 42, '#f3e6d2', 6); E(1130, 375, 34, 34, '#f3e6d2', 6); E(1290, 375, 34, 34, '#f3e6d2', 6); P([[1100, 440], [1320, 440]], { w: 6 }); R(1560, 620, 380, 470, '#94602f', 9); P([[1750, 620], [1750, 1090]], { w: 7 }); E(1724, 850, 9, 9, YEL, 4); E(1776, 850, 9, 9, YEL, 4); R(1620, 520, 120, 100, '#3c4146', 8); R(1634, 534, 92, 66, '#9fd0ea', 4); P([[1830, 620], [1830, 560]], { w: 8 }); E(1830, 540, 34, 30, '#6fae55', 6); P([[1210, 0], [1210, 110]], { w: 7 }); P([[1130, 170], [1170, 110], [1250, 110], [1290, 170]], { close: 1, fill: '#ffe9a0', w: 8 }); },
  phong_ngu() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#8794bd', '#aab3d2')); datQ('#6f6a86'); cuaSo(640, 240, 300, 340, 'dem'); R(1300, 830, 720, 170, '#d9a7a0', 9); R(1300, 760, 170, 90, '#fff', 8); R(1960, 640, 46, 450, '#8a5a34', 8); R(1270, 700, 40, 390, '#8a5a34', 8); R(1300, 990, 700, 40, '#8a5a34', 8); R(1500, 300, 260, 180, '#f4ead2', 9); P([[1530, 450], [1600, 370], [1650, 420], [1690, 380], [1735, 450]], { w: 7 }); },
  ky_tuc_xa(q) { FR(0, 0, WW, WH, '#e9e2d2'); datQ('#b89c78'); for (const [y, c] of [[470, '#a9c7dd'], [830, '#d9a7a0']]) { R(380, y, 420, 46, '#8a5a34', 8); R(380, y - 54, 400, 54, c, 7); R(390, y - 100, 120, 50, '#fff', 7); } P([[800, 330], [800, QN + 10]], { w: 17 }); cuaSo(1290, 260, 330, 360, q === 'ngay' ? 'ngay' : 'dem'); banQ(1480, 560); chongSach(1790, 900); P([[1560, 862], [1660, 862], [1638, 900], [1582, 900]], { close: 1, fill: RED, w: 7 }); },
  xom_tro(q) { troiQ(q); FR(420, 420, 1600, 670, q === 'dem' ? '#b59c7c' : '#f0d9b0'); P([[420, 1090], [420, 420], [2020, 420], [2020, 1090]], { w: 9 }); R(380, 370, 1680, 60, '#9aa7ad', 9); for (let i = 0; i < 4; i++) { const x = 520 + i * 390; R(x, 640, 160, 450, ['#4f7fa0', '#b5553f', '#5f8f6b', '#8d5a86'][i], 8); E(x + 130, 880, 9, 9, YEL, 4); R(x + 200, 680, 130, 130, q === 'dem' ? '#f5cf6a' : '#3d4f5c', 7); TT('P' + (i + 1), x + 80, 600, 44); } datQ('#b9b0a4'); P([[460, 520], [1990, 540]], { w: 5 }); for (let i = 0; i < 5; i++) P([[700 + i * 240, 526], [700 + i * 240, 606], [770 + i * 240, 606], [770 + i * 240, 528]], { close: 1, fill: [RED, YEL, BLUE, '#57b0a0', '#f08fa6'][i], w: 6 }); },
  van_phong() { FR(0, 0, WW, WH, '#dfeaf2'); datQ('#b9a88f'); R(860, 120, 700, 130, '#2046aa', 9); TT('VĂN PHÒNG TƯ VẤN', 1210, 190, 62, { col: '#fff' }); R(560, 320, 220, 290, '#fff', 8); TT('HÀ NỘI', 670, 375, 38, { col: RED }); P([[640, 570], [650, 420], [670, 400], [690, 420], [700, 570]], { close: 1, fill: '#7cc6a0', w: 6 }); R(1650, 320, 220, 290, '#fff', 8); TT('SÀI GÒN', 1760, 375, 36, { col: BLUE }); P([[1680, 480], [1760, 420], [1840, 480]], { close: 1, fill: '#8a5a34', w: 6 }); R(1700, 480, 120, 90, '#e8c56a', 6); E(1210, 440, 120, 120, '#a9d8ea', 9); P([[1130, 400], [1190, 380], [1220, 430], [1170, 490], [1140, 450]], { close: 1, fill: '#7cc6a0', w: 5 }); P([[1250, 380], [1310, 400], [1300, 470], [1260, 450]], { close: 1, fill: '#7cc6a0', w: 5 }); banQ(1700, 420, 880, '#c98f55'); R(1860, 760, 160, 110, '#3c4146', 8); chongSach(1720, 880, 2); P([[540, 1090], [560, 960], [640, 960], [660, 1090]], { close: 1, fill: '#b96f4a', w: 8 }); for (const a of [-70, -25, 25, 70]) P([[600, 960], [600 + a, 820 + Math.abs(a) * .6]], { w: 20, col: '#5f9f5a' }); },
  xuong_dai_loan() { FR(0, 0, WW, WH, '#c9d6d6'); for (let i = 0; i < 6; i++) { P([[420 + i * 320, 0], [420 + i * 320, 120]], { w: 8 }); P([[360 + i * 320, 170], [390 + i * 320, 120], [450 + i * 320, 120], [480 + i * 320, 170]], { close: 1, fill: '#ffe9a0', w: 8 }); } datQ('#8d979b'); R(380, 760, 1660, 46, '#4d4a48', 9); for (let i = 0; i < 12; i++) E(430 + i * 140, 832, 24, 24, '#b9c4c8', 7); for (let i = 0; i < 5; i++) thungQ(470 + i * 330, 650, 130, 110); for (const x of [420, 1180, 1960]) P([[x, 856], [x, 1090]], { w: 14 }); R(1500, 260, 380, 180, '#fff', 9); TT('AN TOÀN', 1690, 322, 50, { col: RED }); TT('LÀ TRÊN HẾT', 1690, 384, 44, { col: RED }); R(600, 250, 300, 220, '#3f8f6b', 9); E(680, 330, 24, 24, RED, 6); E(750, 330, 24, 24, YEL, 6); E(820, 330, 24, 24, '#8fe0a8', 6); R(640, 390, 220, 46, '#fff', 6); },
  xuong_nhat() { NQ.xuong_dai_loan(); R(1500, 260, 380, 180, '#fff', 9); TT('AN TOÀN', 1690, 322, 48, { col: '#1f7a4a' }); TT('LAO ĐỘNG', 1690, 384, 44, { col: '#1f7a4a' }); P([[1210, 760], [1210, 600], [1330, 500], [1440, 590]], { w: 34, col: INK }); P([[1210, 756], [1210, 600], [1330, 500], [1440, 590]], { w: 20, col: YEL }); P([[1440, 590], [1420, 650]], { w: 12 }); P([[1440, 590], [1470, 650]], { w: 12 }); },
  benh_vien(q) { FR(0, 0, WW, WH, '#d9efec'); datQ('#a9c2bd'); R(1130, 300, 160, 160, '#fff', 9); FR(1192, 326, 36, 108, RED); FR(1156, 362, 108, 36, RED); cuaSo(580, 250, 260, 300, q === 'dem' ? 'dem' : 'ngay'); R(1400, 880, 620, 90, '#fff', 9); R(1400, 820, 170, 70, '#a9c7dd', 8); R(1370, 760, 34, 330, '#8d979b', 8); R(1990, 840, 34, 250, '#8d979b', 8); P([[1300, 1090], [1300, 560], [1370, 560]], { w: 10 }); R(1340, 570, 60, 90, '#bfe3f5', 6); P([[1370, 660], [1440, 860]], { w: 4 }); },
  bo_song() { troiQ('dem'); g.fillStyle = '#39487c'; for (let i = 0; i < 16; i++) { const h = 90 + (i * 97) % 190; g.fillRect(i * 160, 760 - h, 140, h); } for (let i = 0; i < 70; i++) FR((i * 211) % WW, 600 + (i * 47) % 150, 12, 15, '#f5cf6a'); FR(0, 760, WW, 330, grad(0, 760, 0, 1090, '#3a4d8c', '#5d74b8')); for (let i = 0; i < 24; i++) P([[(i * 331) % WW, 800 + (i * 59) % 250], [(i * 331) % WW + 110, 800 + (i * 59) % 250]], { w: 6, col: i % 3 ? 'rgba(255,255,255,.35)' : '#f5cf6a' }); datQ('#8f8a86'); P([[380, 960], [2040, 960]], { w: 12 }); for (let i = 0; i < 10; i++) P([[420 + i * 180, 960], [420 + i * 180, 1090]], { w: 10 }); P([[640, 1090], [640, 420], [740, 400]], { w: 16 }); P([[700, 400], [790, 400], [768, 446], [722, 446]], { close: 1, fill: '#ffe9a0', w: 7 }); },
  quan_an(q) { troiQ(q || 'dem'); NHA(0, 540, 560, '#6a79ab'); NHA(1600, 620, 620, '#7383b5'); datQ('#8f8a86'); P([[720, 520], [780, 400], [1640, 400], [1700, 520]], { close: 1, fill: RED, w: 9 }); for (let i = 1; i < 8; i += 2) P([[720 + i * 122, 516], [780 + i * 107, 404], [780 + (i + 1) * 107, 404], [720 + (i + 1) * 122, 516]], { close: 1, fill: '#fff', w: 0 }); P([[760, 520], [760, 1090]], { w: 14 }); P([[1660, 520], [1660, 1090]], { w: 14 }); R(900, 560, 620, 90, '#fff8e0', 8); TT('PHỞ · CƠM · BÚN', 1210, 608, 54, { col: RED }); banQ(930, 560, 900, '#4f7fa0'); for (const x of [1050, 1330]) P([[x, 862], [x + 90, 862], [x + 70, 900], [x + 20, 900]], { close: 1, fill: '#fff', w: 7 }); },
  nha_kho() { FR(0, 0, WW, WH, '#d8cdb8'); datQ('#a09482'); for (const X of [420, 1500]) { for (let r = 0; r < 3; r++) { R(X, 360 + r * 250, 520, 24, '#4f7fa0', 8); for (let i = 0; i < 3; i++) { const h = 110 + (i + r) % 3 * 28; thungQ(X + 24 + i * 164, 360 + r * 250 - h, 140, h); } } P([[X, 180], [X, 1090]], { w: 15 }); P([[X + 520, 180], [X + 520, 1090]], { w: 15 }); } P([[1210, 0], [1210, 130]], { w: 8 }); P([[1130, 190], [1170, 130], [1250, 130], [1290, 190]], { close: 1, fill: '#ffe9a0', w: 8 }); },
  san_bay(q) { FR(0, 0, WW, WH, '#f3dfb4'); R(300, 200, 1820, 640, q === 'dem' ? TOI : '#a9d8ea', 12); if (q !== 'dem') { mayQ(560, 330, 1); mayQ(1560, 290, 1.1); } g.save(); g.translate(1180, 680); P([[-330, 30], [-250, -50], [300, -50], [400, -170], [470, -170], [430, 0], [390, 50], [-260, 60]], { close: 1, fill: '#fff', w: 9 }); P([[-40, 30], [130, 140], [210, 140], [110, 24]], { close: 1, fill: RED, w: 8 }); for (let i = 0; i < 9; i++) E(-190 + i * 54, -8, 10, 12, TOI, 0); g.restore(); for (const x of [750, 1210, 1670]) P([[x, 200], [x, 840]], { w: 16 }); datQ('#d9b878', 1090); R(960, 120, 500, 104, INK, 0); TT('SÂN BAY', 1210, 176, 68, { col: YEL }); },
  may_bay(q) { FR(0, 0, WW, WH, q === 'dem' ? grad(0, 0, 0, WH, '#1b2748', '#5566a0') : grad(0, 0, 0, WH, '#8fcbe8', '#e3f3ee')); E(1800, 260, 74, 74, q === 'dem' ? '#f7e6a6' : YEL, 9); for (const [x, y, s] of [[480, 330, 1.2], [1250, 220, .8], [620, 1000, 1.9], [1500, 1060, 2.2], [1000, 1180, 2.4], [300, 1200, 2]]) mayQ(x, y, s); },
  cua_hang(q) { FR(0, 0, WW, WH, '#dff0ea'); R(-20, -20, WW + 40, 260, '#3f8f6b', 9); TT('CỬA HÀNG TIỆN LỢI 24H', 1210, 172, 62, { col: '#fff' }); R(480, 260, 300, 830, q === 'ngay' ? '#a9d8ea' : TOI, 10); P([[630, 260], [630, 1090]], { w: 9 }); if (q !== 'ngay') E(560, 380, 34, 34, '#f7e6a6', 0); const C = [RED, YEL, BLUE, '#3f8f6b', '#e88b3a', '#8d5a86']; R(880, 480, 520, 610, '#fffaf0', 9); for (let r = 0; r < 3; r++) { const y = 660 + r * 200; for (let i = 0; i < 6; i++) { const h = 84 + ((i * 7 + r * 5) % 4) * 15; R(904 + i * 81, y - h, 62, h, C[(i + r * 2) % 6], 6); } P([[880, y], [1400, y]], { w: 9 }); } datQ('#b9cfc8'); R(1540, 800, 520, 290, '#c98f55', 10); R(1516, 764, 568, 46, '#e7b87c', 10); R(1860, 620, 160, 144, '#4d4a48', 9); R(1880, 640, 120, 64, '#9fe0b8', 6); },
  lop_hoc(q) { FR(0, 0, WW, WH, '#f4e8c9'); datQ('#c79a63'); R(760, 180, 900, 430, '#8a5a34', 12); R(786, 206, 848, 378, '#2f5d4d', 8); TT('CHÀO BẠN!', 1000, 368, 60, { col: '#fff' }); TT('HỌC TỐT', 1430, 368, 60, { col: '#fff' }); TX('Toán · Văn · Anh', 1000, 488, 42, { w: 600, col: '#f7dd8a' }); TX('Sáng tạo mỗi ngày', 1430, 488, 36, { w: 600, col: '#f7dd8a' }); cuaSo(420, 250, 250, 320, q === 'dem' ? 'dem' : 'ngay'); dongHo(1840, 330); for (const x of [420, 1620]) { banQ(x, 400, 930, '#dca963'); chongSach(x + 60, 930, 2); } },
  pho_viet(q) { const dem = q === 'dem', chieu = q === 'chieu'; troiQ(q);
    g.fillStyle = dem ? '#3a4676' : chieu ? '#e0b08e' : '#c9d9e2'; for (let i = 0; i < 19; i++) { const h = 470 + (i * 137) % 250; g.fillRect(i * 132 - 30, QN - h, 124, h); }
    const MAU = ['#f2d38a', '#9fd0b8', '#f3b8a6', '#a9c4e4', '#ece4cf', '#f0c27a', '#c8b3dd', '#b9d98f', '#f2d38a'], NEP = [RED, YEL, BLUE, '#57b0a0', '#f08fa6'];
    const BIEN = [['TẠP HÓA', RED, '#fff3c4'], ['SỬA XE', BLUE, '#fff'], ['PHỞ BÒ', '#2f8f6b', '#fff'], ['CẮT TÓC', '#8d3f8a', '#fff'], ['SIM THẺ', '#e88b3a', '#fff'], ['CƠM BÌNH DÂN', RED, '#fff'], ['THUỐC', '#2f8f6b', '#fff'], ['ĐIỆN THOẠI', BLUE, '#fff'], ['GẠO', '#8a5a34', '#fff3c4']];
    [[-60, 300, 700], [240, 270, 820], [510, 300, 640], [810, 260, 760], [1070, 290, 700], [1360, 280, 850], [1640, 300, 650], [1940, 260, 790], [2200, 280, 720]].forEach(([x, w, h], i) => { const top = QN - h, tang = 250;
      R(x, top, w, h, MAU[i], 8); R(x - 8, top - 24, w + 16, 30, '#d8d0c0', 7); // nhà ống, mái bằng
      if (i % 3 !== 1) { R(x + w - 110, top - 110, 76, 86, '#c9d2d6', 6); E(x + w - 72, top - 110, 38, 12, '#c9d2d6', 6); } // téc nước inox
      for (let y = QN - tang - 170, n = 0; y > top + 40; y -= 170, n++) { const sang = dem && (i * 3 + n) % 3 !== 0; // mỗi tầng: cửa chớp xanh, ban công lan can
        R(x + w * .24, y + 26, w * .52, 104, sang ? '#f5cf6a' : dem ? '#2b3560' : '#8fbfd6', 6); P([[x + w / 2, y + 26], [x + w / 2, y + 130]], { w: 5 }); R(x + w * .1, y + 26, w * .13, 104, '#3f8f6b', 5); R(x + w * .77, y + 26, w * .13, 104, '#3f8f6b', 5);
        R(x - 6, y + 136, w + 12, 14, '#b9b0a4', 5); P([[x, y + 96], [x + w, y + 96]], { w: 5 }); for (let k = 1; k < 8; k++) P([[x + k * w / 8, y + 96], [x + k * w / 8, y + 136]], { w: 4 }); if (n === 1 && i % 2) for (let k = 0; k < 3; k++) E(x + 30 + k * 34, y + 86, 18, 14, '#6fae55', 4); }
      const [ten, mb, mc] = BIEN[i], cy = QN - tang + 72, ch = tang - 72; R(x + 10, QN - tang, w - 20, 72, mb, 7); TT(ten, x + w / 2, QN - tang + 38, ten.length > 8 ? 32 : 44, { col: mc, mw: w - 44 }); // biển hiệu tầng trệt
      if (i % 3 === 1) { R(x + 18, cy, w - 36, ch, dem ? '#7d8188' : '#b9bdc2', 6); for (let k = 1; k < 9; k++) P([[x + 20, cy + k * ch / 9], [x + w - 20, cy + k * ch / 9]], { w: 3, col: '#80858c' }); } // cửa cuốn kéo xuống
      else { R(x + 18, cy, w - 36, ch, dem ? '#f1c77a' : '#6b5a4c', 6); for (let k = 0; k < 2; k++) { const yy = cy + 54 + k * 66; P([[x + 26, yy], [x + w - 26, yy]], { w: 5 }); for (let j = 0; j < 4; j++) R(x + 36 + j * (w - 72) / 4, yy - 34, (w - 72) / 4 - 14, 34, NEP[(i + j + k) % 5], 4); } } });
    for (const X of [506, 1636]) { P([[X, QN + 10], [X + 6, QN - 820]], { w: 24 }); P([[X, QN + 4], [X + 6, QN - 814]], { w: 12, col: '#c9c2b4' }); R(X - 74, QN - 764, 160, 16, '#8a8478', 5); R(X - 38, QN - 650, 88, 72, '#8d979b', 6); } // cột điện, hộp công tơ
    g.strokeStyle = INK; for (let k = 0; k < 9; k++) { g.lineWidth = k % 3 ? 3 : 5; const y0 = QN - 758 + (k % 5) * 14, v = 60 + k * 13; g.beginPath(); g.moveTo(-40, y0 + 20 + k * 6); g.quadraticCurveTo(250, y0 + v, 510, y0); g.quadraticCurveTo(1073, y0 + v + 30 - k * 4, 1640, y0 + (k % 3) * 8); g.quadraticCurveTo(2030, y0 + v * .8, WW + 40, y0 + 30 + k * 4); g.stroke(); } // dây điện chằng chịt
    for (const X of [509, 1639]) for (let k = 0; k < 5; k++) { g.lineWidth = 4; g.beginPath(); g.ellipse(X, QN - 600 + k * 10, 40 + k * 8, 16 + k * 3, k * .3, 0, 7); g.stroke(); } // cuộn dây rối trên cột
    P([[1642, QN - 700], [1546, QN - 728]], { w: 10 }); E(1536, QN - 712, 34, 16, dem ? '#fff3c4' : '#ffe9a0', 6); // đèn đường
    datQ(dem ? '#8f8a86' : '#c9c0b2'); g.strokeStyle = 'rgba(60,50,40,.22)'; g.lineWidth = 4; g.beginPath(); for (let x = 0; x < WW + 200; x += 120) { g.moveTo(x, QN + 4); g.lineTo(x - 70, WH); } for (const y of [QN + 70, QN + 170]) { g.moveTo(0, y); g.lineTo(WW, y); } g.stroke(); // vỉa hè lát gạch
    xeMay(400, QN + 56, .62, '#e8e4d8', 1); xeMay(2000, QN + 56, .62, '#d8432b', -1); xeMay(2240, QN + 66, .62, '#4f7fa0', -1); }, // xe máy đậu trên vỉa hè
  cho(q) { const dem = q === 'dem', chieu = q === 'chieu'; troiQ(q); // chợ dân sinh: dãy sạp che bạt, hàng bày trên mẹt, thúng rổ dưới chân
    g.fillStyle = dem ? '#3a4676' : chieu ? '#e0b08e' : '#c9d9e2'; for (let i = 0; i < 19; i++) { const h = 430 + (i * 137) % 230; g.fillRect(i * 132 - 30, QN - h, 124, h); }
    const NHA_C = ['#f2d38a', '#a9c4e4', '#f3b8a6', '#ece4cf', '#b9d98f', '#f0c27a']; [[-40, 420, 560], [380, 470, 620], [850, 420, 540], [1270, 460, 600], [1730, 430, 580], [2160, 320, 640]].forEach(([x, w, h], i) => { R(x, QN - h, w, h, NHA_C[i], 7); for (let r = 0; r < 2; r++) R(x + w * .25, QN - h + 50 + r * 150, w * .5, 96, dem && (i + r) % 2 ? '#f5cf6a' : dem ? '#2b3560' : '#8fbfd6', 6); });
    datQ(dem ? '#7f7a76' : '#a9a39a'); for (let i = 0; i < 9; i++) { g.globalAlpha = .35; E(170 + i * 270, QN + 60 + (i % 3) * 70, 90 + (i % 2) * 40, 12, dem ? '#b9c1dc' : '#d9e3e8', 0); } g.globalAlpha = 1; // nền xi măng ướt, vũng nước
    const BAT = [[RED, '#fff'], ['#3b7fb5', '#9fd0ea'], ['#2f8f6b', '#bfe3c6'], ['#e88b3a', '#fff3c4'], ['#8d3f8a', '#f3c8ea'], [RED, YEL]];
    const HANG = ['RAU SẠCH', 'HOA QUẢ', 'CÁ TƯƠI', 'THỊT', 'GẠO', 'HOA'];
    [-40, 380, 800, 1220, 1640, 2060].forEach((x, i) => { const w = 400, y0 = QN - 470, y1 = QN - 390, [a, b] = BAT[i];
      for (const X of [x + 16, x + w - 16]) P([[X, y1], [X, QN - 20]], { w: 9, col: '#6b5a4c' }); // cọc tre
      P([[x - 10, y0], [x + w + 10, y0], [x + w + 34, y1], [x - 34, y1]], { close: 1, fill: a, w: 8 }); g.save(); g.beginPath(); g.moveTo(x - 10, y0); g.lineTo(x + w + 10, y0); g.lineTo(x + w + 34, y1); g.lineTo(x - 34, y1); g.closePath(); g.clip(); g.fillStyle = b; for (let k = 0; k < 9; k += 2) g.fillRect(x - 34 + k * 52, y0, 52, 80); g.restore(); P([[x - 10, y0], [x + w + 10, y0], [x + w + 34, y1], [x - 34, y1]], { close: 1, w: 8 }); // bạt sọc
      for (let k = 0; k < 8; k++) P([[x - 30 + k * 60, y1], [x - 18 + k * 60, y1 + 26], [x + 2 + k * 60, y1]], { close: 1, fill: a, w: 4 }); // diềm bạt
      R(x + 40, y1 + 46, 150, 54, '#f3e6c8', 5); TT(HANG[i], x + 115, y1 + 74, HANG[i].length > 5 ? 22 : 28, { col: '#7a2a1a', mw: 136 }); // biển bìa các-tông
      R(x + 20, QN - 190, w - 40, 30, '#a0764a', 7); for (const X of [x + 50, x + w - 50]) P([[X, QN - 160], [X, QN - 10]], { w: 10, col: '#6b5a4c' }); // sạp gỗ
      for (let k = 0; k < 3; k++) { const cx = x + 90 + k * 110, cy = QN - 200; E(cx, cy + 6, 52, 14, '#c9a46a', 5); // mẹt
        if (i === 0) for (let m = 0; m < 4; m++) E(cx - 24 + m * 16, cy - 10 - (m % 2) * 8, 20, 16, ['#5f9f4a', '#7dbb59', '#3f7f3a'][m % 3], 4);
        else if (i === 1) for (let m = 0; m < 5; m++) E(cx - 26 + m * 13, cy - 10 - (m % 2) * 14, 15, 15, ['#f0a03a', YEL, RED, '#7dbb59'][(m + k) % 4], 4);
        else if (i === 2) for (let m = 0; m < 3; m++) { E(cx - 6, cy - 6 - m * 10, 42, 11, '#b9c6cf', 4); P([[cx + 34, cy - 6 - m * 10], [cx + 50, cy - 16 - m * 10], [cx + 50, cy + 4 - m * 10]], { close: 1, fill: '#b9c6cf', w: 4 }); }
        else if (i === 3) { R(cx - 36, cy - 30, 72, 30, '#e48f86', 4); R(cx - 20, cy - 48, 44, 20, '#f2c1b5', 4); }
        else if (i === 4) { E(cx, cy - 18, 44, 26, '#f6f0e0', 5); for (let m = 0; m < 6; m++) FR(cx - 22 + m * 8, cy - 26 + (m % 2) * 6, 4, 3, '#d8cfb5'); }
        else for (let m = 0; m < 5; m++) { P([[cx - 20 + m * 10, cy - 2], [cx - 26 + m * 12, cy - 54]], { w: 3, col: '#3f7f3a' }); E(cx - 26 + m * 12, cy - 58, 12, 12, ['#e2607f', YEL, '#f5a3b5', '#fff', RED][m], 3); } }
      E(x + 110, QN - 70, 62, 44, '#c9a46a', 6); P([[x + 54, QN - 82], [x + 166, QN - 82]], { w: 4 }); R(x + 220, QN - 120, 120, 100, i % 2 ? '#3b7fb5' : RED, 6); for (let k = 1; k < 4; k++) P([[x + 220 + k * 30, QN - 116], [x + 220 + k * 30, QN - 24]], { w: 3 }); // thúng, két nhựa
      if (dem) E(x + w / 2, y1 + 16, 14, 18, '#fff3c4', 4); });
    for (const [X, s] of [[150, 1], [2250, -1]]) { E(X, QN + 110, 96, 56, '#c9a46a', 7); P([[X - 90, QN + 92], [X + 90, QN + 92]], { w: 5 }); for (let m = 0; m < 4; m++) E(X - 40 + m * 26, QN + 72, 22, 18, ['#5f9f4a', '#7dbb59'][m % 2], 4); P([[X + 70 * s, QN + 60], [X + 150 * s, QN - 30]], { w: 9, col: '#8a5a34' }); } }, // thúng rau trước mặt, đòn gánh
  cong_truong(q) { const dem = q === 'dem', chieu = q === 'chieu'; troiQ(q); // công trường: khung bê tông dở dang, giàn giáo, cần cẩu, gạch cát xi măng
    const VANG = '#f5b82e', BT = dem ? '#7d8188' : '#b9b8b2';
    P([[1960, QN - 260], [1960, 120]], { w: 20 }); P([[2040, QN - 260], [2040, 120]], { w: 20 }); for (let y = 140; y < QN - 260; y += 70) { P([[1960, y], [2040, y + 70]], { w: 5 }); P([[2040, y], [1960, y + 70]], { w: 5 }); } P([[1960, QN - 260], [1960, 120]], { w: 10, col: VANG }); P([[2040, QN - 260], [2040, 120]], { w: 10, col: VANG }); // cột cẩu tháp
    R(1300, 92, 1160, 40, VANG, 8); for (let x = 1300; x < 2440; x += 60) P([[x, 92], [x + 30, 132]], { w: 4 }); R(1940, 40, 120, 52, '#e88b3a', 7); P([[1600, 132], [1600, 420]], { w: 4 }); P([[1580, 420], [1620, 420], [1600, 446]], { close: 1, fill: '#8d979b', w: 5 }); // cần ngang, cabin, móc
    R(1300, QN - 260, 1160, 260, '#3b7fb5', 8); for (let x = 1320; x < 2460; x += 46) P([[x, QN - 256], [x, QN - 4]], { w: 3, col: '#2d6496' }); R(1560, QN - 210, 640, 110, '#fff', 7); TT('CÔNG TRÌNH ĐANG THI CÔNG', 1880, QN - 176, 40, { col: RED, mw: 600 }); TT('AN TOÀN LÀ TRÊN HẾT', 1880, QN - 126, 32, { col: '#1f7a4a', mw: 600 }); // hàng rào tôn
    for (const y of [QN - 340, QN - 640, QN - 940]) { R(60, y, 1040, 44, BT, 7); for (let k = 0; k < 14; k++) P([[80 + k * 74, y], [80 + k * 74, y - 50]], { w: 3, col: '#7a4a2a' }); } // sàn bê tông, sắt chờ
    for (const X of [80, 420, 760, 1040]) R(X, QN - 940, 46, 940, BT, 7); // cột
    for (let r = 0; r < 4; r++) for (let k = 0; k < 9; k++) if ((k + r) % 4 !== 0) R(130 + k * 70 + (r % 2) * 35, QN - 300 + r * 70 - 70 * 0, 66, 34, '#c0623f', 3); // tường gạch xây dở
    g.save(); g.globalAlpha = .55; FR(470, QN - 900, 300, 560, '#3f8f6b'); g.globalAlpha = 1; g.strokeStyle = '#2c6b4f'; g.lineWidth = 3; for (let x = 470; x <= 770; x += 30) { g.beginPath(); g.moveTo(x, QN - 900); g.lineTo(x, QN - 340); g.stroke(); } for (let y = QN - 900; y <= QN - 340; y += 30) { g.beginPath(); g.moveTo(470, y); g.lineTo(770, y); g.stroke(); } g.restore(); // lưới che
    for (const X of [20, 260, 500, 740, 980, 1180]) P([[X, QN + 10], [X, QN - 980]], { w: 10, col: '#5f7f99' }); for (let y = QN - 120; y > QN - 980; y -= 220) { P([[20, y], [1180, y]], { w: 9, col: '#5f7f99' }); for (let k = 0; k < 5; k++) P([[20 + k * 240, y], [260 + k * 240, y - 220]], { w: 5, col: '#5f7f99' }); R(20, y - 16, 1160, 16, '#a0764a', 4); } // giàn giáo, ván đi
    datQ(dem ? '#8a7860' : '#c8a77a'); g.strokeStyle = 'rgba(80,55,30,.25)'; g.lineWidth = 5; for (let i = 0; i < 12; i++) { g.beginPath(); g.moveTo((i * 211) % WW, QN + 40 + (i * 53) % 200); g.lineTo((i * 211) % WW + 120, QN + 46 + (i * 53) % 200); g.stroke(); } // đất, vết bánh xe
    P([[1840, QN + 90], [1960, QN - 90], [2040, QN - 110], [2200, QN + 90]], { close: 1, fill: '#e2c07a', w: 7 }); // đống cát
    for (let r = 0; r < 5; r++) for (let k = 0; k < 4; k++) R(2230 + k * 46 + (r % 2) * 20, QN + 60 - r * 30, 44, 28, '#c0623f', 3); // chồng gạch
    for (let r = 0; r < 3; r++) for (let k = 0; k < 3 - r; k++) { R(90 + k * 120 + r * 60, QN + 40 - r * 56, 116, 54, '#d9d4c6', 5); TT('XI MĂNG', 148 + k * 120 + r * 60, QN + 68 - r * 56, 18, { col: RED, mw: 100 }); } // bao xi măng
    E(560, QN + 100, 34, 34, '#2b2b33', 7); P([[470, QN + 10], [640, QN + 10], [600, QN + 70], [500, QN + 70]], { close: 1, fill: '#4f7fa0', w: 7 }); P([[470, QN + 10], [380, QN - 30]], { w: 8 }); P([[500, QN + 70], [480, QN + 110]], { w: 7 }); // xe rùa
    if (dem) { P([[1180, QN - 980], [1120, QN - 1010]], { w: 8 }); E(1110, QN - 1000, 30, 20, '#fff3c4', 5); } }, // đèn pha công trường
  tra_da(q) { const dem = q === 'dem', chieu = q === 'chieu'; troiQ(q); // quán trà đá vỉa hè: gốc bàng, tường vôi vàng, ghế nhựa, chõng tre
    R(-20, QN - 760, WW + 40, 760, dem ? '#b59c6a' : chieu ? '#f0c27a' : '#ecd08a', 8); g.globalAlpha = .18; for (let i = 0; i < 14; i++) E((i * 331) % WW, QN - 200 - (i * 97) % 500, 70 + (i % 3) * 40, 30 + (i % 2) * 20, '#7a6040', 0); g.globalAlpha = 1; // tường vôi loang
    R(-20, QN - 790, WW + 40, 40, '#d8d0c0', 7);
    R(1480, QN - 560, 520, 560, dem ? '#2f5d4d' : '#3f8f6b', 8); for (let k = 1; k < 4; k++) P([[1480 + k * 130, QN - 556], [1480 + k * 130, QN - 4]], { w: 5 }); for (const y of [QN - 420, QN - 200]) P([[1484, y], [1996, y]], { w: 5 }); // cửa sắt xanh
    R(820, QN - 640, 300, 240, dem ? '#f5cf6a' : '#8fbfd6', 7); for (let k = 1; k < 6; k++) P([[820 + k * 50, QN - 640], [820 + k * 50, QN - 400]], { w: 6 }); // cửa sổ song sắt
    R(2140, QN - 690, 220, 60, '#fff', 6); TT('SỐ 27', 2250, QN - 660, 32, { col: BLUE });
    for (const X of [2080]) { P([[X, QN + 10], [X + 6, QN - 1060]], { w: 24 }); P([[X, QN + 4], [X + 6, QN - 1054]], { w: 12, col: '#c9c2b4' }); } g.strokeStyle = INK; for (let k = 0; k < 6; k++) { g.lineWidth = k % 2 ? 3 : 5; g.beginPath(); g.moveTo(-40, QN - 980 + k * 18); g.quadraticCurveTo(1000, QN - 880 + k * 22, 2086, QN - 1000 + k * 10); g.quadraticCurveTo(2260, QN - 940, WW + 40, QN - 960 + k * 12); g.stroke(); } // cột điện, dây điện
    R(440, QN - 820, 110, 840, '#7a5a3c', 8); for (let k = 0; k < 6; k++) P([[460 + (k % 3) * 28, QN - 760 + k * 120], [470 + (k % 3) * 28, QN - 690 + k * 120]], { w: 4, col: '#5a3f28' }); // thân bàng
    for (const [x, y, r] of [[200, 120, 230], [480, 40, 260], [780, 130, 220], [330, 250, 180], [640, 260, 190], [40, 260, 170], [960, 70, 160]]) E(x, y, r, r * .62, dem ? '#2f5a3a' : '#5f9f4a', 7); for (let i = 0; i < 26; i++) E(60 + (i * 83) % 960, 40 + (i * 61) % 300, 26, 16, dem ? '#3d6e48' : '#7dbb59', 3, INK, i * .7); // tán bàng
    R(380, QN - 560, 200, 80, '#f3e6c8', 6); TT('TRÀ ĐÁ', 480, QN - 520, 40, { col: '#7a2a1a', mw: 180 }); P([[400, QN - 560], [430, QN - 610]], { w: 3 }); P([[560, QN - 560], [530, QN - 610]], { w: 3 }); // biển treo gốc cây
    R(70, QN - 190, 360, 28, '#c79a63', 7); for (const X of [96, 404]) P([[X, QN - 162], [X, QN - 10]], { w: 11, col: '#8a5a34' }); for (let k = 0; k < 6; k++) P([[80 + k * 60, QN - 190], [80 + k * 60, QN - 162]], { w: 3 }); // chõng tre
    R(96, QN - 300, 70, 110, '#e8eef0', 5); E(131, QN - 300, 35, 10, '#e8eef0', 5); R(112, QN - 330, 38, 28, '#b9c6cf', 5); // lọ kẹo lạc
    for (let m = 0; m < 8; m++) FR(106 + (m % 4) * 14, QN - 280 + (m >> 2) * 40, 10, 22, ['#f0c27a', '#e2607f', YEL, '#9fd0b8'][m % 4]);
    R(196, QN - 290, 72, 100, '#e9e4d8', 5); E(232, QN - 290, 36, 10, '#c9c2b4', 5); P([[268, QN - 270], [296, QN - 250], [268, QN - 230]], { w: 6 }); // ấm nhôm
    for (let k = 0; k < 4; k++) { const x = 296 + k * 34; P([[x, QN - 246], [x + 26, QN - 246], [x + 22, QN - 192], [x + 4, QN - 192]], { close: 1, fill: '#e0a24a', w: 4 }); FR(x + 6, QN - 238, 8, 8, 'rgba(255,255,255,.8)'); } // cốc trà đá
    R(30, QN - 150, 90, 140, '#3b7fb5', 6); E(75, QN - 150, 45, 12, '#9fd0ea', 5); P([[120, QN - 120], [140, QN - 100], [120, QN - 80]], { w: 5 }); // bình đá
    const ghe = (x, c) => { R(x - 52, QN + 40, 104, 20, c, 6); P([[x - 44, QN + 60], [x - 54, QN + 130]], { w: 9, col: c }); P([[x + 44, QN + 60], [x + 54, QN + 130]], { w: 9, col: c }); E(x, QN + 46, 18, 6, 'rgba(255,255,255,.4)', 0); }; // ghế nhựa thấp
    datQ(dem ? '#8f8a86' : '#c9c0b2', QN + 140); g.strokeStyle = 'rgba(60,50,40,.22)'; g.lineWidth = 4; g.beginPath(); for (let x = 0; x < WW + 200; x += 120) { g.moveTo(x, QN + 144); g.lineTo(x - 50, WH); } g.stroke();
    FR(0, QN, WW, 140, dem ? '#a39a8a' : '#d9cfbf'); P([[-20, QN], [WW + 20, QN]], { w: 8 }); for (let x = 0; x < WW; x += 140) P([[x, QN], [x - 20, QN + 140]], { w: 3, col: 'rgba(60,50,40,.3)' }); // vỉa hè lát gạch
    ghe(250, BLUE); ghe(1990, RED);
    xeMay(2260, QN + 150, .62, '#d8432b', -1);
    if (dem) { P([[600, QN - 700], [600, QN - 600]], { w: 3 }); E(600, QN - 586, 16, 20, '#fff3c4', 4); } }, // bóng đèn treo dưới tán cây
  pho_dai(q) { troiQ(q === 'ngay' ? '' : 'dem'); NHA(380, 380, 600, '#6a79ab'); NHA(770, 320, 780, '#5f6e9f'); NHA(1100, 380, 520, '#7383b5'); NHA(1490, 330, 720, '#5f6e9f'); NHA(1830, 420, 560, '#6a79ab'); for (const [x, y, s, c] of [[560, 560, 'PHỞ BÒ', RED], [1340, 480, 'CÀ PHÊ', '#2f8f6b'], [1720, 620, 'CƠM TẤM', '#e88b3a']]) { R(x, y, 224, 82, c, 9); TT(s, x + 112, y + 43, 40, { col: '#fff' }); } datQ('#8f8a86'); },
  san_khau() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#110f17', '#221e2c')); g.fillStyle = 'rgba(255,255,255,.028)'; for (let i = 0; i < 26; i++) g.fillRect(i * 96, 0, 40, QN); FR(0, QN, WW, WH - QN, grad(0, QN, 0, WH, '#2c2735', '#141118')); P([[-10, QN], [WW + 10, QN]], { w: 5, col: '#3d3649' }); },
  bep_quan() { gach('#dfe9ea', '#c3d5d9'); datQ('#a9b4b6'); dongHo(620, 250); R(1480, 420, 540, 26, '#8d979b', 8); for (let i = 0; i < 3; i++) for (let k = 0; k < 4; k++) E(1570 + i * 180, 406 - k * 20, 66, 14, '#fff', 6); P([[900, 0], [900, 120], [820, 230], [1420, 230], [1340, 120], [1340, 0]], { close: 1, fill: '#b4bec1', w: 10 }); },
  van_phong_hien_dai(q) { const d = q === 'dem'; FR(0, 0, WW, WH, grad(0, 0, 0, QN, d ? '#1a2338' : '#e6eef6', d ? '#2a3754' : '#f4f7fb')); R(260, 160, 1900, 620, d ? '#101b36' : '#a9d2f2', 10); for (let i = 0; i < 14; i++) { const h = 140 + (i * 83) % 280; FR(280 + i * 135, 780 - h, 110, h, d ? '#263459' : '#b7cee2'); if (d) for (let r = 0; r < 5; r++) FR(296 + i * 135, 750 - h + r * 42, 22, 16, (i + r) % 2 ? '#f5cf6a' : '#58a6ff'); } for (let x = 260; x <= 2160; x += 380) P([[x, 160], [x, 780]], { w: 12, col: '#5a6678' }); datQ(d ? '#384152' : '#c6ccd6'); R(380, 820, 560, 40, '#e8ecf2', 7); R(1480, 820, 560, 40, '#e8ecf2', 7); R(540, 690, 220, 130, '#222838', 8); R(558, 708, 184, 94, '#58a6ff', 4); R(1640, 690, 220, 130, '#222838', 8); R(1658, 708, 184, 94, '#73d13d', 4); P([[1210, 0], [1210, 100]], { w: 6 }); R(980, 96, 460, 28, '#fffdf0', 6); },
  studio_quay_phim() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#141724', '#23283d')); for (let i = 0; i < 16; i++) { R(120 + i * 140, 180, 86, 480, i % 2 ? '#1e2438' : '#252b42', 4); } datQ('#1c2030'); R(420, 260, 120, 220, '#2c334a', 7); R(436, 276, 88, 188, '#ffd666', 4); R(1880, 260, 120, 220, '#2c334a', 7); R(1896, 276, 88, 188, '#69c0ff', 4); P([[480, 480], [480, 1080]], { w: 12, col: '#555d75' }); P([[1940, 480], [1940, 1080]], { w: 12, col: '#555d75' }); R(980, 180, 460, 110, '#d8432b', 9); TT('ON AIR', 1210, 236, 62, { col: '#fff' }); R(860, 740, 700, 46, '#6e4c36', 8); P([[1110, 740], [1110, 620]], { w: 10 }); E(1110, 595, 28, 42, '#222', 6); },
  quan_ca_phe_hien_dai(q) { const d = q === 'dem'; FR(0, 0, WW, WH, grad(0, 0, 0, QN, d ? '#3a2c24' : '#f2e3cf', d ? '#4a392e' : '#e4cfb4')); datQ('#8a6443'); cuaSo(340, 220, 440, 440, d ? 'dem' : 'ngay'); R(980, 240, 460, 260, '#23201e', 9); TT('COFFEE MENU', 1210, 300, 42, { col: '#ffd666' }); TT('LATTE · AMERICANO · TEA', 1210, 390, 26, { col: '#fff' }); R(1560, 780, 640, 310, '#6e482b', 9); R(1540, 748, 680, 44, '#c99358', 8); R(1640, 610, 150, 138, '#555', 7); for (let i = 0; i < 4; i++) { const x = 520 + i * 380; P([[x, 0], [x, 160]], { w: 5 }); E(x, 180, 42, 24, '#ffe9a0', 6); } P([[400, 1090], [420, 930], [500, 930], [520, 1090]], { close: 1, fill: '#b96f4a', w: 7 }); E(460, 880, 74, 70, '#4f9f5a', 6); },
  san_giao_dich() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#0b1224', '#16233d')); datQ('#11192e'); R(220, 130, 1980, 620, '#070c18', 10); for (let i = 0; i < 24; i++) { const x = 280 + i * 80, up = (i * 7 + 3) % 3 !== 0, h = 60 + ((i * 53) % 240), y = 560 - (i * 18) % 240; P([[x, y - 34], [x, y + h + 34]], { w: 4, col: up ? '#22c55e' : '#ef4444' }); FR(x - 16, y, 32, h, up ? '#22c55e' : '#ef4444'); } R(920, 780, 580, 74, '#1b2b4a', 8); TT('LIVE MARKET +4.2%', 1210, 818, 42, { col: '#22c55e' }); },
  phong_hop_lon() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#e9eef4', '#d8e2ec')); datQ('#7a8796'); R(660, 180, 1100, 540, '#10203a', 12); R(690, 210, 1040, 480, '#f8fbff', 6); for (let i = 0; i < 5; i++) { const h = 110 + i * 52; R(800 + i * 165, 630 - h, 105, h, i === 4 ? '#1677ff' : '#91caff', 6); } TT('TĂNG TRƯỞNG Q4', 1210, 275, 52, { col: '#10203a' }); R(420, 850, 1580, 80, '#8a5a34', 10); P([[620, 930], [620, 1090]], { w: 18, col: '#5a3a24' }); P([[1800, 930], [1800, 1090]], { w: 18, col: '#5a3a24' }); },
  phong_gym() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#262b38', '#1b1f2a')); datQ('#3a3f4d'); R(220, 180, 1980, 520, '#8ecae6', 8); g.fillStyle = 'rgba(255,255,255,.22)'; for (let i = 0; i < 6; i++) g.fillRect(300 + i * 330, 180, 90, 520); R(400, 830, 480, 260, '#1e222e', 8); P([[440, 920], [840, 920]], { w: 16, col: '#c9d2dc' }); for (const x of [440, 840]) E(x, 920, 42, 74, '#111', 7); R(1540, 880, 460, 210, '#222634', 8); P([[1580, 880], [1640, 680], [1900, 680]], { w: 16, col: '#4a5568' }); TT('NO PAIN NO GAIN', 1210, 118, 60, { col: '#ffd666' }); },
  nha_hang_sang() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#241822', '#3d2834')); datQ('#592d34'); for (const x of [580, 1210, 1840]) { P([[x, 0], [x, 190]], { w: 6, col: '#e8c56a' }); E(x, 220, 66, 36, '#ffe7a0', 6); } for (const x of [540, 1680]) { R(x, 820, 320, 270, '#f8f2e8', 8); E(x + 160, 820, 160, 28, '#fff', 5); R(x + 148, 750, 24, 62, '#e8c56a', 4); E(x + 160, 738, 14, 20, '#ff9f43', 0); } },
  san_khau_dien_thuyet() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#0f172a', '#1e293b')); for (const x of [520, 1210, 1900]) { g.save(); g.globalAlpha = .18; P([[x - 40, 0], [x + 40, 0], [x + 320, QN], [x - 320, QN]], { close: 1, fill: '#bae6fd', w: 0 }); g.restore(); } R(560, 180, 1300, 560, '#0284c7', 12); TT('KEYNOTE 2026', 1210, 420, 112, { col: '#fff' }); TT('SÁNG TẠO & TĂNG TRƯỞNG', 1210, 550, 48, { col: '#fde047' }); datQ('#1e293b'); R(420, 990, 1580, 110, '#334155', 8); },
  phong_lab_ai() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#061428', '#0d2a4f')); datQ('#0a1f3d'); g.strokeStyle = 'rgba(56,189,248,.22)'; g.lineWidth = 3; for (let x = 0; x < WW; x += 120) P([[x, QN], [x, WH]], { w: 2, col: 'rgba(56,189,248,.2)' }); for (let i = 0; i < 4; i++) { const x = 220 + i * 560; R(x, 260, 260, 740, '#122645', 8); for (let r = 0; r < 10; r++) { R(x + 22, 300 + r * 66, 216, 40, '#0b182c', 4); E(x + 48, 320 + r * 66, 7, 7, r % 3 ? '#38bdf8' : '#22c55e', 0); } } E(1210, 490, 190, 190, 'rgba(56,189,248,.18)', 6); TT('AI LAB', 1210, 490, 68, { col: '#7dd3fc' }); },
  cua_hang_thoi_trang() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#faf4ef', '#efe2d6')); datQ('#d2c0b0'); R(780, 140, 860, 130, '#1f1b1a', 8); TT('NEW COLLECTION', 1210, 206, 58, { col: '#fff' }); for (const [x, c] of [[360, '#e0607a'], [520, '#3b7fb5'], [680, '#f5b82e'], [1580, '#2f8f6b'], [1740, '#8d5a86'], [1900, '#1f1b1a']]) { P([[x, 420], [x + 110, 420]], { w: 9 }); P([[x + 55, 420], [x + 55, 470]], { w: 5 }); R(x + 10, 470, 90, 240, c, 6); } R(940, 860, 540, 230, '#d9c5b2', 9); },
  bai_bien_hoang_hon() { FR(0, 0, WW, 680, grad(0, 0, 0, 680, '#4f46e5', '#fb923c')); E(1210, 620, 170, 170, '#fef08a', 0); FR(0, 680, WW, 320, grad(0, 680, 0, 1000, '#f97316', '#0ea5e9')); for (let i = 0; i < 16; i++) P([[1040 + (i % 5) * 40, 710 + i * 18], [1360 - (i % 5) * 40, 710 + i * 18]], { w: 6, col: 'rgba(254,240,138,.6)' }); datQ('#f6d79b', 1000); P([[320, 1040], [260, 720], [220, 480]], { w: 28, col: '#78350f' }); for (const a of [-130, -50, 40, 120]) P([[220, 480], [220 + a, 430 + Math.abs(a) * .45]], { w: 22, col: '#15803d' }); },
  phong_livestream() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#2b1846', '#4a216b')); datQ('#231636'); R(380, 220, 1660, 520, '#1e1033', 10); for (let i = 0; i < 5; i++) { R(460 + i * 310, 320, 220, 340, '#3a1f5c', 8); E(570 + i * 310, 430, 60, 60, ['#ec4899', '#38bdf8', '#facc15', '#4ade80', '#fb923c'][i], 6); } R(880, 820, 660, 270, '#ec4899', 10); TT('LIVE SALE -50%', 1210, 920, 66, { col: '#fff' }); E(1210, 440, 120, 120, 'rgba(255,255,255,.15)', 12); },
  truong_quay_thoi_su() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#0f2557', '#1e3a8a')); datQ('#0a1936'); R(300, 160, 1820, 520, '#0b1e44', 10); for (let i = 0; i < 8; i++) P([[320 + i * 240, 220], [320 + i * 240, 620]], { w: 4, col: 'rgba(56,189,248,.22)' }); R(760, 210, 900, 130, '#dc2626', 8); TT('BREAKING NEWS', 1210, 276, 68, { col: '#fff' }); R(580, 820, 1260, 270, '#f8fafc', 10); R(620, 860, 1180, 46, '#2563eb', 4); },
  toa_an() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#5c3a21', '#7c4f2d')); datQ('#4a2d18'); for (const x of [360, 740, 1680, 2060]) R(x, 120, 90, 970, '#4a2c16', 8); R(760, 640, 900, 450, '#3e2311', 10); R(820, 590, 780, 58, '#8a5a34', 8); E(1210, 320, 110, 110, '#fbbf24', 8); TT('⚖', 1210, 324, 92, { col: '#3e2311' }); },
  phong_kham_nha_khoa() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#ecfeff', '#cffafe')); datQ('#94a3b8'); cuaSo(320, 200, 480, 420, 'ngay'); R(980, 260, 460, 180, '#fff', 8); TT('PHÒNG KHÁM', 1210, 350, 52, { col: '#0284c7' }); R(1580, 780, 540, 160, '#0ea5e9', 10); R(1580, 720, 160, 80, '#fff', 7); R(1760, 940, 180, 150, '#475569', 6); },
  showroom_oto() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#e2e8f0', '#cbd5e1')); datQ('#334155'); for (const x of [520, 1210, 1900]) R(x - 170, 90, 340, 28, '#fff', 6); R(820, 220, 780, 110, '#0f172a', 8); TT('LUXURY MOTORS', 1210, 276, 56, { col: '#fde047' }); P([[560, 930], [640, 760], [1080, 720], [1360, 720], [1640, 820], [1780, 930]], { close: 1, fill: '#dc2626', w: 9 }); E(760, 950, 84, 84, '#111', 8); E(1560, 950, 84, 84, '#111', 8); },
  khu_du_lich_nui() { FR(0, 0, WW, 720, grad(0, 0, 0, 720, '#38bdf8', '#fde68a')); E(1820, 260, 100, 100, '#fef08a', 0); P([[0, 780], [480, 420], [960, 740], [1480, 380], [2020, 700], [WW, 540], [WW, QN], [0, QN]], { close: 1, fill: '#065f46', w: 0 }); for (let i = 0; i < 12; i++) { const x = 90 + i * 205; P([[x, QN], [x - 55, QN], [x, QN - 220 - (i % 3) * 60], [x + 55, QN]], { close: 1, fill: '#064e3b', w: 0 }); } datQ('#65a30d'); },
  san_bong_da() { FR(0, 0, WW, 620, grad(0, 0, 0, 620, '#0284c7', '#bae6fd')); R(0, 560, WW, 220, '#1e293b', 0); for (let i = 0; i < 28; i++) E(40 + i * 86, 620 + (i % 3) * 32, 16, 16, [RED, YEL, '#fff', '#38bdf8'][i % 4], 0); datQ('#15803d', 780); for (let i = 0; i < 8; i++) if (i % 2 === 0) FR(i * 310, 780, 310, WH - 780, '#16a34a'); P([[980, 780], [1440, 780]], { w: 12, col: '#fff' }); P([[980, 780], [980, 630], [1440, 630], [1440, 780]], { w: 10, col: '#fff' }); },
  nha_sach_hien_dai() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f5ebe0', '#e3d5ca')); datQ('#8d6e63'); for (const x of [240, 760, 1460, 1980]) { R(x, 220, 360, 870, '#5d4037', 8); for (let r = 0; r < 4; r++) for (let k = 0; k < 6; k++) R(x + 20 + k * 53, 280 + r * 185, 42, 130, ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6'][(r + k) % 5], 3); } },
  phong_nhac() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#1f1633', '#3b1f5e')); datQ('#171026'); for (let i = 0; i < 14; i++) R(120 + i * 160, 160, 110, 480, i % 2 ? '#2b1b47' : '#311e52', 6); R(860, 720, 700, 120, '#111', 8); for (let i = 0; i < 18; i++) FR(880 + i * 36, 740, 28, 84, '#fff'); P([[420, 780], [420, 1080]], { w: 12, col: '#94a3b8' }); E(420, 760, 36, 48, '#cbd5e1', 5); },
  khu_cong_nghe_cao() { FR(0, 0, WW, 760, grad(0, 0, 0, 760, '#020617', '#0e7490')); for (let i = 0; i < 18; i++) { const x = i * 140, h = 240 + ((i * 97) % 420); R(x, 820 - h, 120, h, '#0f172a', 4); for (let r = 0; r < 6; r++) FR(x + 22, 850 - h + r * 52, 76, 12, (i + r) % 2 ? '#38bdf8' : '#22c55e'); } datQ('#0f172a', 820); for (let x = 0; x < WW; x += 140) P([[x, 820], [x - 80, WH]], { w: 3, col: 'rgba(56,189,248,.28)' }); },
  can_ho_penthouse() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#0f172a', '#1e293b')); R(220, 140, 1980, 680, '#0b1530', 10); E(1820, 270, 64, 64, '#fef08a', 0); for (let i = 0; i < 16; i++) { const h = 120 + (i * 67) % 260; FR(240 + i * 122, 820 - h, 96, h, '#1e293b'); for (let r = 0; r < 4; r++) FR(260 + i * 122, 840 - h + r * 36, 20, 14, '#fde68a'); } datQ('#334155'); R(680, 820, 1060, 210, '#f1f5f9', 14); R(740, 760, 220, 90, '#38bdf8', 8); R(1460, 760, 220, 90, '#38bdf8', 8); },
  van_phong_dem() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#0f172a', '#1e293b')); R(260, 130, 1900, 620, '#091124', 10); for (let i = 0; i < 14; i++) { const h = 140 + (i * 83) % 280; FR(280 + i * 135, 750 - h, 110, h, '#1e293b'); for (let r = 0; r < 5; r++) FR(296 + i * 135, 720 - h + r * 42, 22, 16, (i + r) % 2 ? '#fde68a' : '#38bdf8'); } datQ('#1e293b'); R(220, 800, 480, 220, '#334155', 7); R(1720, 800, 480, 220, '#334155', 7); R(360, 660, 190, 120, '#0f172a', 7); R(376, 676, 158, 88, '#38bdf8', 4); R(1860, 660, 190, 120, '#0f172a', 7); R(1876, 676, 158, 88, '#fde047', 4); },
  van_phong_open_space() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f8fafc', '#e2e8f0')); R(760, 170, 900, 430, '#fff', 10); for (let c = 0; c < 3; c++) for (let r = 0; r < 3; r++) R(800 + c * 290 + (r % 2) * 100, 220 + r * 115, 92, 68, ['#f87171', '#fbbf24', '#34d399', '#60a5fa'][(c + r) % 4], 4); datQ('#cbd5e1'); R(120, 810, 500, 44, '#e2e8f0', 7); R(1800, 810, 500, 44, '#e2e8f0', 7); R(260, 680, 180, 120, '#1e293b', 6); R(1980, 680, 180, 120, '#1e293b', 6); },
  van_phong_hanh_lang() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#e2e8f0', '#cbd5e1')); R(820, 240, 360, 840, '#94a3b8', 8); R(1240, 240, 360, 840, '#94a3b8', 8); R(940, 165, 120, 44, '#0f172a', 4); R(1360, 165, 120, 44, '#0f172a', 4); R(120, 220, 500, 760, '#bae6fd', 7); R(1800, 220, 500, 760, '#bae6fd', 7); datQ('#e5e7eb'); },
  van_phong_le_tan() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f8f5f0', '#e7dfd3')); R(540, 110, 1340, 680, '#6b4423', 8); for (let x = 590; x < 1850; x += 65) FR(x, 120, 28, 660, '#8d5b34'); E(1210, 360, 96, 96, '#1e293b', 8); R(740, 760, 940, 320, '#f1f5f9', 8); R(710, 730, 1000, 40, '#d4a373', 6); datQ('#ede8e0'); },
  van_phong_pantry() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#fffbeb', '#fef3c7')); cuaSo(140, 160, 480, 480, 'ngay'); R(780, 190, 860, 190, '#6b9080', 7); R(780, 730, 860, 350, '#6b9080', 7); R(920, 560, 160, 170, '#334155', 6); R(1800, 260, 400, 820, '#a4c3b2', 8); datQ('#e6ccb2'); },
  van_phong_ban_cong() { FR(0, 0, WW, 840, grad(0, 0, 0, 840, '#2563eb', '#fb923c')); E(1210, 580, 120, 120, '#fef08a', 0); for (let bx = 0; bx < WW; bx += 140) FR(bx, 840 - 150 - (bx * 3) % 240, 118, 150 + (bx * 3) % 240, '#334155'); FR(0, 740, WW, 22, '#1e293b'); datQ('#c4a484', 990); },
  phong_hop_kinh() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#e0f2fe', '#f8fafc')); R(140, 140, 2140, 740, 'rgba(186,230,253,.5)', 9); R(820, 220, 780, 430, '#0f172a', 10); R(850, 250, 720, 370, '#fff', 4); E(1060, 435, 100, 100, '#3b82f6', 0); R(1230, 330, 260, 36, '#3b82f6', 3); R(1230, 395, 210, 36, '#10b981', 3); R(1230, 460, 160, 36, '#f59e0b', 3); datQ('#cbd5e1'); },
  phong_hop_hoi_dong() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#1e293b', '#0f172a')); R(580, 170, 1260, 520, '#020617', 12); P([[700, 540], [960, 460], [1220, 500], [1500, 320], [1740, 250]], { w: 10, col: '#22c55e' }); R(680, 72, 1060, 24, '#fde68a', 4); datQ('#334155'); },
  phong_hop_nho() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#e0f2fe', '#bae6fd')); R(840, 190, 740, 440, '#fffdf5', 9); FR(900, 260, 260, 32, '#0284c7'); FR(900, 330, 460, 22, '#94a3b8'); FR(900, 385, 380, 22, '#94a3b8'); cuaSo(140, 180, 460, 480, 'ngay'); R(1820, 240, 420, 820, '#8d6e63', 7); datQ('#e8d5bd'); },
  cafe_cua_so_mua() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#2c221e', '#443229')); R(220, 120, 1980, 660, '#1e3a5f', 12); g.strokeStyle = 'rgba(224,242,254,.5)'; g.lineWidth = 4; for (let i = 0; i < 40; i++) P([[260 + (i * 113) % 1900, 140 + (i * 97) % 560], [246 + (i * 113) % 1900, 190 + (i * 97) % 560]], { w: 4, col: 'rgba(224,242,254,.5)' }); for (const lx of [580, 1210, 1840]) { P([[lx, 0], [lx, 180]], { w: 5 }); E(lx, 200, 44, 24, '#fbbf24', 5); } datQ('#6b4730'); },
  cafe_san_vuon() { FR(0, 0, WW, 820, grad(0, 0, 0, 820, '#38bdf8', '#fef9c3')); R(0, 620, WW, 400, '#e6ccb2', 6); for (let bx = 120; bx < WW; bx += 240) E(bx, 620, 92, 86, '#2d7a47', 6); for (let i = 1; i < 12; i++) E(i * 200, 150 + Math.sin(i * .6) * 44, 14, 14, '#fef08a', 0); datQ('#c9b79c'); },
  cafe_quay_bar() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#44322a', '#2c1e18')); R(360, 290, 1700, 24, '#a47148', 5); R(360, 450, 1700, 24, '#a47148', 5); R(300, 720, 1820, 360, '#6c4830', 8); R(270, 686, 1880, 40, '#ddb892', 6); R(780, 510, 280, 176, '#94a3b8', 6); R(1460, 520, 380, 166, '#bae6fd', 6); datQ('#9c6644'); },
  hanh_lang_benh_vien_dem() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#cbd5e1', '#94a3b8')); FR(0, 660, WW, 420, '#0f766e'); R(860, 240, 700, 840, '#475569', 8); R(1060, 150, 300, 54, '#dc2626', 5); R(180, 280, 360, 760, '#e2e8f0', 7); R(1880, 280, 360, 760, '#e2e8f0', 7); datQ('#cbd5e1'); },
  phong_kham_bac_si() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f0fdfa', '#ccfbf1')); R(860, 210, 700, 400, '#e0f2fe', 9); FR(920, 250, 260, 320, '#0f172a'); FR(1240, 250, 260, 320, '#0f172a'); R(1345, 380, 50, 16, '#ef4444', 0); R(1362, 363, 16, 50, '#ef4444', 0); R(120, 230, 420, 790, '#f8fafc', 7); cuaSo(1860, 180, 420, 440, 'ngay'); datQ('#e2e8f0'); },
  chung_cu_hien_dai() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f8f6f2', '#eae3d8')); cuaSo(140, 150, 720, 620, 'ngay'); R(1140, 250, 780, 410, '#0f172a', 10); FR(1168, 278, 724, 354, '#38bdf8'); R(1060, 820, 940, 210, '#8d6e63', 7); datQ('#dfc5a8'); },
  phong_bep_hien_dai() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#f8fafc', '#e2e8f0')); R(220, 150, 620, 240, '#fff', 7); R(1580, 150, 620, 240, '#fff', 7); R(940, 340, 540, 64, '#94a3b8', 6); R(220, 720, 1980, 360, '#d4a373', 7); R(200, 686, 2020, 40, '#fff', 6); datQ('#f1f5f9'); },
  phong_lam_viec_tai_nha() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#1e293b', '#0f172a')); cuaSo(140, 160, 520, 480, 'dem'); R(800, 770, 820, 260, '#78350f', 7); R(860, 540, 310, 190, '#020617', 7); FR(876, 556, 278, 158, '#38bdf8'); R(1240, 540, 310, 190, '#020617', 7); FR(1256, 556, 278, 158, '#4ade80'); E(1080, 250, 42, 42, '#a855f7', 5); E(1210, 250, 42, 42, '#38bdf8', 5); E(1340, 250, 42, 42, '#ec4899', 5); datQ('#334155'); },
  trong_xe_hoi() { FR(0, 0, WW, WH, '#0f172a'); R(140, 120, 2140, 620, '#1e293b', 16); E(620, 410, 48, 48, '#fbbf24', 0); E(1210, 450, 62, 62, '#fde047', 0); E(1760, 420, 52, 52, '#38bdf8', 0); R(220, 660, 340, 400, '#27272a', 8); R(1860, 660, 340, 400, '#27272a', 8); datQ('#18181b'); },
  hem_nho_dem() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#020617', '#1e293b')); R(0, 80, 560, 980, '#334155', 8); R(1860, 80, 560, 980, '#273449', 8); R(160, 280, 90, 120, '#fde68a', 5); R(1980, 320, 90, 120, '#fde68a', 5); P([[640, 160], [640, 1080]], { w: 12, col: '#64748b' }); R(600, 150, 90, 34, '#fef08a', 4); datQ('#1e293b'); },
  phong_tham_van() { FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#374151', '#1f2937')); R(660, 210, 1100, 460, '#111827', 12); P([[1210, 0], [1210, 170]], { w: 8 }); E(1210, 195, 58, 28, '#fef08a', 5); R(860, 790, 700, 260, '#4b5563', 7); datQ('#374151'); },
  // 7 bối cảnh hoạt hình giải thích sáng tạo (phong cách hoat_hinh_moi.mp4)
  khoang_may_bay() {
    FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#e2eef8', '#c7dcf0'));
    // trần hộc hành lý phối cảnh 1 điểm tụ
    P([[0, 0], [WW, 0], [1760, 290], [660, 290]], { close: 1, fill: '#f8fafc', w: 6 });
    P([[0, 165], [660, 290], [660, 430], [0, 390]], { close: 1, fill: '#dbeafe', w: 6 });
    P([[WW, 165], [1760, 290], [1760, 430], [WW, 390]], { close: 1, fill: '#dbeafe', w: 6 });
    for (let i = 0; i < 4; i++) {
      const lx = 120 + i * 165, ly = 190 + i * 32;
      P([[lx, ly], [lx + 10, ly + 170]], { w: 4, col: '#94a3b8' });
      const rx = WW - lx;
      P([[rx, ly], [rx - 10, ly + 170]], { w: 4, col: '#94a3b8' });
    }
    // cửa sổ bầu dục xanh sáng có mây trôi
    for (let i = 0; i < 4; i++) {
      const wxL = 130 + i * 145, wy = 470 + i * 18, rw = 52 - i * 6, rh = 82 - i * 10;
      E(wxL, wy, rw + 12, rh + 12, '#cbd5e1', 5);
      E(wxL, wy, rw, rh, '#38bdf8', 5);
      E(wxL + 8, wy + 18, rw * .6, rh * .22, '#e0f2fe', 0);
      const wxR = WW - wxL;
      E(wxR, wy, rw + 12, rh + 12, '#cbd5e1', 5);
      E(wxR, wy, rw, rh, '#38bdf8', 5);
      E(wxR - 8, wy + 18, rw * .6, rh * .22, '#e0f2fe', 0);
    }
    // vách cuối khoang & màn hình thông báo
    R(660, 290, 1100, 740, '#e2e8f0', 8);
    R(950, 355, 520, 96, '#0f172a', 8);
    TX('CHUYẾN BAY · WI-FI ON', 1210, 405, 38, { w: 800, col: '#4ade80' });
    // cục phát Wi-Fi cute gắn trần
    R(1090, 128, 240, 82, '#f8fafc', 7);
    P([[1135, 128], [1110, 56]], { w: 9, col: '#475569' });
    P([[1285, 128], [1310, 56]], { w: 9, col: '#475569' });
    E(1155, 168, 12, 12, '#22c55e', 0); E(1200, 168, 12, 12, '#22c55e', 0); E(1245, 168, 12, 12, '#38bdf8', 0);
    g.strokeStyle = 'rgba(34,197,94,.65)'; g.lineWidth = 7;
    for (let r = 1; r <= 3; r++) { g.beginPath(); g.arc(1210, 232, r * 38, Math.PI * .2, Math.PI * .8); g.stroke(); }
    // sàn & thảm lối đi phối cảnh
    FR(0, QN - 60, WW, WH - QN + 60, '#cbd5e1');
    P([[660, QN - 60], [1760, QN - 60], [WW - 240, WH], [240, WH]], { close: 1, fill: '#1e3a8a', w: 7 });
    P([[1010, QN - 60], [1410, QN - 60], [1560, WH], [860, WH]], { close: 1, fill: '#2563eb', w: 5 });
    // hai hàng ghế xanh hai bên
    for (let row = 0; row < 3; row++) {
      const sy = 760 + row * 115, sh = 175 + row * 38, sw = 185 + row * 26;
      for (const side of [-1, 1]) {
        const bx = side < 0 ? (470 - row * 145) : (WW - 470 + row * 145 - sw);
        R(bx, sy, sw, sh, '#1d4ed8', 8);
        R(bx + 18, sy - 22, sw - 36, 46, '#f8fafc', 6);
        R(bx + 8, sy + sh - 46, sw - 16, 42, '#1e40af', 6);
      }
    }
  },
  buong_lai() {
    FR(0, 0, WW, WH, '#1e293b');
    // kính chắn gió bầu trời trên mây
    P([[180, 120], [2240, 120], [2020, 620], [400, 620]], { close: 1, fill: grad(0, 120, 0, 620, '#0284c7', '#bae6fd'), w: 12 });
    mayQ(560, 420, 1.0); mayQ(1560, 360, 1.25); mayQ(1040, 500, .85);
    P([[1210, 120], [1210, 620]], { w: 16, col: '#334155' });
    P([[720, 120], [640, 620]], { w: 12, col: '#334155' });
    P([[1700, 120], [1780, 620]], { w: 12, col: '#334155' });
    // bảng công tắc trên trần
    R(660, 0, 1100, 115, '#334155', 8);
    for (let i = 0; i < 12; i++) E(740 + i * 82, 58, 12, 12, ['#4ade80', '#facc15', '#38bdf8', '#f87171'][i % 4], 3);
    // táp-lô điều khiển phát sáng
    P([[120, 620], [2300, 620], [2420, 1020], [0, 1020]], { close: 1, fill: '#334155', w: 10 });
    for (let i = 0; i < 5; i++) {
      const sx = 280 + i * 380;
      R(sx, 675, 290, 185, '#0f172a', 8);
      if (i === 2) {
        TX('ALT 10.000m', sx + 145, 745, 32, { w: 800, col: '#4ade80' });
        TX('TÍN HIỆU: ỔN', sx + 145, 800, 28, { w: 700, col: '#38bdf8' });
      } else {
        for (let b = 0; b < 4; b++) FR(sx + 28 + b * 62, 710, 44, 108 - ((i * 29 + b * 19) % 58), ['#22c55e', '#38bdf8', '#facc15', '#f97316'][(i + b) % 4]);
      }
    }
    for (let i = 0; i < 18; i++) E(260 + i * 112, 915, 16, 16, ['#22c55e', '#facc15', '#ef4444', '#38bdf8'][i % 4], 4);
    datQ('#0f172a', 1020);
    // cần lái phi công
    for (const cx of [700, 1720]) {
      P([[cx, 1020], [cx, 845]], { w: 22, col: '#0f172a' });
      P([[cx - 75, 845], [cx - 48, 795], [cx + 48, 795], [cx + 75, 845]], { w: 18, col: '#1e293b' });
    }
  },
  vu_tru() {
    FR(0, 0, WW, WH, grad(0, 0, 0, WH, '#020617', '#0f172a', '#1e3a8a'));
    // sao lấp lánh
    for (let i = 0; i < 95; i++) {
      const sx = (i * 263 + 80) % WW, sy = (i * 151 + 40) % 920, r = (i % 5 === 0) ? 5 : (i % 3 === 0 ? 3.5 : 2);
      g.globalAlpha = 0.45 + (i % 4) * 0.14;
      E(sx, sy, r, r, i % 7 === 0 ? '#fde047' : '#ffffff', 0);
    }
    g.globalAlpha = 1;
    // mặt trăng vàng
    E(420, 260, 105, 105, '#fef08a', 0);
    E(385, 232, 18, 18, 'rgba(202,138,4,.28)', 0);
    E(455, 295, 24, 24, 'rgba(202,138,4,.24)', 0);
    // vòm Trái Đất cong xanh-lục ở đáy
    g.save();
    g.beginPath(); g.arc(1210, 2380, 1520, Math.PI * 1.15, Math.PI * 1.85); g.fillStyle = '#0284c7'; g.fill();
    g.lineWidth = 18; g.strokeStyle = 'rgba(125,211,252,.55)'; g.stroke();
    E(920, 990, 260, 110, '#22c55e', 0);
    E(1490, 1040, 210, 95, '#16a34a', 0);
    E(1210, 950, 160, 62, '#ffffff', 0);
    g.restore();
    // vệ tinh cute giữa không gian
    g.save(); g.translate(1520, 360); g.rotate(-0.22);
    R(-230, -36, 150, 72, '#1d4ed8', 6); R(80, -36, 150, 72, '#1d4ed8', 6);
    for (let x = -180; x <= -110; x += 35) P([[x, -36], [x, 36]], { w: 3, col: '#93c5fd' });
    for (let x = 110; x <= 180; x += 35) P([[x, -36], [x, 36]], { w: 3, col: '#93c5fd' });
    R(-80, -56, 160, 112, '#f8fafc', 8);
    E(-26, -6, 10, 10, INK, 0); E(26, -6, 10, 10, INK, 0);
    P([[-18, 22], [0, 34], [18, 22]], { w: 5, col: INK });
    P([[0, 56], [0, 104]], { w: 10, col: '#94a3b8' });
    E(0, 110, 28, 16, '#facc15', 5);
    g.strokeStyle = 'rgba(74,222,128,.7)'; g.lineWidth = 6;
    for (let r = 1; r <= 3; r++) { g.beginPath(); g.arc(0, 128, r * 36, Math.PI * .22, Math.PI * .78); g.stroke(); }
    g.restore();
  },
  may_bay_cat_lop() {
    FR(0, 0, WW, WH, grad(0, 0, 0, WH, '#0284c7', '#7dd3fc', '#e0f2fe'));
    mayQ(220, 240, 1.3); mayQ(1620, 210, 1.5); mayQ(780, 920, 1.9); mayQ(1480, 980, 2.2); mayQ(140, 990, 1.7);
    // thân máy bay lớn ngang khung nhìn mặt cắt X-quang
    g.save(); g.translate(1210, 580);
    // sóng ăng-ten xanh trên nóc máy bay
    g.strokeStyle = '#22c55e'; g.lineWidth = 10;
    for (let r = 1; r <= 4; r++) { g.beginPath(); g.arc(-80, -170, r * 54, Math.PI * 1.18, Math.PI * 1.82); g.stroke(); }
    R(-122, -162, 84, 34, '#16a34a', 6);
    // đuôi & cánh
    P([[-640, -12], [-860, -240], [-740, -240], [-480, -100]], { close: 1, fill: '#ef4444', w: 9 });
    P([[-40, 92], [-220, 270], [-40, 270], [220, 92]], { close: 1, fill: '#cbd5e1', w: 8 });
    // thân chính trắng viền đậm
    P([[-720, -100], [640, -100], [820, 0], [660, 118], [-640, 118]], { close: 1, fill: '#f8fafc', w: 10 });
    // khoang mặt cắt thấy ghế & hành khách vui vẻ
    R(-520, -68, 980, 146, '#dbeafe', 7);
    for (let i = 0; i < 8; i++) {
      const px = -450 + i * 122;
      R(px - 26, -12, 52, 72, '#1d4ed8', 5);
      E(px, -30, 20, 20, ['#facc15', '#f472b6', '#38bdf8', '#fb923c'][i % 4], 4);
    }
    // kính buồng lái
    P([[615, -72], [750, -10], [645, 0]], { close: 1, fill: '#0f172a', w: 6 });
    g.restore();
    FR(0, QN, WW, WH - QN, 'rgba(255,255,255,.35)');
  },
  tram_phat_song() {
    FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#38bdf8', '#bae6fd', '#fef9c3'));
    E(1880, 210, 96, 96, '#fde047', 0);
    mayQ(320, 200, 1.1); mayQ(1240, 170, 1.3);
    // 2 lớp đồi xanh uốn lượn
    g.fillStyle = '#4ade80'; g.beginPath(); g.moveTo(0, 790); g.quadraticCurveTo(600, 620, 1240, 780); g.quadraticCurveTo(1850, 620, WW, 790); g.lineTo(WW, WH); g.lineTo(0, WH); g.fill();
    g.fillStyle = '#22c55e'; g.beginPath(); g.moveTo(0, 920); g.quadraticCurveTo(720, 810, 1480, 930); g.quadraticCurveTo(2050, 820, WW, 920); g.lineTo(WW, WH); g.lineTo(0, WH); g.fill();
    // đường đất uốn lượn
    P([[0, 1080], [620, 980], [1280, 1090], [1920, 990], [WW, 1060]], { w: 72, col: '#fde68a' });
    // 4 trạm phát sóng cute có vòng sóng tỏa rộng
    for (const [tx, ty, ts] of [[380, 820, .86], [960, 760, 1.0], [1560, 790, .92], [2060, 840, .82]]) {
      g.save(); g.translate(tx, ty); g.scale(ts, ts);
      g.strokeStyle = 'rgba(249,115,22,.65)'; g.lineWidth = 7;
      for (let r = 1; r <= 3; r++) { g.beginPath(); g.arc(0, -330, r * 48, 0, Math.PI * 2); g.stroke(); }
      P([[-54, 0], [0, -300], [54, 0]], { w: 12, col: '#475569' });
      P([[-40, -90], [40, -90]], { w: 8, col: '#475569' });
      P([[-28, -180], [28, -180]], { w: 8, col: '#475569' });
      E(0, -330, 32, 32, '#f97316', 6);
      E(-10, -334, 4.5, 4.5, '#fff', 0); E(10, -334, 4.5, 4.5, '#fff', 0);
      P([[-8, -320], [0, -314], [8, -320]], { w: 4, col: '#fff' });
      g.restore();
    }
  },
  xom_nha_cua_so() {
    FR(0, 0, WW, WH, grad(0, 0, 0, QN, '#bae6fd', '#fef3c7'));
    mayQ(320, 170, 1.0); mayQ(1560, 150, 1.25);
    const cols = ['#fde68a', '#fbcfe8', '#a7f3d0', '#fed7aa', '#bfdbfe', '#ddd6fe'];
    const roofs = ['#ea580c', '#db2777', '#059669', '#d97706', '#2563eb', '#7c3aed'];
    for (let i = 0; i < 6; i++) {
      const x = 60 + i * 388, h = 590 + (i % 3) * 90, y = QN - h;
      R(x, y, 360, h, cols[i], 8);
      P([[x - 20, y + 6], [x + 180, y - 92], [x + 380, y + 6]], { close: 1, fill: roofs[i], w: 8 });
      for (let r = 0; r < 2; r++) {
        for (let c = 0; c < 2; c++) {
          const wx = x + 46 + c * 158, wy = y + 72 + r * 175;
          R(wx, wy, 108, 118, '#fef9c3', 7);
          R(wx - 6, wy + 110, 120, 16, roofs[i], 4);
          if ((i + r + c) % 2 === 0) { E(wx + 54, wy + 68, 26, 26, '#fffaf0', 5); E(wx + 44, wy + 64, 4, 4, INK, 0); E(wx + 64, wy + 64, 4, 4, INK, 0); }
        }
      }
      R(x + 132, QN - 170, 96, 170, '#78350f', 7);
    }
    datQ('#cbd5e1');
  },
  nen_tia_sang() {
    FR(0, 0, WW, WH, '#1d4ed8');
    const cx = WW / 2, cy = WH * 0.48, rays = 24;
    for (let i = 0; i < rays; i++) {
      if (i % 2 !== 0) continue;
      const a0 = i / rays * Math.PI * 2, a1 = (i + 1) / rays * Math.PI * 2;
      g.fillStyle = '#3b82f6';
      g.beginPath(); g.moveTo(cx, cy);
      g.lineTo(cx + Math.cos(a0) * 1900, cy + Math.sin(a0) * 1900);
      g.lineTo(cx + Math.cos(a1) * 1900, cy + Math.sin(a1) * 1900);
      g.closePath(); g.fill();
    }
    const rg = g.createRadialGradient(cx, cy, 40, cx, cy, 900);
    rg.addColorStop(0, 'rgba(255,255,255,.32)');
    rg.addColorStop(1, 'rgba(29,78,216,0)');
    g.fillStyle = rg; g.fillRect(0, 0, WW, WH);
    // chấm halftone trang trí 4 góc
    g.fillStyle = 'rgba(254,240,138,.22)';
    for (let r = 0; r < 6; r++) for (let c = 0; c < 14; c++) {
      const rr = Math.max(3, 12 - r * 1.6);
      E(60 + c * 170, 50 + r * 52, rr, rr, 'rgba(254,240,138,.18)', 0);
    }
  },
};
const NHA = (x, w, h, c) => { R(x, QN - h, w, h, c, 8); for (let r = 0; r < Math.floor((h - 60) / 105); r++) for (let i = 0; i < Math.floor(w / 100); i++) FR(x + 34 + i * 96, QN - h + 44 + r * 105, 46, 56, (i * 5 + r * 3 + x) % 4 == 0 ? '#f5cf6a' : '#4c5a8c'); };
/* ---------- ánh sáng: bóng tối dồn về góc, quầng sáng quanh đèn và cửa sổ ---------- */
let ANH_SANG = 1;
const AM = '255,214,150', LANH = '185,210,255', TRANG = '255,248,228';
const DEN = { // nguồn sáng của từng nền: [x, y, kiểu]. tran đèn trần, cua cửa sổ, ban đèn bàn, pho đèn đường, bien biển hiệu, den cửa nhà sáng đèn ban đêm
  phong_khach: [[1210, 165, 'tran'], [685, 410, 'cua']], phong_ngu: [[790, 410, 'cua'], [1630, 390, 'ban']], ky_tuc_xa: [[1455, 440, 'cua'], [1620, 840, 'ban']],
  xom_tro: [0, 1, 2, 3].map(i => [785 + i * 390, 745, 'den']), van_phong: [[1210, 185, 'bien'], [1210, 60, 'tran']], benh_vien: [[710, 400, 'cua']],
  xuong_dai_loan: [0, 1, 2, 3, 4, 5].map(i => [420 + i * 320, 160, 'tran']), xuong_nhat: [0, 1, 2, 3, 4, 5].map(i => [420 + i * 320, 160, 'tran']),
  bo_song: [[745, 430, 'pho']], quan_an: [[1210, 560, 'bien'], [1210, 470, 'tran']], nha_kho: [[1210, 180, 'tran']], cua_hang: [[630, 640, 'cua'], [1140, 760, 'bien']],
  lop_hoc: [[545, 410, 'cua']], bep_quan: [[1120, 240, 'tran']], san_bay: [[1210, 520, 'cua']], nha_que: [[1730, 918, 'den']], nha_que_tet: [[1730, 918, 'den']],
  pho_dai: [[746, 700, 'bien'], [1466, 660, 'bien'], [1816, 710, 'bien']], pho_viet: [[1536, 380, 'pho'], [90, 878, 'bien'], [660, 878, 'bien'], [1500, 878, 'bien'], [2070, 878, 'bien']],
  cho: [160, 580, 1000, 1420, 1840, 2260].map(x => [x, 720, 'bien']), cong_truong: [[1110, 90, 'den']], tra_da: [[600, 504, 'den']] };
const NGOAI = ['nha_que', 'nha_que_tet', 'lang_que', 'xom_tro', 'bo_song', 'quan_an', 'pho_dai', 'pho_viet', 'cho', 'cong_truong', 'tra_da'];
const quang = (x, y, r, c, a, sy = 1) => { g.save(); g.translate(x, y); g.scale(1, sy); const G = g.createRadialGradient(0, 0, 0, 0, 0, r); G.addColorStop(0, `rgba(${c},${a})`); G.addColorStop(.45, `rgba(${c},${a * .45})`); G.addColorStop(1, `rgba(${c},0)`); g.fillStyle = G; g.fillRect(-r, -r, r * 2, r * 2); g.restore(); };
const chum = (x, y, w0, w1, y1, c, a, lech = 0) => { const G = g.createLinearGradient(0, y, 0, y1); G.addColorStop(0, `rgba(${c},${a})`); G.addColorStop(1, `rgba(${c},0)`); g.fillStyle = G; g.beginPath(); g.moveTo(x - w0, y); g.lineTo(x + w0, y); g.lineTo(x + lech + w1, y1); g.lineTo(x + lech - w1, y1); g.fill(); };
function anhSangNen(id, q) { if (id === 'may_bay') return; const dem = q === 'dem', chieu = q === 'chieu', ngoai = NGOAI.includes(id); g.save();
  g.globalCompositeOperation = 'multiply'; // trần và mép tối hơn giữa phòng, nền nhà hơi tối về phía trước
  FR(0, 0, WW, WH, grad(0, 0, 0, WH, dem ? '#5d6696' : chieu ? '#e6b9a0' : ngoai ? '#f2f2f6' : '#cfc8dc', dem ? '#9aa0c8' : '#fbf6ef', '#ffffff', dem ? '#8f95bc' : '#ddd3c8'));
  if (dem && !ngoai) FR(0, 0, WW, WH, '#b6b9d4'); if (chieu) FR(0, 0, WW, WH, '#ffe3c4');
  g.globalCompositeOperation = 'screen'; if (!dem && ngoai) { quang(1790, 190, 260, '255,246,200', .75); quang(1790, 190, 900, '255,236,180', .35); }
  for (const [x, y, k] of DEN[id] || []) {
    if (k === 'tran') { quang(x, y + 20, 250, AM, dem ? .7 : .4); chum(x, y + 40, 60, 360, QN + 40, AM, dem ? .26 : .14); quang(x, QN + 60, 520, AM, dem ? .45 : .22, .2); }
    else if (k === 'cua') { if (dem) { quang(x, y, 300, LANH, .28); quang(x + 36, y - 66, 80, '255,250,215', .95); } else { quang(x, y, 380, chieu ? AM : TRANG, .45); chum(x, y + 140, 130, 260, QN + 70, chieu ? AM : TRANG, .22, 300); quang(x + 300, QN + 70, 460, chieu ? AM : TRANG, .3, .2); } }
    else if (k === 'ban') { quang(x, y, 260, AM, dem ? .85 : .35); quang(x, y + 40, 560, AM, dem ? .28 : .1); quang(x, QN + 40, 420, AM, dem ? .4 : .15, .22); }
    else if (k === 'pho') { quang(x, y, 300, AM, .65); chum(x, y + 20, 40, 300, QN + 40, AM, .3); quang(x, QN + 60, 420, AM, .45, .22); }
    else if (k === 'bien') quang(x, y, 440, AM, dem ? .45 : .18);
    else if (k === 'den' && dem) { quang(x, y, 230, AM, .7); quang(x, QN + 60, 300, AM, .35, .22); } }
  g.restore(); }
// tối dần ra mép khung (vẽ theo khung hình, đi theo máy quay)
function toiVien(dem) { const R0 = Math.hypot(QW, QH) / 2, G = g.createRadialGradient(QM, QH * .5, R0 * .42, QM, QH * .5, R0 * 1.02); G.addColorStop(0, 'rgba(24,18,36,0)'); G.addColorStop(1, `rgba(24,18,36,${dem ? .55 : .26})`); g.fillStyle = G; g.fillRect(0, 0, QW, QH); }
const khoaQ = (id, gio) => 'q:' + id + ':' + (gio || '');
function napQ(id, gio) { const k = khoaQ(id, gio); if (KHO[k]) return; const c = document.createElement('canvas'); c.width = WW; c.height = WH; const og = g; g = c.getContext('2d'); boil = 0; sd = 0; HALO = 0; const of = FT; FT = FTQ; const q = gio || (['ky_tuc_xa', 'pho_dai', 'quan_an', 'lang_que', 'cua_hang'].includes(id) ? '' : 'ngay'), N = NEN[id] || {}; if (NQ[id]) { NQ[id](q); if (ANH_SANG && id !== 'san_khau') anhSangNen(id, q); } else if (window.VP_SCENES && window.VP_SCENES.has(id)) { const cv = window.VP_SCENES.render(id, WW, WH); if (cv) g.drawImage(cv, 0, 0, WW, WH); } else if (N.tam && VE_TAM[N.tam[0]]) { FT = FTT; VE_TAM[N.tam[0]]({ ...(N.tam[1] || {}), ...(gio === 'dem' ? { troi: 'dem' } : {}) }); trangHong(); } else { const fk = NQ[N.gan] ? N.gan : 'nha_que'; NQ[fk](q); if (ANH_SANG && id !== 'san_khau') anhSangNen(fk, q); } FT = of; g = og; KHO[k] = { c }; }

/* ---------- cảnh ẩn dụ: biến ý thành hình ---------- */
const buocQ = ph => { const L = q => { const a = 30 * Math.sin(q), b = 52 * Math.max(0, Math.cos(q)); return [a, a - b - 4]; }, s = Math.sin(ph); return { l1: L(ph), l2: L(ph + Math.PI), dy: -Math.abs(Math.cos(ph)) * 7, aF: [-28 * s, -28 * s + 22], aB: [28 * s, 28 * s + 18], lean: 6 }; };
const khuyu = h => { const a = Math.acos(cl(1 - h / 150)) * 180 / Math.PI; return { hip: h, l1: [a + 6, -a + 2], l2: [-a - 6, a - 2] }; }; // gối chùng xuống h
function daQ(x, y, w, h, s, i, ng) { const n = 11, p = []; for (let k = 0; k < n; k++) { const a = k / n * Math.PI * 2, r = 1 + .09 * Math.sin(k * 5.3 + i * 2.1), c = Math.cos(a), d = Math.sin(a), X = Math.sign(c) * Math.pow(Math.abs(c), .62), Y = Math.sign(d) * Math.pow(Math.abs(d), .62); p.push([X * w / 2 * r, Y * h / 2 * (Math.abs(Y) > .6 ? 1 : r)]); } g.save(); g.translate(x, y); g.rotate(ng || 0); sd = 700 + i * 60; P(p, { close: 1, fill: ['#d9d2c3', '#cbbfa8', '#e3ddd0'][i % 3], w: 10 }); for (const v of [[[-.36, -.22], [-.26, -.34], [-.12, -.3]], [[.3, .3], [.38, .14]], [[-.4, .2], [-.33, .32]]]) P(v.map(q => [q[0] * w, q[1] * h]), { w: 5, col: '#8b8272' }); const S = s.toUpperCase(); TT(S, 0, 4, coVua(S, Math.min(66, h * .5), w - 64, 800, FTT), { col: RED }); g.restore(); }
function buiQ(t0, x, y, r) { const u = (T - t0) / .7; if (u < 0 || u > 1) return; for (let i = 0; i < 12; i++) { const h = i % 2 ? 1 : -1, a = .2 + (i * .37) % .9, v = 120 + (i * 53) % 190; g.globalAlpha = 1 - u; E(x + h * (r * .4 + Math.cos(a) * v * ez(u)), y - Math.sin(a) * v * .8 * ez(u) + 130 * u * u, 13 * (1 - u * .5), 12 * (1 - u * .5), '#cbbfa8', 5); } g.globalAlpha = 1; }
function phaoGiay(t0, x, y) { const u = T - t0; if (u < 0 || u > 4) return; for (let i = 0; i < 46; i++) { const a = i * 2.4, v = 380 + (i * 61) % 520; g.save(); g.translate(x + Math.cos(a) * v * Math.min(1.1, u * 1.2), y + Math.sin(a) * v * .7 * Math.min(1, u * 1.5) + 260 * u * u); g.rotate(u * 6 + i); FR(-11, -7, 22, 14, [RED, YEL, BLUE, '#57b0a0', '#f08fa6'][i % 5]); g.restore(); } }
const MUNG = () => ({ aF: [108 + s_(14) * 8, 158 + s_(14) * 14], aB: [-108 - s_(14) * 8, -158 - s_(14) * 14] });
const dungQ = (x, y, s, o) => { g.save(); g.translate(x, y); g.scale(s, s); sd = 200; nguoiQ({ noi: 0, ph: 0, f: 1, ...o, p: { ...GOC, ...o.p } }); g.restore(); };
const doHD = B => { const n = Math.max(1, B.d.length), mayH = NG ? 128 : 176, day = QH - (NG ? 18 : 30), mieng = day - mayH, w = NG ? 900 : 690, x0 = NG ? 120 : 36, gc = B.ghichu ? 40 : 0, dau = (B.ten ? (NG ? 80 : 96) : 30) + gc, rh = Math.min(NG ? 116 : 128, (mieng - 26 - dau - 18) / n); return { n, mayH, day, mieng, w, x0, cx: x0 + w / 2, gc, dau, rh, dem: i => dau + rh * i + 18, px: NG ? 1470 : 902, ps: NG ? 1.28 : 1.22 }; };
/* ---------- máy quay cho khung giải thích ----------
   Cùng nhịp với video vẽ tay: lao vào nhanh rồi hãm êm, trôi nhẹ khi đứng, hết ý thì lùi ra toàn cảnh.
   mocQuay: danh sách mốc [giây, nhìn vào đâu, dòng nào]; camKhung: đổi thành vị trí máy quay ở giây t. */
function mocQuay(B) { if (B.quay) return B.quay; const K = [[B.t0 - 1, 'toan']], het = B.het || 1e9, su = [...B.moc.filter(x => x != null), ...B.dau.map(d => d.t), het].sort((a, b) => a - b), sau = m => su.find(x => x > m + .01) || het, hd = B.kieu === 'hoadon', them = (t, v, i) => { const c = K[K.length - 1]; if (c[1] !== v || c[2] !== i) K.push([t, v, i]); };
  if (['hoadon', 'bang', 'ds', 'sosanh', 'moc', 'cot'].includes(B.kieu)) { B.d.forEach((r, i) => { const m = B.moc[i]; if (m == null) return; const ho = sau(m) - m;
      if (hd && r.dam) { them(m - .1, 'toan'); if (ho > 2.4) them(m + 1.15, 'dong', i); } else if (hd && B.tre && B.tre.i === i) { them(m - .08, 'dong', i); them(m + B.tre.d - .1, 'mat'); } else if (hd && i === 0 && !doSo(r.b)) { if (ho > 2) them(m + 1.1, 'mat'); }
      else if (B.kieu === 'cot') { if (i === B.d.length - 1 && ho > 1.5) them(m + .35, 'dong', i); } else if (B.kieu === 'sosanh' && i === 0) them(m, 'toan'); else if (ho >= .9) { them(m - .08, 'dong', i); if (r.dam && ho > 2.2) them(m + 1.5, 'toan'); } else them(m - .08, 'toan'); });
    B.dau.forEach(d => them(d.t - .02, 'dau')); } K.sort((a, b) => a[0] - b[0]); return B.quay = K; }
function choQuay(B, v, i) { let z = 1, x = QM, y = QH / 2; if (v === 'dau') { z = 1.07; if (B.kieu === 'hoadon') y = QH; }
  if (B.kieu === 'hoadon') { const D = doHD(B); if (v === 'dong') { z = NG ? 1.5 : 1.25; x = D.cx; y = D.mieng - D.rh * .5 - 70; } else if (v === 'mat') { z = NG ? 1.36 : 1.5; x = D.px; y = NG ? 300 : 470; } }
  else if (v === 'dong') { if (B.kieu === 'cot') { z = NG ? 1.1 : 1.02; x = NG ? 880 : 540; y = QH * .48; } else { const o = B.o || { y0: 80, tieu: 120, hh: 112, gy: 420 }, yy = o.y0 + o.tieu + (i + .5) * o.hh; z = NG ? 1.18 : 1.03; x = NG ? 870 : 540; y = NG ? QH / 2 - 8 + (yy - o.gy) * 1.04 : 420 + (yy - 420) * .86; } }
  const a = QM / z, b = QH / 2 / z; return [z, cl(x, a, QW - a), cl(y, b, QH - b)]; }
function camKhung(B, t) { const K = mocQuay(B); let k = K.length - 1; while (k > 0 && K[k][0] > t) k--;
  const dung = (q, tt) => { const [m, v, i] = K[q], c = choQuay(B, v, i), troi = v === 'dau' ? 0 : .045 * ez((tt - Math.max(m, B.t0)) / 4), z = c[0] * (1 + troi), a = QM / z, b = QH / 2 / z; return [z, cl(c[1], a, QW - a), cl(c[2], b, QH - b)]; }; // trôi nhẹ khi đứng
  const [m, v] = K[k]; let c = dung(k, t); if (k) { const d = v === 'dau' ? .12 : v === 'toan' ? .6 : v === 'mat' ? .5 : .42, u = cl((t - m) / d), e = v === 'toan' || v === 'mat' ? ez(u) : 1 - Math.pow(1 - u, 3); c = mix(dung(k - 1, m), c, e); if (v === 'dau') { const q = t - m - .1; if (q > 0) { c[0] = 1 + .07 * Math.exp(-q * 1.6) ; const r = 13 * Math.exp(-q * 9); c[1] += Math.sin(q * 95) * r; c[2] += Math.cos(q * 80) * r; } } }
  const a = QM / c[0], b = QH / 2 / c[0]; return [c[0], cl(c[1], a, QW - a), cl(c[2], b, QH - b)]; }
const ADU = {
  // đá rơi xuống đè người, HẤT ĐÁ thì gồng lên hất tung
  da(B, t) { const n = B.d.length, s = NG ? 1.12 : 1.5, dat = QH * .92, x = QM, hmax = 106, cao = Math.min(150, (dat - (430 - hmax) * s - 14) / Math.max(2, n) + 6), so = B.moc.filter(m => t >= m).length, kq = B.hat && t >= B.hat + 1, gong = B.hat && t >= B.hat && !kq; let rung = 0; B.moc.forEach(m => { if (t > m && t < m + .35) rung = (1 - (t - m) / .35) * 16; }); g.save(); g.translate(Math.sin(t * 95) * rung, Math.cos(t * 83) * rung); P([[-60, dat], [QW + 60, dat]], { w: 9 });
    let h = 0; if (so) { const u = t - B.moc[so - 1], q = i => hmax * i / n; h = mix(q(so - 1), q(so), Math.min(1, u / .09)) + 26 * Math.exp(-7 * u) * Math.sin(Math.min(u, .6) * 26); } if (gong) h = mix(hmax * so / n, 20, ez((t - B.hat) / 1)) + Math.sin(t * 60) * 2.5; let nhay = 0; if (kq) { h = 0; const u = t - B.hat - 1.25; nhay = u > 0 ? -Math.max(0, Math.sin(u % .62 / .62 * Math.PI)) * 95 : 0; } h = cl(h, 0, 125);
    const giu = so && !kq, run = giu && so === n ? Math.sin(t * 55) * 3 : 0, sap = B.moc.length && t > B.moc[0] - .5 && !so, cam = kq ? 'cuoi' : gong ? 'gian' : !so ? (sap ? 'ngac' : 'cuoi') : so === n && n > 1 ? 'khoc' : so > 1 ? 'lo' : 'met';
    dungQ(x + run, dat + nhay, s, { dang: B.ai, cam, p: { ...khuyu(h), ...(giu ? { aF: [118, 172], aB: [-118, -172], look: 0, ly: 6 } : kq ? { ...MUNG(), look: 0, ...(nhay ? { l1: [34, -10], l2: [-34, 10] } : {}) } : { look: .3, ly: sap ? -12 : 0, tilt: sap ? -8 : 0 }) } });
    let y = dat + (-430 + h) * s; B.d.forEach((r, i) => { const a = B.moc[i], w = (370 + i % 3 * 35) * (NG ? 1.05 : 1), dich = y - cao / 2; y -= cao - 6; if (a == null || t < a - .38) return; let X = x + run * (1 + i * .5), Y = mix(-cao * 2, dich, t < a ? Math.pow((t - a + .38) / .38, 2) : 1), ng = (i % 3 - 1) * .05 + (giu ? Math.sin(t * 5 + i) * .012 : 0); if (kq) { const u = t - B.hat - 1, hg = i % 2 ? 1 : -1; X += hg * (900 + i * 160) * u; Y += -1150 * u + 1500 * u * u; ng += hg * u * 4; } daQ(X, Y, w, cao, r.a, i, ng); buiQ(a, x, dich + cao / 2, w); });
    if (kq) phaoGiay(B.hat + 1, x, QH * .42); g.restore(); },
  // lịch lật
  lich(B, t) { const L = B.d.map(r => r.a), n = L.length, du = Math.max(.8, (B.t1 || B.t0 + 2) - B.t0 - .4), per = Math.min(.55, du * .85 / Math.max(1, n - 1)), k = cl(Math.floor((t - B.t0 - .4) / per) + 1, 0, n - 1), xong = t > B.t0 + .4 + per * (n - 1), cx = NG ? 700 : QM, cy = NG ? 420 : 330, w = NG ? 820 : 720, h = NG ? 480 : 420, vao = back((t - B.t0) / .4);
    const to = (s, X, Y, z) => { const S = s.toUpperCase(); TT(S, X, Y, coVua(S, z, w - 110, 800, FTT), { col: RED }); }; g.save(); g.translate(cx, cy); g.scale(vao, vao); g.rotate(-.015 + (xong ? 0 : Math.sin(t * 22) * .006)); FR(-w / 2 + 20, -h / 2 + 22, w, h, INK); for (let i = 2; i >= 0; i--) R(-w / 2 + i * 7, -h / 2 + i * 8, w, h, '#fffdf6', 9); R(-w / 2, -h / 2, w, 74, RED, 9); for (let i = 0; i < 7; i++) { const X = -w / 2 + w * (i + .5) / 7; E(X, -h / 2 + 30, 13, 13, INK, 0); P([[X, -h / 2 + 28], [X, -h / 2 - 30]], { w: 13, col: '#8d979b' }); } to(L[k], 0, 50, NG ? 190 : 165); if (xong) P([[-w * .3, 148], [w * .3, 140]], { w: 9, col: YEL });
    for (let q = Math.max(1, k - 2); q <= k; q++) { const u = (t - B.t0 - .4 - per * (q - 1)) / .6; if (u < 0 || u > 1) continue; g.save(); g.globalAlpha = 1 - u * u; g.translate(w * .5 * u * (q % 2 ? 1 : -1), -h * 1.0 * u + 37); g.rotate(u * 1.1 * (q % 2 ? 1 : -1)); const z = 1 - .35 * u; g.scale(z, z * (1 - .4 * Math.sin(u * Math.PI))); R(-w / 2, -h / 2 + 37, w, h - 74, '#fffdf6', 8); to(L[q - 1], 0, 14, NG ? 190 : 165); g.restore(); } g.restore();
    dungQ(NG ? 1500 : 540, QH - 26, NG ? 1.45 : .94, { dang: B.ai, cam: xong ? (B.ket || 'nghiem') : 'ngac', f: NG ? -1 : 1, p: xong ? { look: 0, ly: -4, aF: [30, 168] } : { look: NG ? .9 : 0, ly: -13, tilt: -5 + s_(20) * 2, aF: [112, 200], aB: [-112, -200] } }); },
  // ngã rẽ, CHỌN thì đi về phía đó
  re(B, t) { const yh = QH * .5, dx = NG ? 560 : 300, nen = grad(0, 0, 0, yh, '#a9d8ea', '#e8f5f0'); FR(0, 0, QW, yh + 4, nen); mayQ(QW * .42, yh * .3, .55); g.fillStyle = '#9fd08a'; g.beginPath(); g.moveTo(0, yh); g.quadraticCurveTo(QW * .25, yh - 90, QW * .5, yh - 10); g.quadraticCurveTo(QW * .78, yh - 100, QW, yh); g.fill(); FR(0, yh, QW, QH - yh, '#b9d68f'); P([[0, yh], [QW, yh]], { w: 6 }); P([[QM - 190, QH + 20], [QM - dx - 52, yh], [QM - dx + 52, yh], [QM, QH * .76], [QM + dx - 52, yh], [QM + dx + 52, yh], [QM + 190, QH + 20]], { close: 1, fill: '#ecd9ab', w: 8 });
    const c = B.chon && t >= B.chon.t ? B.chon : null, ben = c ? (c.i ? 1 : -1) : 0; B.d.slice(0, 2).forEach((r, i) => { const m = B.moc[i]; if (m == null || t < m) return; const h = i ? 1 : -1, k = back((t - m) / .35), bo_ = c && h !== ben, w = NG ? 640 : 470, X = QM + h * (NG ? 560 : 278); g.save(); g.globalAlpha = bo_ ? 1 - .6 * ez((t - c.t) / .5) : 1; P([[QM + h * dx * (NG ? 1 : 1.28), yh + 24], [QM + h * dx * (NG ? 1 : 1.28), yh - 160]], { w: 20, col: '#8a5a34' }); g.translate(X, yh - 250); g.scale(k, k); g.rotate(h * .02 + (bo_ ? h * .12 * ez((t - c.t) / .5) : 0)); FR(-w / 2 + 14, -88, w, 190, INK); R(-w / 2, -102, w, 190, c && !bo_ ? '#e0f3e6' : '#fffdf6', 10, c && !bo_ ? GREEN : INK); const s = (r.a + (r.b ? ' ' + r.b : '')).toUpperCase(), z = NG ? 62 : 50, l = voiFont(FTT, () => goi(s, z, w - 50, 800)).slice(0, 2); l.forEach((q, e) => TT(q, 0, -7 + (e - (l.length - 1) / 2) * z * 1.25, coVua(q, z, w - 44, 800, FTT), { col: c && !bo_ ? GREEN : INK })); g.restore(); });
    const u = c ? cl((t - c.t) / 2.4) : 0, e = ez(u), s0 = NG ? 1.02 : 1.2, qua = Math.sin(t * 1.9), x = mix(QM, QM + ben * dx * .93, e), y = mix(QH - 34, yh + 112, e), s = mix(s0, s0 * .46, e); dungQ(x, y + (c && u < 1 ? buocQ(t * 9).dy * s : 0), s, { dang: B.ai, f: c ? ben : qua > 0 ? 1 : -1, cam: c ? 'cuoi' : 'lo', balo: B.ai === 'nam', p: c ? (u < 1 ? buocQ(t * 9) : MUNG()) : { look: Math.abs(qua) * .9 + .1, tilt: 4, ly: -5, aF: [34, 168], aB: [-24, 20] } }); },
  // leo bậc thang
  thang(B, t) { const n = B.d.length, s = NG ? .92 : 1.02, day = QH - 46, so = B.moc.filter(m => t >= m).length, w = (QW - 60) / (n + 1), cao = Math.min(120, (day - 440 * s - 70) / Math.max(1, n)), top = k => day - cao * k, giua = k => 30 + w * (k + .5), C = ['#7cc6a0', '#e8c56a', '#e88b3a', '#8fb7dd', '#d9a7a0', '#b9a3d0'];
    P([[-20, day], [30 + w, day], [30 + w, day]], { w: 9 }); FR(0, day, 30 + w, QH - day, SK ? '#2a2633' : '#d8bd86'); B.d.forEach((r, i) => { const k = i + 1, m = B.moc[i], mo = m != null && t >= m, a = mo ? back((t - m) / .3) : 1, X = 30 + w * k; R(X, top(k) + (mo ? (1 - a) * 20 : 0), w, QH - top(k) + 30, mo ? (SK ? '#d8d1c2' : C[i % 6]) : (SK ? '#24202d' : '#eee4cd'), 8, mo ? INK : (SK ? '#4a4458' : '#b9ad95')); const S = r.a + (r.b ? ' ' + r.b : ''), z = n > 4 ? 30 : 36, l = goi(mo ? S : '?', mo ? z : 60, w - 22, 800).slice(0, 3); l.forEach((q, e) => TX(q, X + w / 2, top(k) + 42 + e * z * 1.2, coVua(q, mo ? z : 56, w - 18), { w: 800, col: mo ? INK : (SK ? '#6d6680' : '#b9ad95') })); });
    const X = 30 + w * (n + 1) - 22, Y = top(n); P([[X, Y], [X, Y - 190]], { w: 11, col: SK ? '#d8d1c2' : INK }); const ph = s_(5) * 8; P([[X, Y - 188], [X - 92, Y - 160 + ph], [X, Y - 128]], { close: 1, fill: RED, w: 7 }); if (B.ten) { const S = B.ten.toUpperCase(), mw = QW * (NG ? .5 : .52), z = coVua(S, 54, mw - 60, 800, FTT), ww = voiFont(FTT, () => { g.font = `800 ${z}px ${FT}`; return g.measureText(S).width; }) + 60, k = back((t - B.t0) / .35); const tx = !NG && NHAN === 'huy' && CHE !== 'yt' ? 150 : 40; g.save(); g.translate(tx + ww / 2, 96); g.scale(k, k); FR(-ww / 2 + 12, -46, ww, 108, INK); R(-ww / 2, -58, ww, 108, '#fffdf6', 9); TT(S, 0, -3, z); g.restore(); }
    const lv = B.lv || [{ dang: B.ai, den: n, nhan: '' }], m = lv.length, sz = m > 1 ? s * .8 : s, cach = Math.min(w * .62, 130), nhanO = []; // nhiều người leo: ai dừng ở bậc nào thì ngồi đó, ai lên tới đỉnh thì mừng
    lv.forEach((c, j) => { const den = Math.min(n, c.den), k = Math.min(so, den), dl = j * .14; let x = giua(0), y = day, bay = 0; if (k) { const u = cl((t - B.moc[k - 1] - dl) / .55); x = mix(giua(k - 1), giua(k), ez(u)); y = mix(top(k - 1), top(k), ez(u)) - Math.sin(u * Math.PI) * 80; bay = u > 0 && u < 1; }
      const len = k === n && den === n, xong = len && !bay, met = !len && so > den && t >= B.moc[den] + .3; if (len) x -= 26 * ez((t - B.moc[n - 1] - dl) / .55); if (m > 1) x += (j - (m - 1) / 2) * cach; const nhun = xong ? -Math.max(0, Math.sin(t * 9 + j * 2)) * 30 : 0;
      if (SK) { g.save(); g.globalCompositeOperation = 'screen'; quang(x, y - 120 * sz, 330, '255,226,170', .32); g.restore(); }
      for (const h of SK ? [1, 0] : [0]) { HALO = h; if (h) HC = 'rgba(255,246,226,.9)'; dungQ(x, y + nhun, sz, { dang: c.dang, cam: xong || bay || !k ? 'cuoi' : met ? 'buon' : 'met', balo: c.dang === 'nam', p: bay ? { aF: [120, 160], aB: [-70, -110], l1: [52, -20], l2: [-30, -62], lean: 8 } : xong ? MUNG() : met ? { ...khuyu(45), look: .2, ly: 20, aF: [4, 12], aB: [-4, -12] } : { look: .7, ly: -10, aF: [18, 26] } }); } HALO = 0; HC = HC0;
      if (c.nhan) nhanO.push([c.nhan, x, y + nhun - 410 * sz]); if (xong) phaoGiay(B.moc[n - 1] + .55 + dl, x, y - 300); });
    nhanO.forEach((o, j) => { for (let q = 0; q < j; q++) { const p = nhanO[q]; if (Math.abs(p[1] - o[1]) < 190 && Math.abs(p[2] - o[2]) < 56) o[2] = p[2] - 58; } nhanDau(o[0], o[1], o[2], t - B.t0); }); }, // nhãn vẽ sau cùng, hai người đứng sát thì nhãn sau đẩy lên trên
  // hóa đơn: máy in đẩy giấy lên từng dòng, bút đỏ khoanh khoản trừ, tiền trong túi tụt dần
  hoadon(B, t) { const { n, mayH, day, mieng, w, x0, cx, gc, dau, rh, dem, px, ps } = doHD(B), so = B.moc.filter(m => t >= m).length;
    const giaTri = r => { const m = String(r.b).match(/[−–-]?\s*[\d.]+/); return m ? (/^[−–-]/.test(m[0]) ? -1 : 1) * (parseInt(m[0].replace(/\D/g, ''), 10) || 0) : null; }, gt = B.d.map(giaTri), tinhDuoc = B.d.every((r, i) => r.dam || gt[i] != null) && gt.some(v => v < 0), cham = v => String(Math.round(Math.abs(v))).replace(/\B(?=(\d{3})+$)/g, '.');
    P([[-20, day], [QW + 20, day]], { w: 8 }); FR(0, day, QW, QH - day, '#e2c893');
    const vao = ez((t - B.t0) / .4), dai = so ? mix(dem(so - 1), dem(so), ez((t - B.moc[so - 1]) / .3)) : dem(0) * vao, inn = so && t < B.moc[so - 1] + .3, lac = inn ? Math.sin(t * 90) * 1.6 : 0, top = mieng + 16 - dai;
    g.save(); g.beginPath(); g.rect(-20, -60, QW + 40, mieng + 72); g.clip(); // giấy chui ra từ khe máy
    const rang = []; for (let i = 0; i <= 24; i++) rang.push([x0 + w * i / 24, top + (i % 2 ? 0 : 13)]); FR(x0 + 14, top + 22, w, dai + 40, 'rgba(31,27,26,.22)'); P([...rang, [x0 + w, mieng + 60], [x0, mieng + 60]], { close: 1, fill: '#fffdf6', w: 7, jit: .8 });
    if (B.ten) { const s = B.ten.toUpperCase(); TT(s, cx, top + (dau - gc) * .5 + 6, coVua(s, NG ? 48 : 46, w - 70, 800, FTT)); g.save(); g.setLineDash([16, 12]); P([[x0 + 30, top + dau - 4], [x0 + w - 30, top + dau - 4]], { w: 4, jit: .5 }); g.restore(); }
    if (B.ghichu) TX(B.ghichu, cx, top + dau - 26, coVua(B.ghichu, 28, w - 60, 500), { w: 500, col: '#6d6660' });
    B.d.forEach((r, i) => { const m = B.moc[i]; if (m == null || t < m) return; const y = top + dau + rh * (i + .5), tru = doSo(r.b), L = x0 + 34, Rr = x0 + w - 40, z2 = coVua(r.b, r.dam ? 66 : 54, w * .42); g.font = `800 ${z2}px ${FT}`; const wb = g.measureText(r.b).width, hi = back((t - m - .3) / .22);
      if (r.dam) { FR(x0 + 8, y - rh / 2 + 4, w - 16, rh - 4, '#ffe9a8'); P([[L, y - rh / 2 + 2], [x0 + w - 34, y - rh / 2 + 2]], { w: 5 }); P([[L, y - rh / 2 + 11], [x0 + w - 34, y - rh / 2 + 11]], { w: 3 }); }
      const cho = w - 110 - wb, z1 = coVua(r.a, r.dam ? 52 : 42, cho, r.dam ? 800 : 700); TX(r.a, L, r.sub ? y - 18 : y, z1, { al: 'left', w: r.dam ? 800 : 700 }); if (r.sub) TX(r.sub, L, y + 26, coVua(r.sub, 30, cho, 500), { al: 'left', w: 500, col: '#6d6660' });
      if (t > m + .3) { g.save(); g.translate(Rr - wb / 2, y); g.scale(hi, hi); TX(r.b, 0, 0, z2, { w: 800, col: tru ? RED : r.dam ? INK : GREEN }); g.restore(); }
      const k = cl((t - m - .5) / .38); if (k > 0 && (tru || r.dam)) { const p = [], rx = wb / 2 + 24, ry = Math.min(rh * .43, z2 * .72); for (let q = 0; q <= 40 * k; q++) { const a = -2.3 + q / 40 * 6.9, e = 1 + q * .0022; p.push([Rr - wb / 2 + Math.cos(a) * rx * e, y + Math.sin(a) * ry * e]); } if (p.length > 1) P(p, { w: 7, col: RED, jit: 1 }); if (k < 1) { const c = p[p.length - 1]; g.save(); g.translate(c[0], c[1]); g.rotate(-.75); P([[0, 0], [24, -13], [130, -13], [130, 13], [24, 13]], { close: 1, fill: RED, w: 6 }); P([[0, 0], [24, -13], [24, 13]], { close: 1, fill: '#f3d9ae', w: 5 }); g.restore(); } } });
    g.restore();
    g.save(); g.translate(lac, 0); const mx = x0 - 18, mw = w + 36; P([[mx + 22, mieng], [mx + mw - 22, mieng], [mx + mw, mieng + 42], [mx + mw, day], [mx, day], [mx, mieng + 42]], { close: 1, fill: '#4b5f7c', w: 9 }); P([[x0 - 4, mieng + 14], [x0 + w + 4, mieng + 14]], { w: 13 }); P([[mx, mieng + 44], [mx + mw, mieng + 44]], { w: 5 }); E(mx + mw - 54, (mieng + 44 + day) / 2, 15, 15, inn ? '#8be08f' : '#d7dde6', 6); for (let i = 0; i < 4; i++) P([[mx + 40 + i * 30, mieng + 66], [mx + 40 + i * 30, day - 24]], { w: 5, col: '#33435a' }); g.restore();
    // người và tiền trong túi
    const r = so ? B.d[so - 1] : null, u = so ? t - B.moc[so - 1] : 9, dongDau = B.dau.filter(d => t >= d.t).pop(), am_ = B.d.slice(0, so).filter(q => doSo(q.b)).length, cam = dongDau ? 'khoc' : !r ? 'cuoi' : r.dam ? (am_ ? 'buon' : 'cuoi') : doSo(r.b) ? (am_ > 1 ? 'lo' : 'ngac') : 'cuoi', nhay = u < .6 ? -Math.abs(Math.sin(u * 9)) * 14 * (1 - ez(u / .6)) : 0;
    dungQ(px, day + nhay, ps, { dang: B.ai, cam, f: -1, p: { look: dongDau ? 0 : .8, ly: dongDau ? 0 : cl(6 - so * 2, -6, 6), tilt: dongDau ? 8 : 0, ...(dongDau ? { aF: [118, 208], aB: [-118, -208] } : cam === 'cuoi' ? { aF: [54, 150] } : { aF: [34, 168], aB: [-26, -8] }) } });
    if (tinhDuoc) { let a = 0, b = 0; B.d.forEach((q, i) => { if (q.dam || i >= so) return; a = b; b += gt[i]; }); const cuoi = r && r.dam, tr = B.tre && B.tre.i === so - 1 ? B.tre.d : 0, v = cuoi ? b : mix(a, b, ez((u - .35 - tr) / .5)), giam = !cuoi && so > 1 && u > .35 + tr && u < .9 + tr, k = back((t - B.t0 - .2) / .35), bw = NG ? 400 : 276, X = NG ? px : px - 38, Y = NG ? 118 : 250, s = so ? cham(v) : '0'; g.save(); g.translate(X + (giam ? Math.sin(t * 70) * 4 : 0), Y); g.scale(k, k); FR(-bw / 2 + 12, -80 + 12, bw, 160, INK); R(-bw / 2, -80, bw, 160, giam ? '#fbd9d2' : '#fff', 8); TX('Còn lại', 0, -42, coVua('Còn lại', 32, bw - 36, 700), { w: 700, col: '#6d6660' }); TT(s, 0, 20, coVua(s, NG ? 84 : 70, bw - 40, 800, FTT), { col: giam || cuoi ? RED : INK }); g.restore();
      if (r && !r.dam && doSo(r.b) && u > .3 + tr && u < 1.2 + tr) { const m = cl(Math.round(Math.abs(gt[so - 1]) / Math.max(1, gt[0] || 1) * 10), 1, 6); for (let q = 0; q < m; q++) { const z = cl((u - .3 - tr - q * .05) / .6); if (z <= 0 || z >= 1) continue; g.globalAlpha = 1 - z * z; toTien(mix(px - 70, x0 + w + 20, z), day - (NG ? 235 : 225) - Math.sin(z * Math.PI) * 60 + q * 10, .95, z * 5 + q); g.globalAlpha = 1; } } }
    if (dongDau) { g.save(); g.translate(cx - (NG ? 1545 : 390), (mieng + day) / 2 + (NG ? 2 : 8) - (NG ? 190 : 898)); veDau(dongDau, t); g.restore(); } },
  // 1. CÂN BẰNG: đòn bẩy 2 đĩa cân nghiêng theo số lớn hơn
  canbang(B, t) {
    const cx = NG ? QM : 480, u0 = back((t - B.t0) / .38), numOf = r => { const m = String(r && (r.b || r.a) || '').replace(/\.(?=\d{3})/g, '').replace(',', '.').match(/-?\d+(?:\.\d+)?/); return m ? Math.abs(parseFloat(m[0])) : 1; };
    const L = B.d[0] || { a: 'Bên A', b: '40' }, Rr = B.d[1] || { a: 'Bên B', b: '60' };
    const vL = numOf(L), vR = numOf(Rr), mx = Math.max(vL, vR, 1);
    const ready = B.moc[1] != null ? t >= B.moc[1] : t >= B.t0 + .45;
    const tiltTarget = ready ? cl((vR - vL) / mx * .24, -.22, .22) : Math.sin((t - B.t0) * 3.5) * .03;
    const uTilt = ready ? cl((t - (B.moc[1] ?? (B.t0 + .45))) / .7) : 0;
    const tilt = ready ? tiltTarget * (1 - Math.exp(-5.5 * uTilt) * Math.cos(10 * uTilt)) : tiltTarget;
    if (B.ten) { const S = B.ten.toUpperCase(), cxT = NG ? cx : 550, wB = NG ? 960 : 760, z = coVua(S, 46, wB - 54, 800, FTT); g.save(); g.translate(cxT, NG ? 118 : 108); g.scale(u0, u0); FR(-wB / 2 + 12, -44, wB, 88, INK); R(-wB / 2, -52, wB, 88, '#fffdf6', 8); TT(S, 0, -8, z); g.restore(); }
    const py = NG ? 675 : 645, beamY = py - (NG ? 245 : 225), arm = NG ? 360 : 240;
    // chân trụ cân
    P([[cx - 170, py + 18], [cx + 170, py + 18]], { w: 10 });
    R(cx - 110, py - 24, 220, 42, '#5e6b7c', 8);
    P([[cx - 42, py - 24], [cx, beamY - 2], [cx + 42, py - 24]], { close: 1, fill: YEL, w: 9 });
    // thanh đòn & 2 đĩa cân
    const bx1 = cx - Math.cos(tilt) * arm, by1 = beamY - Math.sin(tilt) * arm;
    const bx2 = cx + Math.cos(tilt) * arm, by2 = beamY + Math.sin(tilt) * arm;
    P([[bx1, by1], [bx2, by2]], { w: 20, col: INK }); P([[bx1, by1], [bx2, by2]], { w: 10, col: '#c99358' });
    E(cx, beamY, 24, 24, RED, 8); E(cx, beamY, 9, 9, '#fffdf6', 0);
    [[L, bx1, by1, '#7cc6a0', 0], [Rr, bx2, by2, '#f08a6c', 1]].forEach(([item, x, y, col, idx]) => {
      const m = B.moc[idx] ?? B.t0 + idx * .35, pK = back((t - m) / .35); if (pK <= 0) return;
      const drop = NG ? 185 : 175, pw = NG ? 270 : 230;
      P([[x, y], [x - pw * .38, y + drop]], { w: 5 }); P([[x, y], [x + pw * .38, y + drop]], { w: 5 });
      P([[x - pw * .48, y + drop], [x + pw * .48, y + drop], [x + pw * .36, y + drop + 28], [x - pw * .36, y + drop + 28]], { close: 1, fill: '#b9935a', w: 7 });
      g.save(); g.translate(x, y + drop - 76); g.scale(pK, pK);
      const cw = NG ? 270 : 240, ch = 136;
      FR(-cw / 2 + 10, -ch / 2 + 10, cw, ch, INK);
      R(-cw / 2, -ch / 2, cw, ch, col, 8);
      const mainS = item.b || '', lblS = item.a || '';
      if (mainS) { TX(mainS, 0, -18, coVua(mainS, 54, cw - 28, 800), { w: 800, col: INK }); const ls = goi(lblS, 32, cw - 28, 700).slice(0, 2); ls.forEach((ln, li) => TX(ln, 0, 28 + li * 32, coVua(ln, 30, cw - 28, 700), { w: 700 })); }
      else { const ls = goi(lblS, 36, cw - 28, 800).slice(0, 2); ls.forEach((ln, li) => TX(ln, 0, (li - (ls.length - 1) / 2) * 38, coVua(ln, 34, cw - 28, 800), { w: 800 })); }
      g.restore();
    });
    if (B.ghichu) TX(B.ghichu, cx, py + 72, coVua(B.ghichu, 30, NG ? 1100 : 780, 600), { w: 600, col: '#6d6660' });
    dungQ(NG ? 1680 : 885, QH - 32, NG ? 1.2 : .85, { dang: B.ai, cam: ready ? (vR >= vL ? 'ngac' : 'cuoi') : 'lo', f: -1, p: { ...GOC, look: -.5, aF: [42, 165] } });
  },
  // 2. VÒNG TRÒN: biểu đồ donut/tròn quét mượt kèm chú thích
  vongtron(B, t) {
    const items = B.d.slice(0, 6), n = Math.max(1, items.length);
    const vals = items.map(r => { const m = String(r.b || r.a || '').replace(/\.(?=\d{3})/g, '').replace(',', '.').match(/\d+(?:\.\d+)?/); return m ? Math.max(0.5, parseFloat(m[0])) : 1; });
    const sum = vals.reduce((a, b) => a + b, 0) || 1;
    const cols = ['#e8684a', '#4d8bc9', '#6ab88d', '#f2c14e', '#9a72b8', '#e8983a'];
    const cxCard = NG ? 680 : 480, cw = NG ? 1140 : 840, ch = NG ? 720 : 820, cyCard = NG ? QH / 2 - 4 : 460, k = back((t - B.t0) / .38);
    g.save(); g.translate(cxCard, cyCard); g.scale(k, k);
    FR(-cw / 2 + 18, -ch / 2 + 18, cw, ch, INK); R(-cw / 2, -ch / 2, cw, ch, '#fffdf6', 9);
    if (B.ten) { const S = B.ten.toUpperCase(); TT(S, 0, -ch / 2 + 64, coVua(S, 48, cw - 70, 800, FTT)); P([[-cw / 2 + 40, -ch / 2 + 106], [cw / 2 - 40, -ch / 2 + 106]], { w: 5 }); }
    const dcx = NG ? -cw * .21 : 0, dcy = NG ? 42 : -95, R0 = NG ? 215 : 190, Ri = R0 * .52;
    let a0 = -Math.PI / 2;
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .22), u = ez(cl((t - m) / .65));
      const span = (vals[i] / sum) * Math.PI * 2;
      if (u > 0.01) {
        const a1 = a0 + span * u;
        g.beginPath(); g.arc(dcx, dcy, R0, a0, a1); g.arc(dcx, dcy, Ri, a1, a0, true); g.closePath();
        g.fillStyle = cols[i % cols.length]; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke();
        if (u > .65 && span > .42) {
          const am = a0 + span / 2, pct = Math.round(vals[i] / sum * 100) + '%';
          TX(pct, dcx + Math.cos(am) * ((R0 + Ri) / 2), dcy + Math.sin(am) * ((R0 + Ri) / 2), 34, { w: 900, col: '#fff', vien: 6, vm: INK });
        }
      }
      a0 += span;
    });
    E(dcx, dcy, Ri - 3, Ri - 3, '#fffdf6', 6);
    const totalLabel = B.ghichu ? B.ghichu : (String(sum % 1 === 0 ? Math.round(sum) : sum.toFixed(1)) + (items.some(x => /%/.test(x.b || x.a)) ? '%' : ''));
    TX('TỔNG', dcx, dcy - 26, 26, { w: 800, col: '#6d6660' });
    TT(totalLabel, dcx, dcy + 18, coVua(totalLabel, 50, Ri * 1.6, 800, FTT), { col: RED });
    // chú thích
    const lx = NG ? 82 : -cw / 2 + 54, ly0 = NG ? -175 : 138, rowH = NG ? Math.min(82, 420 / n) : Math.min(54, 240 / n);
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .22); if (t < m) return;
      const al = ez(cl((t - m) / .28)), yy = ly0 + i * rowH;
      g.globalAlpha = al;
      R(lx, yy - 15, 30, 30, cols[i % cols.length], 5);
      const lbl = r.a + (r.b ? '  •  ' + r.b : '');
      TX(lbl, lx + 44, yy + 2, coVua(lbl, NG ? 34 : 32, (NG ? cw / 2 - lx - 40 : cw - 120), 700), { al: 'left', w: 700 });
      g.globalAlpha = 1;
    });
    g.restore();
    dungQ(NG ? 1560 : 895, QH - 32, NG ? 1.25 : .82, { dang: B.ai, cam: 'cuoi', f: -1, p: { ...GOC, look: -.4, aF: [38, 160] } });
  },
  // 3. PHỄU: phễu chuyển đổi nhiều tầng thu hẹp dần
  pheu(B, t) {
    const items = B.d.slice(0, 5), n = Math.max(1, items.length), cols = ['#4d8bc9', '#6ab88d', '#f2c14e', '#e88b3a', '#e05a47'];
    const cx = NG ? QM : 480, topY = B.ten ? 205 : 120, botY = QH - 115, gap = 14, tierH = (botY - topY - gap * (n - 1)) / n;
    const maxW = NG ? 1020 : 760, minW = NG ? 340 : 280, u0 = back((t - B.t0) / .35);
    if (B.ten) { const S = B.ten.toUpperCase(), cxT = NG ? cx : 550, wB = NG ? 960 : 760; g.save(); g.translate(cxT, NG ? 118 : 108); g.scale(u0, u0); FR(-wB / 2 + 12, -44, wB, 88, INK); R(-wB / 2, -52, wB, 88, '#fffdf6', 8); TT(S, 0, -8, coVua(S, 46, wB - 54, 800, FTT)); g.restore(); }
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .26); if (t < m) return;
      const pK = back((t - m) / .38), wTop = mix(maxW, minW, i / n), wBot = mix(maxW, minW, (i + 1) / n), y = topY + i * (tierH + gap);
      g.save(); g.translate(cx, y + tierH / 2 - (1 - pK) * 32); g.scale(pK, pK);
      P([[-wTop / 2 + 12, -tierH / 2 + 10], [wTop / 2 + 12, -tierH / 2 + 10], [wBot / 2 + 12, tierH / 2 + 10], [-wBot / 2 + 12, tierH / 2 + 10]], { close: 1, fill: 'rgba(31,27,26,.22)', w: 0 });
      P([[-wTop / 2, -tierH / 2], [wTop / 2, -tierH / 2], [wBot / 2, tierH / 2], [-wBot / 2, tierH / 2]], { close: 1, fill: cols[i % cols.length], w: 8 });
      const txt = r.b ? `${r.a}: ${r.b}` : r.a;
      TX(txt, 0, 2, coVua(txt, NG ? 44 : 38, Math.max(wBot, wTop * .85) - 36, 800), { w: 800, col: i === 0 || i === 4 ? '#fff' : INK, vien: i === 0 || i === 4 ? 5 : 0, vm: INK });
      g.restore();
    });
    if (B.ghichu) TX(B.ghichu, cx, QH - 58, coVua(B.ghichu, 30, NG ? 1100 : 780, 600), { w: 600, col: '#6d6660' });
    dungQ(NG ? 1640 : 885, QH - 30, NG ? 1.2 : .84, { dang: B.ai, cam: 'nghiem', f: -1, p: { ...GOC, look: -.4, aF: [42, 165] } });
  },
  // 4. TRÍCH DẪN: thẻ câu nói biên tập với dấu ngoặc kép lớn & bút highlight
  trichdan(B, t) {
    const cx = NG ? QM : 480, cy = NG ? QH / 2 - 12 : 450, cw = NG ? 1280 : 830, ch = NG ? 610 : 670, k = back((t - B.t0) / .4);
    const quote = B.ten || (B.d[0] && B.d[0].a) || 'Mỗi lựa chọn nhỏ hôm nay đều vẽ nên ngày mai.';
    const author = B.ten && B.d[0] ? (B.d[0].a + (B.d[0].b ? ' · ' + B.d[0].b : '')) : (B.ghichu || '');
    g.save(); g.translate(cx, cy); g.scale(k, k); g.rotate(-.012);
    FR(-cw / 2 + 24, -ch / 2 + 24, cw, ch, INK); R(-cw / 2, -ch / 2, cw, ch, '#fffdf6', 10);
    // băng dính 2 góc
    [[-cw / 2 + 65, -ch / 2 + 4, -.35], [cw / 2 - 65, -ch / 2 + 4, .32]].forEach(([tx, ty, rot]) => { g.save(); g.translate(tx, ty); g.rotate(rot); R(-62, -18, 124, 36, 'rgba(242,193,78,.72)', 4); g.restore(); });
    TX('“', -cw / 2 + 86, -ch / 2 + 125, 220, { w: 900, col: '#f2c14e' });
    TX('”', cw / 2 - 86, ch / 2 - 78, 220, { w: 900, col: '#f2c14e' });
    const qSize = quote.length > 90 ? 44 : quote.length > 55 ? 54 : 64;
    const lines = goi(quote, qSize, cw - 150, 800).slice(0, 5);
    const lh = qSize * 1.38, yStart = -(lines.length - 1) * lh / 2 - (author ? 28 : 0);
    const hlU = ez(cl((t - B.t0 - .35) / .65));
    lines.forEach((ln, i) => {
      const yy = yStart + i * lh;
      if (i === lines.length - 1 && hlU > 0.02) {
        g.font = `800 ${qSize}px ${FT}`;
        const lw = Math.min(cw - 140, g.measureText(ln).width + 24);
        FR(-lw / 2, yy - qSize * .18, lw * hlU, qSize * .66, 'rgba(255,224,114,.85)');
      }
      TX(ln, 0, yy, coVua(ln, qSize, cw - 140, 800), { w: 800, col: INK });
    });
    if (author) {
      const aU = back((t - B.t0 - .55) / .35), ay = ch / 2 - 96;
      g.save(); g.translate(0, ay); g.scale(aU, aU);
      const as = '— ' + author, az = coVua(as, 38, cw - 180, 800), aw = Math.min(cw - 180, (g.font = `800 ${az}px ${FT}`, g.measureText(as).width) + 56);
      R(-aw / 2, -34, aw, 68, '#1f1b1a', 0); TX(as, 0, 2, az, { w: 800, col: YEL });
      g.restore();
    }
    g.restore();
  },
  // 5. TIN NHẮN: màn hình điện thoại chat 2 chiều kèm dấu đang gõ
  tinnhan(B, t) {
    const cx = NG ? 680 : 455, cy = NG ? QH / 2 - 6 : 475, pw = NG ? 680 : 620, ph = NG ? 820 : 810, k = back((t - B.t0) / .38);
    const msgs = B.d.slice(0, 6);
    const parseMsg = (r, i) => {
      const raw = r.a + (r.b ? ' = ' + r.b : ''), idx = raw.indexOf(':');
      if (idx > 0 && idx < 22) return { who: raw.slice(0, idx).trim(), txt: raw.slice(idx + 1).trim(), side: i % 2 };
      return { who: i % 2 ? 'Bạn' : 'Mình', txt: raw.trim(), side: i % 2 };
    };
    const parsed = msgs.map(parseMsg);
    const firstWho = parsed[0] ? parsed[0].who : '';
    parsed.forEach((m) => { m.side = firstWho && m.who === firstWho ? 0 : 1; });
    g.save(); g.translate(cx, cy); g.scale(k, k);
    FR(-pw / 2 + 20, -ph / 2 + 20, pw, ph, INK);
    g.beginPath(); g.roundRect(-pw / 2, -ph / 2, pw, ph, 44); g.fillStyle = '#2b303a'; g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke();
    g.beginPath(); g.roundRect(-pw / 2 + 24, -ph / 2 + 46, pw - 48, ph - 88, 26); g.fillStyle = '#e7edf2'; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
    // tai thỏ & thanh tiêu đề chat
    g.beginPath(); g.roundRect(-84, -ph / 2 + 16, 168, 22, 11); g.fillStyle = INK; g.fill();
    FR(-pw / 2 + 27, -ph / 2 + 49, pw - 54, 78, '#3b73b9');
    TX(B.ten || 'Tin nhắn mới', 0, -ph / 2 + 88, coVua(B.ten || 'Tin nhắn mới', 36, pw - 140, 800), { w: 800, col: '#fff' });
    let y = -ph / 2 + 158;
    const shown = parsed.filter((_, i) => t >= (B.moc[i] ?? (B.t0 + i * .55)));
    const nextIdx = shown.length;
    shown.forEach((msg, i) => {
      const mT = B.moc[i] ?? (B.t0 + i * .55), pop = back((t - mT) / .3);
      const maxBW = pw - 155, lines = goi(msg.txt, 30, maxBW - 44, 700).slice(0, 3);
      const lineMaxW = Math.max(0, ...lines.map(ln => { g.font = `700 30px ${FT}`; return g.measureText(ln).width; }));
      const bh = lines.length * 38 + 34, bw = Math.min(maxBW, Math.max(150, Math.ceil(lineMaxW) + 46));
      const isRight = msg.side === 1, bx = isRight ? (pw / 2 - 48 - bw) : (-pw / 2 + 48);
      if (y + bh + 22 > ph / 2 - 58) return;
      g.save(); g.translate(bx + (isRight ? bw : 0), y + bh / 2); g.scale(pop, pop); g.translate(-(bx + (isRight ? bw : 0)), -(y + bh / 2));
      TX(msg.who, isRight ? bx + bw - 8 : bx + 8, y - 2, 22, { al: isRight ? 'right' : 'left', w: 700, col: '#5b6570' });
      g.beginPath(); g.roundRect(bx, y + 14, bw, bh, 22);
      g.fillStyle = isRight ? '#b9ebcc' : '#fffdf6'; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
      lines.forEach((ln, li) => TX(ln, bx + 22, y + 48 + li * 38, 30, { al: 'left', w: 700, col: INK }));
      g.restore();
      y += bh + 44;
    });
    // dấu đang gõ trước tin tiếp theo
    if (nextIdx < parsed.length && y + 54 < ph / 2 - 48) {
      const nT = B.moc[nextIdx] ?? (B.t0 + nextIdx * .55);
      if (t >= nT - .65 && t < nT) {
        const isR = parsed[nextIdx].side === 1, tx = isR ? pw / 2 - 140 : -pw / 2 + 48;
        g.beginPath(); g.roundRect(tx, y + 8, 92, 46, 20); g.fillStyle = '#fffdf6'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
        for (let di = 0; di < 3; di++) { const bounce = Math.sin(t * 10 - di * .9) * 4; E(tx + 24 + di * 22, y + 31 + bounce, 6, 6, '#5b6570', 0); }
      }
    }
    g.restore();
    dungQ(NG ? 1480 : 885, QH - 30, NG ? 1.32 : .88, { dang: B.ai, cam: 'ngac', f: -1, p: { ...GOC, look: -.6, aF: [42, 165] } });
  },
  // 6. KIM TỰ THÁP: các tầng xếp chồng chóp vàng nổi bật trên đỉnh
  kimtuthap(B, t) {
    const items = B.d.slice(0, 5), n = Math.max(1, items.length), cols = ['#f2c14e', '#e88b3a', '#6ab88d', '#4d8bc9', '#8d6fa8'];
    const cx = NG ? QM : 435, topY = B.ten ? 200 : 120, botY = QH - 105, gap = 12, tierH = (botY - topY - gap * (n - 1)) / n;
    const minW = NG ? 320 : 270, maxW = NG ? 1040 : 690, u0 = back((t - B.t0) / .35);
    if (B.ten) { const S = B.ten.toUpperCase(), cxT = NG ? cx : 550, wB = NG ? 960 : 760; g.save(); g.translate(cxT, NG ? 118 : 108); g.scale(u0, u0); FR(-wB / 2 + 12, -44, wB, 88, INK); R(-wB / 2, -52, wB, 88, '#fffdf6', 8); TT(S, 0, -8, coVua(S, 46, wB - 54, 800, FTT)); g.restore(); }
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .26); if (t < m) return;
      const pK = back((t - m) / .38), wTop = i === 0 ? (NG ? 185 : 155) : mix(minW, maxW, (i - .1) / n), wBot = mix(minW, maxW, (i + .9) / n), y = topY + i * (tierH + gap);
      g.save(); g.translate(cx, y + tierH / 2 + (1 - pK) * 34); g.scale(pK, pK);
      P([[-wTop / 2 + 12, -tierH / 2 + 10], [wTop / 2 + 12, -tierH / 2 + 10], [wBot / 2 + 12, tierH / 2 + 10], [-wBot / 2 + 12, tierH / 2 + 10]], { close: 1, fill: 'rgba(31,27,26,.22)', w: 0 });
      P([[-wTop / 2, -tierH / 2], [wTop / 2, -tierH / 2], [wBot / 2, tierH / 2], [-wBot / 2, tierH / 2]], { close: 1, fill: cols[i % cols.length], w: 8 });
      const txt = r.b ? `${r.a} · ${r.b}` : r.a;
      const fitW = i === 0 ? mix(wTop, wBot, 0.56) - 34 : Math.max(wBot * .80, 210);
      TX(txt, 0, i === 0 ? 12 : 2, coVua(txt, NG ? 40 : 34, fitW, 800), { w: 800, col: i >= 3 ? '#fff' : INK, vien: i >= 3 ? 5 : 0, vm: INK });
      g.restore();
    });
    if (B.ghichu) TX(B.ghichu, cx, QH - 52, coVua(B.ghichu, 30, NG ? 1100 : 720, 600), { w: 600, col: '#6d6660' });
    dungQ(NG ? 1640 : 900, QH - 30, NG ? 1.2 : .84, { dang: B.ai, cam: 'cuoi', f: -1, p: { ...GOC, look: -.4, aF: [48, 168] } });
  },
  // 7. ĐỒNG HỒ: đồng hồ đo KPI bán nguyệt với kim chỉ có quán tính
  dongho(B, t) {
    const first = B.d[0] || { a: '75%', b: '' };
    const mNum = String((first.b || first.a || B.ten || '')).replace(/\.(?=\d{3})/g, '').replace(',', '.').match(/\d+(?:\.\d+)?/);
    const val = cl(mNum ? parseFloat(mNum[0]) : 75, 0, 100);
    const status = (B.d[1] && (B.d[1].b || B.d[1].a)) || (val >= 75 ? 'RẤT CAO' : val >= 45 ? 'TRUNG BÌNH' : 'THẤP');
    const cx = NG ? QM : 480, cy = NG ? 655 : 620, cw = NG ? 1080 : 820, ch = NG ? 720 : 735, k = back((t - B.t0) / .38);
    g.save(); g.translate(cx, NG ? QH / 2 - 4 : 455); g.scale(k, k);
    FR(-cw / 2 + 20, -ch / 2 + 20, cw, ch, INK); R(-cw / 2, -ch / 2, cw, ch, '#fffdf6', 9);
    if (B.ten) { const S = B.ten.toUpperCase(); TT(S, 0, -ch / 2 + 66, coVua(S, 48, cw - 80, 800, FTT)); P([[-cw / 2 + 44, -ch / 2 + 110], [cw / 2 - 44, -ch / 2 + 110]], { w: 5 }); }
    const gcy = NG ? 130 : 95, R0 = NG ? 295 : 275, Ri = R0 * .62;
    const segs = [[Math.PI, Math.PI + Math.PI / 3, '#6ab88d'], [Math.PI + Math.PI / 3, Math.PI + Math.PI * 2 / 3, '#f2c14e'], [Math.PI + Math.PI * 2 / 3, Math.PI * 2, '#e05a47']];
    segs.forEach(([a1, a2, col]) => { g.beginPath(); g.arc(0, gcy, R0, a1, a2); g.arc(0, gcy, Ri, a2, a1, true); g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); });
    for (let i = 0; i <= 10; i++) { const ang = Math.PI + i / 10 * Math.PI; P([[Math.cos(ang) * (R0 - 18), gcy + Math.sin(ang) * (R0 - 18)], [Math.cos(ang) * (R0 + 8), gcy + Math.sin(ang) * (R0 + 8)]], { w: i % 5 === 0 ? 7 : 4 }); }
    const u = cl((t - B.t0 - .2) / .95), sw = 1 - Math.exp(-5.2 * u) * Math.cos(8.5 * u);
    const curVal = val * cl(sw, 0, 1.08), ang = Math.PI + cl(curVal, 0, 100) / 100 * Math.PI;
    g.save(); g.translate(0, gcy); g.rotate(ang);
    P([[0, -14], [R0 - 30, 0], [0, 14]], { close: 1, fill: INK, w: 6 }); E(0, 0, 28, 28, '#2b303a', 7); E(0, 0, 11, 11, '#fffdf6', 0);
    g.restore();
    const numS = Math.round(cl(curVal, 0, 100)) + '%';
    TT(numS, 0, gcy + 88, coVua(numS, 92, 340, 800, FTT), { col: val >= 75 ? RED : val >= 45 ? '#c4830c' : GREEN });
    const badgeCol = val >= 75 ? '#fbd9d2' : val >= 45 ? '#fff3c9' : '#d5eedd';
    R(-170, gcy + 148, 340, 62, badgeCol, 6);
    TX(String(status).toUpperCase(), 0, gcy + 180, coVua(String(status).toUpperCase(), 34, 300, 800), { w: 800, col: INK });
    g.restore();
    void cy;
    dungQ(NG ? 1640 : 885, QH - 30, NG ? 1.2 : .84, { dang: B.ai, cam: val >= 75 ? 'ngac' : 'cuoi', f: -1, p: { ...GOC, look: -.4, aF: [42, 165] } });
  },
  // 8. SƠ ĐỒ: lưu đồ các bước nối mũi tên (dọc trên 9:16, ngang trên 16:9)
  sodo(B, t) {
    const items = B.d.slice(0, 4), n = Math.max(1, items.length), cols = ['#8fb7dd', '#7cc6a0', '#f2c14e', '#f08a6c'];
    const u0 = back((t - B.t0) / .35);
    if (B.ten) { const S = B.ten.toUpperCase(), cxT = NG ? QM : 550, wB = NG ? 960 : 760; g.save(); g.translate(cxT, NG ? 118 : 108); g.scale(u0, u0); FR(-wB / 2 + 12, -44, wB, 88, INK); R(-wB / 2, -52, wB, 88, '#fffdf6', 8); TT(S, 0, -8, coVua(S, 46, wB - 54, 800, FTT)); g.restore(); }
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .32); if (t < m) return;
      const pK = back((t - m) / .36);
      const nw = NG ? Math.min(340, (1480 - (n - 1) * 76) / n) : 640, nh = NG ? 220 : Math.min(138, (640 - (n - 1) * 56) / n);
      const nx = NG ? (QM + (i - (n - 1) / 2) * (nw + 76)) : 465;
      const ny = NG ? 510 : (275 + i * (nh + 56));
      if (i > 0) {
        const prevX = NG ? (QM + (i - 1 - (n - 1) / 2) * (nw + 76)) : 465;
        const prevY = NG ? 510 : (275 + (i - 1) * (nh + 56));
        const au = ez(cl((t - m + .12) / .28));
        if (NG) { const x1 = prevX + nw / 2 + 6, x2 = mix(x1, nx - nw / 2 - 12, au); P([[x1, ny], [x2, ny]], { w: 9, col: INK }); if (au > .6) P([[x2 - 18, ny - 16], [x2, ny], [x2 - 18, ny + 16]], { w: 9, col: RED }); }
        else { const y1 = prevY + nh / 2 + 6, y2 = mix(y1, ny - nh / 2 - 10, au); P([[nx, y1], [nx, y2]], { w: 9, col: INK }); if (au > .6) P([[nx - 16, y2 - 18], [nx, y2], [nx + 16, y2 - 18]], { w: 9, col: RED }); }
      }
      g.save(); g.translate(nx, ny); g.scale(pK, pK);
      FR(-nw / 2 + 12, -nh / 2 + 12, nw, nh, INK); R(-nw / 2, -nh / 2, nw, nh, cols[i % cols.length], 8);
      E(-nw / 2 + 34, 0, 24, 24, '#fffdf6', 6); TX('' + (i + 1), -nw / 2 + 34, 2, 30, { w: 900 });
      const txt = r.a + (r.b ? ' (' + r.b + ')' : ''), ls = goi(txt, NG ? 36 : 38, nw - 106, 800).slice(0, 2);
      ls.forEach((ln, li) => TX(ln, 22, (li - (ls.length - 1) / 2) * 42, coVua(ln, NG ? 34 : 36, nw - 106, 800), { w: 800 }));
      g.restore();
    });
    if (B.ghichu) TX(B.ghichu, NG ? QM : 465, QH - 52, coVua(B.ghichu, 30, NG ? 1100 : 760, 600), { w: 600, col: '#6d6660' });
    dungQ(NG ? 1710 : 890, QH - 30, NG ? 1.15 : .82, { dang: B.ai, cam: 'cuoi', f: -1, p: { ...GOC, look: -.4, aF: [42, 165] } });
  },
  // 9. ĐIỆN THOẠI: màn hình smartphone tương tác với công tắc bật/tắt & huy hiệu ①②③
  dienthoai(B, t) {
    const items = B.d.slice(0, 4), cx = NG ? 680 : 455, cy = NG ? QH / 2 - 4 : 562;
    const pw = NG ? 610 : 560, ph = NG ? 720 : 730, k = back((t - B.t0) / .38);
    const tilt = Math.sin(t * 1.1) * 0.014 - 0.032;
    const iconOf = s => {
      const b = bo(s);
      if (/may bay|airplane|che do/.test(b)) return ['✈', '#f97316'];
      if (/wifi|wi-fi|mang khong day/.test(b)) return ['📶', '#22c55e'];
      if (/pin|tiet kiem|nang luong/.test(b)) return ['🔋', '#eab308'];
      if (/bao mat|khoa|an toan/.test(b)) return ['🔒', '#3b82f6'];
      if (/chuong|thong bao|im lang/.test(b)) return ['🔔', '#ec4899'];
      if (/4g|5g|di dong|song/.test(b)) return ['📡', '#ef4444'];
      return ['⚡', '#6366f1'];
    };
    const isOff = s => /tat|off|khoa|khong|ngat|dong|vo hieu/i.test(bo(s));
    g.save(); g.translate(cx, cy); g.rotate(tilt); g.scale(k, k);
    // bóng đổ & thân điện thoại
    g.beginPath(); g.roundRect(-pw / 2 + 22, -ph / 2 + 24, pw, ph, 56); g.fillStyle = 'rgba(15,23,42,.38)'; g.fill();
    g.beginPath(); g.roundRect(-pw / 2, -ph / 2, pw, ph, 56); g.fillStyle = '#0f172a'; g.fill(); g.lineWidth = 10; g.strokeStyle = INK; g.stroke();
    // màn hình sáng bên trong
    g.beginPath(); g.roundRect(-pw / 2 + 22, -ph / 2 + 24, pw - 44, ph - 48, 40); g.fillStyle = '#f1f5f9'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#334155'; g.stroke();
    // thanh trạng thái: giờ, notch, biểu tượng
    g.beginPath(); g.roundRect(-78, -ph / 2 + 34, 156, 28, 14); g.fillStyle = '#0f172a'; g.fill();
    TX('10:56', -pw / 2 + 86, -ph / 2 + 66, 28, { w: 800, col: '#0f172a' });
    TX('5G  100%', pw / 2 - 96, -ph / 2 + 66, 22, { w: 800, col: '#16a34a' });
    // tiêu đề cài đặt
    if (B.ten) {
      const S = B.ten.toUpperCase();
      TT(S, 0, -ph / 2 + 128, coVua(S, 40, pw - 90, 800, FTT), { col: '#0f172a' });
      P([[-pw / 2 + 48, -ph / 2 + 162], [pw / 2 - 48, -ph / 2 + 162]], { w: 4, col: '#cbd5e1' });
    }
    const startY = -ph / 2 + (B.ten ? 202 : 138);
    const rh = Math.min(126, (ph - (B.ten ? 260 : 196)) / Math.max(1, items.length) - 14);
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .36);
      if (t < m) return;
      const pop = back((t - m) / .3), off = isOff(r.b || ''), [ico, icoCol] = iconOf(r.a);
      const ry = startY + i * (rh + 14), rw = pw - 92, rx = -rw / 2;
      const active = (t - m < 1.1) || (i === items.length - 1);
      g.save(); g.translate(0, ry + rh / 2); g.scale(pop, pop);
      // vòng sáng pulse cho dòng đang nhấn
      if (active) {
        const pulse = 0.55 + 0.45 * Math.sin(t * 7);
        g.beginPath(); g.roundRect(rx - 8, -rh / 2 - 8, rw + 16, rh + 16, 28);
        g.lineWidth = 6; g.strokeStyle = `rgba(250,204,21,${pulse.toFixed(2)})`; g.stroke();
      }
      g.beginPath(); g.roundRect(rx, -rh / 2, rw, rh, 22); g.fillStyle = '#ffffff'; g.fill();
      g.lineWidth = 5; g.strokeStyle = active ? '#f59e0b' : INK; g.stroke();
      // icon màu bên trái
      E(rx + 48, 0, 30, 30, icoCol, 4);
      TX(ico, rx + 48, 2, 30, { w: 700, col: '#fff' });
      // nhãn dòng + trạng thái
      const subTxt = r.b ? String(r.b).toUpperCase() : (off ? 'TẮT' : 'BẬT');
      const ls = goi(r.a, 30, rw - 230, 800).slice(0, 2);
      ls.forEach((ln, li) => TX(ln, rx + 94, (li - (ls.length - 1) / 2) * 32 - 8, coVua(ln, 29, rw - 230, 800), { al: 'left', w: 800, col: '#0f172a' }));
      TX(subTxt, rx + 94, rh / 2 - 22, 22, { al: 'left', w: 800, col: off ? '#ef4444' : '#16a34a' });
      // nút gạt toggle
      const tx = rx + rw - 64, tw = 96, th = 50;
      const slide = ez(cl((t - m - .12) / .28));
      g.beginPath(); g.roundRect(tx - tw / 2, -th / 2, tw, th, th / 2);
      g.fillStyle = off ? '#cbd5e1' : '#22c55e'; g.fill(); g.lineWidth = 4; g.strokeStyle = INK; g.stroke();
      const knobX = off ? mix(tx + 22, tx - 22, slide) : mix(tx - 22, tx + 22, slide);
      E(knobX, 0, 19, 19, '#fff', 4);
      // huy hiệu số tròn vàng ①②③
      const bx = rx - 6, by = -rh / 2 + 8;
      E(bx, by, 24, 24, '#facc15', 5);
      TX('' + (i + 1), bx, by + 2, 28, { w: 900, col: INK });
      g.restore();
    });
    g.restore();
    const ch = B.ai && DANG[B.ai] ? B.ai : 'host_tai_nghe';
    dungQ(NG ? 1480 : 890, QH - 32, NG ? 1.32 : .88, { dang: ch, cam: 'cuoi', f: -1, p: { ...GOC, look: -.6, aF: [52, 168] } });
  },
  // 10. NHÂN HÓA: các nhân vật đồ vật hoạt hình (cột sóng cầm loa, wifi, pin, chip AI, tiền, khiên...) có mắt miệng tay chân!
  mascot(B, t) {
    const items = B.d.slice(0, 2), n = Math.max(1, items.length);
    const u0 = back((t - B.t0) / .35);
    // nền tia sáng truyện tranh tươi nổi bật
    const bgX = QM, bgY = QH * .48;
    FR(0, 0, QW, QH, '#0f172a');
    for (let i = 0; i < 20; i++) {
      if (i % 2) continue;
      const a0 = i / 20 * Math.PI * 2 + t * 0.12, a1 = (i + 1) / 20 * Math.PI * 2 + t * 0.12;
      g.fillStyle = '#1e3a8a';
      g.beginPath(); g.moveTo(bgX, bgY); g.lineTo(bgX + Math.cos(a0) * 1600, bgY + Math.sin(a0) * 1600); g.lineTo(bgX + Math.cos(a1) * 1600, bgY + Math.sin(a1) * 1600); g.closePath(); g.fill();
    }
    if (B.ten) {
      const S = B.ten.toUpperCase(), wB = Math.min(QW - 100, NG ? 1020 : 860);
      g.save(); g.translate(QM, NG ? 96 : 168); g.scale(u0, u0);
      FR(-wB / 2 + 10, -40, wB, 84, INK); R(-wB / 2, -48, wB, 84, '#facc15', 8);
      TT(S, 0, -6, coVua(S, 44, wB - 54, 800, FTT), { col: INK }); g.restore();
    }
    const drawCuteFace = (ox, oy, mood) => {
      E(ox - 24, oy - 6, 9, 11, INK, 0); E(ox + 24, oy - 6, 9, 11, INK, 0);
      E(ox - 21, oy - 10, 3.2, 3.2, '#fff', 0); E(ox + 27, oy - 10, 3.2, 3.2, '#fff', 0);
      E(ox - 40, oy + 12, 10, 6, 'rgba(244,63,94,.45)', 0); E(ox + 40, oy + 12, 10, 6, 'rgba(244,63,94,.45)', 0);
      if (mood === 'shout') {
        E(ox, oy + 20, 18, 16, '#991b1b', 5);
        E(ox, oy + 26, 10, 6, '#fb7185', 0);
      } else {
        g.beginPath(); g.arc(ox, oy + 8, 18, 0.2, Math.PI - 0.2); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
      }
    };
    const drawMascotBody = (label, x, y, sc, idx) => {
      const b = bo(label), bob = Math.sin(t * 4.5 + idx * 1.9) * 10;
      g.save(); g.translate(x, y + bob); g.scale(sc, sc);
      // bóng đất
      E(0, 165, 115, 22, 'rgba(0,0,0,.3)', 0);
      // chân hoạt hình nhún
      const foot = Math.sin(t * 5 + idx) * 8;
      P([[-36, 95], [-44, 152 + foot]], { w: 14, col: INK }); E(-52, 155 + foot, 20, 11, '#f8fafc', 5);
      P([[36, 95], [44, 152 - foot]], { w: 14, col: INK }); E(52, 155 - foot, 20, 11, '#f8fafc', 5);
      if (/song|4g|5g|di dong|mang|loa/.test(b)) {
        // Cột sóng cam cầm loa phóng thanh đỏ đang hét "gọi xa"
        const hBars = [52, 94, 136, 178];
        hBars.forEach((bh, bi) => R(-82 + bi * 44, 96 - bh, 34, bh, '#f97316', 7));
        // tay phải cầm loa phóng thanh phát sóng âm
        P([[86, 10], [136, -12]], { w: 12, col: INK });
        g.save(); g.translate(152, -20); g.rotate(-0.18 + Math.sin(t * 9) * 0.08);
        P([[-24, -14], [38, -42], [38, 28], [-24, 12]], { close: 1, fill: '#ef4444', w: 6 });
        R(-34, -12, 16, 26, '#facc15', 5);
        g.strokeStyle = '#fde047'; g.lineWidth = 6;
        for (let w = 1; w <= 3; w++) { const wu = (t * 2.2 + w * 0.33) % 1; g.globalAlpha = 1 - wu; g.beginPath(); g.arc(46, -6, 16 + wu * 78, -0.58, 0.58); g.stroke(); }
        g.globalAlpha = 1; g.restore();
        P([[-84, 12], [-126, -18]], { w: 12, col: INK });
        drawCuteFace(10, 26, 'shout');
      } else if (/wifi|wi-fi|phat/.test(b)) {
        // Biểu tượng Wi-Fi xanh lá thân thiện tỏa sóng nhẹ
        g.strokeStyle = '#22c55e'; g.lineWidth = 22; g.lineCap = 'round';
        for (let r = 1; r <= 3; r++) {
          const pulse = Math.sin(t * 5 - r * 0.7) * 4;
          g.beginPath(); g.arc(0, 58, 52 + r * 42 + pulse, Math.PI * 1.22, Math.PI * 1.78); g.stroke();
        }
        R(-76, -34, 152, 134, '#22c55e', 9);
        P([[-76, 18], [-124, -26 + Math.sin(t * 6) * 14]], { w: 12, col: INK });
        P([[76, 18], [122, -16 - Math.sin(t * 6) * 14]], { w: 12, col: INK });
        drawCuteFace(0, 26, 'smile');
      } else if (/pin|nang luong/.test(b)) {
        R(-72, -80, 144, 180, '#22c55e', 9); R(-30, -104, 60, 26, '#94a3b8', 7);
        R(-50, -56, 100, 42, '#bbf7d0', 4);
        P([[-74, 12], [-120, -12]], { w: 12, col: INK }); P([[74, 12], [120, -12]], { w: 12, col: INK });
        drawCuteFace(0, 26, 'smile');
      } else if (/ai|nao|chip|may/.test(b)) {
        R(-82, -74, 164, 168, '#38bdf8', 10);
        for (let p = -2; p <= 2; p++) { R(p * 30 - 6, -98, 12, 24, '#0284c7', 3); R(p * 30 - 6, 94, 12, 24, '#0284c7', 3); }
        P([[-84, 10], [-126, -24]], { w: 12, col: INK }); P([[84, 10], [126, -24]], { w: 12, col: INK });
        drawCuteFace(0, 12, 'smile');
      } else if (/tien|xu|vi|gia/.test(b)) {
        E(0, 4, 96, 96, '#facc15', 9); E(0, 4, 72, 72, '#fde047', 4);
        P([[-96, 8], [-134, -22]], { w: 12, col: INK }); P([[96, 8], [134, -22]], { w: 12, col: INK });
        drawCuteFace(0, 6, 'smile');
      } else if (/khien|bao mat|khoa/.test(b)) {
        P([[-82, -74], [82, -74], [78, 30], [0, 108], [-78, 30]], { close: 1, fill: '#3b82f6', w: 9 });
        P([[-84, 6], [-126, -20]], { w: 12, col: INK }); P([[84, 6], [126, -20]], { w: 12, col: INK });
        drawCuteFace(0, 4, 'smile');
      } else {
        const bgC = idx === 0 ? '#f97316' : '#a855f7';
        R(-86, -74, 172, 170, bgC, 12);
        P([[-86, 12], [-128, -22]], { w: 12, col: INK }); P([[86, 12], [128, -22]], { w: 12, col: INK });
        drawCuteFace(0, 12, idx === 0 ? 'shout' : 'smile');
      }
      g.restore();
    };
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .45);
      if (t < m) return;
      const pop = back((t - m) / .38);
      const mx = n === 1 ? QM : (NG ? (QM + (i === 0 ? -360 : 360)) : (QM + (i === 0 ? -245 : 245)));
      const my = NG ? 445 : 535;
      const sc = n === 1 ? (NG ? 1.2 : 1.15) : (NG ? 1.05 : 0.88);
      drawMascotBody(r.a + ' ' + r.b, mx, my, sc * pop, i);
      // bong bóng lời nói / nhãn trên đầu mascot
      const tagTxt = r.a.toUpperCase();
      const subTxt = r.b || '';
      const bw = Math.min(n === 1 ? 660 : (NG ? 480 : 410), 420), by = my - (NG ? 215 : 210);
      g.save(); g.translate(mx, by); g.scale(pop, pop);
      FR(-bw / 2 + 8, -50, bw, subTxt ? 116 : 82, INK);
      R(-bw / 2, -58, bw, subTxt ? 116 : 82, '#fffdf6', 8);
      TT(tagTxt, 0, subTxt ? -18 : -16, coVua(tagTxt, 34, bw - 36, 800, FTT), { col: i === 0 ? '#ea580c' : '#16a34a' });
      if (subTxt) {
        const sl = goi(subTxt, 25, bw - 36, 700).slice(0, 1);
        TX(sl[0] || subTxt, 0, 26, coVua(sl[0] || subTxt, 25, bw - 36, 700), { w: 700, col: INK });
      }
      g.restore();
    });
    if (n === 2) {
      const vp = back((t - (B.moc[1] ?? B.t0 + .45)) / .3);
      g.save(); g.translate(QM, NG ? 450 : 540); g.scale(vp, vp);
      E(0, 0, 56, 56, '#facc15', 8);
      TT('VS', 0, 4, 48, { col: '#dc2626' });
      g.restore();
    }
  },
  // 11. PHÁT SÓNG: nguồn phát trên trời tỏa vòng sóng đồng tâm tới các trạm/người dưới đất + chữ SFX truyện tranh!
  phatsong(B, t) {
    const u0 = back((t - B.t0) / .35);
    FR(0, 0, QW, QH, grad(0, 0, 0, QH, '#0284c7', '#7dd3fc', '#e0f2fe'));
    mayQ(NG ? 180 : 80, 180, 1.0); mayQ(NG ? 1420 : 720, 150, 1.1);
    // đồi xanh ở đáy
    const hillY = NG ? 610 : 760;
    g.fillStyle = '#4ade80'; g.beginPath(); g.moveTo(0, hillY); g.quadraticCurveTo(QW * 0.5, hillY - 90, QW, hillY); g.lineTo(QW, QH); g.lineTo(0, QH); g.fill();
    g.fillStyle = '#22c55e'; g.beginPath(); g.moveTo(0, hillY + 95); g.quadraticCurveTo(QW * 0.5, hillY + 20, QW, hillY + 95); g.lineTo(QW, QH); g.lineTo(0, QH); g.fill();
    if (B.ten) {
      const S = B.ten.toUpperCase(), wB = Math.min(QW - 100, 880);
      g.save(); g.translate(QM, NG ? 76 : 164); g.scale(u0, u0);
      FR(-wB / 2 + 8, -36, wB, 76, INK); R(-wB / 2, -44, wB, 76, '#fffdf6', 8);
      TT(S, 0, -4, coVua(S, 40, wB - 48, 800, FTT), { col: '#0f172a' }); g.restore();
    }
    const srcX = QM, srcY = NG ? 265 : 395;
    // sóng đồng tâm tỏa liên tục từ nguồn phát
    for (let r = 0; r < 5; r++) {
      const ru = (t * 0.85 + r * 0.2) % 1;
      const rad = 70 + ru * (NG ? 520 : 500);
      g.save(); g.globalAlpha = (1 - ru) * 0.82;
      g.strokeStyle = r % 2 === 0 ? '#facc15' : '#22c55e'; g.lineWidth = 10 - ru * 4;
      g.beginPath(); g.arc(srcX, srcY, rad, 0.12 * Math.PI, 0.88 * Math.PI); g.stroke();
      g.restore();
    }
    // nguồn phát: máy bay hoạt hình
    const hover = Math.sin(t * 2.8) * 10;
    g.save(); g.translate(srcX, srcY + hover); g.rotate(-0.04 + Math.sin(t * 2) * 0.02);
    const ps = NG ? 0.95 : 0.9; g.scale(ps, ps);
    P([[-260, -10], [-330, -125], [-270, -125], [-170, -45]], { close: 1, fill: '#ef4444', w: 8 });
    P([[-290, -40], [220, -40], [320, 6], [230, 48], [-250, 48]], { close: 1, fill: '#f8fafc', w: 8 });
    P([[-30, 42], [-120, 128], [-30, 128], [100, 42]], { close: 1, fill: '#cbd5e1', w: 7 });
    for (let i = 0; i < 6; i++) E(-175 + i * 62, 0, 10, 12, '#0ea5e9', 3);
    g.restore();
    // chữ SFX nổi truyện tranh
    const sfxLine = B.d.find(r => /tieng|sfx|keu|am|chu/i.test(bo(r.a)));
    const sfxTxt = (sfxLine ? (sfxLine.b || sfxLine.a) : 'ALÔÔÔ!').toUpperCase();
    const sfxPop = 0.92 + Math.sin(t * 8) * 0.08;
    g.save(); g.translate(srcX + (NG ? 245 : 195), srcY - 58 + hover); g.rotate(0.14); g.scale(sfxPop, sfxPop);
    TT(sfxTxt, 0, 0, coVua(sfxTxt, 56, 360, 900, FTT), { col: '#facc15', vien: 12, vm: INK });
    g.restore();
    // các trạm thu sóng bên dưới
    const towers = NG ? [390, 960, 1530] : [200, 540, 880];
    const destLine = B.d.find(r => /dich|tram|nhan/i.test(bo(r.a)));
    const labels = destLine && destLine.b ? destLine.b.split(/[,;]/).map(s => s.trim()).filter(Boolean) : B.d.map(r => r.a).filter(Boolean);
    towers.forEach((tx, ti) => {
      const m = B.moc[ti] ?? (B.t0 + ti * .32);
      if (t < m) return;
      const pop = back((t - m) / .35);
      const ty = hillY + (ti === 1 ? -16 : 14);
      g.save(); g.translate(tx, ty); g.scale(pop, pop);
      P([[-46, 85], [0, -145], [46, 85]], { w: 11, col: '#334155' });
      P([[-32, 20], [32, 20]], { w: 7, col: '#334155' });
      P([[-22, -45], [22, -45]], { w: 7, col: '#334155' });
      E(0, -162, 26, 26, ti === 1 ? '#f97316' : '#ef4444', 6);
      E(-8, -166, 4, 4, '#fff', 0); E(8, -166, 4, 4, '#fff', 0);
      const lbl = (labels[ti] || ('TRẠM ' + (ti + 1))).toUpperCase();
      R(-110, 92, 220, 48, '#fffdf6', 6);
      TX(lbl, 0, 118, coVua(lbl, 26, 196, 800), { w: 800, col: INK });
      g.restore();
    });
  },
  // 12. MẶT CẮT: sơ đồ X-quang nhiều tầng (Vệ tinh -> Ăng-ten nóc máy bay -> Khoang hành khách) có tia tín hiệu chạy!
  matcat(B, t) {
    const items = B.d.slice(0, 3), u0 = back((t - B.t0) / .35);
    FR(0, 0, QW, QH, grad(0, 0, 0, QH, '#020617', '#0f172a', '#0284c7'));
    for (let i = 0; i < 40; i++) E((i * 197 + 40) % QW, (i * 89 + 20) % (QH * 0.42), 2.5, 2.5, '#fff', 0);
    if (B.ten) {
      const S = B.ten.toUpperCase(), wB = Math.min(QW - 100, 880);
      g.save(); g.translate(QM, NG ? 76 : 164); g.scale(u0, u0);
      FR(-wB / 2 + 8, -36, wB, 76, INK); R(-wB / 2, -44, wB, 76, '#38bdf8', 8);
      TT(S, 0, -4, coVua(S, 40, wB - 48, 800, FTT), { col: '#0f172a' }); g.restore();
    }
    const tiers = [
      { y: NG ? 225 : 335, bg: '#1e3a8a', badge: '#facc15', icon: '🛰️', def: 'VỆ TINH QUỸ ĐẠO' },
      { y: NG ? 425 : 560, bg: '#0f766e', badge: '#4ade80', icon: '📡', def: 'ĂNG-TEN NÓC MÁY BAY' },
      { y: NG ? 625 : 785, bg: '#1d4ed8', badge: '#38bdf8', icon: '📱', def: 'KHOANG HÀNH KHÁCH' },
    ];
    // tia tín hiệu chạy dọc giữa các tầng
    for (let i = 0; i < 2; i++) {
      const y1 = tiers[i].y + 52, y2 = tiers[i + 1].y - 52;
      g.save(); g.setLineDash([14, 10]); g.lineDashOffset = -t * 70;
      P([[QM, y1], [QM, y2]], { w: 8, col: '#4ade80' });
      g.restore();
      const dotY = mix(y1, y2, (t * 1.4 + i * 0.5) % 1);
      E(QM, dotY, 12, 12, '#fde047', 4);
    }
    const cardW = NG ? 1160 : 880, cardH = NG ? 124 : 146;
    tiers.forEach((tr, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .36);
      if (t < m) return;
      const pop = back((t - m) / .35), r = items[i] || { a: tr.def, b: '' };
      g.save(); g.translate(QM, tr.y); g.scale(pop, pop);
      FR(-cardW / 2 + 12, -cardH / 2 + 12, cardW, cardH, 'rgba(0,0,0,.45)');
      g.beginPath(); g.roundRect(-cardW / 2, -cardH / 2, cardW, cardH, 22);
      g.fillStyle = tr.bg; g.fill(); g.lineWidth = 6; g.strokeStyle = tr.badge; g.stroke();
      E(-cardW / 2 + 78, 0, 42, 42, tr.badge, 5);
      TX(tr.icon, -cardW / 2 + 78, 4, 42, { w: 700 });
      const title = (r.b || r.a || tr.def).toUpperCase();
      TX(r.a.toUpperCase(), -cardW / 2 + 148, -22, coVua(r.a.toUpperCase(), 26, cardW - 220, 800), { al: 'left', w: 800, col: tr.badge });
      const ls = goi(r.b || title, 34, cardW - 220, 800).slice(0, 1);
      TX(ls[0] || title, -cardW / 2 + 148, 22, coVua(ls[0] || title, 34, cardW - 220, 800), { al: 'left', w: 800, col: '#ffffff' });
      g.restore();
    });
  },
  // 13. BÓNG NGHĨ: đám mây suy nghĩ khổng lồ với minh họa/ý chính bên trong + 2 nhân vật phản ứng bên dưới!
  bongnghi(B, t) {
    const u0 = back((t - B.t0) / .38);
    FR(0, 0, QW, QH, grad(0, 0, 0, QH, '#bae6fd', '#e0f2fe', '#fef9c3'));
    const cx = QM, cy = NG ? 285 : 350, rx = NG ? 540 : 420, ry = NG ? 185 : 225;
    // đám mây suy nghĩ khổng lồ
    g.save(); g.translate(cx, cy); g.scale(u0, u0);
    const puffs = [[-.72, .05, .36], [-.44, -.44, .42], [0, -.52, .46], [.46, -.42, .42], [.74, .06, .35], [.48, .48, .38], [0, .54, .40], [-.48, .46, .38]];
    for (const strokePass of [1, 0]) {
      g.fillStyle = strokePass ? INK : '#fffdf6';
      for (const [px, py, pr] of puffs) {
        g.beginPath(); g.ellipse(px * rx, py * ry, pr * rx * 0.65 + (strokePass ? 9 : 0), pr * ry * 0.92 + (strokePass ? 9 : 0), 0, 0, Math.PI * 2); g.fill();
      }
      g.beginPath(); g.ellipse(0, 0, rx * 0.78, ry * 0.78, 0, 0, Math.PI * 2); g.fill();
    }
    if (B.ten) {
      const ls = goi(B.ten.toUpperCase(), NG ? 42 : 40, rx * 1.32, 800).slice(0, 2);
      ls.forEach((ln, li) => TT(ln, 0, -48 + li * 48, coVua(ln, NG ? 42 : 40, rx * 1.32, 800, FTT), { col: '#0f172a' }));
    }
    const items = B.d.slice(0, 3);
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .34);
      if (t < m) return;
      const pop = back((t - m) / .3);
      const yy = 46 + i * 52;
      if (yy > ry * 0.78) return;
      g.save(); g.translate(0, yy); g.scale(pop, pop);
      const txt = r.b ? `${r.a}: ${r.b}` : r.a;
      TX('• ' + txt, 0, 0, coVua('• ' + txt, 30, rx * 1.3, 800), { w: 800, col: i === 0 ? '#dc2626' : '#1d4ed8' });
      g.restore();
    });
    g.restore();
    // bong bóng tròn nhỏ nối xuống nhân vật
    for (const [bx, by, br] of [[NG ? 740 : 410, NG ? 485 : 590, 24], [NG ? 670 : 350, NG ? 535 : 645, 14]]) E(bx, by, br, br, '#fffdf6', 6);
    // 2 nhân vật phản ứng bên dưới
    dungQ(NG ? 560 : 280, QH - 32, NG ? 1.15 : .88, { dang: 'nu_no', cam: 'ngac', f: 1, p: { ...GOC, look: .4, aF: [48, 168] } });
    dungQ(NG ? 1360 : 800, QH - 32, NG ? 1.18 : .90, { dang: B.ai && DANG[B.ai] ? B.ai : 'host_tai_nghe', cam: 'cuoi', f: -1, p: { ...GOC, look: -.4, aF: [52, 165] } });
    // dấu ??? nổi cạnh nhân vật thắc mắc
    const qp = 0.9 + Math.sin(t * 7) * 0.1;
    g.save(); g.translate(NG ? 420 : 155, QH - (NG ? 390 : 365)); g.rotate(-0.15); g.scale(qp, qp);
    TT('???', 0, 0, 52, { col: '#facc15', vien: 10, vm: INK }); g.restore();
  },
  // 14. HỎI ĐÁP: nền tia sáng truyện tranh + 2 nhân vật đối đáp bong bóng thoại pop tuần tự!
  hoidap(B, t) {
    const u0 = back((t - B.t0) / .35);
    FR(0, 0, QW, QH, '#2563eb');
    for (let i = 0; i < 20; i++) {
      if (i % 2) continue;
      const a0 = i / 20 * Math.PI * 2 + t * 0.1, a1 = (i + 1) / 20 * Math.PI * 2 + t * 0.1;
      g.fillStyle = '#3b82f6';
      g.beginPath(); g.moveTo(QM, QH * .5); g.lineTo(QM + Math.cos(a0) * 1600, QH * .5 + Math.sin(a0) * 1600); g.lineTo(QM + Math.cos(a1) * 1600, QH * .5 + Math.sin(a1) * 1600); g.closePath(); g.fill();
    }
    if (B.ten) {
      const S = B.ten.toUpperCase(), wB = Math.min(QW - 100, 880);
      g.save(); g.translate(QM, NG ? 82 : 164); g.scale(u0, u0);
      FR(-wB / 2 + 8, -38, wB, 78, INK); R(-wB / 2, -46, wB, 78, '#facc15', 8);
      TT(S, 0, -6, coVua(S, 42, wB - 48, 800, FTT), { col: INK }); g.restore();
    }
    const items = B.d.slice(0, 3);
    let curY = NG ? 190 : 258;
    items.forEach((r, i) => {
      const m = B.moc[i] ?? (B.t0 + i * .42);
      if (t < m) return;
      const pop = back((t - m) / .3), isLeft = i % 2 === 0;
      const bw = NG ? 760 : 680;
      const label = (r.a || '').toUpperCase(), body = r.b || r.a;
      const ls = goi(body, 30, bw - 64, 800).slice(0, 2);
      const bh = ls.length > 1 ? 136 : 108;
      const bx = isLeft ? (NG ? 450 : 54) : (QW - bw - (NG ? 450 : 54));
      const by = curY;
      curY += bh + 28;
      g.save(); g.translate(bx + bw / 2, by + bh / 2); g.scale(pop, pop);
      FR(-bw / 2 + 10, -bh / 2 + 10, bw, bh, INK);
      g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, 26);
      g.fillStyle = i === 2 ? '#fef08a' : (isLeft ? '#ffffff' : '#dcfce7'); g.fill();
      g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
      TX(label + ':', -bw / 2 + 32, -bh / 2 + 32, 24, { al: 'left', w: 900, col: i === 2 ? '#b91c1c' : (isLeft ? '#2563eb' : '#15803d') });
      ls.forEach((ln, li) => TX(ln, -bw / 2 + 32, -bh / 2 + 72 + li * 36, coVua(ln, 30, bw - 64, 800), { al: 'left', w: 800, col: INK }));
      g.restore();
    });
    dungQ(NG ? 220 : 230, QH - 32, NG ? 1.15 : .88, { dang: 'nu_no', cam: 'ngac', f: 1, p: { ...GOC, look: .4, aF: [42, 165] } });
    dungQ(NG ? 1700 : 850, QH - 32, NG ? 1.18 : .90, { dang: B.ai && DANG[B.ai] ? B.ai : 'host_tai_nghe', cam: 'cuoi', f: -1, p: { ...GOC, look: -.4, aF: [52, 165] } });
  },
};
/* ---------- khung giải thích ---------- */
const doSo = s => /^[-−–]|^(không|chưa|thiếu|mất|hết|0\b|phạt|nợ|trả thêm|tính riêng|đóng thêm)/i.test(String(s).trim()), xanhSo = s => /^\+?[\d.,]+|^(có|đủ|xong|được|đã)/i.test(String(s).trim());
const veDau = (dau, t) => {if (dau) { const u = t - dau.t, b = 1 + 1.6 * (1 - ez(u / .16)), s = dau.s.toUpperCase(), z = coVua(s, 64, 560, 800, FTT), w = voiFont(FTT, () => { g.font = `800 ${z}px ${FT}`; return g.measureText(s).width; }) / 2 + 36; g.save(); g.translate(NG ? 1545 : 390, NG ? 190 : 898); g.rotate(-.05); g.scale(b, b); g.globalAlpha = cl(u / .1); g.fillStyle = 'rgba(255,253,246,.95)'; g.fillRect(-w, -62, w * 2, 124); P([[-w, -62], [w, -62], [w, 62], [-w, 62]], { close: 1, w: 11, col: RED }); TT(s, 0, 3, z, { col: RED }); g.globalAlpha = 1; g.restore(); } };
function veKhung(B, t) { if (ADU[B.kieu]) { T = t; ADU[B.kieu](B, t); if (B.kieu !== 'hoadon') veDau(B.dau.filter(d => t >= d.t).pop(), t); return; } // vẽ trong khung 1080 x 1010
  const n = B.d.length, hien = B.moc.filter(m => t >= m).length, moi = B.moc.reduce((a, m, i) => t >= m && t < m + 1.3 ? i : a, -1), k = back((t - B.t0) / .4) * (NG ? 1.04 : 1), dau = B.dau.filter(d => t >= d.t).pop(), gc = B.ghichu ? 46 : 14;
  const tieu = B.ten ? 120 : 26, cao = B.kieu === 'cot' ? 660 : Math.min(716, tieu + gc + Math.max(2, n) * (B.kieu === 'sosanh' ? 118 : 112) + 8), y0 = Math.max(48, (770 - cao) / 2), hh = (cao - tieu - gc) / Math.max(n, B.kieu === 'cot' ? 1 : 2), X0 = 52, RW = 960;
  const gy = NG ? y0 + cao / 2 : 420; B.o = { y0, tieu, hh, gy }; g.save(); g.translate(NG ? 650 : 480, NG ? QH / 2 - 8 : 420); g.scale(k * (NG ? 1 : .86), k * (NG ? 1 : .86)); g.rotate(-.008); /* bản dọc: thu lại, chừa cột nút bên phải của TikTok */ g.translate(-540, -gy); FR(X0 + 22, y0 + 22, RW + 2, cao + 2, INK); R(X0, y0, RW, cao, '#fffdf6', 9);
  if (B.ten) { const s = B.ten.toUpperCase(), z = coVua(s, 52, 850, 800, FTT); TT(s, 532, y0 + 62, z); P([[94, y0 + 110], [970, y0 + 110]], { w: 5 }); }
  const Y = y0 + tieu, danh = (i, y, h) => { if (i === moi) { g.globalAlpha = .55 * (1 - ez((t - B.moc[i] - .9) / .4)); const w = (RW - 40) * ez((t - B.moc[i]) / .22); FR(X0 + 20, y + 5, w, h - 10, '#ffe08a'); g.globalAlpha = 1; } };
  if (B.kieu === 'cot') { const so = B.d.map(r => parseFloat(String(r.b).replace(/\.(?=\d{3})/g, '').replace(',', '.').replace(/[^\d.]/g, '')) || 0), mx = Math.max(...so, 1), w = Math.min(210, 820 / n * .62), day = y0 + cao - gc - 92, dai = day - Y - 78; P([[110, day], [954, day]], { w: 8 });
    B.d.forEach((r, i) => { if (t < B.moc[i]) return; const u = back((t - B.moc[i]) / .7), x = 532 + (i - (n - 1) / 2) * (840 / n), h = Math.max(10, dai * so[i] / mx * u); R(x - w / 2, day - h, w, h, r.dam ? RED : ['#7cc6a0', '#e88b3a', BLUE, '#8d5a86', YEL][i % 5], 8); const z = coVua(r.b, 54, 840 / n - 16); TX(r.b, x, day - h - 40, z, { w: 800, col: doSo(r.b) || r.dam ? RED : INK }); const l = goi(r.a, 36, 840 / n - 20, 700); l.slice(0, 2).forEach((s, q) => TX(s, x, day + 32 + q * 40, 36)); });
  } else if (B.kieu === 'sosanh') { const gi = 532; B.d.forEach((r, i) => { const y = Y + i * hh, a = ez((t - B.moc[i]) / .2); if (a <= 0) return; g.globalAlpha = a; if (i === 0) { R(84, y + 8, 436, hh - 18, '#fbd9d2', 6); R(544, y + 8, 436, hh - 18, '#d5eedd', 6); TT(r.a.toUpperCase(), 302, y + hh / 2, coVua(r.a.toUpperCase(), 44, 400, 800, FTT), { col: RED }); TT(r.b.toUpperCase(), 762, y + hh / 2, coVua(r.b.toUpperCase(), 44, 400, 800, FTT), { col: GREEN }); } else { danh(i, y, hh); g.globalAlpha = a; for (const [s, x] of [[r.a, 302], [r.b, 762]]) { if (x > gi && t < B.moc[i] + .45) continue; const l = goi(s, 41, 400, 700).slice(0, 2); l.forEach((q, z) => TX(q, x, y + hh / 2 + (z - (l.length - 1) / 2) * 46, 41, { w: x > gi ? 800 : 600 })); } P([[94, y + hh], [970, y + hh]], { w: 2, col: '#cfc6b4', jit: 1 }); } g.globalAlpha = 1; }); P([[gi, Y + 8], [gi, y0 + cao - gc]], { w: 5 });
  } else if (B.kieu === 'moc') { P([[150, Y + hh / 2], [150, Y + hh * (Math.max(1, hien) - .5)]], { w: 9 }); B.d.forEach((r, i) => { const y = Y + (i + .5) * hh, a = ez((t - B.moc[i]) / .2); if (a <= 0) return; danh(i, y - hh / 2, hh); g.globalAlpha = a; const z = back((t - B.moc[i]) / .3); E(150, y, 24 * z, 24 * z, r.dam ? RED : YEL, 8); const s1 = coVua(r.a, 44, 250); TX(r.a, 200, y, s1, { al: 'left', w: 800 }); const l = goi(r.b || '', 42, 480, 600).slice(0, 2); l.forEach((s, q) => TX(s, 478, y + (q - (l.length - 1) / 2) * 48, 42, { al: 'left', w: 600, col: doSo(r.b) ? RED : INK })); g.globalAlpha = 1; });
  } else B.d.forEach((r, i) => { const y = Y + (i + .5) * hh, a = ez((t - B.moc[i]) / .2); if (a <= 0) return; danh(i, y - hh / 2, hh); g.globalAlpha = a; let x = 98; const z = back((t - B.moc[i] - .16) / .28), sau = t > B.moc[i] + .16;
    if (B.kieu === 'ds') { const xau = /^[✗xX✕]\s/.test(r.a) || r.xau, tot = /^[✓✔v]\s/.test(r.a); const chu = r.a.replace(/^[✗✕✓✔xXv]\s+/, ''); if (sau) { g.save(); g.translate(138, y); g.scale(z, z); if (xau) { P([[-22, -22], [22, 22]], { w: 12, col: RED }); P([[22, -22], [-22, 22]], { w: 12, col: RED }); } else if (tot) P([[-24, 2], [-6, 22], [28, -24]], { w: 12, col: GREEN }); else { E(0, 0, 34, 34, YEL, 7); TX('' + (i + 1), 0, 2, 40, { w: 800 }); } g.restore(); } x = 196; const l = goi(chu, 45, r.b ? 480 : 760, 700).slice(0, 2); l.forEach((s, q) => TX(s, x, y + (q - (l.length - 1) / 2) * 50, 45, { al: 'left' })); }
    else { if (r.dam) P([[94, y - hh / 2 + 2], [970, y - hh / 2 + 2]], { w: 5 }); g.font = `800 52px ${FT}`; const wb = g.measureText(r.b || '').width, s1 = coVua(r.a, r.dam ? 54 : 45, 850 - Math.min(wb, 440), r.dam ? 800 : 700); TX(r.a, x, r.sub ? y - 18 : y, s1, { al: 'left', w: r.dam ? 800 : 700 }); if (r.sub) TX(r.sub, x, y + 28, coVua(r.sub, 33, 520, 500), { al: 'left', w: 500, col: '#6d6660' }); }
    if (r.b && sau) { const s2 = coVua(r.b, r.dam ? 68 : 52, 440); g.save(); g.translate(968, y); g.scale(z, z); TX(r.b, 0, 0, s2, { al: 'right', w: 800, col: doSo(r.b) ? RED : xanhSo(r.b) || r.dam ? GREEN : INK }); g.restore(); } g.globalAlpha = 1; });
  if (B.ghichu) TX(B.ghichu, 94, y0 + cao - 30, coVua(B.ghichu, 28, 670, 500), { al: 'left', w: 500, col: '#6d6660' }); g.restore();
  veDau(dau, t);
  // người ló đầu, nét mặt đổi theo con số
  const r = hien ? B.d[hien - 1] : null, coDo = B.d.slice(0, hien).some(q => doSo(q.b)), cam = dau ? 'lo' : !r ? 'cuoi' : r.dam ? (coDo ? 'buon' : 'cuoi') : doSo(r.b) || r.xau || /^[✗xX]\s/.test(r.a) ? (hien > 2 ? 'lo' : 'buon') : 'cuoi', kq = back((t - B.t0 - .3) / .4), nhay = moi >= 0 ? -Math.abs(Math.sin((t - B.moc[moi]) * 9)) * 12 * (1 - ez((t - B.moc[moi]) / .6)) : 0;
  const choLen = DANG[B.ai] && DANG[B.ai].cho ? (NG ? -330 : -200) : 0; // chó thấp hơn người, nhấc lên cho ló đầu
  g.save(); g.translate(NG ? 1545 : 862, (NG ? 1700 - 540 * kq + nhay : 1480 - 290 * kq + nhay) + choLen * kq); g.scale(NG ? 1.7 : 1.08, NG ? 1.7 : 1.08); sd = 300; nguoiQ({ dang: B.ai, f: -1, p: { ...GOC, look: .35, ly: r && !dau ? -5 : 0, tilt: dau ? 7 : 0, aF: dau ? [112, 206] : cam == 'cuoi' ? [50, 165] : [30, 170], aB: dau ? [-112, -206] : [-30, -10] }, cam, noi: 0, ph: .2 }); g.restore();
}

/* ---------- mảng miếng ---------- */
function villaQ(t, n, x, day, s) { const gap = .34, cols = ['#7cc6a0', '#8fd0ae']; g.save(); g.translate(x, day); g.scale(s, s); let y = 0; for (let i = 0; i < n; i++) { if (t < i * gap) break; const k = back((t - i * gap) / .3), h = 96 * k, w = 300 - i * 8; R(-w / 2, y - h, w, h, cols[i % 2], 7); if (k > .8) for (const q of [-90, 0, 90]) { if (i == 0 && q == 0) R(-24, y - 74, 48, 74, '#8a5a34', 5); else R(q - 22, y - 72, 44, 44, '#fff3b8', 5); } P([[-w / 2 - 14, y - 8], [w / 2 + 14, y - 8]], { w: 8 }); y -= h; } if (t > (n - 1) * gap + .2) P([[-160, y], [0, y - 80 * back((t - (n - 1) * gap - .2) / .3)], [160, y]], { close: 1, fill: RED, w: 8 }); g.restore(); }
function nghiQ(k, t, X, Y) { const a = back((t - k.t0) / .35) * (1 - ez((t - k.t1 + .15) / .15)); if (a <= 0) return; const le = NG ? 295 : 250, cx = X < QM ? Math.min(X + le, QW - 280) : Math.max(X - le, 280), cy = NG ? 165 : 172, R0 = 158; for (const [q, z] of [[.1, 9], [.28, 14], [.46, 20]]) E((X + (X < QM ? 34 : -34)) + (cx - X) * q, Y - 12 + (cy - Y) * q, z * a, z * a, '#fff', 6); cloud(cx, cy, R0, a); if (a < .6) return; const u = t - k.t0 - .3, b = bo(k.s), so = +(k.s.match(/\d+/) || [0])[0];
  if (/nha lau|biet thu|xay nha|can nha|nha \d|tang/.test(b)) { const n = Math.min(7, so || 4); villaQ(u, n, cx, cy + 108, Math.min(.6, 2.35 / (n + 1))); }
  else { const v = k.v; if (v && k.s.split(/\s+/).length <= 4) { g.save(); g.translate(cx, cy + 4); const z = .34 * back(u / .3); g.scale(z, z); VE_VAT[v](); g.restore(); } else { const l = goi(k.s, 46, 280, 800).slice(0, 3); l.forEach((s, i) => TX(s, cx, cy + (i - (l.length - 1) / 2) * 56, 46, { w: 800 })); } } }
function cloud(x, y, r, k) { g.save(); g.translate(x, y); g.scale(k, k); const p = [[-.9, .1, .5], [-.5, -.45, .55], [.1, -.6, .6], [.65, -.35, .55], [.95, .15, .48], [.5, .5, .55], [-.1, .6, .6], [-.6, .48, .5]]; for (const q of [1, 0]) { g.fillStyle = q ? INK : '#fff'; for (const [a, b, c] of p) { g.beginPath(); g.arc(a * r, b * r, c * r + (q ? 7 : 0), 0, 7); g.fill(); } } g.fillRect(-r * .8, -r * .5, r * 1.6, r); g.restore(); }
function phuKienQ(tl, S, t, vt) { tl.pk.filter(k => k.ci === S.ci && t >= k.t0 && t < k.t1).forEach(k => { const u = t - k.t0, ra = 1 - ez((t - k.t1 + .18) / .18);
  if (k.loai === 'nghi') { const v = vt(k.ai); nghiQ(k, t, v[0], v[1]); }
  if (k.loai === 'so') { const a = back(u / .3) * ra, do_ = doSo(k.s), z = coVua(k.s, 78, 800), w = (g.font = `800 ${z}px ${FT}`, g.measureText(k.s).width) / 2 + 44; g.save(); g.translate(QM, (NG ? 150 : 260) - 14 * ez(u)); g.scale(a, a); R(-w, -72, w * 2, 144, do_ ? '#fde3dd' : '#e6f6ec', 9); TX(k.s, 0, 4, z, { w: 800, col: do_ ? RED : GREEN }); g.restore(); }
  if (k.loai === 'dem') { const q = Math.floor(u / .9), n = k.n - q, v = u % .9; if (n > 0) { const z = 1.5 - .5 * ez(v / .22); g.save(); g.translate(QW - 190, NG ? 160 : 190); g.scale(z, z); E(0, 0, 92, 92, YEL, 10); TX('' + n, 0, 6, 120, { w: 800 }); g.restore(); } }
  if (k.loai === 'the') { const a = back(u / .3) * ra; g.fillStyle = `rgba(20,16,16,${.58 * cl(a)})`; g.fillRect(0, 0, QW, QH); const d = k.d.slice(1), cao = 130 + d.reduce((z, s) => z + (s.length > 24 ? 84 : 104), 0) + 30; g.save(); g.translate(QM, NG ? 405 : 480); g.scale(a, a); g.rotate(.012); FR(-430, -cao / 2 + 20, 900, cao, INK); R(-450, -cao / 2, 900, cao, '#fffdf6', 10); FR(-445, -cao / 2 + 5, 890, 112, RED); const s0 = k.d[0].toUpperCase(); TT(s0, 0, -cao / 2 + 62, coVua(s0, 58, 820, 800, FTT), { col: '#fff' }); let y = -cao / 2 + 130; d.forEach((s, i) => { const h = s.length > 24 ? 84 : 104, b = back((u - .25 - i * .3) / .25); y += h; if (b <= 0) return; g.save(); g.translate(0, y - h / 2 + 8); g.scale(b, b); TX(s, 0, 0, coVua(s, s.length > 24 ? 46 : 64, 820), { w: 800, col: i === 0 || i === d.length - 1 ? RED : INK }); g.restore(); }); g.restore(); } }); }
function bongQ(b, t, X, Yd, f) { const k = back((t - b.t0) / .28) * (1 - ez((t - b.t1 + .15) / .15)); if (k <= 0) return; const rawBs = boThe(b.s); if (!rawBs) return; const m = rawBs.match(/^(.*?)\s*\(([^)]+)\)\s*$/), chu = m ? m[1] : rawBs, sub = m && m[2], to = chu === chu.toUpperCase() && /\p{L}/u.test(chu), size = to ? 58 : chu.length > 70 ? 38 : 42, dong = goi(chu, size, NG ? 640 : 500, to ? 800 : 700); let w = 0; g.font = `${to ? 800 : 700} ${size}px ${FT}`; dong.forEach(l => w = Math.max(w, g.measureText(l).width)); if (sub) { g.font = `500 30px ${FT}`; w = Math.max(w, g.measureText(sub).width); } w += 72; const h = dong.length * size * 1.28 + (sub ? 44 : 0) + 44; let y = Math.max(24, Yd - h - 46), x = cl(X - w * (f > 0 ? .42 : .58), 24, QW - 24 - w); const ty = Math.max(y + h + 22, Math.min(Yd - 6, y + h + 40)), tx = cl(X, x + 58, x + w - 58);
  g.save(); g.translate(tx, ty); g.scale(k, k); if (to) g.rotate(Math.sin(t * 40) * .012 * (t - b.t0 < .7 ? 1 : 0)); g.translate(-tx, -ty); g.beginPath(); g.roundRect(x, y, w, h, 28); g.fillStyle = to ? '#fff3c9' : b.dt ? '#f1e2f0' : '#fff'; g.fill(); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.moveTo(tx - 22, y + h - 5); g.lineTo(tx, ty); g.lineTo(tx + 22, y + h - 5); g.fillStyle = to ? '#fff3c9' : b.dt ? '#f1e2f0' : '#fff'; g.fill(); g.beginPath(); g.moveTo(tx - 22, y + h); g.lineTo(tx, ty); g.lineTo(tx + 22, y + h); g.lineJoin = 'round'; g.stroke(); dong.forEach((l, i) => TX(l, x + w / 2, y + 24 + size * .64 + i * size * 1.28, size, { w: to ? 800 : 700 })); if (sub) TX(sub, x + w / 2, y + h - 38, 30, { w: 500, col: '#6d6660' }); g.restore(); }
function ketQ(S, t, tl) { const u = t - S.t0; FR(0, 0, QW, QH, YEL); g.fillStyle = 'rgba(255,255,255,.17)'; for (let i = 0; i < 14; i++) { const a = i * Math.PI / 7 + u * .08; g.beginPath(); const ky = NG ? 430 : 640; g.moveTo(QM, ky); g.lineTo(QM + Math.cos(a) * 1400, ky + Math.sin(a) * 1400); g.lineTo(QM + Math.cos(a + .2) * 1400, ky + Math.sin(a + .2) * 1400); g.fill(); } const L = S.ket.filter(s => !/\?$/.test(s)), H_ = S.ket.find(s => /\?$/.test(s)), a = back(u / .35); g.save(); g.translate(QM, NG ? 270 : 150); g.scale(a, a); L.slice(0, 2).forEach((s, i) => TT(s, 0, (i - (Math.min(2, L.length) - 1) / 2) * 94, coVua(s, 72, 960, 800, FTT), { col: i ? '#b32a16' : INK })); g.restore();
  const v = Object.keys(tl.kb.vai), c1 = tl.kb.chinh, c2 = v.find(x => ['me', 'bo'].includes(tl.kb.vai[x].dang)) || v.find(x => x !== c1); for (const [ten, x, f, s] of NG ? [[c1, 250, 1, 1.35], [c2, 1680, -1, 1.27]] : [[c1, c2 ? 380 : 540, 1, 1.15], [c2, 700, -1, 1.08]]) if (ten) { g.save(); g.translate(x, NG ? 775 : 965); g.scale(s, s); nguoiQ({ dang: tl.kb.vai[ten].dang, f, p: { ...GOC, ...(f > 0 ? { aF: [126, 160 + s_(9) * 18] } : {}) }, cam: 'cuoi', noi: 0, ph: f, balo: f > 0 }); g.restore(); }
  if (H_ && t > S.hoi) { const b = back((t - S.hoi) / .35), z = coVua(H_, 46, 820), w = (g.font = `800 ${z}px ${FT}`, g.measureText(H_).width) / 2 + 44; g.save(); g.translate(QM, NG ? 470 : 372); g.scale(b, b); R(-w, -54, w * 2, 108, '#fff', 9); TX(H_, 0, 3, z, { w: 800 }); g.restore(); }
  if (!['cu', 'tren'].includes(NHAN)) ketThuongHieu(S, t, tl); }

/* ---------- dựng khung hình ---------- */
function quayQ(S, cs, t, x0, w, z0) { const uRaw = Math.max(0, t - S.t0), u = cl(uRaw / Math.max(1.2, S.t1 - S.t0)), eu = ez(u), settle = 1 - Math.pow(1 - cl(uRaw / 0.22), 3), a = cs.A.find(q => q.ten === S.dich) || cs.A[0], st = tinh(a, t, 0), d = dauO(st.p, st.f), be = DANG[a.dang].be || 1; let z, cx, cy; if (S.co === 'can') { z = 1.22 + .08 * eu; cx = a.x + a.f * 60 + (S.lat ? -1 : 1) * (16 - 32 * eu); cy = QG + d[1] * QS * be + .1 * QH / z; } else if (S.co === 'chot') { const q = Math.max(0, T - S.t0), k = 1 - Math.exp(-q * 14), r = Math.exp(-q * 5); z = (NG ? 1.25 : 1.3) + .3 * k; cx = a.x + a.f * 30 + Math.sin(q * 61) * 16 * r; cy = QG + d[1] * QS * be + .04 * QH / z + Math.sin(q * 47 + 1) * 12 * r; } else if (S.co === 'trung') { z = (NG ? .9 : .92) + .05 * eu; cx = (a.x + QX) / 2 + (S.lat ? -1 : 1) * (18 - 36 * eu); cy = QG + d[1] * QS * be + .13 * QH / z; } else { z = (NG ? .83 : .76) + .045 * eu; cx = QX + (S.lat ? -1 : 1) * (20 - 40 * eu); cy = NG ? 1262 - QH / 2 / z : 675 + 40 * eu; } z *= 1 + (1 - settle) * 0.022; if (!NG) z *= ZQ; const hh = QH / 2 / z, theo = a.dc && a.dc.length ? a.dc.filter(q => t >= q.t0).pop() : null, xa = theo ? xaDi({ ten: theo.ai, dc: a.dc }, t) : 0; return { z, cx: cl(cx + Math.sin(t * 0.8) * 2.0, QM / z, WW - QM / z) + xa, cy: cl(cy + Math.cos(t * 0.65) * 1.4, hh, WH - hh) }; }
const NEN_TOI = '#15121b';
function nhanDau(s, x, y, u) { const k = back(u / .35); if (k <= 0) return; const z = s.length > 12 ? 34 : 40; g.save(); g.translate(x, y); g.scale(k, k); if (SK) TX(s, 0, 0, z, { w: 900, col: '#fff', vien: 13, vm: '#0d0b12' }); else { g.font = `900 ${z}px ${FT}`; const w = g.measureText(s).width / 2 + 24; R(-w, -z * .78, w * 2, z * 1.56, '#fffdf6', 6); TX(s, 0, 2, z, { w: 900 }); } g.restore(); } // nhãn chữ trên đầu người
function canhQ(tl, S, cs, nen, A, cam, t, bien, ox) { const K = KHO[khoaQ(nen, cs.gio)]; g.save(); g.translate(ox, QH / 2); g.scale(cam.z, cam.z); g.translate(-cam.cx, -cam.cy); if (K) for (let q = Math.floor((cam.cx - 1300) / WW); q <= Math.floor((cam.cx + 1300) / WW); q++) if (q === 0 || A.some(a => a.dc && a.dc.length)) g.drawImage(K.c, q * WW, 0); if (nen === 'may_bay') { MAYBAY(t, cs.t0); g.restore(); return; }
  const san = nen === 'san_khau'; if (san) { g.save(); g.globalCompositeOperation = 'screen'; A.forEach(a => { const st = tinh(a, t, 0); if (st.an) return; chum(st.x, -60, 80, 300, QG + 20, '255,232,185', .2); quang(st.x, QG + 8, 360, '255,226,170', .6, .22); }); g.restore(); } // đèn rọi từ trên xuống từng người
  const nn = tl.noi.find(q => t >= q.t && t < q.t + q.d);
  const DS = A.map((a, q) => { const no = nn && nn.ai === a.ten ? cl(bien(t)) : 0, st = tinh(a, t, no); if (st.an) return null; if (st.p.dx && A.length > 1) st.x += (A.reduce((z, b) => z + b.x, 0) / A.length - a.x) * .62 * st.p.dx; return { a, q, no, st, s: QS * (DANG[a.dang].be || 1) }; }).filter(Boolean);
  chongDeKC(DS, z => z.s, 140, WW - 140);
  DS.forEach(({ a, q, no, st, s }) => {
    const reactEv = (a.ev || []).filter(z => t >= z.t && t < z.t + 0.34).pop();
    const sq = reactEv ? Math.sin(((t - reactEv.t) / 0.34) * Math.PI) * 0.045 : (no > 0.12 ? Math.sin(t * 14) * 0.018 * no : 0);
    if (ANH_SANG) { const n = cl(1 + st.p.dy / 120); E(st.x, QG + 4, 96 * s * n, 15 * s * n, `rgba(30,22,44,${.26 * n})`, 0); } for (const h of san ? [1, 0] : [0]) { HALO = h; if (h) HC = 'rgba(255,246,226,.9)'; g.save(); g.translate(st.x, QG + st.p.dy * s); g.scale(s * (1 + sq), s * (1 - sq * 0.85)); sd = q * 500; if (!st.p.cho) doSau(st.p, st.f); nguoiQ({ dang: a.dang, f: st.f, p: st.p, cam: st.cam, noi: no, ph: q * .7 + .2, balo: a.dang === 'nam' && ['san_bay', 'pho_dai', 'lop_hoc', 'cua_hang', 'lang_que', 'van_phong'].includes(nen) && !st.p.keo }); g.restore(); } HALO = 0; HC = HC0; if (!st.p.cho) doSan(st.p, st.x, QG, s, st.f); }); g.restore();
  if (cs.mua || (window.VP_SCENES && window.VP_SCENES.get(nen)?.time === 'mua')) { g.strokeStyle = 'rgba(90,130,190,.55)'; g.lineWidth = 4; g.beginPath(); for (let i = 0; i < (NG ? 130 : 80); i++) { const y = (i * 197 + t * (1400 + i % 5 * 200)) % (QH + 100) - 50, x = (i * 331) % (QW + 120); g.moveTo(x, y); g.lineTo(x - 8, y + 48); } g.stroke(); } }
function chotQ(S, t, v) { // chớp sáng và các vệt tập trung quanh mặt người vừa nói câu chốt
  const q = t - S.t0; if (q < .1) { g.globalAlpha = .6 * (1 - q / .1); FR(0, 0, QW, QH, '#fff'); g.globalAlpha = 1; } const al = cl(1 - (q - .45) / .3) * .45; if (!v || al <= 0) return;
  const cx = v[0], cy = v[1] + 120, R = Math.hypot(QW, QH); g.save(); g.globalAlpha = al; g.fillStyle = INK; for (let k = 0; k < 30; k++) { const an = k / 30 * 6.283 + (hash('c' + k) % 100) / 300, r1 = (NG ? 470 : 340) + hash('r' + k) % 150, w = .011 + (hash('w' + k) % 10) / 1200; g.beginPath(); g.moveTo(cx + Math.cos(an - w) * R, cy + Math.sin(an - w) * R); g.lineTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); g.lineTo(cx + Math.cos(an + w) * R, cy + Math.sin(an + w) * R); g.fill(); } g.restore(); }
// bản ngang: người đứng thoáng hơn cho kín khung, trừ cảnh ôm nhau hoặc đưa đồ
const nguoiNg = cs => cs.An || (cs.An = (k => cs.A.map(a => ({ ...a, x: QX + (a.x - QX) * k })))(cs.A.some(a => a.ev.some(e => ['om', 'duatien', 'nhan'].includes(e.hanh))) ? 1 : 1.4));
function drawQ(ctx, tl, t, env, ngang) {
  datKhung(ngang); g = ctx; T = t; boil = Math.floor(t * 7); sd = 0; HALO = 0; FT = FTQ; SK = !!tl.kb.sk; const bien = env || (x => { const n = tl.noi.find(q => x >= q.t && x < q.t + q.d); return n ? Math.abs(Math.sin(x * 13) + .4 * Math.sin(x * 23)) * .6 : 0; });
  g.setTransform(1, 0, 0, 1, 0, 0); FR(0, 0, QW, QF, SK ? NEN_TOI : PAPER);
  const ten = String(tl.kb.ten || '').trim().replace(/\s+/g, ' '), ph_ = ten.split(/,\s+/), ws_ = ten.split(' ');
  const splitBal = (s) => { const w = s.split(' '); if (w.length < 2) return [s]; let best = [s], bd = 1e9; for (let k = 1; k < w.length; k++) { const a = w.slice(0, k).join(' '), b = w.slice(k).join(' '); const d = Math.abs(g.measureText(a).width - g.measureText(b).width); if (d < bd) { bd = d; best = [a, b]; } } return best; };
  const dt = ph_.length === 2 ? [ph_[0] + ',', ph_[1]] : (ten.length > 20 && ws_.length > 2 ? voiFont(FTT, () => { g.font = `800 56px ${FTT}`; return splitBal(ten); }) : [ten]);
  if (NG) { const co = voiFont(FTT, () => { let z = 46; for (; z > 20; z -= 2) { g.font = `800 ${z}px ${FTT}`; if (g.measureText(dt.join(' ')).width < 1240) break; } return z; }); let x = 44; dt.forEach((s, i) => { TT(s, x, 48, co, { al: 'left', col: i ? (SK ? YEL : RED) : (SK ? '#f7efdc' : INK) }); g.font = `800 ${co}px ${FTT}`; x += g.measureText(s + ' ').width; }); }
  else { const cs_ = Math.min(...dt.map(s => coVua(s, dt.length > 1 ? 66 : 78, 980, 800, FTT))); const fsz = Math.max(36, Math.min(cs_, 64)); dt.forEach((s, i) => TT(s, 540, dt.length > 1 ? 168 + i * (fsz * 1.24) : 210, fsz, { col: i ? (SK ? YEL : RED) : (SK ? '#f7efdc' : INK) })); }
  let i = tl.shots.length - 1; while (i > 0 && tl.shots[i].t0 > t) i--; const S = tl.shots[i], cs = NG ? { ...tl.canh[S.ci], A: nguoiNg(tl.canh[S.ci]) } : tl.canh[S.ci]; g.save(); g.beginPath(); g.rect(0, QY, QW, QH); g.clip(); g.translate(0, QY);
  if (S.co === 'chu') { FR(0, 0, QW, QH, '#1d1a24'); const k = ez((t - S.t0) / .4), l = voiFont(FTT, () => goi(S.chu, 88, QW - 200, 800)); g.globalAlpha = k; l.forEach((s, q) => TT(s, QM, QH / 2 + (q - (l.length - 1) / 2) * 112, 88, { col: '#f7efdc' })); if (S.phan) TX('PHẦN ' + S.phan, QM, QH / 2 - (l.length - 1) * 56 - 140, 44, { w: 800, col: YEL }); P([[QM - 90 * k, QH / 2 + l.length * 58 + 40], [QM + 90 * k, QH / 2 + l.length * 58 + 40]], { w: 9, col: YEL }); g.globalAlpha = 1; }
  else if (S.co === 'ket') { if (!NG && QH > 1010) { FR(0, 0, QW, QH, YEL); g.save(); g.translate(0, QH - 1010); ketQ(S, t, tl); g.restore(); } else ketQ(S, t, tl); }
  else if (S.co === 'khung') { const c = camKhung(S.khung, t); g.save(); g.translate(QM, QH / 2); g.scale(c[0], c[0]); g.translate(-c[1], -c[2]); if (SK) FR(-WW, -WH, WW * 3, WH * 3, '#1b1823'); else soc('#f3dfb4', 'rgba(216,67,43,.07)'); veKhung(S.khung, t); g.restore(); }
  else if (S.co === 'vat') { if (SK) FR(0, 0, QW, QH, '#1b1823'); else soc('#f3dfb4', 'rgba(216,67,43,.07)'); const u = cl((t - S.t0) / (S.t1 - S.t0)), k = back((t - S.t0) / .3) * (.98 + .1 * u); g.save(); g.translate(QM, QH * .5 + Math.sin(t * 1.5) * 6); g.scale(k * (NG ? .88 : 1), k * (NG ? .88 : 1)); g.rotate(-.02 + u * .03); (VE_VAT[S.vat] || VE_VAT.tien)(); g.restore(); }
  else { const vtri = {}; const dat = (a, cam, ox, tt = t) => { const st = tinh(a, tt, 0), d = dauO(st.p, st.f), s = QS * (DANG[a.dang].be || 1); vtri[a.ten] = [(st.x + d[0] * s - cam.cx) * cam.z + ox, (QG + (d[1] - 98) * s - cam.cy) * cam.z + QH / 2, a.f, cam.z]; };
    const focus = S.hai && cs.doi && S.hai.zoom >= 0 && cs.A[S.hai.zoom];
    if (focus) {
      const z = (NG ? .84 : 1.14) + .09*ez(cl((t-S.t0)/1.2));
      const cam = {z,cx:focus.x,cy:NG ? 760 : 745};
      canhQ(tl,S,cs,S.hai.zoom ? cs.doi : cs.nen,[focus],cam,t,bien,QM);
      dat(focus,cam,QM);
    } else if (cs.doi) { const u = cl((t - cs.t0) / Math.max(2, cs.t1 - cs.t0)), x1 = NG ? 1010 : 590, x2 = NG ? 910 : 490, hai = [[cs.nen, cs.A.slice(0, 1), [[0, 0], [x1, 0], [x2, QH], [0, QH]], NG ? 480 : 275], [cs.doi, cs.A.slice(1), [[x1, 0], [QW, 0], [QW, QH], [x2, QH]], NG ? 1440 : 810]]; hai.forEach(([nen, A, v, ox]) => { const z = (.84 + .05 * ez(u)) * (NG ? (S.hai ? .78 : 1) : ZQ), cam = { z, cy: S.hai ? (NG ? 1180-210/z : 790) : NG ? 1262 - QH / 2 / z : 690, cx: A.length ? A.reduce((q, a) => q + a.x, 0) / A.length : QX }; g.save(); g.beginPath(); v.forEach((p, q) => q ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.clip(); canhQ(tl, S, cs, nen, A, cam, t, bien, ox); g.restore(); A.forEach(a => dat(a, cam, ox)); }); P([[x1, -10], [x2, QH + 10]], { w: 13 }); }
    else { const tt = S.co === 'chot' ? S.t0 : t, cam = quayQ(S, cs, tt); canhQ(tl, S, cs, cs.nen, cs.A, cam, tt, bien, QM); cs.A.forEach(a => dat(a, cam, QM, tt)); if (S.co === 'chot') chotQ(S, t, vtri[S.dich]); }
    if (ANH_SANG && cs.nen !== 'may_bay') toiVien(cs.gio === 'dem');
    if (S.hai) veHai(S,t);
    veReactFX(vtri, cs, t);
    if (cs.nhan) cs.A.forEach(a => { const v = vtri[a.ten], s = nhanCua(cs.nhan, a.ten); if (v && s && !tinh(a, t, 0).an) nhanDau(s, v[0], v[1] - 44 * (v[3] || 1), t - cs.t0); }); // nhãn chữ trên đầu
    tl.bong.filter(b => b.ci === S.ci && t >= b.t0 && t < b.t1).forEach(b => { const v = vtri[b.ai]; if (v) bongQ(b, t, v[0], v[1] - (nhanCua(cs.nhan, b.ai) ? 58 * (v[3] || 1) : 0), v[2]); }); phuKienQ(tl, S, t, ai => vtri[ai] || [QM, 420]); }
  if (S.co !== 'ket') veGradeKC(QW, QH, t);
  if (!_IN_KC_TRANS) {
    const trC = tl.canh.slice(1).find(c => !c.cat && t >= c.t0 && t < c.t0 + 0.42);
    if (trC) {
      const u = cl((t - trC.t0) / 0.42);
      _KC_PREV = _ensureKCBuf(_KC_PREV, QW, QF);
      _KC_CUR = _ensureKCBuf(_KC_CUR, QW, QF);
      const savedG = g;
      _IN_KC_TRANS = 1;
      try {
        drawQ(_KC_PREV.getContext('2d'), tl, Math.max(0, trC.t0 - 0.02), env, ngang);
        drawQ(_KC_CUR.getContext('2d'), tl, t, env, ngang);
      } finally {
        _IN_KC_TRANS = 0;
        g = savedG;
      }
      g.restore();
      g.setTransform(1, 0, 0, 1, 0, 0);
      veTransKC(QW, QF, u, trC.i, _KC_PREV, _KC_CUR, trC.transType);
      veProgressKC(QW, QF, t, tl.T);
      return;
    }
  }
  g.restore(); sd = 9000; P([[-10, QY], [QW + 10, QY]], { w: 8 }); P([[-10, QY + QH], [QW + 10, QY + QH]], { w: 8 });
  if (S.isNewScene && S.locLabel && S.co !== 'ket' && S.co !== 'chu') {
    const locX = NG ? 42 : (NHAN === 'huy' ? 172 : 42);
    veLocPillKC(S.locLabel, t - cs.t0, locX, NG ? 116 : QY + 34, Math.min(QW - locX - 60, 520));
  }
  const ph = tl.phu.find(p => t >= p.t0 && t < p.t1); if (ph) { if (NG) phuDe(ph, t, QM, 994, 56, 1640, { cao: 70, trang: SK }); else phuDe(ph, t, QM, QY + QH + 64, 64, 740, { mot: 1, trang: SK }); } else if (S.co === 'ket') { TX(tl.kb.con ? 'Theo dõi để xem phần tiếp theo' : 'Theo dõi để nghe chuyện sau', QM, NG ? 998 : QY + QH + 76, 52, { w: 800, col: SK ? '#f7efdc' : INK }); }
  if (!NG && NHAN !== 'cu') nhanKenh(tl, S); else { if (CH) TT(CH, NG ? 1876 : 540, NG ? 34 : 1690, NG ? 28 : 36, { col: '#4b4542', al: NG ? 'right' : 'center' }); if (GC) TX(GC === GC0 && tl.kb.that ? 'Dựa trên chuyện thật, tên nhân vật đã thay đổi' : GC, NG ? 1876 : 540, NG ? 68 : 1738, NG ? 22 : 26, { al: NG ? 'right' : 'center', w: 500, col: '#857c73' }); }
  if (t > tl.T - .4) { g.globalAlpha = ez((t - tl.T + .4) / .4); FR(0, QY, QW, QH, SK ? NEN_TOI : PAPER); g.globalAlpha = 1; }
  veProgressKC(QW, QF, t, tl.T);
}

function anhBac(cx, cy, r) { // hình đại diện người kể: người que đeo balo trên nền vàng tròn
  g.save(); g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fillStyle = YEL; g.fill(); g.clip(); const s = r / 100, o = sd; sd = 4242;
  g.translate(cx - 6 * s, cy + 335 * s); g.scale(s, s); nguoiQ({ dang: 'nam', f: 1, p: { ...GOC, look: .2 }, cam: 'cuoi', noi: 0, ph: .2, balo: 1 }); sd = o; g.restore();
  g.beginPath(); g.arc(cx, cy, r, 0, 7); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); }
function anhCho(cx, cy, r) { // hình đại diện kênh YouTube: chó Vàng nằm trên nền vàng tròn
  g.save(); g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fillStyle = '#7fc4e8'; g.fill(); g.clip(); const s = r / 92, o = sd; sd = 4343;
  g.translate(cx - 96 * s, cy + 92 * s); g.scale(s, s); choQ({ dang: 'cho_vang', f: 1, p: { ...GOC, ghe: 1, cho: 1, look: .2 }, cam: 'cuoi', noi: 0, ph: .2 }); sd = o; g.restore();
  g.beginPath(); g.arc(cx, cy, r, 0, 7); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); }
function anhDoi(cx, cy, r) { // hình đại diện kênh Chuyện Đời: người que trước dãy phố lúc chiều
  g.save(); g.beginPath(); g.arc(cx, cy, r, 0, 7); g.clip(); FR(cx - r, cy - r, 2 * r, 2 * r, grad(cx, cy - r, cx, cy + r, '#f39a6b', '#fde3b8')); const s = r / 100, o = sd; sd = 4444;
  for (let k = 0; k < 6; k++) { const x = cx - r + k * 36 * s, h = (70 + (k * 37) % 50) * s; FR(x, cy + 40 * s - h, 32 * s, h + 80 * s, ['#c4765a', '#b8664f', '#d08a64'][k % 3]); FR(x + 10 * s, cy + 52 * s - h, 12 * s, 14 * s, '#ffe3a0'); }
  g.translate(cx - 6 * s, cy + 372 * s); g.scale(1.08 * s, 1.08 * s); nguoiQ({ dang: 'nam', f: 1, p: { ...GOC, look: .2 }, cam: 'cuoi', noi: 0, ph: .2 }); sd = o; g.restore();
  g.beginPath(); g.arc(cx, cy, r, 0, 7); g.lineWidth = 7; g.strokeStyle = INK; g.stroke(); }
const coChoKB = tl => !!(tl && Object.values(tl.kb.vai || {}).some(v => DANG[v.dang] && DANG[v.dang].cho));
const anhKenh = (cx, cy, r, tl) => CHE !== 'yt' ? anhBac(cx, cy, r) : coChoKB(tl) ? anhCho(cx, cy, r) : anhDoi(cx, cy, r);
function tenKenh(tl) { const t = (CH || '').split(/\s*[·|]\s*/); if (CHE !== 'yt') return [t[0] || 'AI Video Studio', t.slice(1).join(' · ') || 'Studio']; return [t[0] || '', t.slice(1).join(' · ') || (t[0] ? (coChoKB(tl) ? 'Ở cái làng này' : 'Kể chuyện đời thường') : '')]; }
const NUT_KET = () => CHE === 'yt' ? ['Thích', 'Đăng ký', 'Lưu', 'Chia sẻ'] : ['Tim', 'Theo dõi', 'Lưu', 'Chia sẻ'];
function nhanKenh(tl, S) { const gc = GC ? (GC === GC0 && tl.kb.that ? 'Dựa trên chuyện thật, tên nhân vật đã thay đổi' : GC) : '';
  if (NHAN === 'tren') { if (CH) TT(CH, 540, 46, 34, { col: '#4b4542' }); if (gc) TX(gc, 540, 88, 24, { w: 500, col: '#857c73' }); return; }
  if (NHAN === 'huy' && S.co !== 'ket' && !S.hai && CHE !== 'yt') { const y = QY + 78, ten = CH || 'AI Video Studio', mo = 1 - cl((T - 3) / .4); // sau 3 giây chỉ còn hình tròn
    if (mo > 0) { const w = voiFont(FTT, () => { g.font = `800 38px ${FTT}`; return g.measureText(ten).width; }) + 150; g.save(); g.globalAlpha = mo; R(34, y - 42, w, 84, '#fffdf6', 7); const of = FT; FT = FTT; TX(ten, 34 + 92 + (w - 92) / 2, y + 2, 38, { w: 800 }); FT = of; g.restore(); }
    anhBac(76, y, 58); }
  if (NHAN === 'goc') anhBac(90, QY + QH + 64, 60);
  if (gc) TX(gc, 540, QY + QH + 152, 22, { w: 500, col: '#7a7066' }); }

function bieuTuong(i) { // tim, theo dõi, lưu, chia sẻ
  if (i === 0) { const p = []; for (let k = 0; k < 44; k++) { const a = k / 44 * Math.PI * 2; p.push([16 * Math.pow(Math.sin(a), 3) * 3.9, -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) * 3.9 - 4]); } P(p, { close: 1, fill: RED, w: 7 }); }
  else if (i === 1) { E(0, 0, 58, 58, RED, 7); P([[-28, 0], [28, 0]], { w: 13, col: '#fff' }); P([[0, -28], [0, 28]], { w: 13, col: '#fff' }); }
  else if (i === 2) P([[-38, -58], [38, -58], [38, 60], [0, 30], [-38, 60]], { close: 1, fill: YEL, w: 7 });
  else P([[-56, 30], [-56, 4], [4, 4], [4, -34], [60, 14], [4, 62], [4, 30]].map(q => [q[0], q[1] - 12]), { close: 1, fill: '#5aa9e6', w: 7 }); }
function ketThuongHieu(S, t, tl) { // màn kết: huy hiệu người kể + mời tim, theo dõi, lưu, chia sẻ
  const t0 = S.moi != null ? Math.max(S.moi, S.hoi + .6) : (S.hoi != null ? S.hoi : S.t0 + .8) + 1.4, u = t - t0; if (u < 0) return; const vao = ez(cl(u / .45)), y0 = 720 + (1 - vao) * 540, of = FT, o = sd; sd = 5151;
  if (NG) { // bản ngang (YouTube): một thẻ dài ở giữa, dưới câu hỏi, không che hai người hai bên
    g.save(); g.translate(QM, 690 + (1 - vao) * 420); R(-550, -115, 1100, 230, '#fffdf6', 8);
    { const [a, b] = tenKenh(tl); anhKenh(-466, 0, 72, tl); FT = FTT; if (a) TX(a, -378, b ? -26 : 0, 46, { w: 800, al: 'left', mw: 330 }); if (b) TX(b, -378, 32, 34, { w: 700, al: 'left', col: RED, mw: 330 }); FT = of; }
    NUT_KET().forEach((nh, i) => { const k = back((u - .35 - i * .16) / .35); if (k <= 0) return; const x = 50 + i * 140, nhip = i === 0 ? 1 + .07 * Math.max(0, Math.sin((u - .9) * 7)) : 1; g.save(); g.translate(x, -22); g.scale(k * nhip * .78, k * nhip * .78); bieuTuong(i); g.restore(); g.save(); g.globalAlpha = cl(k); TX(nh, x, 80, 30, { w: 800 }); g.restore(); });
    if (tl.kb.con) { const k = back((u - .2) / .35); if (k > 0) { g.save(); g.translate(400, -142); g.rotate(-.06); g.scale(k, k); FT = FTT; const w = (g.font = `800 42px ${FTT}`, g.measureText('Còn nữa…').width) + 56; R(-w / 2, -36, w, 72, RED, 7); TX('Còn nữa…', 0, 3, 42, { w: 800, col: '#fff' }); FT = of; g.restore(); } }
    g.restore(); sd = o; return; }
  g.save(); g.translate(QM - 40, y0); R(-410, -252, 820, 500, '#fffdf6', 8); // lệch trái để tránh cột nút TikTok
  { const [a, b] = tenKenh(tl); anhKenh(-296, -136, 84, tl); FT = FTT; if (a) TX(a, -190, b ? -170 : -140, 52, { w: 800, al: 'left', mw: 560 }); if (b) TX(b, -190, -108, 38, { w: 700, al: 'left', col: RED, mw: 560 }); FT = of; }
  NUT_KET().forEach((nh, i) => { const k = back((u - .35 - i * .16) / .35); if (k <= 0) return; const x = -300 + i * 200, nhip = i === 0 ? 1 + .07 * Math.max(0, Math.sin((u - .9) * 7)) : 1; g.save(); g.translate(x, 66); g.scale(k * nhip, k * nhip); bieuTuong(i); g.restore(); g.save(); g.globalAlpha = cl(k); TX(nh, x, 176, 34, { w: 800 }); g.restore(); });
  if (tl.kb.con) { const k = back((u - .2) / .35); if (k > 0) { g.save(); g.translate(250, -252); g.rotate(-.1); g.scale(k, k); FT = FTT; const w = (g.font = `800 46px ${FTT}`, g.measureText('Còn nữa…').width) + 60; R(-w / 2, -40, w, 80, RED, 7); TX('Còn nữa…', 0, 3, 46, { w: 800, col: '#fff' }); FT = of; g.restore(); } }
  g.restore(); sd = o; }

/* ================= ẢNH BÌA ================= */
const DIEM = { khoc: 9, ngac: 8, gian: 7, lo: 6, buon: 5, met: 4, cuoi: 3, am: 3, nghiem: 2, thuong: 0 };
function dsBia(tl) { // những khoảnh khắc hợp làm bìa, mạnh nhất đứng trước
  const r = [], co = new Set(); tl.canh.forEach(c => { if (c.nen === 'may_bay') return; c.A.forEach(a => a.ev.forEach((e, i) => { const k = [c.nen, a.ten, e.cam, e.hanh].join(); if (i === 0 && a.ev.length > 1 || co.has(k) || a.ra != null && e.t >= a.ra) return; co.add(k); const v = (tl.shots.find(s => s.ci === c.i && s.vat) || {}).vat; r.push({ c, a, t: Math.max(c.t0, e.t) + .9, cam: e.cam, vat: v, d: (DIEM[e.cam] || 0) + (a.ten === tl.kb.chinh ? 1.5 : 0) + (c.A.length > 1 ? .6 : 0) + (['duatien', 'demtien', 'om', 'goidien', 'motu', 'omdau', 'guc'].includes(e.hanh) ? 1.2 : 0) - (e.hanh === 'om' ? 2 : 0) }); })); });
  r.sort((x, y) => y.d - x.d); const ra = []; let cho = r; while (cho.length) { const thay = new Set(), du = []; for (const z of cho) { if (thay.has(z.c.nen)) du.push(z); else { thay.add(z.c.nen); ra.push(z); } } cho = du; } return ra; }
function chuBia(kb) { const b = (kb.dang && kb.dang.bia || '').split('|').map(x => x.trim()).filter(Boolean); if (b.length > 1) return b.slice(0, 2); const p2 = (b[0] || kb.ten).split(/,\s+/); if (p2.length === 2) return p2; const t = (b[0] || kb.ten).split(/\s+/), n = t.length < 3 ? t.length : Math.ceil(t.length / 2); return [t.slice(0, n).join(' '), t.slice(n).join(' ')]; }
function bia(ctx, tl, o = {}) { VN = tl.kb.kieu === 'phim' ? nguoiP : null; try { return bia_(ctx, tl, o); } finally { VN = null; } }
function bia_(ctx, tl, o) { const Pm = tl.kb.kieu === 'phim';
  const ng = !!o.ngang, w = ng ? 1920 : 1080, h = ng ? 1080 : 1920, ds = dsBia(tl), c = ds[(o.k || 0) % Math.max(1, ds.length)] || { c: tl.canh[0], a: tl.canh[0].A[0], t: tl.canh[0].t0 + 1, cam: 'thuong' }; const que = tl.kb.kieu !== 'tranh', N = que ? { amb: '' } : NEN[c.c.nen], K = KHO[Pm ? KP(c.c.nen, c.c.gio) : que ? khoaQ(c.c.nen, c.c.gio) : c.c.nen], veN = que ? nguoiQ : nguoi; FT = FTT;
  g = ctx; T = c.t; boil = 3; sd = 0; HALO = 0; g.setTransform(1, 0, 0, 1, 0, 0); FR(0, 0, w, h, '#1d1a24');
  const z = ng ? (que ? 1.15 : 1.02) : 1.46, sw = w / z, sh = h / z, sx = cl(c.a.x - sw * (ng ? .7 : .5), 0, WW - sw), sy = cl((WH - sh) * .7, 0, WH - sh); if (K) g.drawImage(K.c, sx, sy, sw, Math.min(sh, WH), 0, 0, w, h);
  if (c.c.gio === 'dem' && N.amb === 'que') { g.globalCompositeOperation = 'multiply'; FR(0, 0, w, h, '#5a68a8'); g.globalCompositeOperation = 'source-over'; }
  const hx = ng ? w * .75 : w * (c.c.A.length > 1 ? (c.a.f > 0 ? .4 : .6) : .5), hy = ng ? h * .46 : h * (que ? (['non', 'mu'].includes(DANG[c.a.dang].toc) ? .7 : .665) : .605), S = ng ? 3 : que ? 2.9 : 3.1;
  const tia_ = g.createRadialGradient(hx, hy, 60, hx, hy, ng ? 820 : 900); tia_.addColorStop(0, 'rgba(255,214,110,.85)'); tia_.addColorStop(.45, 'rgba(255,170,70,.30)'); tia_.addColorStop(1, 'rgba(20,8,30,.62)'); g.fillStyle = tia_; g.fillRect(0, 0, w, h);
  g.save(); g.translate(hx, hy); g.fillStyle = 'rgba(255,238,190,.17)'; for (let i = 0; i < 14; i++) { g.rotate(Math.PI / 7); g.beginPath(); g.moveTo(0, 0); g.lineTo(1700, -120); g.lineTo(1700, 120); g.fill(); } g.restore();
  const ve = (a, X, Y, s, mo) => { const st = tinh(a, c.t, 0), be = DANG[a.dang].be || 1, d = dauO(st.p, st.f); for (const q of [1, 0]) { HALO = q; HC = '#fffdf6'; g.save(); g.translate(X - d[0] * s * be, Y - d[1] * s * be); g.scale(s * be, s * be); sd = 40; const pp = { ...st.p, tu: null, keo: 0, ban: 0, bon: 0, ghe: 0 }; if (pp.look > -0.3) pp.look *= .55; pp.ly = Math.min(pp.ly, 6); veN({ dang: a.dang, f: st.f, p: pp, cam: st.cam, noi: 0, ph: .37, balo: que && a.dang === 'nam' }); g.restore(); } HALO = 0; HC = HC0; };
  const kia = ng ? null : c.c.A.find(a => a !== c.a); if (kia) ve(kia, ng ? w * .5 : hx + (c.a.f > 0 ? 1 : -1) * 500, hy + (ng ? 120 : 100), S * .74); ve(c.a, hx, hy, S);
  if (c.vat && VE_VAT[c.vat] && !kia) { g.save(); g.translate(ng ? w * .535 : w * (c.a.f > 0 ? .8 : .2), ng ? h * .8 : h * .775); const q = ng ? .55 : .62; g.scale(q, q); g.rotate(c.a.f > 0 ? .1 : -.1); T = 2.2; VE_VAT[c.vat](); g.restore(); }
  const day_ = grad(0, h * (ng ? .72 : .84), 0, h, 'rgba(20,8,24,0)', 'rgba(20,8,24,.78)'); FR(0, h * (ng ? .72 : .84), w, h, day_); if (!ng) FR(0, 0, w, 760, grad(0, 0, 0, 760, 'rgba(20,8,24,.72)', 'rgba(20,8,24,0)')); else FR(0, 0, w * .62, h, grad(0, 0, w * .62, 0, 'rgba(20,8,24,.66)', 'rgba(20,8,24,0)'));
  // chữ: dòng trắng viền đen + dòng trong khung vàng
  const [a1, a2] = [o.d1, o.d2].some(x => x != null) ? [o.d1 || '', o.d2 || ''] : chuBia(tl.kb), mw = ng ? 1010 : 940, vua = (t, to) => { let z2 = to, l; for (let q = to; q >= to * .72; q -= 4) { g.font = `800 ${q}px ${FT}`; if (g.measureText(t).width <= mw) return [q, [t]]; } for (; z2 > 54; z2 -= 4) { l = goi(t, z2, mw, 800); g.font = `800 ${z2}px ${FT}`; if (l.length <= 2 && l.every(q => g.measureText(q).width <= mw)) break; } return [z2, l]; };
  const t1 = a1.toUpperCase(), t2 = a2.toUpperCase(), [s1, l1] = t1 ? vua(t1, ng ? 150 : 170) : [0, []], [s2, l2] = t2 ? vua(t2, ng ? 140 : 165) : [0, []], cao = l1.length * s1 * 1.12 + (l2.length ? l2.length * s2 * 1.14 + 96 : 0); let y = ng ? (h - cao) / 2 - 20 : Math.max(250, 600 - cao); const xt = ng ? 84 + mw / 2 : w / 2; g.save(); g.translate(xt, y + cao / 2); g.rotate(-.028); g.translate(-xt, -(y + cao / 2));
  l1.forEach(q => { TX(q, xt, y + s1 * .58, s1, { w: 800, col: '#fff', vien: s1 * .2, vm: '#17131a' }); y += s1 * 1.12; }); if (l2.length) { y += 24; g.font = `800 ${s2}px ${FT}`; const bw = Math.max(...l2.map(q => g.measureText(q).width)) + 72, bh = l2.length * s2 * 1.14 + 36; FR(xt - bw / 2 + 12, y + 14, bw, bh, '#17131a'); g.fillStyle = YEL; g.fillRect(xt - bw / 2, y, bw, bh); g.lineWidth = 9; g.strokeStyle = '#17131a'; g.strokeRect(xt - bw / 2, y, bw, bh); l2.forEach((q, i) => TX(q, xt, y + 18 + s2 * (.6 + i * 1.14), s2, { w: 800, col: '#b3200f' })); } g.restore();
  if (CH) { const z2 = ng ? 42 : 46; if (!ng) { g.font = `800 ${z2}px ${FT}`; const bw = g.measureText(CH).width + 70; g.fillStyle = 'rgba(23,19,26,.82)'; g.beginPath(); g.roundRect(w / 2 - bw / 2, h - 312, bw, 84, 42); g.fill(); } TX(CH, ng ? xt : w / 2, ng ? h - 62 : h - 270, z2, { w: 800, col: '#fff', vien: 10, vm: '#17131a' }); } return { n: ds.length, w, h }; }

/* ================= KIỂU PHIM =================
   KIỂU: phim. Hình nền tranh (nen/<mã>.jpg) tràn màn hình, người que mặc áo có sáng tối, máy quay đổi cỡ cảnh như phim.
   Nơi nào chưa có hình thì máy vẽ tạm bằng code (VE_TAM). Bỏ hình đúng tên vào nen/ là tự thay. */
const FTY = '"KC Tay", "KC Than", Arial, sans-serif';
const KP = (id, gio) => 'p:' + id + (gio === 'dem' && NEN[id].hinhDem ? ':dem' : gio === 'dem' && NEN[id].tam && NEN[id].tam[0] === 'phong' ? ':dem' : ''); // phòng vẽ tạm có bản ban đêm
const trangHong = () => { const q = g.createLinearGradient(0, 0, 0, WH); q.addColorStop(0, 'rgba(255,236,200,.10)'); q.addColorStop(1, 'rgba(40,20,40,.26)'); g.fillStyle = q; g.fillRect(0, 0, WW, WH); };
const sangT = (x, y, r, c, a) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); };

/* ---------- nền vẽ tạm bằng code ---------- */
const troiT = tr => { FR(0, 0, WW, WH, tr === 'dem' ? grad(0, 0, 0, 900, '#121b3d', '#4b4f8c') : tr === 'chieu' ? grad(0, 0, 0, 900, '#ef9a6a', '#fde2ae') : tr === 'mua' ? grad(0, 0, 0, 900, '#76879a', '#c3ccd0') : grad(0, 0, 0, 900, '#7cc0e4', '#e6f4ee'));
  if (tr === 'dem') { for (let i = 0; i < 50; i++) { g.globalAlpha = .35 + (i % 5) * .12; FR((i * 397) % WW, (i * 83) % 420, 4, 4, '#fff'); } g.globalAlpha = 1; } else for (const [x, y, s] of [[380, 210, 1], [1250, 150, .8], [2000, 260, 1.1]]) may(x, y, s, tr === 'chieu' ? 'rgba(255,240,215,.7)' : 'rgba(255,255,255,.85)'); };
const matDat = (c1, c2, y = 980) => { FR(0, y, WW, WH - y, grad(0, y, 0, WH, c1, c2)); g.strokeStyle = 'rgba(40,25,30,.22)'; g.lineWidth = 3; for (let i = -9; i < 10; i++) { g.beginPath(); g.moveTo(1210 + i * 150, y); g.lineTo(1210 + i * 420, WH); g.stroke(); } for (const q of [40, 100, 185, 300]) { g.beginPath(); g.moveTo(0, y + q); g.lineTo(WW, y + q); g.stroke(); } P([[-10, y], [WW + 10, y]], { w: 7 }); };
const bienDoc = (x, y, s, c) => { R(x - 108, y, 206, 70, c, 6); TX(s, x - 5, y + 36, coVua(s, 32, 186, 800), { w: 800, col: '#fff' }); };
const cayT = (x, y, s, c = '#5f9a4c') => { P([[x, y], [x - 6 * s, y - 210 * s]], { w: 30 * s }); P([[x, y], [x - 6 * s, y - 210 * s]], { w: 16 * s, col: '#8a5a34' }); for (const [a, b, r] of [[-90, -250, 88], [70, -260, 96], [-10, -340, 110], [-40, -240, 90]]) E(x + a * s, y + b * s, r * s, r * .82 * s, c, 6); E(x - 10 * s, y - 280 * s, 120 * s, 84 * s, c, 0); };
const DO_T = {
  bepNha: x => { R(x, 760, 860, 250, '#8a6a4a', 8); R(x - 14, 734, 888, 34, '#d9c3a0', 7); for (let i = 0; i < 4; i++) { R(x + 24 + i * 210, 800, 186, 180, '#a5825f', 6); E(x + 186 + i * 210, 890, 8, 8, '#5a4638', 3); } R(x + 90, 700, 250, 36, '#59646b', 6); for (const q of [150, 280]) P([[x + q - 34, 700], [x + q + 34, 700]], { w: 9 }); P([[x + 100, 634], [x + 214, 634], [x + 202, 696], [x + 112, 696]], { close: 1, fill: '#c9d0d2', w: 6 }); P([[x + 84, 636], [x + 230, 636]], { w: 9 }); E(x + 157, 622, 10, 8, INK, 0); R(x + 470, 640, 60, 94, '#7c9a94', 6); R(x + 560, 672, 44, 62, '#d8604a', 6); R(x + 40, 330, 780, 26, '#8a6a4a', 6); for (let i = 0; i < 6; i++) E(x + 110 + i * 86, 300, 36, 30, i % 2 ? '#fffdf6' : '#a9c4cf', 5); for (let i = 0; i < 3; i++) R(x + 620 + i * 62, 262, 46, 66, ['#d8604a', '#f2c14e', '#7cae5c'][i], 5); },
  khungAnh: x => { R(x, 380, 250, 180, '#8a5a34', 9); R(x + 16, 396, 218, 148, '#e9dfca', 5); [['#5f7f58', 0], ['#8d5a86', 1], ['#f08fa6', 2], ['rgba(77,124,154,.35)', 3]].forEach(([c, i]) => { const X = x + 50 + i * 50, a = i === 3 ? .4 : 1; g.globalAlpha = a; E(X, 446, 18, 18, '#fffaf0', 4); P([[X - 17, 530], [X - 11, 470], [X + 11, 470], [X + 17, 530]], { close: 1, fill: c, w: 4 }); g.globalAlpha = 1; }); },
  giuong: x => { R(x, 860, 560, 60, '#8a6b4e', 7); R(x + 10, 800, 540, 70, '#e9dfca', 7); R(x + 200, 780, 350, 92, '#6d94ad', 7); E(x + 90, 800, 74, 34, '#fffdf6', 6); for (const a of [16, 530]) P([[x + a, 920], [x + a, 1040]], { w: 15 }); },
  ban: x => { R(x, 820, 470, 30, '#c98f55', 7); for (const a of [34, 436]) P([[x + a, 850], [x + a, 1080]], { w: 14 }); chongSach(x + 40, 820, 3); R(x + 280, 700, 150, 104, '#3a4450', 7); R(x + 262, 800, 186, 18, '#8d979b', 5); },
  tuSach: x => { R(x, 420, 420, 600, '#a5774a', 8); for (let r = 0; r < 4; r++) { R(x + 18, 440 + r * 145, 384, 124, '#6b4a30', 5); for (let i = 0; i < 11; i++) R(x + 28 + i * 33, 462 + r * 145 + (i * 7) % 20, 28, 100 - (i * 7) % 20, [RED, BLUE, YEL, '#3f8f6b', '#8d5a86', '#e8e2d4'][(i + r) % 6], 4); } },
  mayGiat: x => { for (let i = 0; i < 3; i++) for (let r = 0; r < 2; r++) { const X = x + i * 250, Y = 460 + r * 280; R(X, Y, 236, 268, '#e9eef0', 7); E(X + 118, Y + 158, 82, 82, '#5b7f98', 9); E(X + 118, Y + 158, 56, 56, '#a9d0e0', 4); R(X + 20, Y + 18, 120, 28, '#9aa7ad', 4); E(X + 200, Y + 32, 12, 12, RED, 4); } },
  quay: x => { R(x, 760, 760, 270, '#b9764a', 8); R(x - 20, 736, 800, 36, '#e7c08c', 7); for (let i = 0; i < 6; i++) { const X = x + 60 + i * 66; P([[X, 650], [X + 46, 650], [X + 38, 734], [X + 8, 734]], { close: 1, fill: ['#e9c9a0', '#d8a8b8', '#a7cfa8'][i % 3], w: 5 }); P([[X + 26, 650], [X + 36, 610]], { w: 7, col: [RED, BLUE, GREEN][i % 3] }); } },
  thung: x => { for (const [a, b, c] of [[0, 1030, '#c99358'], [170, 1030, '#d6a56c'], [80, 890, '#bd8649'], [360, 1030, '#c99358']]) { R(x + a, b - 140, 160, 140, c, 6); R(x + a + 64, b - 140, 30, 140, '#e8cfa0', 3); } },
  bang: x => { R(x, 330, 820, 380, '#2f6b57', 14, '#7a5230'); TX('HỌC TẬP SÁNG TẠO', x + 410, 450, 64, { w: 800, col: '#f2f7ee' }); TX('Kiến thức là sức mạnh', x + 410, 560, 42, { w: 600, col: '#cfe3d4' }); },
  bangChuyen: x => { R(x, 800, 1000, 40, '#59646b', 8); for (let i = 0; i < 8; i++) E(x + 60 + i * 126, 858, 24, 24, '#9aa7ad', 6); for (let i = 0; i < 5; i++) R(x + 60 + i * 190, 726, 110, 74, ['#c99358', '#7cc6a0'][i % 2], 6); for (const a of [40, 960]) P([[x + a, 850], [x + a, 1070]], { w: 18 }); },
  gheHang: x => { for (let i = 0; i < 5; i++) { R(x + i * 170, 860, 150, 34, BLUE, 6); R(x + i * 170, 730, 150, 110, BLUE, 6); P([[x + 75 + i * 170, 894], [x + 75 + i * 170, 1040]], { w: 13 }); } },
  banAn: x => { for (const X of [x, x + 560]) { R(X, 850, 420, 28, '#e7c08c', 7); P([[X + 210, 878], [X + 210, 1060]], { w: 18 }); for (const q of [90, 300]) { P([[X + q - 40, 812], [X + q + 40, 812], [X + q + 26, 848], [X + q - 26, 848]], { close: 1, fill: RED, w: 5 }); } } },
  tuLanh: x => { R(x, 480, 250, 550, '#e9eef0', 8); P([[x, 690], [x + 250, 690]], { w: 6 }); P([[x + 30, 600], [x + 30, 660]], { w: 9 }); P([[x + 30, 730], [x + 30, 820]], { w: 9 }); },
};
const VE_TAM = {
  pho(o) { const tr = o.troi || 'dem', dem = tr === 'dem', H0 = 980; troiT(tr); for (let i = 0; i < 14; i++) { const h = 180 + (i * 97) % 260; FR(i * 180 - 40, H0 - 260 - h, 150, h + 260, dem ? '#2e3568' : tr === 'chieu' ? '#d49a86' : '#a9c4cf'); if (dem) for (let k = 0; k < 9; k++) FR(i * 180 - 20 + (k % 3) * 42, H0 - 230 - h + Math.floor(k / 3) * 60, 18, 24, (i + k) % 3 ? '#f2cf7a' : '#3b4478'); } if (o.thap) { FR(1080, 150, 90, 640, dem ? '#5661a8' : '#7fa3a8'); for (let i = 0; i < 8; i++) P([[1052, 620 - i * 62], [1198, 620 - i * 62], [1172, 566 - i * 62], [1078, 566 - i * 62]], { close: 1, fill: dem ? '#6a77c4' : '#8fb5b4', w: 5 }); P([[1125, 130], [1125, 40]], { w: 9 }); }
    const nha = o.nha || ['#c98f7a', '#d9c08e', '#8fae9c', '#c7a6b4', '#a9b7c9', '#d6a873']; for (let i = 0; i < 7; i++) { if (o.thap && i === 3) continue; const x = i * 370 - 90, w = 352, h = 560 + (i * 131) % 190, y = H0 - h; R(x, y, w, h, nha[i % nha.length], 7); if (dem) { g.fillStyle = 'rgba(24,28,80,.42)'; g.fillRect(x, y, w, h); }
      for (let r = 0; r < Math.floor((h - 300) / 130); r++) for (let k = 0; k < 2; k++) { const X = x + 40 + k * 150, Y = y + 34 + r * 134; R(X, Y, 116, 88, dem ? ((i + r + k) % 3 ? '#f4cf78' : '#33407a') : '#9cc8d8', 5); P([[X + 58, Y], [X + 58, Y + 88]], { w: 4 }); if ((i + r + k) % 4 === 0) R(X + 14, Y + 92, 60, 34, '#d9dde0', 4); }
      R(x + 10, H0 - 236, w - 20, 236, dem ? '#ffdf9a' : '#5d5048', 6); if (o.rem !== 0) { const c = [RED, '#2f8f7f', YEL, '#8d5a86'][i % 4]; for (let q = 0; q < 6; q++) P([[x + q * 58, H0 - 262], [x + (q + 1) * 58, H0 - 262], [x + (q + 1) * 58 + 8, H0 - 200], [x + q * 58 - 8, H0 - 200]], { close: 1, fill: q % 2 ? '#fffdf6' : c, w: 4 }); } const kh = i % 2 ? 40 : 190; R(x + kh, H0 - 168, 110, 168, dem ? '#a8643e' : '#7a5538', 5);
      const b = (o.bien || ['PHỞ BÒ', 'TRÀ ĐÁ', 'NHÀ THUỐC', 'CƠM TẤM', 'TRÁI CÂY', 'KÍNH MẮT', 'BÚN CHẢ'])[i % 7 % (o.bien || [1, 2, 3, 4, 5, 6, 7]).length]; bienDoc(x + w - 120, y + 60, b, [RED, '#2f7f8f', '#b0482f', '#3f8f6b', '#7a4f9a'][i % 5]); }
    matDat(...(dem ? ['#4a4672', '#2c2a4c'] : tr === 'mua' ? ['#8b949c', '#6c757e'] : ['#c9bba6', '#a39480'])); if (o.den) { for (let r = 0; r < 2; r++) { g.beginPath(); g.moveTo(0, 270 + r * 130); g.quadraticCurveTo(1210, 430 + r * 130, WW, 270 + r * 130); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); for (let i = 1; i < 14; i++) { const u = i / 14, y = 270 + r * 130 + 320 * u * (1 - u); E(u * WW, y + 40, 32, 38, RED, 5); sangT(u * WW, y + 40, 130, '255,150,90', .32); } } }
    if (o.quay) for (const x of [160, 1720]) { R(x, 850, 520, 190, '#b9764a', 8); for (let q = 0; q < 8; q++) P([[x - 20 + q * 70, 640], [x + 50 + q * 70, 640], [x + 58 + q * 70, 720], [x - 28 + q * 70, 720]], { close: 1, fill: q % 2 ? '#fffdf6' : RED, w: 5 }); for (const q of [10, 510]) P([[x + q, 720], [x + q, 850]], { w: 12 }); for (let i = 0; i < 6; i++) E(x + 60 + i * 80, 836, 30, 22, ['#f2c14e', '#d8604a', '#7cc6a0'][i % 3], 5); sangT(x + 260, 790, 380, '255,200,120', .4); }
    if (o.xe) for (let i = 0; i < 5; i++) xeMay(170 + i * 480 + (i > 1 ? 180 : 0), 1040, .62, [RED, BLUE, '#59646b', '#3f8f6b', YEL][i], 1); if (o.nghe) { for (let r = 0; r < 4; r++) { g.beginPath(); g.moveTo(0, 120 + r * 34); g.quadraticCurveTo(1200, 250 + r * 26, WW, 100 + r * 40); g.lineWidth = 4; g.strokeStyle = INK; g.stroke(); } } },
  phong(o) { const dem = o.troi === 'dem', H0 = 1000; FR(0, 0, WW, H0, grad(0, 0, 0, H0, o.tuong || '#e6d6b4', o.tuong2 || '#d3be96')); g.fillStyle = 'rgba(255,255,255,.12)'; FR(0, 0, WW, 90, 'rgba(60,40,40,.16)'); for (let i = 0; i < 9; i++) { g.strokeStyle = 'rgba(60,40,30,.09)'; g.lineWidth = 3; g.beginPath(); g.moveTo(i * 300, 90); g.lineTo(i * 300, H0); g.stroke(); } FR(0, H0 - 34, WW, 34, 'rgba(60,40,30,.35)'); matDat(o.san || '#b99a72', o.san2 || '#8d7050', H0);
    for (const x of o.cua || [930]) { R(x, 240, 520, 440, dem ? '#22305c' : o.troi === 'mua' ? '#8fa3b0' : '#a9d8ea', 13, '#7a5b40'); g.save(); g.beginPath(); g.rect(x + 6, 246, 508, 428); g.clip(); for (let i = 0; i < 7; i++) { const h = 120 + (i * 67) % 190; FR(x + i * 78, 680 - h, 70, h, dem ? '#38457e' : '#87aebb'); if (dem) for (let k = 0; k < 4; k++) FR(x + 12 + i * 78 + (k % 2) * 28, 700 - h + (k >> 1) * 40, 14, 18, '#f4cf78'); } g.restore(); P([[x + 260, 240], [x + 260, 680]], { w: 11, col: '#7a5b40' }); if (!dem) { g.fillStyle = 'rgba(255,244,205,.20)'; g.beginPath(); g.moveTo(x, 680); g.lineTo(x + 520, 680); g.lineTo(x + 760, WH); g.lineTo(x + 40, WH); g.fill(); } }
    if (o.bien) { const s = o.bien, w = Math.max(420, [...s].reduce((z, c) => z + (c.charCodeAt(0) > 12000 ? 74 : 42), 0) + 90); R(1210 - w / 2, 110, w, 104, o.mauBien || '#2f6b57', 8); TX(s, 1210, 164, 66, { w: 800, col: '#fffdf6' }); }
    for (const [k, x] of o.do || []) DO_T[k](x); for (const x of o.den || [700, 1720]) { P([[x, 0], [x, 96]], { w: 6 }); P([[x - 74, 146], [x - 34, 92], [x + 34, 92], [x + 74, 146]], { close: 1, fill: '#e8b85a', w: 6 }); sangT(x, 170, 620, '255,226,160', dem ? .5 : .26); } if (dem) { g.globalCompositeOperation = 'multiply'; FR(0, 0, WW, WH, 'rgba(150,140,190,.55)'); g.globalCompositeOperation = 'source-over'; for (const x of o.den || [700, 1720]) sangT(x, 420, 760, '255,205,130', .34); } },
  canh(o) { const tr = o.troi || 'ngay'; troiT(tr); if (tr !== 'dem') { E(1760, 260, 84, 84, tr === 'chieu' ? '#ffd27a' : '#ffe9a0', 0); sangT(1760, 260, 520, '255,226,150', .55); } const nui = (y, h, c, k) => { g.beginPath(); g.moveTo(0, y); for (let i = 0; i <= 8; i++) g.quadraticCurveTo(i * 330 - 165, y - h * (.6 + ((i * 7 + k) % 5) / 6), i * 330, y - h * .25 * ((i + k) % 3)); g.lineTo(WW, WH); g.lineTo(0, WH); g.fillStyle = c; g.fill(); g.lineWidth = 6; g.strokeStyle = 'rgba(31,27,26,.5)'; g.stroke(); };
    const L = o.lop || []; if (L.includes('nui')) { nui(800, 420, tr === 'chieu' ? '#b98f96' : '#8fb0b8', 1); nui(880, 300, tr === 'chieu' ? '#97806f' : '#6f9c80', 3); } if (L.includes('bien')) { FR(0, 700, WW, 300, grad(0, 700, 0, 1000, '#3f8fb0', '#8fd0d0')); for (let i = 0; i < 26; i++) P([[(i * 311) % WW, 730 + (i * 47) % 230], [(i * 311) % WW + 110, 730 + (i * 47) % 230]], { w: 5, col: 'rgba(255,255,255,.6)' }); }
    if (L.includes('che')) for (let r = 0; r < 6; r++) { const y = 800 + r * 42; for (let i = 0; i < 26; i++) E(i * 100 + (r % 2) * 50, y, 66, 34, ['#5f9a4c', '#74ad55', '#4f8743'][r % 3], 4); } if (L.includes('lua')) { FR(0, 790, WW, 230, grad(0, 790, 0, 1020, '#d8c95a', '#93b04a')); for (let i = 0; i < 90; i++) { const x = (i * 173) % WW, y = 830 + (i * 53) % 180; P([[x, y], [x + 6, y - 40]], { w: 5, col: '#7f9a3c' }); } }
    if (L.includes('chua')) { R(820, 560, 780, 440, '#b0482f', 9); for (let i = 0; i < 5; i++) R(866 + i * 150, 620, 40, 380, '#d8604a', 6); R(1130, 700, 170, 300, '#5a2f28', 7); for (const [y, w] of [[560, 520], [400, 380]]) P([[1210 - w, y], [1210 - w * .72, y - 110], [1210 + w * .72, y - 110], [1210 + w, y], [1210 + w * .6, y - 24], [1210 - w * .6, y - 24]], { close: 1, fill: '#e0a13a', w: 9 }); R(980, 440, 460, 110, '#8a2f28', 8); TX('CHÙA BÌNH AN', 1210, 498, 48, { w: 800, col: YEL }); for (const x of [900, 1520]) { E(x, 690, 46, 54, RED, 6); sangT(x, 690, 160, '255,170,100', .4); } }
    if (L.includes('truong')) { R(300, 440, 1820, 560, '#d9b48c', 9); for (let r = 0; r < 3; r++) for (let i = 0; i < 13; i++) R(350 + i * 134, 480 + r * 150, 92, 104, '#8fc0d2', 5); R(1040, 340, 340, 660, '#c9764f', 9); E(1210, 440, 58, 58, '#fffdf6', 8); P([[1210, 440], [1210, 400]], { w: 7 }); P([[1210, 440], [1238, 452]], { w: 7 }); R(1110, 760, 200, 240, '#5a4638', 7); if (o.chu) { R(950, 540, 520, 110, '#fffdf6', 8); TX(o.chu, 1210, 598, coVua(o.chu, 74, 480), { w: 800, col: '#8a2f28' }); } }
    if (L.includes('cong')) { for (const x of [640, 1640]) { R(x, 470, 140, 560, '#b9a084', 9); R(x - 20, 430, 180, 56, '#8f7a62', 8); } R(600, 330, 1220, 120, '#8f3a30', 9); TX(o.chu || 'ĐẠI HỌC', 1210, 394, coVua(o.chu || 'ĐẠI HỌC', 80, 1100), { w: 800, col: '#ffe9b0' }); } if (L.includes('lancan')) { for (let i = 0; i < 26; i++) P([[i * 100, 860], [i * 100, 1010]], { w: 11 }); P([[-10, 856], [WW + 10, 856]], { w: 20 }); P([[-10, 856], [WW + 10, 856]], { w: 9, col: '#8d979b' }); } if (L.includes('pho')) for (let i = 0; i < 16; i++) { const h = 150 + (i * 97) % 330; FR(i * 158, 1000 - h, 140, h, tr === 'dem' ? '#2b3266' : '#9ab4bf'); if (tr === 'dem') for (let k = 0; k < 12; k++) if ((i * 5 + k) % 3) FR(i * 158 + 18 + (k % 3) * 40, 1024 - h + (k / 3 | 0) * 52, 18, 24, '#f4cf78'); }
    matDat(...(o.dat || (tr === 'dem' ? ['#4f4d74', '#35335a'] : ['#c9b48a', '#a58c62']))); if (L.includes('cay')) for (const [x, s] of [[230, 1.5], [2180, 1.6]]) cayT(x, 1030, s, tr === 'dem' ? '#33544a' : tr === 'chieu' ? '#8f9a48' : '#5f9a4c'); if (L.includes('gheda')) { R(300, 930, 420, 34, '#a5774a', 7); for (const a of [340, 680]) P([[a, 964], [a, 1050]], { w: 16 }); } },
  tau(o) { const dem = o.troi === 'dem'; FR(0, 0, WW, WH, grad(0, 0, 0, WH, '#eef1ee', '#c9d2d2')); FR(0, 0, WW, 150, '#d6dedd'); P([[-10, 150], [WW + 10, 150]], { w: 7 }); for (let i = 0; i < 5; i++) R(120 + i * 480, 40, 330, 34, '#fffbe6', 5);
    for (let i = 0; i < 4; i++) { const x = 70 + i * 600; R(x, 270, 480, 380, dem ? '#1e2a55' : '#9fd0e4', 12); g.save(); g.beginPath(); g.rect(x + 6, 276, 468, 368); g.clip(); for (let k = 0; k < 6; k++) { const h = 90 + (k * 71 + i * 40) % 170; FR(x + k * 84, 650 - h, 72, h, dem ? '#3a4684' : '#7fa9b8'); if (dem) FR(x + 20 + k * 84, 680 - h, 18, 22, '#f4cf78'); } g.fillStyle = 'rgba(255,255,255,.22)'; g.beginPath(); g.moveTo(x + 60, 270); g.lineTo(x + 190, 270); g.lineTo(x + 60, 650); g.lineTo(x - 70, 650); g.fill(); g.restore(); }
    R(-20, 720, WW + 40, 150, o.ghe || '#3f86a8', 8); R(-20, 860, WW + 40, 56, o.ghe2 || '#2f6d8c', 8); FR(0, 916, WW, 90, '#9aa7a8'); matDat('#b3bcbc', '#8a9596', 1000); P([[-10, 200], [WW + 10, 200]], { w: 18 }); P([[-10, 200], [WW + 10, 200]], { w: 8, col: '#e8b93a' }); for (let i = 0; i < 12; i++) { const x = 110 + i * 205; P([[x, 205], [x, 270]], { w: 8 }); E(x, 300, 30, 32, null, 10, '#59646b'); } for (const x of [560, 1780]) { P([[x, 150], [x, 1130]], { w: 26 }); P([[x, 150], [x, 1130]], { w: 13, col: '#e8b93a' }); } R(920, 160, 600, 76, '#22305c', 6); TX(o.chu || 'GA TIẾP THEO: BẾN THÀNH', 1220, 200, 30, { w: 700, col: '#ffd66b' }); },
};
async function napP(tl, base) { const ids = new Set(); tl.canh.forEach(c => { ids.add(c.nen + '|' + (c.gio || '')); if (c.doi) ids.add(c.doi + '|' + (c.gio || '')); });
  await Promise.all([...ids].map(async ig => { const [id, gio] = ig.split('|'), k = KP(id, gio); if (KHO[k]) return; const N = NEN[id], c = document.createElement('canvas'); c.width = WW; c.height = WH; const cg = c.getContext('2d'); let that = 0;
    const jpgName = N.file || id;
    if (N.art) {
      try {
        const prefix = (base && base.startsWith('/kc/')) ? '/kt/nen/' : '../tong_tai/nen/';
        const im = new Image(); im.src = prefix + N.art + '.jpg'; await im.decode();
        const z = Math.max(WW / im.naturalWidth, WH / im.naturalHeight), w = im.naturalWidth * z, h = im.naturalHeight * z;
        cg.imageSmoothingQuality = 'high'; cg.drawImage(im, (WW - w) / 2, (WH - h) * .6, w, h); that = 1;
      } catch (e) { /* fallback */ }
    } else if (N.tu || CLEAN_JPGS.has(jpgName)) {
      try { const im = new Image(); im.src = (base || 'nen/') + jpgName + (gio === 'dem' && N.hinhDem ? '_dem' : '') + '.jpg'; await im.decode(); const z = Math.max(WW / im.naturalWidth, WH / im.naturalHeight), w = im.naturalWidth * z, h = im.naturalHeight * z; cg.imageSmoothingQuality = 'high'; cg.drawImage(im, (WW - w) / 2, (WH - h) * .6, w, h); that = 1; } catch (e) { /* chưa có hình: vẽ tạm */ }
    }
    if (!that) { const og = g, of = FT; g = cg; FT = FTT; boil = 0; sd = 0; HALO = 0; if (N.tam) { VE_TAM[N.tam[0]]({ ...(N.tam[1] || {}), ...(k.endsWith(':dem') ? { troi: 'dem', den: [] } : {}) }); trangHong(); } else (VE_NEN[id] || VE_NEN[N.gan] || VE_NEN.pho_viet)(); g = og; FT = of; }
    const thu = (r, bl) => { const b = document.createElement('canvas'); b.width = WW / r | 0; b.height = WH / r | 0; const bg = b.getContext('2d'); bg.imageSmoothingQuality = 'high'; bg.filter = `blur(${bl}px)`; bg.drawImage(c, 0, 0, b.width, b.height); return b; };
    KHO[k] = { c, n: thu(2, 1.6), b: thu(4, 3.4), that }; })); }

/* ---------- người ---------- */
function mP(p, kin) { g.beginPath(); if (!kin) { g.moveTo(...p[0]); for (let i = 1; i < p.length - 1; i++) { const a = p[i], b = i === p.length - 2 ? p[i + 1] : [(p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2]; g.quadraticCurveTo(a[0], a[1], b[0], b[1]); } if (p.length === 2) g.lineTo(...p[1]); return; } const n = p.length; g.moveTo((p[n - 1][0] + p[0][0]) / 2, (p[n - 1][1] + p[0][1]) / 2); p.forEach((a, i) => { const b = p[(i + 1) % n]; g.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); }); g.closePath(); }
const vP = (w, fill, col = INK) => { g.lineJoin = g.lineCap = 'round'; if (HALO) { g.lineWidth = (w || 2) + 12; g.strokeStyle = HC; g.stroke(); return; } if (fill) { g.fillStyle = fill; g.fill(); } if (w) { g.lineWidth = w; g.strokeStyle = col; g.stroke(); } };
const thP = (p, w, fill, col) => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); if (fill) g.closePath(); vP(w, fill, col); };
function nguoiP(o) {
  if (DANG[o.dang].cho) return choQ(o); const th = o.huong === 'lai' ? 1 : o.huong === 'xa' ? -1 : 0; if (th) o = { ...o, p: { ...o.p, lean: 0, look: 0, tilt: s_(o.p.xedap ? 6 : 8) * 2 } };
  const c = DANG[o.dang], nam = o.dang === 'nam', f = o.f, p = o.p, t = T + (o.ph || 0), m = o.cam, br = s_(2.5, o.ph || 0) * 2.4, noi = o.noi || 0, LW = 11, ao = nam ? '#4d7c9a' : c.ao;
  g.save(); if (p.nam) { g.translate(-38 * f, -98); g.rotate(-Math.PI / 2 * f * .97); g.translate(0, 210); }
  const D = (q, a, l) => [q[0] + Math.sin(a * Math.PI / 180) * l * f, q[1] + Math.cos(a * Math.PI / 180) * l];
  const hip = [0, -150 + p.hip], r = p.lean * Math.PI / 180, neck = [Math.sin(r) * 132 * f, hip[1] - Math.cos(r) * 132 + br], sh = [neck[0] - Math.sin(r) * 18 * f, neck[1] + 20];
  const chi = (a, k, b, w) => { g.beginPath(); g.moveTo(...a); g.quadraticCurveTo(k[0], k[1], k[0] + (b[0] - k[0]) * .2, k[1] + (b[1] - k[1]) * .2); g.lineTo(...b); vP(w); };
  const tay = (a, sau) => { const e = D(sh, a[0], 68), h = D(e, a[1], 64); chi(sh, e, h, LW); if (!HALO) { const q = [sh[0] + (e[0] - sh[0]) * .42, sh[1] + (e[1] - sh[1]) * .42]; if (!c.nu || c.cavat || c.kinh) { thP([sh, q], 25); thP([sh, q], 16, null, sau ? toiMau(ao) : ao); } } g.beginPath(); g.arc(h[0], h[1], 8.5, 0, 7); vP(0, INK); return h; };
  const chan = (a, sau) => { const k = D(hip, a[0], 78), q = D(k, a[1], 72); chi(hip, k, q, LW); if (!HALO && !c.nu) { const z = [hip[0] + (k[0] - hip[0]) * .7, hip[1] + (k[1] - hip[1]) * .7]; thP([hip, z], 25); thP([hip, z], 16, null, sau ? toiMau(c.quan) : c.quan); } mP([[q[0] - 11 * f, q[1] - 7], [q[0] + 6 * f, q[1] - 13], [q[0] + 29 * f, q[1] - 3], [q[0] + 28 * f, q[1] + 6], [q[0] - 11 * f, q[1] + 6]], 1); vP(4.5, c.gia ? '#8a5a34' : '#ece2cc'); };
  const B = th ? thang(p, hip, sh, th, t) : null, TAY = (n) => { const [e, h] = B.tay[n]; const S0 = [sh[0] + n * 15, sh[1] + 4]; chi(S0, e, h, LW); if (!HALO && (!c.nu || c.cavat || c.kinh)) { const q = [S0[0] + (e[0] - S0[0]) * .5, S0[1] + (e[1] - S0[1]) * .5]; thP([S0, q], 25); thP([S0, q], 16, null, ao); } g.beginPath(); g.arc(h[0], h[1], 9.5, 0, 7); vP(0, INK); return h; }, CHAN = n => { const [k, q] = B.chan[n], h0 = [hip[0] + n * 11, hip[1]]; chi(h0, k, q, LW); if (!HALO && !c.nu) { const z = [h0[0] + (k[0] - h0[0]) * .8, h0[1] + (k[1] - h0[1]) * .8]; thP([h0, z], 25); thP([h0, z], 16, null, c.quan); } g.beginPath(); g.ellipse(q[0] + n * 2, q[1] + (th > 0 ? 1 : -2), 15, th > 0 ? 11 : 9, n * .16, 0, 7); vP(4.5, c.gia ? '#8a5a34' : '#ece2cc'); };
  if (th) { if (p.xedap || p.xemay) xeThang(p, th, 0); if (p.keo && th > 0) valiThang(B.tay[1][1], 1); if (o.balo && th > 0) { g.beginPath(); g.roundRect(neck[0] - 40, sh[1] - 4, 80, 104, 18); vP(6, '#b8432f'); } if (!(p.xedap || p.xemay)) for (const n of [-1, 1]) TAY(n); for (const n of [-1, 1]) CHAN(n); }
  if (p.ghe && p.gheN === 'ban') { const y = hip[1] + 8; P([[-48, y + 8], [50, y + 8], [62, 0], [44, 0], [34, y + 30], [-32, y + 30], [-42, 0], [-60, 0]], { close: 1, fill: '#d13f2c', w: 6 }); R(-52, y, 106, 15, '#e4533d', 6); } else if (p.ghe && p.gheN !== 'ghe' && p.gheN !== 'that') { const y = hip[1] + 10; R(-78, y, 170, 20, '#c98f55', 6); for (const x of [-60, 74]) P([[x, y + 20], [x, 0]], { w: 10 }); }
  const hB = th ? [0, 0] : tay(p.aB, 1); if (p.doB && !th) CAM_DO[p.doB](hB);
  if (p.keo && !th) { const x = hB[0] - 24 * f; thP([hB, [x, -122]], 6); g.beginPath(); g.roundRect(x - 50, -126, 100, 112, 12); vP(6, '#b8432f'); if (!HALO) { for (const q of [-20, 20]) thP([[x + q, -114], [x + q, -28]], 4, null, 'rgba(70,20,16,.55)'); thP([[x - 50, -64], [x + 50, -64]], 6, null, '#d8b26a'); } for (const q of [-30, 30]) { g.beginPath(); g.arc(x + q, -7, 8, 0, 7); vP(0, INK); } }
  if (o.balo && !th) { mP([[neck[0] - 10 * f, sh[1] - 6], [neck[0] - 62 * f, sh[1] - 2], [hip[0] - 70 * f, hip[1] - 24], [hip[0] - 14 * f, hip[1] - 4]], 1); vP(6, '#b8432f'); }
  if (!th) { chan(p.l2, 1); chan(p.l1); }
  { const n = [Math.cos(r), Math.sin(r) * f], a = c.nu ? 19 : 23, b = c.nu ? 50 : 31, dd = c.nu ? 36 : 14, vay = c.nu ? Math.sin(t * 2.2) * 2 : 0, th = [[neck[0] - a * n[0], sh[1] - 12 - a * n[1]], [neck[0] + a * n[0], sh[1] - 12 + a * n[1]], [(neck[0] + hip[0]) / 2 + (a + b) / 2 * .98, (neck[1] + hip[1]) / 2 + 10], [hip[0] + b + vay, hip[1] + dd], [hip[0], hip[1] + dd + 7], [hip[0] - b + vay, hip[1] + dd], [(neck[0] + hip[0]) / 2 - (a + b) / 2 * .98, (neck[1] + hip[1]) / 2 + 10]];
    g.beginPath(); g.moveTo(...th[0]); g.lineTo(...th[1]); g.quadraticCurveTo(...th[2], ...th[3]); g.quadraticCurveTo(...th[4], ...th[5]); g.quadraticCurveTo(...th[6], ...th[0]); g.closePath(); vP(6, ao);
    if (!HALO) { g.save(); g.clip(); g.fillStyle = 'rgba(25,12,40,.20)'; g.beginPath(); g.moveTo(neck[0] - 70 * f, neck[1] - 10); g.lineTo(neck[0] - 6 * f, neck[1]); g.quadraticCurveTo(hip[0] - 2 * f, hip[1] - 50, hip[0] - 12 * f, hip[1] + 60); g.lineTo(hip[0] - 90 * f, hip[1] + 60); g.fill(); if (c.cham || c.nu && c.gia) for (const [x, y] of [[-12, 36], [14, 58], [-20, 84], [18, 104], [-4, 124], [34, 132], [-34, 126]]) { g.beginPath(); g.arc(neck[0] + x, sh[1] + y - 6, c.cham ? 7 : 4, 0, 7); g.fillStyle = c.cham || 'rgba(255,240,245,.7)'; g.fill(); } g.restore(); }
    if (c.cavat) thP([[neck[0] + 4 * f, sh[1] - 8], [neck[0] + 12 * f, sh[1] + 40], [neck[0] + 4 * f, sh[1] + 56], [neck[0] - 5 * f, sh[1] + 40]], 4, c.cavat); if (c.dayVang && !HALO) { g.beginPath(); g.ellipse(neck[0], sh[1] - 2, 24, 20, 0, .15, Math.PI - .15); g.lineWidth = 6; g.strokeStyle = '#e8b93a'; g.stroke(); }
    if (!HALO && c.ong_nghe) { thP([[neck[0] - 18, sh[1] - 6], [neck[0] - 22, sh[1] + 42], [neck[0] + 18, sh[1] + 48], [neck[0] + 20, sh[1] - 6]], 5.5, null, '#334155'); E(neck[0] + 18 * f, sh[1] + 52, 9.5, 9.5, '#cbd5e1', 4); }
    if (!HALO && c.khan) { R(neck[0] - 24, sh[1] - 10, 48, 17, c.khan, 4.5); P([[neck[0] - 12 * f, sh[1] + 6], [neck[0] - 22 * f, sh[1] + 52], [neck[0] - 4 * f, sh[1] + 48], [neck[0] + 2 * f, sh[1] + 6]], { close: 1, fill: c.khan, w: 4.5 }); }
    if (!HALO && c.mic_cai) { R(neck[0] + 10 * f, sh[1] + 26, 9, 13, '#0f172a', 2.5); E(neck[0] + 14.5 * f, sh[1] + 24, 4.5, 4.5, '#cbd5e1', 2); }
    if (!HALO && c.ghim) { E(neck[0] - 14 * f, sh[1] + 28, 5.5, 5.5, c.ghim, 2.5); } }
  if (th && o.balo && !HALO) { if (th > 0) for (const n of [-1, 1]) thP([[neck[0] + n * 17, sh[1] - 10], [neck[0] + n * 20, sh[1] + 52]], 8, null, '#b8432f'); } if (th < 0 && o.balo) { g.beginPath(); g.roundRect(neck[0] - 40, sh[1] - 8, 80, 108, 20); vP(6, '#b8432f'); if (!HALO) { g.beginPath(); g.roundRect(neck[0] - 27, sh[1] + 44, 54, 40, 9); vP(4.5, '#cf5a44'); } }
  if (th && (p.xedap || p.xemay)) { if (th > 0) xeThang(p, th, 1); for (const n of [-1, 1]) TAY(n); if (th < 0) xeThang(p, th, 1); } if (th < 0 && p.keo) valiThang(B.tay[1][1], -1);
  const tl = (p.tilt + (noi ? s_(10) * 2.2 * noi : s_(1.7, o.ph || 0) * 1.4)) * f, dx = neck[0] + 4 * f + Math.sin(r) * 60 * f, dy = neck[1] - 62, tm = nam ? '#2b2622' : c.tocMau || '#2f2a27', RD = 65;
  thP([[neck[0], neck[1] + 8], [dx, dy + 40]], LW);
  if (nam && th) { if (th < 0) o.khan = 1; } else if (nam) { const q = p.gio ? 1 : .35, w = k => Math.sin(t * (p.gio ? 13 : 3) - k) * (p.gio ? 9 : 3); mP([[neck[0] - 16 * f, neck[1] - 4], [neck[0] - 50 * f, neck[1] + 4 + w(0) + (1 - q) * 18], [neck[0] - (50 + 60 * q) * f, neck[1] + w(1.1) + (1 - q) * 60], [neck[0] - (46 + 60 * q) * f, neck[1] + 22 + w(1.1) + (1 - q) * 62], [neck[0] - 30 * f, neck[1] + 24]], 1); vP(5, '#c23a26'); }
  g.save(); g.translate(dx, dy); g.rotate(tl * Math.PI / 180);
  const tr = (x, y, a, b, q = 0) => { g.beginPath(); g.ellipse(x, y, a, b, q, 0, 7); vP(6, tm); };
  if (c.toc == 'bui') tr(-44 * f, -52, 27, 26); if (c.toc == 'dai') { mP([[-40 * f, -40], [-88 * f, 0], [-82 * f, 96], [-26 * f, 96], [6 * f, 30]], 1); vP(6, tm); } if (c.toc == 'haibim') for (const s of [-1, 1]) tr(s * 70, 18, 15, 30, s * -.3); if (c.toc == 'bob') { mP([[-60, -40], [-84, 40], [-50, 68], [50, 68], [84, 40], [60, -40]], 1); vP(6, tm); }
  g.beginPath(); g.arc(0, 0, RD, 0, 7); vP(6.5, '#fffaf0');
  if (!HALO) { g.save(); g.beginPath(); g.arc(0, 0, RD - 3, 0, 7); g.clip(); g.beginPath(); g.rect(-100, -100, 200, 200); g.moveTo(16 * f + RD + 2, -12); g.arc(16 * f, -12, RD + 2, 0, Math.PI * 2, true); g.fillStyle = 'rgba(150,105,120,.24)'; g.fill('evenodd'); g.restore(); }
  if (th < 0 && !HALO && c.toc !== 'troc') { g.beginPath(); g.arc(0, 0, RD - 1, 0, 7); if (c.toc === 'hoi') { g.save(); g.clip(); FR(-80, -10, 160, 40, tm); g.restore(); } else { g.fillStyle = tm; g.fill(); g.save(); g.clip(); g.fillStyle = '#fffaf0'; g.beginPath(); g.ellipse(0, 78, 46, nam || !c.nu ? 34 : 24, 0, 0, 7); g.fill(); g.restore(); g.strokeStyle = 'rgba(255,255,255,.18)'; g.lineWidth = 5; for (const q of [-26, 4, 30]) { g.beginPath(); g.arc(q, 6, 40, Math.PI * 1.2, Math.PI * 1.55); g.stroke(); } } }
  const mai = (a0, a1, cy, cx) => { if (HALO || th < 0) return; g.beginPath(); g.arc(0, 0, RD + 1, Math.PI * a0, Math.PI * a1); g.quadraticCurveTo((cx || 0) + 10 * f, cy, Math.cos(Math.PI * a0) * RD, Math.sin(Math.PI * a0) * RD); g.closePath(); vP(5.5, tm); g.beginPath(); g.arc(0, 0, RD - 13, Math.PI * 1.32, Math.PI * 1.56); g.lineWidth = 5; g.strokeStyle = 'rgba(255,255,255,.22)'; g.stroke(); };
  if (c.toc == 'dung') { const v = (p.gio ? 9 : 2) * Math.sin(t * 6) - (p.gio ? 9 : 0) * 1; thP([[-50, -44], [(-46 * f + v) , -84], [-22, -68], [-6 + v, -104], [12, -68], [30 + v, -90], [48, -46], [20, -60], [-18, -60]], 5, tm); }
  if (['bui', 'dai', 'haibim', 'bob'].includes(c.toc)) mai(.98, 2.02, -44); if (c.toc == 'ngan') mai(1.04, 1.96, -58); if (c.toc == 're') { mai(1.02, 1.97, -58, 26 * f); mP([[2 * f, -62], [22 * f, -92], [50 * f, -60], [28 * f, -56]], 1); vP(5, tm); } if (c.toc == 'troc') mai(1.13, 1.87, -58); if (c.toc == 'hoi') { tr(-61 * f, -2, 11, 20); tr(59 * f, -6, 7, 14); thP([[-8, -64], [2, -80], [12, -64]], 5); }
  if (!HALO && th >= 0) { const L = cl(p.look, -1.1, 1.1), ex = L * 16 * f, ey = p.ly + 2 + (['mu', 'non'].includes(c.toc) ? 6 : 0), bl = p.nham || p.nam && !noi || ((t * .37 + (o.ph || 0)) % 1) > .965, net = (q, w = 5.5) => { mP(q); vP(w); };
    for (const q of [-37, 37]) { g.fillStyle = m == 'cuoi' || m == 'am' ? 'rgba(232,110,90,.42)' : 'rgba(232,110,90,.22)'; g.beginPath(); g.ellipse(ex + q, ey + 19, 11, 7, 0, 0, 7); g.fill(); }
    for (const q of [-20, 20]) { if (bl || m == 'khoc' && !noi) net([[ex + q - 10, ey], [ex + q, ey + 6], [ex + q + 10, ey]]); else if (m == 'cuoi' || m == 'am') net([[ex + q - 10, ey + 5], [ex + q, ey - 9], [ex + q + 10, ey + 5]]); else { const k = m == 'ngac' ? 1.4 : m == 'lo' ? 1.12 : 1; g.fillStyle = INK; g.beginPath(); g.ellipse(ex + q, ey, 6 * k, (m == 'met' ? 5 : 9.5) * k, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + q + 2 * f, ey - 3.5 * k, 2.4 * k, 0, 7); g.fill(); if (m == 'met') net([[ex + q - 11, ey - 6], [ex + q, ey - 7], [ex + q + 11, ey - 6]], 5); } }
    const lm = { buon: [-18, -28], khoc: [-16, -28], lo: [-19, -29], am: [-23, -27], met: [-18, -22], gian: [-28, -15], ngac: [-35, -36], nghiem: [-22, -20], cuoi: [-24, -28], thuong: [-23, -24] }[m] || [-23, -24]; for (const q of [-1, 1]) net([[ex + q * 33, ey + lm[0]], [ex + q * 22, ey + (lm[0] + lm[1]) / 2 - 3], [ex + q * 11, ey + lm[1]]], 4.6);
    if (c.kinhDen) { for (const q of [-20, 20]) R(ex + q - 18, ey - 12, 36, 24, '#151517', 5); thP([[ex - 3, ey - 5], [ex + 3, ey - 5]], 5); } if (c.seo) thP([[ex + 34 * f, ey + 14], [ex + 46 * f, ey + 32]], 4, null, '#b4574e'); if (c.kinh) { for (const q of [-20, 20]) { g.beginPath(); g.arc(ex + q, ey, 17, 0, 7); vP(4.2, 'rgba(200,228,240,.35)'); } thP([[ex - 3, ey], [ex + 3, ey]], 4); } if (c.gia) for (const q of [-1, 1]) net([[ex + q * 45, ey + 6], [ex + q * 49, ey + 13], [ex + q * 44, ey + 21]], 2.6);
    const my = ey + 32; if (noi > .06) { g.beginPath(); g.moveTo(ex - 14, my - 3); g.quadraticCurveTo(ex, my + 1, ex + 14, my - 3); g.quadraticCurveTo(ex + 11, my + 5 + noi * 24, ex, my + 5 + noi * 24); g.quadraticCurveTo(ex - 11, my + 5 + noi * 24, ex - 14, my - 3); g.closePath(); vP(4.5, '#7a2f2a'); if (noi > .4) { g.fillStyle = '#e2766b'; g.beginPath(); g.ellipse(ex, my + 2 + noi * 18, 7, noi * 5, 0, 0, 7); g.fill(); } }
    else if (m == 'cuoi') { g.beginPath(); g.moveTo(ex - 17, my - 5); g.quadraticCurveTo(ex, my - 1, ex + 17, my - 5); g.quadraticCurveTo(ex + 10, my + 15, ex, my + 15); g.quadraticCurveTo(ex - 10, my + 15, ex - 17, my - 5); g.closePath(); vP(4.5, '#7a2f2a'); } else if (m == 'ngac') { g.beginPath(); g.ellipse(ex, my + 5, 8, 12, 0, 0, 7); vP(4.5, '#7a2f2a'); } else if (m == 'lo') net([[ex - 15, my + 3], [ex - 7, my - 4], [ex, my + 4], [ex + 7, my - 4], [ex + 15, my + 3]], 5); else net(['buon', 'khoc', 'gian'].includes(m) ? [[ex - 13, my + 7], [ex, my - 6], [ex + 13, my + 7]] : ['nghiem', 'met'].includes(m) ? [[ex - 11, my], [ex, my + 1], [ex + 11, my]] : [[ex - 13, my - 4], [ex, my + 9], [ex + 13, my - 4]], 5);
    if (c.ria) { mP([[ex - 18, my - 10], [ex, my - 18], [ex + 18, my - 10]]); vP(7, null, tm == '#d9d4cf' ? '#b5aca4' : tm); }
    const le = (X, Y, z, k) => { g.globalAlpha = 1 - z * z; g.beginPath(); g.moveTo(X, Y - 15 * k); g.quadraticCurveTo(X + 11 * k, Y + 5, X, Y + 7 * k); g.quadraticCurveTo(X - 11 * k, Y + 5, X, Y - 15 * k); g.fillStyle = '#7cc0e4'; g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); g.globalAlpha = 1; };
    if (m == 'khoc') for (const q of [-20, 20]) { const z = (t * .7 + (q > 0 ? .4 : 0)) % 1; le(ex + q, ey + 16 + z * 40, z, 1); } if (m == 'lo' || m == 'met') { const z = (t * .8) % 1; le(-48 * f, -24 + z * 44, z, 1.1); } if (m == 'gian') { g.save(); g.translate(46 * f, -44); for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); thP([[4, 5], [6, 15], [16, 15]], 5, null, RED); } g.restore(); } }
  if (c.toc == 'non') { g.beginPath(); g.moveTo(-108, -20); g.quadraticCurveTo(-40, -70, 0, -114); g.quadraticCurveTo(40, -70, 108, -20); g.quadraticCurveTo(0, 2, -108, -20); g.closePath(); vP(6, '#ecd9a0'); if (!HALO) { g.save(); g.clip(); g.fillStyle = 'rgba(120,80,30,.22)'; g.beginPath(); g.moveTo(0, -114); g.lineTo(-120 * f, 0); g.lineTo(-10 * f, 0); g.fill(); g.strokeStyle = 'rgba(120,90,40,.45)'; g.lineWidth = 2.5; for (const q of [.4, .7]) { g.beginPath(); g.moveTo(-108 * q, -114 + 94 * q); g.quadraticCurveTo(0, -114 + 112 * q, 108 * q, -114 + 94 * q); g.stroke(); } g.restore(); } }
  if (c.toc == 'mu') { g.beginPath(); g.arc(0, -6, RD + 3, Math.PI * 1.01, -.03); g.closePath(); vP(6, c.muMau); if (th > 0) { g.beginPath(); g.ellipse(0, -10, 50, 13, 0, 0, 7); vP(5, c.muMau); } else if (!th) { thP([[24 * f, -8], [98 * f, -4]], 12, null, INK); if (!HALO) thP([[28 * f, -8], [94 * f, -5]], 5, null, c.muMau); } }
  if (!HALO && c.bang_dau) { R(-RD + 3, -40, RD * 2 - 6, 17, c.bang_dau, 5); thP([[-RD + 10, -31.5], [RD - 10, -31.5]], 4.5, null, '#dc2626'); }
  if (!HALO && c.no_dau) { g.beginPath(); g.arc(0, -10, RD + 5, Math.PI * 1.12, Math.PI * 1.88); g.lineWidth = 7; g.strokeStyle = c.no_dau; g.stroke(); const bx = -22 * f, by = -RD - 4; P([[bx, by], [bx - 22, by - 16], [bx - 20, by + 12]], { close: 1, fill: c.no_dau, w: 4.5 }); P([[bx, by], [bx + 22, by - 14], [bx + 20, by + 12]], { close: 1, fill: c.no_dau, w: 4.5 }); E(bx, by, 7, 7, '#fef08a', 3); }
  if (!HALO && c.mu_phi_cong) { P([[-RD - 6, -24], [-RD + 4, -84], [RD - 4, -84], [RD + 6, -24]], { close: 1, fill: c.mu_phi_cong, w: 6 }); R(-RD - 10, -28, RD * 2 + 20, 12, '#020617', 4); P([[22 * f, -18], [94 * f, -14]], { w: 12, col: '#020617' }); E(0, -56, 13, 10, '#facc15', 3); }
  if (!HALO && c.mu_tiep_vien) { P([[-RD * .68, -42], [-RD * .52, -82], [RD * .52, -82], [RD * .68, -42]], { close: 1, fill: c.mu_tiep_vien, w: 5.5 }); R(-RD * .7, -50, RD * 1.4, 9, '#fbbf24', 3); }
  if (!HALO && c.tainghe) { g.beginPath(); g.arc(0, -4, RD + 9, Math.PI * 1.05, Math.PI * 1.95); g.lineWidth = 11; g.strokeStyle = '#1e293b'; g.stroke(); for (const s of [-1, 1]) { E(s * (RD + 4), 4, 14, 25, '#0f172a', 5); E(s * (RD + 6), 4, 6.5, 15, c.tainghe, 2); } }
  g.restore();
  if (nam) { mP([[neck[0] - 26 * f, neck[1] - 12], [neck[0], neck[1] - 2], [neck[0] + 27 * f, neck[1] - 13], [neck[0] + 25 * f, neck[1] + 11], [neck[0], neck[1] + 20], [neck[0] - 26 * f, neck[1] + 11]], 1); vP(5, '#d8432b'); }
  if (th) { if (o.khan) for (const n of [-1, 1]) { const w = Math.sin(t * 7 + n) * 5; mP([[neck[0] + n * 2, neck[1] + 6], [neck[0] + n * 17, neck[1] + 8], [neck[0] + n * 22 + w, neck[1] + 64], [neck[0] + n * 8 + w, neck[1] + 68]], 1); vP(4.5, '#c23a26'); } const h = B.tay[1][1]; if (['dien_thoai', 'dt_xem', 'o', 'coc', 'cocts', 'phong_bi', 'giay'].includes(p.do)) { CAM_DO[p.do](h, 1); g.beginPath(); g.arc(h[0], h[1], 8.5, 0, 7); vP(0, INK); } g.restore(); return; }
  const hF = tay(p.aF); if (p.do) { CAM_DO[p.do](p.do == 'thung' && f < 0 ? [hF[0] - 70, hF[1]] : p.do == 'dien_thoai' ? hF : [hF[0] - (f < 0 ? 20 : 0), hF[1]], f); g.beginPath(); g.arc(hF[0], hF[1], 8.5, 0, 7); vP(0, INK); }
  g.restore();
}
const toiMau = h => { const n = parseInt(h.slice(1), 16); return `rgb(${(n >> 16) * .74 | 0},${(n >> 8 & 255) * .72 | 0},${(n & 255) * .78 | 0})`; };

/* ---------- đi theo con đường trong tranh ----------
   DUONG: x, y = điểm xa nhất nơi con đường chụm lại (đường chân trời); cong = tâm đường ở từng cỡ người (1 là đứng gần, .5 là nhỏ bằng nửa); min = đi xa nhất tới cỡ nào.
   ngoi = [x, y đất, 'ban' bàn ăn vỉa hè | 'ghe' ghế dài]: chỗ ngồi nép bên đường, không ngồi giữa lối đi. */
const DUONG = { cho_dem: { x: 1210, y: 669, ngoi: [1740, 1085, 'ban'] }, pho_dai: { x: 1210, y: 691, ngoi: [262, 975, 'ban'] }, pho_dai_ngay: { x: 1210, y: 691, ngoi: [262, 975, 'ban'] }, ngo_dai: { x: 1250, y: 714, ngoi: [880, 1090, 'ban'] }, dai_bac_101: { x: 1200, y: 890, min: .36, ngoi: [2063, 1050, 'ghe'] }, pho_mua_bao: { x: 1205, y: 812, ngoi: [1800, 1070, 'ghe'] }, ga_dai_bac: { x: 1210, y: 820, ngoi: [600, 1110, 'ghe'] },
  xom_tro: { x: 1590, y: 760, ngoi: [1110, 1180, 'ban'] }, benh_vien: { x: 2010, y: 700, cong: [[1, 1800], [.5, 1910], [.3, 1960]], ngoi: [1800, 1270, 'ghe'] }, lang_que: { x: 1300, y: 700, min: .4, cong: [[1, 1180], [.88, 760], [.69, 500], [.5, 700], [.3, 1050]], ngoi: [1180, 1225, 'ghe'] }, nha_que: { x: 1210, y: 767, min: .42, cong: [[1, 1120], [.4, 1950]], ngoi: [1120, 1225, 'ban'] }, nha_que_tet: { x: 1000, y: 767, min: .6, cong: [[1, 960], [.6, 980]], ngoi: [960, 1235, 'ban'] } };
// đo theo từng hình tranh Đài Loan, Việt Nam. ngoi kiểu 'hoc' = bàn học; 'that' = ghế có sẵn trong tranh [x, y đất, 'that', cỡ người, y mặt ghế]; cho = chỗ có sẵn trong tranh cho riêng một việc (giường, tủ lạnh)
Object.assign(DUONG, { thap_phan: { x: 1207, y: 768, ngoi: [440, 1018, 'ban'] },
  truong_cap3: { x: 1210, y: 739, ngoi: [1970, 985, 'ghe'] },
  tram_xe_buyt: { x: 1210, y: 722, min: .6, ngoi: [1192, 940, 'that', .72, 836] },
  cho: { x: 1207, y: 580, ngoi: [1880, 975, 'ban'] },
  pho_viet: { x: 1310, y: 585, ngoi: [600, 1010, 'ban'] },
  thu_vien: { x: 1207, y: 597, ngoi: [1790, 1095, 'hoc'] },
  kho_dong_hang: { x: 1223, y: 519, ngoi: [1760, 1000, 'ghe'] },
  can_tin: { x: 1207, y: 597, ngoi: [1560, 1140, 'ban'] },
  cau_vuot: { x: 1207, y: 650, ngoi: [1820, 1018, 'ghe'] },
  hanh_lang_ktx: { x: 1207, y: 566, ngoi: [1790, 1030, 'ghe'] },
  ben_xe: { x: 1285, y: 530, ngoi: [640, 985, 'ban'] },
  san_truong: { x: 1207, y: 690, ngoi: [600, 965, 'ghe'] },
  san_thuong: { x: 1210, y: 560, min: .48, ngoi: [1760, 960, 'ghe'] },
  cong_vien: { x: 1330, y: 597, cong: [[1, 1210], [.5, 1285], [.3, 1310]], ngoi: [780, 965, 'ghe'] },
  doi_che: { x: 1440, y: 600, cong: [[1, 1210], [.5, 1290], [.3, 1410]], ngoi: [1900, 985, 'ghe'] },
  den_dai: { x: 1210, y: 620, min: .5, ngoi: [1900, 1000, 'ghe'] },
  nong_trai: { x: 1207, y: 566, ngoi: [1600, 990, 'ghe'] },
  ruong_lua: { x: 1190, y: 441, min: .4, cong: [[1, 1210], [.64, 1285], [.44, 1285], [.29, 1190]], ngoi: [1560, 1000, 'ghe'] },
  san_bay: { x: 1210, y: 560, min: .5, ngoi: [1820, 1010, 'ghe'] },
  bien_dai: { x: 1210, y: 463, min: .5, ngoi: [1640, 1080, 'ghe'] },
  cong_dai_hoc: { x: 1207, y: 753, ngoi: [1880, 1040, 'ghe'] },
  cong_truong: { x: 1210, y: 644, ngoi: [1760, 1018, 'ghe'] },
  san_ga: { x: 1170, y: 784, ngoi: [640, 1090, 'ghe'] },
  tau_dem: { x: 1207, y: 566, min: .5, ngoi: [1880, 1147, 'that', .85, 1000] },
  tau_dien: { x: 1207, y: 566, min: .5, ngoi: [1880, 1147, 'that', .85, 1000] },
  xe_buyt: { x: 1207, y: 566, min: .6, ngoi: [2010, 1147, 'that', .85, 1005] },
  bep_nha: { x: 1210, y: 560, min: .75, ngoi: [1210, 1180, 'ban'] },
  tiem_giat: { x: 1210, y: 504, min: .55, ngoi: [1640, 1020, 'ghe'] },
  dai_su_quan: { x: 1210, y: 560, min: .65, ngoi: [1760, 1030, 'ghe'] },
  phong_tro_dai: { x: 1290, y: 545, min: .7, ngoi: [1130, 1190, 'hoc'], cho: { ngu: [640, 640, .78, -1, -.52], motulanh: [1652, 985, .62, 1, 0, [1790, 550, 2078, 950]] } },
  bep_quan: { x: 1210, y: 560, min: .65, ngoi: [1210, 1180, 'ban'] },
  xuong_thuc_pham: { x: 1210, y: 560, min: .65, ngoi: [1640, 1060, 'ghe'] },
  lop_tieng_viet: { x: 1210, y: 560, min: .65, ngoi: [1640, 1110, 'hoc'] },
  ngan_hang: { x: 1210, y: 560, min: .6, ngoi: [1760, 1030, 'ghe'] },
  so_di_dan: { x: 1210, y: 560, min: .6, ngoi: [1690, 1040, 'ghe'] },
  quan_an_dai: { x: 1210, y: 566, min: .6, ngoi: [1480, 1150, 'ban'] },
  lop_hoc: { x: 1210, y: 560, min: .65, ngoi: [1640, 1110, 'hoc'] },
  buu_dien: { x: 1210, y: 560, min: .6, ngoi: [1690, 1040, 'ghe'] },
  cua_hang: { x: 1210, y: 540, min: .6, ngoi: [1640, 1110, 'ban'] },
  quan_tra_sua: { x: 1210, y: 560, min: .7, ngoi: [1600, 1120, 'ban'] } });
// Hàn Quốc
Object.assign(DUONG, { han_pho_dem: { x: 1201, y: 715, ngoi: [596, 1019, 'ban'] },
  han_pho_ngay: { x: 1189, y: 718, ngoi: [1744, 1028, 'ban'] },
  han_ngo_doc: { x: 1256, y: 622, min: .55, ngoi: [683, 1100, 'ghe'] },
  han_cho: { x: 1221, y: 680, ngoi: [1395, 1115, 'ban'] },
  han_phong_tro: { x: 1235, y: 560, min: .7, cho: { ngu: [440, 868, .86, -1, -.12], motulanh: [1590, 1075, .74, 1, 0, [1752, 345, 2094, 1030]] }, ngoi: [1250, 1181, 'ban'] },
  han_ky_tuc_xa: { x: 1215, y: 560, min: .7, cho: { ngu: [300, 708, .62, -1, -.2] }, ngoi: [1235, 1158, 'hoc'] },
  han_goshiwon: { x: 1279, y: 550, min: .7, cho: { ngu: [835, 662, .66, -1, -.3] }, ngoi: [1323, 1164, 'hoc'] },
  han_san_thuong: { x: 1215, y: 594, min: .5, ngoi: [2006, 1013, 'that', 0.64, 816] },
  han_cong_dai_hoc: { x: 1215, y: 767, ngoi: [1773, 1129, 'ghe'] },
  han_san_truong: { x: 1195, y: 654, ngoi: [285, 1158, 'that', 0.85, 979] },
  han_lop_hoc: { x: 1215, y: 560, min: .65, ngoi: [1541, 1144, 'hoc'] },
  han_thu_vien: { x: 1221, y: 579, min: .55, ngoi: [1454, 1144, 'hoc'] },
  han_san_ga: { x: 1215, y: 680, ngoi: [1395, 1129, 'ghe'] },
  han_tau_dien: { x: 1215, y: 580, min: .55, ngoi: [1773, 1158, 'that', 0.85, 950, -0.22] },
  han_tram_xe_buyt: { x: 1215, y: 724, min: .6, ngoi: [1221, 932, 'that', 0.72, 845] },
  han_san_bay: { x: 1215, y: 620, min: .5, ngoi: [1628, 1100, 'ghe'] },
  han_cua_hang: { x: 1221, y: 545, min: .6, ngoi: [2035, 1245, 'that', 0.85, 973, 0.42] },
  han_quan_thit: { x: 1206, y: 579, min: .55, ngoi: [1235, 1158, 'ban'] },
  han_leu_an_dem: { x: 1206, y: 579, min: .65, ngoi: [1366, 1158, 'ban'] },
  han_bep_quan: { x: 1221, y: 560, min: .7, ngoi: [1206, 1181, 'ban'] },
  han_xuong: { x: 1215, y: 724, ngoi: [1512, 1129, 'ghe'] },
  han_nha_kinh: { x: 1206, y: 651, ngoi: [1454, 1152, 'ghe'] },
  han_kho_hang: { x: 1221, y: 594, min: .55, ngoi: [1599, 1115, 'ghe'] },
  han_cong_truong: { x: 1215, y: 666, min: .5, ngoi: [1686, 1086, 'ghe'] },
  han_pho_tuyet: { x: 1221, y: 732, ngoi: [596, 1115, 'ghe'] },
  han_song: { x: 1134, y: 692, ngoi: [349, 1106, 'that', 0.74, 973] },
  han_cung_dien: { x: 1215, y: 790, min: .5, ngoi: [1860, 1086, 'ghe'] },
  han_lang_co: { x: 1142, y: 500, ngoi: [654, 1115, 'ghe'] },
  han_di_tru: { x: 1221, y: 560, min: .65, ngoi: [1584, 1115, 'ghe'] },
  han_ngan_hang: { x: 1235, y: 560, min: .65, ngoi: [1686, 1115, 'ghe'] },
  han_benh_vien: { x: 1235, y: 550, min: .5, ngoi: [1613, 1094, 'ghe'] },
  han_tiem_giat: { x: 1235, y: 520, min: .6, ngoi: [1613, 1094, 'ghe'] } });
const DI_SAU = new Set(['dibo', 'dapxe', 'laixe', 'keovalidi', 'chay']), XA_LOI = /(ngắm|rời|ra đi|lên đường|đi về|đi tới|đi đến|xa dần|đi xa|chia tay|quay lưng|tạm biệt|bỏ đi|theo sau)/u, TOC_DO = { dibo: .3, keovalidi: .3, chay: .75, dapxe: .62, laixe: .85 };
const GHE_H = new Set(['viet', 'ngoi', 'ngoidt', 'an', 'hoc', 'guc', 'uong_ngoi']);
const DG = id => { const D = DUONG[id]; if (!D) return null; if (!D.cong || NEN[id].moi) { const K = KHO['p:' + id] || KHO['p:' + id + ':dem']; if (K && !K.that) return { x: 1210, y: 774, min: .56, ngoi: [1640, 1150, D.ngoi[2] === 'that' ? 'ghe' : D.ngoi[2]] }; } return D; };
const tamDuong = (D, N, r) => { if (!D.cong) return D.x + (N.fx - D.x) * r; const c = D.cong; if (r >= c[0][0]) return c[0][1] + (r - 1) * (c[0][1] - D.x); for (let i = 1; i < c.length; i++) if (r >= c[i][0]) { const u = (r - c[i][0]) / (c[i - 1][0] - c[i][0]); return mix(c[i][1], c[i - 1][1], u * u * (3 - 2 * u)); } return c[c.length - 1][1]; };
const neoCua = (cs, id, giua) => { const D = DG(id); if (!D || !cs.neo || cs.doi || giua) return null; const N = NEN[id], r = D.ngoi[3] || (D.ngoi[1] - D.y) / (N.gy - D.y); return { r, that: D.ngoi[2] === 'that' ? D.ngoi[4] : 0, doc: D.ngoi[5] || 0, gx: D.ngoi[0], lan: (D.ngoi[0] - tamDuong(D, N, r)) / r }; };
const neoR = (cs, id, giua) => { const n = neoCua(cs, id, giua); return n ? n.r : 1; }, neoY = (cs, id, giua) => { const D = DG(id), n = neoCua(cs, id, giua); return n ? D.y + (NEN[id].gy - D.y) * n.r : NEN[id].gy; };
/* gắn hướng cho từng đoạn đi: lại gần máy, hay đi xa dần; hai cảnh đi liền nhau thì đổi hướng cho đỡ lặp */
function diSau(tl, cs, dc, A, het) { cs.neo = !cs.ban && A.some(a => a.ev.some(e => GHE_H.has(e.hanh))) ? 1 : 0; A.forEach(a => { a.sau = 1; }); const noi = tl.noi.some(q => q.ai && q.t >= cs.t0), manh = A.some(a => a.ev.some(e => ['khoc', 'buon', 'lo', 'am'].includes(e.cam)));
  const h0 = !noi && !manh && A.length === 1 && tl.huongCu === 'lai' ? 'xa' : 'lai'; let moi = null; dc.forEach(d => { if (!DI_SAU.has(d.h) || d.huong === 'ngang') return; const h = d.huong || h0; moi = h; d.v = 0; d.sau = h === 'xa' ? 1 : -1; d.k = TOC_DO[d.h]; d.t0 = Math.max(d.t0, cs.t0); d.het = Math.min(d.t1, het); }); if (moi) tl.huongCu = moi; }
const luiXa = (a, t) => a.dc.reduce((z, d) => z + (d.sau && (d.cung || d.ai === a.ten) ? d.sau * d.k * cl(t - d.t0, 0, Math.max(0, d.het - d.t0)) : 0), 0);
function tinhP(a, t, w, id, cs, giua) { const st = tinh(a, t, w), N = NEN[id], D = cs.doi || giua ? null : DG(id); st.y = N.gy; st.r = 1; if (!D || !a.sau || !a.dc) return st; const ne = neoCua(cs, id), z0 = ne ? 1 / ne.r : 1, xa = 1 / (D.min || .42);
  if (a.luiMin == null) { let m = 0, M = 0; const moc = [cs.t0, ...a.dc.filter(d => d.sau).flatMap(d => [d.t0, d.het])]; moc.forEach(q => { const v = luiXa(a, q); m = Math.min(m, v); M = Math.max(M, v); }); a.luiMin = m; a.luiK = M - m > xa - z0 ? Math.max(.1, xa - z0) / (M - m) : 1; }
  const o = q => { const z = z0 + (luiXa(a, q) - a.luiMin) * a.luiK, r = 1 / z; return { r, x: tamDuong(D, N, r) + (st.x - N.fx + (ne ? ne.lan + (a.x - N.fx) * .28 : 0)) * r }; }; let v = o(t), di = a.dc.find(d => d.sau && t >= d.t0 && t < d.het && (d.cung || d.ai === a.ten));
  if (a.vt != null && !di && t < a.vt + .95 && !st.p.ghe) { const q = cl((t - a.vt) / .95), r = 1 / (1 / v.r + .34 * Math.pow(1 - q, 1.7)); v = { r, x: tamDuong(D, N, r) + (v.x - tamDuong(D, N, v.r)) * r / v.r }; if (!DI_XE.has(st.hanh)) st.huong = 'lai'; }
  if (di) { const p = o(t - .05), n = o(t + .05), dx = Math.abs((n.x - D.x) / n.r - (p.x - D.x) / p.r), dz = Math.abs(1 / n.r - 1 / p.r) * 1700; if (dx > dz * 1.15 && D.cong) st.f = n.x > p.x ? 1 : -1; else if (!st.p.ghe && !st.p.nam) { st.huong = di.sau > 0 ? 'xa' : 'lai'; st.nhip = 1; } }
  if (st.huong) { st.p.di = di ? di.h : 'dibo'; st.p.lean = 0; } st.x = v.x; st.r = v.r; st.y = D.y + (N.gy - D.y) * v.r; if (ne && ne.that && st.p.ghe) st.y = ne.that + 46 * N.s * st.r + (st.x - ne.gx) * ne.doc;
  const c = D.cho && typeof D.cho === 'object' && D.cho[st.hanh]; if (c) { st.r = c[2]; st.f = c[3]; st.huong = null; st.rieng = c; const s = N.s * (DANG[a.dang].be || 1) * st.r; if (st.p.nam) { st.x = c[0] - 172 * s; st.y = c[1] + 104 * s; st.p.dy = 0; st.xoay = c[4]; } else { st.x = c[0]; st.y = c[1]; } } return st; }
/* tay chân khi nhìn thẳng mặt (th = 1) hoặc nhìn từ sau lưng (th = -1) */
function thang(p, hip, sh, th, t) { const tay = {}, chan = {}, xe = p.xedap || p.xemay, v = p.di === 'chay' ? 13 : 8, nhac = p.di === 'chay' ? 46 : 24; for (const n of [-1, 1]) { const q = T * v + (n > 0 ? 0 : Math.PI), l = Math.max(0, Math.sin(q)), c = Math.cos(q);
    if (p.xedap) { const y = -66 + Math.sin((p.dap || 0) + (n > 0 ? 0 : Math.PI)) * 19; chan[n] = [[n * (36 + (y + 85) * -.35), (hip[1] + y) / 2 - 12], [n * 22, y]]; tay[n] = [[n * 60, sh[1] + 52], [n * 50, -212]]; } else if (p.xemay) { chan[n] = [[n * 48, -150], [n * 38, -74]]; tay[n] = [[n * 66, sh[1] + 40], [n * 60, -250]]; }
    else { const g_ = Math.sin(q + Math.PI); chan[n] = [[n * (14 + l * 7), hip[1] + 74 - l * nhac * .8], [n * 15, -8 - l * nhac + c * 5]]; tay[n] = [[n * (44 + 5 * Math.abs(g_)), sh[1] + 62], [n * (46 - 14 * Math.max(0, g_)), sh[1] + 120 - Math.max(0, g_) * 34]]; } }
  if (!xe) { if (p.do === 'dien_thoai') tay[1] = [[68, sh[1] + 34], [58, sh[1] - 62]]; else if (p.do === 'o') tay[1] = [[52, sh[1] + 46], [30, sh[1] + 6]]; else if (p.do) tay[1] = [[52, sh[1] + 58], [16, sh[1] + 52]]; if (p.keo) tay[1] = [[46, sh[1] + 62], [62, sh[1] + 112]]; } return { tay, chan }; }
function valiThang(h, th) { const x = h[0] + 12, y0 = th > 0 ? -22 : 10; thP([[x - 16, y0 - 118], [x - 16, h[1] + 2], [x + 16, h[1] + 2], [x + 16, y0 - 118]], 6); g.beginPath(); g.roundRect(x - 40, y0 - 126, 80, 116, 11); vP(6, '#b8432f'); if (!HALO) for (const q of [-16, 16]) thP([[x + q, y0 - 112], [x + q, y0 - 24]], 4, null, 'rgba(70,20,16,.5)'); for (const q of [-26, 26]) { g.beginPath(); g.arc(x + q, y0 - 5, 7, 0, 7); vP(0, INK); } }
/* xe nhìn thẳng: lop 0 = phần khuất sau người, 1 = phần ở trước */
function xeThang(p, th, lop) { const o = (x, y, a, b, c, w = 5) => { g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); vP(w, c); }, hop = (x, y, w, h, c, r = 8) => { g.beginPath(); g.roundRect(x, y, w, h, r); vP(5, c); };
  if (p.xedap) { const banh = () => { o(0, -58, 8, 57, '#3a3532', 5); if (!HALO) thP([[0, -108], [0, -8]], 2.5, null, 'rgba(230,225,210,.55)'); };
    if (th > 0) { if (!lop) { hop(-22, -200, 44, 14, '#5a3a2a', 7); return; } banh(); for (const n of [-1, 1]) thP([[n * 12, -60], [n * 11, -150]], 6, null, INK); o(0, -92, 13, 20, '#3f7f86', 4.5); thP([[0, -140], [0, -212]], 11); if (!HALO) thP([[0, -140], [0, -210]], 5, null, '#3f7f86'); thP([[-56, -212], [-30, -216], [30, -216], [56, -212]], 9); hop(-36, -200, 72, 50, '#c99f6c', 6); if (!HALO) { for (const x of [-18, 0, 18]) thP([[x, -196], [x, -154]], 3, null, 'rgba(90,60,30,.55)'); thP([[-32, -176], [32, -176]], 3, null, 'rgba(90,60,30,.55)'); } o(0, -138, 10, 10, '#ffeeb0', 4.5); }
    else { if (!lop) { thP([[-56, -212], [-30, -216], [30, -216], [56, -212]], 9); thP([[0, -214], [0, -120]], 9); return; } banh(); for (const n of [-1, 1]) thP([[n * 11, -58], [n * 9, -186]], 5.5); hop(-26, -132, 52, 11, '#59646b', 4); o(0, -110, 9, 8, '#e0402c', 4); hop(-25, -198, 50, 17, '#5a3a2a', 8); } return; }
  const c = '#3f6fb0'; if (th > 0) { if (!lop) { hop(-30, -198, 60, 22, '#26221f', 9); return; } o(0, -50, 14, 50, '#2b2b33', 5); g.beginPath(); g.moveTo(-22, -92); g.quadraticCurveTo(0, -122, 22, -92); g.lineTo(18, -70); g.lineTo(-18, -70); g.closePath(); vP(5, c); g.beginPath(); g.moveTo(-34, -232); g.lineTo(34, -232); g.quadraticCurveTo(60, -170, 46, -104); g.lineTo(20, -118); g.lineTo(-20, -118); g.lineTo(-46, -104); g.quadraticCurveTo(-60, -170, -34, -232); g.closePath(); vP(6, c); thP([[-68, -252], [-30, -248], [30, -248], [68, -252]], 10); o(0, -238, 23, 19, '#ffeeb0', 6); for (const n of [-1, 1]) { thP([[n * 46, -254], [n * 62, -296]], 5); o(n * 66, -304, 16, 11, '#cfd8dc', 4.5); o(n * 34, -196, 8, 6, '#f0a030', 3.5); } }
  else { if (!lop) { thP([[-68, -252], [68, -252]], 10); for (const n of [-1, 1]) { thP([[n * 46, -254], [n * 62, -296]], 5); o(n * 66, -304, 16, 11, '#59646b', 4.5); } return; } o(0, -50, 15, 50, '#2b2b33', 5); hop(-24, -128, 48, 34, '#f4f1e6', 4); hop(-40, -190, 80, 56, c, 16); hop(-24, -172, 48, 17, '#e0402c', 6); hop(-33, -204, 66, 18, '#26221f', 9); } }
/* chỗ ngồi ngoài đường */
const kieuNgoi = (cs, id, giua) => { if (giua || cs.doi || cs.ban) return null; const an = cs.A.some(a => a.ev.some(e => e.hanh === 'an')), D = DG(id); if (D && cs.neo && D.ngoi[2] === 'that') return 'that'; if (D && cs.neo) return cs.A.some(a => a.ev.some(e => e.hanh === 'viet')) ? 'hoc' : an ? 'ban' : D.ngoi[2]; if (an) return 'ban'; if (cs.A.some(a => a.ev.some(e => e.hanh === 'viet'))) return 'hoc'; return ['quan_an', 'tra_da'].includes(id) ? 'ban' : id === 'bo_song' ? 'ghe' : null; };
function gheDai(st, s) { g.save(); g.translate(st.x, st.y); g.scale(s, s); for (const x of [-92, 84]) { thP([[x, -40], [x, 0]], 12); thP([[x - 4, -108], [x, -34]], 8); } for (const y of [-112, -86]) { g.beginPath(); g.roundRect(-116, y, 226, 17, 5); vP(5, '#b07a48'); } g.beginPath(); g.roundRect(-120, -42, 236, 16, 5); vP(5, '#c98f55'); g.restore(); }
function banNho(DS, s0, hoc) { DS = DS.filter(z => !z.st.rieng); const n = DS.filter(z => z.st.p.ghe && !z.st.p.cho && !z.st.p.maytinh).sort((a, b) => a.st.x - b.st.x); if (!n.length) return; if (n.length > 2) return banAn(DS, n[0].st.y, s0 * n[0].st.r); const a = n[0], s = s0 * a.st.r, hai = n.length === 2, x = hai ? (a.st.x + n[1].st.x) / 2 : a.st.x + a.st.f * 142 * s, w = hai ? Math.max(64, Math.min(150, Math.abs(n[1].st.x - a.st.x) / s / 2 - 62)) : 74;
  g.save(); g.translate(x, a.st.y + 6); g.scale(s, s); for (const q of [-1, 1]) { thP([[q * (w - 14), -88], [q * (w - 26), 0]], 10); if (!HALO) thP([[q * (w - 14), -88], [q * (w - 26), -2]], 4, null, '#aab4b8'); } thP([[-w + 22, -34], [w - 22, -34]], 6); g.beginPath(); g.roundRect(-w, -102, w * 2, 17, 6); vP(6, hoc ? '#c98f55' : '#e9e2d0'); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(-w + 6, -98, w * 2 - 12, 4);
  if (hoc) { g.beginPath(); g.moveTo(-w + 20, -104); g.lineTo(w - 44, -104); g.lineTo(w - 52, -112); g.lineTo(-w + 30, -112); g.closePath(); vP(4, '#fffdf6'); for (const [i, c] of [[0, RED], [1, BLUE]]) { g.beginPath(); g.roundRect(w - 46 - i * 3, -114 - i * 12, 40, 12, 2); vP(4, c); } g.restore(); return; }
  const bat = (X, c) => { g.beginPath(); g.moveTo(X - 25, -128); g.lineTo(X + 25, -128); g.quadraticCurveTo(X + 20, -104, X + 10, -103); g.lineTo(X - 10, -103); g.quadraticCurveTo(X - 20, -104, X - 25, -128); g.closePath(); vP(4.5, c); g.beginPath(); g.ellipse(X, -128, 25, 7, 0, 0, 7); vP(4, '#f0d9a0'); }; if (hai) bat(n[1].st.hanh === 'an' ? -w * .1 : w * .42, '#fffdf6'); g.beginPath(); g.roundRect(hai ? -w * .55 : 26, -142, 20, 39, 4); vP(4.5, '#8fc0a8'); g.beginPath(); g.ellipse(hai ? 0 : -14, -106, 30, 7, 0, 0, 7); vP(4, '#fffdf6'); if (!HALO) { g.beginPath(); g.ellipse(hai ? 0 : -14, -112, 19, 8, 0, Math.PI, 0); vP(3.5, '#d98a3a'); } g.restore(); }

/* ---------- máy quay ---------- */
const DEM_SAN = ['ky_tuc_xa', 'phong_ngu', 'bo_song', 'pho_dai', 'quan_an', 'nha_kho', 'may_bay', 'xuong_dai_loan', 'xuong_nhat', 'cho_dem', 'san_thuong', 'phong_khach', 'benh_vien', 'cau_vuot', 'tiem_giat', 'kho_dong_hang', 'hanh_lang_ktx', 'lop_tieng_viet', 'tau_dem', 'thap_phan', 'han_pho_dem', 'han_phong_tro', 'han_san_thuong', 'han_cua_hang', 'han_leu_an_dem', 'han_kho_hang', 'han_pho_tuyet', 'han_tiem_giat'];
const demSan = (cs, id) => DEM_SAN.includes(id) || cs.gio === 'dem' && NEN[id].hinhDem && (KHO[KP(id, 'dem')] || {}).that; // hình vốn đã là ban đêm
function quayP(S, cs, A, id, t, F, giua) { const N = NEN[id], a = A.find(z => z.ten === S.dich) || A[0], be = DANG[a.dang].be || 1, st = tinhP(a, t, 0, id, cs, giua), S2 = N.s * be * st.r, d = dauO(st.p, st.f), hx = (st.p.dx && A.length > 1 ? A.reduce((q, b) => q + tinhP(b, t, 0, id, cs, giua).x, 0) / A.length : st.x + d[0] * S2 * .6), hy = st.y + d[1] * S2, uRaw = Math.max(0, t - S.t0), u = cl(uRaw / Math.max(1.4, S.t1 - S.t0)), eu = ez(u), settle = 1 - Math.pow(1 - cl(uRaw / 0.22), 3), day = Math.max(F / WH, (giua ? QW * .52 : QW) / WW); let z, cx, cy;
  const V = NG ? { toan: [.9, .05], trung: [1.32, .08], can: [1.95, .15] } : { toan: [1.43, .07], trung: [1.86, .1], can: [2.62, .2] }, co = V[S.co] ? S.co : S.co === 'chot' ? 'can' : 'toan', [z0, dz] = V[co]; z = Math.max(day, z0 + dz * eu) * (1 + (1 - settle) * 0.022); const nr = co === 'toan' ? neoR(cs, id, giua) : st.r; if (nr < 1) z = Math.max(z, Math.min(z * Math.pow(nr, co === 'toan' ? -.7 : -.9), NG ? 3 : 4)); if (S.co === 'chot') { const q = Math.max(0, T - S.t0); z *= 1 + .16 * (1 - Math.exp(-q * 14)); }
  if (co === 'toan') { { const co_ = A.map(b => tinhP(b, t, 0, id, cs, giua)).filter((q, i) => !q.an && !(A[i].ra != null && t > A[i].ra + .9)), hien = co_.length ? co_ : [st]; cx = hien.reduce((q, b) => q + b.x, 0) / hien.length + (S.lat ? 1 : -1) * (18 - 36 * eu); } { const xs = A.map(b => tinhP(b, t, 0, id, cs, giua)).filter((q, i) => !q.an && !(A[i].ra != null && t > A[i].ra + .9)).map(q => q.x); if (!giua && !cs.ban && xs.length > 1 && Math.max(...xs) - Math.min(...xs) > QM / z * 1.35) cx = st.x; if (st.rieng && !st.p.nam) cx += NG ? 60 : 150; } cy = neoY(cs, id, giua) + 60 * nr - (NG ? .40 : .43) * F / z; } else if (co === 'trung') { cx = hx + (st.huong ? 0 : st.rieng ? (st.p.nam ? 0 : 130) : a.f * (A.length > 1 ? (NG ? 70 : -75) : 20) * st.r) + (S.lat ? 1 : -1) * (12 - 24 * eu); cy = hy + (NG ? .09 : .02) * F / z; } else { cx = hx + (st.huong ? 0 : a.f * 12); cy = hy + (NG ? .02 : -.01) * F / z; }
  if (S.co === 'chot') { const q = Math.max(0, T - S.t0), r = Math.exp(-q * 5); cx += Math.sin(q * 61) * 9 * r; cy += Math.sin(q * 47 + 1) * 7 * r; } const hw = (giua ? QW * .26 : QM) / z, hh = F / 2 / z; return { z, cx: cl(cx + Math.sin(t * .75) * 2.0, hw + 1, WW - hw - 1), cy: cl(cy + Math.cos(t * .9) * 1.4, hh, WH - hh), co }; }
let lopP = null, lopM = null; const lop2 = (w, h) => { if (!lopM || lopM.width !== w || lopM.height !== h) { lopM = document.createElement('canvas'); lopM.width = w; lopM.height = h; } const x = lopM.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, w, h); return x; };
/* ánh đèn đêm trong nhà: một ngọn đèn treo, chùm sáng, bụi bay, góc phòng tối dần */
const coDen = (cs, id) => cs.den || cs.ban || cs.gio === 'dem' && ['phong', 'bep'].includes(NEN[id].amb) && !demSan(cs, id);
function denTreo(X, Y, z, t) { const q = Math.sin(t * 1.1) * .018, k = z * 1.15; g.save(); g.translate(X, Y - 900 * k); g.rotate(q); g.translate(0, 900 * k); g.lineWidth = 6 * k; g.strokeStyle = INK; g.beginPath(); g.moveTo(0, -900 * k); g.lineTo(0, -56 * k); g.stroke(); g.beginPath(); g.moveTo(-26 * k, -58 * k); g.lineTo(26 * k, -58 * k); g.lineTo(74 * k, 0); g.lineTo(-74 * k, 0); g.closePath(); g.fillStyle = '#4f7f78'; g.fill(); g.lineJoin = 'round'; g.stroke(); g.beginPath(); g.ellipse(0, 2 * k, 70 * k, 13 * k, 0, 0, 7); g.fillStyle = '#ffe3a0'; g.fill(); g.lineWidth = 4 * k; g.stroke(); g.restore(); }
function anhDen(X, Y, day, z, t, F) { g.save(); const cx = X, cy = Y + (day - Y) * .62, R1 = 1080 * z; const q = g.createRadialGradient(cx, cy, 150 * z, cx, cy, R1); q.addColorStop(0, '#fffaf0'); q.addColorStop(.32, '#d9cfd6'); q.addColorStop(.62, '#8583ad'); q.addColorStop(1, '#46497c'); g.globalCompositeOperation = 'multiply'; g.fillStyle = q; g.fillRect(0, 0, QW, F);
  g.globalCompositeOperation = 'screen'; const n = .94 + .06 * Math.sin(t * 7.3) * Math.sin(t * 2.1), chum_ = g.createLinearGradient(0, Y, 0, day); chum_.addColorStop(0, `rgba(255,214,130,${.46 * n})`); chum_.addColorStop(.55, `rgba(255,205,120,${.17 * n})`); chum_.addColorStop(1, `rgba(255,205,120,${.05 * n})`); for (const [a, b] of [[66, 420], [54, 330]]) { g.fillStyle = chum_; g.beginPath(); g.moveTo(X - a * z, Y); g.lineTo(X + a * z, Y); g.lineTo(X + b * z, day); g.lineTo(X - b * z, day); g.fill(); } sangT(X, Y, 330 * z, '255,206,120', .62 * n); g.save(); g.translate(X, day + 14 * z); g.scale(1, .2); sangT(0, 0, 520 * z, '255,205,125', .5 * n); g.restore();
  for (let i = 0; i < 34; i++) { const v = (rn_(i) + t * (.012 + .016 * rn_(i + 9))) % 1, y = Y + (day - Y) * (1 - v), r = (70 + 320 * (y - Y) / (day - Y)) * z, x = X + (rn_(i + 31) * 2 - 1) * r + Math.sin(t * .8 + i) * 10 * z, a = (.35 + .35 * Math.sin(t * 1.7 + i * 2)) * Math.sin(v * Math.PI); if (a > 0) { g.fillStyle = `rgba(255,232,180,${a})`; g.beginPath(); g.arc(x, y, (1.6 + 2.6 * rn_(i + 60)) * z, 0, 7); g.fill(); } } g.restore(); }
const rn_ = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
/* món đồ rơi khỏi tay, chạm đất thì vỡ */
function veMon(mon) { if (mon === 'dt') { g.beginPath(); g.roundRect(-13, -26, 26, 52, 5); vP(5, '#2c2a2e'); } else if (mon === 'hop') R(-30, -16, 60, 32, '#d8604a', 5); else if (mon === 'bat') { P([[-34, -16], [34, -16], [20, 16], [-20, 16]], { close: 1, fill: RED, w: 5 }); } else { P([[-15, -20], [15, -20], [12, 20], [-12, 20]], { close: 1, fill: '#fffdf6', w: 5 }); g.beginPath(); g.arc(17, 0, 9, -1.4, 1.4); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); } }
function veRoi(k, t, tu, gy, s, f) { const u = t - k.t0; if (u < 0) return; const x0 = tu[0], v = t - k.t1; g.save(); if (v < 0) { const q = u / (k.t1 - k.t0); g.translate(x0 + q * 26 * f * s, tu[1] + (gy - 20 * s - tu[1]) * q * q); g.rotate(q * 2.3 * f); g.scale(s, s); veMon(k.mon); g.restore(); return; }
  g.translate(x0 + 26 * f * s, gy); g.scale(s, s); const e = Math.min(1, v / .5), mau = { coc: '#fffdf6', bat: RED, dt: '#59646b', hop: '#d8604a' }[k.mon]; if (['coc', 'bat', 'hop'].includes(k.mon)) { g.fillStyle = k.mon === 'coc' ? 'rgba(84,48,28,.72)' : 'rgba(190,120,50,.6)'; g.beginPath(); g.ellipse(6, 8, 66 * ez(v / .35), 11 * ez(v / .35), 0, 0, 7); g.fill(); }
  for (let i = 0; i < 11; i++) { const a = (rn_(i + 3) - .5) * 2, X = a * 118 * (1 - Math.pow(1 - e, 2.2)), Y = -Math.sin(e * Math.PI) * (44 + 70 * rn_(i + 17)), z = 7 + 9 * rn_(i + 40); g.save(); g.translate(X, Y + 4); g.rotate(rn_(i) * 6 + e * 5 * a); P([[-z, z * .6], [z * .2, -z], [z, z * .7]], { close: 1, fill: i % 4 === 3 && k.mon === 'coc' ? '#e8dcc4' : mau, w: 3.5, jit: .3 }); g.restore(); } if (v < .28) { g.strokeStyle = '#fff8e6'; g.lineWidth = 6; g.lineCap = 'round'; for (let i = 0; i < 7; i++) { const a = Math.PI + i * Math.PI / 6, r1 = 30 + v * 260, r2 = r1 + 34 * (1 - v / .28); g.beginPath(); g.moveTo(Math.cos(a) * r1, Math.sin(a) * r1 * .7); g.lineTo(Math.cos(a) * r2, Math.sin(a) * r2 * .7); g.stroke(); } } g.restore(); }
/* bàn ăn đặt trước những người đang ngồi */
function banAn(ds, gy, s) { const ng_ = ds.filter(z => z.st.p.ghe); if (!ng_.length) return; const x1 = Math.min(...ng_.map(z => z.st.x)) - 118 * s, x2 = Math.max(...ng_.map(z => z.st.x)) + 118 * s, w = (x2 - x1) / s; g.save(); g.translate(x1, gy + 10); g.scale(s, s); for (const x of [26, w - 40]) R(x, -96, 17, 100, '#6f452b', 6); R(8, -98, w - 16, 26, '#7d4e30', 6); R(-6, -120, w + 12, 24, '#b9764a', 6); g.fillStyle = 'rgba(255,226,170,.35)'; g.fillRect(0, -117, w, 6); const m = w / 2; g.beginPath(); g.ellipse(m, -124, 46, 14, 0, 0, 7); vP(5, '#fffdf6'); g.beginPath(); g.ellipse(m, -131, 32, 13, 0, Math.PI, 0); vP(4, '#d8604a'); for (const [x, c] of [[m - 92, '#7cae5c'], [m + 92, '#f2c14e']]) { g.beginPath(); g.ellipse(x, -123, 32, 10, 0, 0, 7); vP(4.5, '#fffdf6'); g.beginPath(); g.ellipse(x, -128, 20, 8, 0, Math.PI, 0); vP(3, c); } for (let i = 0; i < 3; i++) { const q = (T * .35 + i / 3) % 1; g.globalAlpha = .4 * Math.sin(q * Math.PI); g.strokeStyle = '#fff'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(m - 18 + i * 18, -146 - q * 60); g.quadraticCurveTo(m - 8 + i * 18, -160 - q * 60, m - 18 + i * 18, -176 - q * 60); g.stroke(); } g.globalAlpha = 1; g.restore(); }
const moNguoi = (a, t) => { if (!a.mo) return 0; let v = 0; a.mo.forEach((m, i) => { const tr = i ? a.mo[i - 1].v : 0; if (t >= m.t) v = mix(tr, m.v, ez((t - m.t) / (m.t < .5 ? .01 : 1.1))); }); return v; };
function canhP(tl, S, cs, id, A, t, F, bien, ox, vt, giua) { const N = NEN[id], K = KHO[KP(id, cs.gio)], cam = quayP(S, cs, A, id, t, F, giua), X = x => (x - cam.cx) * cam.z + ox, Y = y => (y - cam.cy) * cam.z + F / 2;
  if (K) { const k = cam.co === 'can' ? K.b : cam.co === 'trung' ? K.n : K.c, q = k.width / WW, hw = QM / cam.z, hh = F / 2 / cam.z, x0 = cam.cx - (ox / cam.z), a = Math.max(0, x0), b = Math.min(WW, x0 + QW / cam.z); g.imageSmoothingQuality = 'high'; g.drawImage(k, a * q, (cam.cy - hh) * q, (b - a) * q, 2 * hh * q, (a - x0) * cam.z, 0, (b - a) * cam.z, F); void hw; } else FR(0, 0, QW, F, '#cbb');
  const dn = coDen(cs, id) && !giua, bd = dn && cs.gio === 'dem'; if (bd) { g.globalCompositeOperation = 'multiply'; FR(0, 0, QW, F, '#8a90c8'); g.globalCompositeOperation = 'source-over'; } const roi = (tl.roi || []).filter(k => k.ci === S.ci && t >= k.t0), rung = roi.find(k => t >= k.t1 && t < k.t1 + .4); if (rung) { const q = 1 - (t - rung.t1) / .4; cam.cy += Math.sin(t * 70) * 7 * q; }
  const dem = !dn && cs.gio === 'dem' && !demSan(cs, id) && !(N.tam && (N.tam[1] || {}).troi === 'dem' && !(K && K.that)), toi = cs.gio === 'dem' || DEM_SAN.includes(id) || N.tam && (N.tam[1] || {}).troi === 'dem' && !(K && K.that);
  if (dem) { g.globalCompositeOperation = 'multiply'; FR(0, 0, QW, F, ['phong', 'bep', 'xuong', 'san_bay'].includes(N.amb) ? grad(0, 0, 0, F, '#8e8cc0', '#b3a6bf') : grad(0, 0, 0, F, '#3a4a92', '#7f82b8')); g.globalCompositeOperation = 'source-over'; } else if (cs.gio === 'chieu' && id !== 'lang_que') { g.globalCompositeOperation = 'multiply'; FR(0, 0, QW, F, grad(0, 0, 0, F, '#ffcf94', '#f4bfa4')); g.globalCompositeOperation = 'source-over'; } if (cs.mua) { g.globalCompositeOperation = 'multiply'; FR(0, 0, QW, F, '#a3afc6'); g.globalCompositeOperation = 'source-over'; }
  if (id === 'may_bay') { g.save(); g.translate(ox, F / 2); g.scale(cam.z, cam.z); g.translate(-cam.cx, -cam.cy + 120); MAYBAY(t, cs.t0); g.restore(); return; }
  if (!lopP || lopP.width !== QW || lopP.height !== F) { lopP = document.createElement('canvas'); lopP.width = QW; lopP.height = F; } const og = g, LG = lopP.getContext('2d'), nn = tl.noi.find(q => t >= q.t && t < q.t + q.d), KN = kieuNgoi(cs, id, giua);
  const dx_ = cs.xDen = cs.xDen || (() => { const n = A.filter(a => !a.mo && !DANG[a.dang].cho && !a.ev.some(e => e.hanh === 'vao')), B = n.length ? n : A; return B.reduce((q, b) => q + b.x, 0) / B.length; })(), dy_ = NG ? 330 : 430; if (dn) denTreo(X(dx_), Y(dy_), cam.z, t);
  const DS = A.map((a, q) => { const no = nn && nn.ai === a.ten ? cl(bien(t)) : 0, st = tinhP(a, t, no, id, cs, giua); if (st.p.dx && A.length > 1) st.x += (A.reduce((z, b) => z + b.x, 0) / A.length - a.x) * .4 * st.p.dx * st.r; if (DI[st.hanh]) st.p.gio = 1; if (st.p.ghe && KN) st.p.gheN = KN; return { a, q, no, st, s: N.s * (DANG[a.dang].be || 1) * st.r }; }).filter(z => !z.st.an).sort((a, b) => a.st.y - b.st.y);
  chongDeKC(DS, z => z.s, 140, WW - 140);
  DS.forEach(({ st, s, a }) => { if (st.rieng && st.p.nam) { vt[a.ten] = [X(st.rieng[0]), Y(st.rieng[1] - 98 * s), st.f, cam.z * st.r]; return; } const k = cl(1 + st.p.dy / 130), w = (st.p.nam ? 260 : (st.p.xedap || st.p.xe) && !st.huong ? 200 : st.p.ghe ? 120 : 92) * s * k * cam.z, x = X(st.x), y = Y(st.y + 4); g.save(); g.translate(x, y); g.scale(1, .17); const q = g.createRadialGradient(0, 0, w * .1, 0, 0, w); q.addColorStop(0, 'rgba(30,14,24,.55)'); q.addColorStop(.6, 'rgba(30,14,24,.28)'); q.addColorStop(1, 'rgba(30,14,24,0)'); g.fillStyle = q; g.fillRect(-w, -w, w * 2, w * 2); g.restore(); const d = dauO(st.p, st.f); vt[a.ten] = [X(st.x + d[0] * s), Y(st.y + (d[1] - 98) * s), st.f, cam.z * st.r]; });
  g = LG; for (const h of toi && !NG || toi ? [1, 0] : [0]) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, QW, F); HALO = h; HC = '#ffe9c4'; DS.forEach(({ a, q, no, st, s }) => { const mq = moNguoi(a, t); if (h && mq > .3) return; const LG2 = mq > .01 && !h ? lop2(QW, F) : null; if (LG2) g = LG2; g.setTransform(cam.z, 0, 0, cam.z, ox - cam.cx * cam.z, F / 2 - cam.cy * cam.z); const rg = st.rieng, nm = rg && st.p.nam; if (rg) { if (nm) st.p.giuongSan = 1; else if (rg[5]) st.p.oTu = [(rg[5][0] - st.x) / s, (rg[5][1] - st.y) / s, (rg[5][2] - st.x) / s, (rg[5][3] - st.y) / s]; } if (KN === 'ghe' && st.p.ghe && !st.p.cho && !rg) gheDai(st, s); g.save(); if (nm) { g.translate(rg[0], rg[1]); g.rotate(st.xoay); g.scale(s, s); g.translate(-172, 104); g.beginPath(); g.rect(172 - 67, -300, 300, 400); g.clip(); } else { g.translate(st.x, st.y + st.p.dy * s); g.scale(s, s); } sd = q * 500; if (!st.p.cho && !st.huong) doSau(st.p, st.f); nguoiP({ dang: a.dang, f: st.f, p: st.p, cam: st.cam, noi: no, huong: st.p.cho ? null : st.huong, ph: q * .7 + .2, balo: a.dang === 'nam' && ['san_bay', 'pho_dai', 'lop_hoc', 'cong_dai_hoc', 'san_truong', 'ga_dai_bac', 'san_ga', 'tau_dien', 'han_san_bay', 'han_cong_dai_hoc', 'han_san_truong', 'han_san_ga', 'han_tau_dien'].includes(id) && !st.p.keo && !st.p.nam }); g.restore(); if (!st.p.cho && !st.huong) doSan(st.p, st.x, st.y, s, st.f);
      if (LG2) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop'; FR(0, 0, QW, F, `rgba(120,125,205,${.42 * mq})`); g.globalCompositeOperation = 'source-over'; g = LG; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1 - .6 * mq; g.drawImage(lopM, 0, 0); g.globalAlpha = 1; } });
    if (!h) { g.setTransform(cam.z, 0, 0, cam.z, ox - cam.cx * cam.z, F / 2 - cam.cy * cam.z); sd = 7000; DS.forEach(z => { if (z.st.hanh !== 'ngu') return; const d = z.st.rieng || [z.st.x - 172 * z.st.f * z.s, z.st.y - 178 * z.s]; for (let i = 0; i < 3; i++) { const q = (t * .32 + i / 3) % 1; g.globalAlpha = Math.sin(q * Math.PI); TX('z', d[0] + (80 + q * 90) * z.s, d[1] - (70 + q * 150) * z.s, (40 + q * 40) * z.s, { w: 800, col: '#fffdf6', vien: 10 * z.s }); g.globalAlpha = 1; } }); if (cs.ban) banAn(DS, N.gy, N.s); else if (KN === 'ban' || KN === 'hoc') banNho(DS, N.s, KN === 'hoc'); roi.forEach(k => { const z = DS.find(q => q.a.ten === k.ai); if (z) { const s = z.s; veRoi(k, t, [z.st.x + 50 * s * z.st.f, z.st.y - 250 * s], z.st.y, s, z.st.f); } }); }
    g.setTransform(1, 0, 0, 1, 0, 0); if (h) { HALO = 0; og.save(); og.globalAlpha = .3; og.drawImage(lopP, 0, 0); og.restore(); continue; }
    g.globalCompositeOperation = 'source-atop'; FR(0, 0, QW, F, dem ? (['phong', 'bep', 'xuong', 'san_bay'].includes(N.amb) ? 'rgba(60,50,120,.16)' : 'rgba(38,50,125,.30)') : N.tint || (toi ? 'rgba(50,45,110,.20)' : 'rgba(255,196,120,.08)')); g.globalCompositeOperation = 'source-over'; } HALO = 0; HC = HC0; g = og; g.drawImage(lopP, 0, 0); if (dn) anhDen(X(dx_), Y(dy_) + 4, Y(N.gy), cam.z, t, F);
  { const tu_ = cs.tuyet && ['pho', 'que', 'dem'].includes(N.amb) || id === 'han_pho_tuyet', hoa = id === 'han_san_truong'; if (tu_ || hoa) for (let i = 0; i < (tu_ ? 120 : 34); i++) { const v = (tu_ ? 90 : 60) + rn_(i) * 110, z = (tu_ ? 3 : 6) + rn_(i + 50) * (tu_ ? 7 : 6), y = (rn_(i + 9) * F + t * v) % (F + 40) - 20, x = (rn_(i + 23) * QW + Math.sin(t * .7 + i) * 46 + t * (tu_ ? 14 : 34)) % (QW + 40) - 20; g.fillStyle = tu_ ? `rgba(255,255,255,${.5 + .45 * rn_(i + 3)})` : i % 3 ? 'rgba(255,190,212,.95)' : 'rgba(255,222,232,.95)'; g.beginPath(); g.ellipse(x, y, z, tu_ ? z : z * .55, tu_ ? 0 : t * 1.4 + i, 0, 7); g.fill(); } }
  if (cs.mua) { g.strokeStyle = 'rgba(222,236,250,.6)'; g.lineWidth = 3.4; g.beginPath(); for (let i = 0; i < (NG ? 170 : 130); i++) { const y = (i * 197 + t * (1700 + i % 5 * 260)) % (F + 140) - 70, x = (i * 331) % (QW + 240) - y * .1; g.moveTo(x, y); g.lineTo(x - 7, y + 58); } g.stroke(); }
  if (cam.co === 'toan' && !giua && N.amb === 'que' && !['bien_dai', 'den_dai', 'cong_dai_hoc', 'san_truong', 'truong_cap3', 'cong_vien', 'han_nha_kinh', 'doi_che', 'nong_trai', 'ruong_lua'].includes(id)) tienCanhP(cam, t, F); }
let coP = null; function tienCanhP(cam, t, F) { if (!coP) { coP = document.createElement('canvas'); coP.width = 2600; coP.height = 340; const x = coP.getContext('2d'); x.filter = 'blur(6px)'; for (let i = 0; i < 90; i++) { const X = (i * 397) % 2600, h = 90 + (i * 71) % 190, q = ((i * 53) % 170) - 85; x.fillStyle = ['#2f4a1c', '#3d5c22', '#54702a'][i % 3]; x.beginPath(); x.moveTo(X - 15, 360); x.quadraticCurveTo(X + q * .2, 340 - h * .6, X + q, 340 - h); x.quadraticCurveTo(X + q * .4 + 16, 340 - h * .5, X + 16, 360); x.fill(); } } const k = NG ? .62 : .85, w = 2600 * k; let x = -((cam.cx * cam.z * 1.5) % w); for (; x < QW; x += w) g.drawImage(coP, x, F - 340 * k * .8, w, 340 * k); }
function chuThoai(tl, t, F) { const b = tl.bong.find(q => t >= q.t0 && t < q.t1), dau = !b && t < 3 && tl.shots[0].co === 'toan' && !tl.bong.some(q => q.t0 < 3) ? boThe(tl.kb.ten) : ''; if (!b && !dau) return; const bClean = b ? boThe(b.s).replace(/^["“]|["”]$/g, '') : ''; if (b && !bClean) return; const s = b ? '“' + bClean + '”' : dau, n = b && tl.noi.find(q => q.t >= b.t0 && q.ai === b.ai), u = b ? cl((t - b.t0 - .05) / Math.max(.4, (n ? n.d : 2) * .92)) : cl((t - .15) / .9), of = FT; FT = FTY; const L = [...s].length; let z = (L <= 26 ? 118 : L <= 48 ? 98 : L <= 84 ? 80 : 66) * (NG ? .72 : 1); const mw = NG ? 1250 : 880; let l; for (; z > 40; z -= 6) { l = goi(s, z, mw); g.font = `700 ${z}px ${FT}`; if (l.length <= (L > 84 ? 4 : 3) && l.every(q => g.measureText(q).width <= mw)) break; }
  const tong = l.reduce((q, x) => q + x.length, 0); let qua = u * tong, y = (NG ? 96 : 268) + z * .5; const ra = b ? 1 - ez((t - b.t1 + .16) / .16) : 1 - ez((t - 2.7) / .3); g.save(); g.globalAlpha = ra; l.forEach((x, i) => { const k = cl(qua / x.length); qua -= x.length; if (k > 0) { g.font = `400 ${z}px ${FT}`; g.textAlign = 'left'; g.textBaseline = 'middle'; const w = g.measureText(x).width, X = QM - w / 2, do_ = l.length > 1 ? i === l.length - 1 : !b; g.save(); g.beginPath(); g.rect(X - z * .3, y - z, (w + z * .6) * k, z * 2); g.clip(); g.lineJoin = 'round'; g.lineWidth = z * .22; g.strokeStyle = '#fff8e6'; g.strokeText(x, X, y); g.fillStyle = g.strokeStyle = do_ ? '#c23a26' : INK; g.lineWidth = z * .026; g.fillText(x, X, y); g.strokeText(x, X, y); g.restore(); } y += z * 1.16; }); g.restore(); FT = of; }
function drawP(ctx, tl, t, env, ngang) { datKhung(ngang); const F = QF, oy = NG ? 96 : 330; g = ctx; T = t; boil = Math.floor(t * 7); sd = 0; HALO = 0; FT = FTQ; VN = nguoiP; const bien = env || (x => { const n = tl.noi.find(q => x >= q.t && x < q.t + q.d); return n ? Math.abs(Math.sin(x * 13) + .4 * Math.sin(x * 23)) * .6 : 0; });
  try { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; let i = tl.shots.length - 1; while (i > 0 && tl.shots[i].t0 > t) i--; const S = tl.shots[i], cs = tl.canh[S.ci], vt = {}, mo = k => { const K = KHO[KP(cs.nen, cs.gio)]; if (K) { const z = (1.12 + .02 * (t - S.t0)) * Math.max(QW / WW, F / WH), w = QW / z, h = F / z, r = K.b.width / WW; g.drawImage(K.b, cl(NEN[cs.nen].fx - w / 2, 0, WW - w) * r, (WH - h) / 2 * r, w * r, h * r, 0, 0, QW, F); } FR(0, 0, QW, F, `rgba(28,16,30,${k})`); };
    if (S.co === 'chu') { mo(.72); const k = ez((t - S.t0) / .4), l = voiFont(FTT, () => goi(S.chu, 88, QW - 200, 800)); g.globalAlpha = k; l.forEach((s, q) => TT(s, QM, F / 2 + (q - (l.length - 1) / 2) * 112, 88, { col: '#f7efdc' })); if (S.phan) TX('PHẦN ' + S.phan, QM, F / 2 - (l.length - 1) * 56 - 140, 44, { w: 800, col: YEL }); g.globalAlpha = 1; }
    else if (S.co === 'ket') { FR(0, 0, QW, F, YEL); g.save(); g.translate(0, NG ? 92 : 400); ketQ(S, t, tl); g.restore(); }
    else if (S.co === 'khung') { mo(.34); const c = camKhung(S.khung, t); g.save(); g.translate(QM, oy + QH / 2); g.scale(c[0], c[0]); g.translate(-c[1], -c[2]); veKhung(S.khung, t); g.restore(); }
    else if (S.co === 'vat') { mo(.22); sangT(QM, F * .5, 760, '255,232,170', .62); const u = cl((t - S.t0) / Math.max(.6, S.t1 - S.t0)), k = back((t - S.t0) / .26) * (NG ? .98 : 1.22) * (1 + .08 * u); g.save(); g.translate(QM + 14, F * .5 + 330 * (NG ? .8 : 1)); g.scale(1, .14); sangT(0, 0, 420, '20,10,20', .5); g.restore(); g.save(); g.translate(QM, F * .5 + Math.sin(t * 1.5) * 5); g.scale(k, k); g.rotate(-.02 + u * .03); FT = FTT; (VE_VAT[S.vat] || VE_VAT.tien)(); g.restore(); FT = FTQ; }
    else { const tt = S.co === 'chot' ? S.t0 : t; if (cs.doi && cs.A.length > 1) { if (S.co === 'toan') { const hai = NG ? [[cs.nen, cs.A.slice(0, 1), [[0, 0], [1010, 0], [910, F], [0, F]], 480], [cs.doi, cs.A.slice(1), [[1010, 0], [QW, 0], [QW, F], [910, F]], 1440]] : [[cs.nen, cs.A.slice(0, 1), [[0, 0], [QW, 0], [QW, 900], [0, 1020]], 540], [cs.doi, cs.A.slice(1), [[0, 1020], [QW, 900], [QW, F], [0, F]], 540]];
          hai.forEach(([id, A, v, ox], q) => { g.save(); g.beginPath(); v.forEach((p, n) => n ? g.lineTo(...p) : g.moveTo(...p)); g.clip(); if (NG) canhP(tl, S, cs, id, A, tt, F, bien, ox, vt, 1); else { const v2 = {}; g.translate(0, q ? 420 : -420); canhP(tl, { ...S, co: 'trung', dich: A[0].ten }, cs, id, A, tt, F, bien, ox, v2); for (const k in v2) vt[k] = [v2[k][0], v2[k][1] + (q ? 420 : -420), v2[k][2], v2[k][3]]; } g.restore(); }); g.beginPath(); if (NG) { g.moveTo(1010, 0); g.lineTo(910, F); } else { g.moveTo(0, 1020); g.lineTo(QW, 900); } g.lineWidth = 16; g.strokeStyle = '#fff8e6'; g.stroke(); }
        else { const q = S.dich === cs.A[0].ten || !cs.A.some(a => a.ten === S.dich) ? 0 : 1; canhP(tl, S, cs, q ? cs.doi : cs.nen, q ? cs.A.slice(1) : cs.A.slice(0, 1), tt, F, bien, QM, vt); } } else canhP(tl, S, cs, cs.nen, cs.A, tt, F, bien, QM, vt);
      if (S.co === 'chot') { g.save(); chotQ(S, t, vt[S.dich]); g.restore(); }
      if (cs.nhan) cs.A.forEach(a => { const v = vt[a.ten], s = nhanCua(cs.nhan, a.ten); if (v && s) nhanDau(s, v[0], v[1] - 44, t - cs.t0); });
      g.save(); g.translate(0, oy); phuKienQ(tl, S, t, ai => { const v = vt[ai]; return v ? [v[0], v[1] - oy] : [QM, 420]; }); g.restore(); }
    if (S.co !== 'ket') { veGradeKC(QW, F, t); const q = g.createRadialGradient(QM, F * .47, F * (NG ? .6 : .36), QM, F * .5, F * (NG ? 1.05 : .68)); q.addColorStop(0, 'rgba(24,10,20,0)'); q.addColorStop(1, 'rgba(24,10,20,.42)'); g.fillStyle = q; g.fillRect(0, 0, QW, F); if (!NG) FR(0, F - 640, QW, 640, grad(0, F - 640, 0, F, 'rgba(24,10,20,0)', 'rgba(24,10,20,.45)')); }
    if (!['chu', 'ket', 'khung'].includes(S.co)) chuThoai(tl, t, F);
    const ph = tl.phu.find(p => t >= p.t0 && t < p.t1); if (ph && !(tl.bong.some(b => t >= b.t0 && t < b.t1) && S.co !== 'khung')) phuDe(ph, t, QM, NG ? 972 : S.co === 'ket' ? 1560 : 1470, NG ? 58 : 66, NG ? 1500 : 820, { mot: 1, trang: S.co !== 'ket' });
    if (S.co !== 'ket') { const o = { al: NG ? 'right' : 'center', col: 'rgba(255,248,230,.92)', vm: 'rgba(24,10,20,.6)' }, x = NG ? 1880 : 540; if (CH) TX(CH, x, NG ? 40 : 1590, NG ? 27 : 32, { ...o, w: 800, vien: 6 }); if (GC) TX(GC === GC0 && tl.kb.that ? 'Dựa trên chuyện thật, tên nhân vật đã thay đổi' : GC, x, NG ? 72 : 1628, 21, { ...o, w: 500, vien: 4 }); }
    if (!_IN_KC_TRANS) {
      const trC = tl.canh.slice(1).find(c => !c.cat && t >= c.t0 && t < c.t0 + 0.42);
      if (trC) {
        const u = cl((t - trC.t0) / 0.42);
        _KC_PREV = _ensureKCBuf(_KC_PREV, QW, F);
        _KC_CUR = _ensureKCBuf(_KC_CUR, QW, F);
        const savedG = g;
        _IN_KC_TRANS = 1;
        try {
          drawP(_KC_PREV.getContext('2d'), tl, Math.max(0, trC.t0 - 0.02), env, ngang);
          drawP(_KC_CUR.getContext('2d'), tl, t, env, ngang);
        } finally {
          _IN_KC_TRANS = 0;
          g = savedG;
        }
        g.setTransform(1, 0, 0, 1, 0, 0);
        veTransKC(QW, F, u, trC.i, _KC_PREV, _KC_CUR, trC.transType);
        veProgressKC(QW, F, t, tl.T);
        return;
      }
    }
    if (S.isNewScene && S.locLabel && S.co !== 'ket' && S.co !== 'chu') {
      veLocPillKC(S.locLabel, t - cs.t0, NG ? 42 : 42, NG ? 42 : 124, Math.min(QW - 120, 520));
    }
    if (t > tl.T - .4) { g.globalAlpha = ez((t - tl.T + .4) / .4); FR(0, 0, QW, F, '#1a1018'); g.globalAlpha = 1; }
    veProgressKC(QW, F, t, tl.T);
  } finally { VN = null; HALO = 0; HC = HC0; } }

/* ---------- hình có khớp lời không: bảng để soát ---------- */
const tenHanh = h => (HANH.find(x => x[1] === h) || [''])[0].split('|')[0];
function khop(tl) { return tl.canh.map((c, ci) => { const ds = []; tl.kb.canh[ci].y.forEach(y => { if (!y.loi || y.t0 == null) return; const m = y.t0 + Math.min(.6, y.t1 - y.t0), dien = c.A.map(a => { const e = a.ev.filter(z => z.t <= m).pop(), h = e && tenHanh(e.hanh); return h && h !== 'đứng' ? `${a.ten} ${h}` : e && e.hanh === 'noi' ? `${a.ten} đang nói` : ''; }).filter(Boolean), vat = [...new Set(tl.shots.filter(s => s.ci === ci && s.vat && s.t0 >= y.t0 - .1 && s.t0 < y.t1 + .3).map(s => (VAT.find(v => v[1] === s.vat) || [''])[0].split('|')[0] || 'hình riêng'))]; ds.push({ loi: (y.ai ? y.ai + ': ' : '') + y.loi, dien: [...dien, ...vat.map(v => 'cận ' + v), y.roi ? 'đồ rơi vỡ' : '', y.khung ? 'khung giải thích' : ''].filter(Boolean).join(', ') || 'đứng yên' }); }); return { noi: NEN[c.nen].ten + (c.doi ? ' + ' + NEN[c.doi].ten : ''), id: c.nen, that: (KHO[KP(c.nen, c.gio)] || {}).that, ds }; }); }

/* ================= BÀI ĐĂNG (khi AI chưa viết kèm) ================= */
function baiDang(kb, kenh, chuong) { // chuong: [{t, so, ten}] lấy từ video đã dựng, để ghi mốc chương cho YouTube
  const D = kb.dang || {}, ke = kb.canh.flatMap(c => c.y).filter(y => y.loi), tat = ke.map(y => y.loi).join(' '), x = tat.toLowerCase() + ' ' + kb.canh.map(c => NEN[c.nen].ten).join(' ').toLowerCase(), nha = /(^|\s)(mẹ|bố)(\s|,|\.|$)/.test(x);
  const cau = y => y.loai === 'noi' || y.doc ? `${y.ai || y.doc}: “${y.loi}”` : y.loi, mo = ke.slice(0, 3).map(cau), hay = ke.filter(y => y.loai === 'noi').map(cau), giua = hay[Math.floor(hay.length * .6)] || '', that = kb.that ? 'Dựa trên chuyện thật, tên nhân vật đã thay đổi.' : 'Nhân vật và câu chuyện được hư cấu từ những tình huống đời thường.';
  const hoi = /con ổn|vẫn ổn|đừng lo/.test(x) ? 'Bạn đã bao giờ nói “con ổn” với bố mẹ, trong khi không hề ổn chưa?' : /nợ|vay|chi phí|khoản/.test(x) ? 'Khi mới bắt đầu lập nghiệp, bạn đã xoay xở tiền bạc thế nào?' : /xin việc|rửa bát|làm thêm|xưởng/.test(x) ? 'Công việc làm thêm đầu tiên của bạn là gì?' : nha ? 'Câu nào của bố mẹ bạn nhớ mãi đến giờ?' : 'Bạn đã từng trải qua chuyện giống vậy chưa?';
  const coCho = Object.values(kb.vai || {}).some(v => DANG[v.dang] && DANG[v.dang].cho), yt_ = CHE === 'yt', the = yt_ ? (coCho ? ['#ocailangnay', '#chuyenlang', '#chuyendoi'] : ['#chuyendoi', '#chuyencuocsong']) : ['#chuyendoi', '#chuyenvietnam', '#gocnhinviet']; if (nha) the.push('#giadinh'); if (/làm thêm|xin việc|rửa bát/.test(x)) the.push('#kynangsong'); the.push('#nguoique'); const ten = kb.ten;
  const hoiYt = CHE === 'yt' ? (/xa nhà|đi làm xa/.test(x) ? 'Quê bạn có ai đi làm xa không, giờ họ thế nào?' : 'Quê bạn có chuyện nào giống vậy không?') : hoi;
  const fb = `${ten.toUpperCase()}\n\n${mo.join('\n\n')}\n\n…\n\n${giua && !mo.includes(giua) ? giua + '\n\n' : ''}Phần còn lại, mời bạn xem trong video.\n\n${hoiYt} Kể cho mình nghe dưới bình luận nhé.\n\n${that}\n${kenh || ''}\n\n${the.join(' ')}`.replace(/\n{3,}/g, '\n\n');
  const gio = x => { x = Math.floor(x); const h = Math.floor(x / 3600), m = Math.floor(x / 60) % 60, z = String(x % 60).padStart(2, '0'); return h ? `${h}:${String(m).padStart(2, '0')}:${z}` : `${m}:${z}`; };
  const ch = (chuong || []).filter(c => c && c.ten), moc = ch.length >= 2 ? `CHƯƠNG:\n${ch[0].t > 9 ? '0:00 Mở đầu\n' : ''}${ch.map((c, i) => `${gio(i === 0 && c.t <= 9 ? 0 : c.t)} Phần ${c.so}: ${c.ten}`).join('\n')}\n\n` : '';
  const tt = `${ten}. ${hoiYt} ${[...the].slice(0, 5).join(' ')}`, td = CHE === 'yt' ? ten : `${ten} | AI Video Studio`, yt = CHE === 'yt'
    ? `TIÊU ĐỀ: ${td}\n\n${mo.slice(0, 2).join(' ')}\n\n${hoiYt}\n\n${coCho ? 'Hai con chó đầu ngõ kể chuyện làng. ' : ''}Đăng ký kênh để nghe chuyện tiếp theo.\n\n${moc}${that}\n\n${the.join(' ')}`
    : `TIÊU ĐỀ: ${td}\n\n${mo.slice(0, 2).join(' ')}\n\n${hoi}\n\nMỗi tập là một câu chuyện trực quan sinh động. Đăng ký kênh để đón xem tập tiếp theo.\n\n${that}\n\n${the.join(' ')} #shorts`;
  return { fb: D.fb || fb, tt: D.tt || tt, yt: D.yt ? (moc && !/\b0:00\b/.test(D.yt) ? D.yt.replace(/\n*(#\S+(?:\s+#\S+)*)\s*$/, m => '\n\n' + moc.trim() + m) : D.yt) : yt, ghim: D.ghim || hoiYt, tuAI: !!(D.fb || D.tt || D.yt) }; }

const tuDien = () => ({ canh: Object.values(NEN).filter(n => !n.an && (CP || !n.moi)).map(n => n.ten), cam: CAM.map(c => c[0].split('|')[0]), hanh: HANH.map(c => c[0].split('|')[0]), vat: VAT.map(c => c[0].split('|')[0]) });
// nơi do anh tự thêm trên trang web: [{ id, ten, k, amb }]
function themNen(ds) { (ds || []).forEach(n => { if (!n || !/^[a-z0-9_]+$/.test(n.id || '') || !n.ten || NEN[n.id] && !NEN[n.id].tu) return; NEN[n.id] = { moi: 1, tu: 1, gan: 'pho_viet', ten: n.ten, k: [n.ten, ...String(n.k || '').split(/[,|]/)].map(x => x.trim().toLowerCase()).filter(Boolean).join('|'), fx: 1210, gy: 1250, s: 1.5, amb: ['que', 'pho', 'phong', 'xuong', 'bep', 'dem'].includes(n.amb) ? n.amb : 'phong', tam: [{ que: 'canh', pho: 'pho', dem: 'canh' }[n.amb] || 'phong', { troi: n.amb === 'dem' ? 'dem' : 'ngay', lop: ['nui', 'cay'] }] }; }); }
// Đăng ký 28 bối cảnh tranh vẽ tay HD mới từ tong_tai/nen/ (dùng chung cho Drama & Kể Chuyện 2D)
const ART_BG_LIST = [
  ['vp_open_space', 'Văn phòng mở (tranh vẽ tay)', 'văn phòng mở|open space|khu làm việc mở', 'phong'],
  ['vp_tang_ca_dem', 'Văn phòng tăng ca đêm (tranh)', 'văn phòng đêm|văn phòng tăng ca|tăng ca đêm', 'phong'],
  ['vp_hanh_lang', 'Hành lang văn phòng (tranh)', 'hành lang văn phòng|hành lang công ty|thang máy công ty', 'phong'],
  ['vp_pantry', 'Pantry văn phòng (tranh)', 'pantry văn phòng|góc nghỉ pantry|pantry', 'cafe'],
  ['vp_le_tan', 'Sảnh lễ tân hạng A (tranh)', 'sảnh lễ tân|lễ tân công ty|quầy lễ tân', 'phong'],
  ['vp_hop_kinh', 'Phòng họp vách kính (tranh)', 'phòng họp kính|phòng họp startup|phòng họp sáng', 'phong'],
  ['vp_hop_hd_dem', 'Phòng họp hội đồng đêm (tranh)', 'phòng họp hội đồng|phòng họp vip|họp cổ đông', 'phong'],
  ['vp_ban_cong', 'Ban công văn phòng (tranh)', 'ban công văn phòng|ban công công ty', 'pho'],
  ['cafe_mua_dem', 'Quán cà phê đêm mưa (tranh)', 'quán cà phê mưa|cà phê đêm mưa|cà phê ngày mưa', 'mua'],
  ['cafe_san_vuon', 'Cà phê sân vườn (tranh)', 'cà phê sân vườn|cà phê ngoài trời|vườn cà phê', 'que'],
  ['quan_pho_viet', 'Quán phở Việt Nam (tranh)', 'quán phở|quán ăn việt|quán phở sáng', 'cafe'],
  ['nha_hang_sang', 'Nhà hàng Việt sang trọng (tranh)', 'nhà hàng sang|nhà hàng cao cấp|tiệc tối', 'cafe'],
  ['chung_cu_sang', 'Phòng khách chung cư sáng (tranh)', 'chung cư hiện đại|phòng khách chung cư', 'phong'],
  ['penthouse_dem', 'Căn hộ Penthouse đêm (tranh)', 'penthouse|căn hộ cao cấp|penthouse đêm', 'phong'],
  ['bep_hien_dai', 'Phòng bếp hiện đại (tranh)', 'bếp hiện đại|phòng bếp hiện đại|đảo bếp', 'bep'],
  ['home_office', 'Phòng làm việc tại nhà (tranh)', 'phòng làm việc tại nhà|home office', 'phong'],
  ['phong_ngu_hien_dai', 'Phòng ngủ tối giản (tranh)', 'phòng ngủ hiện đại|phòng ngủ tối giản', 'phong'],
  ['ban_cong_cc_dem', 'Ban công chung cư đêm (tranh)', 'ban công chung cư|ban công đêm', 'dem'],
  ['hanh_lang_cc', 'Hành lang chung cư (tranh)', 'hành lang chung cư|trước cửa căn hộ', 'phong'],
  ['san_nha_que_tet', 'Sân nhà quê đón Tết (tranh)', 'sân nhà quê tết|nhà quê đón tết|sân nhà tết', 'que'],
  ['hanh_lang_bv_dem', 'Hành lang bệnh viện đêm (tranh)', 'hành lang bệnh viện đêm|bệnh viện đêm', 'dem'],
  ['phong_kham_bs', 'Phòng khám bác sĩ (tranh)', 'phòng khám bác sĩ|phòng bác sĩ|phòng khám nội', 'phong'],
  ['phong_cap_cuu', 'Phòng cấp cứu ICU (tranh)', 'phòng cấp cứu|phòng icu|khu cấp cứu', 'phong'],
  ['nha_thuoc_spa', 'Phòng Spa & Dược mỹ phẩm (tranh)', 'phòng spa|spa chăm sóc da|spa thư giãn', 'phong'],
  ['lop_hoc_hien_dai', 'Lớp học hiện đại (tranh)', 'lớp học hiện đại|lớp học phổ thông', 'phong'],
  ['thu_vien_sach', 'Thư viện đại học (tranh)', 'thư viện đại học|thư viện sách|nhà sách hiện đại', 'phong'],
  ['san_truong_vn', 'Sân trường Việt Nam (tranh)', 'sân trường việt nam|sân trường ghế đá', 'que'],
  ['ky_tuc_xa_sv', 'Ký túc xá sinh viên (tranh)', 'ký túc xá sinh viên|ký túc xá khu b', 'phong'],
  ['dai_dien', 'Đại điện hoàng cung (tranh)', 'đại điện hoàng cung|đại điện|triều đình|ngai vàng|hoàng cung|điện thái hòa|cung điện', 'phong'],
  ['ngu_hoa_vien', 'Ngự hoa viên (tranh)', 'ngự hoa viên|vườn thượng uyển|vườn hoa cung đình|vườn hoa cổ|hồ sen cung đình|hậu hoa viên', 'que'],
  ['nha_lao_co', 'Nhà lao cổ (tranh)', 'nhà lao|ngục tối|nhà ngục|đại lao|thiên lao|nhà tù|trại giam|phòng giam', 'dem'],
  ['khue_phong', 'Khuê phòng / Tẩm cung (tranh)', 'khuê phòng|tẩm cung|phòng ngủ cổ|phòng tiểu thư|phòng quý phi|hậu cung|phủ đường', 'phong'],
  ['san_hoang_cung', 'Sân hoàng cung (tranh)', 'sân hoàng cung|cổng hoàng thành|ngọ môn|sân rồng|hoàng thành|kinh thành', 'que'],
  ['pho_co', 'Phố cổ xưa (tranh)', 'phố cổ xưa|chợ cổ|kinh thành xưa|phố đèn lồng xưa|tửu lầu|trấn cổ', 'pho'],
  ['dao_quan', 'Đạo quán / Chùa cổ (tranh)', 'đạo quán|chùa cổ|đền cổ|thiền viện|am nhỏ trên núi|miếu cổ', 'que'],
  ['hieu_thuoc_nam', 'Hiệu thuốc nam (tranh)', 'hiệu thuốc nam|tiệm thuốc bắc|tiệm thuốc đông y|y quán|phòng bắt mạch|nhà thầy thuốc', 'phong'],
];
const ART_CACHE_IMG = {};
function loadArtImg(artId, base) {
  if (ART_CACHE_IMG[artId]) return ART_CACHE_IMG[artId];
  const prefix = (base && base.startsWith('/kc/')) ? '/kt/nen/' : '../tong_tai/nen/';
  const im = new Image(); im.src = prefix + artId + '.jpg';
  ART_CACHE_IMG[artId] = im;
  return im;
}
for (const [id, ten, k, amb] of ART_BG_LIST) {
  NEN[id] = { ...(NEN[id] || {}), ve: 0, art: id, ten, k, fx: 1210, gy: 1250, s: 1.5, amb };
}
// Tự động nạp toàn bộ 320+ bối cảnh từ shared/scene_catalog.json vào NEN & VE_NEN
if (typeof window !== 'undefined' && Array.isArray(window.VP_SCENE_CATALOG)) {
  for (const sc of window.VP_SCENE_CATALOG) {
    if (!NEN[sc.id]) {
      NEN[sc.id] = {
        ve: 1,
        vp: 1,
        ten: sc.ten,
        k: [sc.ten, ...(sc.k || [])].map(x => String(x).toLowerCase()).join('|'),
        fx: 1210,
        gy: 1250,
        s: 1.5,
        amb: sc.amb || 'phong',
        tint: sc.time === 'dem' ? 'rgba(30,41,59,0.14)' : sc.time === 'hoang_hon' ? 'rgba(251,146,60,0.08)' : undefined,
      };
    }
    if (!VE_NEN[sc.id]) {
      VE_NEN[sc.id] = () => {
        const cv = window.VP_SCENES ? window.VP_SCENES.render(sc.id, WW, WH) : null;
        if (cv) g.drawImage(cv, 0, 0, WW, WH);
      };
    }
  }
}
window.KC = { _chongDeKC: chongDeKC, khop, themNen, veHinh, tuDien, bia, dsBia, chuBia, baiDang, parse, build, load, draw, loiCua, NEN, DANG, VE_VAT, HD, uoc, W, H, dat: o => { if (o.che != null) { CHE = o.che === 'yt' ? 'yt' : 'duhoc'; SKC = o.che === 'sankhau' ? 1 : 0; CP = o.che === 'phim' ? 1 : 0; if (CHE === 'yt' && o.kenh == null && /AI Video Studio/.test(CH)) CH = 'Chuyện Đời'; } if (o.nhan != null) NHAN = o.nhan; if (o.kenh != null) CH = o.kenh; if (o.ghichu != null) GC = o.ghichu; if (o.look != null) LOOK = o.look; if (o.transition != null) TRANS = o.transition; if (o.sub_style != null) SUB_STYLE = o.sub_style; if (o.studio_fx != null) STUDIO_FX = o.studio_fx !== false; }, KHO };
})();
