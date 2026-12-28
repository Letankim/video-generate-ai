export interface MeResponse {
  authed: boolean;
  configured: boolean;
  hasPassword: boolean;
  hasGitHub: boolean;
  repo: string;
  studioName: string;
  capabilities: { ai: boolean; link: boolean };
}

export interface VideoItem {
  id: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime';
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
}

export interface JobStatusResponse {
  state: 'cho' | 'dang' | 'xong' | 'loi';
  info?: any;
  name?: string;
  error?: string;
  url?: string;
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
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime' | 'nghe_thu';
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
      : `/anime/v/${id}`;
  return variant ? `${base}/${variant}` : base;
}

export function statusPath(engine: VideoItem['engine'], id: string): string {
  if (engine === 'vetay') return `/api/trangthai/${id}`;
  if (engine === 'ke_chuyen') return `/api/kc/trangthai/${id}`;
  if (engine === 'kich_tinh') return `/api/kt/trangthai/${id}`;
  return `/api/anime/trangthai/${id}`;
}

export function deletePath(engine: VideoItem['engine']): string {
  if (engine === 'vetay') return '/api/xoa';
  if (engine === 'ke_chuyen') return '/api/kc/xoa';
  if (engine === 'kich_tinh') return '/api/kt/xoa';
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
