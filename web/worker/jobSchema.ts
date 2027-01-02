// Standardized Job Input Normalization & Validation for Cloudflare Worker API (all 6 engines).

export type VoiceStyle = 'expressive_viral' | 'storyteller_pro' | 'midnight_essay' | 'cinematic_drama' | 'news_anchor' | 'natural';
export type StudioLook = 'studio_paint' | 'warm_cinema' | 'noir_thriller' | 'clean_broadcast';
export type StudioTransition = 'auto' | 'paper_flip' | 'whip_pan' | 'cinema_fade' | 'shutter_wipe' | 'iris_focus';
export type SubStyle = 'cinema_pill' | 'highlighter' | 'clean_stroke';
export type WatermarkPosition =
  | 'top_left'
  | 'top_right'
  | 'bottom_left'
  | 'bottom_right'
  | 'top_center'
  | 'bottom_center';

export interface WatermarkJobConfig {
  enabled: boolean;
  channel_id?: string;
  name?: string;
  logo_url?: string;
  position: WatermarkPosition;
  opacity: number;
  scale: number;
}

const VALID_WATERMARK_POSITIONS = new Set<WatermarkPosition>([
  'top_left',
  'top_right',
  'bottom_left',
  'bottom_right',
  'top_center',
  'bottom_center',
]);

export function normalizeWatermarkPosition(val: unknown, fallback: WatermarkPosition = 'top_right'): WatermarkPosition {
  const s = String(val ?? '').trim().toLowerCase() as WatermarkPosition;
  return VALID_WATERMARK_POSITIONS.has(s) ? s : fallback;
}

export function normalizeWatermarkJob(
  raw: any,
  resolved?: { id: string; name: string; logoUrl?: string } | null
): WatermarkJobConfig | undefined {
  if (!raw || raw.enabled !== true) return undefined;
  const position = normalizeWatermarkPosition(raw.position, 'top_right');
  const opacity = clampNumber(raw.opacity ?? 0.85, 0.15, 1.0, 0.85);
  const scale = clampNumber(raw.scale ?? 0.22, 0.08, 0.35, 0.22);
  if (resolved) {
    return {
      enabled: true,
      channel_id: resolved.id,
      name: cleanLabelText(resolved.name, 60),
      ...(resolved.logoUrl ? { logo_url: resolved.logoUrl } : {}),
      position,
      opacity: Math.round(opacity * 100) / 100,
      scale: Math.round(scale * 100) / 100,
    };
  }
  const fallbackName = cleanLabelText(raw.name, 60);
  if (!fallbackName) return undefined;
  return {
    enabled: true,
    name: fallbackName,
    position,
    opacity: Math.round(opacity * 100) / 100,
    scale: Math.round(scale * 100) / 100,
  };
}

const VALID_VOICE_STYLES = new Set<VoiceStyle>([
  'expressive_viral',
  'storyteller_pro',
  'midnight_essay',
  'cinematic_drama',
  'news_anchor',
  'natural',
]);
const VALID_LOOKS = new Set<StudioLook>(['studio_paint', 'warm_cinema', 'noir_thriller', 'clean_broadcast']);
const VALID_TRANSITIONS = new Set<StudioTransition>(['auto', 'paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus']);
const VALID_SUB_STYLES = new Set<SubStyle>(['cinema_pill', 'highlighter', 'clean_stroke']);

const ZERO_WIDTH_RE = /[\u200B-\u200F\u202A-\u202E\uFEFF]/g;
const CTRL_RE = /[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/g;

export function cleanScriptText(val: unknown, maxLen = 120000): string {
  const s = String(val ?? '')
    .normalize('NFC')
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n')
    .replace(ZERO_WIDTH_RE, '')
    .replace(CTRL_RE, '');
  return maxLen > 0 && s.length > maxLen ? s.slice(0, maxLen) : s;
}

export function cleanLabelText(val: unknown, maxLen = 60, fallback = ''): string {
  const s = cleanScriptText(val, maxLen).trim();
  return s || fallback;
}

export function clampNumber(val: unknown, min: number, max: number, fallback: number): number {
  const n = Number(val);
  if (!Number.isFinite(n)) return fallback;
  return Math.max(min, Math.min(max, n));
}

export function sanitizeSlug(val: unknown, fallback: string, maxLen = 50): string {
  const s = String(val ?? '')
    .toLowerCase()
    .replace(/[^a-z0-9_]/g, '')
    .slice(0, maxLen);
  return s || fallback;
}

export function sanitizeVoiceId(val: unknown, fallback = '', maxLen = 96): string {
  const raw = cleanScriptText(val ?? fallback, maxLen).trim();
  const cleaned = raw.replace(/[^\p{L}\p{N}\s:\-_.]/gu, '').trim().slice(0, maxLen);
  return cleaned || fallback;
}

export function sanitizeElevenLabsId(val: unknown): string {
  return String(val ?? '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64);
}

export function resolveVoiceEngine(voice: string, explicitEngine?: unknown): 'elevenlabs' | 'vina' | 'edge' | 'vieneu' {
  if (voice.startsWith('elevenlabs:') || explicitEngine === 'elevenlabs') return 'elevenlabs';
  if (explicitEngine === 'edge' || voice.startsWith('edge:')) return 'edge';
  if (explicitEngine === 'vina' || voice.startsWith('vina:')) return 'vina';
  return 'vieneu';
}

export function normalizeVoiceStyle(val: unknown, fallback: VoiceStyle): VoiceStyle {
  const s = String(val ?? '').trim().toLowerCase() as VoiceStyle;
  return VALID_VOICE_STYLES.has(s) ? s : fallback;
}

export function normalizeStudioAppearance(d: Record<string, any>) {
  const look = String(d.look ?? 'studio_paint') as StudioLook;
  const transition = String(d.transition ?? 'auto') as StudioTransition;
  const sub_style = String(d.sub_style ?? 'cinema_pill') as SubStyle;
  return {
    look: VALID_LOOKS.has(look) ? look : 'studio_paint',
    transition: VALID_TRANSITIONS.has(transition) ? transition : 'auto',
    sub_style: VALID_SUB_STYLES.has(sub_style) ? sub_style : 'cinema_pill',
    studio_fx: d.studio_fx !== false,
    show_brand: d.show_brand !== false,
  };
}

export function buildWhiteboardJob(id: string, d: Record<string, any>, defaultStudioName: string, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const voice = sanitizeVoiceId(d.voice, 'vina:auto:nam', 96);
  const appearance = normalizeStudioAppearance(d);
  return {
    id,
    script,
    voice,
    phone: cleanLabelText(d.phone, 60),
    brand: cleanLabelText(d.brand, 40, defaultStudioName || 'AI VIDEO STUDIO PRO'),
    cta: d.cta !== false,
    nhac: sanitizeSlug(d.nhac ?? 'nhe_nhang', 'tat', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 50, 0, 100, 50),
    toc_do: clampNumber(d.toc_do ?? 1.0, 0.75, 1.45, 1.0),
    voice_style: normalizeVoiceStyle(d.voice_style, 'storyteller_pro'),
    elevenlabs_voice_id: sanitizeElevenLabsId(d.elevenlabs_voice_id),
    tu_nhien: d.tu_nhien !== false,
    mau: d.mau === 'it' ? 'it' : 'het',
    paper_style: ['paper', 'whiteboard', 'kraft', 'notebook', 'chalkboard', 'sketch_cream'].includes(d.paper_style) ? d.paper_style : 'paper',
    template_id: ['classic_whiteboard', 'creative/sketch-cards-explainer', 'creative/editorial-mindmap', 'creative/dark-chalk-explainer'].includes(d.template_id) ? d.template_id : 'classic_whiteboard',
    painter_mode: d.painter_mode === 'classic' ? 'classic' : 'vp3stage',
    ...appearance,
    ...(watermark ? { watermark } : {}),
  };
}

export function buildStoryJob(id: string, d: Record<string, any>, defaultStudioName: string, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const voice = sanitizeVoiceId(d.voice, '', 96);
  const appearance = normalizeStudioAppearance(d);
  return {
    id,
    script,
    nhac: sanitizeSlug(d.nhac, 'nhe_nhang', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 50, 0, 100, 50),
    voice_engine: resolveVoiceEngine(voice, d.voice_engine),
    voice,
    voice_style: normalizeVoiceStyle(d.voice_style, 'storyteller_pro'),
    elevenlabs_voice_id: sanitizeElevenLabsId(d.elevenlabs_voice_id),
    toc_do: clampNumber(d.toc_do ?? 1.08, 0.75, 1.45, 1.08),
    strict_voice_lock: d.strict_voice_lock !== false,
    ...appearance,
    kenh: !appearance.show_brand ? '' : cleanLabelText(d.kenh, 60, defaultStudioName || 'AI Video Studio'),
    ghichu: !appearance.show_brand ? '' : cleanLabelText(d.ghichu, 80),
    che: ['yt', 'doi', 'sankhau', 'phim', 'duhoc'].includes(d.che) ? d.che : 'yt',
    khung: ['doc', 'ngang', 'ca_hai'].includes(d.khung) ? d.khung : 'doc',
    bia: d.bia
      ? {
          k: clampNumber(d.bia.k, 0, 20, 0),
          d1: cleanLabelText(d.bia.d1, 60),
          d2: cleanLabelText(d.bia.d2, 60),
        }
      : undefined,
    ...(watermark ? { watermark } : {}),
  };
}

export function buildDramaJob(id: string, d: Record<string, any>, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const voice = sanitizeVoiceId(d.voice, '', 96);
  const appearance = normalizeStudioAppearance(d);
  return {
    id,
    script,
    khung: ['doc', 'ngang', 'ca'].includes(d.khung) ? d.khung : 'doc',
    nhac: sanitizeSlug(d.nhac, 'kich_tinh', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 50, 0, 100, 50),
    template_style: d.template_style === 'paper_cutout_25d' ? 'paper_cutout_25d' : 'drama_classic',
    voice_engine: resolveVoiceEngine(voice, d.voice_engine),
    voice,
    voice_style: normalizeVoiceStyle(d.voice_style, 'storyteller_pro'),
    elevenlabs_voice_id: sanitizeElevenLabsId(d.elevenlabs_voice_id),
    toc_do: clampNumber(d.toc_do ?? 1.0, 0.75, 1.45, 1.0),
    ...appearance,
    ...(watermark ? { watermark } : {}),
  };
}

export function buildNewsJob(id: string, d: Record<string, any>, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const show_brand = d.show_brand !== false;
  return {
    id,
    script,
    template_id: d.template_id === 'news/editorial-press-doc' ? 'news/editorial-press-doc' : 'news/broadcast-modern',
    color_theme: ['navy_crimson', 'obsidian_amber', 'emerald_slate', 'indigo_cyan', 'burgundy_gold', 'royal_violet', 'graphite_coral', 'sapphire_gold'].includes(d.color_theme) ? d.color_theme : 'navy_crimson',
    editorial_palette: ['crimson_press', 'noir_ink', 'slate_news', 'ivory_times'].includes(d.editorial_palette) ? d.editorial_palette : 'crimson_press',
    khung: d.khung === 'ngang' ? 'ngang' : 'doc',
    nhac: sanitizeSlug(d.nhac, 'tin_tuc', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 45, 0, 100, 45),
    voice: sanitizeVoiceId(d.voice, 'vina:Hải Đăng', 96),
    voice_style: normalizeVoiceStyle(d.voice_style, 'news_anchor'),
    elevenlabs_voice_id: sanitizeElevenLabsId(d.elevenlabs_voice_id),
    toc_do: clampNumber(d.toc_do ?? 1.0, 0.75, 1.45, 1.0),
    auto_media: d.auto_media !== false,
    show_brand,
    brand: !show_brand ? '' : cleanLabelText(d.brand, 40),
    ...(watermark ? { watermark } : {}),
  };
}

export function buildPhilosophyJob(id: string, d: Record<string, any>, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const show_brand = d.show_brand !== false;
  return {
    id,
    script,
    khung: d.khung === 'doc' ? 'doc' : 'ngang',
    nhac: sanitizeSlug(d.nhac, 'triet_ly_dem_khuya', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 34, 0, 100, 34),
    voice: sanitizeVoiceId(d.voice, 'vina:clone:triet_ly_dem_khuya.wav', 96),
    voice_style: normalizeVoiceStyle(d.voice_style, 'midnight_essay'),
    elevenlabs_voice_id: sanitizeElevenLabsId(d.elevenlabs_voice_id),
    toc_do: clampNumber(d.toc_do ?? 1.0, 0.75, 1.45, 1.0),
    strict_voice_lock: d.strict_voice_lock !== false,
    accent_theme: ['amber_cyan', 'violet_ice', 'crimson_gold', 'emerald_mint', 'monochrome_gold', 'cobalt_rose', 'sunset_copper', 'jade_ivory'].includes(d.accent_theme) ? d.accent_theme : 'amber_cyan',
    host_style: /^[a-z0-9_]{2,40}$/.test(String(d.host_style || '')) ? String(d.host_style) : 'nam_hoodie',
    host_accessory: /^[a-z0-9_]{2,40}$/.test(String(d.host_accessory || '')) ? String(d.host_accessory) : 'khong',
    show_brand,
    brand: !show_brand ? '' : cleanLabelText(d.brand, 42, 'GÓC SUY NGẪM'),
    ...(watermark ? { watermark } : {}),
  };
}

export function buildShotCraftJob(id: string, d: Record<string, any>, defaultStudioName: string, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const show_brand = d.show_brand !== false;
  return {
    id,
    script,
    title: cleanLabelText(d.title, 90, 'Video ShotCraft Studio Pro'),
    khung: d.khung === 'ngang' ? 'ngang' : 'doc',
    theme_id: sanitizeSlug(d.theme_id, 'midnight_saas', 40),
    bg_id: sanitizeSlug(d.bg_id, 'auto', 40),
    motion_id: sanitizeSlug(d.motion_id, 'auto', 40),
    transition: sanitizeSlug(d.transition, 'auto', 30),
    nhac: sanitizeSlug(d.nhac, 'cong_nghe', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 45, 0, 100, 45),
    voice: sanitizeVoiceId(d.voice, 'edge:vi-VN-NamMinhNeural', 96),
    voice_style: normalizeVoiceStyle(d.voice_style, 'expressive_viral'),
    toc_do: clampNumber(d.toc_do ?? 1.0, 0.75, 1.45, 1.0),
    strict_voice_lock: d.strict_voice_lock !== false,
    show_brand,
    brand: !show_brand ? '' : cleanLabelText(d.brand, 42, defaultStudioName || 'STUDIO PRO'),
    ...(watermark ? { watermark } : {}),
  };
}

export function buildPaperCutJob(id: string, d: Record<string, any>, defaultStudioName: string, watermark?: WatermarkJobConfig) {
  const script = cleanScriptText(d.script);
  const show_brand = d.show_brand !== false;
  return {
    id,
    script,
    title: cleanLabelText(d.title, 90, 'Video Cắt Giấy Studio'),
    khung: d.khung === 'ngang' ? 'ngang' : 'doc',
    counter_id: sanitizeSlug(d.counter_id, 'quay_xuong_in', 40),
    grade_id: sanitizeSlug(d.grade_id, 'giay_kraft', 40),
    transition: ['auto', 'paper_rip', 'paper_rip_diag', 'paper_slide', 'page_curl', 'paper_drop', 'zoom_rip', 'snap_cut'].includes(d.transition) ? d.transition : 'auto',
    nhac: sanitizeSlug(d.nhac, 'hai_huoc', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 42, 0, 100, 42),
    voice: sanitizeVoiceId(d.voice, 'vina:auto', 96),
    voice_style: normalizeVoiceStyle(d.voice_style, 'storyteller_pro'),
    toc_do: clampNumber(d.toc_do ?? 1.08, 0.75, 1.45, 1.08),
    strict_voice_lock: d.strict_voice_lock !== false,
    show_brand,
    brand: !show_brand ? '' : cleanLabelText(d.brand, 42, defaultStudioName || 'STUDIO PRO'),
    ...(watermark ? { watermark } : {}),
  };
}

export function buildAnimeJob(id: string, d: Record<string, any>, defaultStudioName: string, watermark?: WatermarkJobConfig) {
  const shots = Array.isArray(d.shots)
    ? d.shots.slice(0, 12).map((s: any) => ({
        scene: sanitizeSlug(s.scene, 'van_phong_ai', 60),
        buoi: String(s.buoi || '').replace(/[^a-zA-Z]/g, '').slice(0, 24),
        camera: String(s.camera || 'zoom_in').replace(/[^a-z_]/g, '').slice(0, 24) || 'zoom_in',
        character: String(s.character || 'nam').replace(/[^a-z_]/g, '').slice(0, 24) || 'nam',
        seconds: clampNumber(s.seconds, 2, 20, 4),
        title: cleanLabelText(s.title, 80),
        sub: cleanLabelText(s.sub, 200),
      }))
    : undefined;
  const totalSec = shots?.length
    ? shots.reduce((acc: number, s: any) => acc + s.seconds, 0)
    : clampNumber(d.seconds, 4, 60, 10);
  const voice = d.voice ? sanitizeVoiceId(d.voice, '', 96) : '';
  return {
    id,
    title: cleanLabelText(d.title || shots?.[0]?.scene || d.scene, 80, 'Anime 3D'),
    scene: sanitizeSlug(shots?.[0]?.scene || d.scene, 'van_phong_ai', 60),
    buoi: String(d.buoi || '').replace(/[^a-zA-Z]/g, '').slice(0, 24),
    camera: String(d.camera || 'zoom_in').replace(/[^a-z_]/g, '').slice(0, 24) || 'zoom_in',
    character: String(d.character || 'nam').replace(/[^a-z_]/g, '').slice(0, 24) || 'nam',
    seconds: totalSec,
    shots,
    captions: Array.isArray(d.captions) ? d.captions.slice(0, 12) : [],
    nhac: sanitizeSlug(d.nhac, 'cong_nghe', 50),
    nhac_vol: clampNumber(d.nhac_vol ?? 55, 0, 100, 55),
    brand: cleanLabelText(d.brand, 40, defaultStudioName || 'AI VIDEO STUDIO'),
    show_brand: d.show_brand !== false,
    ...(voice ? { voice } : {}),
    voice_style: normalizeVoiceStyle(d.voice_style, 'storyteller_pro'),
    toc_do: clampNumber(d.toc_do ?? 1.0, 0.75, 1.45, 1.0),
    elevenlabs_voice_id: sanitizeElevenLabsId(d.elevenlabs_voice_id),
    ...(watermark ? { watermark } : {}),
  };
}
