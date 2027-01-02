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
import {
  PHILOSOPHY_ACCENTS,
  PHILOSOPHY_ACCESSORIES,
  PHILOSOPHY_ARCH_COUNT,
  PHILOSOPHY_BASE_SCENES,
  PHILOSOPHY_METAPHOR_STYLES,
  PHILOSOPHY_METAPHORS,
  PHILOSOPHY_OUTFITS,
  PHILOSOPHY_POSES,
  PHILOSOPHY_POSITIONS,
  PHILOSOPHY_TOTAL_ELEMENTS,
  PHILOSOPHY_TOTAL_SCENES,
  PHILOSOPHY_VARIANTS,
} from '../data/philosophyCatalog';
import { MusicTrack } from './api';

export interface PromptBuilderOptions {
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay';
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

  const durLabel =
    durationSec >= 120 || (durationSec >= 60 && durationSec % 60 === 0)
      ? durationSec % 60 === 0
        ? `${durationSec / 60} phút (${durationSec} giây)`
        : `${Math.floor(durationSec / 60)} phút ${durationSec % 60} giây (${durationSec} giây)`
      : `${durationSec} giây`;

  const header = `Bạn là Đạo diễn biên kịch chuyên sản xuất video tiếng Việt cuốn hút cho hệ thống AI Video Studio.
YÊU CẦU ĐẦU VÀO:
- Engine: ${engine === 'kich_tinh' ? 'Phim Kịch Tính & Hội Thoại' : engine === 'ke_chuyen' ? 'Kể Chuyện 2D (Hoạt hình người que đa cảnh)' : engine === 'anime' ? 'Anime 3D (Timeline đa cảnh)' : engine === 'ban_tin' ? 'Bản Tin Truyền Hình & Tài Liệu Báo Chí (Ảnh/Video Thực Tế)' : engine === 'triet_ly' ? 'Triết Lý Studio' : engine === 'shotcraft' ? 'ShotCraft Motion (150.000+ tổ hợp cảnh)' : engine === 'cat_giay' ? 'Cắt Giấy Studio (1,29 triệu+ tổ hợp cắt giấy vintage)' : 'HD Vẽ Tay (Whiteboard)'}
- Chủ đề: ${topic?.trim() || '(Hãy tự nghĩ 1 ý tưởng mới lạ, cuốn hút, giữ chân người xem)'}
- Lĩnh vực: ${niche}
- Phong cách: ${tone}
- Thời lượng mục tiêu: khoảng ${durLabel}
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

  const voiceExpressionSection = `=== DIỄN ĐẠT GIỌNG ĐỌC TỰ NHIÊN (ƯU TIÊN CÂU CHỮ ĐỜI THƯỜNG, KHÔNG LẠM DỤNG THẺ) ===
- Ưu tiên viết câu tiếng Việt trôi chảy, dấu phẩy/dấu chấm đúng nhịp thở tự nhiên — hệ thống tự đọc truyền cảm mà không cần gắn thẻ trên mọi câu.
- Chỉ chèn thẻ [...] RẤT TIẾT CHẾ ở 1–2 điểm nhấn thật sự cần thiết:
  • Đổi sắc thái cảm xúc: [vui], [buồn], [giận], [ngạc nhiên], [dịu dàng]
  • Nhịp nghỉ kịch tính: [nghỉ 0.4s] / [nghỉ 0.6s]
  • Sắc thái bổ sung: [cười], [cười nhẹ], [thở dài], [há hốc], [thì thầm], [hắng giọng], [hít thở]
- KHÔNG chèn thẻ liên tiếp, KHÔNG ép [thở dài] / [thì thầm] vào câu kể bình thường.`;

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
<Tên ngắn 1> (<biểu cảm>, <cử chỉ mới đa dạng>): <Lời thoại ngắn dưới 25 từ>
<Tên ngắn 2> (<biểu cảm>, <cử chỉ mới đa dạng>): <Lời đáp tự nhiên, có nhịp thở>
HÌNH: <đạo cụ> (<chữ>)
THỜI GIAN: <mốc thời gian>
KỂ: <Lời dẫn chuyển cảnh tự nhiên nếu cần>
VÀO: <Tên ngắn 3>
CẮT ĐÔI: <Tên ngắn 1> | <Tên ngắn 2>

CẢNH: <đổi sang bối cảnh khác phù hợp diễn biến tiếp theo>
...

KẾT: <Dòng chốt 1> | <Dòng chốt 2>`;
  }

  if (engine === 'ke_chuyen') {
    const artList = ILLUSTRATED_SCENES.map((s) => s.keyword).join(', ');
    const sceneText = `• ƯU TIÊN TRANH VẼ TAY HD (${ILLUSTRATED_SCENES.length} ảnh nền thật): ${artList}\n${getPromptScenesForNiche(niche)}`;
    const minKc = Math.max(4, Math.round(durationSec / 15));
    const maxKc = Math.max(minKc + 1, Math.round(durationSec / 10));

    return `${header}
=== KHO ${STORY_SCENES_CATALOG.length}+ BỐI CẢNH 2D THEO ${LIFE_NICHES.length} NGÁCH ĐỜI SỐNG (nên dùng ${minKc}–${maxKc} cảnh khác nhau không lặp) ===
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
<Nhân vật 1> (cười/nghiêm/lo/giận/ấm áp/buồn/ngạc nhiên): <Lời thoại tự nhiên>
KỂ: <Lời dẫn ngắn gọn>

CẢNH: <cảnh mới khác cảnh trước> | <Nhân vật>
<Chèn 1–2 khối trực quan khác nhau: BẢNG / SO SÁNH / HÓA ĐƠN / THẺ / ĐÁ RƠI / NGÃ RẼ / BẬC THANG / CÂN BẰNG / VÒNG TRÒN / PHỄU / TRÍCH DẪN / TIN NHẮN / KIM TỰ THÁP / ĐỒNG HỒ / SƠ ĐỒ / ĐIỆN THOẠI / NHÂN HÓA / PHÁT SÓNG / MẶT CẮT / BÓNG NGHĨ / HỎI ĐÁP>
KỂ: <Phân tích ngắn>

KẾT: <Dòng chốt 1> | <Dòng chốt 2> | <Câu hỏi kêu gọi bình luận>`;
  }

  if (engine === 'anime') {
    const sceneLines = ANIME_3D_SCENES.map(
      (s) => `- "${s.id}": ${s.ten} [ánh sáng hợp lệ: ${s.buoi.join('|')}]`
    ).join('\n');
    const minShots = Math.max(4, Math.round(durationSec / 8));
    const maxShots = Math.max(minShots + 2, Math.round(durationSec / 5));

    return `${header}
=== KHO 39 BỐI CẢNH ANIME 3D ===
${sceneLines}

=== THAM SỐ HỢP LỆ ===
- camera: "zoom_in" | "zoom_out" | "pan" | "orbit" | "static"
- character: "nam" | "nam_balo" | "me" | "none"
- seconds: số từ 3 đến 6 (tổng ${minShots}–${maxShots} shot khác nhau không lặp)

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
    const baseIds = PHILOSOPHY_BASE_SCENES.map((b) => b.id).join(', ');
    const varIds = PHILOSOPHY_VARIANTS.map((v) => v.id).join(', ');
    const accIds = PHILOSOPHY_ACCENTS.map((a) => a.id).join(', ');
    const metIds = PHILOSOPHY_METAPHORS.map((m) => m.id).join(', ');
    const stIds = PHILOSOPHY_METAPHOR_STYLES.map((s) => s.id).join(', ');
    const outfitIds = PHILOSOPHY_OUTFITS.map((o) => o.id).join(', ');
    const propIds = PHILOSOPHY_ACCESSORIES.map((p) => p.id).join(', ');
    const poseIds = PHILOSOPHY_POSES.map((p) => p.id).join(', ');
    const posIds = PHILOSOPHY_POSITIONS.map((p) => p.id).join(', ');
    const minSc = Math.max(4, Math.round(durationSec / 12));
    const maxSc = Math.max(minSc + 2, Math.round(durationSec / 8));

    return `${header}
${voiceExpressionSection}

=== THƯ VIỆN TRIẾT LÝ (${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ BỐI CẢNH · ${PHILOSOPHY_TOTAL_ELEMENTS.toLocaleString('vi-VN')}+ TỔ HỢP THÀNH PHẦN) ===
- ${PHILOSOPHY_BASE_SCENES.length} Kiến trúc gốc (${PHILOSOPHY_ARCH_COUNT} họ vẽ riêng) × ${PHILOSOPHY_VARIANTS.length} Biến thể khí quyển × ${PHILOSOPHY_ACCENTS.length} Bảng màu = ${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ bối cảnh (cú pháp: <base>__<variant>__<accent>)
- ${PHILOSOPHY_BASE_SCENES.length} kiến trúc gốc: ${baseIds}
- ${PHILOSOPHY_VARIANTS.length} biến thể khí quyển (variant): ${varIds}
- ${PHILOSOPHY_ACCENTS.length} bảng màu: ${accIds}
- ${PHILOSOPHY_METAPHORS.length} Đồ họa Ẩn dụ: ${metIds}
- ${PHILOSOPHY_METAPHOR_STYLES.length} Kiểu hiển thị ẩn dụ (khóa \`kiểu:\`): ${stIds}
- ${PHILOSOPHY_OUTFITS.length} Nhân vật / Trang phục (header \`NHÂN VẬT:\` hoặc khóa \`nhân vật:\`): ${outfitIds}
- ${PHILOSOPHY_ACCESSORIES.length} Phụ kiện cầm tay / đeo (header \`PHỤ KIỆN:\` hoặc khóa \`phụ kiện:\`): ${propIds}
- ${PHILOSOPHY_POSES.length} Tư thế (khóa \`pose:\`): ${poseIds}
- ${PHILOSOPHY_POSITIONS.length} Vị trí dàn dựng chống đè (khóa \`vị trí:\`): ${posIds}
- Nhạc nền chuyên dụng: triet_ly_dem_khuya (hoặc tram_lang, lang_man, lofi_chill)

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về đúng kịch bản, không giải thích ngoài) ===
TIÊU ĐỀ: <Tiêu đề sâu sắc, ngắn gọn>
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: <1 mã trong ${PHILOSOPHY_OUTFITS.length} nhân vật>
PHỤ KIỆN: <1 mã trong ${PHILOSOPHY_ACCESSORIES.length} phụ kiện>
MÀU: <1 mã trong ${PHILOSOPHY_ACCENTS.length} bảng màu>

CẢNH: hanh_lang_vo_tan__mua_kinh__amber_cyan | con_lac | trái: giữ lại | phải: buông tay | nhãn: lưng chừng | pose: dung | vị trí: trai
Đau hơn cả việc kết thúc là cứ dây dưa không có hồi kết.

CẢNH: hai_dang_vach_da__suong_khuya__amber_cyan | ngon_hai_dang | nhãn: hướng về phía trước | kiểu: vong_song | nhân vật: nam_ao_dai | phụ kiện: den_long | pose: quay_lung | vị trí: xa_trung_tam
Bạn không chậm trễ. Bạn vẫn đang trở thành phiên bản bình an hơn của chính mình.

(Dùng ${minSc}–${maxSc} cảnh đa dạng không trùng bối cảnh liền kề, luân phiên vị trí & tư thế, kết thúc bằng cảnh cua_anh_sang hoặc ngon_hai_dang thật đọng lại.)`;
  }

  if (engine === 'shotcraft') {
    const targetSc = Math.max(5, Math.min(12, Math.round(durationSec / 9)));
    const minSc = Math.max(5, targetSc - 1);
    const maxSc = Math.max(minSc + 1, Math.min(12, targetSc + 1));
    return `${header}
${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — SHOTCRAFT MOTION (125 SHOT RECIPES) ===
- Dùng ${minSc}–${maxSc} cảnh, KHÔNG lặp 2 shot liên tiếp, và MỌI nhãn / tiêu đề / số liệu / thẻ PHẢI bám sát 100% chủ đề nội dung (tuyệt đối KHÔNG ghi chữ kỹ thuật dựng video như "30 FPS", "1080p", "150K cảnh", "WORKSPACE" trừ khi video nói về phần mềm dựng phim).
- Chọn đúng \`shot_id\` theo ý nghĩa từng đoạn lời thoại:
  • Mở màn / Hook gây tò mò → \`spotlight-hero-card\`, \`marker-underline-title\` hoặc \`paper-title-card\`
  • Phân tích cấu trúc / bảng chọn / so sánh 2 mức giá → \`basic-3d-scene\` (hỗ trợ \`số liệu: 49K vs 55K\` và 3 ý chính trong \`thẻ:\`)
  • So sánh trực diện Trước ↔ Sau hoặc 2 lựa chọn → \`before-after-slider-scrub\` (\`thẻ: <Vế trái>; <Vế phải>\`)
  • Biểu đồ số liệu / tăng trưởng / so sánh các mốc giá → \`chart-live-moves\` (\`thẻ: <Mốc 1: Số>; <Mốc 2: Số>; <Mốc 3: Số>\`, VD \`Size S 35K; Size M 49K; Size L 55K\`)
  • Tỉ lệ % / mức độ tập trung → \`gauge-readout-moves\`
  • Liệt kê thẻ ý chính / lý do → \`deck-deal-flyin\` hoặc \`quad-split-parallel-scenes\`
  • Quy trình từng bước / dòng thời gian → \`timeline-travel\` hoặc \`terminal-3d\`
  • Nhấn mạnh câu nói / cảm xúc giọng đọc → \`voice-waveform-live\` hoặc \`fui-hud-moves\`
  • Hội thoại 2 vai (\`Tên A:\` / \`Tên B:\`) → \`card-flip-reveal\`
  • Kết màn / CTA kêu gọi tương tác → \`logo-shrink-wordmark-lockup\` (ghi đúng lời kêu gọi vào \`số liệu:\`, VD \`số liệu: BÌNH LUẬN Ý KIẾN\`)
- Viết lời thoại tiếng Việt tự nhiên, dùng dấu câu (\`...\`, \`?\`, \`!\`) để tạo nhịp điệu; có thể chèn nhẹ \`[nghỉ 0.4s]\` hoặc sắc thái \`[vui]\`, \`[ngạc nhiên]\`, \`[nghiêm]\`, \`[ấm áp]\` — KHÔNG lạm dụng thẻ cười/hắt xì.

TIÊU ĐỀ: <Tiêu đề ngắn gọn>
THƯƠNG HIỆU: <Tên kênh của bạn hoặc để trống>
PHONG CÁCH: <midnight_saas | ink_press_cream | cyber_hud | porcelain_apple | emerald_finance | editorial_paper>
NHẠC: <mã nhạc phù hợp chủ đề>
KHUNG: doc
CHUYỂN CẢNH: auto

CẢNH: <shot_id> | nhãn: <NHÃN NGẮN> | tiêu đề: <Tiêu đề lớn> | số liệu: <con số/so sánh nổi bật> | thẻ: <ý 1; ý 2; ý 3>
<Lời dẫn hoặc hội thoại tự nhiên 1–2 câu>.`;
  }

  if (engine === 'cat_giay') {
    const minSc = Math.max(6, Math.round(durationSec / 9));
    const maxSc = Math.max(minSc + 2, Math.round(durationSec / 5));
    return `${header}
${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — CẮT GIẤY STUDIO (2 TRIỆU+ TỔ HỢP, CHỐNG LẶP KHUÔN) ===
- Phong cách cắt giấy báo in vintage: nhân vật mực đan nét, băng rôn xé giấy, đạo cụ bật nhảy, 4 chế độ bàn quầy (\`full_counter\`, \`low_ledge\`, \`floating_collage\`, \`spotlight_no_desk\`) & 7 kiểu chuyển cảnh giấy thủ công.
- QUAN TRỌNG — KHÔNG LẶP THỨ TỰ CỐ ĐỊNH: chọn 1 trong 5 cấu trúc kể chuyện hợp chủ đề nhất:
  (A) Báo chí điều tra: \`newspaper_clip\` → \`receipt_bill\` → \`sticky_board\` → \`polaroid_collage\` → kết ngắn.
  (B) Đối thoại hài 2 vai: mở tình huống → \`phone_app\`/\`business_card\` → \`buttons_stack\` → \`metaphor_icon\` → \`split_debate\`.
  (C) Hóa đơn & Số liệu thực tế: \`stat_counter\` → \`receipt_bill\` → \`bar_chart\` → \`before_after\` → \`cta_outro\`.
  (D) Năng suất & Quy trình: \`calendar\` → \`bar_chart\` → \`timeline_steps\` → \`checklist_pad\` → kết.
  (E) Sức khỏe / Tâm lý đời thường: \`polaroid_collage\` → \`checklist_pad\` → \`before_after\` → \`book_cover\` → kết.
- Dùng ${minSc}–${maxSc} cảnh; **KHÔNG dùng trùng \`dao_cu\` quá 1 lần trong cùng video**, KHÔNG lặp 2 \`chuyen\` liền nhau, KHÔNG lặp 2 \`mau_nhan\` liền nhau, tự đổi \`ban:\` (\`low_ledge\`, \`floating_collage\`, \`spotlight_no_desk\`) cho cảnh đạo cụ lớn.
- 16 bối cảnh nội thất: xuong_in, tiem_may_lanh, quan_nuoc, van_phong_dev, quan_ca_phe, lop_hoc, nha_sach, phong_kham, quay_ngan_hang, studio_podcast, cua_hang_ban_le, nha_bep, phong_toa, phong_gym, cho_viet, san_thuong_dem.
- 16 nền tia nắng / bảng đen: nang_am, do_khung_hoang, xanh_giai_phap, xanh_mang_xa_hoi, dem_tri_tue, cam_ap_luc, xanh_ngoc_diu, vang_phat_hien, tim_bi_an, xam_giay_bao, hong_tam_su, nau_co_dien, xanh_la_tuoi, do_gach_bao, xanh_bien_sau, kem_sang_tao.
- 24 nhân vật: dev_tre, chu_tho_in, tho_may_lanh, co_ban_nuoc, nu_marketer, ceo_nam, nu_ceo, bac_si, luat_su, barista, sinh_vien_nam, sinh_vien_nu, co_giao, chu_shop, tai_xe, nong_dan, streamer, chuyen_gia_tai_chinh, dau_bep, ky_su_xay_dung, nha_thiet_ke, co_hang_xom, ong_chu_kho_tinh, be_thong_minh.
- 12 cảm xúc: binh_thuong, vui, hoang_loan, soc, nghi_ngo, gian, do_mo_hoi, suy_ngam, tu_tin, buon, giai_thich, ngac_nhien.
- 12 tư thế: mac_dinh, om_dau, nhun_vai, chi_tay, cam_dien_thoai, cam_danh_thiep, cam_vi_tien, cam_but_do, cam_sach, cam_ly_ca_phe, xua_tay, chong_cam.
- 22 đạo cụ (\`dao_cu:\`): none, speech_bubble, phone_app, social_post, business_card, calendar, book_cover, diagram_callout, buttons_stack, split_debate, metaphor_icon, stat_counter, ribbon_stack, cta_outro, newspaper_clip, sticky_board, before_after, bar_chart, timeline_steps, receipt_bill, polaroid_collage, checklist_pad.
- Tùy chọn mỗi cảnh: \`bo_cuc:\` (hero_center|left_spotlight|right_spotlight|closeup_dramatic|tilted_zine|bottom_peek), \`goc_may:\` (ken_in|ken_out|pan_left|pan_right|punch_zoom|gentle_float), \`ban:\` (full_counter|low_ledge|floating_collage|spotlight_no_desk), \`chuyen:\` (auto|paper_rip|paper_rip_diag|page_curl|paper_drop|paper_slide|zoom_rip|snap_cut).
- 8 màu băng rôn (\`mau_nhan:\`): do, den, vang, kem, xanh_la, xanh_duong, cam, tim.

CHỈ TRẢ VỀ ĐÚNG CÚ PHÁP (thay đổi bối cảnh, vai, bàn quầy, bảng màu & đạo cụ theo chủ đề người dùng — KHÔNG chép y nguyên ví dụ dưới):
TIÊU ĐỀ: <Tiêu đề sắc nét theo chủ đề>
BÀN QUẦY: <chọn 1 trong 12 bàn quầy hợp chủ đề>
BẢNG MÀU: <chọn 1 trong 10 lớp giấy vintage>
NHẠC: <hai_huoc | cong_nghe | nhe_nhang | kich_tinh>
VAI: <Tên A> = <id_nhân_vật_1>; <Tên B> = <id_nhân_vật_2>

CẢNH: <bối cảnh hợp nội dung> | nhan: <NHÃN NGẮN> | mau_nhan: <màu> | bo_cuc: <bố cục> | goc_may: <góc máy> | ban: <chế độ bàn> | chuyen: auto | dao_cu: <1 đạo cụ hợp cảnh> | noi_dung: <dữ liệu cách dấu ;>
<Lời thoại hoặc KỂ ngắn gọn, tự nhiên>`;
  }

  if (engine === 'ban_tin') {
    const minSc = Math.max(4, Math.round(durationSec / 14));
    const maxSc = Math.max(minSc + 1, Math.round(durationSec / 10));
    return `${header}
${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — BẢN TIN HIỆN ĐẠI / TÀI LIỆU BÁO CHÍ ===
- Dùng ${minSc}–${maxSc} cảnh khác nhau, mỗi cảnh ghi rõ \`keyword:\` (2–4 từ tiếng Anh cụ thể) để AI tự động tìm ảnh tư liệu báo chí thật không trùng lặp.

TIÊU ĐỀ: <Tiêu đề tin ngắn gọn, sắc nét>
NGUỒN: <BẢN TIN CÔNG NGHỆ 24H / HỒ SƠ BÁO CHÍ>
DATELINE: <TP.HCM · 2026>
TICKER: <Tin chạy 1> | <Tin chạy 2> | <Tin chạy 3>

CẢNH: <NHÃN IN HOA> | <Tít phụ nổi bật trên bảng tin> | keyword: <english photo keyword>
<Lời dẫn biên tập viên tự nhiên, nhịp chắc, 1–2 câu súc tích>.`;
  }

  // vetay
  const minCells = Math.max(4, Math.round(durationSec / 12));
  const maxCells = Math.max(minCells + 2, Math.round(durationSec / 8));
  return `${header}
${voiceExpressionSection}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — HD VẼ TAY (WHITEBOARD) ===
- Mở đầu bằng:
  TIÊU ĐỀ: <Tiêu đề video>
  NGUỒN: <Nguồn hoặc thể loại>
- Sau đó là ${minCells} đến ${maxCells} Ô vẽ, mỗi Ô cách nhau đúng 1 dòng trống.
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
Bạn có từng tự hỏi vì sao mới giữa tháng mà tài khoản đã gần chạm đáy?

1. Không tách ví | tiêu trước tiết kiệm sau
Một: hầu hết mọi người chỉ giữ lại phần thừa cuối tháng thay vì trích quỹ ngay khi nhận lương.

...

Lưu video ngay | áp dụng tuần này @logo
Lưu lại và thử áp dụng từ kỳ lương tới để thấy khác biệt rõ rệt nhé.`;
}
