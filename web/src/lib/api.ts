export type UserPlan = 'trial' | 'standard' | 'pro' | 'unlimited';
export type VideoEngineKey = 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay' | 'anime';

export const USER_PLAN_OPTIONS: { value: UserPlan; label: string; color: string }[] = [
  { value: 'trial', label: 'Dùng thử', color: 'gold' },
  { value: 'standard', label: 'Tiêu chuẩn', color: 'blue' },
  { value: 'pro', label: 'Chuyên nghiệp', color: 'purple' },
  { value: 'unlimited', label: 'Không giới hạn', color: 'green' },
];

export const VIDEO_ENGINE_OPTIONS: { value: VideoEngineKey; label: string; short: string; color: string }[] = [
  { value: 'vetay', label: 'HD Vẽ Tay', short: 'Vẽ Tay', color: 'blue' },
  { value: 'ke_chuyen', label: 'Kể Chuyện 2D', short: 'Kể Chuyện', color: 'green' },
  { value: 'kich_tinh', label: 'Phim Kịch Tính', short: 'Kịch Tính', color: 'magenta' },
  { value: 'ban_tin', label: 'Bản Tin & Tài Liệu', short: 'Bản Tin', color: 'red' },
  { value: 'triet_ly', label: 'Triết Lý', short: 'Triết Lý', color: 'geekblue' },
  { value: 'shotcraft', label: 'ShotCraft Motion (150.000+ cảnh)', short: 'ShotCraft', color: 'cyan' },
  { value: 'cat_giay', label: 'Cắt Giấy Studio (1,29 triệu+ tổ hợp)', short: 'Cắt Giấy', color: 'volcano' },
  { value: 'anime', label: 'Anime 3D', short: 'Anime 3D', color: 'purple' },
];

export interface AuthUser {
  id: string;
  email: string;
  fullName: string;
  role: 'admin' | 'user';
  plan?: UserPlan;
  videoLimit?: number | null;
  videosUsed?: number;
  allowedEngines?: VideoEngineKey[] | null;
  expiresAt?: string | null;
  isExpired?: boolean;
}

export interface MeResponse {
  authed: boolean;
  configured: boolean;
  hasPassword: boolean;
  hasDb?: boolean;
  hasGitHub: boolean;
  allowRegister?: boolean;
  repo: string;
  studioName: string;
  user?: AuthUser | null;
  capabilities: { ai: boolean; link: boolean; elevenlabs?: boolean };
}

export interface VideoItem {
  id: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay';
  title: string;
  seconds: number;
  at: string;
  script?: string;
  ngang?: boolean;
  file_ngang?: string;
  khung?: string;
  che?: string;
  scene?: string;
  bai?: string;
  template_id?: string;
  ownerId?: string;
  ownerEmail?: string;
  shareToken?: string;
  shareProtected?: boolean;
  shareActive?: boolean;
  shareViews?: number;
}

export interface VideoShareItem {
  token: string;
  engine: VideoItem['engine'];
  videoId: string;
  ownerId: string;
  ownerEmail: string;
  title: string;
  url: string;
  hasPassword: boolean;
  isActive: boolean;
  expiresAt: string | null;
  viewCount: number;
  createdAt: string;
  updatedAt: string;
}

export interface PublicShareMeta {
  ok: boolean;
  token: string;
  engine: VideoItem['engine'];
  title: string;
  seconds: number;
  hasWide: boolean;
  requiresPassword: boolean;
  unlocked: boolean;
  views: number;
  createdAt: string;
  expiresAt: string | null;
}

export interface AdminUserRow {
  id: string;
  email: string;
  fullName: string;
  role: 'admin' | 'user';
  isActive: boolean;
  plan: UserPlan;
  videoLimit: number | null;
  videosUsed: number;
  allowedEngines: VideoEngineKey[] | null;
  expiresAt: string | null;
  isExpired: boolean;
  note: string;
  videoCount: number;
  shareCount: number;
  createdAt: string;
  updatedAt: string;
}

export interface JobStatusResponse {
  state: 'cho' | 'dang' | 'xong' | 'loi';
  info?: any;
  name?: string;
  error?: string;
  url?: string;
  runId?: number;
  since?: string;
}

export interface MusicTrack {
  key: string;
  file: string;
  ten: string;
  mo_ta: string;
  giay?: number;
  tu_soan?: boolean;
}

export interface RenderRun {
  runId: number;
  id: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay' | 'nghe_thu';
  title: string;
  status: 'queued' | 'in_progress' | 'completed' | string;
  conclusion: 'success' | 'failure' | 'cancelled' | string | null;
  createdAt: string;
  updatedAt: string;
  url: string;
}

export async function apiFetch<T = any>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    credentials: 'include',
    ...init,
    headers: {
      ...(init?.body ? { 'content-type': 'application/json' } : {}),
      ...(init?.headers || {}),
    },
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error((data as any)?.error || `Lỗi yêu cầu (${res.status})`);
  }
  return data as T;
}

export function videoUrl(engine: VideoItem['engine'], id: string, variant?: 'tai' | 'bia' | 'ngang' | 'ngang_tai'): string {
  const base =
    engine === 'vetay'
      ? `/v/${id}`
      : engine === 'ke_chuyen'
      ? `/kc/v/${id}`
      : engine === 'kich_tinh'
      ? `/kt/v/${id}`
      : engine === 'ban_tin'
      ? `/bt/v/${id}`
      : engine === 'triet_ly'
      ? `/tl/v/${id}`
      : engine === 'shotcraft'
      ? `/sc/v/${id}`
      : engine === 'cat_giay'
      ? `/cg/v/${id}`
      : `/anime/v/${id}`;
  return variant ? `${base}/${variant}` : base;
}

export function statusPath(engine: VideoItem['engine'], id: string): string {
  if (engine === 'vetay') return `/api/trangthai/${id}`;
  if (engine === 'ke_chuyen') return `/api/kc/trangthai/${id}`;
  if (engine === 'kich_tinh') return `/api/kt/trangthai/${id}`;
  if (engine === 'ban_tin') return `/api/bt/trangthai/${id}`;
  if (engine === 'triet_ly') return `/api/tl/trangthai/${id}`;
  if (engine === 'shotcraft') return `/api/sc/trangthai/${id}`;
  if (engine === 'cat_giay') return `/api/cg/trangthai/${id}`;
  return `/api/anime/trangthai/${id}`;
}

export function deletePath(engine: VideoItem['engine']): string {
  if (engine === 'vetay') return '/api/xoa';
  if (engine === 'ke_chuyen') return '/api/kc/xoa';
  if (engine === 'kich_tinh') return '/api/kt/xoa';
  if (engine === 'ban_tin') return '/api/bt/xoa';
  if (engine === 'triet_ly') return '/api/tl/xoa';
  if (engine === 'shotcraft') return '/api/sc/xoa';
  if (engine === 'cat_giay') return '/api/cg/xoa';
  return '/api/anime/xoa';
}

export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const s = String(reader.result || '');
      resolve(s.includes(',') ? s.split(',')[1] : s);
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

export function getBrandSettings() {
  try {
    const raw = localStorage.getItem('aivs_brand');
    if (raw) return JSON.parse(raw) as { brandName: string; channelName: string; hotline: string; disclaimer: string };
  } catch {}
  return {
    brandName: 'AI Video Studio',
    channelName: 'AI Video Studio · Sáng Tạo',
    hotline: '',
    disclaimer: 'Nội dung minh họa phục vụ mục đích truyền thông',
  };
}

export function saveBrandSettings(s: { brandName: string; channelName: string; hotline: string; disclaimer: string }) {
  localStorage.setItem('aivs_brand', JSON.stringify(s));
}

export interface AISettings {
  provider: 'auto' | 'gemini' | 'openai' | 'claude';
  apiKey: string;
  model: string;
  baseUrl: string;
}

export function getAISettings(): AISettings {
  try {
    const raw = localStorage.getItem('aivs_ai');
    if (raw) return { provider: 'auto', apiKey: '', model: '', baseUrl: '', ...JSON.parse(raw) };
  } catch {}
  return { provider: 'auto', apiKey: '', model: '', baseUrl: '' };
}

export function saveAISettings(s: AISettings) {
  localStorage.setItem('aivs_ai', JSON.stringify(s));
}

export interface VoiceStudioSettings {
  elevenlabsKey: string;
  elevenlabsVoiceId: string;
  defaultVoiceStyle: 'storyteller_pro' | 'midnight_essay' | 'cinematic_drama' | 'news_anchor' | 'natural';
}

export function getVoiceSettings(): VoiceStudioSettings {
  try {
    const raw = localStorage.getItem('aivs_voice_settings');
    if (raw) {
      return {
        elevenlabsKey: '',
        elevenlabsVoiceId: '',
        defaultVoiceStyle: 'storyteller_pro',
        ...JSON.parse(raw),
      };
    }
  } catch {}
  return {
    elevenlabsKey: '',
    elevenlabsVoiceId: '',
    defaultVoiceStyle: 'storyteller_pro',
  };
}

export function saveVoiceSettings(s: VoiceStudioSettings) {
  localStorage.setItem('aivs_voice_settings', JSON.stringify(s));
}

export function getUsedHistory(): { titles: string[]; scenes: string[] } {
  try {
    const raw = localStorage.getItem('aivs_history');
    if (raw) return { titles: [], scenes: [], ...JSON.parse(raw) };
  } catch {}
  return { titles: [], scenes: [] };
}

export function recordUsedHistory(title?: string, scenes?: string[]) {
  const cur = getUsedHistory();
  const titles = title ? [title, ...cur.titles.filter((t) => t !== title)].slice(0, 20) : cur.titles;
  const mergedScenes = [...(scenes || []), ...cur.scenes];
  const uniqueScenes = [...new Set(mergedScenes)].slice(0, 18);
  localStorage.setItem('aivs_history', JSON.stringify({ titles, scenes: uniqueScenes }));
}

export type WatermarkPosition =
  | 'top_left'
  | 'top_right'
  | 'bottom_left'
  | 'bottom_right'
  | 'top_center'
  | 'bottom_center';

export const WATERMARK_POSITION_OPTIONS: { value: WatermarkPosition; label: string }[] = [
  { value: 'top_right', label: 'Góc trên phải' },
  { value: 'top_left', label: 'Góc trên trái' },
  { value: 'top_center', label: 'Chính giữa phía trên' },
  { value: 'bottom_right', label: 'Góc dưới phải' },
  { value: 'bottom_left', label: 'Góc dưới trái' },
  { value: 'bottom_center', label: 'Chính giữa phía dưới' },
];

export interface ChannelProfile {
  id: string;
  name: string;
  hasLogo: boolean;
  logoUrl: string;
  defaultPosition: WatermarkPosition;
  defaultOpacity: number;
  defaultScale: number;
  createdAt: string;
  updatedAt: string;
}

export interface WatermarkSelection {
  enabled: boolean;
  channel_id: string;
  position: WatermarkPosition;
  opacity: number;
  scale: number;
}

export const DEFAULT_WATERMARK_SELECTION: WatermarkSelection = {
  enabled: false,
  channel_id: '',
  position: 'top_right',
  opacity: 0.85,
  scale: 0.22,
};

export function getWatermarkPrefs(): WatermarkSelection {
  try {
    const raw = localStorage.getItem('aivs_watermark');
    if (raw) {
      const parsed = JSON.parse(raw);
      return {
        ...DEFAULT_WATERMARK_SELECTION,
        ...parsed,
        enabled: parsed?.enabled === true,
        opacity: Math.max(0.15, Math.min(1.0, Number(parsed?.opacity ?? 0.85) || 0.85)),
        scale: Math.max(0.08, Math.min(0.35, Number(parsed?.scale ?? 0.22) || 0.22)),
      };
    }
  } catch {}
  return { ...DEFAULT_WATERMARK_SELECTION };
}

export function saveWatermarkPrefs(wm: WatermarkSelection) {
  try {
    localStorage.setItem('aivs_watermark', JSON.stringify(wm));
  } catch {}
}

export async function fetchChannels(): Promise<ChannelProfile[]> {
  const res = await apiFetch<{ ok: boolean; channels: ChannelProfile[] }>('/api/channels');
  return Array.isArray(res.channels) ? res.channels : [];
}

export async function createChannel(payload: {
  name: string;
  logoBase64?: string;
  logoMime?: string;
  defaultPosition: WatermarkPosition;
  defaultOpacity: number;
  defaultScale: number;
}): Promise<ChannelProfile> {
  const res = await apiFetch<{ ok: boolean; channel: ChannelProfile }>('/api/channels', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  return res.channel;
}

export async function updateChannel(
  id: string,
  payload: {
    name?: string;
    logoBase64?: string;
    logoMime?: string;
    removeLogo?: boolean;
    defaultPosition?: WatermarkPosition;
    defaultOpacity?: number;
    defaultScale?: number;
  }
): Promise<ChannelProfile> {
  const res = await apiFetch<{ ok: boolean; channel: ChannelProfile }>(`/api/channels/${id}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  });
  return res.channel;
}

export async function deleteChannel(id: string): Promise<void> {
  await apiFetch(`/api/channels/${id}`, { method: 'DELETE' });
}

/**
 * Resize uploaded logo preserving PNG/WebP alpha transparency so transparent
 * watermarks never turn black/white. Max longest side 1400px, max ~1.5 MB.
 */
export function compressLogoFile(
  file: File,
  maxSide = 1400
): Promise<{ dataUrl: string; base64: string; mime: 'image/png' | 'image/jpeg' | 'image/webp'; width: number; height: number }> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error('Không đọc được tệp logo.'));
    reader.onload = () => {
      const src = String(reader.result || '');
      const img = new Image();
      img.onerror = () => reject(new Error('Tệp ảnh không hợp lệ hoặc bị lỗi.'));
      img.onload = () => {
        const origW = img.naturalWidth || img.width;
        const origH = img.naturalHeight || img.height;
        if (!origW || !origH) {
          reject(new Error('Không đọc được kích thước logo.'));
          return;
        }
        const ratio = Math.min(1, maxSide / Math.max(origW, origH));
        const w = Math.max(1, Math.round(origW * ratio));
        const h = Math.max(1, Math.round(origH * ratio));
        const canvas = document.createElement('canvas');
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext('2d');
        if (!ctx) {
          reject(new Error('Trình duyệt không hỗ trợ xử lý ảnh canvas.'));
          return;
        }
        ctx.clearRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);

        const isJpeg = file.type === 'image/jpeg' || file.type === 'image/jpg' || /\.jpe?g$/i.test(file.name);
        const preferredMime: 'image/png' | 'image/jpeg' | 'image/webp' = isJpeg
          ? 'image/jpeg'
          : file.type === 'image/webp' || /\.webp$/i.test(file.name)
          ? 'image/webp'
          : 'image/png';

        let outMime = preferredMime;
        let dataUrl = canvas.toDataURL(outMime, outMime === 'image/png' ? undefined : 0.92);
        let base64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl;

        // If PNG still exceeds ~1.5 MB base64 budget, try WebP (keeps alpha) then smaller scale
        if (base64.length > 2_000_000 && outMime === 'image/png') {
          outMime = 'image/webp';
          dataUrl = canvas.toDataURL('image/webp', 0.9);
          base64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl;
        }
        if (base64.length > 2_050_000) {
          const shrink = Math.min(0.75, Math.sqrt(1_600_000 / base64.length));
          const sw = Math.max(120, Math.round(w * shrink));
          const sh = Math.max(60, Math.round(h * shrink));
          const c2 = document.createElement('canvas');
          c2.width = sw;
          c2.height = sh;
          const ctx2 = c2.getContext('2d');
          if (ctx2) {
            ctx2.clearRect(0, 0, sw, sh);
            ctx2.drawImage(img, 0, 0, sw, sh);
            dataUrl = c2.toDataURL(outMime, outMime === 'image/png' ? undefined : 0.85);
            base64 = dataUrl.includes(',') ? dataUrl.split(',')[1] : dataUrl;
            if (base64.length > 2_100_000) {
              reject(new Error('Ảnh logo quá lớn (vượt quá ~1.5 MB sau khi tối ưu). Vui lòng nén nhỏ hơn.'));
              return;
            }
            resolve({ dataUrl, base64, mime: outMime, width: sw, height: sh });
            return;
          }
        }
        resolve({ dataUrl, base64, mime: outMime, width: w, height: h });
      };
      img.src = src;
    };
    reader.readAsDataURL(file);
  });
}
