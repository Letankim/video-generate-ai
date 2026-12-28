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
import { MusicTrack } from './api';

export interface PromptBuilderOptions {
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime';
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
- Engine: ${engine === 'kich_tinh' ? 'Phim Kịch Tính & Hội Thoại' : engine === 'ke_chuyen' ? 'Kể Chuyện 2D (Hoạt hình người que đa cảnh)' : engine === 'anime' ? 'Anime 3D (WebGL2 Timeline đa cảnh)' : 'HD Vẽ Tay (Whiteboard)'}
- Chủ đề: ${topic?.trim() || '(Hãy tự nghĩ 1 ý tưởng mới lạ, dễ viral, không sáo rỗng)'}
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
6. 100% BỐI CẢNH, TRANG PHỤC, BIỂN HIỆU VÀ TÊN NHÂN VẬT VIỆT NAM — tuyệt đối không viết bối cảnh, tên gọi hay trang phục nước ngoài (không cổ trang nước ngoài, không quán mì nước ngoài, không phố đêm nước ngoài).

=== THƯ VIỆN NHẠC NỀN (chọn 1 mã phù hợp nhất) ===
${musicSection}
`;

  if (engine === 'kich_tinh') {
    const roleGroups = DRAMA_CHARACTERS.map(
      (g) => `  • ${g.group}: ${g.items.map((i) => i.label).join(', ')}`
    ).join('\n');
    const scenesByGroup = new Map<string, string[]>();
    DRAMA_SCENES.forEach((s) => {
      const arr = scenesByGroup.get(s.group) || [];
      arr.push(s.keyword);
      scenesByGroup.set(s.group, arr);
    });
    const sceneText = Array.from(scenesByGroup.entries())
      .map(([g, list]) => `  • ${g}: ${list.join(', ')}`)
      .join('\n');

    return `${header}
=== KHO NHÂN VẬT CÓ SẴN (chọn tên đúng chính tả — 100% Việt Nam) ===
${roleGroups}
  • Vai bổ sung khác: Chàng rể bị khinh, Quản gia, Đại ca xã hội, Bảo mẫu, Y tá, Bé trai thiên tài, Bé gái, Thầy cố vấn, Chiến thần, Sát thủ, Bảo vệ, Cô hàng xóm, Ông hàng xóm, Chuyên viên tư vấn

=== KHO BỐI CẢNH CÓ SẴN (PHẢI chọn đúng cụm từ tiếng Việt sau CẢNH:) ===
${sceneText}

=== BIỂU CẢM & CỬ CHỈ HỖ TRỢ ===
- Biểu cảm: ${DRAMA_EMOTIONS.join(', ')}
- Cử chỉ: ${DRAMA_GESTURES.join(', ')}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về đúng kịch bản, không giải thích ngoài) ===
TÊN: <Tiêu đề phim ngắn gọn>
NHẠC: <mã nhạc trong thư viện ở trên>
VAI: <Tên ngắn 1> = <Tên nhân vật trong kho> (tùy chọn phụ kiện); <Tên ngắn 2> = <Tên nhân vật trong kho>
  ↳ Phụ kiện tùy biến hỗ trợ trong ngoặc: tai nghe, kính đen, kính tròn, khăn, thẻ, mic, băng đầu, áo choàng, mũ bếp, mũ phi công, vòng cổ, còi, ghim áo, khẩu trang

CẢNH: <tên bối cảnh KHỚP nội dung>
CÓ: <Tên ngắn 1> (<biểu cảm>); <Tên ngắn 2> (<biểu cảm>)
<Tên ngắn 1> (<biểu cảm>, <cử chỉ>): <Lời thoại ngắn dưới 25 từ>
KỂ: <Lời dẫn chuyển cảnh nếu cần>
VÀO: <Tên ngắn 3>

CẢNH: <đổi sang bối cảnh khác phù hợp diễn biến tiếp theo>
...

KẾT: <Dòng chốt 1> | <Dòng chốt 2>`;
  }

  if (engine === 'ke_chuyen') {
    const scenesByGroup = new Map<string, string[]>();
    STORY_SCENES_CATALOG.forEach((s) => {
      const arr = scenesByGroup.get(s.group) || [];
      arr.push(s.label);
      scenesByGroup.set(s.group, arr);
    });
    const sceneText = Array.from(scenesByGroup.entries())
      .map(([g, list]) => `  • ${g}: ${list.join(', ')}`)
      .join('\n');

    return `${header}
=== KHO BỐI CẢNH 2D CÓ SẴN (nên dùng 4–5 cảnh khác nhau không lặp) ===
${sceneText}

=== TỪ KHÓA ĐẶT TÊN NHÂN VẬT ĐỂ HỆ THỐNG TỰ MẶC ĐÚNG TRANG PHỤC ===
${STORY_CHARACTER_PRESETS.join(', ')}

=== KHỐI TRỰC QUAN HỖ TRỢ (nên chèn 1–3 khối để video cuốn hút) ===
${STORY_BLOCKS.map((b) => `- ${b.label}: dùng cú pháp\n${b.snippet.trim()}`).join('\n')}

=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (chỉ trả về đúng kịch bản) ===
TÊN: <Tiêu đề hấp dẫn>
NHẠC: <mã nhạc trong thư viện>

CẢNH: <tên cảnh khớp nội dung> | <Nhân vật 1>, <Nhân vật 2>
<Nhân vật 1> (cười/nghiêm/lo/giận/ấm áp/buồn/ngạc nhiên): <Lời thoại tự nhiên>
KỂ: <Lời dẫn ngắn gọn>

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

  // vetay
  return `${header}
=== ĐỊNH DẠNG ĐẦU RA BẮT BUỘC — HD VẼ TAY (WHITEBOARD) ===
- Mở đầu bằng:
  TIÊU ĐỀ: <Tiêu đề video>
  NGUỒN: <Nguồn hoặc thể loại>
- Sau đó là 5 đến 7 Ô vẽ, mỗi Ô cách nhau đúng 1 dòng trống.
- Mỗi Ô gồm 2 phần:
  Dòng 1: <Chữ to ngắn gọn dưới 18 ký tự> | <chữ nhỏ bổ sung>
  Dòng 2 trở đi: Lời đọc tiếng Việt tự nhiên, súc tích (1–2 câu).
- Đánh số "1.", "2.", "3." cho các ý chính.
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
