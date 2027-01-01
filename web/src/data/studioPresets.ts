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
    label: 'Mỹ thuật vẽ tay',
    desc: 'Vân giấy ấm, chuyển cảnh lật giấy, ánh sáng nhẹ',
    color: '#d97706',
    value: { look: 'studio_paint', transition: 'paper_flip', subStyle: 'highlighter', studioFx: true },
  },
  {
    id: 'warm_cine',
    label: 'Điện ảnh ấm',
    desc: 'Tone vàng ấm, chuyển cảnh mờ mượt, phụ đề khung mờ',
    color: '#b45309',
    value: { look: 'warm_cinema', transition: 'cinema_fade', subStyle: 'cinema_pill', studioFx: true },
  },
  {
    id: 'noir_doc',
    label: 'Kịch tính tối',
    desc: 'Tone xanh lạnh tương phản cao, chuyển cảnh cắt chéo',
    color: '#334155',
    value: { look: 'noir_thriller', transition: 'shutter_wipe', subStyle: 'cinema_pill', studioFx: true },
  },
  {
    id: 'clean_hd',
    label: 'Sáng nét HD',
    desc: 'Màu trung thực sắc nét, chuyển cảnh nhanh gọn',
    color: '#2563eb',
    value: { look: 'clean_broadcast', transition: 'whip_pan', subStyle: 'clean_stroke', studioFx: false },
  },
];

export const STUDIO_LOOK_OPTIONS: { value: StudioLook; label: string }[] = [
  { value: 'studio_paint', label: 'Mỹ thuật vẽ tay' },
  { value: 'warm_cinema', label: 'Điện ảnh ấm' },
  { value: 'noir_thriller', label: 'Kịch tính tối' },
  { value: 'clean_broadcast', label: 'Sáng nét HD' },
];

export const STUDIO_TRANSITION_OPTIONS: { value: StudioTransition; label: string }[] = [
  { value: 'auto', label: 'Tự động' },
  { value: 'paper_flip', label: 'Lật giấy' },
  { value: 'whip_pan', label: 'Lia nhanh' },
  { value: 'cinema_fade', label: 'Chuyển mờ ấm' },
  { value: 'shutter_wipe', label: 'Cắt chéo' },
  { value: 'iris_focus', label: 'Thu phóng' },
];

export const SUBTITLE_STYLE_OPTIONS: { value: SubStyle; label: string }[] = [
  { value: 'cinema_pill', label: 'Khung mờ' },
  { value: 'highlighter', label: 'Nổi chữ' },
  { value: 'clean_stroke', label: 'Viền nét' },
];
