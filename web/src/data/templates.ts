export interface ScriptTemplate {
  id: string;
  name: string;
  category: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh';
  description: string;
  music?: string;
  script: string;
}

export interface Anime3DShot {
  scene: string;
  buoi: string;
  camera: 'zoom_in' | 'zoom_out' | 'pan' | 'orbit' | 'static';
  character: string;
  seconds: number;
  title: string;
  sub: string;
}

export interface Anime3DPreset {
  id: string;
  name: string;
  category: string;
  music: string;
  description: string;
  shots: Anime3DShot[];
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

// ================= 10 MẪU VẼ TAY (10 CHỦ ĐỀ KHÔNG TRÙNG) =================
export const WHITEBOARD_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'wb_finance',
    name: 'Quy tắc 50/30/20 quản lý lương',
    category: 'Tài chính cá nhân',
    engine: 'vetay',
    music: 'cong_nghe',
    description: 'Cách chia lương 10–20 triệu để luôn có quỹ dự phòng',
    script: `TIÊU ĐỀ: Quy tắc 50/30/20 quản lý tiền lương
NGUỒN: Cẩm nang tài chính cá nhân cơ bản

Lương 15 triệu | vẫn hết cuối tháng?
Tại sao lương 15 triệu mà cuối tháng vẫn rỗng túi?

1. 50% Thiết yếu | ăn, ở, đi lại
Một: dành 50 phần trăm thu nhập cho tiền nhà, ăn uống và đi lại.

2. 30% Cá nhân | giải trí, mua sắm
Hai: 30 phần trăm dành cho cà phê, giải trí để giữ tinh thần thoải mái.

3. 20% Tích lũy | dự phòng + đầu tư
Ba: tự động chuyển ngay 20 phần trăm sang tiết kiệm ngay khi nhận lương.

Nguyên tắc vàng | trả cho mình trước
Sai lầm lớn nhất là tiêu hết rồi mới cất phần còn dư.

Bạn chia lương kiểu nào? | Comment nhé! @logo
Bạn đang áp dụng cách quản lý tiền nào? Bình luận và theo dõi kênh nhé.`,
  },
  {
    id: 'wb_ai',
    name: '3 bước dùng AI tiết kiệm 2 giờ/ngày',
    category: 'Công nghệ & AI',
    engine: 'vetay',
    music: 'cong_nghe',
    description: 'Tối ưu năng suất công việc bằng câu lệnh chuẩn',
    script: `TIÊU ĐỀ: 3 bước dùng AI tiết kiệm 2 giờ mỗi ngày
NGUỒN: Quy trình ứng dụng AI tạo sinh 2026

Mất 2 giờ mỗi ngày | chỉ vì làm thủ công?
Bạn hoàn toàn có thể tiết kiệm hai giờ mỗi ngày nhờ ba bước đơn giản với AI.

1. Giao vai rõ ràng | đúng chuyên môn
Một: luôn nêu rõ vai trò chuyên gia và mục tiêu trước khi đặt câu hỏi.

2. Chia nhỏ tác vụ | dàn ý + tóm tắt
Hai: nhờ AI lập dàn ý, tóm tắt tài liệu dài thay vì bắt viết tất cả một lần.

3. Lưu mẫu cố định | dùng lại mỗi ngày
Ba: biến việc lặp lại thành mẫu câu lệnh chuẩn để chạy trong vài giây.

Lưu lại dùng ngay | theo dõi kênh nhé @logo
Lưu video này lại để áp dụng hôm nay và theo dõi kênh để cập nhật mẹo AI mới.`,
  },
  {
    id: 'wb_marketing',
    name: 'Công thức 3 giây mở đầu giữ chân người xem',
    category: 'Marketing & Content',
    engine: 'vetay',
    music: 'hao_hung',
    description: 'Tăng tỉ lệ xem hết cho TikTok / Reels / Shorts',
    script: `TIÊU ĐỀ: Công thức 3 giây giữ chân người xem
NGUỒN: Phân tích video ngắn hiệu suất cao

Video hay mà ít view | lỗi ở 3 giây đầu?
Nội dung tâm huyết nhưng ít người xem hết, lý do nằm ngay ở ba giây đầu tiên.

1. Chạm đúng nỗi đau | khách hàng cần gì
Một: nói thẳng vấn đề người xem đang gặp phải ngay câu mở màn.

2. Đưa con số thật | tăng độ tin cậy
Hai: thay lời nói chung chung bằng một con số cụ thể để mắt người dừng lại.

3. Hứa hẹn kết quả | ngắn gọn, rõ ràng
Ba: cho khán giả biết họ sẽ nhận được gì nếu xem tới cuối video.

Áp dụng ngay hôm nay | lưu video nhé @logo
Áp dụng công thức này cho video tiếp theo và nhấn theo dõi kênh.`,
  },
  {
    id: 'wb_psychology',
    name: 'Hiệu ứng mỏ neo trong định giá',
    category: 'Tâm lý học hành vi',
    engine: 'vetay',
    music: 'tram_lang',
    description: 'Vì sao ly cà phê size vừa luôn bán chạy nhất?',
    script: `TIÊU ĐỀ: Hiệu ứng mỏ neo khiến bạn chốt đơn
NGUỒN: Tâm lý học kinh tế hành vi

Tại sao bạn luôn chọn | ly size vừa?
Mỗi lần mua cà phê, có phải bạn thường chọn size ở giữa dù không định trước?

1. Hiệu ứng mỏ neo | con số đầu tiên
Một: bộ não luôn lấy mức giá đầu tiên nhìn thấy làm chuẩn so sánh.

2. Chim mồi size lớn | đắt hơn 15 nghìn
Hai: cửa hàng đặt thêm ly size lớn giá cao hơn để size vừa trông thật hời.

3. Lợi nhuận tối đa | tăng 35% đơn
Ba: chiến thuật nhỏ này giúp doanh thu trung bình mỗi khách tăng vọt.

Bạn có hay chọn size vừa? | Bình luận nhé @logo
Lần tới đi mua nước, thử để ý xem bạn có rơi vào hiệu ứng này không nhé.`,
  },
  {
    id: 'wb_sleep',
    name: 'Quy tắc 10-3-2-1 ngủ sâu hơn',
    category: 'Sức khỏe & Lối sống',
    engine: 'vetay',
    music: 'nhe_nhang',
    description: 'Khung giờ sinh học chuẩn cho người làm việc cường độ cao',
    script: `TIÊU ĐỀ: Quy tắc 10-3-2-1 để ngủ sâu không mệt
NGUỒN: Hướng dẫn vệ sinh giấc ngủ khoa học

Ngủ đủ 8 tiếng | sáng vẫn mệt rã rời?
Chất lượng giấc ngủ quan trọng hơn số giờ nằm trên giường rất nhiều.

1. 10 giờ trước ngủ | không caffeine
Một: ngừng cà phê, trà đặc mười tiếng trước giờ ngủ để cơ thể đào thải hết.

2. 3 giờ trước ngủ | ngừng ăn no
Hai: tránh ăn bữa quá nặng ba tiếng trước khi ngủ để dạ dày nghỉ ngơi.

3. 2 giờ ngừng việc | 1 giờ tắt màn hình
Ba: gác công việc trước hai tiếng và cất điện thoại trước một tiếng.

Ngủ ngon để bứt phá | lưu lại ngay @logo
Lưu video này để tối nay áp dụng và chia sẻ cho bạn bè hay thức khuya nhé.`,
  },
  {
    id: 'wb_sales',
    name: 'Kỹ thuật xử lý từ chối "Đắt quá"',
    category: 'Bán hàng & Đàm phán',
    engine: 'vetay',
    music: 'hao_hung',
    description: '3 bước biến lời chê giá thành đơn hàng thuyết phục',
    script: `TIÊU ĐỀ: Cách trả lời khi khách chê đắt quá
NGUỒN: Kỹ năng bán hàng tư vấn giá trị

Khách nói "Đắt quá" | đừng vội giảm giá!
Giảm giá ngay lập tức chỉ làm khách nghĩ sản phẩm của bạn vốn không đáng tiền.

1. Đồng cảm trước | lắng nghe khách
Một: cảm ơn khách đã chia sẻ thẳng thắn thay vì tranh cãi đúng sai.

2. Tách chi phí theo ngày | con số nhỏ hơn
Hai: quy đổi giá gói cả năm sang chi phí mỗi ngày chỉ bằng một cốc trà đá.

3. So sánh rủi ro | mất gì nếu chậm trễ
Ba: chỉ rõ khách tiết kiệm được bao nhiêu thời gian và tiền bạc khi chọn đúng.

Chốt đơn tinh tế | inbox tư vấn @logo
Theo dõi kênh để xem thêm bộ kịch bản xử lý từ chối thực chiến mỗi tuần.`,
  },
  {
    id: 'wb_ecommerce',
    name: '4 lỗi khiến shop online không ra đơn',
    category: 'Thương mại điện tử',
    engine: 'vetay',
    music: 'cong_nghe',
    description: 'Checklist tối ưu trang bán hàng & chuyển đổi',
    script: `TIÊU ĐỀ: 4 lỗi khiến shop online vắng đơn
NGUỒN: Thực chiến vận hành TMĐT & mạng xã hội

Chạy quảng cáo đều | mà đơn vẫn lẹt đẹt?
Rất nhiều shop mất tiền oan vì mắc bốn lỗi cơ bản ngay trên trang bán hàng.

1. Ảnh mờ, thiếu bối cảnh | mất niềm tin
Một: khách online mua bằng mắt, ảnh sản phẩm tối màu là lướt qua ngay.

2. Mô tả toàn thông số | thiếu lợi ích
Hai: khách không mua tính năng, họ mua kết quả sản phẩm mang lại cho mình.

3. Thiếu đánh giá thật | sợ rủi ro
Ba: ít phản hồi thực tế khiến khách chần chừ dù giá rất tốt.

4. Quy trình đặt khó | mất 50% khách
Bốn: quá nhiều bước xác nhận sẽ làm khách bỏ giỏ hàng ngay phút cuối.

Rà soát shop ngay hôm nay | lưu lại nhé @logo
Lưu video để kiểm tra lại gian hàng của bạn ngay tối nay nhé.`,
  },
  {
    id: 'wb_time',
    name: 'Ma trận Eisenhower thoát bận rộn ảo',
    category: 'Quản lý thời gian',
    engine: 'vetay',
    music: 'nhe_nhang',
    description: 'Phân loại việc gấp và việc quan trọng rõ ràng',
    script: `TIÊU ĐỀ: Ma trận Eisenhower cho người quá bận
NGUỒN: Phương pháp quản trị hiệu suất cá nhân

Làm 12 tiếng mỗi ngày | vẫn không xong việc?
Bận rộn cả ngày chưa chắc đã hiệu quả nếu bạn chọn sai việc ưu tiên.

1. Gấp + Quan trọng | làm ngay lập tức
Một: giải quyết trước các đầu việc có hạn chót sát và ảnh hưởng trực tiếp kết quả.

2. Quan trọng, chưa gấp | lên lịch cố định
Hai: đây là nhóm việc giúp bạn bứt phá lâu dài như học kỹ năng và xây kế hoạch.

3. Gấp, không quan trọng | ủy quyền
Ba: giao bớt việc hành chính lặp lại hoặc nhờ công cụ tự động hỗ trợ.

4. Không gấp, không quan trọng | cắt bỏ
Bốn: giảm tối đa thời gian lướt mạng vô thức mỗi buổi sáng.

Sáng mai thử ngay | theo dõi kênh @logo
Bắt đầu ngày mới bằng ba việc quan trọng nhất thay vì trả lời tin nhắn vội.`,
  },
  {
    id: 'wb_legal',
    name: '5 điều cần soi kỹ trước khi ký thuê nhà',
    category: 'Pháp lý & Đời sống',
    engine: 'vetay',
    music: 'tram_lang',
    description: 'Tránh mất tiền cọc oan khi ký hợp đồng thuê trọ/mặt bằng',
    script: `TIÊU ĐỀ: 5 điều phải kiểm tra trước khi thuê nhà
NGUỒN: Kinh nghiệm thực tế ký hợp đồng dân sự

Ký hợp đồng vội | dễ mất trắng tiền cọc?
Đừng đặt bút ký thuê nhà hay mặt bằng nếu chưa kiểm tra kỹ năm điểm sau.

1. Điều khoản hoàn cọc | ghi rõ ngày trả
Một: phải ghi rõ điều kiện hoàn cọc và thời hạn chuyển lại tiền khi trả phòng.

2. Đơn giá điện nước | chốt bằng số cụ thể
Hai: tránh ghi theo giá thị trường mập mờ gây phát sinh hóa đơn cao.

3. Chụp ảnh hiện trạng | đính kèm biên bản
Ba: lưu lại toàn bộ vết trầy, đồ dùng cũ ngay ngày nhận chìa khóa.

4. Thông báo tăng giá | tối thiểu 30 ngày
Bốn: khóa rõ mức trần tăng giá mỗi năm để chủ động tài chính.

5. Quyền sửa chữa | rõ trách nhiệm
Năm: phân định rõ ai chịu phí khi hỏng thiết bị lớn do xuống cấp tự nhiên.

Lưu lại kẻo cần dùng | chia sẻ ngay @logo
Chia sẻ video này cho người thân sắp đi thuê nhà hoặc mở cửa hàng nhé.`,
  },
  {
    id: 'wb_english',
    name: 'Luyện nói tiếng Anh bằng kỹ thuật Shadowing',
    category: 'Học ngoại ngữ',
    engine: 'vetay',
    music: 'tuoi_sang',
    description: '15 phút/ngày cải thiện phát âm và phản xạ giao tiếp',
    script: `TIÊU ĐỀ: Tự luyện nói tiếng Anh bằng Shadowing
NGUỒN: Phương pháp phản xạ ngôn ngữ hiện đại

Học 10 năm tiếng Anh | vẫn ngại mở lời?
Nghe hiểu nhưng không nói ra được là do miệng bạn chưa quen cơ phát âm.

1. Chọn video 2 phút | đúng trình độ
Một: chọn một đoạn podcast hoặc hội thoại ngắn, tốc độ nói tự nhiên.

2. Nghe hiểu nội dung | đánh dấu nối âm
Hai: đọc trước phụ đề một lượt để nắm rõ nghĩa và chỗ nhấn giọng.

3. Nhại lại ngay sau 0.5 giây | đúng ngữ điệu
Ba: bật audio và nói đuổi theo người bản xứ như cái bóng của họ.

15 phút mỗi sáng | khác biệt sau 30 ngày
Sự kiên trì đều đặn mỗi ngày hiệu quả hơn học dồn ba tiếng cuối tuần.

Bạn đang luyện ngoại ngữ nào? | Comment nhé @logo
Bình luận ngôn ngữ bạn đang học để nhận gợi ý tài liệu luyện nghe nhé.`,
  },
];

// ================= 10 MẪU KỂ CHUYỆN 2D ĐA CẢNH (MỖI MẪU 4–5 CẢNH KHÁC NHAU) =================
export const STORY_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'st_startup',
    name: 'Startup AI từ con số 0 (4 cảnh)',
    category: 'Công nghệ & Startup',
    engine: 'ke_chuyen',
    music: 'cong_nghe',
    description: 'Văn phòng hiện đại → Phòng Lab AI → Phòng họp → Sân khấu Keynote',
    script: `TÊN: Làm startup AI từ con số 0
NHẠC: cong_nghe

CẢNH: văn phòng hiện đại | Minh, Lan
[Minh: lo]
Minh (lo): Hai tháng rồi mà sản phẩm vẫn chưa có khách trả tiền đầu tiên.
Lan (cười): Đừng đoán nữa, mở dữ liệu thật lên xem người dùng làm gì.

CẢNH: phòng lab ai | Minh
BẢNG: Kết quả chạy thử 30 ngày
+ Lượt đăng ký = 1.800 người
+ Quay lại tuần sau = 46%
+ Thời gian xử lý = 12 giây
KỂ: Hóa ra lõi AI chạy rất ổn, chỉ thiếu màn hướng dẫn mở đầu.

CẢNH: phòng họp | Minh, Lan
SO SÁNH: Bản cũ | Bản nâng cấp
+ Mất 30 phút | Chỉ còn 45 giây
+ Phải chỉnh tay | Tự động hoàn toàn
KỂ: Gọt bỏ hết nút thừa, khách hàng đầu tiên lập tức xuống tiền.

CẢNH: sân khấu diễn thuyết | Minh
KỂ: Nửa năm sau, cả đội đứng trước 500 khán giả ra mắt phiên bản thương mại.

KẾT: Bắt đầu nhỏ, | sửa bằng dữ liệu, | bạn đang ấp ủ sản phẩm nào?`,
  },
  {
    id: 'st_finance',
    name: 'Lương 20 triệu đi đâu hết? (4 cảnh)',
    category: 'Tài chính cá nhân',
    engine: 'ke_chuyen',
    music: 'tuoi_sang',
    description: 'Quán cà phê → Hóa đơn → Sàn giao dịch → Phòng ngủ đêm',
    script: `TÊN: Lương 20 triệu đi đâu hết?
NHẠC: tuoi_sang

CẢNH: quán cà phê | Hùng, An
Hùng (lo): Tao làm cả năm chẳng dư nổi 5 triệu mày ơi.
An (cười): Không sao, mở hóa đơn tháng vừa rồi ra soi từng dòng.

HÓA ĐƠN: Chi tiêu tháng này | ghi chú: giật mình
+ Thu nhập = +20 triệu
+ Tiền nhà = -6 triệu
+ Ăn ngoài và trà sữa = -7 triệu
+ Mua sắm cảm hứng = -5 triệu
+ Còn lại = 2 triệu
KỂ: Những khoản lẻ năm mươi nghìn cộng lại hóa ra nuốt trọn hơn nửa lương.

CẢNH: sàn giao dịch | Hùng
BẬC THANG: 3 bước lấy lại quyền kiểm soát
+ Ghi chép 7 ngày
+ Cắt khoản thừa
+ Tự động tích lũy 20%
KỂ: Kỷ luật một tháng đầu hơi khó, nhưng tháng thứ hai nhẹ tênh.

CẢNH: phòng ngủ | Hùng
KỂ: Cuối năm nhìn lại quỹ dự phòng, lần đầu tiên anh ngủ ngon không còn lo.

KẾT: Hiểu dòng tiền, | giữ bình yên, | tháng này bạn giữ được bao nhiêu?`,
  },
  {
    id: 'st_livestream',
    name: 'Bí mật phiên live nghìn đơn (4 cảnh)',
    category: 'Marketing & Bán hàng',
    engine: 'ke_chuyen',
    music: 'hao_hung',
    description: 'Cửa hàng thời trang → Studio → Phòng Livestream → Sân khấu',
    script: `TÊN: Bí mật phiên live chốt nghìn đơn
NHẠC: hao_hung

CẢNH: cửa hàng thời trang | Mai, Tuấn
Tuấn (lo): Tối nay live xả kho mà sợ vắng mắt xem quá chị ơi.
Mai (cười): Chốt đơn không dựa vào may mắn, phải có kịch bản nhịp 3 phút.

CẢNH: studio quay phim | Mai
DANH SÁCH: Khung 3 phút giữ chân
+ Mở bằng câu hỏi trúng nỗi đau
+ Trực tiếp thử sản phẩm trước ống kính
+ Deal giới hạn theo đúng đồng hồ đếm ngược
KỂ: Chuẩn bị ánh sáng, mic thu rõ và bảng giá to dễ đọc trên điện thoại.

CẢNH: phòng livestream | Mai, Tuấn
[Mai: cười]
Mai (cười): Chào cả nhà! Ba mươi giây nữa mở khóa ưu đãi duy nhất tối nay nhé!
Tuấn (ngạc nhiên): Mắt xem nhảy từ 40 lên 1.200 rồi chị ơi!
KỂ: Đơn đổ về liên tục khi mọi thắc mắc được giải đáp ngay trên sóng.

CẢNH: văn phòng hiện đại | Mai
KỂ: Kết thúc phiên live, doanh số gấp ba lần cả tuần bán truyền thống.

KẾT: Kịch bản rõ, | tương tác thật, | bạn đã thử livestream kiểu này chưa?`,
  },
  {
    id: 'st_gym',
    name: '90 ngày lột xác tại phòng gym (4 cảnh)',
    category: 'Sức khỏe & Kỷ luật',
    engine: 'ke_chuyen',
    music: 'hao_hung',
    description: 'Phòng ngủ → Phòng gym → Bãi biển hoàng hôn → Nhà hàng',
    script: `TÊN: 90 ngày lột xác từ người lười nhất
NHẠC: hao_hung

CẢNH: phòng ngủ | Nam
[Nam: ôm đầu]
KỂ: Sáu tháng trước, leo hai tầng cầu thang tôi đã thở dốc.
NGÃ RẼ: Nằm ngủ tiếp | Đứng dậy đi tập
KỂ: Ngày đầu tiên luôn là ngày khó nhất.

CẢNH: phòng gym | Nam, Hùng
Hùng (cười): Đừng nâng nặng, chỉ cần có mặt đủ 4 buổi mỗi tuần trước đã!
BẬC THANG: Lộ trình 90 ngày
+ Tháng 1: Tạo thói quen
+ Tháng 2: Tăng sức bền
+ Tháng 3: Giữ kỷ luật
KỂ: Đau cơ tuần đầu nhưng đến tuần thứ tư cơ thể bắt đầu tỉnh táo hẳn.

CẢNH: nhà hàng sang | Nam
KỂ: Tôi học cách ăn đủ đạm, giảm đồ ngọt thay vì nhịn ăn cực đoan.

CẢNH: bãi biển hoàng hôn | Nam
KỂ: Ngày thứ chín mươi, tôi tự tin chạy bộ 5 cây số dọc bờ biển.

KẾT: Kỷ luật nhỏ, | thay đổi lớn, | hôm nay bạn đã vận động chưa?`,
  },
  {
    id: 'st_freelance',
    name: 'Freelancer vs Đi làm công sở (4 cảnh)',
    category: 'Sự nghiệp',
    engine: 'ke_chuyen',
    music: 'cong_nghe',
    description: 'Văn phòng hiện đại + Quán cà phê + Chia đôi màn hình + Studio',
    script: `TÊN: Nghỉ việc làm tự do có sướng như mơ?
NHẠC: cong_nghe

CẢNH: văn phòng hiện đại | Khoa, Vy
Khoa (buồn): Ngày nào cũng họp, tao muốn nghỉ ra làm freelancer quá.
Vy (cười): Tự do thật đấy, nhưng mày xem hai mặt đã rồi tính.

SO SÁNH: Công sở ổn định | Làm tự do
+ Lương đều mỗi tháng | Có tháng 0 đồng
+ Có bảo hiểm, đồng đội | Tự tìm khách hàng
+ Giờ giấc cố định | Tự quản lý kỷ luật
KỂ: Nghỉ việc chỉ vì chán mà chưa có quỹ dự phòng là bước đi rủi ro.

CẢNH: quán cà phê hiện đại | Khoa
ĐÁ RƠI:
+ Trễ thanh toán
KỂ: Khách hẹn cuối tháng chuyển tiền.
+ Máy tính hỏng
KỂ: Thiết bị tự sửa, không có IT hỗ trợ.
HẤT ĐÁ
KỂ: Nhưng nếu chuẩn bị đủ 6 tháng chi phí sống, mọi áp lực lại thành động lực.

CẢNH: studio quay phim | Khoa
KỂ: Hai năm sau, thu nhập ổn định hơn và tôi làm chủ hoàn toàn thời gian.

KẾT: Tự do cần kỷ luật, | bạn chọn an toàn hay bứt phá?`,
  },
  {
    id: 'st_debt_trap',
    name: 'Cái bẫy trả góp & thẻ tín dụng (4 cảnh)',
    category: 'Cảnh báo tài chính',
    engine: 'ke_chuyen',
    music: 'tram_lang',
    description: 'Cửa hàng thời trang → Phòng khách → Thẻ cảnh báo → Quán trà đá',
    script: `TÊN: Cái bẫy lãi suất 0 phần trăm giả tạo
NHẠC: tram_lang

CẢNH: cửa hàng thời trang | Lan
Lan (cười): Có mỗi 900 nghìn một tháng, quẹt thẻ mua luôn chẳng đáng bao nhiêu!
KỂ: Đó là suy nghĩ khiến rất nhiều bạn trẻ dính vòng xoáy nợ tiêu dùng.

CẢNH: phòng khách | Lan, Minh
THẺ: Chậm trả thẻ tín dụng | Phí phạt + Lãi 25-35%/năm | Kép lãi theo tháng
KỂ: Chỉ cần quên đóng một kỳ tối thiểu, lãi kép bắt đầu nhảy vọt không phanh.

CẢNH: phố đêm | Lan
ĐÁ RƠI:
+ Nợ thẻ 1
KỂ: Lấy thẻ này trả thẻ kia.
+ Nợ thẻ 2
KỂ: Điểm tín dụng tụt dốc không phanh.

CẢNH: quán trà đá | Lan, Minh
Minh (ấm áp): Chốt nguyên tắc này: chưa đủ tiền mặt thì đừng quẹt thẻ mua đồ xa xỉ.
KỂ: Sống giản dị nửa năm, cô cắt đứt hoàn toàn khoản nợ cũ.

KẾT: Thẻ là công cụ, | đừng để thành xiềng xích, | bạn dùng thẻ thế nào?`,
  },
  {
    id: 'st_cafe_shop',
    name: 'Vỡ mộng mở quán cà phê đầu tiên (4 cảnh)',
    category: 'Kinh doanh thực chiến',
    engine: 'ke_chuyen',
    music: 'tram_lang',
    description: 'Quán cà phê → Bếp quán → Phòng họp → Phố Việt Nam',
    script: `TÊN: Bài học 300 triệu từ quán cà phê đầu tiên
NHẠC: tram_lang

CẢNH: quán cà phê hiện đại | Bảo, Linh
Bảo (cười): Trang trí thật đẹp kiểu Hàn, kiểu gì khách cũng xếp hàng kín bàn!
KỂ: Ba tháng sau khai trương, nụ cười của Bảo biến mất hoàn toàn.

CẢNH: bếp quán | Bảo
HÓA ĐƠN: Chi phí cố định tháng | ghi chú: đau đầu
+ Thuê mặt bằng = -35 triệu
+ Nhân sự = -28 triệu
+ Điện nước hao hụt = -12 triệu
+ Còn lại = -75 triệu
KỂ: Chưa bán được ly nào đã mất đứt 75 triệu tiền mở cửa.

CẢNH: phòng họp | Bảo, Linh
BẬC THANG: Cách cứu lại mô hình
+ Cắt menu cồng kềnh
+ Đẩy bán mang đi online
+ Chăm khách quen quay lại
KỂ: Đẹp thôi chưa đủ, đồ uống ổn định và dòng tiền dương mới giúp quán sống.

CẢNH: phố việt nam | Bảo
KỂ: Từ quán nhỏ gọn gàng thứ hai, Bảo bắt đầu thu hồi vốn sau bảy tháng.

KẾT: Kinh doanh bằng số liệu, | không bằng cảm xúc, | bạn đồng ý không?`,
  },
  {
    id: 'st_health_burnout',
    name: 'Cú sốc sức khỏe ở tuổi 28 (4 cảnh)',
    category: 'Sức khỏe & Đời sống',
    engine: 'ke_chuyen',
    music: 'tram_lang',
    description: 'Văn phòng đêm → Bệnh viện → Công viên → Nhà hàng sang',
    script: `TÊN: Kiếm tiền quên ngủ và cú tát tuổi 28
NHẠC: tram_lang

CẢNH: văn phòng hiện đại | Tuấn
KỂ: Tuổi 28, tôi tự hào vì ngày làm 14 tiếng, ăn mì lúc nửa đêm.
[Tuấn: ôm đầu]
KỂ: Cho tới một sáng thức dậy trước màn hình, mắt tối sầm lại.

CẢNH: bệnh viện | Tuấn, Bác sĩ
Bác sĩ (lo): Huyết áp cao, men gan tăng vọt, cậu cần dừng lại nghỉ ngay.
THẺ: Cái giá của kiệt sức | Viện phí cả năm tích lũy | Không ai làm thay được
KỂ: Nằm trên giường bệnh mới thấy mọi dự án gấp đều vẫn chạy khi vắng mình.

CẢNH: công viên | Tuấn
KỂ: Từ ngày ra viện, tôi đặt báo thức 11 giờ đêm đi ngủ thay vì báo thức làm việc.

CẢNH: nhà hàng sang | Tuấn, Mẹ
Mẹ (ấm áp): Khỏe mạnh là có tất cả con ạ.
KỂ: Làm việc thông minh hơn không phải để cày kiệt sức, mà để sống tốt hơn.

KẾT: Sức khỏe là số 1, | tiền là những số 0, | tối nay đừng thức khuya nhé!`,
  },
  {
    id: 'st_airport_dream',
    name: 'Đêm cuối trước giờ ra sân bay (4 cảnh)',
    category: 'Du học & Hành trình',
    engine: 'ke_chuyen',
    music: 'nhe_nhang',
    description: 'Phòng khách → Sân bay → Phố đêm Đài Loan → Sân trường hoa anh đào',
    script: `TÊN: Câu nói của mẹ trước giờ bay
NHẠC: nhe_nhang

CẢNH: phòng khách | Nam, Mẹ
Mẹ (ấm áp): Mẹ gói thêm hai hộp muối vừng, sang đấy chịu khó nấu ăn con nhé.
Nam (cười): Con lớn rồi mà mẹ cứ lo như trẻ con ấy.

CẢNH: sân bay | Nam, Mẹ
KỂ: Lúc bước qua cửa an ninh, quay lại thấy mẹ vẫn đứng vẫy tay mãi.

CẢNH: phố đêm đài loan | Nam
KỂ: Đêm đầu tiên ở xứ người, ăn bát mì bò nóng mà tự nhiên cay sống mũi.
NGÃ RẼ: Thu mình ngại ngùng | Mở lòng học hỏi
KỂ: Tôi tự nhủ đã đi xa thế này thì phải sống thật rực rỡ.

CẢNH: sân trường hoa anh đào | Nam
KỂ: Hai năm sau, tôi tự tin dẫn bố mẹ đi ngắm hoa dưới bầu trời mùa xuân.

KẾT: Đi xa để trưởng thành, | nhớ về nhà khi mỏi mệt, | bạn từng xa nhà chưa?`,
  },
  {
    id: 'st_two_paths',
    name: 'Hai người bạn, hai lựa chọn (4 cảnh)',
    category: 'Tư duy phát triển',
    engine: 'ke_chuyen',
    music: 'nhe_nhang',
    description: 'Quán trà đá → Sân khấu → Thư viện → Bãi biển hoàng hôn',
    script: `TÊN: Hai người bạn ra trường cùng xuất phát điểm
NHẠC: nhe_nhang

CẢNH: quán trà đá | An, Bình
An (cười): Ra trường rồi, tối về cày game nghỉ ngơi cho sướng!
Bình (ấm áp): Tao định học thêm kỹ năng mỗi tối một tiếng thôi.

CẢNH: thư viện | Bình
BẢNG: Lãi kép của thói quen
+ 1 giờ/ngày = 365 giờ/năm
+ Tích lũy 3 năm = Hơn 1.000 giờ
KỂ: Một giờ mỗi ngày nghe rất nhỏ, nên đa số mọi người bỏ qua.

CẢNH: sân khấu diễn thuyết | Bình
KỂ: Ba năm sau, Bình đứng thuyết trình dự án mới với mức lương gấp ba.

CẢNH: bãi biển hoàng hôn | An, Bình
An (cười): May tao tỉnh sớm, bắt đầu lại cùng mày luôn từ tuần này!

KẾT: Khác biệt không ở ngày một, | mà ở 1.000 ngày lặp lại.`,
  },
];

// ================= 8 MẪU PHIM KỊCH TÍNH (8 ĐỀ TÀI KHÁC BIỆT) =================
export const DRAMA_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'dr_ai_launch',
    name: 'Thương chiến AI & buổi ra mắt keynote',
    category: 'Công nghệ',
    engine: 'kich_tinh',
    music: 'kich_tinh',
    description: 'CEO Công nghệ vs Đối thủ ngay trước giờ lên sóng Keynote',
    script: `TÊN: Đêm trước giờ ra mắt siêu AI
NHẠC: kich_tinh
VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin; Hùng = Chuyên gia tài chính

CẢNH: phòng họp công ty
CÓ: Khôi (lạnh), Hùng (lo)
Hùng (lo): Sếp ơi, đối thủ vừa tung bản nhái giống hệt, cổ phiếu đang rung lắc!
Khôi (vênh): Họ chỉ chép được lớp vỏ. Toàn bộ lõi thuật toán mới nằm trong buổi ra mắt tối nay.

CẢNH: sân khấu diễn thuyết
CÓ: Linh (cười), Khôi (lạnh)
Linh (cười): Chào mừng quý vị đến với sự kiện công nghệ lớn nhất năm!
Khôi (cười, chỉ tay): Từ hôm nay, bất kỳ ai cũng tạo được video chuẩn studio chỉ bằng vài dòng chữ!
KỂ: Cả hội trường vỡ òa. Đối thủ hoàn toàn đứng hình.

KẾT: Làm chủ công nghệ | Dẫn đầu xu hướng`,
  },
  {
    id: 'dr_market_crash',
    name: 'Sàn giao dịch & cú đảo chiều phút chót',
    category: 'Tài chính',
    engine: 'kich_tinh',
    music: 'kich_tinh',
    description: 'Chuyên gia tài chính đối đầu áp lực bán tháo',
    script: `TÊN: 5 phút cuối trên sàn giao dịch
NHẠC: kich_tinh
VAI: Minh = Chuyên gia tài chính; Bảo = Thiếu gia ăn chơi; Tuấn = Trợ lý

CẢNH: sàn giao dịch
CÓ: Minh (lạnh), Bảo (cười), Tuấn (lo)
Bảo (vênh): Đỏ rực hết rồi kìa! Cắt lỗ đi không mất sạch bây giờ!
Tuấn (lo): Đám đông đang bán tháo dữ dội lắm anh Minh ơi!
Minh (lạnh): Thị trường hoảng loạn chính là lúc giá trị thật bị bán rẻ nhất. Mua vào!
KỂ: Năm phút sau, báo cáo lợi nhuận công bố. Đường biểu đồ dựng thẳng đứng màu xanh!
Bảo (sốc): Không thể nào! Sao anh biết trước được?
Minh (cười): Kỷ luật không bao giờ phản bội người hiểu dữ liệu.

KẾT: Bình tĩnh giữa tâm bão | Cơ hội luôn chờ người tỉnh táo`,
  },
  {
    id: 'dr_ceo_comeback',
    name: 'Nữ tổng tài lột xác tại đại tiệc',
    category: 'Tổng tài',
    engine: 'kich_tinh',
    music: 'kich_tinh',
    description: 'Plot twist kinh điển tại sảnh tiệc sang trọng',
    script: `TÊN: Vị khách không ngờ tới ở sảnh tiệc
NHẠC: kich_tinh
VAI: Hạ = Nữ chính nghèo; Mai = Nữ phụ trà xanh; Phong = Tổng tài

CẢNH: sảnh tiệc sang trọng
CÓ: Mai (vênh), Hạ (thuong)
Mai (cười, chỉ tay): Ở đây toàn doanh nhân lớn, cô nhân viên cũ tới đây làm gì?
Hạ (lạnh): Tôi đến ký hợp đồng tài trợ năm trăm tỷ cho buổi tiệc này.
VÀO: Phong
Phong (cúi chào): Chào mừng Chủ tịch Hạ đã tới dự!
Mai (sốc, ôm đầu): Chủ... Chủ tịch á?!
KỂ: Cả hội trường lặng đi ba giây, rồi tiếng vỗ tay vang lên không ngớt.

KẾT: Đừng bao giờ khinh thường | người đang im lặng nỗ lực`,
  },
  {
    id: 'dr_palace',
    name: 'Tiểu thư xuyên không đối đáp trên triều',
    category: 'Cổ trang',
    engine: 'kich_tinh',
    music: 'kich_tinh',
    description: 'Mang tư duy kinh doanh hiện đại về đại điện hoàng cung',
    script: `TÊN: Tiểu thư hiện đại mở chợ đêm hoàng cung
NHẠC: kich_tinh
VAI: Vua = Hoàng đế; Lan = Tiểu thư xuyên không; Phi = Quý phi độc ác

CẢNH: đại điện hoàng cung
CÓ: Vua (lạnh), Phi (gian), Lan (cuoi)
Phi (giận, chỉ tay): Hoàng thượng! Nàng ta dám đề xuất mở buôn bán ban đêm, thật phá lệ!
Lan (cúi chào): Tâu Hoàng thượng, thần thiếp xin ba ngày để ngân khố tăng gấp đôi!
KỂ: Ba đêm sau, đèn lồng thắp sáng kín phố cổ, thương nhân khắp nơi kéo về tấp nập.
Vua (cười): Hay! Từ nay giao toàn bộ thương hội cho nàng quản lý!
Phi (sốc): Tại sao chuyện này lại thành công chứ?!

KẾT: Tư duy mới | Phá vỡ mọi giới hạn`,
  },
  {
    id: 'dr_doctor_vip',
    name: 'Thần y cứu mạng trong phòng VIP',
    category: 'Y khoa & Kịch tính',
    engine: 'kich_tinh',
    music: 'tram_lang',
    description: 'Pha lội ngược dòng giữa phòng bệnh viện VIP',
    script: `TÊN: Mười phút sinh tử ở phòng VIP
NHẠC: tram_lang
VAI: Lâm = Thần y xuống núi; Bác = Bác sĩ; Chủ = Lão gia chủ tịch

CẢNH: phòng bệnh VIP
CÓ: Bác (lo), Chủ (nằm), Lâm (lanh)
Bác (lo): Thiết bị hiện đại nhất cũng không tìm ra nguyên nhân, chúng tôi bó tay rồi!
Lâm (lạnh): Tránh ra cho tôi. Chỉ cần đúng một châm cứu giải huyệt.
Bác (giận): Cậu dựa vào đâu mà dám thử?
KỂ: Chưa đầy ba phút, nhịp tim trên màn hình bỗng đều đặn trở lại.
Chủ (cuoi): Chàng trai, từ hôm nay cậu là ân nhân của cả tập đoàn này!

KẾT: Tài năng thật sự | Luôn lên tiếng đúng lúc`,
  },
  {
    id: 'dr_lawyer',
    name: 'Luật sư lật kèo hợp đồng 10 tỷ',
    category: 'Pháp lý & Đàm phán',
    engine: 'kich_tinh',
    music: 'cong_nghe',
    description: 'Màn bóc tách điều khoản ẩn đầy thuyết phục',
    script: `TÊN: Dòng chữ nhỏ cứu công ty 10 tỷ
NHẠC: cong_nghe
VAI: Đức = Luật sư; Sếp = CEO Công nghệ; Đối = Đại ca xã hội

CẢNH: phòng họp công ty
CÓ: Đối (vênh), Sếp (lo), Đức (lanh)
Đối (cười): Ký rồi thì phải đền mười tỷ theo điều khoản sáu đi!
Đức (chỉ tay): Xin mời ông đọc kỹ phụ lục ba, dòng cuối cùng. Ông mới là bên vi phạm trước!
Đối (sốc): Không thể nào! Ai soi được dòng nhỏ xíu đó?
Sếp (cười): Không bao giờ tiết kiệm tiền thuê luật sư giỏi!

KẾT: Hiểu luật | Bảo vệ thành quả của bạn`,
  },
  {
    id: 'dr_chef_stream',
    name: 'Đầu bếp trưởng thách đấu Streamer ẩm thực',
    category: 'Ẩm thực & Đời sống',
    engine: 'kich_tinh',
    music: 'tuoi_sang',
    description: 'Màn review trực tiếp đầy bất ngờ và hài hước',
    script: `TÊN: Bát mì 35 nghìn khiến streamer nín lặng
NHẠC: tuoi_sang
VAI: Tùng = Đầu bếp trưởng; Vy = Streamer / Reviewer

CẢNH: studio quay phim
CÓ: Vy (vênh), Tùng (cuoi)
Vy (cười): Quán nhỏ thế này mà dám tự tin gọi là nước dùng chuẩn vị á? Để mình review thật cho khán giả nhé!
Tùng (ấm áp): Cháu cứ ăn thử một thìa nước dùng trước đã.
KỂ: Vy nếm một thìa, đôi mắt bỗng mở to không nói nên lời.
Vy (sốc): Mọi người ơi... đây là bát mì ngon nhất mình từng ăn trong năm nay!
Tùng (cười): Ninh xương mười sáu tiếng, chẳng cần chiêu trò gì đâu cháu.

KẾT: Chất lượng thật | Là cách quảng cáo mạnh nhất`,
  },
  {
    id: 'dr_gym_mono',
    name: 'Một người kể: Hành trình vượt ngưỡng',
    category: 'Động lực (1 người kể)',
    engine: 'kich_tinh',
    music: 'hao_hung',
    description: 'Phong cách kể chuyện dồn dập giữ chân người xem',
    script: `TÊN: Sáu giờ sáng thay đổi cả năm
KIỂU: một người kể
NHẠC: hao_hung
VAI: Hùng = HLV Gym

CẢNH: văn phòng hiện đại
KỂ: Năm ngoái tôi luôn thức đến hai giờ sáng rồi dậy trong mệt mỏi. | Hùng (lo)
KỂ: Cả ngày trôi qua chỉ để chạy theo hạn chót không bao giờ hết. | Hùng (ôm đầu)

CẢNH: sân khấu diễn thuyết
KỂ: Cho tới khi tôi thử dậy sớm hơn đúng sáu mươi phút mỗi sáng. | NỔI BẬT: Hùng (cười)
KỂ: Không điện thoại, không tin nhắn, chỉ tập luyện và đọc sách. | Hùng (chỉ tay)
KỂ: Ba tháng sau, mọi thứ từ sức khỏe tới công việc đều đổi hướng hoàn toàn. | Hùng (cười)

KẾT: Thay đổi buổi sáng | Thay đổi cả năm`,
  },
];

// ================= 10 PRESET ANIME 3D ĐA CẢNH (MỖI PRESET 3–4 CẢNH 3D KHÁC NHAU) =================
export const ANIME_3D_PRESETS: Anime3DPreset[] = [
  {
    id: 'an_ai_promo',
    name: 'Intro Thương hiệu AI & Studio (3 cảnh)',
    category: 'Công nghệ & AI',
    music: 'cong_nghe',
    description: 'Văn phòng AI → Phòng Livestream → Sân khấu Keynote',
    shots: [
      { scene: 'van_phong_ai', buoi: 'nhaSang', camera: 'zoom_in', character: 'nam', seconds: 4, title: 'AI VIDEO STUDIO', sub: 'Tạo video chuẩn thương mại' },
      { scene: 'phong_livestream_3d', buoi: 'nha', camera: 'pan', character: 'nam', seconds: 4, title: 'Đa Engine 2D & 3D', sub: 'WebGL2 chạy ngay trên web' },
      { scene: 'san_khau_anh_sang', buoi: 'nha', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Bứt Phá Nội Dung', sub: 'Sẵn sàng thương mại hóa' },
    ],
  },
  {
    id: 'an_lifestyle_day',
    name: 'Một ngày làm việc sáng tạo (3 cảnh)',
    category: 'Lifestyle',
    music: 'tuoi_sang',
    description: 'Quán cà phê → Công viên hoa anh đào → Sân thượng đêm',
    shots: [
      { scene: 'quan_cafe_chill', buoi: 'sang', camera: 'pan', character: 'nam', seconds: 4, title: '7:00 Sáng Cà Phê', sub: 'Khởi đầu ngày mới tràn ý tưởng' },
      { scene: 'cong_vien_anh_dao', buoi: 'chieu', camera: 'orbit', character: 'nam', seconds: 4, title: 'Giữ Năng Lượng Xanh', sub: 'Dạo bước dưới tán anh đào' },
      { scene: 'san_thuong_thanh_pho', buoi: 'dem', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Đêm Thành Phố Sáng Đèn', sub: 'Nhìn lại thành quả hôm nay' },
    ],
  },
  {
    id: 'an_travel_summer',
    name: 'Du lịch & Khám phá mùa hè (3 cảnh)',
    category: 'Du lịch',
    music: 'hao_hung',
    description: 'Sân bay → Máy bay → Bãi biển nhiệt đới',
    shots: [
      { scene: 'san_bay', buoi: 'nhaSang', camera: 'zoom_in', character: 'nam_balo', seconds: 4, title: 'Xách Balo Lên Đi', sub: 'Chuyến hành trình mới bắt đầu' },
      { scene: 'may_bay', buoi: 'nhaSang', camera: 'pan', character: 'none', seconds: 3.5, title: 'Chạm Mây Trời', sub: 'Khám phá những vùng đất mới' },
      { scene: 'bai_bien_nang', buoi: 'chieu', camera: 'orbit', character: 'nam', seconds: 4.5, title: 'Biển Hoàng Hôn', sub: 'Kỷ niệm không thể quên' },
    ],
  },
  {
    id: 'an_fairy_tale',
    name: 'Mở đầu truyện Cổ Tích huyền ảo (4 cảnh)',
    category: 'Cổ tích',
    music: 'tram_lang',
    description: 'Làng cổ cây đa → Rừng thần → Hang kho báu → Núi tiên',
    shots: [
      { scene: 'lang_da', buoi: 'chieu', camera: 'pan', character: 'nam', seconds: 3.5, title: 'Ngày Xửa Ngày Xưa', sub: 'Tại một ngôi làng cổ bình yên' },
      { scene: 'rung_than', buoi: 'dem', camera: 'zoom_in', character: 'nam', seconds: 3.5, title: 'Khu Rừng Đêm Trăng', sub: 'Những ánh đom đóm dẫn lối' },
      { scene: 'hang_kho_bau', buoi: 'nha', camera: 'orbit', character: 'none', seconds: 3.5, title: 'Kho Báu Bí Ẩn', sub: 'Phía sau vách đá nghìn năm' },
      { scene: 'nui_tien', buoi: 'chieu', camera: 'zoom_out', character: 'nam', seconds: 3.5, title: 'Núi Tiên Trên Mây', sub: 'Hành trình kỳ diệu bắt đầu' },
    ],
  },
  {
    id: 'an_study_journey',
    name: 'Hành trình Du học 4 chặng (4 cảnh)',
    category: 'Giáo dục',
    music: 'nhe_nhang',
    description: 'Sân nhà quê → Sân bay → Lớp học → Cổng trường đại học',
    shots: [
      { scene: 'san_nha_que', buoi: 'chieu', camera: 'zoom_in', character: 'me', seconds: 3.5, title: 'Lời Dặn Của Mẹ', sub: 'Bước đầu rời quê nhà' },
      { scene: 'san_bay', buoi: 'nhaSang', camera: 'pan', character: 'nam_balo', seconds: 3.5, title: 'Ngày Cất Cánh', sub: 'Mang theo ước mơ lớn' },
      { scene: 'lop_hoc', buoi: 'nhaSang', camera: 'zoom_in', character: 'nam', seconds: 3.5, title: 'Những Giờ Học Mới', sub: 'Nỗ lực mỗi ngày một chút' },
      { scene: 'cong_truong', buoi: 'sang', camera: 'zoom_out', character: 'nam', seconds: 3.5, title: 'Tương Lai Rộng Mở', sub: 'Tự tin bước ra thế giới' },
    ],
  },
  {
    id: 'an_knowledge',
    name: 'Kể chuyện Tri thức & Đọc sách (3 cảnh)',
    category: 'Tri thức',
    music: 'nhe_nhang',
    description: 'Thư viện cổ điển → Quán cà phê → Văn phòng AI',
    shots: [
      { scene: 'thu_vien_co_dien', buoi: 'nhaSang', camera: 'pan', character: 'nam', seconds: 4, title: 'Sức Mạnh Tri Thức', sub: 'Mỗi trang sách mở một góc nhìn' },
      { scene: 'quan_cafe_chill', buoi: 'chieu', camera: 'zoom_in', character: 'nam', seconds: 4, title: 'Ghi Chép & Thực Hành', sub: 'Biến kiến thức thành kỹ năng' },
      { scene: 'van_phong_ai', buoi: 'dem', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Xây Dựng Sự Nghiệp', sub: 'Đi xa bằng nền tảng vững' },
    ],
  },
  {
    id: 'an_royal_epic',
    name: 'Sử thi Cung Đình & Thủy Cung (3 cảnh)',
    category: 'Cổ tích',
    music: 'kich_tinh',
    description: 'Sân rồng → Cung vua ngai vàng → Thủy cung kỳ ảo',
    shots: [
      { scene: 'san_rong', buoi: 'chieu', camera: 'zoom_in', character: 'none', seconds: 4, title: 'Hoàng Thành Uy Nghi', sub: 'Ánh chiều buông xuống sân rồng' },
      { scene: 'cung_vua', buoi: 'nha', camera: 'pan', character: 'none', seconds: 4, title: 'Bên Trong Đại Điện', sub: 'Quyết định thay đổi vương triều' },
      { scene: 'thuy_cung', buoi: 'sang', camera: 'orbit', character: 'none', seconds: 4, title: 'Bí Mật Dưới Đáy Biển', sub: 'Vương quốc ngọc bích lung linh' },
    ],
  },
  {
    id: 'an_keynote_pitch',
    name: 'Trailer Sự kiện & Hội thảo (3 cảnh)',
    category: 'Sự kiện',
    music: 'hao_hung',
    description: 'Sân thượng đêm → Sân khấu Keynote → Văn phòng Startup',
    shots: [
      { scene: 'san_thuong_thanh_pho', buoi: 'dem', camera: 'pan', character: 'none', seconds: 3.5, title: 'Đếm Ngược Giờ G', sub: 'Hội nghị công nghệ 2026' },
      { scene: 'san_khau_anh_sang', buoi: 'nha', camera: 'zoom_in', character: 'nam', seconds: 4.5, title: 'KEYNOTE 2026', sub: 'Quy tụ chuyên gia hàng đầu' },
      { scene: 'van_phong_ai', buoi: 'nhaSang', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Đăng Ký Tham Dự', sub: 'Đừng bỏ lỡ xu hướng mới' },
    ],
  },
  {
    id: 'an_taiwan_night',
    name: 'Đêm phố cổ & ẩm thực (3 cảnh)',
    category: 'Văn hóa & Ẩm thực',
    music: 'tuoi_sang',
    description: 'Ga tàu điện → Phố đêm Đài Loan → Cửa hàng tiện lợi',
    shots: [
      { scene: 'ga_tau', buoi: 'nhaSang', camera: 'pan', character: 'nam_balo', seconds: 3.5, title: 'Chuyến Tàu Chiều', sub: 'Hướng về khu phố sầm uất' },
      { scene: 'pho_dem', buoi: 'dem', camera: 'zoom_in', character: 'nam', seconds: 4.5, title: 'Phố Đêm Lung Linh', sub: 'Đèn lồng và hương ẩm thực' },
      { scene: 'cua_hang', buoi: 'nhaSang', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Góc Nhỏ Thân Quen', sub: 'Trạm dừng chân lúc đêm muộn' },
    ],
  },
  {
    id: 'an_peace_home',
    name: 'Chuyện quê bình yên (3 cảnh)',
    category: 'Cảm xúc',
    music: 'nhe_nhang',
    description: 'Ao sen buổi sớm → Bến sông chiều → Trong nhà mâm cơm',
    shots: [
      { scene: 'ao_sen', buoi: 'sang', camera: 'pan', character: 'none', seconds: 4, title: 'Bình Minh Trên Ao Sen', sub: 'Hương quê thoảng trong gió' },
      { scene: 'ben_song', buoi: 'chieu', camera: 'orbit', character: 'nam', seconds: 4, title: 'Bến Sông Tuổi Thơ', sub: 'Ký ức chẳng thể nào phai' },
      { scene: 'nha_que_trong', buoi: 'nha', camera: 'zoom_in', character: 'me', seconds: 4, title: 'Mâm Cơm Gia Đình', sub: 'Nơi ấm áp nhất trên đời' },
    ],
  },
];

// ================= TRÌNH SINH KỊCH BẢN ĐA CẢNH SÁNG TẠO (KHÔNG TRÙNG CẢNH) =================
const NICHE_SCENES: Record<string, { label: string; music: string; scenes: string[]; roles: string[] }> = {
  cong_nghe: {
    label: 'Công nghệ & AI',
    music: 'cong_nghe',
    scenes: ['văn phòng hiện đại', 'phòng lab ai', 'studio quay phim', 'phòng họp', 'sân khấu diễn thuyết', 'thành phố tương lai', 'trường quay thời sự', 'quán cà phê hiện đại'],
    roles: ['Minh', 'Lan'],
  },
  tai_chinh: {
    label: 'Tài chính & Đầu tư',
    music: 'tram_lang',
    scenes: ['sàn giao dịch', 'quán cà phê hiện đại', 'phòng họp', 'căn hộ penthouse', 'showroom ô tô', 'tòa án', 'văn phòng hiện đại'],
    roles: ['Hùng', 'An'],
  },
  marketing: {
    label: 'Marketing & Bán hàng',
    music: 'hao_hung',
    scenes: ['phòng livestream', 'studio quay phim', 'cửa hàng thời trang', 'showroom ô tô', 'sân khấu diễn thuyết', 'trường quay thời sự', 'văn phòng hiện đại'],
    roles: ['Mai', 'Tuấn'],
  },
  suc_khoe: {
    label: 'Sức khỏe & Kỷ luật',
    music: 'tuoi_sang',
    scenes: ['phòng gym', 'sân vận động', 'phòng khám nha khoa', 'rừng thông đà lạt', 'bãi biển hoàng hôn', 'công viên', 'nhà hàng sang'],
    roles: ['Nam', 'Vy'],
  },
  doi_song: {
    label: 'Đời sống & Tư duy',
    music: 'nhe_nhang',
    scenes: ['nhà sách hiện đại', 'phòng thu âm', 'rừng thông đà lạt', 'căn hộ penthouse', 'bãi biển hoàng hôn', 'quán trà đá', 'phố việt nam'],
    roles: ['Khoa', 'Bình'],
  },
};

export function generateCreativeStoryScript(
  topic: string,
  nicheKey: string,
  angle: 'story' | 'compare' | 'warning' | 'howto',
  sceneCount = 4
): string {
  const niche = NICHE_SCENES[nicheKey] || NICHE_SCENES.cong_nghe;
  const cleanTopic = (topic || 'Bí mật tăng trưởng đột phá').trim();
  const [r1, r2] = niche.roles;
  // shuffle scenes without repetition
  const pool = [...niche.scenes].sort(() => Math.random() - 0.5).slice(0, Math.max(3, Math.min(6, sceneCount)));

  const lines: string[] = [
    `TÊN: ${cleanTopic}`,
    `NHẠC: ${niche.music}`,
    '',
    `CẢNH: ${pool[0]} | ${r1}, ${r2}`,
  ];

  if (angle === 'warning') {
    lines.push(
      `[${r1}: lo]`,
      `${r1} (lo): Rất nhiều người đang mắc sai lầm nghiêm trọng với "${cleanTopic}".`,
      `${r2} (cười): Đúng vậy, cứ làm theo thói quen cũ là mất cả thời gian lẫn tiền bạc.`,
    );
  } else if (angle === 'compare') {
    lines.push(
      `${r1} (cười): Tại sao cùng làm "${cleanTopic}" mà người bứt phá, kẻ dậm chân tại chỗ?`,
      `${r2} (ấm áp): Nhìn ngay bảng so sánh này là thấy sự khác biệt.`,
    );
  } else if (angle === 'howto') {
    lines.push(
      `${r1} (cười): Hôm nay mình tóm tắt nhanh "${cleanTopic}" cực dễ áp dụng ngay.`,
      `${r2} (ngạc nhiên): Thật không? Đi từng bước một nhé!`,
    );
  } else {
    lines.push(
      `[${r1}: lo]`,
      `KỂ: Trước đây, tôi từng loay hoay suốt nhiều tháng vì "${cleanTopic}".`,
      `${r2} (ấm áp): Bình tĩnh nhìn lại dữ liệu thật, mọi thứ sẽ sáng tỏ.`,
    );
  }

  for (let i = 1; i < pool.length; i++) {
    lines.push('', `CẢNH: ${pool[i]} | ${i % 2 === 1 ? r1 : `${r1}, ${r2}`}`);
    if (i === 1) {
      if (angle === 'compare') {
        lines.push(
          `SO SÁNH: Cách cũ | Cách tối ưu`,
          `+ Làm thủ công chậm | Tự động & chuẩn hóa`,
          `+ Không đo lường | Theo dõi bằng số liệu`,
          `KỂ: Đổi cách tiếp cận một chút, hiệu quả khác biệt hoàn toàn.`,
        );
      } else if (angle === 'warning') {
        lines.push(
          `THẺ: Sai lầm phổ biến | Tốn thời gian | Giảm hiệu suất | Mất cơ hội`,
          `KỂ: Đa số thất bại vì bỏ qua bước kiểm chứng ngay từ đầu.`,
        );
      } else {
        lines.push(
          `BẢNG: 3 điểm mấu chốt`,
          `+ Xác định mục tiêu = Rõ ràng`,
          `+ Triển khai thử = Trong 7 ngày`,
          `+ Tối ưu liên tục = Tăng trưởng đều`,
          `KỂ: Chỉ cần tập trung đúng ba cột mốc này là đủ khác biệt.`,
        );
      }
    } else if (i === 2) {
      lines.push(
        `NGÃ RẼ: Làm kiểu cũ | Nâng cấp tư duy`,
        `KỂ: Khi đứng trước ngã rẽ, quyết định nhỏ hôm nay tạo nên kết quả ngày mai.`,
      );
    } else if (i === 3) {
      lines.push(
        `BẬC THANG: Lộ trình áp dụng`,
        `+ Bước 1: Bắt đầu từ bản nhỏ`,
        `+ Bước 2: Đo phản hồi thật`,
        `+ Bước 3: Nhân rộng tự động`,
        `KỂ: Đi đúng thứ tự, bạn sẽ tiết kiệm rất nhiều công sức.`,
      );
    } else {
      lines.push(
        `DANH SÁCH: Ghi nhớ nhanh`,
        `+ Kiên trì đủ lâu để thấy kết quả`,
        `+ Luôn cập nhật công cụ và số liệu mới`,
        `KỂ: Mỗi bước tiến đều xứng đáng được ghi nhận.`,
      );
    }
  }

  lines.push('', `KẾT: Hiểu đúng bản chất, | hành động ngay hôm nay, | bạn nghĩ sao về "${cleanTopic}"?`);
  return lines.join('\n');
}

// ================= DANH MỤC BỐI CẢNH & NHÂN VẬT =================
export const STORY_SCENES_CATALOG = [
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
  { id: 'truong_quay_thoi_su', label: 'Trường quay thời sự / Bản tin', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'toa_an', label: 'Tòa án / Pháp đình', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'phong_kham_nha_khoa', label: 'Phòng khám / Nha khoa', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'showroom_oto', label: 'Showroom Ô tô / Xe sang', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'khu_du_lich_nui', label: 'Rừng thông / Đà Lạt', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'san_bong_da', label: 'Sân vận động / Thể thao', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'nha_sach_hien_dai', label: 'Nhà sách / Không gian đọc', group: 'Đời sống & Du lịch', isNew: true },
  { id: 'phong_nhac', label: 'Phòng thu âm / Âm nhạc', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'khu_cong_nghe_cao', label: 'Thành phố tương lai / Smart City', group: 'Thương mại & Công nghệ', isNew: true },
  { id: 'can_ho_penthouse', label: 'Căn hộ Penthouse sang trọng', group: 'Đời sống & Du lịch', isNew: true },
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
  { id: 'cong_vien', label: 'Công viên', group: 'Đời sống & Du lịch' },
  { id: 'thu_vien', label: 'Thư viện', group: 'Du học & Quốc tế' },
  { id: 'bep_quan', label: 'Bếp quán ăn', group: 'Gia đình & Đời sống' },
  { id: 'benh_vien', label: 'Bệnh viện', group: 'Khác' },
  { id: 'san_khau', label: 'Sân khấu tối ẩn dụ', group: 'Khác' },
];

export const STORY_BLOCKS = [
  { label: 'BẢNG số liệu', snippet: '\nBẢNG: Tiêu đề bảng\n+ Mục một = 10 triệu\n+ Mục hai = 5 triệu\nKỂ: Nhìn vào bảng này là thấy ngay.\n' },
  { label: 'SO SÁNH', snippet: '\nSO SÁNH: Cách cũ | Cách mới\n+ Mất 3 giờ | Mất 5 phút\n+ Tốn chi phí | Tự động hóa\nKỂ: Chênh lệch là rất rõ ràng.\n' },
  { label: 'HÓA ĐƠN', snippet: '\nHÓA ĐƠN: Chi tiêu tháng này | ghi chú: thực tế\n+ Thu nhập = +15 triệu\n+ Tiền nhà = -4 triệu\n+ Ăn uống = -5 triệu\n+ Còn lại = 6 triệu\nKỂ: Nhìn tờ hóa đơn mới giật mình.\n' },
  { label: 'THẺ cảnh báo', snippet: '\nTHẺ: Tiêu đề nổi bật | Dòng nhấn 1 | Dòng nhấn 2 | Kết luận\nKỂ: Đây là điểm quan trọng nhất cần nhớ.\n' },
  { label: 'ĐÁ RƠI', snippet: '\nĐÁ RƠI:\n+ Áp lực 1\nKỂ: Việc đầu tiên ập đến.\n+ Áp lực 2\nKỂ: Chưa xong đã tới việc thứ hai.\nHẤT ĐÁ\nKỂ: Nhưng khi bình tĩnh lại, mọi thứ đều có cách.\n' },
  { label: 'NGÃ RẼ', snippet: '\nNGÃ RẼ: Bỏ cuộc | Kiên trì\nKỂ: Đứng trước hai lựa chọn khó khăn.\n' },
  { label: 'BẬC THANG', snippet: '\nBẬC THANG: Lộ trình 3 bước\n+ Bước 1: Học nền tảng\n+ Bước 2: Thực hành\n+ Bước 3: Bứt phá\nKỂ: Cứ đi từng bước chắc chắn.\n' },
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

export const DRAMA_SAMPLE_SCRIPT = DRAMA_TEMPLATES[0].script;

export interface Anime3DScene {
  id: string;
  ten: string;
  kenh: 'hien_dai' | 'duhoc' | 'cotich';
  buoi: string[];
  color: string;
  isNew?: boolean;
}

export const ANIME_3D_SCENES: Anime3DScene[] = [
  { id: 'van_phong_ai', ten: 'Văn phòng Startup & AI', kenh: 'hien_dai', buoi: ['nhaSang', 'dem'], color: '#1d4ed8', isNew: true },
  { id: 'quan_cafe_chill', ten: 'Quán cà phê hiện đại', kenh: 'hien_dai', buoi: ['chieu', 'sang', 'dem'], color: '#b45309', isNew: true },
  { id: 'san_thuong_thanh_pho', ten: 'Sân thượng thành phố đêm', kenh: 'hien_dai', buoi: ['dem', 'chieu', 'sang'], color: '#334155', isNew: true },
  { id: 'bai_bien_nang', ten: 'Bãi biển nhiệt đới', kenh: 'hien_dai', buoi: ['chieu', 'sang', 'dem'], color: '#0284c7', isNew: true },
  { id: 'san_khau_anh_sang', ten: 'Sân khấu sự kiện Keynote', kenh: 'hien_dai', buoi: ['nha'], color: '#0c4a6e', isNew: true },
  { id: 'phong_livestream_3d', ten: 'Phòng Livestream / Creator', kenh: 'hien_dai', buoi: ['nha'], color: '#7e22ce', isNew: true },
  { id: 'thu_vien_co_dien', ten: 'Thư viện tri thức', kenh: 'hien_dai', buoi: ['nhaSang', 'nha'], color: '#713f12', isNew: true },
  { id: 'cong_vien_anh_dao', ten: 'Công viên hoa anh đào', kenh: 'hien_dai', buoi: ['sang', 'chieu', 'dem'], color: '#db2777', isNew: true },
  { id: 'truong_quay_tin_tuc', ten: 'Trường quay Tin tức / Bản tin', kenh: 'hien_dai', buoi: ['nha'], color: '#1e3a8a', isNew: true },
  { id: 'can_ho_penthouse_3d', ten: 'Căn hộ Penthouse sang trọng', kenh: 'hien_dai', buoi: ['dem', 'chieu'], color: '#0f172a', isNew: true },
  { id: 'showroom_cong_nghe', ten: 'Showroom Công nghệ', kenh: 'hien_dai', buoi: ['nhaSang'], color: '#0369a1', isNew: true },
  { id: 'rung_thong_da_lat', ten: 'Rừng thông Đà Lạt sương mù', kenh: 'hien_dai', buoi: ['sang', 'chieu', 'dem'], color: '#14532d', isNew: true },
  { id: 'phong_gym_3d', ten: 'Phòng Gym & Fitness 3D', kenh: 'hien_dai', buoi: ['nha'], color: '#b91c1c', isNew: true },
  { id: 'nha_hang_nhat', ten: 'Nhà hàng Nhật ấm cúng', kenh: 'hien_dai', buoi: ['nha'], color: '#7f1d1d', isNew: true },
  { id: 'dai_lo_tuong_lai', ten: 'Đại lộ Tương lai Cyberpunk', kenh: 'hien_dai', buoi: ['dem'], color: '#ec4899', isNew: true },
  { id: 'phong_hop_vip_3d', ten: 'Phòng họp Hội đồng VIP', kenh: 'hien_dai', buoi: ['nhaSang'], color: '#334155', isNew: true },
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
