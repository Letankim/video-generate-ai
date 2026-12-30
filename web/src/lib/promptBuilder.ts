import {
  ANIME_3D_SCENES,
  DRAMA_CHARACTERS,
  DRAMA_EMOTIONS,
  DRAMA_GESTURES,
  DRAMA_SCENES,
  MUSIC_OPTIONS_FALLBACK,
  STORY_BLOCKS,
  STORY_CHARACTER_PRESETS,
  STORY_SCENES_CATALOG,
} from '../data/templates';
import { getPromptScenesForNiche, LIFE_NICHES } from '../data/sceneCatalog';
import { ILLUSTRATED_SCENES } from '../data/illustratedScenes';
import { MusicTrack } from './api';

export interface PromptBuilderOptions {
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime' | 'ban_tin' | 'triet_ly';
  topic?: string;
  niche?: string;
  tone?: string;
  durationSec?: number;
  extraNotes?: string;
  avoidTitles?: string[];
  avoidScenes?: string[];
  musicList?: MusicTrack[];
}

export function buildExternalAIPrompt(opts: PromptBuilderOptions): string {
  const {
    engine,
    topic,
    niche = 'Đa lĩnh vực',
    tone = 'Kể chuyện tự nhiên, cuốn hút như người thật',
    durationSec = 60,
    extraNotes = '',
    avoidTitles = [],
    avoidScenes = [],
    musicList,
  } = opts;

  const tracks = musicList && musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK;
  const musicSection = tracks
    .filter((m) => m.key !== 'tat')
    .map((m) => `- ${m.key}: ${m.ten}${m.mo_ta ? ` (${m.mo_ta})` : ''}`)
    .join('\n');

  const header = `Bạn là Đạo diễn biên kịch chuyên sản xuất video ngắn tiếng Việt chuẩn thương mại cho hệ thống AI Video Studio Pro.
YÊU CẦU ĐẦU VÀO:
- Engine: ${engine === 'kich_tinh' ? 'Phim Kịch Tính & Hội Thoại' : engine === 'ke_chuyen' ? 'Kể Chuyện 2D (Hoạt hình người que đa cảnh)' : engine === 'anime' ? 'Anime 3D (WebGL2 Timeline đa cảnh)' : engine === 'ban_tin' ? 'Bản Tin Truyền Hình & Tài Liệu Báo Chí (Ảnh/Video Thực Tế)' : engine === 'triet_ly' ? 'Triết Lý Neon Studio (Motion Essay Wireframe Đêm Khuya)' : 'HD Vẽ Tay (Whiteboard)'}
- Chủ đề: ${topic?.trim() || '(Hãy tự nghĩ 1 ý tưởng mới lạ, cuốn hút, giữ chân người xem)'}
- Lĩnh vực: ${niche}
- Phong cách: ${tone}
- Thời lượng mục tiêu: khoảng ${durationSec} giây
${avoidTitles.length ? `- TRÁNH TRÙNG các chủ đề vừa làm: ${avoidTitles.slice(0, 10).join(' | ')}\n` : ''}${avoidScenes.length ? `- HẠN CHẾ lặp lại các bối cảnh vừa dùng: ${avoidScenes.slice(0, 10).join(', ')}\n` : ''}${extraNotes.trim() ? `- Ghi chú riêng: ${extraNotes.trim()}\n` : ''}
NGUYÊN TẮC BẮT BUỘC:
1. Viết tiếng Việt tự nhiên, đời thường, câu ngắn gọn có nhịp thở như người thật nói chuyện (KHÔNG văn mẫu sáo rỗng).
2. 3 giây đầu phải có hook gây tò mò hoặc tình huống bất ngờ.
3. CHỈ SỬ DỤNG ĐÚNG tên bối cảnh, tên nhân vật, mã nhạc nền, biểu cảm và khối hình có trong THƯ VIỆN HỆ THỐNG bên dưới (tuyệt đối KHÔNG tự bịa tên ngoài danh sách).
4. Bối cảnh mỗi cảnh PHẢI KHỚP 100% với nội dung lời thoại của cảnh đó (ví dụ: chuyện trên máy bay → "khoang máy bay", chuyện kiện tụng → "tòa án", chuyện tập luyện → "phòng gym", chuyện shop quần áo → "cửa hàng thời trang").
5. Nếu câu chuyện diễn ra ở CÙNG MỘT ĐỊA ĐIỂM qua nhiều cảnh, BẮT BUỘC ĐỔI GÓC MÁY khác nhau để không bị lặp khung hình (ví dụ: "văn phòng hiện đại" → "phòng họp kính" → "hành lang văn phòng" → "pantry văn phòng" → "văn phòng đêm").
6. 100% bối cảnh, trang phục, biển hiệu và tên nhân vật tiếng Việt (hỗ trợ cả hiện đại và cung đình/truyền thống Đại Việt bằng Áo dài, Khăn đóng; tuyệt đối không chữ Trung/Hàn/Nhật hay trang phục nước ngoài).

=== THƯ VIỆN NHẠC NỀN (chọn 1 mã phù hợp nhất) ===
${musicSection}
`;

  const voiceExpressionSection = `=== THẺ BIỂU CẢM & SẮC THÁI GIỌNG ĐỌC (CHÈN TRỰC TIẾP VÀO LỜI THOẠI ĐỂ ĐỌC NHƯ NGƯỜI THẬT) ===
Mọi thẻ [...] bên dưới được hệ thống ẨN 100% khỏi phụ đề màn hình và dùng để điều khiển diễn xuất giọng đọc (ElevenLabs v3 · Vina-TTS · VieNeu-TTS · Edge):
- Sắc thái cảm xúc (đổi màu giọng & nhịp): [vui], [buồn], [giận], [ngạc nhiên], [dịu dàng]
- Âm thanh & hơi thở tự nhiên:
  • [cười] / [cười nhẹ] — bật cười tự nhiên hoặc cười mỉm trêu đùa
  • [thở dài] — tiếng thở dài buồn bã, mệt mỏi, tiếc nuối
  • [há hốc] — giật mình, sốc trước cú twist
  • [thì thầm] — hạ giọng bí mật, căng thẳng, nói nhỏ sát tai
  • [hắng giọng] — dọn giọng trước tuyên bố nghiêm túc
  • [hít thở] — lấy hơi nhẹ trước câu dài hoặc cao trào
  • [nghỉ 0.4s] / [nghỉ 0.6s] — ngắt nhịp kịch tính trước câu chốt
- Mẹo diễn xuất: dùng dấu "..." cho nhịp ngập ngừng, đặt 2–4 từ VIẾT HOA ở tiếng quát/cao trào (vd: "DỪNG LẠI NGAY!"), chèn 1 thẻ phù hợp ở khoảng 50–70% câu cao trào/cảm xúc (KHÔNG spam nhiều thẻ liên tiếp và KHÔNG tự bịa thẻ ngoài danh sách trên).`;

  if (engine === 'kich_tinh') {
    const roleGroups = DRAMA_CHARACTERS.map(
      (g) => `  • ${g.group}: ${g.items.map((i) => i.label).join(', ')}`
    ).join('\n');
    const artList = ILLUSTRATED_SCENES.map((s) => s.keyword).join(', ');
    const sceneText = `• ƯU TIÊN TRANH VẼ TAY HD (${ILLUSTRATED_SCENES.length} ảnh nền thật): ${artList}\n${getPromptScenesForNiche(niche)}`;

    return `${header}
=== KHO NHÂN VẬT CÓ SẴN (chọn tên đúng chính tả — 100% Việt Nam) ===
${roleGroups}
  • Vai bổ sung khác: Chàng rể bị khinh, Quản gia, Đại ca xã hội, Bảo mẫu, Y tá, Bé trai thiên tài, Bé gái, Thầy cố vấn, Chiến thần, Sát thủ, Bảo vệ, Cô hàng xóm, Ông hàng xóm, Chuyên viên tư vấn

=== KHO ${DRAMA_SCENES.length}+ BỐI CẢNH THEO ${LIFE_NICHES.length} NGÁCH ĐỜI SỐNG (PHẢI chọn đúng cụm từ sau CẢNH:) ===
${sceneText}

=== BIỂU CẢM & CỬ CHỈ HỖ TRỢ (32+ động tác & đạo cụ cầm tay) ===
- Biểu cảm: ${DRAMA_EMOTIONS.join(', ')}
- Cử chỉ: ${DRAMA_GESTURES.join(', ')}
- GỢI Ý CẤU TRÚC ĐA DẠNG (chọn 1 kiểu, KHÔNG viết lặp mô-típ cũ): Cold open hành động | Cải trang lật mặt | Đối chất pháp đình | Nhảy thời gian đảo chiều | Hiểu lầm hài hước | Hai góc nhìn đối lập | Điều tra bóc phốt | Chuộc lỗi cảm xúc.

${voiceExpressionSection}

=== LỆNH ĐIỆN ẢNH BẮT BUỘC DÙNG ĐỂ PHIM SINH ĐỘNG ===
- HÌNH: <chén trà | usb | hồ sơ mật | lệnh bài | micro | búa tòa | tiền | điện thoại | thẻ đen | thuốc | hợp đồng> (<chữ ngắn>) — cận cảnh đạo cụ kịch tính
- THỜI GIAN: <Hai giờ sau... / Ba tháng sau...> — thẻ chuyển cảnh điện ảnh
- CẮT ĐÔI: <Tên A> | <Tên B> — khung chia đôi chéo VS đối đầu nảy lửa
- * <Tên A> tát <Tên B> — cảnh cao trào có rung máy & burst comic
- CHỮ: <CÂU NHẤN> — đóng dấu đỏ nổi bật

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về đúng kịch bản, không giải thích ngoài) ===
TÊN: <Tiêu đề phim ngắn gọn>
NHẠC: <mã nhạc trong thư viện ở trên>
VAI: <Tên ngắn 1> = <Tên nhân vật trong kho> (tùy chọn phụ kiện); <Tên ngắn 2> = <Tên nhân vật trong kho>
  ↳ Phụ kiện tùy biến hỗ trợ trong ngoặc: tai nghe, kính đen, kính tròn, khăn, thẻ, mic, băng đầu, áo choàng, mũ bếp, mũ phi công, vòng cổ, còi, ghim áo, khẩu trang

CẢNH: <tên bối cảnh KHỚP nội dung>
CÓ: <Tên ngắn 1> (<biểu cảm>); <Tên ngắn 2> (<biểu cảm>)
<Tên ngắn 1> (<biểu cảm>, <cử chỉ mới đa dạng>): [thì thầm] <Lời thoại ngắn dưới 25 từ>
<Tên ngắn 2> (<biểu cảm>, <cử chỉ mới đa dạng>): [ngạc nhiên] <Lời đáp tự nhiên, có nhịp thở>
HÌNH: <đạo cụ> (<chữ>)
THỜI GIAN: <mốc thời gian>
KỂ: [thở dài] <Lời dẫn chuyển cảnh tự nhiên nếu cần>
VÀO: <Tên ngắn 3>
CẮT ĐÔI: <Tên ngắn 1> | <Tên ngắn 2>

CẢNH: <đổi sang bối cảnh khác phù hợp diễn biến tiếp theo>
...

KẾT: <Dòng chốt 1> | <Dòng chốt 2>`;
  }

  if (engine === 'ke_chuyen') {
    const artList = ILLUSTRATED_SCENES.map((s) => s.keyword).join(', ');
    const sceneText = `• ƯU TIÊN TRANH VẼ TAY HD (${ILLUSTRATED_SCENES.length} ảnh nền thật): ${artList}\n${getPromptScenesForNiche(niche)}`;

    return `${header}
=== KHO ${STORY_SCENES_CATALOG.length}+ BỐI CẢNH 2D THEO ${LIFE_NICHES.length} NGÁCH ĐỜI SỐNG (nên dùng 4–5 cảnh khác nhau không lặp) ===
${sceneText}

=== TỪ KHÓA ĐẶT TÊN NHÂN VẬT ĐỂ HỆ THỐNG TỰ MẶC ĐÚNG TRANG PHỤC ===
${STORY_CHARACTER_PRESETS.join(', ')}

=== KHỐI TRỰC QUAN HỖ TRỢ (nên chèn 1–3 khối để video cuốn hút) ===
${STORY_BLOCKS.map((b) => `- ${b.label}: dùng cú pháp\n${b.snippet.trim()}`).join('\n')}

${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về đúng kịch bản) ===
TÊN: <Tiêu đề hấp dẫn>
NHẠC: <mã nhạc trong thư viện>

CẢNH: <tên cảnh khớp nội dung> | <Nhân vật 1>, <Nhân vật 2>
<Nhân vật 1> (cười/nghiêm/lo/giận/ấm áp/buồn/ngạc nhiên): [cười nhẹ] <Lời thoại tự nhiên>
KỂ: [ngạc nhiên] <Lời dẫn ngắn gọn>

CẢNH: <cảnh mới khác cảnh trước> | <Nhân vật>
<Chèn 1 khối BẢNG / SO SÁNH / HÓA ĐƠN / THẺ / ĐÁ RƠI / NGÃ RẼ / BẬC THANG>
KỂ: <Phân tích ngắn>

KẾT: <Dòng chốt 1> | <Dòng chốt 2> | <Câu hỏi kêu gọi bình luận>`;
  }

  if (engine === 'anime') {
    const sceneLines = ANIME_3D_SCENES.map(
      (s) => `- "${s.id}": ${s.ten} [ánh sáng hợp lệ: ${s.buoi.join('|')}]`
    ).join('\n');

    return `${header}
=== KHO 39 BỐI CẢNH ANIME 3D (WebGL2) ===
${sceneLines}

=== THAM SỐ HỢP LỆ ===
- camera: "zoom_in" | "zoom_out" | "pan" | "orbit" | "static"
- character: "nam" | "nam_balo" | "me" | "none"
- seconds: số từ 3 đến 6 (tổng 4–6 shot khác nhau không lặp)

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về DUY NHẤT 1 khối JSON hợp lệ để dán thẳng vào Studio) ===
{
  "title": "Tên video ngắn gọn",
  "recommendedMusic": "<mã nhạc trong thư viện>",
  "shots": [
    {
      "scene": "<id chính xác trong kho 39 cảnh>",
      "buoi": "<một giá trị buoi hợp lệ của scene đó>",
      "camera": "zoom_in",
      "character": "nam",
      "seconds": 4,
      "title": "Tiêu đề ngắn hiện trên màn hình",
      "sub": "Mô tả 1 câu hấp dẫn"
    }
  ]
}`;
  }

  if (engine === 'triet_ly') {
    return `${header}
${voiceExpressionSection}

=== THƯ VIỆN TRIẾT LÝ NEON (3.600+ BỐI CẢNH WIREFRAME · 24 ẨN DỤ NEON) ===
- 40 Kiến trúc gốc × 15 Biến thể khí quyển/ánh sáng × 6 Bảng màu = 3.600+ bối cảnh riêng biệt (dùng cú pháp <base> hoặc <base>__<variant>__<accent>)
- 40 kiến trúc gốc: hanh_lang_vo_tan, can_phong_trong, phong_dem_suy_tu, tram_xe_dem, san_thuong_dem, cau_thang_xoan, thu_vien_bong_toi, ga_tau_dem, cua_so_mua, con_duong_ngan_sao, san_khau_anh_sang, ban_lam_viec_dem, phong_khach_dem, cau_vuot_anh_den, ben_cang_suong, hanh_lang_guong, san_ga_mua, cua_hang_0h, quan_ca_phe_khuya, ban_cong_thanh_pho, phong_thu_am_dem, rap_chieu_phim_trong, hanh_lang_benh_vien_dem, cong_vien_den_duong, cau_sat_qua_song, phong_hoc_trong, phong_hop_khuya, goc_bep_khuya, tram_xang_dem, bai_do_xe_ngam, vuon_tre_gio, dinh_doi_ngam_sao, bo_bien_dem, nha_ga_metro, hanh_lang_chung_cu, cua_kinh_toa_nha, goc_pho_den_vang, thu_vien_co, phong_ve_tranh, san_khau_trong
- 15 biến thể khí quyển (variant): tinh_lang, ho_phach, trang_xanh, mua_kinh, suong_khuya, goc_rong, can_trung_tam, nguoc_sang, bui_sao, bong_dai, nhip_neon, chan_troi, phan_chieu, den_don_doc, binh_minh
- 24 Đồ họa Ẩn dụ Neon: con_lac, dau_x, thanh_nang_luong, so_sanh, dien_thoai_dem, ban_co, khoi_lap_phuong, cua_anh_sang, can_bang, vong_lap, do_thi_song, la_ban, dong_ho_cat, mat_na, cau_noi, nhiet_ke_cam_xuc, ngon_nen, chiec_long, tam_guong, cuon_so_thoi_gian, con_duong_re_nhanh, vien_pin, tin_nhan_chua_gui, ngoi_nha_noi_tam
- 6 Tư thế nhân vật: dung, suy_ngam, chi_tay, mo_cua, quay_lung, hai_nguoi
- 4 Trang phục: nam_hoodie, nam_ao_choang, nu_ao_choang, nu_len
- 6 Bảng màu neon: amber_cyan, violet_ice, crimson_gold, emerald_mint, monochrome_gold, cobalt_rose
- Nhạc nền chuyên dụng: triet_ly_dem_khuya (hoặc tram_lang, lang_man, lofi_chill)

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về đúng kịch bản, không giải thích ngoài) ===
TIÊU ĐỀ: <Tiêu đề sâu sắc, ngắn gọn>
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: <nam_hoodie | nam_ao_choang | nu_ao_choang | nu_len>
MÀU: <amber_cyan | violet_ice | crimson_gold | emerald_mint | monochrome_gold | cobalt_rose>

CẢNH: hanh_lang_vo_tan__mua_kinh__amber_cyan | con_lac | trái: giữ lại | phải: buông tay | nhãn: lưng chừng | pose: dung
[thở dài] Đau hơn cả việc kết thúc... là cứ dây dưa không có hồi kết.

CẢNH: can_phong_trong__anh_roi__amber_cyan | dau_x | nhãn: câu trả lời rõ ràng; lý do đủ đẹp để ở lại | pose: mo_cua
[dịu dàng] Cái bẫy lớn nhất không nằm ở người kia, mà ở chỗ bạn tự giữ cửa cho một căn phòng đã trống rỗng.

(Dùng 5–7 cảnh không trùng bối cảnh liền kề, kết thúc bằng cảnh cua_anh_sang | pose: quay_lung thật đọng lại.)`;
  }

  if (engine === 'ban_tin') {
    return `${header}
${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — BẢN TIN HIỆN ĐẠI / TÀI LIỆU BÁO CHÍ ===
- Dùng 4–5 cảnh khác nhau, mỗi cảnh ghi rõ \`keyword:\` (2–4 từ tiếng Anh cụ thể) để AI tự động tìm ảnh tư liệu báo chí thật không trùng lặp.

TIÊU ĐỀ: <Tiêu đề tin ngắn gọn, sắc nét>
NGUỒN: <BẢN TIN CÔNG NGHỆ 24H / HỒ SƠ BÁO CHÍ>
DATELINE: <TP.HCM · 2026>
TICKER: <Tin chạy 1> | <Tin chạy 2> | <Tin chạy 3>

CẢNH: <NHÃN IN HOA> | <Tít phụ nổi bật trên bảng tin> | keyword: <english photo keyword>
[hắng giọng] <Lời dẫn biên tập viên tự nhiên, nhịp chắc, 1–2 câu súc tích>.`;
  }

  // vetay
  return `${header}
${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — HD VẼ TAY (WHITEBOARD) ===
- Mở đầu bằng:
  TIÊU ĐỀ: <Tiêu đề video>
  NGUỒN: <Nguồn hoặc thể loại>
- Sau đó là 5 đến 7 Ô vẽ, mỗi Ô cách nhau đúng 1 dòng trống.
- Mỗi Ô gồm 2 phần:
  Dòng 1: <Chữ to ngắn gọn dưới 18 ký tự> | <chữ nhỏ bổ sung>
  Dòng 2 trở đi: Lời đọc tiếng Việt tự nhiên, súc tích (1–2 câu).
- Đánh số "1.", "2.", "3." cho các ý chính.
- Có sẵn **1.344+ thành phần vẽ tay phủ 24 lĩnh vực** (Tâm lý & Não bộ, Tài chính & Đầu tư, Công nghệ & AI, Kinh doanh & Startup, Marketing, Năng suất, Sức khỏe & Giấc ngủ, Thể thao, Bất động sản, Pháp lý, Giáo dục, Y tế, Ẩm thực, Bán hàng, Du lịch, Gia đình, Khoa học, Môi trường, Giao thông, Thời trang, Truyền thông, An ninh mạng, Lãnh đạo & Nhân sự, Sáng tạo).
- Hệ thống tự động chọn đúng hình vẽ theo nội dung, hoặc bạn có thể gắn mã gợi ý cuối dòng 1 (ví dụ: \`@tl_tri_hoan_cam_xuc\`, \`@tl_hach_hanh_nhan_bao_dong\`, \`@tc_lai_kep_tang_truong\`, \`@cn_tri_tue_nhan_tao_ai\`, \`@sk_ngu_sau_8_tieng\`, \`@bds_mua_nha_lan_dau\`).
- Ô cuối cùng thêm "@logo" ở cuối dòng 1 để hiện logo thương hiệu & lời kêu gọi hành động.
- Kèm dòng gợi ý mã nhạc nền phù hợp ở cuối (CHỈ để tham khảo hoặc ghi chú riêng).

MẪU:
TIÊU ĐỀ: 3 sai lầm khiến bạn luôn thiếu tiền
NGUỒN: Tài chính cá nhân thực chiến

Lương về là hết | vì sao vậy?
[thở dài] Bạn có từng tự hỏi vì sao mới giữa tháng mà tài khoản đã gần chạm đáy?

1. Không tách ví | tiêu trước tiết kiệm sau
[ngạc nhiên] Một: hầu hết mọi người chỉ giữ lại phần thừa cuối tháng thay vì trích quỹ ngay khi nhận lương.

...

Lưu video ngay | áp dụng tuần này @logo
[cười nhẹ] Lưu lại và thử áp dụng từ kỳ lương tới để thấy khác biệt rõ rệt nhé.`;
}
