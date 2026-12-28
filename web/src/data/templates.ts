export interface ScriptTemplate {
  id: string;
  name: string;
  category: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh';
  description: string;
  script: string;
}

export const MUSIC_OPTIONS_FALLBACK = [
  { key: 'nhe_nhang', ten: 'Nhẹ nhàng (Piano ấm)', mo_ta: 'Giáo dục, giải thích, chia sẻ kiến thức' },
  { key: 'tuoi_sang', ten: 'Tươi sáng (Ukulele)', mo_ta: 'Tin vui, mẹo hay, du lịch, đời sống' },
  { key: 'tram_lang', ten: 'Trầm lắng (Ambient)', mo_ta: 'Cảnh báo, phân tích sâu, chuyện thật' },
  { key: 'kich_tinh', ten: 'Kịch tính (Bass & Arp)', mo_ta: 'Tổng tài, plot twist, cao trào' },
  { key: 'cong_nghe', ten: 'Công nghệ & Kinh doanh', mo_ta: 'AI, tài chính, khởi nghiệp, review' },
  { key: 'hao_hung', ten: 'Hào hứng & Truyền cảm hứng', mo_ta: 'Bán hàng, ra mắt sản phẩm, động lực' },
  { key: 'tat', ten: 'Tắt nhạc nền', mo_ta: 'Chỉ giữ giọng đọc và hiệu ứng âm thanh' },
];

export const WHITEBOARD_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'wb_finance',
    name: 'Tài chính: Quy tắc 50/30/20',
    category: 'Tài chính',
    engine: 'vetay',
    description: 'Video giải thích quản lý lương 10–15 triệu dễ hiểu, hút lượt lưu',
    script: `TIÊU ĐỀ: Quy tắc 50/30/20 quản lý tiền lương
NGUỒN: Tài liệu tài chính cá nhân cơ bản

Lương 15 triệu | vẫn hết trước cuối tháng?
Tại sao lương 15 triệu mà cuối tháng vẫn rỗng túi?

1. 50% Thiết yếu | ăn, ở, đi lại
Một: dành 50 phần trăm thu nhập cho các nhu cầu thiết yếu như tiền nhà, ăn uống và đi lại.

2. 30% Cá nhân | giải trí, mua sắm
Hai: 30 phần trăm dùng cho sở thích, cà phê, mua sắm để giữ tinh thần thoải mái.

3. 20% Tích lũy | quỹ dự phòng + đầu tư
Ba: tự động chuyển ngay 20 phần trăm vào tài khoản tiết kiệm ngay khi nhận lương.

Nguyên tắc vàng | trả cho mình trước
Sai lầm lớn nhất là tiêu hết rồi mới tiết kiệm phần còn dư.

Bạn đang chia lương kiểu nào? | Comment chia sẻ nhé! @logo
Bạn đang áp dụng quy tắc quản lý tiền nào? Bình luận bên dưới và theo dõi kênh để xem thêm mẹo tài chính.`,
  },
  {
    id: 'wb_ai',
    name: 'Công nghệ: 3 bước dùng AI tăng năng suất',
    category: 'Công nghệ & AI',
    engine: 'vetay',
    description: 'Dạng tip ngắn 45 giây cho TikTok / Reels / Shorts',
    script: `TIÊU ĐỀ: 3 bước dùng AI tiết kiệm 2 giờ mỗi ngày
NGUỒN: Quy trình làm việc với AI tạo sinh 2026

Mất 2 giờ mỗi ngày | chỉ vì làm thủ công?
Bạn hoàn toàn có thể tiết kiệm hai giờ làm việc mỗi ngày nhờ ba bước đơn giản với AI.

1. Giao vai rõ ràng | đúng ngữ cảnh
Một: luôn nêu rõ vai trò chuyên gia và mục tiêu trước khi đặt câu hỏi cho AI.

2. Chia nhỏ việc | tóm tắt + dàn ý
Hai: nhờ AI lập dàn ý và tóm tắt tài liệu dài thay vì bắt viết một lần quá dài.

3. Tự động hóa | lặp lại hàng ngày
Ba: biến các đầu việc lặp lại thành mẫu câu lệnh cố định để dùng lại chỉ trong vài giây.

Theo dõi để nhận bộ mẫu | lưu video ngay @logo
Lưu video này lại để áp dụng ngay hôm nay, và theo dõi kênh để cập nhật thêm công cụ AI mới nhất.`,
  },
  {
    id: 'wb_marketing',
    name: 'Marketing: Công thức 3 giây mở đầu',
    category: 'Marketing',
    engine: 'vetay',
    description: 'Giúp tăng tỉ lệ giữ chân người xem video ngắn',
    script: `TIÊU ĐỀ: Công thức 3 giây giữ chân người xem
NGUỒN: Phân tích video ngắn hiệu suất cao

Video hay mà ít view | lỗi ở 3 giây đầu?
Nội dung rất tâm huyết nhưng ít người xem hết, nguyên nhân thường nằm ngay ở ba giây mở đầu.

1. Nêu đúng nỗi đau | khách hàng gặp phải
Một: chạm thẳng vào vấn đề khán giả đang đau đầu ngay câu đầu tiên.

2. Đưa con số thật | tạo độ tin cậy
Hai: thay lời nói chung chung bằng một con số cụ thể để mắt người xem dừng lại.

3. Hứa hẹn kết quả | ngắn gọn, rõ ràng
Ba: cho người xem biết họ sẽ nhận được giá trị gì nếu ở lại đến cuối video.

Áp dụng cho video tiếp theo | inbox để tư vấn @logo
Thử áp dụng ngay cho video kế tiếp của bạn và theo dõi kênh để học thêm mẹo làm nội dung.`,
  },
  {
    id: 'wb_duhoc',
    name: 'Giáo dục: TOPIK 4 & visa du học',
    category: 'Giáo dục',
    engine: 'vetay',
    description: 'Mẫu tin tức giáo dục chuẩn từ điển phát âm',
    script: `TIÊU ĐỀ: TOPIK 4 khỏi chứng minh tài chính?
NGUỒN: Thông báo chính sách visa du học sinh

TOPIK 4 | khỏi chứng minh tiền?
Có TOPIK cấp bốn, sắp không cần chứng minh tài chính khi xin visa du học Hàn?

1. Miễn chứng minh | tài chính @so_tiet_kiem_ngan_hang
Một: người có TOPIK cấp bốn được miễn chứng minh tài chính khi xin visa du học.

2. Làm thêm | = tiếng Hàn + điểm học
Hai: điều kiện làm thêm sẽ xét theo trình độ tiếng Hàn và điểm học do trường xác nhận.

3. 1 đến 3 năm | visa tìm việc
Ba: visa tìm việc sau tốt nghiệp cho ở từ một đến ba năm, tuỳ tiếng Hàn và mức chuẩn bị.

Có TOPIK sớm | = hồ sơ càng có lợi
Vì vậy, có TOPIK càng sớm thì làm hồ sơ càng có lợi.

Bạn có TOPIK cấp mấy? | Comment nhé! @logo
Bạn đang có TOPIK cấp mấy? Bình luận ngay bên dưới để được tư vấn lộ trình phù hợp.`,
  },
];

export const STORY_SCENES_CATALOG = [
  // Mới - Thương mại & Hiện đại
  { id: 'van_phong_hien_dai', label: 'Văn phòng hiện đại / Startup', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'studio_quay_phim', label: 'Studio quay phim / Podcast', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'quan_ca_phe_hien_dai', label: 'Quán cà phê hiện đại', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'san_giao_dich', label: 'Sàn giao dịch / Tài chính', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'phong_hop_lon', label: 'Phòng họp hội đồng / Pitching', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'phong_lab_ai', label: 'Phòng lab AI / Tương lai', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'san_khau_dien_thuyet', label: 'Sân khấu diễn thuyết / Keynote', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'phong_livestream', label: 'Phòng Livestream bán hàng', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'cua_hang_thoi_trang', label: 'Cửa hàng thời trang / Boutique', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'phong_gym', label: 'Phòng gym / Tập luyện', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'nha_hang_sang', label: 'Nhà hàng sang trọng', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'bai_bien_hoang_hon', label: 'Bãi biển hoàng hôn', group: 'Đời sống & Du lịch', isNew: true },
  // Cơ bản
  { id: 'phong_khach', label: 'Phòng khách nhà mình', group: 'Gia đình & Đời sống' },
  { id: 'phong_ngu', label: 'Phòng ngủ đêm', group: 'Gia đình & Đời sống' },
  { id: 'pho_viet', label: 'Phố Việt Nam', group: 'Gia đình & Đời sống' },
  { id: 'cho', label: 'Chợ dân sinh', group: 'Gia đình & Đời sống' },
  { id: 'tra_da', label: 'Quán trà đá vỉa hè', group: 'Gia đình & Đời sống' },
  { id: 'nha_que', label: 'Sân nhà quê', group: 'Gia đình & Đời sống' },
  { id: 'san_bay', label: 'Sân bay', group: 'Du học & Quốc tế' },
  { id: 'lop_hoc', label: 'Lớp học / Giảng đường', group: 'Du học & Quốc tế' },
  { id: 'ky_tuc_xa', label: 'Ký túc xá', group: 'Du học & Quốc tế' },
  { id: 'pho_dai', label: 'Phố đêm Đài Loan', group: 'Du học & Quốc tế' },
  { id: 'han_pho_dem', label: 'Phố đêm Hàn Quốc', group: 'Du học & Quốc tế' },
  { id: 'han_san_truong', label: 'Sân trường hoa anh đào', group: 'Du học & Quốc tế' },
  { id: 'xuong_dai_loan', label: 'Xưởng làm việc', group: 'Du học & Quốc tế' },
  { id: 'benh_vien', label: 'Bệnh viện', group: 'Khác' },
  { id: 'san_khau', label: 'Sân khấu tối ẩn dụ', group: 'Khác' },
];

export const STORY_BLOCKS = [
  { label: 'BẢNG số liệu', snippet: '\nBẢNG: Tiêu đề bảng\n+ Mục một = 10 triệu\n+ Mục hai = 5 triệu\nKỂ: Nhìn vào bảng này là thấy ngay.\n' },
  { label: 'SO SÁNH', snippet: '\nSO SÁNH: Cách cũ | Cách mới\n+ Mất 3 giờ | Mất 5 phút\n+ Tốn chi phí | Tự động hóa\nKỂ: Chênh lệch là rất rõ ràng.\n' },
  { label: 'HÓA ĐƠN', snippet: '\nHÓA ĐƠN: Chi tiêu tháng này | ghi chú: thực tế\n+ Thu nhập = +15 triệu\n+ Tiền nhà = -4 triệu\n+ Ăn uống = -5 triệu\n+ Còn lại = 6 triệu\nKỂ: Nhìn tờ hóa đơn mới giật mình.\n' },
  { label: 'ĐÁ RƠI', snippet: '\nĐÁ RƠI:\n+ Áp lực 1\nKỂ: Việc đầu tiên ập đến.\n+ Áp lực 2\nKỂ: Chưa xong đã tới việc thứ hai.\nHẤT ĐÁ\nKỂ: Nhưng khi bình tĩnh lại, mọi thứ đều có cách.\n' },
  { label: 'NGÃ RẼ', snippet: '\nNGÃ RẼ: Bỏ cuộc | Kiên trì\nKỂ: Đứng trước hai lựa chọn khó khăn.\n' },
  { label: 'BẬC THANG', snippet: '\nBẬC THANG: Lộ trình 3 bước\n+ Bước 1: Học nền tảng\n+ Bước 2: Thực hành\n+ Bước 3: Bứt phá\nKỂ: Cứ đi từng bước chắc chắn.\n' },
];

export const STORY_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'st_startup',
    name: 'Startup AI & gọi vốn (12 cảnh mới)',
    category: 'Công nghệ & Kinh doanh',
    engine: 'ke_chuyen',
    description: 'Trình diễn cảnh Văn phòng hiện đại, Phòng họp, Lab AI, Sân khấu',
    script: `TÊN: Làm startup AI từ con số 0
NHẠC: cong_nghe

CẢNH: văn phòng hiện đại | Minh, Lan
[Minh: lo]
Minh (lo): Dự án mới hai tháng rồi mà chưa có khách hàng trả tiền.
Lan (cười): Bình tĩnh nào, nhìn số liệu thật đã.
BẢNG: Kết quả thử nghiệm
+ Người dùng thử = 1.200 người
+ Tỉ lệ quay lại = 42%
KỂ: Con số thật không hề tệ như mình nghĩ.

CẢNH: phòng họp | Minh, Lan
SO SÁNH: Sản phẩm cũ | Sau khi dùng AI
+ Mất 30 phút | Chỉ còn 45 giây
+ Phải chỉnh tay | Tự động hoàn toàn
KỂ: Thay đổi đúng điểm nghẽn, khách hàng bắt đầu gật đầu.

CẢNH: sân khấu diễn thuyết | Minh
KỂ: Ba tháng sau, chúng tôi đứng trên sân khấu ra mắt phiên bản đầu tiên.

KẾT: Bắt đầu nhỏ, | đo lường thật, | bạn đang ấp ủ ý tưởng nào?`,
  },
  {
    id: 'st_finance',
    name: 'Tài chính: Tờ hóa đơn giật mình',
    category: 'Tài chính',
    engine: 'ke_chuyen',
    description: 'Dùng quán cà phê hiện đại + sàn giao dịch + hiệu ứng HÓA ĐƠN',
    script: `TÊN: Lương 20 triệu đi đâu hết?
NHẠC: tuoi_sang

CẢNH: quán cà phê | Hùng, An
Hùng (lo): Tao làm cả năm chẳng dư đồng nào mày ơi.
An (cười): Mở hóa đơn ra xem tiền chạy đi đâu là biết ngay.

HÓA ĐƠN: Chi tiêu tháng này | ghi chú: giật mình
+ Thu nhập = +20 triệu
+ Tiền nhà = -6 triệu
+ Ăn ngoài và cà phê = -7 triệu
+ Mua sắm cảm hứng = -5 triệu
+ Còn lại = 2 triệu
KỂ: Đúng là không ghi lại thì không bao giờ tin mình tiêu nhiều vậy.

CẢNH: sàn giao dịch | Hùng
BẬC THANG: Cách lấy lại cân bằng
+ Ghi chép 7 ngày
+ Cắt khoản thừa
+ Tự động tích lũy
KỂ: Bắt đầu kỷ luật từ tháng này vẫn chưa bao giờ muộn.

KẾT: Hiểu dòng tiền, | làm chủ cuộc sống, | tháng này bạn giữ được bao nhiêu?`,
  },
  {
    id: 'st_livestream',
    name: 'Bán hàng Livestream & Podcast',
    category: 'Marketing',
    engine: 'ke_chuyen',
    description: 'Cảnh phòng Livestream + Studio quay phim sinh động',
    script: `TÊN: Bí mật phiên live chốt nghìn đơn
NHẠC: hao_hung

CẢNH: phòng livestream | Mai, Tuấn
[Mai: cười]
Mai (cười): Cả nhà ơi, hôm nay deal mở màn cực sâu luôn nhé!
Tuấn (ngạc nhiên): Sao mới 5 phút mà mắt xem tăng vọt thế này?
KỂ: Không phải ăn may đâu, tất cả đều có kịch bản.

CẢNH: studio quay phim | Mai
DANH SÁCH: 3 yếu tố giữ chân
+ Mở đầu bằng câu hỏi chạm đúng nhu cầu
+ Minh họa sản phẩm trực quan trong 10 giây
+ Ưu đãi rõ ràng, có đồng hồ đếm ngược
KỂ: Làm đúng quy trình, đơn hàng tự động về đều đặn.

KẾT: Chuẩn bị kỹ, | bứt phá doanh thu, | bạn muốn nhận kịch bản mẫu không?`,
  },
];

export const DRAMA_CHARACTERS = [
  { group: 'KINH DOANH · CÔNG NGHỆ · ĐỜI SỐNG (MỚI)', items: [
    { id: 'ceo_cong_nghe', label: 'CEO Công nghệ' },
    { id: 'mc_ban_tin', label: 'MC Bản tin' },
    { id: 'chuyen_gia_tai_chinh', label: 'Chuyên gia tài chính' },
    { id: 'streamer', label: 'Streamer / Reviewer' },
    { id: 'hlv_gym', label: 'HLV Gym' },
    { id: 'luat_su', label: 'Luật sư' },
    { id: 'nha_khoa_hoc', label: 'Nhà khoa học' },
    { id: 'dau_bep', label: 'Đầu bếp trưởng' },
  ]},
  { group: 'HIỆN ĐẠI · NAM', items: [
    { id: 'tong_tai', label: 'Tổng tài' },
    { id: 'thieu_gia', label: 'Thiếu gia ăn chơi' },
    { id: 'tro_ly', label: 'Trợ lý' },
    { id: 've_si', label: 'Vệ sĩ' },
    { id: 'bac_si', label: 'Bác sĩ' },
    { id: 'lao_gia', label: 'Lão gia chủ tịch' },
  ]},
  { group: 'HIỆN ĐẠI · NỮ', items: [
    { id: 'nu_tong_tai', label: 'Nữ tổng tài' },
    { id: 'nu_ngheo', label: 'Nữ chính nghèo' },
    { id: 'nu_lot_xac', label: 'Nữ chính lột xác' },
    { id: 'tra_xanh', label: 'Nữ phụ trà xanh' },
    { id: 'me_chong', label: 'Mẹ chồng phu nhân' },
    { id: 'co_dau', label: 'Cô dâu' },
  ]},
  { group: 'CỔ TRANG · XUYÊN KHÔNG', items: [
    { id: 'hoang_de', label: 'Hoàng đế' },
    { id: 'hoang_hau', label: 'Hoàng hậu' },
    { id: 'vuong_gia', label: 'Vương gia lạnh lùng' },
    { id: 'tieu_thu', label: 'Tiểu thư xuyên không' },
    { id: 'tuong_quan', label: 'Tướng quân' },
    { id: 'than_y', label: 'Thần y xuống núi' },
  ]},
  { group: 'DU HỌC & ĐỜI THƯỜNG', items: [
    { id: 'dhs_nam', label: 'Du học sinh nam' },
    { id: 'dhs_nu', label: 'Du học sinh nữ' },
    { id: 'chu_quan', label: 'Chủ quán Đài Loan' },
    { id: 'me_que', label: 'Mẹ quê' },
    { id: 'bo_que', label: 'Bố quê' },
  ]},
];

export const DRAMA_SCENES = [
  { id: 'proc/van_phong_hien_dai', label: 'Văn phòng hiện đại (Mới)', group: 'Thương mại' },
  { id: 'proc/studio_quay_phim', label: 'Studio Podcast / ON AIR (Mới)', group: 'Thương mại' },
  { id: 'proc/san_giao_dich', label: 'Sàn giao dịch / Tài chính (Mới)', group: 'Thương mại' },
  { id: 'proc/phong_lab_ai', label: 'Phòng Lab AI (Mới)', group: 'Thương mại' },
  { id: 'proc/san_khau_dien_thuyet', label: 'Sân khấu Keynote (Mới)', group: 'Thương mại' },
  { id: 'proc/phong_livestream', label: 'Phòng Livestream (Mới)', group: 'Thương mại' },
  { id: 'phong_tong_tai', label: 'Phòng tổng tài', group: 'Kịch tính' },
  { id: 'biet_thu_trong', label: 'Phòng khách biệt thự', group: 'Kịch tính' },
  { id: 'cong_biet_thu_mua', label: 'Cổng biệt thự đêm mưa', group: 'Kịch tính' },
  { id: 'phong_hop', label: 'Phòng họp công ty', group: 'Kịch tính' },
  { id: 'le_duong', label: 'Lễ đường đám cưới', group: 'Kịch tính' },
  { id: 'sanh_tiec', label: 'Sảnh tiệc sang trọng', group: 'Kịch tính' },
  { id: 'quan_ca_phe', label: 'Quán cà phê', group: 'Kịch tính' },
  { id: 'phong_benh_vip', label: 'Phòng bệnh VIP', group: 'Kịch tính' },
  { id: 'dai_dien', label: 'Đại điện hoàng cung', group: 'Cổ trang' },
  { id: 'ngu_hoa_vien', label: 'Ngự hoa viên', group: 'Cổ trang' },
  { id: 'pho_co', label: 'Phố cổ', group: 'Cổ trang' },
  { id: 'cu/san_bay', label: 'Sân bay', group: 'Du học' },
  { id: 'cu/cho_dem', label: 'Chợ đêm Đài Loan', group: 'Du học' },
  { id: 'cu/lop_hoc', label: 'Lớp học', group: 'Du học' },
];

export const DRAMA_SAMPLE_SCRIPT = `TÊN: Bản tin AI & Cuộc gọi lúc nửa đêm
NHẠC: kich_tinh
VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin; Hùng = Chuyên gia tài chính

CẢNH: phòng họp công ty
CÓ: Khôi (lạnh), Hùng (lo)
Hùng (lo): Sếp ơi, đối thủ vừa tung sản phẩm AI giống hệt mình, cổ phiếu đang rung lắc!
Khôi (vênh): Họ chỉ sao chép giao diện. Toàn bộ lõi thuật toán mới nằm trong buổi ra mắt tối nay.

CẢNH: sân khấu diễn thuyết
CÓ: Linh (cười), Khôi (lạnh)
Linh (cười): Chào mừng quý vị đến với sự kiện công nghệ lớn nhất năm!
Khôi (cười, chỉ tay): Từ hôm nay, bất kỳ ai cũng có thể dựng một video chuẩn studio chỉ bằng vài dòng chữ!
KỂ: Cả hội trường vỡ òa. Đối thủ hoàn toàn đứng hình.

KẾT: Làm chủ công nghệ | Dẫn đầu xu hướng`;

export interface Anime3DScene {
  id: string;
  ten: string;
  kenh: 'hien_dai' | 'duhoc' | 'cotich';
  buoi: string[];
  color: string;
  isNew?: boolean;
}

export const ANIME_3D_SCENES: Anime3DScene[] = [
  // 8 cảnh hiện đại mới
  { id: 'van_phong_ai', ten: 'Văn phòng Startup & AI', kenh: 'hien_dai', buoi: ['nhaSang', 'dem'], color: '#1d4ed8', isNew: true },
  { id: 'quan_cafe_chill', ten: 'Quán cà phê hiện đại', kenh: 'hien_dai', buoi: ['chieu', 'sang', 'dem'], color: '#b45309', isNew: true },
  { id: 'san_thuong_thanh_pho', ten: 'Sân thượng thành phố đêm', kenh: 'hien_dai', buoi: ['dem', 'chieu', 'sang'], color: '#334155', isNew: true },
  { id: 'bai_bien_nang', ten: 'Bãi biển nhiệt đới', kenh: 'hien_dai', buoi: ['chieu', 'sang', 'dem'], color: '#0284c7', isNew: true },
  { id: 'san_khau_anh_sang', ten: 'Sân khấu sự kiện Keynote', kenh: 'hien_dai', buoi: ['nha'], color: '#0c4a6e', isNew: true },
  { id: 'phong_livestream_3d', ten: 'Phòng Livestream / Creator', kenh: 'hien_dai', buoi: ['nha'], color: '#7e22ce', isNew: true },
  { id: 'thu_vien_co_dien', ten: 'Thư viện tri thức', kenh: 'hien_dai', buoi: ['nhaSang', 'nha'], color: '#713f12', isNew: true },
  { id: 'cong_vien_anh_dao', ten: 'Công viên hoa anh đào', kenh: 'hien_dai', buoi: ['sang', 'chieu', 'dem'], color: '#db2777', isNew: true },
  // 11 cảnh du học
  { id: 'san_nha_que', ten: 'Sân nhà ở quê', kenh: 'duhoc', buoi: ['chieu', 'sang', 'dem'], color: '#15803d' },
  { id: 'nha_que_trong', ten: 'Trong nhà, mâm cơm', kenh: 'duhoc', buoi: ['nha'], color: '#9a3412' },
  { id: 'van_phong', ten: 'Văn phòng tư vấn', kenh: 'duhoc', buoi: ['nhaSang'], color: '#1e40af' },
  { id: 'san_bay', ten: 'Sân bay quốc tế', kenh: 'duhoc', buoi: ['nhaSang'], color: '#0369a1' },
  { id: 'may_bay', ten: 'Trong máy bay', kenh: 'duhoc', buoi: ['nhaSang'], color: '#475569' },
  { id: 'pho_dem', ten: 'Phố đêm Đài Loan', kenh: 'duhoc', buoi: ['dem'], color: '#312e81' },
  { id: 'cua_hang', ten: 'Cửa hàng tiện lợi', kenh: 'duhoc', buoi: ['nhaSang'], color: '#047857' },
  { id: 'ga_tau', ten: 'Ga tàu điện', kenh: 'duhoc', buoi: ['nhaSang'], color: '#374151' },
  { id: 'lop_hoc', ten: 'Lớp học', kenh: 'duhoc', buoi: ['nhaSang'], color: '#ca8a04' },
  { id: 'cong_truong', ten: 'Cổng trường đại học', kenh: 'duhoc', buoi: ['sang', 'chieu', 'dem'], color: '#166534' },
  { id: 'xuong', ten: 'Xưởng làm việc', kenh: 'duhoc', buoi: ['nhaSang'], color: '#334155' },
  // 12 cảnh cổ tích
  { id: 'lang_da', ten: 'Làng cổ, cây đa giếng nước', kenh: 'cotich', buoi: ['sang', 'chieu', 'dem'], color: '#4d7c0f' },
  { id: 'nha_tranh', ten: 'Nhà tranh vách đất', kenh: 'cotich', buoi: ['chieu', 'sang', 'dem'], color: '#854d0e' },
  { id: 'trong_nha_tranh', ten: 'Trong nhà tranh, bếp lửa', kenh: 'cotich', buoi: ['nha'], color: '#7c2d12' },
  { id: 'rung_than', ten: 'Rừng thần đêm trăng', kenh: 'cotich', buoi: ['dem'], color: '#1e1b4b' },
  { id: 'ao_sen', ten: 'Ao sen buổi sớm', kenh: 'cotich', buoi: ['sang', 'chieu', 'dem'], color: '#be185d' },
  { id: 'ben_song', ten: 'Bến sông chiều', kenh: 'cotich', buoi: ['chieu', 'sang', 'dem'], color: '#0e7490' },
  { id: 'cho_que', ten: 'Chợ quê xưa', kenh: 'cotich', buoi: ['sang', 'chieu'], color: '#a16207' },
  { id: 'cung_vua', ten: 'Cung vua, ngai vàng', kenh: 'cotich', buoi: ['nha'], color: '#991b1b' },
  { id: 'san_rong', ten: 'Sân rồng trước cung điện', kenh: 'cotich', buoi: ['sang', 'chieu', 'dem'], color: '#b91c1c' },
  { id: 'hang_kho_bau', ten: 'Hang kho báu', kenh: 'cotich', buoi: ['nha'], color: '#d97706' },
  { id: 'thuy_cung', ten: 'Thủy cung', kenh: 'cotich', buoi: ['sang'], color: '#0891b2' },
  { id: 'nui_tien', ten: 'Núi tiên trên mây', kenh: 'cotich', buoi: ['chieu', 'sang', 'dem'], color: '#6d28d9' },
];
