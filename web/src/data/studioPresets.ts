export type StudioLook = 'studio_paint' | 'warm_cinema' | 'noir_thriller' | 'clean_broadcast';
export type StudioTransition = 'auto' | 'paper_flip' | 'whip_pan' | 'cinema_fade' | 'shutter_wipe' | 'iris_focus';
export type SubStyle = 'cinema_pill' | 'highlighter' | 'clean_stroke';

export interface StudioStyleState {
  look: StudioLook;
  transition: StudioTransition;
  subStyle: SubStyle;
  studioFx: boolean;
}

export const DEFAULT_STUDIO_STYLE: StudioStyleState = {
  look: 'studio_paint',
  transition: 'auto',
  subStyle: 'cinema_pill',
  studioFx: true,
};

export interface CommercialPreset {
  id: string;
  label: string;
  desc: string;
  color: string;
  value: StudioStyleState;
}

export const COMMERCIAL_STYLE_PRESETS: CommercialPreset[] = [
  {
    id: 'vp_art',
    label: 'VideoPaint Mỹ Thuật',
    desc: 'Vân giấy mỹ thuật ấm, chuyển cảnh lật giấy, ánh sáng & bụi nắng nhẹ',
    color: '#d97706',
    value: { look: 'studio_paint', transition: 'paper_flip', subStyle: 'highlighter', studioFx: true },
  },
  {
    id: 'warm_cine',
    label: 'Điện Ảnh Ấm (Cinema)',
    desc: 'Tone vàng ấm phim trường, xóa phông nhẹ, phụ đề kính mờ điện ảnh',
    color: '#b45309',
    value: { look: 'warm_cinema', transition: 'cinema_fade', subStyle: 'cinema_pill', studioFx: true },
  },
  {
    id: 'noir_doc',
    label: 'Điều Tra / Kịch Tính',
    desc: 'Tone xanh lạnh tương phản sâu, chuyển cảnh chớp màn trập & hiệu ứng sốc',
    color: '#334155',
    value: { look: 'noir_thriller', transition: 'shutter_wipe', subStyle: 'cinema_pill', studioFx: true },
  },
  {
    id: 'clean_hd',
    label: 'Truyền Hình Sạch HD',
    desc: 'Màu sắc trung thực sắc nét, chuyển cảnh mượt gọn cho doanh nghiệp',
    color: '#2563eb',
    value: { look: 'clean_broadcast', transition: 'whip_pan', subStyle: 'clean_stroke', studioFx: false },
  },
];

export const STUDIO_LOOK_OPTIONS: { value: StudioLook; label: string }[] = [
  { value: 'studio_paint', label: 'VideoPaint Mỹ Thuật (Vân giấy)' },
  { value: 'warm_cinema', label: 'Điện Ảnh Ấm (Warm Cinema)' },
  { value: 'noir_thriller', label: 'Điều Tra Kịch Tính (Noir)' },
  { value: 'clean_broadcast', label: 'Truyền Hình Sạch (Clean HD)' },
];

export const STUDIO_TRANSITION_OPTIONS: { value: StudioTransition; label: string }[] = [
  { value: 'auto', label: 'Tự động luân phiên (Khuyên dùng)' },
  { value: 'paper_flip', label: 'Lật giấy thủ công (Paper Flip)' },
  { value: 'whip_pan', label: 'Lia máy nhanh (Whip Pan)' },
  { value: 'cinema_fade', label: 'Hòa tan ánh sáng ấm (Film Burn)' },
  { value: 'shutter_wipe', label: 'Cắt chéo màn trập (Shutter Wipe)' },
  { value: 'iris_focus', label: 'Thu mở ống kính (Iris Focus)' },
];

export const SUBTITLE_STYLE_OPTIONS: { value: SubStyle; label: string }[] = [
  { value: 'cinema_pill', label: 'Kính mờ điện ảnh (Cinema Pill)' },
  { value: 'highlighter', label: 'Bút dạ quang VideoPaint' },
  { value: 'clean_stroke', label: 'Viền nét truyền hình' },
];
