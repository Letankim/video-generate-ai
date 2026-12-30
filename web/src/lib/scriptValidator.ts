import {
  ANIME_3D_SCENES,
  Anime3DShot,
  DRAMA_CHARACTERS,
  DRAMA_GESTURES,
  DRAMA_SCENES,
  MUSIC_OPTIONS_FALLBACK,
  STORY_SCENES_CATALOG,
} from '../data/templates';
import { BASE_SCENE_CATALOG } from '../data/sceneCatalog';
import { ILLUSTRATED_SCENES } from '../data/illustratedScenes';

export interface ValidationReport {
  ok: boolean;
  errors: string[];
  warnings: string[];
  summary: string[];
  matchedScenes?: { raw: string; resolved: string | null; auto?: boolean }[];
  matchedRoles?: { alias: string; roleRaw: string; resolved: string | null; auto?: boolean }[];
}

const VALID_MUSIC_KEYS = new Set(MUSIC_OPTIONS_FALLBACK.map((m) => m.key));

const bo = (s: string) => s.normalize('NFC').toLowerCase().trim();
const boDau = (s: string) => bo(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd');

const DRAMA_SCENE_INDEX: { id: string; label: string; keys: string[] }[] = [
  ...ILLUSTRATED_SCENES.map((s) => ({
    id: s.id,
    label: s.label,
    keys: [bo(s.id), bo(s.keyword), bo(s.label)],
  })),
  ...DRAMA_SCENES.map((s) => ({
    id: s.id,
    label: s.label,
    keys: [bo(s.id), bo(s.keyword), bo(s.label)],
  })),
  ...BASE_SCENE_CATALOG.map((s) => ({
    id: `proc/${s.id}`,
    label: s.ten,
    keys: [bo(s.id), bo(s.ten), ...s.k.map(bo)],
  })),
  { id: 'phong_tong_tai', label: 'Phòng tổng tài', keys: ['phòng làm việc', 'văn phòng'] },
  { id: 'biet_thu_trong', label: 'Phòng khách biệt thự', keys: ['biệt thự', 'phòng khách biệt thự'] },
  { id: 'cong_biet_thu_mua', label: 'Cổng biệt thự đêm mưa', keys: ['cổng biệt thự', 'đêm mưa'] },
  { id: 'phong_hop', label: 'Phòng họp công ty', keys: ['phòng họp', 'công ty'] },
  { id: 'le_duong', label: 'Lễ đường đám cưới', keys: ['lễ đường', 'đám cưới'] },
  { id: 'sanh_tiec', label: 'Sảnh tiệc sang trọng', keys: ['sảnh tiệc', 'tiệc'] },
  { id: 'phong_co_dau', label: 'Phòng cô dâu', keys: ['phòng cô dâu', 'phòng trang điểm'] },
  { id: 'cua_khach_san', label: 'Khách sạn', keys: ['khách sạn', 'cửa khách sạn'] },
  { id: 'proc/pho_co_hoi_an', label: 'Phố cổ Hội An', keys: ['hội an', 'phố cổ hội an', 'phố cổ'] },
  { id: 'proc/nha_thuoc_viet', label: 'Nhà thuốc Việt Nam', keys: ['hiệu thuốc', 'nhà thuốc', 'quầy thuốc'] },
  { id: 'cu/nha_que', label: 'Nhà quê', keys: ['nhà quê'] },
  { id: 'cu/lang_que', label: 'Làng quê', keys: ['làng quê', 'cổng làng'] },
  { id: 'cu/cho', label: 'Chợ', keys: ['chợ'] },
  { id: 'proc/ngan_hang_viet', label: 'Ngân hàng Việt Nam', keys: ['ngân hàng'] },
  { id: 'cu/bep_nha', label: 'Bếp nhà', keys: ['bếp'] },
  { id: 'proc/toa_tau_metro_vn', label: 'Ga tàu Metro Việt Nam', keys: ['sân ga', 'ga tàu', 'tàu điện', 'metro'] },
  { id: 'cu/cua_hang', label: 'Cửa hàng tiện lợi', keys: ['cửa hàng tiện lợi', 'siêu thị'] },
  { id: 'cu/kho_dong_hang', label: 'Kho hàng / Xưởng', keys: ['kho hàng', 'xưởng'] },
  { id: 'proc/quan_tra_sua_viet', label: 'Quán trà sữa Việt Nam', keys: ['quán trà sữa', 'trà sữa'] },
  { id: 'proc/ky_tuc_xa_viet', label: 'Phòng trọ / Ký túc xá VN', keys: ['phòng trọ', 'ký túc xá'] },
  { id: 'cu/cong_dai_hoc', label: 'Cổng trường đại học', keys: ['cổng trường', 'trường đại học'] },
  { id: 'proc/cho_dem_viet', label: 'Chợ đêm Việt Nam', keys: ['chợ đêm', 'chợ đêm việt nam'] },
  { id: 'proc/pho_dem_viet', label: 'Phố đêm Việt Nam', keys: ['phố đêm', 'phố đêm việt nam'] },
  { id: 'proc/quan_an_viet', label: 'Quán phở / Quán ăn Việt', keys: ['quán ăn', 'quán phở', 'quán ăn việt', 'quán nướng'] },
  { id: 'proc/trung_tam_sai_gon', label: 'Trung tâm Sài Gòn', keys: ['trung tâm sài gòn', 'trung tâm thành phố', 'quận 1'] },
  { id: 'proc/sanh_hanh_chinh_vn', label: 'Sảnh hành chính / Cơ quan VN', keys: ['cơ quan nhà nước', 'sảnh hành chính', 'ủy ban'] },
  { id: 'cu/pho_viet', label: 'Phố Việt Nam', keys: ['phố', 'đường phố', 'phố việt nam'] },
  { id: 'cu/ruong_lua', label: 'Ruộng lúa', keys: ['ruộng lúa'] },
  { id: 'cu/cong_truong', label: 'Công trường', keys: ['công trường'] },
  { id: 'cu/can_tin', label: 'Căng tin', keys: ['căng tin', 'nhà ăn'] },
  { id: 'proc/van_phong_hien_dai', label: 'Văn phòng hiện đại', keys: ['startup', 'workspace'] },
  { id: 'proc/studio_quay_phim', label: 'Studio Podcast / Quay phim', keys: ['studio', 'podcast', 'phòng thu'] },
  { id: 'proc/san_giao_dich', label: 'Sàn giao dịch / Tài chính', keys: ['chứng khoán', 'tài chính'] },
  { id: 'proc/phong_lab_ai', label: 'Phòng Lab AI / Công nghệ', keys: ['phòng lab', 'ai lab', 'phòng thí nghiệm', 'khoa học'] },
  { id: 'proc/san_khau_dien_thuyet', label: 'Sân khấu Keynote', keys: ['diễn thuyết', 'hội thảo', 'keynote', 'sân khấu'] },
  { id: 'proc/phong_livestream', label: 'Phòng Livestream bán hàng', keys: ['livestream', 'bán hàng online'] },
  { id: 'proc/toa_an', label: 'Tòa án / Pháp đình', keys: ['tòa án', 'pháp đình', 'phiên tòa'] },
  { id: 'proc/khoang_may_bay', label: 'Khoang máy bay', keys: ['khoang máy bay', 'trên máy bay', 'máy bay'] },
  { id: 'proc/cua_hang_thoi_trang', label: 'Cửa hàng thời trang / Boutique', keys: ['cửa hàng thời trang', 'shop thời trang', 'boutique', 'cửa hàng quần áo'] },
  { id: 'proc/phong_tam_ly', label: 'Phòng tư vấn tâm lý', keys: ['phòng tâm lý', 'phòng tư vấn', 'tư vấn tâm lý'] },
  { id: 'proc/phong_gym', label: 'Phòng gym / Tập luyện', keys: ['phòng gym', 'gym', 'phòng tập'] },
  { id: 'proc/truong_quay_thoi_su', label: 'Trường quay thời sự 24H', keys: ['trường quay thời sự', 'trường quay', 'bản tin', 'truyền hình'] },
  { id: 'proc/nha_hang_sang', label: 'Nhà hàng sang trọng', keys: ['nhà hàng sang', 'nhà hàng cao cấp', 'tiệc tối'] },
  { id: 'proc/penthouse', label: 'Căn hộ Penthouse đêm', keys: ['penthouse', 'căn hộ cao cấp', 'căn hộ sang trọng'] },
  { id: 'proc/van_phong_dem', label: 'Văn phòng tăng ca đêm', keys: ['văn phòng đêm', 'văn phòng tăng ca', 'tăng ca đêm', 'công ty đêm'] },
  { id: 'proc/van_phong_open_space', label: 'Văn phòng mở Startup', keys: ['văn phòng mở', 'open space', 'khu làm việc nhóm', 'văn phòng startup', 'khu nhân viên'] },
  { id: 'proc/van_phong_hanh_lang', label: 'Hành lang văn phòng', keys: ['hành lang văn phòng', 'hành lang công ty', 'cửa thang máy văn phòng', 'thang máy công ty'] },
  { id: 'proc/van_phong_le_tan', label: 'Sảnh lễ tân công ty', keys: ['sảnh lễ tân', 'lễ tân công ty', 'sảnh công ty', 'quầy lễ tân'] },
  { id: 'proc/van_phong_pantry', label: 'Pantry văn phòng', keys: ['pantry văn phòng', 'góc cà phê văn phòng', 'khu nghỉ văn phòng', 'pantry'] },
  { id: 'proc/van_phong_ban_cong', label: 'Ban công văn phòng', keys: ['ban công văn phòng', 'sân vườn văn phòng', 'ban công công ty'] },
  { id: 'proc/phong_giam_doc_goc_nghieng', label: 'Phòng giám đốc', keys: ['phòng giám đốc', 'phòng sếp', 'văn phòng giám đốc', 'phòng điều hành'] },
  { id: 'proc/phong_hop_kinh', label: 'Phòng họp kính', keys: ['phòng họp kính', 'phòng họp startup', 'phòng họp nhóm', 'phòng họp sáng'] },
  { id: 'proc/phong_hop_hoi_dong', label: 'Phòng họp hội đồng VIP', keys: ['phòng họp hội đồng', 'phòng họp vip', 'phòng họp lớn', 'phòng họp ban giám đốc'] },
  { id: 'proc/phong_hop_nho', label: 'Phòng họp nhỏ / Phỏng vấn', keys: ['phòng họp nhỏ', 'phòng phỏng vấn', 'phòng trao đổi', 'phòng họp 1-1'] },
  { id: 'proc/cafe_cua_so_mua', label: 'Quán cà phê cửa sổ mưa', keys: ['quán cà phê mưa', 'cà phê ngày mưa', 'góc cửa sổ cà phê', 'cà phê đêm mưa'] },
  { id: 'proc/cafe_san_vuon', label: 'Cà phê sân vườn', keys: ['cà phê sân vườn', 'quán cà phê sân vườn', 'cà phê ngoài trời', 'vườn cà phê'] },
  { id: 'proc/cafe_quay_bar', label: 'Quầy pha chế cà phê', keys: ['quầy cà phê', 'quầy pha chế', 'quán bánh cà phê', 'tiệm bánh'] },
  { id: 'proc/hanh_lang_benh_vien_dem', label: 'Hành lang bệnh viện đêm', keys: ['hành lang bệnh viện đêm', 'bệnh viện đêm', 'cấp cứu đêm'] },
  { id: 'proc/phong_kham_bac_si', label: 'Phòng khám bác sĩ', keys: ['phòng khám bác sĩ', 'phòng bác sĩ', 'bàn khám bệnh', 'phòng tư vấn y tế'] },
  { id: 'proc/phong_cap_cuu', label: 'Phòng cấp cứu / ICU', keys: ['phòng cấp cứu', 'phòng hồi sức', 'phòng icu', 'khu cấp cứu'] },
  { id: 'proc/chung_cu_hien_dai', label: 'Chung cư hiện đại', keys: ['chung cư hiện đại', 'phòng khách chung cư', 'căn hộ hiện đại', 'nhà chung cư sáng'] },
  { id: 'proc/phong_bep_hien_dai', label: 'Bếp hiện đại', keys: ['bếp hiện đại', 'phòng bếp hiện đại', 'nhà bếp sáng', 'đảo bếp'] },
  { id: 'proc/phong_lam_viec_tai_nha', label: 'Home Office', keys: ['phòng làm việc tại nhà', 'góc làm việc tại nhà', 'home office', 'phòng máy tính'] },
  { id: 'proc/ban_cong_chung_cu_dem', label: 'Ban công chung cư đêm', keys: ['ban công chung cư', 'ban công đêm', 'ban công nhà'] },
  { id: 'proc/hanh_lang_chung_cu', label: 'Hành lang chung cư', keys: ['hành lang chung cư', 'cửa căn hộ', 'trước cửa nhà chung cư', 'thang máy chung cư'] },
  { id: 'proc/trong_xe_hoi', label: 'Trong xe hơi đêm', keys: ['trong xe hơi', 'trong ô tô', 'trên xe hơi', 'ghế sau ô tô', 'trong xe'] },
  { id: 'proc/san_thuong_hoang_hon', label: 'Sân thượng hoàng hôn', keys: ['sân thượng hoàng hôn', 'tầng thượng chiều', 'sân thượng chiều'] },
  { id: 'proc/hem_nho_dem', label: 'Hẻm nhỏ đêm', keys: ['hẻm nhỏ đêm', 'con hẻm đêm', 'ngõ hẻm tối', 'hẻm cụt'] },
  { id: 'proc/bai_do_xe_ngam', label: 'Bãi đỗ xe ngầm B2', keys: ['bãi đỗ xe ngầm', 'tầng hầm b2', 'hầm xe tòa nhà', 'bãi xe tầng hầm'] },
  { id: 'proc/cong_vien_chieu', label: 'Công viên chiều', keys: ['công viên chiều', 'công viên nắng vàng', 'lối đi công viên'] },
  { id: 'proc/bo_bien_hoang_hon', label: 'Bờ biển hoàng hôn', keys: ['bờ biển hoàng hôn', 'bãi biển chiều', 'hoàng hôn biển'] },
  { id: 'proc/phong_tham_van', label: 'Phòng thẩm vấn', keys: ['phòng thẩm vấn', 'phòng điều tra', 'phòng hỏi cung', 'đồn công an'] },
  { id: 'proc/hanh_lang_toa_an', label: 'Sảnh tòa án', keys: ['sảnh tòa án', 'hành lang tòa án', 'bên ngoài phòng xử án'] },
  { id: 'proc/van_phong_luat_su', label: 'Văn phòng luật sư', keys: ['văn phòng luật sư', 'phòng luật sư', 'công ty luật'] },
  { id: 'proc/sanh_khach_san', label: 'Sảnh khách sạn 5 sao', keys: ['sảnh khách sạn', 'khách sạn 5 sao', 'lễ tân khách sạn'] },
  { id: 'proc/phong_khach_san_dem', label: 'Phòng khách sạn Suite', keys: ['phòng khách sạn', 'phòng khách sạn đêm', 'phòng suite'] },
  { id: 'proc/lop_hoc_hien_dai', label: 'Giảng đường / Lớp học hiện đại', keys: ['lớp học hiện đại', 'giảng đường đại học', 'phòng học sáng'] },
  { id: 'proc/showroom_oto', label: 'Showroom siêu xe', keys: ['showroom ô tô', 'showroom xe', 'đại lý siêu xe', 'triển lãm xe'] },
  { id: 'proc/nha_sach_hien_dai', label: 'Nhà sách hiện đại', keys: ['nhà sách hiện đại', 'hiệu sách', 'thư viện hiện đại'] },
  { id: 'dai_dien', label: 'Đại điện hoàng cung', keys: ['đại điện hoàng cung', 'đại điện', 'triều đình', 'ngai vàng', 'hoàng cung', 'điện thái hòa', 'cung điện'] },
  { id: 'ngu_hoa_vien', label: 'Ngự hoa viên', keys: ['ngự hoa viên', 'vườn thượng uyển', 'vườn hoa cung đình', 'vườn hoa cổ', 'hồ sen cung đình', 'hậu hoa viên'] },
  { id: 'nha_lao_co', label: 'Nhà lao / Ngục tối', keys: ['nhà lao', 'ngục tối', 'nhà ngục', 'đại lao', 'thiên lao', 'nhà tù', 'trại giam', 'phòng giam'] },
  { id: 'khue_phong', label: 'Khuê phòng / Tẩm cung', keys: ['khuê phòng', 'tẩm cung', 'phòng ngủ cổ', 'phòng tiểu thư', 'phòng quý phi', 'hậu cung', 'phủ đường'] },
  { id: 'san_hoang_cung', label: 'Sân hoàng cung', keys: ['sân hoàng cung', 'cổng hoàng thành', 'ngọ môn', 'sân rồng', 'hoàng thành', 'kinh thành'] },
  { id: 'pho_co', label: 'Phố cổ xưa', keys: ['phố cổ xưa', 'chợ cổ', 'kinh thành xưa', 'phố đèn lồng xưa', 'tửu lầu', 'trấn cổ'] },
  { id: 'dao_quan', label: 'Đạo quán / Chùa cổ', keys: ['đạo quán', 'chùa cổ', 'đền cổ', 'thiền viện', 'am nhỏ trên núi', 'miếu cổ'] },
  { id: 'hieu_thuoc_nam', label: 'Hiệu thuốc nam', keys: ['hiệu thuốc nam', 'tiệm thuốc bắc', 'tiệm thuốc đông y', 'y quán', 'phòng bắt mạch', 'nhà thầy thuốc'] },
];

const VAI_ALIAS: [RegExp, string][] = [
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
  // Hiện đại & đời thường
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

const DOAN_NEN_MAP: [RegExp, string, string][] = [
  [/đại điện|hoàng cung|triều đình|ngai vàng|cung điện/, 'dai_dien', 'Đại điện hoàng cung'],
  [/ngự hoa viên|thượng uyển|hoa viên|vườn hoa/, 'ngu_hoa_vien', 'Ngự hoa viên'],
  [/nhà lao|nhà ngục|ngục tối|đại lao|thiên lao|nhà tù|trại giam|phòng giam/, 'nha_lao_co', 'Nhà lao / Ngục tối'],
  [/khuê phòng|tẩm cung|hậu cung|phủ đường/, 'khue_phong', 'Khuê phòng / Tẩm cung'],
  [/sân hoàng cung|ngọ môn|hoàng thành|sân rồng/, 'san_hoang_cung', 'Sân hoàng cung'],
  [/đạo quán|chùa cổ|đền cổ|thiền viện|miếu cổ/, 'dao_quan', 'Đạo quán / Chùa cổ'],
  [/hiệu thuốc nam|tiệm thuốc bắc|thầy thuốc|y quán|thuốc đông y/, 'hieu_thuoc_nam', 'Hiệu thuốc nam'],
  [/thẩm vấn|hỏi cung|điều tra|đồn công an/, 'proc/phong_tham_van', 'Phòng thẩm vấn'],
  [/tòa án|pháp đình|kiện tụng|luật sư|thẩm phán|bồi thường/, 'proc/toa_an', 'Tòa án / Pháp đình'],
  [/bệnh viện|bác sĩ|khám bệnh|nhập viện|cấp cứu|y tá/, 'phong_benh_vip', 'Phòng bệnh VIP'],
  [/phòng họp|hội nghị|cổ đông|pitching/, 'phong_hop', 'Phòng họp công ty'],
  [/quán phở|quán ăn|quán bún|ẩm thực|nhà hàng/, 'quan_pho_viet', 'Quán phở Việt Nam'],
  [/cà phê|cafe|coffee|trà sữa/, 'quan_ca_phe', 'Quán cà phê'],
  [/máy bay|chuyến bay|cơ trưởng|tiếp viên|sân bay/, 'proc/khoang_may_bay', 'Khoang máy bay'],
  [/mưa bão|bão|đêm mưa|sấm sét/, 'cong_biet_thu_mua', 'Cổng biệt thự đêm mưa'],
  [/hẻm|ngõ|đường phố|phố đêm/, 'proc/pho_dem_viet', 'Phố đêm Việt Nam'],
  [/chung cư|căn hộ|nhà riêng|phòng khách/, 'chung_cu_sang', 'Chung cư hiện đại'],
  [/biển|bãi biển|du lịch|resort/, 'proc/bo_bien_hoang_hon', 'Bờ biển hoàng hôn'],
  [/đà lạt|rừng thông|núi|đồi chè/, 'cu/doi_che', 'Đồi chè / Đà Lạt'],
];

const ALL_DRAMA_ROLES: { id: string; label: string }[] = [
  ...DRAMA_CHARACTERS.flatMap((g) => g.items),
  { id: 'chang_re', label: 'Chàng rể bị khinh' },
  { id: 'quan_gia', label: 'Quản gia' },
  { id: 'dai_ca', label: 'Đại ca xã hội' },
  { id: 'dhs_nam_nha', label: 'Sinh viên nam ở phòng' },
  { id: 'dhs_nu_nha', label: 'Sinh viên nữ ở phòng' },
  { id: 'ban_cung_phong', label: 'Bạn cùng phòng' },
  { id: 'tu_van_vien', label: 'Chuyên viên tư vấn' },
  { id: 'bao_mau', label: 'Bảo mẫu' },
  { id: 'y_ta', label: 'Y tá' },
  { id: 'be_trai', label: 'Bé trai thiên tài' },
  { id: 'be_gai', label: 'Bé gái' },
  { id: 'su_phu', label: 'Thầy cố vấn' },
  { id: 'chien_than', label: 'Chiến thần' },
  { id: 'sat_thu', label: 'Sát thủ' },
  { id: 'bao_ve', label: 'Bảo vệ' },
  { id: 'co_hang_xom', label: 'Cô hàng xóm' },
  { id: 'ong_hang_xom', label: 'Ông hàng xóm' },
];

const resolveDramaScene = (raw: string): { id: string; label: string; auto?: boolean } => {
  const s = bo(raw);
  let best: { id: string; label: string } | null = null;
  let bestLen = 0;
  for (const item of DRAMA_SCENE_INDEX) {
    for (const k of item.keys) {
      if (k && s.includes(k) && k.length > bestLen) {
        bestLen = k.length;
        best = { id: item.id, label: item.label };
      }
    }
  }
  if (best) return best;

  // Tier 2: diacritic-insensitive substring & token overlap
  const sd = boDau(raw);
  for (const item of DRAMA_SCENE_INDEX) {
    for (const k of item.keys) {
      const kd = boDau(k);
      if (kd && kd.length >= 3 && sd.includes(kd) && kd.length > bestLen) {
        bestLen = kd.length;
        best = { id: item.id, label: item.label };
      }
    }
  }
  if (best) return best;

  const toks = sd.split(/[^a-z0-9]+/).filter((w) => w.length >= 2);
  if (toks.length >= 2) {
    let bestScore = 0;
    for (const item of DRAMA_SCENE_INDEX) {
      for (const k of item.keys) {
        const ktoks = boDau(k).split(/[^a-z0-9]+/).filter((w) => w.length >= 2);
        if (!ktoks.length) continue;
        const hit = ktoks.filter((w) => toks.includes(w)).length;
        const ratio = hit / ktoks.length;
        if (hit >= 2 && ratio >= 0.65 && hit * 10 + ratio > bestScore) {
          bestScore = hit * 10 + ratio;
          best = { id: item.id, label: item.label };
        }
      }
    }
  }
  if (best) return { ...best, auto: true };

  // Tier 3: semantic fallback — always resolves to a real scene
  for (const [rx, id, label] of DOAN_NEN_MAP) {
    if (rx.test(s)) return { id, label, auto: true };
  }
  return { id: 'vp_open_space', label: 'Văn phòng mở Startup (Tranh HD)', auto: true };
};

const ROLE_BY_ID = new Map(ALL_DRAMA_ROLES.map((r) => [r.id, r]));
const ROLE_NU_FALLBACK_RX = /(?:^|\s)(?:nữ|cô|chị|bà|mẹ|vợ|gái|nàng|tiểu thư|phi|hậu|nương|công chúa)(?=\s|$)/i;

const resolveDramaRole = (raw: string): { id: string; label: string; auto?: boolean } => {
  const s = bo(raw.replace(/\(.*?\)/g, '').replace(/,?\s*giọng.*/i, ''));
  let best: { id: string; label: string } | null = null;
  let bestLen = 0;
  for (const item of ALL_DRAMA_ROLES) {
    const n = bo(item.label);
    if (n === s) return item;
    const score = n.startsWith(s) || s.startsWith(n) || n.includes(s) ? s.length : 0;
    if (score > bestLen) {
      bestLen = score;
      best = item;
    }
  }
  if (best) return best;

  // Tier 2: full VAI_ALIAS regexes + accent-insensitive match (valid!)
  for (const [rx, id] of VAI_ALIAS) {
    if (rx.test(s)) {
      const found = ROLE_BY_ID.get(id);
      if (found) return found;
    }
  }
  const sd = boDau(s);
  for (const item of ALL_DRAMA_ROLES) {
    const nd = boDau(item.label);
    if (nd === sd || (sd.length >= 3 && (nd.includes(sd) || sd.includes(nd)))) return item;
  }

  // Tier 3: smart gender-aware fallback (warning only, never blocks render)
  const fallbackId = ROLE_NU_FALLBACK_RX.test(s) ? 'nu_ngheo' : 'tro_ly';
  const fb = ROLE_BY_ID.get(fallbackId) || { id: 'tro_ly', label: 'Trợ lý' };
  return { ...fb, auto: true };
};

export function validateDramaScript(script: string, musicKey: string): ValidationReport {
  const errors: string[] = [];
  const warnings: string[] = [];
  const matchedScenes: { raw: string; resolved: string | null; auto?: boolean }[] = [];
  const matchedRoles: { alias: string; roleRaw: string; resolved: string | null; auto?: boolean }[] = [];
  const usedRoleIds = new Map<string, string>();
  let lineCount = 0;
  let hasTitle = false;
  let hasEnding = false;

  if (musicKey && !VALID_MUSIC_KEYS.has(musicKey)) {
    warnings.push(`Mã nhạc nền "${musicKey}" không có trong danh sách 14 bài mặc định (hệ thống sẽ bỏ qua nếu chưa tải lên).`);
  }

  const lines = (script || '').split(/\r?\n/);
  lines.forEach((rawLine, idx) => {
    const l = rawLine.trim();
    if (!l || l.startsWith('#')) return;
    let m: RegExpMatchArray | null;
    if (/^TÊN\s*:/i.test(l)) {
      hasTitle = true;
    } else if (/^NHẠC\s*:\s*(.+)/i.test(l)) {
      const mk = l.replace(/^NHẠC\s*:\s*/i, '').trim();
      if (mk && !VALID_MUSIC_KEYS.has(mk)) {
        warnings.push(`Dòng ${idx + 1}: mã nhạc "${mk}" chưa khớp thư viện 14 bài có sẵn.`);
      }
    } else if ((m = l.match(/^VAI\s*:\s*(.+)/i))) {
      m[1].split(';').forEach((part) => {
        const [alias, roleRaw = alias] = part.split('=').map((x) => x.trim());
        if (!alias) return;
        const found = resolveDramaRole(roleRaw);
        matchedRoles.push({ alias, roleRaw, resolved: found.label, auto: found.auto });
        if (found.auto) {
          warnings.push(`Dòng ${idx + 1}: nhân vật "${roleRaw}" chưa có tên trùng khớp trong kho ${ALL_DRAMA_ROLES.length} vai — máy tự khớp "${found.label}".`);
        } else {
          const prev = usedRoleIds.get(found.id);
          if (prev && prev !== alias) {
            warnings.push(`"${alias}" và "${prev}" dùng chung tạo hình "${found.label}" — nên đổi vai khác để không giống nhau.`);
          }
          usedRoleIds.set(found.id, alias);
        }
      });
    } else if ((m = l.match(/^CẢNH\s*:\s*(.+)/i))) {
      const sceneRaw = m[1].trim();
      const found = resolveDramaScene(sceneRaw);
      matchedScenes.push({ raw: sceneRaw, resolved: found.label, auto: found.auto });
      if (found.auto) {
        warnings.push(`Dòng ${idx + 1}: bối cảnh "${sceneRaw}" được máy tự chọn gần nhất: "${found.label}".`);
      }
    } else if (/^KẾT\s*:/i.test(l)) {
      hasEnding = true;
    } else if (/^KỂ\s*(?:\([^)]*\))?\s*:\s*(.+)/i.test(l)) {
      lineCount++;
    } else if ((m = l.match(/^([^:(]{1,30}?)\s*(?:\(([^)]*)\))?\s*:\s*(.+)$/))) {
      const key = bo(m[1]);
      if (!['kiểu', 'khung', 'người kể', 'có', 'vào', 'ra', 'chữ', 'xoáy', 'bài đăng', 'hình', 'thời gian', 'cắt đôi'].includes(key)) {
        lineCount++;
        const words = m[3].trim().split(/\s+/).length;
        if (words > 32) {
          warnings.push(`Dòng ${idx + 1}: câu thoại hơi dài (${words} từ), nên tách 2 câu để nhịp phim nhanh hơn.`);
        }
        if (m[2]) {
          m[2]
            .split(',')
            .map(bo)
            .filter(Boolean)
            .forEach((tok) => {
              if (tok.includes('chỉ') && !DRAMA_GESTURES.includes(tok)) return;
              // Basic sanity hint only for long unknown tags
              if (tok.length > 18) warnings.push(`Dòng ${idx + 1}: biểu cảm/cử chỉ "${tok}" có thể không được nhận diện.`);
            });
        }
      }
    }
  });

  if (!hasTitle) warnings.push('Thiếu dòng "TÊN: ..." ở đầu kịch bản.');
  if (matchedScenes.length === 0) errors.push('Chưa có dòng "CẢNH: ..." nào — hãy chọn ít nhất 1 bối cảnh phù hợp chủ đề.');
  if (lineCount === 0) errors.push('Chưa có câu thoại hoặc lời kể hợp lệ.');
  if (!hasEnding) warnings.push('Nên thêm dòng "KẾT: Dòng 1 | Dòng 2" ở cuối video để tăng giữ chân.');

  const validScenes = matchedScenes.filter((s) => s.resolved).length;
  const validRoles = matchedRoles.filter((r) => r.resolved).length;
  const summary = [
    `${validScenes}/${matchedScenes.length} bối cảnh khớp`,
    `${validRoles}/${matchedRoles.length} vai khớp`,
    `${lineCount} câu thoại/kể`,
  ];

  return { ok: errors.length === 0, errors, warnings, summary, matchedScenes, matchedRoles };
}

const _STORY_EXTRA_ALIASES = ['phòng khách', 'phòng ngủ', 'phố đêm', 'bệnh viện', 'quán trà đá', 'sân khấu', 'bếp quán', 'công viên', 'sân bay', 'thư viện', 'phòng họp', 'lớp học', 'phòng lab ai', 'rừng thông đà lạt', 'trường quay thời sự', 'tòa án', 'showroom ô tô', 'căn hộ penthouse', 'sân vận động', 'phòng thu âm', 'thành phố tương lai', 'phòng gym', 'cửa hàng thời trang', 'nhà hàng sang', 'bãi biển hoàng hôn', 'phòng livestream', 'quán cà phê hiện đại', 'văn phòng hiện đại', 'studio quay phim', 'sàn giao dịch', 'nhà sách', 'văn phòng đêm', 'văn phòng mở', 'open space', 'hành lang văn phòng', 'sảnh lễ tân', 'pantry văn phòng', 'pantry', 'ban công văn phòng', 'phòng họp kính', 'phòng họp hội đồng', 'phòng họp nhỏ', 'phòng phỏng vấn', 'quán cà phê mưa', 'cà phê sân vườn', 'quầy cà phê', 'hành lang bệnh viện đêm', 'phòng khám bác sĩ', 'chung cư hiện đại', 'bếp hiện đại', 'phòng làm việc tại nhà', 'home office', 'trong xe hơi', 'hẻm nhỏ đêm', 'phòng thẩm vấn', 'đại điện', 'hoàng cung', 'ngự hoa viên', 'nhà lao', 'khuê phòng', 'sân hoàng cung', 'phố cổ', 'đạo quán', 'hiệu thuốc nam'];
const STORY_MATCH_KEYS_NORM: string[] = Array.from(
  new Set(
    [
      ...ILLUSTRATED_SCENES.flatMap((s) => [bo(s.id), bo(s.keyword), bo(s.label)]),
      ...STORY_SCENES_CATALOG.filter((s) => !s.id.includes('__')).flatMap((s) => [bo(s.id), bo(s.label.split('/')[0]), bo(s.label)]),
      ...BASE_SCENE_CATALOG.flatMap((s) => [bo(s.id), bo(s.ten), ...s.k.map(bo)]),
      ..._STORY_EXTRA_ALIASES,
    ]
      .map(boDau)
      .filter(Boolean)
  )
);

export function validateStoryScript(script: string, musicKey: string): ValidationReport {
  const errors: string[] = [];
  const warnings: string[] = [];
  const sceneLines: string[] = [];
  let spokenLines = 0;
  let hasTitle = false;
  let hasEnding = false;

  if (musicKey && !VALID_MUSIC_KEYS.has(musicKey)) {
    warnings.push(`Mã nhạc "${musicKey}" không có trong 14 bài mặc định.`);
  }

  const allMatchKeysNorm = STORY_MATCH_KEYS_NORM;

  (script || '').split(/\r?\n/).forEach((rawLine, idx) => {
    const l = rawLine.trim();
    if (!l || l.startsWith('#')) return;
    let m: RegExpMatchArray | null;
    if (/^TÊN\s*:/i.test(l)) hasTitle = true;
    else if (/^KẾT\s*:/i.test(l)) hasEnding = true;
    else if ((m = l.match(/^CẢNH\s*:\s*([^|]+)/i))) {
      const sc = boDau(m[1]);
      sceneLines.push(m[1].trim());
      if (!allMatchKeysNorm.some((k) => k && (sc.includes(k) || k.includes(sc)))) {
        warnings.push(`Dòng ${idx + 1}: cảnh "${m[1].trim()}" được máy tự chọn bối cảnh gần nhất — kiểm tra Kho bối cảnh 2D nếu muốn đổi.`);
      }
    } else if (/^(KỂ|[^:(]{1,25}\s*(?:\([^)]*\))?)\s*:/i.test(l) && !/^(NHẠC|BẢNG|SO SÁNH|HÓA ĐƠN|THẺ|ĐÁ RƠI|NGÃ RẼ|BẬC THANG|DANH SÁCH|CHỮ|KHUNG|HẤT ĐÁ)/i.test(l)) {
      spokenLines++;
    }
  });

  if (!hasTitle) warnings.push('Thiếu dòng "TÊN: ..." ở đầu kịch bản.');
  if (sceneLines.length === 0) errors.push('Chưa có dòng "CẢNH: ..." nào.');
  else if (new Set(sceneLines.map(bo)).size < 2) warnings.push('Video chỉ có 1 bối cảnh — nên dùng 3–4 cảnh khác nhau cho sinh động.');
  if (spokenLines === 0) errors.push('Chưa có lời kể hoặc lời thoại nào.');
  if (!hasEnding) warnings.push('Nên thêm dòng "KẾT: ..." ở cuối kịch bản.');

  return {
    ok: errors.length === 0,
    errors,
    warnings,
    summary: [`${sceneLines.length} cảnh`, `${new Set(sceneLines.map(bo)).size} bối cảnh khác nhau`, `${spokenLines} câu đọc`],
  };
}

export function validateWhiteboardScript(script: string): ValidationReport {
  const errors: string[] = [];
  const warnings: string[] = [];
  const blocks = (script || '')
    .trim()
    .split(/\n\s*\n+/)
    .map((b) => b.trim())
    .filter(Boolean);

  let hasTitle = false;
  let slideCount = 0;
  blocks.forEach((b) => {
    const lines = b.split(/\r?\n/).map((x) => x.trim()).filter(Boolean);
    if (lines.some((l) => /^TIÊU ĐỀ\s*:/i.test(l))) {
      hasTitle = true;
      return;
    }
    if (lines.length >= 2) {
      slideCount++;
      const heading = lines[0].split('|')[0].trim();
      if (heading.length > 32) {
        warnings.push(`Ô #${slideCount}: chữ to hơi dài (${heading.length} ký tự), nên rút gọn dưới 24 ký tự cho đẹp bảng vẽ.`);
      }
    } else if (lines.length === 1 && !/^(TIÊU ĐỀ|NGUỒN)\s*:/i.test(lines[0])) {
      warnings.push(`Có ô thiếu lời đọc bên dưới: "${lines[0].slice(0, 32)}..."`);
    }
  });

  if (!hasTitle) warnings.push('Nên có dòng "TIÊU ĐỀ: ..." ở đầu kịch bản.');
  if (slideCount === 0) errors.push('Chưa có ô vẽ nào (mỗi ô cần dòng tiêu đề ở trên và lời đọc ở dưới, cách nhau 1 dòng trống).');
  else if (slideCount < 3) warnings.push(`Mới có ${slideCount} ô vẽ — nên có 4–7 ô để video đủ hấp dẫn.`);

  return {
    ok: errors.length === 0,
    errors,
    warnings,
    summary: [`${slideCount} ô vẽ hợp lệ`],
  };
}

export function validateAnime3DShots(shots: Anime3DShot[], musicKey: string): ValidationReport {
  const errors: string[] = [];
  const warnings: string[] = [];
  const sceneMap = new Map(ANIME_3D_SCENES.map((s) => [s.id, s]));

  if (!shots.length) {
    errors.push('Chưa có cảnh 3D nào trong Timeline.');
    return { ok: false, errors, warnings, summary: ['0 cảnh'] };
  }
  if (musicKey && !VALID_MUSIC_KEYS.has(musicKey)) {
    warnings.push(`Mã nhạc "${musicKey}" không có trong 14 bài mặc định.`);
  }

  shots.forEach((s, idx) => {
    const meta = sceneMap.get(s.scene);
    if (!meta) {
      errors.push(`Shot #${idx + 1}: mã cảnh "${s.scene}" không tồn tại trong kho 39 cảnh 3D.`);
      return;
    }
    if (!meta.buoi.includes(s.buoi)) {
      warnings.push(`Shot #${idx + 1} (${meta.ten}): ánh sáng "${s.buoi}" không được khuyến nghị (hỗ trợ: ${meta.buoi.join(', ')}).`);
    }
    if (s.seconds < 2 || s.seconds > 12) {
      warnings.push(`Shot #${idx + 1}: thời lượng ${s.seconds}s nên nằm trong khoảng 2–12s.`);
    }
    if (idx > 0 && shots[idx - 1].scene === s.scene) {
      warnings.push(`Shot #${idx} và #${idx + 1} đang lặp lại cùng 1 cảnh "${meta.ten}".`);
    }
  });

  const totalSec = shots.reduce((a, s) => a + (Number(s.seconds) || 0), 0);
  return {
    ok: errors.length === 0,
    errors,
    warnings,
    summary: [`${shots.length} cảnh 3D`, `${totalSec.toFixed(1)}s tổng thời lượng`],
  };
}
