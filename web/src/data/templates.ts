import {
  DRAMA_SCENES_ALL,
  STORY_SCENES_ALL,
  SceneTime,
} from './sceneCatalog';
import { ILLUSTRATED_SCENES } from './illustratedScenes';

export interface ScriptTemplate {
  id: string;
  name: string;
  category: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'ban_tin';
  template_id?: string;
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
  { key: 'triet_ly_dem_khuya', ten: 'Triết Lý Đêm Khuya (Nhạc nền gốc)', mo_ta: 'Nhạc nền điện ảnh sâu lắng chuẩn phong cách Triết Lý Đêm Khuya' },
  { key: 'tram_lang', ten: 'Trầm lắng (Ambient)', mo_ta: 'Cảnh báo, phân tích sâu, chuyện thật' },
  { key: 'kich_tinh', ten: 'Kịch tính (Bass & Arp)', mo_ta: 'Tổng tài, plot twist, cao trào' },
  { key: 'cong_nghe', ten: 'Công nghệ & Kinh doanh', mo_ta: 'AI, tài chính, khởi nghiệp, review' },
  { key: 'hao_hung', ten: 'Hào hứng & Truyền cảm hứng', mo_ta: 'Bán hàng, ra mắt sản phẩm, động lực' },
  { key: 'lofi_chill', ten: 'Lo-fi Chill & Cà phê', mo_ta: 'Đà Lạt, chữa lành, tâm sự nhẹ nhàng' },
  { key: 'tin_tuc', ten: 'Bản tin & Thời sự 24H', mo_ta: 'Tin nóng, thị trường, phân tích công nghệ' },
  { key: 'co_trang', ten: 'Dân gian & Truyền thống Việt', mo_ta: 'Áo dài, Hội An, quê hương, truyền thống Việt' },
  { key: 'kinh_di_bi_an', ten: 'Bí ẩn & Điều tra', mo_ta: 'Pháp lý, vạch trần, điều tra, cảnh báo' },
  { key: 'lang_man', ten: 'Lãng mạn & Cảm xúc', mo_ta: 'Gia đình, tâm lý, tình cảm, chữa lành' },
  { key: 'the_thao', ten: 'Thể thao & Bứt phá', mo_ta: 'Gym, kỷ luật, năng lượng cao' },
  { key: 'sang_trong', ten: 'Sang trọng & Lifestyle', mo_ta: 'Bất động sản, penthouse, xe sang, thời trang' },
  { key: 'hai_huoc', ten: 'Vui nhộn & Hài hước', mo_ta: 'Ẩm thực, bắt trend, đời thường dí dỏm' },
  { key: 'podcast_tam_su', ten: 'Podcast & Tâm sự', mo_ta: 'Rhodes ấm chậm, kể chuyện, góc suy ngẫm' },
  { key: 'tai_chinh_kinh_te', ten: 'Tài chính & Kinh tế', mo_ta: 'Nhịp xung điềm tĩnh, phân tích thị trường & đầu tư' },
  { key: 'chua_lanh_thien', ten: 'Chữa lành & Thiền định', mo_ta: 'Pad tĩnh lặng không trống, chuông ngũ cung thư giãn' },
  { key: 'ban_hang_chot_don', ten: 'Bán hàng & Chốt đơn', mo_ta: 'Năng lượng cao bắt tai cho promo & livestream' },
  { key: 'hanh_dong_ruot_duoi', ten: 'Hành động & Rượt đuổi', mo_ta: 'Bass 16th dồn dập hợp cao trào & lật kèo kịch tính' },
  { key: 'hoc_tap_tap_trung', ten: 'Học tập & Tập trung', mo_ta: 'Lo-fi đều nhẹ không gắt, hợp bài giảng & hướng dẫn' },
  { key: 'tat', ten: 'Tắt nhạc nền', mo_ta: 'Chỉ giữ giọng đọc và hiệu ứng âm thanh' },
];

// ================= 14 MẪU VẼ TAY (14 CHỦ ĐỀ KHÔNG TRÙNG) =================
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
    description: 'Tăng tỉ lệ xem hết cho video ngắn',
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
  {
    id: 'wb_real_estate',
    name: '5 sai lầm mua nhà lần đầu',
    category: 'Bất động sản',
    engine: 'vetay',
    music: 'cong_nghe',
    description: 'Những bẫy tài chính và pháp lý cần tránh khi mua căn hộ đầu tiên',
    script: `TIÊU ĐỀ: 5 sai lầm đắt giá khi mua nhà lần đầu
NGUỒN: Kinh nghiệm mua bán bất động sản thực tế

Mua căn hộ đầu tiên | Đừng vội đặt cọc!
Phần lớn người mua nhà lần đầu đều mất hàng trăm triệu vì 5 sai lầm này.

1. Vay quá 50% thu nhập | áp lực lãi thả nổi
Một: vay ngân hàng vượt quá nửa thu nhập tháng khiến bạn kiệt sức khi lãi suất tăng.

2. Chỉ nhìn nhà mẫu | quên kiểm tra pháp lý
Hai: nhà mẫu luôn lung linh, nhưng sổ hồng và tiến độ mới là thứ bảo vệ tiền của bạn.

3. Bỏ qua chi phí ẩn | phí quản lý, nội thất
Ba: đừng quên cộng thêm 15 phần trăm ngân sách cho sửa chữa, gửi xe và phí dịch vụ.

4. Mua theo tin đồn | thiếu hạ tầng thực
Bốn: hãy ưu tiên nơi có dân cư thật, đường sá và tiện ích đang vận hành ổn định.

5. Quên điều khoản phạt | chậm bàn giao
Năm: luôn ghi rõ mức bồi thường nếu chủ đầu tư bàn giao trễ hạn so với hợp đồng.

Kiểm tra kỹ 5 bước | An cư lâu dài
Hãy đi xem dự án cả sáng lẫn tối để đánh giá ngập nước, kẹt xe và hàng xóm xung quanh.

Bạn định mua nhà trong năm nay? | Lưu ngay @logo
Lưu lại video này để mang theo trước mỗi lần đi xem nhà nhé.`,
  },
  {
    id: 'wb_personal_brand',
    name: 'Xây thương hiệu cá nhân 30 ngày',
    category: 'Thương hiệu cá nhân',
    engine: 'vetay',
    music: 'hao_hung',
    description: 'Lộ trình từ con số 0 đến kênh chuyên gia thu hút khách hàng tự nhiên',
    script: `TIÊU ĐỀ: Xây thương hiệu cá nhân trong 30 ngày
NGUỒN: Chiến lược nội dung ngắn đa nền tảng

Không cần nổi tiếng | vẫn có khách tìm đến
Thương hiệu cá nhân không phải khoe giàu, mà là khiến khách tin bạn giải quyết được vấn đề.

1. Chọn đúng 1 ngách | phục vụ rõ 1 nhóm người
Tuần một: nói chuyện với đúng đối tượng mục tiêu thay vì làm nội dung cho tất cả mọi người.

2. Chia sẻ 80% giá trị | 20% giới thiệu dịch vụ
Tuần hai và ba: hướng dẫn mẹo thực tế, sai lầm thường gặp và câu chuyện khách hàng thật.

3. Giữ nhận diện nhất quán | lặp lại mỗi ngày
Tuần bốn: thống nhất màu sắc, giọng nói và thông điệp mở đầu để người xem nhớ ngay tới bạn.

30 ngày đều đặn | bằng 1 năm im lặng
Bắt đầu từ video đầu tiên hôm nay, sự chỉn chu sẽ tự động lớn lên theo từng tập.

Bạn đang làm trong ngành nào? | Comment nhé @logo
Để lại ngành nghề của bạn để nhận gợi ý chủ đề 7 ngày đầu tiên.`,
  },
  {
    id: 'wb_sales_story',
    name: 'Storytelling bán hàng không phản cảm',
    category: 'Bán hàng & Thuyết phục',
    engine: 'vetay',
    music: 'tuoi_sang',
    description: 'Công thức 4 bước kể chuyện chạm cảm xúc giúp tăng tỷ lệ chốt đơn',
    script: `TIÊU ĐỀ: Công thức kể chuyện bán hàng tự nhiên
NGUỒN: Kỹ thuật Storytelling cho nhà sáng tạo

Đừng rao tính năng | hãy kể câu chuyện thật
Khách hàng không thích bị ép mua, nhưng họ luôn sẵn lòng lắng nghe một câu chuyện hay.

1. Vấn đề quen thuộc | chạm đúng nỗi đau
Bước một: mở đầu bằng tình huống đời thường mà khách hàng nhìn thấy chính mình trong đó.

2. Nỗ lực thất bại | tạo sự đồng cảm
Bước hai: kể lại cách cũ tốn tiền, tốn thời gian mà vẫn không giải quyết triệt để vấn đề.

3. Bước ngoặt giải pháp | đưa sản phẩm vào tự nhiên
Bước ba: cho thấy kết quả trước và sau khi áp dụng phương pháp mới bằng con số cụ thể.

Lời kêu gọi nhẹ nhàng | chốt đơn tự nhiên
Thay vì ép mua ngay, hãy mời họ trải nghiệm thử hoặc nhắn tin nhận tư vấn miễn phí.

Lưu công thức 3 bước | áp dụng ngay hôm nay @logo
Thử viết một bài bán hàng bằng cấu trúc này và xem phản hồi của khách nhé.`,
  },
  {
    id: 'wb_leadership',
    name: '5 kỹ năng quản lý đội nhóm giỏi',
    category: 'Quản trị & Lãnh đạo',
    engine: 'vetay',
    music: 'nhe_nhang',
    description: 'Từ nhân viên giỏi trở thành quản lý được đội ngũ nể phục',
    script: `TIÊU ĐỀ: 5 thói quen của người quản lý giỏi
NGUỒN: Tư duy lãnh đạo hiện đại

Giỏi chuyên môn | chưa chắc quản lý tốt
Sai lầm lớn nhất của quản lý mới là tự làm thay hết việc của nhân viên.

1. Giao mục tiêu rõ ràng | thay vì cầm tay chỉ việc
Một: thống nhất kết quả đầu ra và thời hạn, rồi để đội ngũ chủ động tìm cách thực hiện.

2. Khen công khai | góp ý riêng tư
Hai: ghi nhận nỗ lực trước tập thể, nhưng khi cần chỉnh sửa hãy ngồi nói chuyện một kèm một.

3. Lắng nghe trước | kết luận sau
Ba: đặt câu hỏi để nhân viên tự nhận ra nguyên nhân gốc rễ của vấn đề.

4. Bảo vệ đội ngũ | chịu trách nhiệm chung
Bốn: khi dự án gặp sự cố, người lãnh đạo đứng ra nhận trách nhiệm trước rồi mới họp rút kinh nghiệm.

5. Đo lường minh bạch | phản hồi đều đặn
Năm: thiết lập lịch trao đổi ngắn mỗi tuần để gỡ vướng kịp thời và ghi nhận tiến bộ rõ ràng.

Theo bạn phẩm chất nào quan trọng nhất? @logo
Chia sẻ góc nhìn của bạn ở phần bình luận nhé.`,
  },
  // === 3 MẪU SKETCH CARDS EXPLAINER (creative/sketch-cards-explainer) ===
  {
    id: 'sk_brain_dopamine',
    name: 'Giải mã Dopamine rẻ tiền',
    category: 'Sketch Cards · Tâm lý',
    engine: 'vetay',
    template_id: 'creative/sketch-cards-explainer',
    music: 'nhe_nhang',
    description: 'Thẻ vẽ tay giấy kem ấm, nhãn vàng kem & chấm tiến độ trực quan',
    script: `TIÊU ĐỀ: Giải mã Dopamine rẻ tiền
NGUỒN: Tâm lý học hành vi hiện đại

Lướt mạng cả tối | nhưng đầu trống rỗng?
Bạn không hề lười đâu — não bạn đang bị nghiện một thứ gọi là Dopamine rẻ tiền.

1. Cơ chế thưởng nhanh | 0 nỗ lực
Cứ mỗi lần vuốt màn hình là một liều hưng phấn tí hon ập vào não ngay lập tức.

2. Ngưỡng chán tăng cao | mất kiên nhẫn
Khi đã quen kích thích nhanh, bạn sẽ thấy đọc sách hay làm việc thật quá chậm chạp.

3. Cách cai trong 7 ngày | đổi phần thưởng
Giấu điện thoại sang phòng khác, làm việc sâu hai mươi lăm phút rồi mới tự thưởng một ly trà ngon.

Bạn đang tốn mấy giờ mỗi ngày? | Lưu ngay @logo
Comment số giờ dùng màn hình của bạn và lưu thẻ này để thử bảy ngày reset não nhé.`,
  },
  {
    id: 'sk_money_compound',
    name: 'Quy luật lãi kép 1% mỗi ngày',
    category: 'Sketch Cards · Tài chính',
    engine: 'vetay',
    template_id: 'creative/sketch-cards-explainer',
    music: 'tuoi_sang',
    description: 'Thẻ vẽ nét chì tối giản giải thích công thức 1.01^365 cực bắt mắt',
    script: `TIÊU ĐỀ: Quy luật 1% mỗi ngày
NGUỒN: Nguyên lý tăng trưởng bền vững

Vì sao giỏi lên 1% | lại thay đổi cả đời?
Bạn nghĩ một phần trăm nhỏ bé chẳng đáng gì ư? Thử nhân nó với ba trăm sáu mươi lăm ngày xem.

1. Tích tiểu thành đại | đường cong bứt phá
Mỗi ngày tốt hơn một phần trăm, sau một năm bạn mạnh gấp ba mươi bảy lần phiên bản cũ.

2. Bẫy đường phẳng | bỏ cuộc quá sớm
Ba tháng đầu chẳng thấy khác biệt rõ rệt, đó chính là lúc chín mươi phần trăm người bỏ cuộc.

3. Hệ thống thắng mục tiêu | làm đều 20 phút
Đừng ép mình chạy marathon ngày đầu — chỉ cần khóa chặt hai mươi phút mỗi sáng không nghỉ.

Hôm nay bạn nâng cấp 1% gì? | Theo dõi kênh @logo
Viết ngay một thói quen nhỏ bạn sẽ làm hôm nay dưới phần bình luận nhé.`,
  },
  {
    id: 'sk_sleep_hack',
    name: '3 thói quen giúp ngủ sâu sau 10 phút',
    category: 'Sketch Cards · Sức khỏe',
    engine: 'vetay',
    template_id: 'creative/sketch-cards-explainer',
    music: 'lofi_chill',
    description: 'Phong cách minh họa giấy kem ấm, phụ đề viết tay gạch chân cam dễ xem',
    script: `TIÊU ĐỀ: Ngủ sâu sau 10 phút
NGUỒN: Cẩm nang sức khỏe giấc ngủ

Nằm trằn trọc cả tiếng | sáng dậy vẫn mệt?
Ngủ đủ tám tiếng nhưng vẫn uể oải thường là do bạn thiếu ba tín hiệu báo giờ ngủ này.

1. Ngắt ánh sáng xanh | trước 60 phút
Ánh sáng màn hình đánh lừa não rằng vẫn đang ban trưa, làm ngừng tiết hormone buồn ngủ.

2. Hạ nhiệt độ phòng | tắm nước ấm nhẹ
Thân nhiệt giảm nhẹ giúp cơ thể tự chuyển sang chế độ nghỉ ngơi sâu chỉ sau vài phút.

3. Thở 4-7-8 | tắt vòng lặp nghĩ ngợi
Hít vào bốn giây, giữ bảy giây, thở ra tám giây — lặp lại bốn lần nhịp tim sẽ chậm lại ngay.

Tối nay thử áp dụng ngay! | Lưu thẻ này @logo
Lưu lại để tối nay thử trước giờ ngủ và gửi cho người hay thức khuya bên cạnh bạn nhé.`,
  },
];

// ================= 15 MẪU KỂ CHUYỆN 2D ĐA CẢNH (MỖI MẪU 4–6 CẢNH KHÁC NHAU) =================
export const STORY_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'st_che_do_may_bay',
    name: 'Chế độ máy bay vẫn dùng Wi-Fi? (6 cảnh)',
    category: 'Khoa học & Giải thích',
    engine: 'ke_chuyen',
    music: 'tuoi_sang',
    description: 'Khoang máy bay → Điện thoại → Nhân hóa → Phát sóng → Mặt cắt vệ tinh → Hỏi đáp',
    script: `TÊN: Bật chế độ máy bay vẫn xài được Wi-Fi?
NHẠC: tuoi_sang

CẢNH: khoang máy bay | Host tai nghe, Nữ nơ
ĐIỆN THOẠI: Cài đặt chuyến bay
+ Chế độ máy bay = BẬT
+ Wi-Fi trên tàu bay = BẬT
+ Mạng di động 5G = TẮT
Nữ nơ (ngạc nhiên): Ủa, bật chế độ máy bay rồi sao vẫn lướt được Wi-Fi vậy?
Host tai nghe (cười): Vì hai loại sóng này mạnh khác hẳn nhau đó!

CẢNH: trạm phát sóng | Host tai nghe
NHÂN HÓA: Hai kiểu phát sóng
+ Cột sóng = Gọi xa bằng loa lớn
+ Wi-Fi = Nói gần rất nhẹ nhàng
KỂ: Sóng di động phải gào thật to để tìm trạm dưới mặt đất, còn Wi-Fi chỉ thì thầm ngay trong khoang.

CẢNH: buồng lái | Phi công
PHÁT SÓNG: Vì sao phải tắt 5G?
+ Đích = Trạm 1, Trạm 2, Trạm 3
+ Tiếng = ALÔÔÔ!
Phi công (nghiêm): Khi bay cao, điện thoại cứ gào tìm sóng liên tục sẽ gây nhiễu rè rè tai nghe!

CẢNH: mặt cắt máy bay | Host tai nghe
MẶT CẮT: Wi-Fi trên trời hoạt động sao?
+ Lớp trên = Vệ tinh quỹ đạo gửi dữ liệu
+ Giữa = Ăng-ten nóc máy bay thu phát
+ Lớp dưới = Hành khách lướt mạng êm ru
KỂ: Dữ liệu đi thẳng từ vệ tinh xuống ăng-ten nóc máy bay rồi mới chia Wi-Fi vào khoang.

CẢNH: vũ trụ | Host tai nghe, Nữ nơ
BÓNG NGHĨ: Tóm lại cần nhớ gì?
+ 5G mặt đất = Tắt để tránh nhiễu sóng
+ Wi-Fi vệ tinh = An toàn trên không
KỂ: Thế nên ở độ cao mười nghìn mét, bạn vẫn nhắn tin ngon lành mà máy bay vẫn an toàn tuyệt đối.

CẢNH: nền tia sáng | Host tai nghe, Nữ nơ
HỎI ĐÁP: Chốt nhanh 10 giây
+ Hỏi = Bật máy bay rồi mở Wi-Fi được không?
+ Đáp = Hoàn toàn được và rất an toàn!
+ Chốt = Lần tới bay nhớ thử ngay nhé!
KỂ: Hỏi đáp ngắn gọn là hiểu bản chất ngay lập tức.

KẾT: Hiểu đúng công nghệ, | bay an toàn & lướt mạng vui, | bạn còn thắc mắc chuyện gì nữa?`,
  },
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
    name: 'Hành trình lập nghiệp xa quê (4 cảnh)',
    category: 'Hành trình & Gia đình',
    engine: 'ke_chuyen',
    music: 'lang_man',
    description: 'Phòng khách → Sân bay → Phố đêm Việt Nam → Văn phòng hiện đại',
    script: `TÊN: Câu nói của mẹ trước giờ vào Sài Gòn
NHẠC: lang_man

CẢNH: phòng khách | Nam, Mẹ
Mẹ (ấm áp): Mẹ gói thêm hai hộp muối vừng, vào Sài Gòn chịu khó ăn uống đàng hoàng con nhé.
Nam (cười): Con lớn rồi mà mẹ cứ lo như trẻ con ấy.

CẢNH: sân bay | Nam, Mẹ
KỂ: Lúc bước qua cửa an ninh Nội Bài, quay lại thấy mẹ vẫn đứng vẫy tay mãi.

CẢNH: phố đêm việt nam | Nam
KỂ: Đêm đầu tiên ở thành phố mới, ăn tô phở nóng ven đường mà tự nhiên cay sống mũi.
NGÃ RẼ: Thu mình ngại ngùng | Mở lòng học hỏi
KỂ: Tôi tự nhủ đã rời quê lập nghiệp thì phải sống thật rực rỡ.

CẢNH: văn phòng hiện đại | Nam
KỂ: Hai năm sau, tôi tự tin đón bố mẹ vào tham quan nơi mình làm việc.

KẾT: Đi xa để trưởng thành, | nhớ về nhà khi mỏi mệt, | bạn từng xa quê lập nghiệp chưa?`,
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
  {
    id: 'st_ai_news',
    name: 'Bản tin 24H: AI đổi 5 ngành nghề (4 cảnh)',
    category: 'Bản tin & Công nghệ',
    engine: 'ke_chuyen',
    music: 'tin_tuc',
    description: 'Trường quay thời sự → Thành phố tương lai → Phòng lab AI → Nhà sách',
    script: `TÊN: Bản tin 24H AI thay đổi thị trường lao động
NHẠC: tin_tuc

CẢNH: trường quay thời sự | Linh
Linh (nghiêm): Bản tin nóng hôm nay: trí tuệ nhân tạo đang viết lại luật chơi của năm ngành nghề lớn.
KỂ: Không còn là dự đoán xa vời, sự thay đổi đang diễn ra ngay trong từng văn phòng.

CẢNH: thành phố tương lai | Linh, Minh
THẺ: 3 nhóm việc chuyển dịch nhanh | Viết lách cơ bản | Thiết kế mẫu lặp lại | Chăm sóc khách sơ cấp
KỂ: Những công việc chỉ lặp đi lặp lại đang được tự động hóa chỉ trong vài giây.

CẢNH: phòng lab ai | Minh
Minh (ngạc nhiên): Nhưng cùng lúc đó, người biết điều phối AI lại tăng thu nhập gấp hai lần!
KỂ: Công cụ không thay thế bạn, người biết dùng công cụ giỏi hơn mới là đối thủ thật sự.

CẢNH: nhà sách | Linh, Minh
BẬC THANG: Cách thích nghi ngay tuần này
+ Học đặt câu hỏi chuẩn
+ Kết hợp tư duy phản biện
+ Xây dự án cá nhân thực tế
KỂ: Dù công nghệ đi nhanh đến đâu, người học mỗi ngày vẫn luôn nắm thế chủ động.

KẾT: AI là đòn bẩy, | kỹ năng là tay lái, | bạn đã bắt đầu học chưa?`,
  },
  {
    id: 'st_court_ip',
    name: 'Cuộc chiến bản quyền tại tòa án (4 cảnh)',
    category: 'Pháp lý & Truyền thông',
    engine: 'ke_chuyen',
    music: 'kich_tinh',
    description: 'Phòng thu âm → Tòa án → Văn phòng hiện đại → Sân khấu',
    script: `TÊN: Bài học bản quyền triệu đô tại pháp đình
NHẠC: kich_tinh

CẢNH: phòng thu âm | Khoa, Vy
Khoa (cười): Bài hát này mình làm demo ba tháng, đăng lên mạng chắc không ai nỡ lấy đâu.
KỂ: Hai tuần sau, giai điệu đó bất ngờ xuất hiện trong một chiến dịch quảng cáo lớn.

CẢNH: tòa án | Khoa, Luật sư
THẺ: Vì sao dễ thua kiện? | Không có bản gốc ghi ngày | Thiếu đăng ký bản quyền | Thỏa thuận miệng
Luật sư (nghiêm): Ra tòa người ta chỉ nhìn bằng chứng xác thực, không ai xử theo cảm xúc cả.

CẢNH: văn phòng hiện đại | Khoa, Luật sư
SO SÁNH: Làm theo cảm tính | Làm chuẩn pháp lý
+ Gửi file không watermark | Lưu lịch sử thiết kế gốc
+ Thỏa thuận bằng tin nhắn | Hợp đồng & đăng ký rõ ràng
KỂ: Sau sáu tháng theo đuổi cùng đầy đủ chứng cứ gốc, tòa tuyên bảo vệ tác giả trẻ.

CẢNH: sân khấu diễn thuyết | Khoa
KỂ: Một bản quyền được bảo vệ sớm giúp bạn giữ trọn giá trị cả sự nghiệp sáng tạo.

KẾT: Sáng tạo cần đam mê, | giữ thành quả cần pháp lý.`,
  },
  {
    id: 'st_car_vs_home',
    name: 'Có 1 tỷ: Mua xe hay đặt cọc căn hộ? (4 cảnh)',
    category: 'Tài chính & Đời sống',
    engine: 'ke_chuyen',
    music: 'sang_trong',
    description: 'Showroom ô tô → Căn hộ penthouse → Sàn giao dịch → Quán cà phê hiện đại',
    script: `TÊN: Có 1 tỷ nên mua xe sang hay mua căn hộ?
NHẠC: sang_trong

CẢNH: showroom ô tô | Hùng, Trang
Hùng (cười): Có đúng một tỷ rồi, rước chiếc xe sang này về đi gặp khách cho oách!
KỂ: Ai cũng từng đứng trước lựa chọn khiến ví tiền rẽ sang hai hướng hoàn toàn khác.

CẢNH: căn hộ penthouse | Trang
Trang (nghiêm): Khoan đã, cùng xem sau ba năm hai tài sản này biến thành con số nào nhé.
SO SÁNH: Mua xe tiêu sản | Đặt cọc căn hộ
+ Mất giá 25-35% sau 3 năm | Giữ giá hoặc tăng theo khu vực
+ Tốn phí nuôi 8 triệu/tháng | Có thể cho thuê tạo dòng tiền
KỂ: Nhìn thẳng vào bảng so sánh, nụ cười của Hùng lập tức chững lại.

CẢNH: sàn giao dịch | Hùng, Trang
BẢNG: Bài toán tài chính thông minh
+ Ưu tiên mua xe = Khi thu nhập ổn định trên 60tr
+ Ưu tiên nhà/đầu tư = Khi muốn tích lũy nền tảng
KỂ: Không có đáp án đúng cho mọi người, chỉ có đáp án đúng với dòng tiền của bạn.

CẢNH: quán cà phê hiện đại | Hùng, Trang
Hùng (cười): Vậy năm nay anh chọn tích lũy tài sản trước, để tiền sinh thêm tiền rồi mua xe sau!

KẾT: Mua thứ tăng giá trước, | tận hưởng sau sẽ bền vững hơn.`,
  },
  {
    id: 'st_dalat_reset',
    name: '48 giờ rời phố lên Đà Lạt (4 cảnh)',
    category: 'Du lịch & Chữa lành',
    engine: 'ke_chuyen',
    music: 'lofi_chill',
    description: 'Thành phố tương lai → Rừng thông Đà Lạt → Quán cà phê → Sân vận động',
    script: `TÊN: 48 giờ rời phố để tìm lại năng lượng
NHẠC: lofi_chill

CẢNH: thành phố tương lai | An
KỂ: Đã bao lâu rồi bạn không thực sự rời mắt khỏi màn hình máy tính?
[An: mệt]
KỂ: Sáng kẹt xe, trưa họp trực tuyến, tối về vẫn trượt điện thoại tới khuya.

CẢNH: rừng thông đà lạt | An
KỂ: Một sáng thứ bảy, An tắt toàn bộ thông báo và xách balo lên rừng thông Đà Lạt.
KỂ: Tiếng gió reo qua tán cây và hơi sương se lạnh làm đầu óc nhẹ hẳn đi.

CẢNH: quán cà phê hiện đại | An, Bạn
Bạn (cười): Đôi khi mình không hề lười, chỉ là pin tinh thần đã cạn sạch mà không chịu sạc thôi.
THẺ: Lịch trình nạp lại năng lượng | Ngủ đủ 8 tiếng | Đi bộ giữa thiên nhiên | Viết ra 3 mục tiêu mới

CẢNH: sân vận động | An
KỂ: Sáng thứ hai quay lại thành phố, tinh thần tỉnh táo và hiệu suất công việc tăng rõ rệt.

KẾT: Nghỉ đúng lúc không phải chậm lại, | mà để đi xa hơn.`,
  },
];

// ================= 12 MẪU PHIM KỊCH TÍNH (12 ĐỀ TÀI KHÁC BIỆT) =================
export const DRAMA_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'dr_ai_launch',
    name: 'Thương chiến AI & buổi ra mắt keynote',
    category: 'Công nghệ',
    engine: 'kich_tinh',
    music: 'cong_nghe',
    description: 'CEO Công nghệ vs Đối thủ ngay trước giờ lên sóng Keynote',
    script: `TÊN: Đêm trước giờ ra mắt siêu AI
NHẠC: cong_nghe
VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin; Hùng = Chuyên gia tài chính

CẢNH: phòng họp công ty
CÓ: Khôi (lạnh); Hùng (lo)
Hùng (lo): Sếp ơi, đối thủ vừa tung bản nhái giống hệt, cổ phiếu đang rung lắc!
Khôi (vênh): Họ chỉ chép được lớp vỏ. Toàn bộ lõi thuật toán mới nằm trong buổi ra mắt tối nay.

CẢNH: sân khấu diễn thuyết
CÓ: Linh (cười); Khôi (lạnh)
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
    music: 'tin_tuc',
    description: 'Chuyên gia tài chính đối đầu áp lực bán tháo',
    script: `TÊN: 5 phút cuối trên sàn giao dịch
NHẠC: tin_tuc
VAI: Minh = Chuyên gia tài chính; Bảo = Thiếu gia ăn chơi; Tuấn = Trợ lý

CẢNH: sàn giao dịch
CÓ: Minh (lạnh); Bảo (cười); Tuấn (lo)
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
CÓ: Mai (vênh); Hạ (lo)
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
    name: 'Nữ doanh nhân áo dài giữ nghề truyền thống',
    category: 'Truyền thống Việt',
    engine: 'kich_tinh',
    music: 'co_trang',
    description: 'Bảo vệ làng nghề truyền thống tại phố cổ Hội An',
    script: `TÊN: Cuộc đối đầu giữ làng nghề ở Hội An
NHẠC: co_trang
VAI: Lan = Áo dài nữ Việt Nam; Minh = Tổng tài; Bà Hoa = Doanh nhân áo dài gấm

CẢNH: phố cổ hội an
CÓ: Lan (cười); Minh (lạnh); Bà Hoa (lo)
Minh (vênh): Mảnh đất phố cổ này tôi trả gấp đôi, phá dỡ xưởng dệt cũ làm trung tâm thương mại!
Lan (nghiêm, chỉ tay): Từng sợi tơ lụa ở đây nuôi sống ba thế hệ, không phải thứ để mua đứt!
KỂ: Đêm rằm, hàng trăm đèn lồng thắp sáng rực rỡ cả dãy phố cổ Hội An.
Bà Hoa (cười): Khách du lịch đổ về xem dệt lụa đông kín cả phố!
Minh (sốc): Không ngờ giữ giá trị Việt lại sinh lời lớn đến thế!

KẾT: Giữ bản sắc Việt | Tạo giá trị bền vững`,
  },
  {
    id: 'dr_doctor_vip',
    name: 'Thầy thuốc cứu mạng trong phòng VIP',
    category: 'Y khoa & Kịch tính',
    engine: 'kich_tinh',
    music: 'tram_lang',
    description: 'Pha lội ngược dòng giữa phòng bệnh viện VIP',
    script: `TÊN: Mười phút sinh tử ở phòng VIP
NHẠC: tram_lang
VAI: Lâm = Thầy thuốc Đông y; Bác = Bác sĩ; Chủ = Lão gia chủ tịch

CẢNH: phòng bệnh VIP
CÓ: Bác (lo); Chủ (nằm); Lâm (lạnh)
Bác (lo): Thiết bị hiện đại nhất cũng không tìm ra nguyên nhân, chúng tôi bó tay rồi!
Lâm (lạnh): Tránh ra cho tôi. Chỉ cần đúng một châm cứu giải huyệt.
Bác (giận): Cậu dựa vào đâu mà dám thử?
KỂ: Chưa đầy ba phút, nhịp tim trên màn hình bỗng đều đặn trở lại.
Chủ (cười): Chàng trai, từ hôm nay cậu là ân nhân của cả tập đoàn này!

KẾT: Tài năng thật sự | Luôn lên tiếng đúng lúc`,
  },
  {
    id: 'dr_lawyer',
    name: 'Luật sư lật kèo hợp đồng 10 tỷ',
    category: 'Pháp lý & Đàm phán',
    engine: 'kich_tinh',
    music: 'kinh_di_bi_an',
    description: 'Đối chất tại phòng họp & tòa án bóc tách điều khoản ẩn',
    script: `TÊN: Dòng chữ nhỏ cứu công ty 10 tỷ
NHẠC: kinh_di_bi_an
VAI: Đức = Luật sư; Sếp = CEO Công nghệ; Đối = Đại ca xã hội

CẢNH: phòng họp công ty
CÓ: Đối (vênh); Sếp (lo); Đức (lạnh)
Đối (cười): Ký rồi thì phải đền mười tỷ theo điều khoản sáu đi!
Đức (chỉ tay): Xin mời ông đến pháp đình xem phụ lục ba, dòng cuối cùng.

CẢNH: tòa án
CÓ: Đối (lo); Sếp (nghiêm); Đức (lạnh)
Đức (lạnh): Chính ông mới là bên vi phạm hợp đồng trước khi đòi bồi thường!
Đối (sốc): Không thể nào! Ai soi được dòng nhỏ xíu đó?
Sếp (cười): Không bao giờ tiết kiệm tiền thuê luật sư giỏi!

KẾT: Hiểu luật | Bảo vệ thành quả của bạn`,
  },
  {
    id: 'dr_chef_stream',
    name: 'Đầu bếp trưởng thách đấu Streamer ẩm thực',
    category: 'Ẩm thực & Đời sống',
    engine: 'kich_tinh',
    music: 'hai_huoc',
    description: 'Màn review trực tiếp đầy bất ngờ ngay tại quán ăn & bếp quán',
    script: `TÊN: Bát mì 35 nghìn khiến streamer nín lặng
NHẠC: hai_huoc
VAI: Tùng = Đầu bếp trưởng; Vy = Streamer / Reviewer

CẢNH: quán ăn
CÓ: Vy (vênh); Tùng (cười)
Vy (cười): Quán nhỏ thế này mà dám tự tin gọi là nước dùng chuẩn vị á? Để mình review thật cho khán giả nhé!
Tùng (cười): Cháu cứ ăn thử một thìa nước dùng trước đã.

CẢNH: bếp nhà hàng
CÓ: Vy (sốc); Tùng (cười)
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
    music: 'the_thao',
    description: 'Phòng ngủ → Phòng gym → Sân khấu diễn thuyết',
    script: `TÊN: Sáu giờ sáng thay đổi cả năm
KIỂU: một người kể
NHẠC: the_thao
VAI: Hùng = HLV Gym

CẢNH: phòng ngủ
KỂ: Năm ngoái tôi luôn thức đến hai giờ sáng rồi dậy trong mệt mỏi. | Hùng (lo)
KỂ: Cả ngày trôi qua chỉ để chạy theo hạn chót không bao giờ hết. | Hùng (ôm đầu)

CẢNH: phòng gym
KỂ: Cho tới khi tôi thử dậy sớm hơn đúng sáu mươi phút mỗi sáng. | NỔI BẬT: Hùng (cười)
KỂ: Không điện thoại, không tin nhắn, chỉ tập luyện và giữ kỷ luật thép. | Hùng (chỉ tay)

CẢNH: sân khấu diễn thuyết
KỂ: Ba tháng sau, mọi thứ từ sức khỏe tới công việc đều đổi hướng hoàn toàn. | Hùng (cười)

KẾT: Thay đổi buổi sáng | Thay đổi cả năm`,
  },
  {
    id: 'dr_investor_pitch',
    name: 'Nhà đầu tư chốt deal 20 tỷ trong 3 phút',
    category: 'Khởi nghiệp & Đầu tư',
    engine: 'kich_tinh',
    music: 'cong_nghe',
    description: 'Kỹ sư AI và Kiến trúc sư gọi vốn tại phòng họp công ty',
    script: `TÊN: Chốt deal gọi vốn 20 tỷ trong 3 phút
NHẠC: cong_nghe
VAI: Quân = Nhà đầu tư; Lâm = Kỹ sư AI (tai nghe, kính tròn); Thảo = Kiến trúc sư

CẢNH: phòng họp công ty
CÓ: Quân (lạnh); Lâm (lo); Thảo (nói)
Quân (vênh): Tôi chỉ có ba phút. Nói thẳng lý do tôi phải rót hai mươi tỷ vào dự án của các bạn.
Thảo (bình thường): Đây là mô hình thiết kế nội thất tự động giúp chủ nhà tiết kiệm ba mươi phần trăm chi phí thi công.
Lâm (cười): Hệ thống AI của tụi em đã có hơn mười nghìn bản vẽ thực tế và rút ngắn thời gian dựng phối cảnh còn năm phút.
Quân (ngạc nhiên): Doanh thu quý vừa rồi tăng gấp mấy lần?
Lâm (vênh): Gấp bốn lần ạ, tỷ lệ khách quay lại đạt bảy mươi tám phần trăm.
Quân (cười): Rất rõ ràng! Tôi đầu tư hai mươi tỷ, nhưng đòi hỏi mở rộng ra ba thành phố lớn ngay trong năm nay.
KẾT: Dữ liệu thuyết phục | Không cần hứa hẹn`,
  },
  {
    id: 'dr_investigative',
    name: 'Phóng viên điều tra vạch trần hàng giả',
    category: 'Điều tra & Pháp lý',
    engine: 'kich_tinh',
    music: 'kinh_di_bi_an',
    description: 'Đối chất kịch tính ngay tại cửa hàng thời trang',
    script: `TÊN: Sự thật đằng sau lô hàng gắn mác cao cấp
NHẠC: kinh_di_bi_an
VAI: Kiên = Phóng viên điều tra (thẻ, mic); Trang = Chủ shop thời trang; Hưng = Luật sư

CẢNH: cửa hàng thời trang
CÓ: Kiên (lạnh); Trang (vênh); Hưng (nói)
Trang (giận): Anh lấy quyền gì vào cửa hàng của tôi quay chụp? Hàng này đều là hàng xách tay chính hãng!
Kiên (lạnh): Vậy cô giải thích sao về hóa đơn nhập sỉ giá chỉ bằng một phần mười giá niêm yết ở đây?
Trang (sốc): Ở... ở đâu anh có tờ giấy đó?!
Hưng (nghiêm): Mọi chứng từ nguồn gốc và khiếu nại từ khách hàng đã được lập vi bằng đầy đủ.
Trang (lo): Tôi... tôi chỉ muốn đẩy hàng nhanh trong dịp khuyến mãi thôi.
Kiên (nghiêm): Kinh doanh gian dối không phải là mẹo bán hàng. Sự thật luôn có ngày lộ sáng.
KẾT: Uy tín mất một lần | Cả đời khó xây lại`,
  },
  {
    id: 'dr_psychologist',
    name: 'Chuyên gia tâm lý gỡ rối áp lực tuổi 30',
    category: 'Tâm lý & Chữa lành',
    engine: 'kich_tinh',
    music: 'lang_man',
    description: 'Cuộc trò chuyện sâu lắng trong phòng tư vấn tâm lý ấm áp',
    script: `TÊN: Phía sau ánh hào quang và nỗi sợ bị lãng quên
NHẠC: lang_man
VAI: Diệp = Chuyên gia tâm lý; Ly = Ca sĩ thần tượng; My = Nhà thiết kế

CẢNH: phòng tâm lý
CÓ: Diệp (cười); Ly (buồn); My (nói)
Ly (khóc): Ai cũng nghĩ em đứng trên sân khấu là hạnh phúc lắm, nhưng mỗi đêm em chỉ sợ ngày mai khán giả quên tên mình.
My (lo): Em cũng từng ép mình thức xuyên đêm chạy theo xu hướng tới mức mất sạch cảm hứng sáng tạo.
Diệp (cười): Hai bạn đang đánh đồng giá trị bản thân với con số lượt xem của ngày hôm nay.
Ly (ngạc nhiên): Vậy em phải làm sao để bớt sợ hãi?
Diệp (cười): Hãy tách rời công việc khỏi cuộc sống riêng, và nhớ lý do đầu tiên khiến bạn yêu nghề này.
Ly (cười): Lần đầu tiên sau cả năm, em thấy nhẹ lòng đến thế.
KẾT: Bình yên từ bên trong | Mới bền lâu nhất`,
  },
  {
    id: 'dr_captain_crisis',
    name: 'Cơ trưởng giữ bình tĩnh cứu cả chuyến bay',
    category: 'Nghị lực & Trách nhiệm',
    engine: 'kich_tinh',
    music: 'kich_tinh',
    description: 'Khoang máy bay giữa cơn giông → Hạ cánh an toàn tại sân bay',
    script: `TÊN: Chín mươi giây nghẹt thở giữa bầu trời giông
NHẠC: kich_tinh
VAI: Nam = Cơ trưởng phi công; Lan = Cô giáo trẻ; Minh = Bác sĩ

CẢNH: khoang máy bay
CÓ: Nam (lạnh); Lan (sốc); Minh (nói)
Lan (sốc): Máy bay rung mạnh quá, liệu chúng ta có qua khỏi cơn bão này không anh?
Nam (lạnh): Quý khách bình tĩnh thắt chặt dây an toàn. Tổ bay đang chuyển hướng lên độ cao an toàn hơn.
Minh (nghiêm): Phía sau có một hành khách lớn tuổi bị khó thở, tôi là bác sĩ, để tôi hỗ trợ ngay.
Nam (vênh): Phối hợp tuyệt vời! Chỉ còn hai phút nữa chúng ta vượt qua vùng nhiễu động.

CẢNH: sân bay
CÓ: Nam (cười); Lan (cười); Minh (cười)
Lan (cười): Nghe giọng cơ trưởng vững vàng thế này, cả khoang hành khách yên tâm hẳn!
Nam (cười): Cảm ơn mọi người đã tin tưởng. Chúc mừng chuyến bay đã hạ cánh an toàn.
KẾT: Bản lĩnh trong bão tố | Dẫn lối mọi người về nhà`,
  },
  {
    id: 'dr_bay_doc_quy_phi',
    name: 'Bẫy độc của Quý phi (Cung đình Đại Việt)',
    category: 'Cung đình Đại Việt',
    engine: 'kich_tinh',
    music: 'co_trang',
    description: 'Ngự hoa viên → Đại điện hoàng cung → Nhà lao (áo dài & khăn đóng Đại Việt)',
    script: `TÊN: Bẫy Độc Của Quý Phi
NHẠC: co_trang
VAI: An = Tiểu thư xuyên không (khăn); Liễu = Quý phi độc ác (vòng cổ); Vua = Hoàng đế (áo choàng); Phong = Vương gia lạnh lùng (ghim áo); Lâm = Thần y xuống núi

CẢNH: ngự hoa viên
CÓ: Liễu (khóc); Vua (lo); An (bình thường)
Liễu (khóc, ôm đầu): Bệ hạ ơi, cứu thiếp! An tiểu thư bỏ độc vào trà hại thiếp rồi!
Vua (giận, chỉ tay): Gan to bằng trời! Dám đầu độc Quý phi ngay trong ngự hoa viên à?
An (bình thường, khoanh tay): Khoan đã Bệ hạ, thần thiếp chưa chạm tay vào chén trà đó nửa bước.
Liễu (lo, run): Môi thiếp ra máu rồi đây này! Chính nó vừa dâng trà cho thiếp!
An (cười, nói): Quý phi diễn nhập tâm quá, nhưng mà chùi miệng chưa khéo đâu đấy.
Vua (nghiêm, nói): Còn dám cãi à? Áp giải cả vào đại điện xét xử ngay!
KỂ: Cả nhóm kéo thẳng về đại điện, nơi Vương gia lạnh lùng đã đứng chờ sẵn.

CẢNH: đại điện hoàng cung
CÓ: Vua (nghiêm); Liễu (buồn); An (bình thường); Phong (lạnh)
Liễu (khóc, quỳ): Xin Bệ hạ làm chủ! Không giam ả vào ngục thì hậu cung khó yên.
An (cười, khoanh tay): Bệ hạ ơi, người trúng độc thật thì giờ phải ngất rồi, sao mắng khỏe thế?
Liễu (giận, chỉ tay): Ngươi câm mồm! Lẽ nào ta tự rước độc vào thân để hại ngươi sao?
Phong (lạnh, đưa tay): Chuyện đó thì chưa biết. Thần vừa mời Thần y xuống núi tới kiểm chứng đây.
VÀO: Lâm
Lâm (bình thường, cúi chào): Thảo dân tham kiến Bệ hạ. Xin phép xem qua chén trà và vết máu.
Liễu (lo, che miệng): Không cần xem! Uống độc rồi thì phải trảm ngay kẻ thủ ác đi chứ!
An (vênh, nói): Sợ lộ bài à? Nãy giờ thần thiếp thấy Quý phi nuốt nước bọt hơi nhiều đấy.
Lâm (nghiêm, nói): Bẩm Bệ hạ, trà này sạch hoàn toàn. Còn vết đỏ trên môi là nước củ dền.
Vua (sốc, chỉ tay): Cái gì?! Nước củ dền ư? Quý phi, nàng dám lừa cả trẫm à?!
Liễu (sốc, run): Không... không thể nào! Lão già này bị mua chuộc rồi!
Lâm (lạnh, chỉ tay): Thưa Bệ hạ, dấu bột độc thật vẫn còn dính ngay trên móng tay Quý phi kìa.
Liễu (lo, nhìn tay): Chết rồi...
Phong (nghiêm, nói): Quý phi sai người lén mua thạch tín, thần đã bắt trọn cả người lẫn tang vật.
Vua (giận, giơ tay): Độc ác vô sỉ! Tống Quý phi vào nhà lao chờ ngày định tội ngay!
KỂ: Chiều tối cùng ngày, tại nhà lao lạnh lẽo sâu trong hoàng cung.

CẢNH: nhà lao
CÓ: Liễu (khóc)
VÀO: An
VÀO: Phong
Liễu (khóc, quỳ): An tiểu thư, tha cho ta! Chỉ tại ta ghen tức nên mới làm liều thôi.
An (lạnh, khoanh tay): Chị bày trò hãm hại thì phải chuẩn bị sẵn tâm lý thua cuộc chứ.
An (cười, nói): Đời này hại ai thì hại, đừng bao giờ diễn kịch trước dân học khoa học.
Phong (ấm áp, nói): Nàng làm tốt lắm. Từ nay hậu cung này chẳng ai dám động tới nàng nữa.
Liễu (buồn, ôm đầu): Trời ơi, tự đào hố chôn mình thật rồi!

KẾT: Gieo nhân nào gặt quả nấy, đừng dùng mưu hèn để hạ bệ người khác | Sống ngay thẳng mới đứng vững được giữa giông bão!`,
  },
];

// ================= 14 PRESET ANIME 3D ĐA CẢNH (MỖI PRESET 3–4 CẢNH 3D KHÁC NHAU) =================
export const ANIME_3D_PRESETS: Anime3DPreset[] = [
  {
    id: 'an_ai_promo',
    name: 'Intro Thương hiệu AI & Studio (3 cảnh)',
    category: 'Công nghệ & AI',
    music: 'cong_nghe',
    description: 'Văn phòng AI → Phòng Livestream → Sân khấu Keynote',
    shots: [
      { scene: 'van_phong_ai', buoi: 'nhaSang', camera: 'zoom_in', character: 'nam', seconds: 4, title: 'AI VIDEO STUDIO', sub: 'Tạo video nhanh đẹp' },
      { scene: 'phong_livestream_3d', buoi: 'nha', camera: 'pan', character: 'nam', seconds: 4, title: 'Đa Engine 2D & 3D', sub: 'Chạy ngay trên trình duyệt' },
      { scene: 'san_khau_anh_sang', buoi: 'nha', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Bứt Phá Nội Dung', sub: 'Sẵn sàng đăng kênh' },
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
    name: 'Hành trình Sinh viên Việt 4 chặng (4 cảnh)',
    category: 'Giáo dục',
    music: 'nhe_nhang',
    description: 'Sân nhà quê → Sân bay → Lớp học → Cổng trường đại học',
    shots: [
      { scene: 'san_nha_que', buoi: 'chieu', camera: 'zoom_in', character: 'me', seconds: 3.5, title: 'Lời Dặn Của Mẹ', sub: 'Bước đầu rời quê lên phố' },
      { scene: 'san_bay', buoi: 'nhaSang', camera: 'pan', character: 'nam_balo', seconds: 3.5, title: 'Ngày Lên Đường', sub: 'Mang theo ước mơ lớn' },
      { scene: 'lop_hoc', buoi: 'nhaSang', camera: 'zoom_in', character: 'nam', seconds: 3.5, title: 'Những Giờ Học Mới', sub: 'Nỗ lực mỗi ngày một chút' },
      { scene: 'cong_truong', buoi: 'sang', camera: 'zoom_out', character: 'nam', seconds: 3.5, title: 'Tương Lai Rộng Mở', sub: 'Tự tin bước vào giảng đường' },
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
    name: 'Đêm phố Sài Gòn & ẩm thực Việt (3 cảnh)',
    category: 'Văn hóa & Ẩm thực',
    music: 'tuoi_sang',
    description: 'Ga tàu điện → Phố đêm Sài Gòn → Cửa hàng tiện lợi',
    shots: [
      { scene: 'ga_tau', buoi: 'nhaSang', camera: 'pan', character: 'nam_balo', seconds: 3.5, title: 'Chuyến Tàu Chiều', sub: 'Hướng về trung tâm Sài Gòn' },
      { scene: 'pho_dem', buoi: 'dem', camera: 'zoom_in', character: 'nam', seconds: 4.5, title: 'Phố Đêm Lung Linh', sub: 'Đèn lồng và hương ẩm thực Việt' },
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
  {
    id: 'an3d_news_24h',
    name: 'Bản tin Công nghệ 24H (3 cảnh)',
    category: 'Công nghệ & Tin tức',
    music: 'tin_tuc',
    description: 'Trường quay Tin tức → Showroom Công nghệ → Đại lộ Tương lai',
    shots: [
      { scene: 'truong_quay_tin_tuc', buoi: 'nha', camera: 'zoom_in', character: 'nam', seconds: 4, title: 'Bản Tin Công Nghệ 24H', sub: 'Xu hướng AI dẫn dắt năm nay' },
      { scene: 'showroom_cong_nghe', buoi: 'nhaSang', camera: 'pan', character: 'nam', seconds: 4, title: 'Trải Nghiệm Thế Hệ Mới', sub: 'Tốc độ xử lý vượt mọi giới hạn' },
      { scene: 'dai_lo_tuong_lai', buoi: 'dem', camera: 'orbit', character: 'none', seconds: 4.5, title: 'Thành Phố Của Tương Lai', sub: 'Mọi dịch vụ vận hành tự động' },
    ],
  },
  {
    id: 'an3d_penthouse_life',
    name: 'Penthouse & Phòng họp VIP (3 cảnh)',
    category: 'Kinh doanh & Sang trọng',
    music: 'sang_trong',
    description: 'Căn hộ Penthouse → Phòng họp VIP → Sân thượng thành phố đêm',
    shots: [
      { scene: 'can_ho_penthouse_3d', buoi: 'dem', camera: 'pan', character: 'nam', seconds: 4, title: 'Phong Cách Sống Đẳng Cấp', sub: 'Tầm nhìn toàn cảnh triệu đô' },
      { scene: 'phong_hop_vip_3d', buoi: 'nhaSang', camera: 'zoom_in', character: 'nam', seconds: 4, title: 'Chiến Lược Bứt Phá', sub: 'Những quyết định thay đổi cuộc chơi' },
      { scene: 'san_thuong_thanh_pho', buoi: 'dem', camera: 'zoom_out', character: 'nam', seconds: 4, title: 'Đỉnh Cao Thành Công', sub: 'Xứng đáng với mọi nỗ lực' },
    ],
  },
  {
    id: 'an3d_dalat_japan',
    name: 'Rừng thông Đà Lạt & Ẩm thực Việt (3 cảnh)',
    category: 'Du lịch & Lifestyle',
    music: 'lofi_chill',
    description: 'Rừng thông Đà Lạt → Nhà hàng Việt ấm cúng → Quán cà phê chill',
    shots: [
      { scene: 'rung_thong_da_lat', buoi: 'sang', camera: 'pan', character: 'me', seconds: 4, title: 'Bình Minh Rừng Thông', sub: 'Chút se lạnh giữa đại ngàn' },
      { scene: 'nha_hang_nhat', buoi: 'nha', camera: 'zoom_in', character: 'nam', seconds: 4, title: 'Hương Vị Việt Ấm Cúng', sub: 'Thư giãn sau ngày dài khám phá' },
      { scene: 'quan_cafe_chill', buoi: 'chieu', camera: 'orbit', character: 'me', seconds: 4, title: 'Góc Nhỏ Bình Yên', sub: 'Nạp đầy năng lượng cho tuần mới' },
    ],
  },
  {
    id: 'an3d_gym_discipline',
    name: 'Kỷ luật Phòng Gym & Thành công (3 cảnh)',
    category: 'Động lực & Sức khỏe',
    music: 'the_thao',
    description: 'Phòng Gym 3D → Văn phòng AI → Sân khấu ánh sáng',
    shots: [
      { scene: 'phong_gym_3d', buoi: 'nha', camera: 'zoom_in', character: 'nam', seconds: 4, title: '6 Giờ Sáng Kỷ Luật', sub: 'Rèn thân trước khi rèn trí' },
      { scene: 'van_phong_ai', buoi: 'nhaSang', camera: 'pan', character: 'nam', seconds: 4, title: 'Tập Trung Cao Độ', sub: 'Làm ít hơn nhưng chất lượng hơn' },
      { scene: 'san_khau_anh_sang', buoi: 'nha', camera: 'zoom_out', character: 'nam', seconds: 4.5, title: 'Toả Sáng Trước Đám Đông', sub: 'Thành quả của 365 ngày bền bỉ' },
    ],
  },
];

// ================= KHO Ý TƯỞNG VIRAL (12 CHIPS BẤM CHỌN NHANH) =================
export const VIRAL_IDEA_CHIPS: { label: string; niche: string; topic: string }[] = [
  { label: 'Bẫy tài chính tuổi 25', niche: 'Tài chính & Đầu tư', topic: '3 cái bẫy tài chính khiến người lương 20 triệu vẫn không tiết kiệm được đồng nào' },
  { label: 'AI đổi luật nghề nghiệp', niche: 'Công nghệ & AI', topic: '5 công việc đang thay đổi hoàn toàn nhờ AI và cách biến AI thành lợi thế' },
  { label: 'Xây kênh từ 0 lên 10K', niche: 'Marketing & Bán hàng', topic: 'Lộ trình 30 ngày xây thương hiệu cá nhân thu hút khách hàng tự nhiên' },
  { label: 'Tâm lý chốt đơn', niche: 'Tâm lý học hành vi', topic: 'Vì sao khách hàng hỏi giá xong rồi im lặng và cách kể chuyện khiến họ tự quay lại' },
  { label: 'Bài học mở quán F&B', niche: 'Kinh doanh thực chiến', topic: 'Sai lầm đốt sạch vốn trong 3 tháng đầu khi mở quán cà phê nhỏ' },
  { label: 'Mua nhà lần đầu', niche: 'Tài chính & Đầu tư', topic: 'Có 1 tỷ tiền mặt nên mua ô tô hay đặt cọc căn hộ trả góp?' },
  { label: 'Bảo vệ bản quyền số', niche: 'Pháp lý & Đời sống', topic: 'Mất trắng sản phẩm sáng tạo vì thỏa thuận miệng và 3 giấy tờ phải có' },
  { label: 'Sức khỏe dân văn phòng', niche: 'Sức khỏe & Kỷ luật', topic: 'Thức khuya cày việc tuổi 28 và cái giá phải trả khi cơ thể phát tín hiệu' },
  { label: 'Chill Đà Lạt 48H', niche: 'Du lịch & Khám phá', topic: '48 giờ tắt điện thoại rời phố lên Đà Lạt giúp đầu óc sáng rõ trở lại' },
  { label: 'So sánh công nghệ', niche: 'Công nghệ & AI', topic: 'Nâng cấp thiết bị cũ hay đầu tư công cụ AI giúp làm việc nhanh gấp 5 lần?' },
  { label: 'Nghệ thuật đàm phán', niche: 'Kinh doanh thực chiến', topic: '3 câu hỏi đắt giá giúp bạn giữ thế chủ động khi thương lượng lương' },
  { label: 'Kỷ luật buổi sáng', niche: 'Sức khỏe & Kỷ luật', topic: 'Thay đổi đúng 60 phút đầu ngày khiến cả năm của bạn bứt phá ngoạn mục' },
];

// ================= TRÌNH SINH KỊCH BẢN ĐA CẢNH & ĐA CẤU TRÚC (KHÔNG TRÙNG LẶP) =================
const _pick = <T,>(arr: T[], seed?: number): T => arr[Math.abs(seed ?? Math.floor(Math.random() * 1e6)) % arr.length];
const _shuffle = <T,>(arr: T[]): T[] => {
  const out = [...arr];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
};
let _lastStoryArch = '';
let _lastDramaCombo = '';

const NICHE_SCENES: Record<string, { label: string; music: string; scenes: string[]; roles: string[][] }> = {
  cong_nghe: {
    label: 'Công nghệ & AI',
    music: 'cong_nghe',
    scenes: ['văn phòng mở', 'phòng lab ai', 'studio quay phim', 'phòng họp kính', 'sân khấu diễn thuyết', 'thành phố tương lai', 'trường quay thời sự', 'pantry văn phòng', 'văn phòng tăng ca đêm'],
    roles: [['CEO Minh', 'Kỹ sư Lan'], ['Founder Khôi', 'Designer Vy'], ['Tech Lead Nam', 'PM Trang']],
  },
  tai_chinh: {
    label: 'Tài chính & Đầu tư',
    music: 'tram_lang',
    scenes: ['sàn giao dịch', 'quán cà phê mưa', 'phòng họp hội đồng đêm', 'penthouse đêm', 'showroom ô tô', 'tòa án', 'ban công văn phòng'],
    roles: [['Chuyên gia Hùng', 'Nhà đầu tư An'], ['Cố vấn Đức', 'Mai'], ['Tuấn', 'Chị Thảo']],
  },
  marketing: {
    label: 'Marketing & Bán hàng',
    music: 'hao_hung',
    scenes: ['phòng livestream', 'studio quay phim', 'cửa hàng thời trang', 'showroom ô tô', 'sân khấu diễn thuyết', 'trường quay thời sự', 'cà phê sân vườn'],
    roles: [['Streamer Mai', 'MC Tuấn'], ['Khang', 'Reviewer Linh'], ['Chủ shop Hà', 'Kỹ sư Bảo']],
  },
  suc_khoe: {
    label: 'Sức khỏe & Kỷ luật',
    music: 'tuoi_sang',
    scenes: ['phòng gym', 'sân vận động', 'phòng khám bác sĩ', 'rừng thông đà lạt', 'bãi biển hoàng hôn', 'công viên', 'bếp hiện đại'],
    roles: [['HLV Nam', 'Bác sĩ Vy'], ['Phong', 'Chị Ngọc'], ['Quân', 'Cô giáo Lan']],
  },
  doi_song: {
    label: 'Đời sống & Tư duy',
    music: 'nhe_nhang',
    scenes: ['thư viện đại học', 'chung cư hiện đại', 'rừng thông đà lạt', 'ban công chung cư đêm', 'bãi biển hoàng hôn', 'quán trà đá', 'cà phê sân vườn'],
    roles: [['Khoa', 'Luật sư Bình'], ['Trang', 'Minh'], ['An', 'Chị Hà']],
  },
  phap_ly: {
    label: 'Pháp lý & Đời sống',
    music: 'kinh_di_bi_an',
    scenes: ['tòa án', 'sảnh tòa án', 'văn phòng luật sư', 'phòng thẩm vấn', 'hành lang văn phòng', 'quán cà phê mưa'],
    roles: [['Luật sư Đức', 'Hùng'], ['Phóng viên Kiên', 'Lan'], ['Thẩm phán Quân', 'Trang']],
  },
  giao_duc: {
    label: 'Giáo dục & Sinh viên',
    music: 'tuoi_sang',
    scenes: ['lớp học hiện đại', 'thư viện đại học', 'sân trường việt nam', 'ký túc xá sinh viên', 'cà phê sân vườn', 'home office'],
    roles: [['Thầy giáo Minh', 'Trang'], ['An', 'Bạn cùng phòng Huy'], ['Cô giáo Hà', 'Tuấn']],
  },
  am_thuc: {
    label: 'Ẩm thực & F&B',
    music: 'hai_huoc',
    scenes: ['quán phở việt', 'nhà hàng sang', 'cà phê sân vườn', 'bếp hiện đại', 'chợ đêm việt nam', 'quán trà sữa'],
    roles: [['Đầu bếp Tùng', 'Reviewer Vy'], ['Chủ quán Hùng', 'Mai'], ['An', 'Bà Hoa']],
  },
  gia_dinh: {
    label: 'Gia đình & Ngày Tết',
    music: 'lang_man',
    scenes: ['sân nhà quê tết', 'chung cư hiện đại', 'bếp hiện đại', 'phòng ngủ hiện đại', 'hành lang chung cư', 'ban công chung cư đêm'],
    roles: [['Mẹ', 'Nam'], ['Bố', 'Thảo'], ['Lan', 'Bà ngoại']],
  },
  cung_dinh: {
    label: 'Cung đình & Dân gian Việt',
    music: 'co_trang',
    scenes: ['ngự hoa viên', 'đại điện hoàng cung', 'khuê phòng', 'sân hoàng cung', 'phố cổ xưa', 'đạo quán', 'hiệu thuốc nam', 'nhà lao'],
    roles: [['Hoàng đế', 'Tiểu thư An'], ['Quý phi', 'Vương gia Phong'], ['Thần y Lâm', 'Hoàng hậu']],
  },
};

export type StoryArchetype = 'auto' | 'twist' | 'diary' | 'compare' | 'warning' | 'roadmap' | 'comedy';

export function generateCreativeStoryScript(
  topic: string,
  nicheKey: string,
  angle: StoryArchetype | 'story' | 'howto' = 'auto',
  sceneCount = 4
): string {
  const niche = NICHE_SCENES[nicheKey] || NICHE_SCENES.cong_nghe;
  const cleanTopic = (topic || _pick(['Bí mật đổi đời sau 90 ngày', 'Cú lật kèo không ai ngờ', 'Chuyện thật ít người dám nói', 'Sai lầm đốt tiền phổ biến nhất'])).trim();
  const [r1, r2] = _pick(niche.roles);
  const archMap: Record<string, string> = { story: 'twist', howto: 'roadmap' };
  const allArchs = ['twist', 'diary', 'compare', 'warning', 'roadmap', 'comedy'];
  let arch = archMap[angle] || angle;
  if (arch === 'auto') {
    const avail = allArchs.filter((a) => a !== _lastStoryArch);
    arch = _pick(avail);
  }
  _lastStoryArch = arch;

  const pool = _shuffle(niche.scenes).slice(0, Math.max(3, Math.min(6, sceneCount)));
  const blockPool = _shuffle([
    `BẢNG: 3 con số biết nói\n+ Thời gian tiết kiệm = 3 giờ/ngày\n+ Tỉ lệ hiệu quả = Tăng 2.4 lần\n+ Chi phí tối ưu = Giảm 40%`,
    `SO SÁNH: Làm theo cảm tính | Làm có hệ thống\n+ Loay hoay cả tuần | Chốt gọn 1 buổi\n+ Kết quả bấp bênh | Đo lường rõ ràng`,
    `HÓA ĐƠN: Chi phí ẩn của "${cleanTopic}" | ghi chú: giật mình\n+ Thời gian lãng phí = -20 giờ/tháng\n+ Cơ hội bỏ lỡ = -15 triệu\n+ Chi phí học sai = -8 triệu\n+ Còn lại = Bài học đắt giá`,
    `THẺ: 3 bẫy dễ sập nhất | Làm vội thiếu số liệu | Tin lời hứa suông | Bỏ cuộc giữa chừng`,
    `ĐÁ RƠI:\n+ Áp lực ập tới\nKỂ: Mọi thứ tưởng chừng bế tắc.\n+ Sai lầm nối tiếp\nKỂ: Càng vội càng rối tung.\nHẤT ĐÁ\nKỂ: Cho tới khi dừng lại và nhìn thẳng gốc rễ.`,
    `NGÃ RẼ: Giữ thói quen cũ | Thử hướng đi mới`,
    `BẬC THANG: 3 bước thực chiến\n+ Bước 1: Kiểm chứng nhỏ trong 3 ngày\n+ Bước 2: Đo phản hồi thật\n+ Bước 3: Tối ưu và nhân rộng`,
    `DANH SÁCH: Mẹo giữ lợi thế\n+ Ghi lại mọi bài học sau mỗi lần thử\n+ Cắt bỏ 20% việc thừa không tạo giá trị\n+ Lặp lại đều đặn suốt 30 ngày`,
  ]);

  const hooks: Record<string, string[]> = {
    twist: [
      `[${r1}: ngạc nhiên]\nKỂ: Ai cũng nghĩ "${cleanTopic}" quá khó, cho tới đêm đó mọi thứ đảo ngược hoàn toàn.\n${r2} (cười): Đừng tin bề nổi, sự thật nằm ngay ở chi tiết nhỏ nhất.`,
      `${r1} (lo): Tao định bỏ cuộc vụ "${cleanTopic}" rồi đấy.\n${r2} (ấm áp): Khoan! Mở kết quả 7 ngày trước ra nhìn lại đi.`,
    ],
    diary: [
      `[${r1}: met]\nKỂ: 6 giờ sáng bắt đầu với "${cleanTopic}", chẳng ai ngờ cuối ngày lại khác xa tưởng tượng.\n${r1} (cười): Hôm nay ghi lại toàn bộ để khỏi quên bài học này.`,
    ],
    compare: [
      `${r1} (cười): Cùng một xuất phát điểm, sao người thắng lớn với "${cleanTopic}", kẻ lại lỗ nặng?\n${r2} (nghiêm): Câu trả lời gói gọn trong đúng hai cột dưới đây.`,
    ],
    warning: [
      `[${r1}: lo]\n${r1} (giận): Dừng lại ngay nếu bạn vẫn làm "${cleanTopic}" theo cách cũ!\n${r2} (ngạc nhiên): Thật sao? Em vừa suýt mắc đúng lỗi số một đấy!`,
    ],
    roadmap: [
      `${r1} (cười): Tóm gọn "${cleanTopic}" trong 60 giây để ai xem xong cũng áp dụng được ngay.\n${r2} (ấm áp): Đi từng bước ngắn thôi, khỏi lan man nhé.`,
    ],
    comedy: [
      `${r1} (cười): Tự tin làm "${cleanTopic}" kiểu cao thủ... và cái kết cười ra nước mắt!\n${r2} (ngạc nhiên): Haha, ai bảo không đọc kỹ hướng dẫn trước khi dùng!`,
    ],
  };

  const lines: string[] = [
    `TÊN: ${cleanTopic}`,
    `NHẠC: ${niche.music}`,
    '',
    `CẢNH: ${pool[0]} | ${r1}, ${r2}`,
    _pick(hooks[arch] || hooks.twist),
  ];

  for (let i = 1; i < pool.length; i++) {
    lines.push('', `CẢNH: ${pool[i]} | ${i % 2 === 1 ? r1 : `${r1}, ${r2}`}`);
    if (i < pool.length - 1) {
      lines.push(blockPool[(i - 1) % blockPool.length]);
      if (arch === 'diary') {
        lines.push(`KỂ: Buổi ${i === 1 ? 'trưa' : i === 2 ? 'chiều' : 'tối'} cùng ngày, mọi mảnh ghép về "${cleanTopic}" dần rõ nét.`);
      } else if (arch === 'comedy') {
        lines.push(`${r1} (lo): Ơ khoan, sao lúc trên mạng hướng dẫn nhìn dễ thế mà?\n${r2} (cười): Vì người ta cắt hết cảnh làm hỏng đấy!`);
      } else {
        lines.push(`KỂ: ${i === 1 ? 'Chỉ cần đổi đúng một thói quen nhỏ, bức tranh khác hẳn.' : 'Đây chính là bước ngoặt giúp mọi thứ đi đúng quỹ đạo.'}`);
      }
    } else {
      lines.push(
        arch === 'twist'
          ? `${r2} (cười): Hóa ra thứ đáng sợ nhất không phải khó khăn, mà là hiểu sai từ đầu.\nKỂ: Một quyết định tỉnh táo giúp tiết kiệm cả năm loay hoay.`
          : arch === 'comedy'
          ? `${r1} (cười): Cuối cùng vẫn xong, nhưng lần sau xin chừa kiểu làm liều!\nKỂ: Bài học nhớ đời mà lại siêu dễ áp dụng.`
          : `KỂ: Sau hành trình ngắn này, "${cleanTopic}" không còn là nỗi lo nữa.`
      );
    }
  }

  const ctas = [
    `KẾT: Hiểu đúng bản chất, | đổi nhỏ thắng lớn, | bạn từng gặp tình huống "${cleanTopic}" chưa?`,
    `KẾT: Dám thử mới biết, | sửa bằng dữ liệu thật, | bình luận góc nhìn của bạn nhé!`,
    `KẾT: Bớt làm theo cảm tính, | đi chắc từng bước một, | lưu lại để dùng khi cần nhé!`,
  ];
  lines.push('', _pick(ctas));
  return lines.join('\n');
}

export type DramaGenreKey = 'auto' | 'cung_dinh' | 'tong_tai' | 'dieu_tra' | 'startup' | 'phap_dinh' | 'y_khoa' | 'gia_dinh' | 'hai_doi_thuong';

export function generateCreativeDramaScript(
  genre: DramaGenreKey = 'auto',
  topic = '',
  twistStyle: 'auto' | 'undercover' | 'evidence' | 'betrayal' | 'comedy' | 'redemption' = 'auto'
): string {
  const specs: Record<string, {
    music: string;
    scenes: string[];
    roles: [string, string, string, string];
    names: string[][];
    objs: [string, string][];
    titles: string[];
  }> = {
    cung_dinh: {
      music: 'co_trang',
      scenes: ['ngự hoa viên', 'đại điện hoàng cung', 'khuê phòng', 'sân hoàng cung', 'nhà lao', 'hiệu thuốc nam'],
      roles: ['Tiểu thư xuyên không (khăn)', 'Quý phi độc ác (vòng cổ)', 'Hoàng đế (áo choàng)', 'Vương gia lạnh lùng (ghim áo)'],
      names: [['An', 'Liễu', 'Vua', 'Phong'], ['Ngọc', 'Mai', 'Hoàng', 'Khải'], ['Minh Châu', 'Chiêu Hoa', 'Vua', 'Duy']],
      objs: [['chén trà', 'TRÀ CÓ ĐỘC'], ['lệnh bài', 'THÁNH CHỈ']],
      titles: ['Bẫy Độc Trong Ngự Hoa Viên', 'Lệnh Bài Bí Ẩn Ở Đại Điện', 'Chén Trà Lật Mặt Quý Phi'],
    },
    tong_tai: {
      music: 'kich_tinh',
      scenes: ['sảnh lễ tân', 'phòng họp hội đồng đêm', 'sảnh tiệc sang trọng', 'penthouse đêm', 'hành lang văn phòng', 'ban công văn phòng'],
      roles: ['Nữ chính nghèo', 'Nữ phụ trà xanh', 'Tổng tài (ghim áo)', 'Nhà đầu tư (kính)'],
      names: [['Hạ', 'Trâm', 'Phong', 'Quân'], ['Linh', 'Nhi', 'Khôi', 'Đức'], ['Vy', 'Ngân', 'Long', 'Hùng']],
      objs: [['thẻ đen', 'CHỦ TỊCH'], ['hồ sơ mật', '500 TỶ']],
      titles: ['Vị Khách Bị Khinh Ở Sảnh Tiệc', 'Bản Hợp Đồng Đêm Khuya', 'Cú Lật Kèo Của Nữ Chủ Tịch'],
    },
    dieu_tra: {
      music: 'kinh_di_bi_an',
      scenes: ['quán cà phê mưa', 'hẻm nhỏ đêm', 'phòng thẩm vấn', 'hành lang bệnh viện đêm', 'văn phòng tăng ca đêm', 'hầm xe'],
      roles: ['Phóng viên điều tra (thẻ, mic)', 'Sát thủ (kính đen)', 'Cảnh sát / Công an', 'Kỹ sư AI (tai nghe)'],
      names: [['Trang', 'Bóng Đen', 'Sơn', 'Kiệt'], ['Kiên', 'Phong', 'Tuấn', 'Huy'], ['Hà', 'Hải', 'Minh', 'Đạt']],
      objs: [['usb', 'BẰNG CHỨNG'], ['hồ sơ mật', 'TUYỆT MẬT']],
      titles: ['Chiếc USB Dưới Màn Mưa Đêm', 'Cuộc Hẹn Bí Mật Trong Hẻm', 'Sự Thật Lúc 2 Giờ Sáng'],
    },
    startup: {
      music: 'cong_nghe',
      scenes: ['văn phòng mở', 'phòng họp kính', 'pantry văn phòng', 'sân khấu diễn thuyết', 'văn phòng tăng ca đêm', 'studio quay phim'],
      roles: ['CEO Công nghệ (ghim áo)', 'Kỹ sư AI (tai nghe)', 'Nhà đầu tư (kính)', 'MC Bản tin (mic)'],
      names: [['Minh', 'Kiệt', 'Quân', 'Linh'], ['Khôi', 'Nam', 'Bình', 'Vy'], ['Bảo', 'Tâm', 'Hùng', 'Mai']],
      objs: [['biểu đồ', 'TĂNG 400%'], ['usb', 'LÕI AI MỚI']],
      titles: ['5 Phút Trước Giờ Gọi Vốn', 'Bản Demo Bị Đánh Cắp', 'Màn Ra Mắt Chấn Động Keynote'],
    },
    phap_dinh: {
      music: 'kinh_di_bi_an',
      scenes: ['văn phòng luật sư', 'sảnh tòa án', 'tòa án', 'phòng họp kính', 'phòng thẩm vấn'],
      roles: ['Luật sư (kính)', 'Thẩm phán', 'Đại ca xã hội (kính đen)', 'CEO Công nghệ'],
      names: [['Đức', 'Chủ tọa', 'Lộc', 'Sơn'], ['Hà', 'Chủ tọa', 'Tùng', 'Minh'], ['Khang', 'Chủ tọa', 'Vũ', 'Lan']],
      objs: [['búa tòa', 'CÔNG LÝ'], ['hồ sơ mật', 'PHỤ LỤC 3']],
      titles: ['Dòng Chữ Nhỏ Cứu 20 Tỷ', 'Bằng Chứng Phút 89 Ở Tòa', 'Phiên Tòa Lật Ngược Tình Thế'],
    },
    y_khoa: {
      music: 'tram_lang',
      scenes: ['hành lang bệnh viện đêm', 'phòng cấp cứu', 'phòng khám bác sĩ', 'phòng bệnh vip', 'nhà thuốc spa'],
      roles: ['Thầy thuốc Đông y', 'Bác sĩ (kính)', 'Y tá', 'Lão gia chủ tịch'],
      names: [['Lâm', 'Sơn', 'Hà', 'Chủ tịch'], ['Minh', 'Tuấn', 'Lan', 'Ông Ba'], ['Đức', 'Hải', 'Ngọc', 'Bà Hoa']],
      objs: [['thuốc', 'THUỐC GIẢI'], ['hồ sơ mật', 'HỒ SƠ GỐC']],
      titles: ['10 Phút Sinh Tử Phòng Cấp Cứu', 'Đơn Thuốc Bị Tráo Đổi', 'Bí Mật Sau Cánh Cửa Phòng 404'],
    },
    gia_dinh: {
      music: 'lang_man',
      scenes: ['sân nhà quê tết', 'chung cư hiện đại', 'bếp hiện đại', 'ban công chung cư đêm', 'cà phê sân vườn'],
      roles: ['Mẹ quê', 'Con trai / Sinh viên nam', 'Cô dâu', 'Bố quê'],
      names: [['Mẹ', 'Nam', 'Thảo', 'Bố'], ['Bà Hoa', 'Hùng', 'Mai', 'Ông Tư'], ['Mẹ', 'Tuấn', 'Lan', 'Bố']],
      objs: [['phong bì', 'TIỀN TÍCH CÓP'], ['tiền', 'TIẾT KIỆM']],
      titles: ['Chiếc Phong Bì Đêm Giao Thừa', 'Bữa Cơm Cuối Năm Lặng Lẽ', 'Lời Xin Lỗi Muộn Màng'],
    },
    hai_doi_thuong: {
      music: 'hai_huoc',
      scenes: ['quán phở việt', 'cà phê sân vườn', 'lớp học hiện đại', 'ký túc xá sinh viên', 'bếp hiện đại', 'pantry văn phòng'],
      roles: ['Streamer / Reviewer (tai nghe)', 'Chủ quán phở Việt', 'Sinh viên nam', 'Bạn cùng phòng'],
      names: [['Vy', 'Chú Tùng', 'Hùng', 'Bảo'], ['Linh', 'Bác Ba', 'Nam', 'Tuấn'], ['Trang', 'Chủ quán', 'Khoa', 'Huy']],
      objs: [['chén trà', 'TRÀ ĐẶC BIỆT'], ['tiền', 'HÓA ĐƠN 50K']],
      titles: ['Cú Quay Xe Của Reviewer', 'Tô Phở 35K Gây Sốt', 'Hiểu Lầm Khó Đỡ Trong Pantry'],
    },
  };
  const keys = Object.keys(specs);
  const twists = ['undercover', 'evidence', 'betrayal', 'comedy', 'redemption'];
  let gKey = genre === 'auto' ? _pick(keys) : genre;
  let tw = twistStyle === 'auto' ? _pick(twists) : twistStyle;
  let combo = `${gKey}|${tw}`;
  if (combo === _lastDramaCombo) {
    gKey = _pick(keys.filter((k) => k !== gKey));
    tw = _pick(twists.filter((k) => k !== tw));
    combo = `${gKey}|${tw}`;
  }
  _lastDramaCombo = combo;

  const sp = specs[gKey] || specs.tong_tai;
  const [nA, nB, nC, nD] = _pick(sp.names);
  const scPick = _shuffle(sp.scenes).slice(0, 3);
  const [objKey, objTxt] = _pick(sp.objs);
  const title = (topic || '').trim() || _pick(sp.titles);
  const isRoyal = gKey === 'cung_dinh';
  const honorific = isRoyal ? 'Bệ hạ' : 'Sếp';
  const openActA = isRoyal ? 'cầm quạt' : tw === 'comedy' ? 'vẫy tay' : 'bước tới';
  const openActB = isRoyal ? 'chắp tay' : 'đập bàn';

  const twistLine =
    tw === 'undercover'
      ? `${nC} (lạnh, bước tới): Khoan đã! Người các vị đang khinh chính là chủ thực sự của cả dự án này.`
      : tw === 'evidence'
      ? `${nD} (cười, đưa giấy): Toàn bộ bản gốc và ghi âm đã được gửi đi trước khi các người kịp xóa dấu vết.`
      : tw === 'betrayal'
      ? `${nB} (sốc, lùi lại): Khoan... chẳng lẽ ${nD} đã cấu kết với bên ngoài từ đầu sao?!`
      : tw === 'comedy'
      ? `${nC} (cười lớn, vỗ tay): Hết hồn chưa! Tụi này chỉ đang quay thử xem ai giữ được bình tĩnh thôi!`
      : `${nB} (khóc, quỳ): Tôi sai rồi... chỉ vì nóng vội muốn thắng nên mới làm liều.`;

  return `TÊN: ${title}
NHẠC: ${sp.music}
VAI: ${nA} = ${sp.roles[0]}; ${nB} = ${sp.roles[1]}; ${nC} = ${sp.roles[2]}; ${nD} = ${sp.roles[3]}

CẢNH: ${scPick[0]}
CÓ: ${nB} (vênh); ${nA} (lạnh); ${nC} (bình thường)
${nB} (giận, ${openActA}): Đứng lại! Ai cho phép ngươi tự tiện xuất hiện ở đây?
${nA} (bình thường, khoanh tay): Bình tĩnh đi. Người cần giải thích trước mặt ${honorific} không phải tôi đâu.
${nB} (vênh, chỉ tay): Gan to thật, còn dám lớn tiếng cãi lại trước mặt mọi người à?
${nC} (nghiêm, ${openActB}): Đủ rồi! Chuyện này không thể nói suông. Đưa bằng chứng lên đây xem nào!
HÌNH: ${objKey} (${objTxt})

CẢNH: ${scPick[1]}
CÓ: ${nC} (nghiêm); ${nB} (lo); ${nA} (bình thường)
VÀO: ${nD}
${nD} (lạnh, đưa giấy): Tôi đã kiểm tra toàn bộ. Sự thật hoàn toàn ngược lại với lời ${nB} vừa nói!
${twistLine}
${nB} (sốc, ôm đầu): Không... không thể nào! Sao lại lộ nhanh đến thế này?!
${nA} (cười, quay lưng): Đời này muốn đi đường dài thì đừng bao giờ dùng chiêu bẩn.

CẢNH: ${scPick[2]}
CÓ: ${nA} (cười); ${nC} (ấm áp); ${nD} (cười)
${nC} (ấm áp, vỗ tay): Quyết đoán và bản lĩnh lắm! Từ hôm nay mọi thứ sang trang mới rồi.
${nD} (cười, nâng ly): Chúc mừng cả nhóm! Đợt tới nhớ báo sớm để tôi chuẩn bị nhé.
${nA} (cười, vẫy tay): Cứ yên tâm, sự thật luôn có cách tự lên tiếng đúng lúc!

KẾT: ${tw === 'comedy' ? 'Bình tĩnh nghe cho hết chuyện | Đừng vội kết luận kẻo quê!' : 'Bản lĩnh và sự thật | Luôn chiến thắng chiêu trò'}`;
}

// ================= DANH MỤC BỐI CẢNH & NHÂN VẬT =================
export const STORY_SCENES_CATALOG: { id: string; label: string; group: string; time?: SceneTime; illustrated?: boolean; thumbUrl?: string; isNew?: boolean }[] = [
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
  { id: 'can_ho_penthouse', label: 'Căn hộ Penthouse sang trọng', group: 'Nhà ở & Chung cư', isNew: true },
  // 20 bối cảnh nhiều góc quay mới
  { id: 'van_phong_dem', label: 'Văn phòng tăng ca đêm', group: 'Văn phòng (Nhiều góc)', isNew: true },
  { id: 'van_phong_open_space', label: 'Văn phòng mở / Startup (Kanban)', group: 'Văn phòng (Nhiều góc)', isNew: true },
  { id: 'van_phong_hanh_lang', label: 'Hành lang văn phòng & thang máy', group: 'Văn phòng (Nhiều góc)', isNew: true },
  { id: 'van_phong_le_tan', label: 'Sảnh lễ tân công ty', group: 'Văn phòng (Nhiều góc)', isNew: true },
  { id: 'van_phong_pantry', label: 'Pantry văn phòng / Góc cà phê', group: 'Văn phòng (Nhiều góc)', isNew: true },
  { id: 'van_phong_ban_cong', label: 'Ban công văn phòng buổi chiều', group: 'Văn phòng (Nhiều góc)', isNew: true },
  { id: 'phong_hop_kinh', label: 'Phòng họp vách kính sáng', group: 'Phòng họp (Nhiều góc)', isNew: true },
  { id: 'phong_hop_hoi_dong', label: 'Phòng họp hội đồng VIP', group: 'Phòng họp (Nhiều góc)', isNew: true },
  { id: 'phong_hop_nho', label: 'Phòng họp nhỏ / Phỏng vấn 1-1', group: 'Phòng họp (Nhiều góc)', isNew: true },
  { id: 'cafe_cua_so_mua', label: 'Quán cà phê cửa sổ mưa', group: 'Cà phê & Nhà hàng', isNew: true },
  { id: 'cafe_san_vuon', label: 'Cà phê sân vườn ngoài trời', group: 'Cà phê & Nhà hàng', isNew: true },
  { id: 'cafe_quay_bar', label: 'Quầy pha chế cà phê / Tiệm bánh', group: 'Cà phê & Nhà hàng', isNew: true },
  { id: 'hanh_lang_benh_vien_dem', label: 'Hành lang bệnh viện ca đêm', group: 'Bệnh viện & Y tế', isNew: true },
  { id: 'phong_kham_bac_si', label: 'Phòng khám bác sĩ (X-quang)', group: 'Bệnh viện & Y tế', isNew: true },
  { id: 'chung_cu_hien_dai', label: 'Phòng khách chung cư hiện đại', group: 'Nhà ở & Chung cư', isNew: true },
  { id: 'phong_bep_hien_dai', label: 'Phòng bếp hiện đại', group: 'Nhà ở & Chung cư', isNew: true },
  { id: 'phong_lam_viec_tai_nha', label: 'Phòng làm việc tại nhà (Home Office)', group: 'Nhà ở & Chung cư', isNew: true },
  { id: 'trong_xe_hoi', label: 'Trong xe hơi đêm', group: 'Xe & Đường phố', isNew: true },
  { id: 'hem_nho_dem', label: 'Hẻm nhỏ đêm', group: 'Xe & Đường phố', isNew: true },
  { id: 'phong_tham_van', label: 'Phòng thẩm vấn / Điều tra', group: 'Pháp lý & Khách sạn', isNew: true },
  { id: 'khoang_may_bay', label: 'Khoang máy bay (Wi-Fi)', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'buong_lai', label: 'Buồng lái phi công', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'vu_tru', label: 'Vũ trụ & Vệ tinh', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'may_bay_cat_lop', label: 'Mặt cắt máy bay trên mây', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'tram_phat_song', label: 'Trạm phát sóng & Đồi xanh', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'xom_nha_cua_so', label: 'Khu xóm nhiều cửa sổ', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'nen_tia_sang', label: 'Nền tia sáng truyện tranh', group: 'Khoa học & Giải thích', isNew: true },
  { id: 'phong_khach', label: 'Phòng khách nhà mình', group: 'Gia đình & Đời sống' },
  { id: 'phong_ngu', label: 'Phòng ngủ đêm', group: 'Gia đình & Đời sống' },
  { id: 'pho_viet', label: 'Phố Việt Nam', group: 'Gia đình & Đời sống' },
  { id: 'cho', label: 'Chợ dân sinh', group: 'Gia đình & Đời sống' },
  { id: 'tra_da', label: 'Quán trà đá vỉa hè', group: 'Gia đình & Đời sống' },
  { id: 'nha_que', label: 'Sân nhà quê', group: 'Gia đình & Đời sống' },
  { id: 'san_bay', label: 'Sân bay Việt Nam', group: 'Đời sống & Du lịch' },
  { id: 'lop_hoc', label: 'Lớp học / Giảng đường', group: 'Học tập & Công việc' },
  { id: 'ky_tuc_xa', label: 'Phòng trọ / Ký túc xá', group: 'Gia đình & Đời sống' },
  { id: 'pho_dai', label: 'Phố đêm Việt Nam', group: 'Đời sống & Du lịch' },
  { id: 'cho_dem', label: 'Chợ đêm Việt Nam', group: 'Đời sống & Du lịch' },
  { id: 'thap_phan', label: 'Phố cổ Hội An', group: 'Đời sống & Du lịch' },
  { id: 'xuong_dai_loan', label: 'Xưởng sản xuất Việt Nam', group: 'Học tập & Công việc' },
  { id: 'cong_vien', label: 'Công viên', group: 'Đời sống & Du lịch' },
  { id: 'thu_vien', label: 'Thư viện', group: 'Học tập & Công việc' },
  { id: 'bep_quan', label: 'Bếp quán ăn', group: 'Gia đình & Đời sống' },
  { id: 'benh_vien', label: 'Bệnh viện', group: 'Khác' },
  { id: 'san_khau', label: 'Sân khấu tối ẩn dụ', group: 'Khác' },
];
const _illIdsStory = new Set(ILLUSTRATED_SCENES.map((s) => s.id));
for (let i = STORY_SCENES_CATALOG.length - 1; i >= 0; i--) {
  if (_illIdsStory.has(STORY_SCENES_CATALOG[i].id)) STORY_SCENES_CATALOG.splice(i, 1);
}
const _legacyStoryIds = new Set(STORY_SCENES_CATALOG.map((s) => s.id));
ILLUSTRATED_SCENES.slice().reverse().forEach((s) => {
  if (!_legacyStoryIds.has(s.id)) {
    STORY_SCENES_CATALOG.unshift({
      id: s.id,
      label: s.label,
      group: s.group,
      time: s.time,
      illustrated: true,
      thumbUrl: s.thumbUrl,
      isNew: s.isNew,
    });
    _legacyStoryIds.add(s.id);
  }
});
STORY_SCENES_ALL.forEach((s) => {
  if (!_legacyStoryIds.has(s.id)) {
    STORY_SCENES_CATALOG.push(s as any);
  }
});

export const STORY_BLOCKS = [
  { label: 'BẢNG số liệu', snippet: '\nBẢNG: Tiêu đề bảng\n+ Mục một = 10 triệu\n+ Mục hai = 5 triệu\nKỂ: Nhìn vào bảng này là thấy ngay.\n' },
  { label: 'SO SÁNH', snippet: '\nSO SÁNH: Cách cũ | Cách mới\n+ Mất 3 giờ | Mất 5 phút\n+ Tốn chi phí | Tự động hóa\nKỂ: Chênh lệch là rất rõ ràng.\n' },
  { label: 'HÓA ĐƠN', snippet: '\nHÓA ĐƠN: Chi tiêu tháng này | ghi chú: thực tế\n+ Thu nhập = +15 triệu\n+ Tiền nhà = -4 triệu\n+ Ăn uống = -5 triệu\n+ Còn lại = 6 triệu\nKỂ: Nhìn tờ hóa đơn mới giật mình.\n' },
  { label: 'THẺ cảnh báo', snippet: '\nTHẺ: Tiêu đề nổi bật | Dòng nhấn 1 | Dòng nhấn 2 | Kết luận\nKỂ: Đây là điểm quan trọng nhất cần nhớ.\n' },
  { label: 'ĐÁ RƠI', snippet: '\nĐÁ RƠI:\n+ Áp lực 1\nKỂ: Việc đầu tiên ập đến.\n+ Áp lực 2\nKỂ: Chưa xong đã tới việc thứ hai.\nHẤT ĐÁ\nKỂ: Nhưng khi bình tĩnh lại, mọi thứ đều có cách.\n' },
  { label: 'NGÃ RẼ', snippet: '\nNGÃ RẼ: Bỏ cuộc | Kiên trì\nKỂ: Đứng trước hai lựa chọn khó khăn.\n' },
  { label: 'BẬC THANG', snippet: '\nBẬC THANG: Lộ trình 3 bước\n+ Bước 1: Học nền tảng\n+ Bước 2: Thực hành\n+ Bước 3: Bứt phá\nKỂ: Cứ đi từng bước chắc chắn.\n' },
  { label: 'CÂN BẰNG', snippet: '\nCÂN BẰNG: Đánh đổi thực tế\n+ Ngắn hạn = 30\n+ Dài hạn = 70\nKỂ: Nhìn hai đĩa cân là thấy bên nào nặng hơn.\n' },
  { label: 'VÒNG TRÒN', snippet: '\nVÒNG TRÒN: Phân bổ thời gian\n+ Học & làm = 50%\n+ Nghỉ ngơi = 30%\n+ Giải trí = 20%\nKỂ: Tỷ lệ này quyết định năng lượng cả ngày.\n' },
  { label: 'PHỄU', snippet: '\nPHỄU: Hành trình chuyển đổi\n+ 10.000 lượt xem\n+ 1.200 lượt lưu\n+ 150 khách hỏi\n+ 35 đơn chốt\nKỂ: Đi qua từng tầng, chỉ người thật sự cần mới ở lại.\n' },
  { label: 'TRÍCH DẪN', snippet: '\nTRÍCH DẪN: Đừng đợi hoàn hảo mới bắt đầu, hãy bắt đầu để hoàn thiện.\n+ Khuyết danh\nKỂ: Một câu ngắn gọn nhưng đáng nhớ.\n' },
  { label: 'TIN NHẮN', snippet: '\nTIN NHẮN: Nhóm bạn thân\n+ Minh: Tối nay đi cà phê không?\n+ Lan: Chốt luôn, mình qua đón nhé!\n+ Minh: Ok, đúng 7 giờ gặp.\nKỂ: Chỉ vài dòng tin nhắn là hiểu câu chuyện.\n' },
  { label: 'KIM TỰ THÁP', snippet: '\nKIM TỰ THÁP: Tháp ưu tiên\n+ Mục tiêu lớn\n+ Thói quen hằng ngày\n+ Sức khỏe nền tảng\nKỂ: Đỉnh tháp chỉ vững khi phần đáy đủ chắc.\n' },
  { label: 'ĐỒNG HỒ', snippet: '\nĐỒNG HỒ: Mức độ tập trung\n+ Giá trị = 82%\n+ Đánh giá = Rất cao\nKỂ: Kim đồng hồ chỉ thẳng vào vùng cần chú ý.\n' },
  { label: 'SƠ ĐỒ', snippet: '\nSƠ ĐỒ: Quy trình 4 bước\n+ Ý tưởng\n+ Kịch bản\n+ Dựng video\n+ Đăng kênh\nKỂ: Làm đúng quy trình thì vừa nhanh vừa đều.\n' },
  { label: 'ĐIỆN THOẠI', snippet: '\nĐIỆN THOẠI: Cài đặt chuyến bay\n+ Chế độ máy bay = BẬT\n+ Wi-Fi trên tàu bay = BẬT\n+ Mạng di động 5G = TẮT\nKỂ: Nhìn màn hình bật tắt là hiểu ngay nguyên lý.\n' },
  { label: 'NHÂN HÓA', snippet: '\nNHÂN HÓA: Hai kiểu phát sóng\n+ Cột sóng = Gọi xa bằng loa lớn\n+ Wi-Fi = Nói gần rất nhẹ nhàng\nKỂ: Ví von đồ vật thành nhân vật thì cực dễ nhớ.\n' },
  { label: 'PHÁT SÓNG', snippet: '\nPHÁT SÓNG: Cơ chế lan truyền\n+ Đích = Trạm 1, Trạm 2, Trạm 3\n+ Tiếng = ALÔÔÔ!\nKỂ: Nguồn phát tỏa vòng sóng xuống nhiều trạm thu cùng lúc.\n' },
  { label: 'MẶT CẮT', snippet: '\nMẶT CẮT: Wi-Fi hoạt động ra sao?\n+ Lớp trên = Vệ tinh quỹ đạo\n+ Giữa = Ăng-ten nóc máy bay\n+ Lớp dưới = Hành khách lướt mạng\nKỂ: Bóc tách từng lớp giúp người xem hiểu trong 3 giây.\n' },
  { label: 'BÓNG NGHĨ', snippet: '\nBÓNG NGHĨ: Tóm lại cần nhớ gì?\n+ Ý chính 1 = Nguyên nhân cốt lõi\n+ Ý chính 2 = Giải pháp đơn giản\nKỂ: Một đám mây suy nghĩ gói gọn trọn vẹn câu trả lời.\n' },
  { label: 'HỎI ĐÁP', snippet: '\nHỎI ĐÁP: Chốt nhanh 10 giây\n+ Hỏi = Có thật sự hiệu quả không?\n+ Đáp = Hoàn toàn hiệu quả và an toàn!\n+ Chốt = Thử áp dụng ngay hôm nay!\nKỂ: Hỏi đáp đối lập giữ nhịp xem đến giây cuối.\n' },
];

export const DRAMA_CHARACTERS = [
  { group: 'SÁNG TẠO · TRUYỀN THÔNG · CHUYÊN GIA (MỚI)', items: [
    { id: 'nha_dau_tu', label: 'Nhà đầu tư' },
    { id: 'co_giao_tre', label: 'Cô giáo trẻ' },
    { id: 'ky_su_ai', label: 'Kỹ sư AI' },
    { id: 'bac_si_tam_ly', label: 'Chuyên gia tâm lý' },
    { id: 'ca_si', label: 'Ca sĩ thần tượng' },
    { id: 'nha_thiet_ke', label: 'Nhà thiết kế' },
    { id: 'nha_bao', label: 'Phóng viên điều tra' },
    { id: 'phi_cong', label: 'Cơ trưởng phi công' },
    { id: 'kien_truc_su', label: 'Kiến trúc sư' },
    { id: 'chu_shop', label: 'Chủ shop thời trang' },
  ]},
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
  { group: 'CUNG ĐÌNH & CỔ TRANG ĐẠI VIỆT', items: [
    { id: 'hoang_de', label: 'Hoàng đế' },
    { id: 'hoang_hau', label: 'Hoàng hậu' },
    { id: 'vuong_gia', label: 'Vương gia lạnh lùng' },
    { id: 'tieu_thu', label: 'Tiểu thư xuyên không' },
    { id: 'quy_phi', label: 'Quý phi độc ác' },
    { id: 'thai_tu', label: 'Thái tử' },
    { id: 'cung_nu', label: 'Cung nữ / Thị nữ' },
    { id: 'thai_giam', label: 'Thái giám / Quan hầu' },
    { id: 'tuong_quan', label: 'Tướng quân / Thị vệ' },
  ]},
  { group: 'TRUYỀN THỐNG & NGHỀ NGHIỆP VIỆT NAM', items: [
    { id: 'ao_dai_nam', label: 'Áo dài nam Việt Nam' },
    { id: 'ao_dai_nu', label: 'Áo dài nữ Việt Nam' },
    { id: 'ao_dai_trang', label: 'Nữ sinh áo dài trắng' },
    { id: 'co_gai_non_la', label: 'Cô gái nón lá' },
    { id: 'doanh_nhan_nu', label: 'Doanh nhân áo dài gấm' },
    { id: 'cong_an', label: 'Cảnh sát / Công an' },
    { id: 'tham_phan', label: 'Thẩm phán / Chủ tọa' },
    { id: 'tai_xe', label: 'Tài xế công nghệ' },
    { id: 'nong_dan', label: 'Bác nông dân' },
    { id: 'than_y', label: 'Thầy thuốc Đông y' },
  ]},
  { group: 'SINH VIÊN & ĐỜI THƯỜNG VIỆT NAM', items: [
    { id: 'dhs_nam', label: 'Sinh viên nam' },
    { id: 'dhs_nu', label: 'Sinh viên nữ' },
    { id: 'dhs_nam_nha', label: 'Sinh viên nam ở nhà' },
    { id: 'dhs_nu_nha', label: 'Sinh viên nữ ở nhà' },
    { id: 'ban_cung_phong', label: 'Bạn cùng phòng' },
    { id: 'tu_van_vien', label: 'Chuyên viên tư vấn' },
    { id: 'chu_quan', label: 'Chủ quán phở Việt' },
    { id: 'me_que', label: 'Mẹ quê' },
    { id: 'bo_que', label: 'Bố quê' },
    { id: 'co_hang_xom', label: 'Cô hàng xóm' },
    { id: 'ong_hang_xom', label: 'Ông hàng xóm' },
  ]},
  { group: 'VAI PHỤ KỊCH TÍNH & GIA ĐÌNH (ĐỦ 71 VAI)', items: [
    { id: 'chang_re', label: 'Chàng rể bị khinh' },
    { id: 'quan_gia', label: 'Quản gia' },
    { id: 'dai_ca', label: 'Đại ca xã hội' },
    { id: 'bao_mau', label: 'Bảo mẫu' },
    { id: 'y_ta', label: 'Y tá' },
    { id: 'be_trai', label: 'Bé trai thiên tài' },
    { id: 'be_gai', label: 'Bé gái' },
    { id: 'su_phu', label: 'Thầy cố vấn' },
    { id: 'chien_than', label: 'Chiến thần' },
    { id: 'sat_thu', label: 'Sát thủ' },
    { id: 'bao_ve', label: 'Bảo vệ' },
  ]},
];

export const DRAMA_SCENES: { id: string; keyword: string; label: string; group: string; time?: SceneTime; illustrated?: boolean; thumbUrl?: string; isNew?: boolean }[] = [
  // Văn phòng (Nhiều góc — chống trùng lặp)
  { id: 'proc/van_phong_hien_dai', keyword: 'văn phòng hiện đại', label: 'Văn phòng hiện đại (kính panorama)', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/van_phong_open_space', keyword: 'văn phòng mở', label: 'Văn phòng mở / Startup (Kanban)', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/van_phong_hanh_lang', keyword: 'hành lang văn phòng', label: 'Hành lang văn phòng & thang máy', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/van_phong_le_tan', keyword: 'sảnh lễ tân', label: 'Sảnh lễ tân công ty hạng A', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/van_phong_pantry', keyword: 'pantry văn phòng', label: 'Pantry văn phòng / Góc cà phê', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/van_phong_ban_cong', keyword: 'ban công văn phòng', label: 'Ban công văn phòng buổi chiều', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/van_phong_dem', keyword: 'văn phòng đêm', label: 'Văn phòng tăng ca đêm', group: 'Văn phòng (Nhiều góc)' },
  { id: 'proc/phong_giam_doc_goc_nghieng', keyword: 'phòng giám đốc', label: 'Phòng giám đốc góc nghiêng', group: 'Văn phòng (Nhiều góc)' },
  { id: 'phong_tong_tai', keyword: 'phòng tổng tài', label: 'Phòng tổng tài', group: 'Văn phòng (Nhiều góc)' },
  // Phòng họp (Nhiều góc)
  { id: 'phong_hop', keyword: 'phòng họp công ty', label: 'Phòng họp công ty (chuẩn)', group: 'Phòng họp (Nhiều góc)' },
  { id: 'proc/phong_hop_kinh', keyword: 'phòng họp kính', label: 'Phòng họp vách kính sáng', group: 'Phòng họp (Nhiều góc)' },
  { id: 'proc/phong_hop_hoi_dong', keyword: 'phòng họp hội đồng', label: 'Phòng họp hội đồng VIP', group: 'Phòng họp (Nhiều góc)' },
  { id: 'proc/phong_hop_nho', keyword: 'phòng họp nhỏ', label: 'Phòng họp nhỏ / Phỏng vấn 1-1', group: 'Phòng họp (Nhiều góc)' },
  // Cà phê & Nhà hàng (Nhiều góc)
  { id: 'quan_ca_phe', keyword: 'quán cà phê', label: 'Quán cà phê (chuẩn)', group: 'Cà phê & Nhà hàng' },
  { id: 'proc/cafe_cua_so_mua', keyword: 'quán cà phê mưa', label: 'Quán cà phê cửa sổ mưa', group: 'Cà phê & Nhà hàng' },
  { id: 'proc/cafe_san_vuon', keyword: 'cà phê sân vườn', label: 'Cà phê sân vườn ngoài trời', group: 'Cà phê & Nhà hàng' },
  { id: 'proc/cafe_quay_bar', keyword: 'quầy cà phê', label: 'Quầy pha chế / Tiệm bánh', group: 'Cà phê & Nhà hàng' },
  { id: 'proc/nha_hang_sang', keyword: 'nhà hàng sang', label: 'Nhà hàng fine dining', group: 'Cà phê & Nhà hàng' },
  { id: 'proc/quan_an_viet', keyword: 'quán ăn việt', label: 'Quán phở / Quán ăn Việt', group: 'Cà phê & Nhà hàng' },
  { id: 'proc/quan_tra_sua_viet', keyword: 'quán trà sữa', label: 'Quán trà sữa Việt Nam', group: 'Cà phê & Nhà hàng' },
  { id: 'cu/quan_nhau', keyword: 'quán nhậu', label: 'Quán nhậu bình dân', group: 'Cà phê & Nhà hàng' },
  { id: 'cu/bep_quan', keyword: 'bếp nhà hàng', label: 'Bếp quán / Bếp nhà hàng', group: 'Cà phê & Nhà hàng' },
  // Bệnh viện & Y tế (Nhiều góc)
  { id: 'phong_benh_vip', keyword: 'phòng bệnh VIP', label: 'Phòng bệnh VIP', group: 'Bệnh viện & Y tế' },
  { id: 'cu/benh_vien', keyword: 'hành lang bệnh viện', label: 'Hành lang bệnh viện sáng', group: 'Bệnh viện & Y tế' },
  { id: 'proc/hanh_lang_benh_vien_dem', keyword: 'hành lang bệnh viện đêm', label: 'Hành lang bệnh viện ca đêm', group: 'Bệnh viện & Y tế' },
  { id: 'proc/phong_kham_bac_si', keyword: 'phòng khám bác sĩ', label: 'Phòng khám bác sĩ (X-quang)', group: 'Bệnh viện & Y tế' },
  { id: 'proc/phong_cap_cuu', keyword: 'phòng cấp cứu', label: 'Phòng cấp cứu / ICU', group: 'Bệnh viện & Y tế' },
  // Nhà ở & Chung cư (Nhiều góc)
  { id: 'biet_thu_trong', keyword: 'biệt thự', label: 'Phòng khách biệt thự', group: 'Nhà ở & Chung cư' },
  { id: 'cong_biet_thu_mua', keyword: 'cổng biệt thự', label: 'Cổng biệt thự đêm mưa', group: 'Nhà ở & Chung cư' },
  { id: 'proc/chung_cu_hien_dai', keyword: 'chung cư hiện đại', label: 'Phòng khách chung cư hiện đại', group: 'Nhà ở & Chung cư' },
  { id: 'proc/penthouse', keyword: 'penthouse', label: 'Căn hộ Penthouse đêm', group: 'Nhà ở & Chung cư' },
  { id: 'proc/phong_bep_hien_dai', keyword: 'bếp hiện đại', label: 'Phòng bếp hiện đại', group: 'Nhà ở & Chung cư' },
  { id: 'proc/phong_lam_viec_tai_nha', keyword: 'phòng làm việc tại nhà', label: 'Góc làm việc tại nhà (Home Office)', group: 'Nhà ở & Chung cư' },
  { id: 'proc/ban_cong_chung_cu_dem', keyword: 'ban công chung cư', label: 'Ban công chung cư đêm', group: 'Nhà ở & Chung cư' },
  { id: 'proc/hanh_lang_chung_cu', keyword: 'hành lang chung cư', label: 'Hành lang chung cư / Cửa căn hộ', group: 'Nhà ở & Chung cư' },
  { id: 'cu/phong_khach', keyword: 'phòng khách', label: 'Phòng khách gia đình', group: 'Nhà ở & Chung cư' },
  { id: 'cu/phong_ngu', keyword: 'phòng ngủ', label: 'Phòng ngủ', group: 'Nhà ở & Chung cư' },
  // Xe & Đường phố
  { id: 'proc/trong_xe_hoi', keyword: 'trong xe hơi', label: 'Trong xe hơi sang đêm', group: 'Xe & Đường phố' },
  { id: 'proc/bai_do_xe_ngam', keyword: 'bãi đỗ xe ngầm', label: 'Bãi đỗ xe tầng hầm B2', group: 'Xe & Đường phố' },
  { id: 'ham_xe', keyword: 'hầm xe', label: 'Hầm để xe (chuẩn)', group: 'Xe & Đường phố' },
  { id: 'proc/hem_nho_dem', keyword: 'hẻm nhỏ đêm', label: 'Hẻm nhỏ đêm kịch tính', group: 'Xe & Đường phố' },
  { id: 'proc/san_thuong_hoang_hon', keyword: 'sân thượng hoàng hôn', label: 'Sân thượng hoàng hôn', group: 'Xe & Đường phố' },
  { id: 'proc/cong_vien_chieu', keyword: 'công viên chiều', label: 'Công viên nắng chiều', group: 'Xe & Đường phố' },
  { id: 'proc/bo_bien_hoang_hon', keyword: 'bờ biển hoàng hôn', label: 'Bờ biển hoàng hôn', group: 'Xe & Đường phố' },
  { id: 'cu/cong_vien', keyword: 'công viên', label: 'Công viên (chuẩn)', group: 'Xe & Đường phố' },
  { id: 'cu/pho_mua_bao', keyword: 'phố mưa bão', label: 'Phố mưa bão', group: 'Xe & Đường phố' },
  { id: 'proc/toa_tau_metro_vn', keyword: 'tàu điện', label: 'Toa tàu Metro Việt Nam', group: 'Xe & Đường phố' },
  { id: 'proc/pho_dem_viet', keyword: 'phố đêm việt nam', label: 'Phố đêm Việt Nam', group: 'Xe & Đường phố' },
  { id: 'proc/cho_dem_viet', keyword: 'chợ đêm việt nam', label: 'Chợ đêm Việt Nam', group: 'Xe & Đường phố' },
  { id: 'proc/trung_tam_sai_gon', keyword: 'trung tâm sài gòn', label: 'Trung tâm Sài Gòn', group: 'Xe & Đường phố' },
  { id: 'cu/pho_viet', keyword: 'phố việt nam', label: 'Đường phố Việt Nam', group: 'Xe & Đường phố' },
  // Pháp lý & Khách sạn
  { id: 'proc/toa_an', keyword: 'tòa án', label: 'Tòa án / Pháp đình', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/hanh_lang_toa_an', keyword: 'sảnh tòa án', label: 'Sảnh / Hành lang tòa án', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/van_phong_luat_su', keyword: 'văn phòng luật sư', label: 'Văn phòng luật sư', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/phong_tham_van', keyword: 'phòng thẩm vấn', label: 'Phòng thẩm vấn / Điều tra', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/sanh_khach_san', keyword: 'sảnh khách sạn', label: 'Sảnh khách sạn 5 sao', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/phong_khach_san_dem', keyword: 'phòng khách sạn đêm', label: 'Phòng khách sạn Suite đêm', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/sanh_hanh_chinh_vn', keyword: 'cơ quan nhà nước', label: 'Sảnh hành chính / Cơ quan VN', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/ngan_hang_viet', keyword: 'ngân hàng', label: 'Quầy giao dịch ngân hàng VN', group: 'Pháp lý & Khách sạn' },
  { id: 'proc/nha_thuoc_viet', keyword: 'nhà thuốc', label: 'Nhà thuốc / Quầy dược VN', group: 'Bệnh viện & Y tế' },
  { id: 'proc/ky_tuc_xa_viet', keyword: 'ký túc xá', label: 'Phòng trọ / Ký túc xá VN', group: 'Nhà ở & Chung cư' },
  // Kinh doanh, Công nghệ & Thương mại
  { id: 'proc/studio_quay_phim', keyword: 'studio quay phim', label: 'Studio Podcast / Quay phim', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/san_giao_dich', keyword: 'sàn giao dịch', label: 'Sàn giao dịch / Tài chính', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/phong_lab_ai', keyword: 'phòng lab ai', label: 'Phòng Lab AI / Công nghệ', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/san_khau_dien_thuyet', keyword: 'sân khấu diễn thuyết', label: 'Sân khấu Keynote', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/phong_livestream', keyword: 'phòng livestream', label: 'Phòng Livestream bán hàng', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/truong_quay_thoi_su', keyword: 'trường quay thời sự', label: 'Trường quay thời sự 24H', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/khoang_may_bay', keyword: 'khoang máy bay', label: 'Khoang máy bay (trong chuyến bay)', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/cua_hang_thoi_trang', keyword: 'cửa hàng thời trang', label: 'Cửa hàng thời trang / Boutique', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/phong_tam_ly', keyword: 'phòng tâm lý', label: 'Phòng tư vấn tâm lý', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/phong_gym', keyword: 'phòng gym', label: 'Phòng gym / Tập luyện', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/showroom_oto', keyword: 'showroom ô tô', label: 'Showroom siêu xe / Ô tô', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/nha_sach_hien_dai', keyword: 'nhà sách hiện đại', label: 'Nhà sách / Thư viện hiện đại', group: 'Kinh doanh & Công nghệ' },
  { id: 'proc/lop_hoc_hien_dai', keyword: 'lớp học hiện đại', label: 'Giảng đường / Lớp học hiện đại', group: 'Kinh doanh & Công nghệ' },
  // Tổng tài & Kịch tính
  { id: 'le_duong', keyword: 'lễ đường', label: 'Lễ đường đám cưới', group: 'Tổng tài & Kịch tính' },
  { id: 'sanh_tiec', keyword: 'sảnh tiệc sang trọng', label: 'Sảnh tiệc sang trọng', group: 'Tổng tài & Kịch tính' },
  { id: 'nha_kho_hoang', keyword: 'nhà kho hoang', label: 'Nhà kho hoang', group: 'Tổng tài & Kịch tính' },
  // Việt Nam: Văn hóa, Du lịch & Đời thường
  { id: 'proc/pho_co_hoi_an', keyword: 'phố cổ hội an', label: 'Phố cổ Hội An (đèn lồng)', group: 'Việt Nam & Du lịch' },
  { id: 'cu/san_bay', keyword: 'sân bay', label: 'Sân bay Việt Nam', group: 'Việt Nam & Du lịch' },
  { id: 'cu/nha_que', keyword: 'nhà quê', label: 'Sân nhà quê Việt Nam', group: 'Việt Nam & Du lịch' },
  { id: 'cu/lang_que', keyword: 'làng quê', label: 'Làng quê Việt Nam', group: 'Việt Nam & Du lịch' },
  { id: 'cu/cho', keyword: 'chợ dân sinh', label: 'Chợ dân sinh Việt Nam', group: 'Việt Nam & Du lịch' },
  { id: 'cu/bien_dai', keyword: 'bãi biển', label: 'Bãi biển Việt Nam', group: 'Việt Nam & Du lịch' },
  { id: 'cu/doi_che', keyword: 'đà lạt', label: 'Đồi chè / Cao nguyên Đà Lạt', group: 'Việt Nam & Du lịch' },
];
const _illIdsDrama = new Set(ILLUSTRATED_SCENES.map((s) => s.id));
for (let i = DRAMA_SCENES.length - 1; i >= 0; i--) {
  if (_illIdsDrama.has(DRAMA_SCENES[i].id)) DRAMA_SCENES.splice(i, 1);
}
const _legacyDramaIds = new Set(DRAMA_SCENES.map((s) => s.id));
ILLUSTRATED_SCENES.slice().reverse().forEach((s) => {
  if (!_legacyDramaIds.has(s.id)) {
    DRAMA_SCENES.unshift({
      id: s.id,
      keyword: s.keyword,
      label: s.label,
      group: s.group,
      time: s.time,
      illustrated: true,
      thumbUrl: s.thumbUrl,
      isNew: s.isNew,
    });
    _legacyDramaIds.add(s.id);
  }
});
DRAMA_SCENES_ALL.forEach((s) => {
  if (!_legacyDramaIds.has(s.id)) {
    DRAMA_SCENES.push(s);
  }
});

export const DRAMA_EMOTIONS = [
  'bình thường', 'cười', 'lạnh', 'nghiêm', 'giận', 'sốc', 'lo', 'khóc', 'buồn', 'vênh', 'ngạc nhiên', 'ấm áp',
  'cười đểu', 'ám ảnh', 'độc ác', 'sợ hãi', 'khinh bỉ', 'đỏ mặt', 'quyết tâm',
];
export const DRAMA_GESTURES = [
  'chỉ tay', 'khoanh tay', 'chống nạnh', 'ôm đầu', 'giơ tay', 'đưa tay', 'đút túi', 'che miệng', 'nhìn tay', 'cúi chào', 'quỳ', 'nằm', 'run', 'nói',
  'bước tới', 'lùi lại', 'vỗ tay', 'nhảy lên', 'quay lưng', 'cười lớn', 'thì thầm', 'đập bàn', 'gật đầu', 'lắc đầu', 'nhún vai', 'gãi đầu', 'lau nước mắt', 'vẫy tay', 'chắp tay', 'bái lạy',
  'gọi điện', 'xem điện thoại', 'uống trà', 'nâng ly', 'đưa giấy', 'đọc giấy', 'đưa tiền', 'cầm thuốc', 'cầm usb', 'cầm mic', 'cầm quạt',
];
export const STORY_CHARACTER_PRESETS = [
  'CEO', 'MC / Phóng viên', 'Chuyên gia / Diễn giả', 'Bác sĩ / Nhà khoa học', 'Luật sư / Thẩm phán',
  'Streamer / Kỹ sư', 'HLV / Cầu thủ', 'Ca sĩ / Nhà thiết kế / Chủ shop', 'Host tai nghe (Dẫn chuyện)', 'Nữ nơ (Hỏi đáp)', 'Phi công', 'Tiếp viên', 'Mẹ', 'Bố', 'Bà', 'Ông',
  'Thầy giáo', 'Cô giáo', 'Nhân viên', 'Tư vấn viên', 'Bạn nam / Tuấn / Hùng / Minh', 'Bạn nữ / Lan / Mai / Linh',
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
  { id: 'cong_vien_anh_dao', ten: 'Công viên hoa đào mùa xuân', kenh: 'hien_dai', buoi: ['sang', 'chieu', 'dem'], color: '#db2777', isNew: true },
  { id: 'truong_quay_tin_tuc', ten: 'Trường quay Tin tức / Bản tin', kenh: 'hien_dai', buoi: ['nha'], color: '#1e3a8a', isNew: true },
  { id: 'can_ho_penthouse_3d', ten: 'Căn hộ Penthouse sang trọng', kenh: 'hien_dai', buoi: ['dem', 'chieu'], color: '#0f172a', isNew: true },
  { id: 'showroom_cong_nghe', ten: 'Showroom Công nghệ', kenh: 'hien_dai', buoi: ['nhaSang'], color: '#0369a1', isNew: true },
  { id: 'rung_thong_da_lat', ten: 'Rừng thông Đà Lạt sương mù', kenh: 'hien_dai', buoi: ['sang', 'chieu', 'dem'], color: '#14532d', isNew: true },
  { id: 'phong_gym_3d', ten: 'Phòng Gym & Fitness 3D', kenh: 'hien_dai', buoi: ['nha'], color: '#b91c1c', isNew: true },
  { id: 'nha_hang_nhat', ten: 'Nhà hàng Việt ấm cúng', kenh: 'hien_dai', buoi: ['nha'], color: '#7f1d1d', isNew: true },
  { id: 'dai_lo_tuong_lai', ten: 'Đại lộ Tương lai Cyberpunk', kenh: 'hien_dai', buoi: ['dem'], color: '#ec4899', isNew: true },
  { id: 'phong_hop_vip_3d', ten: 'Phòng họp Hội đồng VIP', kenh: 'hien_dai', buoi: ['nhaSang'], color: '#334155', isNew: true },
  { id: 'san_nha_que', ten: 'Sân nhà ở quê', kenh: 'duhoc', buoi: ['chieu', 'sang', 'dem'], color: '#15803d' },
  { id: 'nha_que_trong', ten: 'Trong nhà, mâm cơm', kenh: 'duhoc', buoi: ['nha'], color: '#9a3412' },
  { id: 'van_phong', ten: 'Văn phòng tư vấn', kenh: 'duhoc', buoi: ['nhaSang'], color: '#1e40af' },
  { id: 'san_bay', ten: 'Sân bay quốc tế', kenh: 'duhoc', buoi: ['nhaSang'], color: '#0369a1' },
  { id: 'may_bay', ten: 'Trong máy bay', kenh: 'duhoc', buoi: ['nhaSang'], color: '#475569' },
  { id: 'pho_dem', ten: 'Phố đêm Sài Gòn', kenh: 'duhoc', buoi: ['dem'], color: '#312e81' },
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

// ================= BẢN TIN HIỆN ĐẠI & TÀI LIỆU BÁO CHÍ (VideoPaint Studio) =================
export interface BroadcastColorTheme {
  id: string;
  label: string;
  primary: string;
  accent: string;
  badge: string;
}

export const BROADCAST_COLOR_THEMES: BroadcastColorTheme[] = [
  { id: 'navy_crimson', label: 'Navy & Đỏ Thời Sự', primary: '#0a1f5c', accent: '#e51923', badge: '#ef4444' },
  { id: 'obsidian_amber', label: 'Đen Vàng Tài Chính', primary: '#151a24', accent: '#f59e0b', badge: '#fcd34d' },
  { id: 'emerald_slate', label: 'Xanh Ngọc Kinh Tế', primary: '#072c26', accent: '#059669', badge: '#34d399' },
  { id: 'indigo_cyan', label: 'Indigo & Cyan Công Nghệ', primary: '#0e174a', accent: '#0284c7', badge: '#38bdf8' },
  { id: 'burgundy_gold', label: 'Đỏ Đô & Vàng Quốc Tế', primary: '#2e0a18', accent: '#dc2626', badge: '#f5b82e' },
  { id: 'royal_violet', label: 'Tím & Hồng Truyền Thông', primary: '#1c1045', accent: '#7c3aed', badge: '#f472b6' },
  { id: 'graphite_coral', label: 'Xám & San Hô Khởi Nghiệp', primary: '#1e2430', accent: '#f97316', badge: '#fdba74' },
  { id: 'sapphire_gold', label: 'Sapphire & Vàng Thời Sự', primary: '#0c2d5e', accent: '#eab308', badge: '#fde047' },
];

export const NEWS_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'bt_modern_tech',
    name: 'TRỰC TIẾP: Làn sóng AI thay đổi 40% việc văn phòng',
    category: 'Bản Tin Công Nghệ',
    engine: 'ban_tin',
    template_id: 'news/broadcast-modern',
    music: 'tin_tuc',
    description: 'Nền studio cầu địa lý, thẻ TRỰC TIẾP nhấp nháy, thanh tiêu đề trắng sắc nét & ticker chạy dưới',
    script: `TIÊU ĐỀ: Làn sóng AI thay đổi 40% việc văn phòng
NGUỒN: BẢN TIN CÔNG NGHỆ 24H
TICKER: AI tạo sinh bùng nổ tại Việt Nam | Doanh nghiệp tăng 3 lần tốc độ xử lý | Nhân sự chuyển dịch sang kỹ năng kiểm chứng

CẢNH: BÁO CÁO NÓNG | 40% công việc bàn giấy chịu tác động | keyword: office technology
Thưa quý vị, một báo cáo mới công bố sáng nay cho thấy bốn mươi phần trăm công việc văn phòng lặp lại đang được tự động hóa chỉ sau mười tám tháng.

CẢNH: PHÂN TÍCH | Top 3 nhóm nghề tăng tốc mạnh nhất | keyword: data analytics
Thứ nhất là soạn thảo báo cáo, thứ hai là chăm sóc khách hàng đa kênh và thứ ba là tổng hợp dữ liệu tài chính thời gian thực.

CẢNH: CẢNH BÁO | Kỹ năng nào giúp nhân sự không bị thay thế? | keyword: business meeting
Các chuyên gia nhấn mạnh: AI không thay thế con người, nhưng người biết làm chủ AI sẽ nhanh chóng vượt lên trên người từ chối công nghệ.

CẢNH: KẾT LUẬN | Học công cụ hôm nay, dẫn đầu ngày mai | keyword: startup team
Đừng quên lưu bản tin và theo dõi kênh để cập nhật những chuyển động công nghệ nóng nhất mỗi sáng!`,
  },
  {
    id: 'bt_modern_gold',
    name: 'TIN NHANH: Giá vàng lập đỉnh, dòng tiền chảy về đâu?',
    category: 'Bản Tin Tài Chính',
    engine: 'ban_tin',
    template_id: 'news/broadcast-modern',
    music: 'cong_nghe',
    description: 'Bảng tin tài chính hiện đại với thẻ số liệu vàng-đen chuẩn Bloomberg / Thời sự 24H',
    script: `TIÊU ĐỀ: Giá vàng lập đỉnh mới — Dòng tiền chảy đi đâu?
NGUỒN: TIN NHANH THỊ TRƯỜNG
TICKER: Giá vàng trong nước tăng mạnh phiên sáng | Chứng khoán tích lũy vùng cản | Chuyên gia khuyến nghị chia nhỏ tỷ trọng

CẢNH: TIÊU ĐIỂM | Vàng thế giới phá vỡ kỷ lục lịch sử | keyword: gold bullion finance
Phiên giao dịch sáng nay chứng kiến giá vàng tăng vọt trước áp lực lãi suất và bất ổn địa chính trị toàn cầu.

CẢNH: DỮ LIỆU | Ba kênh trú ẩn hút tiền mạnh nhất tuần qua | keyword: stock market chart
Nhà đầu tư đang chia vốn theo tỷ lệ an toàn: một phần vàng vật chất, một phần tiền gửi kỳ hạn linh hoạt và một phần cổ phiếu cơ bản.

CẢNH: KHUYẾN NGHỊ | Tuyệt đối tránh tâm lý mua đuổi đỉnh | keyword: investor strategy
Lịch sử cho thấy những người mua tất tay đúng ngày tin nóng tràn ngập mặt báo thường chịu áp lực điều chỉnh ngắn hạn lớn nhất.

CẢNH: TỔNG KẾT | Kỷ luật vốn quyết định thắng thua | keyword: vietnam city skyline
Theo dõi kênh để nhận bản tin cập nhật thị trường tài chính mỗi ngày lúc bảy giờ sáng.`,
  },
  {
    id: 'bt_modern_ev',
    name: 'TRỰC TIẾP: Cuộc đua xe điện đô thị tại Việt Nam',
    category: 'Bản Tin Kinh Tế',
    engine: 'ban_tin',
    template_id: 'news/broadcast-modern',
    music: 'hao_hung',
    description: 'Bản tin chuyển động nhanh về trạm sạc, pin và thị phần xe điện Đông Nam Á',
    script: `TIÊU ĐỀ: Cuộc đua xe điện bùng nổ tại Việt Nam
NGUỒN: BẢN TIN KINH TẾ 24H
TICKER: Hơn 150.000 trạm sạc phủ rộng toàn quốc | Chi phí vận hành giảm 60% so với xe xăng | Người trẻ ưu tiên phương tiện xanh

CẢNH: TOÀN CẢNH | Doanh số xe điện tăng gấp đôi cùng kỳ | keyword: electric car charging
Quý một năm nay, thị trường xe điện Việt Nam ghi nhận mức tăng trưởng ấn tượng chưa từng có nhờ hạ tầng trạm sạc phủ kín các tuyến cao tốc.

CẢNH: SO SÁNH | Chi phí nuôi xe điện tiết kiệm ra sao? | keyword: urban traffic vietnam
Trung bình mỗi tháng người dùng chỉ tốn bằng bốn mươi phần trăm chi phí nhiên liệu và bảo dưỡng định kỳ so với xe động cơ truyền thống.

CẢNH: DỰ BÁO | Năm 2027 sẽ là điểm bùng nổ hoàn toàn | keyword: futuristic city
Bạn đã sẵn sàng đổi sang xe điện chưa? Để lại ý kiến dưới phần bình luận ngay hôm nay!`,
  },
  {
    id: 'bt_press_coffee',
    name: 'Tài liệu báo chí: Vì sao cà phê Việt chinh phục thế giới?',
    category: 'Tài Liệu Báo Chí',
    engine: 'ban_tin',
    template_id: 'news/editorial-press-doc',
    music: 'tram_lang',
    description: 'Tương phản mạnh kiểu tạp chí báo chí — AI tự tìm ảnh tư liệu thật + 8 bố cục xen kẽ',
    script: `TIÊU ĐỀ: Vì sao cà phê Việt Nam chinh phục thế giới?
NGUỒN: HỒ SƠ BÁO CHÍ · TÂY NGUYÊN
DATELINE: TP.HCM · 2026
TICKER: Việt Nam xuất khẩu cà phê đứng top 2 toàn cầu | Robusta đặc sản tăng giá mạnh | Phin Việt trở thành biểu tượng văn hóa

CẢNH: KHỞI NGUỒN | Từ cao nguyên đất đỏ bazan | keyword: coffee plantation vietnam
Ít ai biết rằng hơn chín mươi phần trăm ly cà phê sáng tại châu Âu có dấu ấn hạt Robusta nồng đậm từ vùng đất Tây Nguyên.

CẢNH: BƯỚC NGOẶT | Từ bán thô sang thương hiệu đặc sản | keyword: vietnamese iced coffee
Trước đây chúng ta chỉ xuất khẩu nguyên liệu giá rẻ, nhưng làn sóng rang xay mới đã giúp giá trị mỗi tấn cà phê tăng gấp đôi.

CẢNH: VĂN HÓA | Cà phê phin và câu chuyện vỉa hè Sài Gòn | keyword: saigon street cafe
Khách quốc tế không chỉ nhớ vị đắng đậm đà mà còn mê mẩn nhịp sống chậm rãi bên những chiếc ghế nhựa vỉa hè sáng sớm.

CẢNH: TƯƠNG LAI | Nông sản Việt bước lên bản đồ xa xỉ | keyword: roasted coffee beans
Theo dõi hồ sơ báo chí để khám phá tiếp những thương hiệu Việt đang vươn tầm thế giới!`,
  },
  {
    id: 'bt_press_chip',
    name: 'Tài liệu báo chí: Cuộc đua bán dẫn toàn cầu & cơ hội VN',
    category: 'Tài Liệu Báo Chí',
    engine: 'ban_tin',
    template_id: 'news/editorial-press-doc',
    music: 'kinh_di_bi_an',
    description: 'Đỏ thẫm tương phản cao + khung ảnh tư liệu đen trắng / phim tài liệu điều tra',
    script: `TIÊU ĐỀ: Bên trong cuộc đua bán dẫn nghìn tỷ đô
NGUỒN: HỒ SƠ ĐIỀU TRA CÔNG NGHỆ
DATELINE: HÀ NỘI · 2026
TICKER: Nhu cầu 50.000 kỹ sư bán dẫn đến 2030 | Các tập đoàn lớn mở rộng R&D | Cuộc chiến chuỗi cung ứng toàn cầu

CẢNH: TRỌNG TÂM | Vì sao cả thế giới tranh nhau từng con chip? | keyword: microchip semiconductor
Một con chip nhỏ bằng móng tay đang quyết định từ chiếc điện thoại trong túi bạn đến năng lực tính toán của cả một quốc gia.

CẢNH: HIỆN TRƯỜNG | Dịch chuyển chuỗi cung ứng sang Đông Nam Á | keyword: circuit board factory
Hàng loạt nhà máy đóng gói, kiểm thử và trung tâm thiết kế vi mạch đã bắt đầu đặt nền móng tại Việt Nam trong ba năm trở lại đây.

CẢNH: THÁCH THỨC | Bài toán nhân lực chất lượng cao | keyword: engineer laboratory
Cơ hội mở ra cực lớn nhưng rào cản nằm ở đội ngũ kỹ sư thiết kế lõi — nơi chúng ta phải chạy nước rút từng học kỳ.

CẢNH: KẾT LUẬN | Ai làm chủ thiết kế, người đó nắm cuộc chơi | keyword: server data center
Bạn đánh giá thế nào về cơ hội ngành vi mạch Việt Nam? Cùng thảo luận bên dưới nhé.`,
  },
  {
    id: 'bt_press_city',
    name: 'Tài liệu báo chí: 50 năm chuyển mình của đường chân trời Sài Gòn',
    category: 'Tài Liệu Báo Chí',
    engine: 'ban_tin',
    template_id: 'news/editorial-press-doc',
    music: 'lang_man',
    description: 'Hồ sơ ảnh tư liệu đô thị Việt Nam với dateline pill và bố cục báo chí cao cấp',
    script: `TIÊU ĐỀ: Nửa thế kỷ đổi thay của Sài Gòn
NGUỒN: PHÓNG SỰ ẢNH · ĐÔ THỊ VIỆT
DATELINE: TP.HCM · 2026
TICKER: Tuyến Metro số 1 chính thức đi vào vận hành | Khu đô thị mới vươn mình bên sông Sài Gòn | Giữ hồn di sản giữa lòng hiện đại

CẢNH: KÝ ỨC | Những con phố rợp bóng cây cổ thụ | keyword: ho chi minh city architecture
Từ những đại lộ lịch sử rợp bóng me xanh, thành phố chưa bao giờ ngừng chuyển mình để bắt kịp nhịp sống toàn cầu.

CẢNH: BIỂU TƯỢNG | Đường chân trời mới soi bóng sông Sài Gòn | keyword: saigon river skyline night
Chỉ trong vòng hai thập kỷ, hàng loạt tòa tháp biểu tượng và cây cầu dây văng đã vẽ lại hoàn toàn diện mạo đô thị miền Nam.

CẢNH: HẠ TẦNG | Kỷ nguyên giao thông công cộng mới | keyword: modern metro train
Việc kết nối các tuyến tàu điện hiện đại hứa hẹn giảm tải kẹt xe và thay đổi thói quen di chuyển của hàng triệu cư dân.

CẢNH: DƯ ÂM | Năng động nhưng vẫn đầy nghĩa tình | keyword: vietnam street sunset
Dù cao ốc vươn cao tới đâu, ly trà đá miễn phí và nụ cười buổi sáng vẫn là linh hồn không thể thay thế của thành phố này.`,
  },
  {
    id: 'bt_modern_digital_vn',
    name: 'TRỰC TIẾP: Doanh nghiệp Việt tăng tốc chuyển đổi số',
    category: 'Bản Tin Công Nghệ',
    engine: 'ban_tin',
    template_id: 'news/broadcast-modern',
    music: 'cong_nghe',
    description: 'Bản tin trực tiếp về hạ tầng số, thanh toán QR và AI ứng dụng tại doanh nghiệp vừa và nhỏ',
    script: `TIÊU ĐỀ: Doanh nghiệp Việt tăng tốc chuyển đổi số
NGUỒN: BẢN TIN KINH TẾ SỐ
TICKER: Thanh toán không tiền mặt tăng 42% | Doanh nghiệp nhỏ ưu tiên tự động hóa | Nhu cầu nhân sự hiểu dữ liệu tăng cao

CẢNH: TOÀN CẢNH | Hơn 70% cửa hàng tích hợp thanh toán số | keyword: digital payment vietnam
Chỉ sau hai năm, thanh toán quét mã QR đã trở thành thói quen phổ biến từ siêu thị lớn tới gánh hàng ăn sáng đầu ngõ.

CẢNH: SỐ LIỆU | Tiết kiệm 30% chi phí vận hành nhờ tự động hóa | keyword: analytics dashboard screen
Các đơn vị áp dụng phần mềm quản lý tồn kho và chăm sóc khách hàng tự động đều rút ngắn rõ rệt thời gian xử lý đơn mỗi ngày.

CẢNH: XU HƯỚNG | Ai đi sớm sẽ giữ trọn tệp khách trung thành | keyword: modern office team
Theo dõi kênh để đón xem các case study chuyển đổi số thực tế mỗi tuần.`,
  },
  {
    id: 'bt_modern_health',
    name: 'TIN NHANH: Cảnh báo thiếu ngủ ở người trẻ đi làm',
    category: 'Bản Tin Sức Khỏe',
    engine: 'ban_tin',
    template_id: 'news/broadcast-modern',
    music: 'nhe_nhang',
    description: 'Bản tin sức khỏe cộng đồng về giấc ngủ sâu, ánh sáng xanh và nhịp sinh học',
    script: `TIÊU ĐỀ: Cảnh báo thiếu ngủ ở người trẻ đô thị
NGUỒN: BẢN TIN SỨC KHỎE 24H
TICKER: Ngủ dưới 6 tiếng làm giảm 35% tập trung | Ánh sáng xanh ức chế melatonin | Tắt màn hình trước ngủ 45 phút

CẢNH: TIÊU ĐIỂM | Hơn một nửa dân văn phòng ngủ sau 12 giờ đêm | keyword: tired office worker night
Khảo sát mới nhất cho thấy thói quen lướt điện thoại khuya là nguyên nhân hàng đầu khiến cơ thể uể oải dù sáng vẫn uống cà phê đậm.

CẢNH: GIẢI PHÁP | Ba thói quen phục hồi giấc ngủ sau 7 ngày | keyword: peaceful bedroom morning
Thứ nhất là giữ giờ thức dậy cố định, thứ hai là giảm ánh sáng phòng lúc 22 giờ và thứ ba là tránh caffeine sau 15 giờ chiều.

CẢNH: KẾT LUẬN | Ngủ sâu là khoản đầu tư lợi nhất cho hiệu suất | keyword: healthy lifestyle morning
Lưu bản tin này để bắt đầu đổi lại nhịp sinh học ngay từ tối nay.`,
  },
  {
    id: 'bt_modern_green',
    name: 'TRỰC TIẾP: Năng lượng xanh & điện mặt trời mái nhà',
    category: 'Bản Tin Môi Trường',
    engine: 'ban_tin',
    template_id: 'news/broadcast-modern',
    music: 'hao_hung',
    description: 'Bản tin về xu hướng năng lượng tái tạo, giảm phát thải và hóa đơn tiền điện hộ gia đình',
    script: `TIÊU ĐỀ: Làn sóng năng lượng xanh tại Việt Nam
NGUỒN: BẢN TIN NĂNG LƯỢNG & XANH
TICKER: Điện mặt trời áp mái hút vốn mới | Doanh nghiệp xuất khẩu đáp ứng tiêu chuẩn xanh | Giảm chi phí điện giờ cao điểm

CẢNH: BÁO CÁO | Nhu cầu điện sạch tăng vọt trong khu công nghiệp | keyword: solar panels factory
Nhiều nhà máy sản xuất lớn đã chủ động lắp đặt hệ thống điện mặt trời mái nhà nhằm tối ưu chi phí dài hạn và đạt chứng nhận xuất khẩu.

CẢNH: LỢI ÍCH | Hộ gia đình hoàn vốn nhanh hơn trước đây | keyword: solar roof modern house
Nhờ giá tấm pin và bộ lưu trữ giảm mạnh, nhiều gia đình ở miền Nam đã cắt giảm đáng kể tiền điện mùa nắng nóng.

CẢNH: ĐỊNH HƯỚNG | Chuyển đổi xanh không còn là lựa chọn phụ | keyword: wind turbine renewable energy
Theo dõi bản tin để cập nhật thêm chính sách mới về năng lượng sạch.`,
  },
  {
    id: 'bt_press_edu',
    name: 'Tài liệu báo chí: Kỹ năng nào lên ngôi ở đại học 2026?',
    category: 'Tài Liệu Báo Chí',
    engine: 'ban_tin',
    template_id: 'news/editorial-press-doc',
    music: 'tram_lang',
    description: 'Phóng sự báo chí phân tích sự dịch chuyển của tuyển dụng và giáo dục đại học',
    script: `TIÊU ĐỀ: Kỹ năng nào thực sự giúp sinh viên vượt trội?
NGUỒN: HỒ SƠ GIÁO DỤC & NGHỀ NGHIỆP
DATELINE: HÀ NỘI · 2026
TICKER: Nhà tuyển dụng ưu tiên tư duy giải quyết vấn đề | Khả năng kiểm chứng thông tin lên ngôi | Học suốt đời là lợi thế bền vững

CẢNH: VẤN ĐỀ | Bằng giỏi có còn đủ đảm bảo công việc tốt? | keyword: university students library
Khi công cụ số xử lý nhanh hầu hết bài tập ghi nhớ, thị trường lao động bắt đầu hỏi thẳng: bạn giải được bài toán thực tế nào?

CẢNH: BƯỚC NGOẶT | Ba năng lực cốt lõi không lỗi thời | keyword: workshop presentation team
Tư duy đặt câu hỏi đúng, khả năng làm việc đa ngành và năng lực trình bày ý tưởng rõ ràng đang tạo nên khoảng cách thu nhập rất lớn.

CẢNH: HÀNH ĐỘNG | Xây dự án thật ngay từ năm hai đại học | keyword: laptop coding student
Một sản phẩm thực tế có người dùng thật luôn thuyết phục nhà tuyển dụng hơn hàng trang lý thuyết sáo rỗng.`,
  },
  {
    id: 'bt_press_labor',
    name: 'Tài liệu báo chí: Bài toán tiền lương, BHXH và hưu trí sớm',
    category: 'Tài Liệu Báo Chí',
    engine: 'ban_tin',
    template_id: 'news/editorial-press-doc',
    music: 'kinh_di_bi_an',
    description: 'Hồ sơ phân tích tài chính lao động, quyền lợi BHXH và kế hoạch tích lũy dài hạn',
    script: `TIÊU ĐỀ: Tiền lương, BHXH và bài toán tuổi hưu
NGUỒN: HỒ SƠ LAO ĐỘNG & TÀI CHÍNH
DATELINE: TP.HCM · 2026
TICKER: Quyền lợi hưu trí phụ thuộc thời gian đóng | Tránh rút bảo hiểm nóng vội | Kết hợp quỹ dự phòng cá nhân 3 lớp

CẢNH: THỰC TẾ | Nhiều người trẻ chưa hiểu hết quyền lợi BHXH | keyword: salary payslip finance
Không ít nhân sự chỉ kiểm tra bảng đóng bảo hiểm khi sắp nghỉ việc, dẫn tới bỏ sót quyền lợi chính đáng suốt nhiều năm.

CẢNH: ĐỐI CHIẾU | Rút một lần hay tích lũy lương hưu dài hạn? | keyword: retirement planning senior
Nhận tiền ngay giải quyết khó khăn trước mắt, nhưng đánh đổi bằng nguồn thu ổn định và thẻ bảo hiểm y tế khi về già.

CẢNH: CHIẾN LƯỢC | Dựng ba lớp lá chắn tài chính cá nhân | keyword: savings jar budget
Kết hợp bảo hiểm bắt buộc, quỹ khẩn cấp sáu tháng và tích sản dài hạn là cách chắc chắn nhất để an tâm trước mọi biến động.`,
  },
  {
    id: 'bt_press_agri',
    name: 'Tài liệu báo chí: Hành trình nông sản Việt vào siêu thị thế giới',
    category: 'Tài Liệu Báo Chí',
    engine: 'ban_tin',
    template_id: 'news/editorial-press-doc',
    music: 'co_trang',
    description: 'Phóng sự báo chí về sầu riêng, gạo ST25, hạt điều và tiêu chuẩn xuất khẩu toàn cầu',
    script: `TIÊU ĐỀ: Nông sản Việt chinh phục thị trường tỷ đô
NGUỒN: PHÓNG SỰ KINH TẾ NÔNG NGHIỆP
DATELINE: ĐBSCL · 2026
TICKER: Kim ngạch xuất khẩu nông sản lập kỷ lục | Truy xuất nguồn gốc là tấm vé vàng | Nông dân liên kết theo chuỗi chuẩn quốc tế

CẢNH: KHỞI SẮC | Từ hạt gạo thơm tới trái cây đặc sản | keyword: vietnam rice terrace field
Nhờ kiên trì nâng chuẩn chất lượng và bảo hộ chỉ dẫn địa lý, nông sản Việt đang xuất hiện ngày càng nhiều trên kệ siêu thị cao cấp toàn cầu.

CẢNH: CHÌA KHÓA | Mã số vùng trồng mở cửa xuất khẩu chính ngạch | keyword: agriculture quality inspection
Chuyển từ sản xuất nhỏ lẻ sang canh tác sạch có nhật ký điện tử giúp giá thu mua ổn định và giảm hẳn cảnh được mùa mất giá.

CẢNH: TẦM NHÌN | Bán thương hiệu thay vì chỉ bán nguyên liệu thô | keyword: tropical fruit market export
Khi mỗi đặc sản vùng miền gắn với câu chuyện văn hóa riêng, giá trị giữ lại cho người nông dân sẽ tăng lên gấp nhiều lần.`,
  },
];

// ================= HOẠT HÌNH GIẤY CẮT 2.5D (CHIBI STICKMAN DIORAMA) =================
export const PAPER_CUTOUT_TEMPLATES: ScriptTemplate[] = [
  {
    id: 'pc_xom_giay_mong',
    name: 'Xóm Giấy Mỏng & Ông Bố Mặt Dày',
    category: 'Giấy Cắt 2.5D · Hài Cảm Động',
    engine: 'kich_tinh',
    music: 'vui_nhon_hai',
    description: 'Chuyện hài ấm áp tình cha con giữa xóm làng nắng gió: người hay mắc cỡ mỏng như tờ giấy, người tự tin dày cả bảy sắc cầu vồng.',
    script: `TÊN: Xóm Giấy Mỏng Và Ông Bố Mặt Dày
NHẠC: vui_nhon_hai
VAI: Bo = Bố (áo bà ba); Con = Học sinh (băng dán má); Co = Cô giáo; Ban = Học sinh (kính tròn)

CẢNH: cổng trường tan học
CÓ: Bo (vênh); Con (đỏ mặt)
KỂ: Ở cái xóm nhỏ đầy gió này, ai hay mắc cỡ thì người mỏng dính như tờ giấy.
Bo (vênh, vẫy tay): Có gì đâu mà mắc cỡ! Bố con mình vô mua bó rau xin thêm hành thôi mà.
Con (đỏ mặt, ôm đầu): Kỳ quá ba ơi! Cả lớp đang nhìn kìa!

CẢNH: chợ bến thành
CÓ: Bo (cười); Con (lo)
KỂ: Sáng nay đi chợ, ba mua một trái ớt mà vẫn tươi cười xin thêm cả bó ngò.
Bo (cười, đưa tay): Cô ơi, cho tui xin thêm cọng hành nấu canh cho thơm nha!
Con (đỏ mặt, lùi lại): Trời ơi, gió thổi bay con luôn rồi ba ơi!

CẢNH: hành lang lớp học
CÓ: Bo (vênh); Con (sốc); Ban (ngơ)
KỂ: Chưa hết đâu, bữa họp phụ huynh ba còn mang hẳn cặp lồng cơm tới cổng lớp.
Ban (ngơ, chỉ tay): Ủa ai đứng vẫy tay ngoài cửa kia vậy mày?
Con (sốc, che miệng): Ai… ai biết đâu!
Bo (ấm áp, gật đầu): Không sao con trai, điểm thấp thì mình thi lại thôi.

CẢNH: sân trường giờ ra chơi
CÓ: Bo (khóc); Con (khóc)
KỂ: Giữa sân trường ồn ào, lần đầu tiên ba bỏ hết tự ái, đứng thẳng hét thật to.
Bo (cười, giơ tay): BA THƯƠNG CON!
KỂ: ẦM!
Con (khóc, bước tới): Con cũng thương ba nhất xóm luôn!

KẾT: Mặt dày vì thương con | Là điều đẹp nhất trên đời`,
  },
  {
    id: 'pc_tra_gia_cho_sang',
    name: 'Bí Kíp Trả Giá Ở Chợ Sáng',
    category: 'Giấy Cắt 2.5D · Đời Thường',
    engine: 'kich_tinh',
    music: 'tuoi_sang',
    description: 'Màn đấu trí trả giá cười ra nước mắt giữa cô bán hàng lanh lợi và bà chị tiết kiệm vô địch.',
    script: `TÊN: Bí Kíp Trả Giá Ở Chợ Sáng
NHẠC: tuoi_sang
VAI: Chi = Chị bán hàng (tạp dề); Khach = Cô hàng xóm (khăn); Ong = Ông cụ (kính tròn)

CẢNH: chợ bến thành
CÓ: Chi (cười); Khach (vênh)
KỂ: Bảy giờ sáng, trận chiến trả giá kinh điển ở đầu chợ chính thức khai màn!
Chi (cười, vẫy tay): Rau tươi mới hái sáng nay, ba mươi nghìn một bó thôi chị ơi!
Khach (vênh, khoanh tay): Ba mươi à? Bán mười lăm đi chị mua ủng hộ hai bó luôn!
Chi (sốc, lùi lại): Trời đất! Em bán thế thì chiều nay em ăn cơm với gió mất!

CẢNH: sạp trái cây nhiệt đới tươi
CÓ: Chi (gian); Khach (cười đểu); Ong (ngơ)
KỂ: Hai bên giằng co suốt mười phút không ai chịu nhường nửa bước.
Khach (cười đểu, bước tới): Thôi chốt hai mươi nghìn, tặng thêm trái chanh là đôi bên cùng vui!
Ong (ngơ, gật đầu): Hai cô trả giá hay hơn cả chương trình hỏi đáp tối qua!
Chi (đỏ mặt, vỗ tay): RỒI LUÔN! Chị thắng rồi đó, cầm về giùm em!

KẾT: Trả giá cho vui chợ | Tặng nhau thêm nụ cười sáng sớm`,
  },
  {
    id: 'pc_van_phong_sieu_lay',
    name: 'Ngày Đầu Đi Làm Ở Văn Phòng Siêu Lầy',
    category: 'Giấy Cắt 2.5D · Công Sở Hài',
    engine: 'kich_tinh',
    music: 'cong_nghe',
    description: 'Tình huống dở khóc dở cười khi nhân viên mới gặp sếp hài hước ngay buổi sáng đầu tiên.',
    script: `TÊN: Ngày Đầu Đi Làm Siêu Lầy
NHẠC: cong_nghe
VAI: Sep = Tổng tài (ghim áo); Nam = Nhân viên mới (thẻ); Lan = Trợ lý (kính tròn)

CẢNH: sảnh lễ tân công ty
CÓ: Nam (lo); Lan (cười)
KỂ: Tám giờ sáng ngày đầu đi làm, Nam run như cầy sấy vì sợ trễ giờ.
Lan (cười, vẫy tay): Bình tĩnh đi em, sếp mình dễ tính nhất công ty luôn!
Nam (đỏ mặt, gật đầu): Dạ em chỉ sợ nói lỡ lời là bị đuổi luôn!

CẢNH: phòng họp kính
CÓ: Sep (vênh); Nam (sốc); Lan (cười)
KỂ: Vừa bước vào phòng họp, Nam lỡ buột miệng khen cà phê pha ngon như quán vỉa hè.
Nam (sốc, che miệng): CHẾT RỒI!
Sep (cười, đập bàn): Haha! Đúng gu anh đấy, ly đó anh tự pha bằng bí kíp gia truyền!
Lan (cười, vỗ tay): CHÚC MỪNG! Em qua vòng thử việc trong ba giây!

KẾT: Đi làm bằng sự chân thành | Đồng nghiệp vui cả tuần`,
  },
];
