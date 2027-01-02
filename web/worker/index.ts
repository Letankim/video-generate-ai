// AI Video Studio Pro — Cloudflare Workers API Backend (100% self-contained)
// Serves React + Ant Design SPA via Workers Static Assets and dispatches renders to Letankim/video-generate-ai.

import { getPromptScenesForNiche, LIFE_NICHES, SCENE_CATALOG } from '../src/data/sceneCatalog';
import { ILLUSTRATED_SCENES } from '../src/data/illustratedScenes';
import {
  AuthUserPublic,
  clearSessionCookies,
  cookieVal,
  DEFAULT_ADMIN_EMAIL,
  DEFAULT_ADMIN_ID,
  generateRandomToken,
  generateUserId,
  getSigningSecret,
  hashPassword,
  isValidEmail,
  makeSessionCookie,
  makeShareUnlockCookie,
  normalizeEmail,
  SESSION_COOKIE,
  SESSION_TTL_MS,
  signSession,
  signShareUnlock,
  UserPlan,
  UserRole,
  VALID_VIDEO_ENGINES,
  VideoEngineKey,
  verifyPassword,
  verifySession,
  verifyShareUnlock,
} from './auth';
import type { UserRow } from './db';
import {
  buildAnimeJob,
  buildDramaJob,
  buildNewsJob,
  buildPaperCutJob,
  buildPhilosophyJob,
  buildShotCraftJob,
  buildStoryJob,
  buildWhiteboardJob,
  normalizeWatermarkJob,
  normalizeWatermarkPosition,
  WatermarkJobConfig,
} from './jobSchema';
import {
  authDb,
  catalogDb,
  channelsDb,
  ensureAdminSeeded,
  sharesDb,
  StudioSqlite,
  VideoShareRow,
} from './db';

export { StudioSqlite };

export interface Env {
  REPO: string;
  STUDIO_NAME?: string;
  GH_TOKEN?: string;
  APP_PASSWORD?: string;
  SESSION_SECRET?: string;
  CLAUDE_KEY?: string;
  GEMINI_KEY?: string;
  OPENAI_KEY?: string;
  SUPADATA_KEY?: string;
  ELEVENLABS_API_KEY?: string;
  STUDIO_DB: DurableObjectNamespace<StudioSqlite>;
  ASSETS: { fetch: (request: Request) => Promise<Response> };
  AIPROXY?: {
    idFromName: (name: string) => unknown;
    get: (id: unknown, options?: { locationHint?: string }) => { fetch: (input: string, init?: RequestInit) => Promise<Response> };
  };
}

const WF_WHITEBOARD = 'render.yml';
const WF_STORY = 'ke-chuyen.yml';
const WF_DRAMA = 'kich-tinh.yml';
const WF_ANIME = 'anime.yml';
const WF_NEWS = 'ban-tin.yml';
const WF_PHILOSOPHY = 'triet-ly.yml';
const WF_SHOTCRAFT = 'shotcraft.yml';
const WF_PAPERCUT = 'cat-giay.yml';
const WF_VOICE = 'nghe-thu.yml';
const KEEP_DAYS = 7;

const enc = new TextEncoder();

function jsonRes(data: unknown, status = 200, extra: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...extra },
  });
}

function jsonWithCookies(data: unknown, cookies: string[], status = 200): Response {
  const h = new Headers({ 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
  for (const c of cookies) h.append('set-cookie', c);
  return new Response(JSON.stringify(data), { status, headers: h });
}

const errRes = (msg: string, status = 400) => jsonRes({ error: msg }, status);

async function resolveWatermarkForDispatch(
  env: Env,
  currentUser: AuthUserPublic,
  rawWm: any,
  origin: string
): Promise<WatermarkJobConfig | undefined> {
  if (!rawWm || rawWm.enabled !== true) return undefined;
  const chId = String(rawWm.channel_id || '').trim();
  if (chId && /^ch_[a-z0-9]+$/.test(chId)) {
    const row = await channelsDb(env).getChannelById(chId);
    if (row && (row.owner_id === currentUser.id || currentUser.role === 'admin')) {
      const logoUrl = row.logo_data ? `${origin}/wmlogo/${row.id}/${row.logo_token}` : '';
      return normalizeWatermarkJob(rawWm, { id: row.id, name: row.name, logoUrl });
    }
  }
  return normalizeWatermarkJob(rawWm, null);
}

function enginePrefix(engine: string): string | null {
  if (engine === 'vetay') return 'job';
  if (engine === 'ke_chuyen') return 'kc';
  if (engine === 'kich_tinh') return 'kt';
  if (engine === 'ban_tin') return 'bt';
  if (engine === 'triet_ly') return 'tl';
  if (engine === 'shotcraft') return 'sc';
  if (engine === 'cat_giay') return 'cg';
  if (engine === 'anime') return 'an';
  return null;
}

function extractScriptTitle(script: string, fallback: string): string {
  const m = String(script || '').match(/^\s*(?:TIÊU\s*ĐỀ|TIEU\s*DE|TÊN|TEN)\s*:\s*(.+)$/im);
  const title = m ? m[1].trim() : '';
  return (title || fallback).slice(0, 120);
}

function formatShare(s: VideoShareRow, origin: string) {
  return {
    token: s.token,
    engine: s.engine,
    videoId: s.video_id,
    ownerId: s.owner_id,
    ownerEmail: s.owner_email,
    title: s.title,
    url: `${origin}/share/${s.token}`,
    hasPassword: !!s.password_hash,
    isActive: s.is_active === 1,
    expiresAt: s.expires_at,
    viewCount: s.view_count || 0,
    createdAt: s.created_at,
    updatedAt: s.updated_at,
  };
}

const ENGINE_LABELS: Record<VideoEngineKey, string> = {
  vetay: 'HD Vẽ Tay',
  ke_chuyen: 'Kể Chuyện 2D',
  kich_tinh: 'Phim Kịch Tính',
  ban_tin: 'Bản Tin & Tài Liệu',
  triet_ly: 'Triết Lý',
  shotcraft: 'ShotCraft Motion',
  cat_giay: 'Cắt Giấy Studio',
  anime: 'Anime 3D',
};

const VALID_USER_PLANS: readonly UserPlan[] = ['trial', 'standard', 'pro', 'unlimited'];

function parsePlan(raw: unknown, fallback: UserPlan = 'unlimited'): UserPlan {
  const s = String(raw || '').trim().toLowerCase() as UserPlan;
  return VALID_USER_PLANS.includes(s) ? s : fallback;
}

function parseAllowedEngines(raw: unknown): VideoEngineKey[] | null {
  let list: string[] = [];
  if (Array.isArray(raw)) {
    list = raw.map((x) => String(x || '').trim());
  } else if (typeof raw === 'string' && raw.trim()) {
    list = raw.split(',').map((x) => x.trim());
  } else {
    return null;
  }
  const clean = [...new Set(list)].filter((x): x is VideoEngineKey =>
    (VALID_VIDEO_ENGINES as readonly string[]).includes(x)
  );
  if (clean.length === 0 || clean.length === VALID_VIDEO_ENGINES.length) return null;
  return clean;
}

function serializeAllowedEngines(raw: unknown): string {
  const parsed = parseAllowedEngines(raw);
  return parsed ? parsed.join(',') : '';
}

function parseVideoLimit(raw: unknown): number | null {
  if (raw === null || raw === undefined || raw === '' || raw === false) return null;
  const n = Math.floor(Number(raw));
  if (!Number.isFinite(n) || n <= 0) return null;
  return Math.min(100000, n);
}

function formatPublicUser(dbUser: Omit<UserRow, 'password_hash'>): AuthUserPublic {
  const isAdmin = dbUser.role === 'admin';
  const expiresAt = isAdmin ? null : dbUser.expires_at || null;
  const isExpired = !!(expiresAt && Date.parse(expiresAt) < Date.now());
  return {
    id: dbUser.id,
    email: dbUser.email,
    fullName: dbUser.full_name,
    role: dbUser.role,
    plan: isAdmin ? 'unlimited' : parsePlan(dbUser.plan, 'unlimited'),
    videoLimit: isAdmin ? null : dbUser.video_limit ?? null,
    videosUsed: Number(dbUser.videos_used || 0),
    allowedEngines: isAdmin ? null : parseAllowedEngines(dbUser.allowed_engines),
    expiresAt,
    isExpired,
  };
}

async function assertCanCreateVideo(
  env: Env,
  currentUser: AuthUserPublic,
  engine: VideoEngineKey
): Promise<Response | null> {
  if (currentUser.role === 'admin') return null;
  const dbUser = await authDb(env).getUserById(currentUser.id);
  if (!dbUser || dbUser.is_active !== 1) {
    return errRes('Tài khoản của bạn đang bị khóa. Vui lòng liên hệ quản trị viên.', 403);
  }
  if (dbUser.expires_at && Date.parse(dbUser.expires_at) < Date.now()) {
    return errRes('Tài khoản dùng thử đã hết hạn sử dụng. Vui lòng liên hệ quản trị viên để gia hạn hoặc nâng cấp.', 403);
  }
  const allowed = parseAllowedEngines(dbUser.allowed_engines);
  if (allowed && !allowed.includes(engine)) {
    const allowedText = allowed.map((k) => ENGINE_LABELS[k] || k).join(', ');
    return errRes(
      `Tài khoản của bạn chưa được mở quyền tạo loại video "${ENGINE_LABELS[engine] || engine}". Hiện tài khoản được dùng: ${allowedText}.`,
      403
    );
  }
  const limit = dbUser.video_limit;
  const used = Number(dbUser.videos_used || 0);
  if (limit !== null && limit !== undefined && limit > 0 && used >= limit) {
    return errRes(
      `Bạn đã dùng hết hạn mức tạo video (${used}/${limit} video). Vui lòng liên hệ để mua thêm lượt hoặc nâng cấp gói.`,
      403
    );
  }
  return null;
}

async function getCurrentUser(req: Request, env: Env, verifyLive = false): Promise<AuthUserPublic | null> {
  const secret = getSigningSecret(env);
  const session = await verifySession(cookieVal(req, SESSION_COOKIE), secret);
  if (!session) return null;
  if (!verifyLive) {
    return {
      id: session.uid,
      email: session.email,
      fullName: session.name,
      role: session.role,
    };
  }
  const dbUser = await authDb(env).getUserById(session.uid);
  if (!dbUser || dbUser.is_active !== 1 || dbUser.token_version !== session.tv) {
    return null;
  }
  return formatPublicUser(dbUser);
}

async function assertCanAccessVideo(user: AuthUserPublic, env: Env, engine: string, id: string): Promise<boolean> {
  if (user.role === 'admin') return true;
  const rec = await catalogDb(env).getVideoOwner(engine, id);
  return !!rec && rec.owner_id === user.id;
}

async function decorateAndFilterVideos(
  env: Env,
  user: AuthUserPublic,
  res: { items: any[]; an: number },
  engine: string
) {
  const [ownerRows, shareRows] = await Promise.all([
    user.role === 'admin'
      ? catalogDb(env).listAllVideos()
      : catalogDb(env).listVideosByOwner(user.id),
    user.role === 'admin'
      ? sharesDb(env).listAllShares()
      : sharesDb(env).listSharesByOwner(user.id),
  ]);
  const ownerMap = new Map<string, { owner_id: string; owner_email: string }>();
  for (const r of ownerRows) {
    if (r.engine === engine) ownerMap.set(r.video_id, { owner_id: r.owner_id, owner_email: r.owner_email });
  }
  const shareMap = new Map<string, VideoShareRow>();
  for (const s of shareRows) {
    if (s.engine === engine) {
      const prev = shareMap.get(s.video_id);
      if (!prev || s.is_active > prev.is_active) shareMap.set(s.video_id, s);
    }
  }

  const out: any[] = [];
  for (const item of res.items) {
    const owner = ownerMap.get(item.id);
    if (user.role !== 'admin' && (!owner || owner.owner_id !== user.id)) continue;
    const share = shareMap.get(item.id);
    out.push({
      ...item,
      ownerId: owner?.owner_id || DEFAULT_ADMIN_ID,
      ownerEmail: owner?.owner_email || DEFAULT_ADMIN_EMAIL,
      shareToken: share?.token || undefined,
      shareProtected: share ? !!share.password_hash : undefined,
      shareActive: share ? share.is_active === 1 : undefined,
      shareViews: share?.view_count || 0,
    });
  }
  return { items: out, an: res.an };
}

function parseExpiry(daysInput: unknown): string | null {
  if (daysInput === null || daysInput === undefined || daysInput === '' || Number(daysInput) <= 0) return null;
  const days = Math.min(365, Math.max(1, Number(daysInput)));
  if (!Number.isFinite(days)) return null;
  return new Date(Date.now() + days * 864e5).toISOString();
}

function gh(env: Env, path: string, opt: RequestInit = {}): Promise<Response> {
  const token = (env.GH_TOKEN || '').trim();
  const baseHeaders: Record<string, string> = {
    authorization: `Bearer ${token}`,
    'user-agent': 'ai-video-studio-pro',
    'x-github-api-version': '2022-11-28',
    accept: 'application/vnd.github+json',
  };
  if (opt.body) baseHeaders['content-type'] = 'application/json';
  return fetch(`https://api.github.com/repos/${env.REPO}${path}`, {
    ...opt,
    headers: {
      ...baseHeaders,
      ...(opt.headers as Record<string, string> | undefined),
    },
  });
}

async function ghDispatchError(r: Response, _wf: string): Promise<Response> {
  await r.text().catch(() => '');
  let hint = 'Vui lòng thử lại sau ít phút hoặc liên hệ quản trị viên.';
  if (r.status === 401 || r.status === 403) {
    hint = 'Hệ thống kết xuất chưa được cấp quyền hoặc khóa kết nối đã hết hạn. Vui lòng liên hệ quản trị viên.';
  } else if (r.status === 404) {
    hint = 'Dịch vụ kết xuất tạm thời không khả dụng. Vui lòng thử lại sau ít phút.';
  } else if (r.status === 422) {
    hint = 'Nội dung kịch bản vượt quá giới hạn hoặc không hợp lệ. Vui lòng rút gọn và thử lại.';
  }
  return errRes(`Không thể khởi chạy tác vụ kết xuất (mã ${r.status}): ${hint}`, 502);
}

async function ghJson<T = any>(env: Env, path: string): Promise<T | null> {
  if (!env.GH_TOKEN) return null;
  const r = await gh(env, path);
  return r.ok ? ((await r.json()) as T) : null;
}

function b64utf8(s: string): string {
  const bytes = enc.encode(s);
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

async function rawFile(env: Env, path: string): Promise<Response> {
  if (env.GH_TOKEN) {
    return gh(env, `/contents/${path}`, { headers: { accept: 'application/vnd.github.raw' } });
  }
  return fetch(`https://raw.githubusercontent.com/${env.REPO}/main/${path}`, { cf: { cacheTtl: 120 } } as RequestInit);
}

// ---------- Durable Object proxy for Claude API (region-restricted networks) ----------
export class AiProxy {
  env: Env;
  constructor(_state: unknown, env: Env) {
    this.env = env;
  }
  async fetch(req: Request): Promise<Response> {
    const { body } = (await req.json()) as { body: string };
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      body,
      headers: {
        'content-type': 'application/json',
        'x-api-key': this.env.CLAUDE_KEY || '',
        'anthropic-version': '2023-06-01',
      },
    });
    return new Response(await r.text(), { status: r.status, headers: { 'content-type': 'application/json' } });
  }
}

function claudeFetch(env: Env, body: Record<string, unknown>): Promise<Response> {
  const payload = JSON.stringify(body);
  if (env.AIPROXY) {
    const stub = env.AIPROXY.get(env.AIPROXY.idFromName('ai-wnam'), { locationHint: 'wnam' });
    return stub.fetch('https://proxy/', { method: 'POST', body: JSON.stringify({ body: payload }) });
  }
  return fetch('https://api.anthropic.com/v1/messages', {
    method: 'POST',
    body: payload,
    headers: {
      'content-type': 'application/json',
      'x-api-key': env.CLAUDE_KEY || '',
      'anthropic-version': '2023-06-01',
    },
  });
}

async function claudeWrite(env: Env, system: string, user: string) {
  const r = await claudeFetch(env, {
    model: 'claude-sonnet-4-20250514',
    max_tokens: 8000,
    system,
    messages: [{ role: 'user', content: user }],
  });
  const d = (await r.json().catch(() => ({}))) as any;
  if (!r.ok) {
    throw new Error(d?.error?.message || `Claude lỗi ${r.status}`);
  }
  const text = (d.content || []).filter((b: any) => b.type === 'text').map((b: any) => b.text).join('');
  const m = text.match(/```[a-z]*\n?([\s\S]*?)```/);
  return { script: (m ? m[1] : text).trim(), sources: [] as string[] };
}

// ---------- Supadata URL transcript extractor ----------
const supadata = (env: Env, path: string) =>
  fetch('https://api.supadata.ai/v1/transcript' + path, { headers: { 'x-api-key': env.SUPADATA_KEY || '' } });

function cleanTranscript(c: unknown) {
  const text = (Array.isArray(c) ? c.map((x: any) => x.text).join(' ') : String(c || '')).replace(/\s+/g, ' ').trim();
  if (text.length < 20) throw new Error('Video này gần như không có lời nói.');
  return { text: text.slice(0, 60000) };
}

// ---------- Helpers ----------
let KHO_MEMO: { t: number; d: any } | null = null;
async function khoData(env: Env) {
  if (KHO_MEMO && Date.now() - KHO_MEMO.t < 300000) return KHO_MEMO.d;
  const [list, kw] = await Promise.all([
    ghJson<any[]>(env, '/contents/engine/assets/kho'),
    rawFile(env, 'engine/assets/kho/_tu_khoa.json'),
  ]);
  const names = (list || []).map((f) => f.name).filter((n: string) => n.endsWith('.png')).map((n: string) => n.slice(0, -4));
  const dirs = ((await ghJson<any[]>(env, '/contents/engine/assets/truong')) || []).filter((f) => f.type === 'dir').map((f) => f.name);
  const truong: Record<string, string[]> = {};
  await Promise.all(
    dirs.map(async (id: string) => {
      const files = (await ghJson<any[]>(env, `/contents/engine/assets/truong/${id}`)) || [];
      truong[id] = files.map((f) => f.name).filter((n: string) => /\.(jpe?g|png|webp)$/i.test(n));
    })
  );
  const d = { names, meta: kw.ok ? await kw.json().catch(() => ({})) : {}, truong };
  KHO_MEMO = { t: Date.now(), d };
  return d;
}

async function phatAm(env: Env) {
  const r = await gh(env, '/contents/engine/phat_am.json');
  if (!r.ok) return { map: {} as Record<string, string>, sha: null as string | null };
  const j = (await r.json()) as any;
  const txt = new TextDecoder().decode(Uint8Array.from(atob(j.content.replace(/\n/g, '')), (c) => c.charCodeAt(0)));
  return { map: JSON.parse(txt) as Record<string, string>, sha: j.sha as string };
}

const RELEASES_TTL_MS = 20_000;
let RELEASES_MEMO: { t: number; all: boolean; repo: string; rels: any[] } | null = null;
let NHAC_MEMO: { t: number; repo: string; list: any[] } | null = null;
let GIONG_MEMO: { t: number; repo: string; voices: string[]; clones: string[] } | null = null;

function invalidateReleasesCache() {
  RELEASES_MEMO = null;
}

async function fetchRepoReleases(env: Env, all: boolean): Promise<any[]> {
  if (
    RELEASES_MEMO &&
    RELEASES_MEMO.repo === env.REPO &&
    Date.now() - RELEASES_MEMO.t < RELEASES_TTL_MS &&
    (RELEASES_MEMO.all || !all)
  ) {
    return RELEASES_MEMO.rels;
  }
  const collected: any[] = [];
  const maxPages = all ? 5 : 1;
  for (let page = 1; page <= maxPages; page++) {
    const rels = (await ghJson<any[]>(env, `/releases?per_page=100&page=${page}`)) || [];
    collected.push(...rels);
    if (rels.length < 100) break;
  }
  RELEASES_MEMO = { t: Date.now(), all, repo: env.REPO, rels: collected };
  return collected;
}

async function listReleases(env: Env, url: URL, prefix: string, extra: (i: any) => Record<string, unknown>) {
  const all = url.searchParams.get('het') === '1';
  const cutoff = Date.now() - KEEP_DAYS * 864e5;
  const items: any[] = [];
  let hidden = 0;
  const rels = await fetchRepoReleases(env, all);
  for (const r of rels) {
    if (!r.tag_name?.startsWith(prefix)) continue;
    let info: any = {};
    try {
      info = JSON.parse(r.body || '{}');
    } catch {
      continue;
    }
    if (!info.ok) continue;
    const at = r.published_at || r.created_at;
    if (!all && Date.parse(at) < cutoff) {
      hidden++;
      continue;
    }
    items.push({
      id: r.tag_name.slice(prefix.length),
      title: info.title || 'Untitled',
      seconds: info.seconds || 0,
      at,
      script: info.script || '',
      ...extra(info),
    });
  }
  items.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
  return { items, an: hidden };
}

const UNIFIED_PREFIXES: {
  prefix: string;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay' | 'anime';
  extra: (i: any) => Record<string, unknown>;
}[] = [
  { prefix: 'job-', engine: 'vetay', extra: () => ({ engine: 'vetay' }) },
  {
    prefix: 'kc-',
    engine: 'ke_chuyen',
    extra: (i) => ({
      engine: 'ke_chuyen',
      ngang: !!i.file_ngang,
      khung: i.khung || (i.file_ngang ? 'ca_hai' : 'doc'),
      che: i.che || 'yt',
    }),
  },
  {
    prefix: 'kt-',
    engine: 'kich_tinh',
    extra: (i) => ({
      engine: 'kich_tinh',
      file_ngang: i.file_ngang,
      co_doc: i.co_doc,
      bai: i.bai || '',
    }),
  },
  { prefix: 'bt-', engine: 'ban_tin', extra: (i) => ({ engine: 'ban_tin', template_id: i.template_id }) },
  { prefix: 'tl-', engine: 'triet_ly', extra: (i) => ({ engine: 'triet_ly', khung: i.khung }) },
  { prefix: 'sc-', engine: 'shotcraft', extra: (i) => ({ engine: 'shotcraft', khung: i.khung }) },
  { prefix: 'cg-', engine: 'cat_giay', extra: (i) => ({ engine: 'cat_giay', khung: i.khung }) },
  { prefix: 'an-', engine: 'anime', extra: (i) => ({ engine: 'anime', scene: i.scene }) },
];

async function listAllVideosUnified(env: Env, user: AuthUserPublic, url: URL) {
  const all = url.searchParams.get('het') === '1';
  const cutoff = Date.now() - KEEP_DAYS * 864e5;
  const [rels, ownerRows, shareRows] = await Promise.all([
    fetchRepoReleases(env, all),
    user.role === 'admin' ? catalogDb(env).listAllVideos() : catalogDb(env).listVideosByOwner(user.id),
    user.role === 'admin' ? sharesDb(env).listAllShares() : sharesDb(env).listSharesByOwner(user.id),
  ]);

  const ownerMap = new Map<string, { owner_id: string; owner_email: string }>();
  for (const r of ownerRows) {
    ownerMap.set(`${r.engine}:${r.video_id}`, { owner_id: r.owner_id, owner_email: r.owner_email });
  }
  const shareMap = new Map<string, VideoShareRow>();
  for (const s of shareRows) {
    const k = `${s.engine}:${s.video_id}`;
    const prev = shareMap.get(k);
    if (!prev || s.is_active > prev.is_active) shareMap.set(k, s);
  }

  const out: any[] = [];
  let hidden = 0;
  for (const r of rels) {
    const tag = String(r.tag_name || '');
    const spec = UNIFIED_PREFIXES.find((x) => tag.startsWith(x.prefix));
    if (!spec) continue;
    let info: any = {};
    try {
      info = JSON.parse(r.body || '{}');
    } catch {
      continue;
    }
    if (!info.ok) continue;
    const at = r.published_at || r.created_at;
    if (!all && Date.parse(at) < cutoff) {
      hidden++;
      continue;
    }
    const id = tag.slice(spec.prefix.length);
    const key = `${spec.engine}:${id}`;
    const owner = ownerMap.get(key);
    if (user.role !== 'admin' && (!owner || owner.owner_id !== user.id)) continue;
    const share = shareMap.get(key);
    out.push({
      id,
      title: info.title || 'Untitled',
      seconds: info.seconds || 0,
      at,
      script: info.script || '',
      ...spec.extra(info),
      ownerId: owner?.owner_id || DEFAULT_ADMIN_ID,
      ownerEmail: owner?.owner_email || DEFAULT_ADMIN_EMAIL,
      shareToken: share?.token || undefined,
      shareProtected: share ? !!share.password_hash : undefined,
      shareActive: share ? share.is_active === 1 : undefined,
      shareViews: share?.view_count || 0,
    });
  }
  out.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
  return { items: out, an: hidden };
}

async function jobStatus(env: Env, id: string, prefix: string, wf: string) {
  const [rel, runs] = await Promise.all([
    ghJson<any>(env, `/releases/tags/${prefix}-${id}`),
    ghJson<any>(env, `/actions/workflows/${wf}/runs?per_page=20`),
  ]);
  const run = (runs?.workflow_runs || []).find((r: any) => (r.display_title || '') === `${prefix} ${id}`);
  if (rel) {
    let info: any = {};
    try {
      info = JSON.parse(rel.body || '{}');
    } catch {
      info = {};
    }
    const mp4 = (rel.assets || []).find((a: any) => a.name.endsWith('.mp4'));
    if (info.ok && mp4) return { state: 'xong', info, name: mp4.name, runId: run?.id };
    return {
      state: 'loi',
      error: info.error || 'Quá trình kết xuất gặp sự cố. Bạn có thể bấm "Thử dựng lại" để chạy lại ngay.',
      runId: run?.id,
    };
  }
  if (!run) return { state: 'cho' };
  if (run.status === 'completed' && run.conclusion !== 'success') {
    return {
      state: 'loi',
      error: 'Quá trình kết xuất gặp sự cố. Bạn có thể bấm "Thử dựng lại" để chạy lại ngay.',
      runId: run.id,
    };
  }
  return {
    state: run.status === 'queued' ? 'cho' : 'dang',
    runId: run.id,
    since: run.run_started_at || run.created_at,
  };
}

async function videoProxy(req: Request, env: Env, id: string, dl: string, prefix: string): Promise<Response> {
  const rel = await ghJson<any>(env, `/releases/tags/${prefix}-${id}`);
  const isWide = dl.startsWith('ngang');
  const is169 = (a: any) => a.name.endsWith('_ngang_16x9.mp4');
  const asset =
    rel &&
    (rel.assets || []).find((a: any) =>
      dl === 'bia_ngang'
        ? a.name === 'bia_ngang.jpg'
        : dl === 'bia'
        ? a.name.endsWith('.jpg')
        : a.name.endsWith('.mp4') && is169(a) === isWide
    );
  if (!asset) return new Response('Chưa có video', { status: 404 });
  const r = await gh(env, `/releases/assets/${asset.id}`, {
    headers: { accept: 'application/octet-stream' },
    redirect: 'manual',
  });
  const loc = r.headers.get('location');
  const range = req.headers.get('range');
  const src = loc ? await fetch(loc, { headers: range ? { range } : {} }) : r;
  const h = new Headers({
    'content-type': dl.startsWith('bia') ? 'image/jpeg' : 'video/mp4',
    'accept-ranges': 'bytes',
    'cache-control': 'private, max-age=86400',
  });
  for (const k of ['content-length', 'content-range', 'etag', 'last-modified']) {
    const v = src.headers.get(k);
    if (v) h.set(k, v);
  }
  if (dl === '1' || dl === 'ngang_tai') {
    h.set('content-disposition', `attachment; filename="${asset.name.replace(/[^A-Za-z0-9_.-]/g, '_')}"`);
  }
  return new Response(src.body, { status: src.status === 206 ? 206 : 200, headers: h });
}

async function deleteRelease(env: Env, prefix: string, idRaw: string) {
  const id = String(idRaw || '').replace(/[^a-z0-9]/g, '');
  if (!id) return;
  invalidateReleasesCache();
  const rel = await ghJson<any>(env, `/releases/tags/${prefix}-${id}`);
  if (rel) {
    await gh(env, `/releases/${rel.id}`, { method: 'DELETE' });
    await gh(env, `/git/refs/tags/${prefix}-${id}`, { method: 'DELETE' });
  }
}

export default {
  async fetch(req: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const url = new URL(req.url);
    const p = url.pathname;
    const isHttps = url.protocol === 'https:';
    const signingSecret = getSigningSecret(env);

    // App icons & manifest
    if (p === '/apple-touch-icon.png' || p === '/icon-180.png' || p === '/icon-512.png') {
      const r = await rawFile(env, `engine/assets/app_icon_${p === '/icon-512.png' ? 512 : 180}.png`);
      return r.ok
        ? new Response(r.body, { headers: { 'content-type': 'image/png', 'cache-control': 'public, max-age=86400' } })
        : new Response('Not found', { status: 404 });
    }
    if (p === '/manifest.webmanifest') {
      return jsonRes({
        name: env.STUDIO_NAME || 'AI Video Studio Pro',
        short_name: 'VideoStudio',
        start_url: '/',
        display: 'standalone',
        background_color: '#0b1220',
        theme_color: '#2563eb',
        icons: [
          { src: '/icon-180.png', sizes: '180x180', type: 'image/png' },
          { src: '/icon-512.png', sizes: '512x512', type: 'image/png' },
        ],
      });
    }

    // ---------- PUBLIC VIDEO SHARE API (NO STUDIO LOGIN REQUIRED) ----------
    const shareApiMatch = p.match(/^\/api\/share\/([A-Za-z0-9_-]{6,64})(?:\/(unlock|stream|cover|download|stream-wide|download-wide))?$/);
    if (shareApiMatch) {
      const shareToken = shareApiMatch[1];
      const action = shareApiMatch[2] || '';
      const share = await sharesDb(env).getShareByToken(shareToken);
      if (!share) return errRes('Liên kết chia sẻ không tồn tại hoặc đã bị thu hồi.', 404);
      if (share.is_active !== 1) return errRes('Liên kết chia sẻ này đang tạm khóa.', 410);
      if (share.expires_at && Date.parse(share.expires_at) < Date.now()) {
        return errRes('Liên kết chia sẻ đã hết hạn.', 410);
      }

      const requiresPassword = !!share.password_hash;
      const unlockCookieName = `aivs_share_${shareToken}`;
      const unlocked =
        !requiresPassword ||
        (await verifyShareUnlock(cookieVal(req, unlockCookieName), shareToken, share.updated_at, signingSecret));

      if (!action && req.method === 'GET') {
        const prefix = enginePrefix(share.engine);
        const rel = prefix ? await ghJson<any>(env, `/releases/tags/${prefix}-${share.video_id}`) : null;
        let info: any = {};
        try {
          info = JSON.parse(rel?.body || '{}');
        } catch {
          info = {};
        }
        if (unlocked) {
          ctx.waitUntil(sharesDb(env).incrementShareView(shareToken));
        }
        return jsonRes({
          ok: true,
          token: share.token,
          engine: share.engine,
          title: info.title || share.title || 'Video được chia sẻ',
          seconds: info.seconds || 0,
          hasWide: !!info.file_ngang,
          requiresPassword,
          unlocked,
          views: (share.view_count || 0) + (unlocked ? 1 : 0),
          createdAt: share.created_at,
          expiresAt: share.expires_at,
        });
      }

      if (action === 'unlock' && req.method === 'POST') {
        if (!requiresPassword) return jsonRes({ ok: true });
        const body = (await req.json().catch(() => ({}))) as { password?: string };
        const valid = await verifyPassword(String(body.password || ''), share.password_hash);
        if (!valid) return errRes('Mật khẩu không đúng. Vui lòng thử lại.', 401);
        const unlockVal = await signShareUnlock(shareToken, share.updated_at, signingSecret);
        ctx.waitUntil(sharesDb(env).incrementShareView(shareToken));
        return jsonWithCookies({ ok: true }, [makeShareUnlockCookie(shareToken, unlockVal, isHttps)]);
      }

      if (['stream', 'cover', 'download', 'stream-wide', 'download-wide'].includes(action) && req.method === 'GET') {
        if (!unlocked) return errRes('Vui lòng nhập mật khẩu để xem video này.', 401);
        const prefix = enginePrefix(share.engine);
        if (!prefix) return errRes('Loại video không hợp lệ.', 400);
        const dlMode =
          action === 'cover'
            ? 'bia'
            : action === 'download'
            ? '1'
            : action === 'stream-wide'
            ? 'ngang'
            : action === 'download-wide'
            ? 'ngang_tai'
            : '';
        return videoProxy(req, env, share.video_id, dlMode, prefix);
      }

      return errRes('Không tìm thấy thao tác chia sẻ.', 404);
    }

    // ---------- AUTH ENDPOINTS (PUBLIC) ----------
    if (p === '/api/me' && req.method === 'GET') {
      await ensureAdminSeeded(env);
      const [user, allowRegVal] = await Promise.all([
        getCurrentUser(req, env, true),
        authDb(env).getSetting('allow_register'),
      ]);
      return jsonRes({
        authed: !!user,
        configured: !!env.GH_TOKEN && !!env.STUDIO_DB,
        hasPassword: true,
        hasDb: !!env.STUDIO_DB,
        hasGitHub: !!env.GH_TOKEN,
        allowRegister: allowRegVal !== '0',
        repo: env.REPO,
        studioName: env.STUDIO_NAME || 'AI Video Studio Pro',
        user,
        capabilities: {
          ai: !!(env.CLAUDE_KEY || env.GEMINI_KEY || env.OPENAI_KEY),
          claude: !!env.CLAUDE_KEY,
          gemini: !!env.GEMINI_KEY,
          openai: !!env.OPENAI_KEY,
          link: !!env.SUPADATA_KEY,
          elevenlabs: !!env.ELEVENLABS_API_KEY,
        },
      });
    }
    if (p === '/api/login' && req.method === 'POST') {
      await ensureAdminSeeded(env);
      const body = (await req.json().catch(() => ({}))) as { email?: string; password?: string; pw?: string };
      const email = normalizeEmail(body.email);
      const password = String(body.password ?? body.pw ?? '');
      if (!email || !password) return errRes('Vui lòng nhập đầy đủ Email và mật khẩu.', 400);
      const dbUser = await authDb(env).getUserByEmail(email);
      if (!dbUser) return errRes('Email hoặc mật khẩu không đúng.', 401);
      if (dbUser.is_active !== 1) return errRes('Tài khoản này đã bị tạm khóa. Vui lòng liên hệ quản trị viên.', 403);
      const ok = await verifyPassword(password, dbUser.password_hash);
      if (!ok) return errRes('Email hoặc mật khẩu không đúng.', 401);
      const user = formatPublicUser(dbUser);
      const sessionToken = await signSession(
        {
          uid: user.id,
          email: user.email,
          name: user.fullName,
          role: user.role,
          tv: dbUser.token_version,
          exp: Date.now() + SESSION_TTL_MS,
        },
        signingSecret
      );
      return jsonWithCookies({ ok: true, user }, [makeSessionCookie(sessionToken, isHttps)]);
    }
    if (p === '/api/register' && req.method === 'POST') {
      await ensureAdminSeeded(env);
      const allowRegVal = await authDb(env).getSetting('allow_register');
      if (allowRegVal === '0') {
        return errRes('Quản trị viên đã tạm tắt chức năng tự đăng ký tài khoản mới.', 403);
      }
      const body = (await req.json().catch(() => ({}))) as { email?: string; password?: string; fullName?: string };
      const email = normalizeEmail(body.email);
      const password = String(body.password || '');
      const fullName = String(body.fullName || '').trim().slice(0, 80);
      if (!isValidEmail(email)) return errRes('Địa chỉ Email không hợp lệ.', 400);
      if (password.length < 6) return errRes('Mật khẩu phải có ít nhất 6 ký tự.', 400);
      if (!fullName) return errRes('Vui lòng nhập họ và tên.', 400);
      const password_hash = await hashPassword(password);
      const created = await authDb(env).createUser({
        id: generateUserId(),
        email,
        password_hash,
        full_name: fullName,
        role: 'user',
        plan: 'trial',
        video_limit: 3,
        allowed_engines: '',
        expires_at: parseExpiry(7),
        note: 'Tự đăng ký (Dùng thử mặc định)',
      });
      if (!created.ok || !created.user) return errRes(created.error || 'Email này đã được đăng ký.', 409);
      const user = formatPublicUser(created.user);
      const sessionToken = await signSession(
        {
          uid: user.id,
          email: user.email,
          name: user.fullName,
          role: user.role,
          tv: created.user.token_version,
          exp: Date.now() + SESSION_TTL_MS,
        },
        signingSecret
      );
      return jsonWithCookies({ ok: true, user }, [makeSessionCookie(sessionToken, isHttps)], 201);
    }
    if (p === '/api/logout' && req.method === 'POST') {
      return jsonWithCookies({ ok: true }, clearSessionCookies());
    }

    // Public signed channel watermark logo endpoint (fetched by browser previews & GitHub Actions renderers)
    const wmLogoMatch = p.match(/^\/wmlogo\/(ch_[A-Za-z0-9_-]{4,48})\/([A-Za-z0-9_-]{8,64})$/);
    if (wmLogoMatch && req.method === 'GET') {
      const ch = await channelsDb(env).getChannelById(wmLogoMatch[1]);
      if (!ch || !ch.logo_data || ch.logo_token !== wmLogoMatch[2]) {
        return new Response('Not found', { status: 404 });
      }
      try {
        const cleanB64 = String(ch.logo_data)
          .replace(/^data:image\/[a-z0-9.+-]+;base64,/i, '')
          .replace(/\s+/g, '');
        const binStr = atob(cleanB64);
        const bytes = new Uint8Array(binStr.length);
        for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
        return new Response(bytes, {
          headers: {
            'content-type': ch.logo_mime || 'image/png',
            'cache-control': 'public, max-age=86400, immutable',
            'x-content-type-options': 'nosniff',
          },
        });
      } catch {
        return new Response('Not found', { status: 404 });
      }
    }

    // Public shared scene & character engine assets for live Studio previews (zero secret data)
    if (
      p === '/shared/scene_data.js' ||
      p === '/shared/scene_engine.js' ||
      p === '/shared/scene_catalog.json' ||
      p === '/shared/character_data.js'
    ) {
      const target = p.slice(1);
      const r = await rawFile(env, target);
      const ct = p.endsWith('.json')
        ? 'application/json; charset=utf-8'
        : 'text/javascript; charset=utf-8';
      return r.ok
        ? new Response(r.body, { headers: { 'content-type': ct, 'cache-control': 'public, max-age=120' } })
        : new Response('Not found', { status: 404 });
    }

    // Public preview assets for Anime 3D / Story / Drama live canvas previews (no secret data)
    const isProtected =
      p.startsWith('/api/') ||
      p.startsWith('/v/') ||
      p.startsWith('/kc/') ||
      p.startsWith('/kt/') ||
      p.startsWith('/bt/') ||
      p.startsWith('/tl/') ||
      p.startsWith('/sc/') ||
      p.startsWith('/cg/') ||
      p.startsWith('/anime/') ||
      p.startsWith('/img/') ||
      p.startsWith('/a/');

    if (!isProtected) {
      return env.ASSETS.fetch(req);
    }

    const isWriteOrAdmin =
      req.method !== 'GET' ||
      p.startsWith('/api/admin/') ||
      p.startsWith('/api/shares') ||
      p === '/api/gh-check';
    const currentUser = await getCurrentUser(req, env, isWriteOrAdmin);
    if (!currentUser) {
      return errRes('Vui lòng đăng nhập để sử dụng Studio.', 401);
    }

    try {
      // ---------- ACCOUNT PASSWORD CHANGE ----------
      if (p === '/api/account/password' && req.method === 'POST') {
        const body = (await req.json().catch(() => ({}))) as { currentPassword?: string; newPassword?: string };
        const currentPassword = String(body.currentPassword || '');
        const newPassword = String(body.newPassword || '');
        if (newPassword.length < 6) return errRes('Mật khẩu mới phải có ít nhất 6 ký tự.', 400);
        const dbUser = await authDb(env).getUserById(currentUser.id);
        if (!dbUser) return errRes('Không tìm thấy tài khoản.', 404);
        const valid = await verifyPassword(currentPassword, dbUser.password_hash);
        if (!valid) return errRes('Mật khẩu hiện tại không đúng.', 401);
        const password_hash = await hashPassword(newPassword);
        const updated = await authDb(env).updateUser(currentUser.id, { password_hash, bump_token: true });
        if (!updated) return errRes('Không thể cập nhật mật khẩu.', 500);
        const sessionToken = await signSession(
          {
            uid: updated.id,
            email: updated.email,
            name: updated.full_name,
            role: updated.role,
            tv: updated.token_version,
            exp: Date.now() + SESSION_TTL_MS,
          },
          signingSecret
        );
        return jsonWithCookies({ ok: true }, [makeSessionCookie(sessionToken, isHttps)]);
      }

      // ---------- ADMIN USER MANAGEMENT ----------
      if (p.startsWith('/api/admin/')) {
        if (currentUser.role !== 'admin') {
          return errRes('Chỉ quản trị viên mới có quyền truy cập khu vực này.', 403);
        }
        if (p === '/api/admin/users' && req.method === 'GET') {
          const [users, videoCounts, shareCounts, allowRegVal] = await Promise.all([
            authDb(env).listUsers(),
            catalogDb(env).countVideosByOwners(),
            sharesDb(env).countSharesByOwners(),
            authDb(env).getSetting('allow_register'),
          ]);
          const vMap = new Map(videoCounts.map((x) => [x.owner_id, x.count]));
          const sMap = new Map(shareCounts.map((x) => [x.owner_id, x.count]));
          const totalVideos = videoCounts.reduce((acc, x) => acc + x.count, 0);
          const activeShares = shareCounts.reduce((acc, x) => acc + x.count, 0);
          return jsonRes({
            users: users.map((u) => {
              const isAdmin = u.role === 'admin';
              const expiresAt = isAdmin ? null : u.expires_at || null;
              const isExpired = !!(expiresAt && Date.parse(expiresAt) < Date.now());
              return {
                id: u.id,
                email: u.email,
                fullName: u.full_name,
                role: u.role,
                isActive: u.is_active === 1,
                plan: isAdmin ? 'unlimited' : parsePlan(u.plan, 'unlimited'),
                videoLimit: isAdmin ? null : u.video_limit ?? null,
                videosUsed: Number(u.videos_used || 0),
                allowedEngines: isAdmin ? null : parseAllowedEngines(u.allowed_engines),
                expiresAt,
                isExpired,
                note: String(u.note || ''),
                videoCount: vMap.get(u.id) || 0,
                shareCount: sMap.get(u.id) || 0,
                createdAt: u.created_at,
                updatedAt: u.updated_at,
              };
            }),
            allowRegister: allowRegVal !== '0',
            stats: {
              totalUsers: users.length,
              adminCount: users.filter((u) => u.role === 'admin').length,
              trialCount: users.filter((u) => u.role !== 'admin' && (u.plan === 'trial' || (u.video_limit !== null && u.video_limit > 0))).length,
              totalVideos,
              activeShares,
              dbEngine: 'Cloudflare Workers SQLite (3 shards)',
            },
          });
        }
        if (p === '/api/admin/users' && req.method === 'POST') {
          const body = (await req.json().catch(() => ({}))) as {
            email?: string;
            password?: string;
            fullName?: string;
            role?: UserRole;
            plan?: UserPlan;
            videoLimit?: number | null;
            allowedEngines?: string[] | string | null;
            expiresInDays?: number | null;
            expiresAt?: string | null;
            note?: string;
          };
          const email = normalizeEmail(body.email);
          const password = String(body.password || '');
          const fullName = String(body.fullName || '').trim().slice(0, 80);
          const role: UserRole = body.role === 'admin' ? 'admin' : 'user';
          if (!isValidEmail(email)) return errRes('Địa chỉ Email không hợp lệ.', 400);
          if (password.length < 6) return errRes('Mật khẩu phải có ít nhất 6 ký tự.', 400);
          if (!fullName) return errRes('Vui lòng nhập họ và tên.', 400);
          const plan: UserPlan = role === 'admin' ? 'unlimited' : parsePlan(body.plan, 'trial');
          const videoLimit = role === 'admin' ? null : parseVideoLimit(body.videoLimit);
          const allowedEnginesStr = role === 'admin' ? '' : serializeAllowedEngines(body.allowedEngines);
          const expiresAt =
            role === 'admin'
              ? null
              : body.expiresInDays !== undefined
              ? parseExpiry(body.expiresInDays)
              : body.expiresAt
              ? String(body.expiresAt)
              : null;
          const note = String(body.note || '').trim().slice(0, 240);
          const password_hash = await hashPassword(password);
          const created = await authDb(env).createUser({
            id: generateUserId(),
            email,
            password_hash,
            full_name: fullName,
            role,
            plan,
            video_limit: videoLimit,
            allowed_engines: allowedEnginesStr,
            expires_at: expiresAt,
            note,
          });
          if (!created.ok || !created.user) return errRes(created.error || 'Email này đã tồn tại.', 409);
          return jsonRes(
            {
              ok: true,
              user: {
                ...formatPublicUser(created.user),
                isActive: created.user.is_active === 1,
                note: created.user.note || '',
              },
            },
            201
          );
        }
        if (p === '/api/admin/settings' && req.method === 'POST') {
          const body = (await req.json().catch(() => ({}))) as { allowRegister?: boolean };
          await authDb(env).setSetting('allow_register', body.allowRegister === false ? '0' : '1');
          return jsonRes({ ok: true, allowRegister: body.allowRegister !== false });
        }
        const adminUserMatch = p.match(/^\/api\/admin\/users\/([A-Za-z0-9_-]{3,64})$/);
        if (adminUserMatch && req.method === 'PATCH') {
          const targetId = adminUserMatch[1];
          const body = (await req.json().catch(() => ({}))) as {
            fullName?: string;
            role?: UserRole;
            isActive?: boolean;
            newPassword?: string;
            plan?: UserPlan;
            videoLimit?: number | null;
            addVideoLimit?: number;
            resetVideosUsed?: boolean;
            allowedEngines?: string[] | string | null;
            expiresInDays?: number | null;
            expiresAt?: string | null;
            note?: string;
          };
          if (targetId === currentUser.id && (body.isActive === false || body.role === 'user')) {
            return errRes('Không thể tự khóa hoặc hạ quyền tài khoản Quản trị viên đang đăng nhập.', 400);
          }
          const existingTarget = await authDb(env).getUserById(targetId);
          if (!existingTarget) return errRes('Không tìm thấy tài khoản.', 404);
          const patch: {
            full_name?: string;
            role?: UserRole;
            is_active?: boolean;
            password_hash?: string;
            plan?: UserPlan;
            video_limit?: number | null;
            videos_used?: number;
            allowed_engines?: string;
            expires_at?: string | null;
            note?: string;
          } = {};
          if (body.fullName !== undefined) patch.full_name = String(body.fullName).trim().slice(0, 80);
          if (body.role === 'admin' || body.role === 'user') patch.role = body.role;
          if (typeof body.isActive === 'boolean') patch.is_active = body.isActive;
          if (body.newPassword) {
            const np = String(body.newPassword);
            if (np.length < 6) return errRes('Mật khẩu mới phải có ít nhất 6 ký tự.', 400);
            patch.password_hash = await hashPassword(np);
          }
          if (body.plan !== undefined) patch.plan = parsePlan(body.plan, existingTarget.plan || 'unlimited');
          if (body.videoLimit !== undefined) patch.video_limit = parseVideoLimit(body.videoLimit);
          if (typeof body.addVideoLimit === 'number' && Number.isFinite(body.addVideoLimit) && body.addVideoLimit > 0) {
            const baseLimit = existingTarget.video_limit ?? Number(existingTarget.videos_used || 0);
            patch.video_limit = Math.min(100000, Math.floor(baseLimit + body.addVideoLimit));
          }
          if (body.resetVideosUsed === true) patch.videos_used = 0;
          if (body.allowedEngines !== undefined) patch.allowed_engines = serializeAllowedEngines(body.allowedEngines);
          if (body.expiresInDays !== undefined) patch.expires_at = parseExpiry(body.expiresInDays);
          else if (body.expiresAt !== undefined) patch.expires_at = body.expiresAt ? String(body.expiresAt) : null;
          if (body.note !== undefined) patch.note = String(body.note || '').trim().slice(0, 240);

          const updated = await authDb(env).updateUser(targetId, patch);
          if (!updated) return errRes('Không tìm thấy tài khoản.', 404);
          return jsonRes({
            ok: true,
            user: {
              ...formatPublicUser(updated),
              isActive: updated.is_active === 1,
              note: updated.note || '',
            },
          });
        }
        if (adminUserMatch && req.method === 'DELETE') {
          const targetId = adminUserMatch[1];
          if (targetId === currentUser.id) return errRes('Không thể tự xóa tài khoản đang đăng nhập.', 400);
          const target = await authDb(env).getUserById(targetId);
          if (!target) return errRes('Không tìm thấy tài khoản.', 404);
          if (target.email.toLowerCase() === DEFAULT_ADMIN_EMAIL.toLowerCase()) {
            return errRes('Không thể xóa tài khoản Quản trị viên gốc.', 400);
          }
          await authDb(env).deleteUser(targetId);
          return jsonRes({ ok: true });
        }
        return errRes('Không tìm thấy API quản trị.', 404);
      }

      // ---------- VIDEO SHARE MANAGEMENT (OWNER OR ADMIN) ----------
      if (p === '/api/shares' && req.method === 'GET') {
        const list =
          currentUser.role === 'admin'
            ? await sharesDb(env).listAllShares()
            : await sharesDb(env).listSharesByOwner(currentUser.id);
        return jsonRes({ shares: list.map((s) => formatShare(s, url.origin)) });
      }
      if (p === '/api/shares' && req.method === 'POST') {
        const body = (await req.json().catch(() => ({}))) as {
          engine?: string;
          videoId?: string;
          title?: string;
          requirePassword?: boolean;
          password?: string;
          expiresInDays?: number | null;
        };
        const engine = String(body.engine || '');
        const videoId = String(body.videoId || '').replace(/[^a-z0-9]/gi, '');
        if (!enginePrefix(engine) || !videoId) return errRes('Thông tin video không hợp lệ.', 400);
        if (!(await assertCanAccessVideo(currentUser, env, engine, videoId))) {
          return errRes('Bạn không có quyền chia sẻ video này.', 403);
        }
        const existing = await sharesDb(env).getShareByVideo(
          engine,
          videoId,
          currentUser.role === 'admin' ? undefined : currentUser.id
        );
        let passwordHash: string | null = existing?.password_hash || null;
        if (body.requirePassword === false) {
          passwordHash = null;
        } else if (body.requirePassword === true) {
          if (body.password && String(body.password).length > 0) {
            if (String(body.password).length < 4) {
              return errRes('Mật khẩu chia sẻ phải có ít nhất 4 ký tự.', 400);
            }
            passwordHash = await hashPassword(String(body.password));
          } else if (!existing?.password_hash) {
            return errRes('Vui lòng nhập mật khẩu để bật bảo vệ liên kết.', 400);
          }
        }
        const ownerRec = await catalogDb(env).getVideoOwner(engine, videoId);
        const token = existing?.token || generateRandomToken(9);
        const saved = await sharesDb(env).upsertShare({
          token,
          engine,
          video_id: videoId,
          owner_id: ownerRec?.owner_id || currentUser.id,
          owner_email: ownerRec?.owner_email || currentUser.email,
          title: String(body.title || existing?.title || ownerRec?.title || `Video #${videoId}`).slice(0, 140),
          password_hash: passwordHash,
          is_active: true,
          expires_at: body.expiresInDays !== undefined ? parseExpiry(body.expiresInDays) : existing?.expires_at || null,
        });
        return jsonRes({ ok: true, share: formatShare(saved, url.origin) });
      }
      const shareMgmtMatch = p.match(/^\/api\/shares\/([A-Za-z0-9_-]{6,64})$/);
      if (shareMgmtMatch) {
        const shareToken = shareMgmtMatch[1];
        const existing = await sharesDb(env).getShareByToken(shareToken);
        if (!existing) return errRes('Không tìm thấy liên kết chia sẻ.', 404);
        if (currentUser.role !== 'admin' && existing.owner_id !== currentUser.id) {
          return errRes('Bạn không có quyền quản lý liên kết chia sẻ này.', 403);
        }
        if (req.method === 'PATCH') {
          const body = (await req.json().catch(() => ({}))) as {
            isActive?: boolean;
            requirePassword?: boolean;
            password?: string;
            expiresInDays?: number | null;
            title?: string;
          };
          const patch: {
            is_active?: boolean;
            password_hash?: string | null;
            expires_at?: string | null;
            title?: string;
          } = {};
          if (typeof body.isActive === 'boolean') patch.is_active = body.isActive;
          if (body.title !== undefined) patch.title = String(body.title).slice(0, 140);
          if (body.expiresInDays !== undefined) patch.expires_at = parseExpiry(body.expiresInDays);
          if (body.requirePassword === false) {
            patch.password_hash = null;
          } else if (body.requirePassword === true) {
            if (body.password && String(body.password).length > 0) {
              if (String(body.password).length < 4) {
                return errRes('Mật khẩu chia sẻ phải có ít nhất 4 ký tự.', 400);
              }
              patch.password_hash = await hashPassword(String(body.password));
            } else if (!existing.password_hash) {
              return errRes('Vui lòng nhập mật khẩu để bật bảo vệ liên kết.', 400);
            }
          } else if (body.password && String(body.password).length > 0) {
            if (String(body.password).length < 4) {
              return errRes('Mật khẩu chia sẻ phải có ít nhất 4 ký tự.', 400);
            }
            patch.password_hash = await hashPassword(String(body.password));
          }
          const updated = await sharesDb(env).updateShare(shareToken, patch);
          return jsonRes({ ok: true, share: updated ? formatShare(updated, url.origin) : null });
        }
        if (req.method === 'DELETE') {
          await sharesDb(env).deleteShare(shareToken);
          return jsonRes({ ok: true });
        }
      }

      // ---------- GITHUB DIAGNOSTICS (ADMIN ONLY) ----------
      if (p === '/api/gh-check' && req.method === 'GET') {
        if (currentUser.role !== 'admin') {
          return errRes('Chỉ quản trị viên mới có quyền kiểm tra kết nối hệ thống.', 403);
        }
        const token = (env.GH_TOKEN || '').trim();
        if (!token) {
          return jsonRes({
            ok: false,
            status: 0,
            repoAccess: false,
            actionsAccess: false,
            permissions: null,
            detail: 'Chưa cấu hình Secret GH_PAT trên Cloudflare Worker.',
            fixHint: 'Thêm Secret GH_PAT trên GitHub rồi chạy lại workflow Deploy Web.',
          });
        }
        const tokenType = token.startsWith('github_pat_')
          ? 'fine-grained'
          : token.startsWith('ghp_')
          ? 'classic'
          : 'invalid_format';

        const [userRes, repoRes, wfRes] = await Promise.all([
          fetch('https://api.github.com/user', {
            headers: {
              authorization: `Bearer ${token}`,
              'user-agent': 'ai-video-studio-pro',
              'x-github-api-version': '2022-11-28',
              accept: 'application/vnd.github+json',
            },
          }),
          gh(env, ''),
          gh(env, '/actions/workflows'),
        ]);
        const userJson = (await userRes.json().catch(() => ({}))) as any;
        const oauthScopes = (userRes.headers.get('x-oauth-scopes') || '')
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean);
        const repoJson = (await repoRes.json().catch(() => ({}))) as any;
        const wfJson = (await wfRes.json().catch(() => ({}))) as any;
        const repoAccess = repoRes.ok;
        const actionsAccess = wfRes.ok;
        const perms = repoJson?.permissions || null;
        const canPush = !!perms?.push;
        const hasWorkflowScope = tokenType !== 'classic' || oauthScopes.includes('workflow');
        const hasRepoScope = tokenType !== 'classic' || oauthScopes.includes('repo') || oauthScopes.includes('public_repo');

        let ok = false;
        let detail = '';
        let fixHint = '';

        if (!userRes.ok) {
          detail = `Token xác thực thất bại (${userRes.status}): ${userJson?.message || 'Unauthorized'}`;
          fixHint = tokenType === 'invalid_format'
            ? 'Giá trị GH_PAT không đúng định dạng GitHub token (phải bắt đầu bằng github_pat_ hoặc ghp_). Hãy kiểm tra xem có dán nhầm không.'
            : 'GH_PAT bị sai hoặc đã hết hạn. Hãy tạo token mới trên GitHub và cập nhật Secret GH_PAT rồi chạy lại Deploy Web.';
        } else if (!repoAccess) {
          detail = repoJson?.message || `Không truy cập được repo ${env.REPO}`;
          fixHint = 'GH_PAT chưa được chọn đúng repo Letankim/video-generate-ai (hoặc token Classic thiếu scope repo).';
        } else if (tokenType === 'classic' && (!hasRepoScope || !hasWorkflowScope)) {
          const missing = [!hasRepoScope && 'repo', !hasWorkflowScope && 'workflow'].filter(Boolean).join(', ');
          detail = `Token Classic (${userJson?.login}) thiếu scope bắt buộc: ${missing}. Scope hiện có: ${oauthScopes.join(', ') || '(trống)'}`;
          fixHint = `Mở token Classic trên GitHub → tích chọn cả "repo" và "workflow" → Save → cập nhật Secret GH_PAT rồi chạy lại Deploy Web.`;
        } else if (!canPush) {
          detail = `Token (${userJson?.login}, loại: ${tokenType}) chỉ có quyền READ-ONLY trên repo ${env.REPO} nên GitHub từ chối mọi lệnh tạo video / nghe thử / lưu tài nguyên!`;
          fixHint = 'Lỗi hay gặp nhất trên Fine-grained PAT: mục Repository access đang để "Public Repositories (read-only)". Hãy đổi sang "Only select repositories → Letankim/video-generate-ai", và dưới Repository permissions bật Actions = Read and write + Contents = Read and write → cập nhật Secret GH_PAT → chạy lại Deploy Web.';
        } else if (!actionsAccess) {
          detail = wfJson?.message || 'Token không có quyền truy cập GitHub Actions.';
          fixHint = 'Mở GitHub Token → Repository permissions → bật Actions = Read and write & Contents = Read and write → chạy lại Deploy Web.';
        } else {
          ok = true;
          detail = `Đã kết nối thành công tới ${env.REPO} dưới tài khoản ${userJson?.login} (${tokenType}, ${wfJson?.workflows?.length || 0} workflow sẵn sàng).`;
        }

        return jsonRes({
          ok,
          status: !userRes.ok ? userRes.status : !repoAccess ? repoRes.status : !actionsAccess ? wfRes.status : ok ? 200 : 403,
          tokenType,
          login: userJson?.login || null,
          oauthScopes: tokenType === 'classic' ? oauthScopes : null,
          repoAccess,
          actionsAccess,
          canPush,
          workflowCount: Array.isArray(wfJson?.workflows) ? wfJson.workflows.length : 0,
          permissions: perms,
          detail,
          fixHint,
        });
      }

      // ---------- GLOBAL RENDER RUNS QUEUE ----------
      if (p === '/api/runs' && req.method === 'GET') {
        const [data, ownedRows] = await Promise.all([
          ghJson<any>(env, '/actions/runs?per_page=25'),
          currentUser.role === 'admin' ? Promise.resolve([]) : catalogDb(env).listVideosByOwner(currentUser.id),
        ]);
        const ownedKeys = new Set(ownedRows.map((r) => `${r.engine}:${r.video_id}`));
        const list = (data?.workflow_runs || [])
          .map((r: any) => {
            const path = String(r.path || '');
            const title = String(r.display_title || r.name || '');
            let engine: string | null = null;
            let jobId = '';
            if (path.endsWith('render.yml')) {
              engine = 'vetay';
              jobId = title.replace(/^job\s+/i, '').trim();
            } else if (path.endsWith('ke-chuyen.yml')) {
              engine = 'ke_chuyen';
              jobId = title.replace(/^kc\s+/i, '').trim();
            } else if (path.endsWith('kich-tinh.yml')) {
              engine = 'kich_tinh';
              jobId = title.replace(/^kt\s+/i, '').trim();
            } else if (path.endsWith('anime.yml')) {
              engine = 'anime';
              jobId = title.replace(/^an\s+/i, '').trim();
            } else if (path.endsWith('ban-tin.yml')) {
              engine = 'ban_tin';
              jobId = title.replace(/^bt\s+/i, '').trim();
            } else if (path.endsWith('triet-ly.yml')) {
              engine = 'triet_ly';
              jobId = title.replace(/^tl\s+/i, '').trim();
            } else if (path.endsWith('shotcraft.yml')) {
              engine = 'shotcraft';
              jobId = title.replace(/^sc\s+/i, '').trim();
            } else if (path.endsWith('cat-giay.yml')) {
              engine = 'cat_giay';
              jobId = title.replace(/^cg\s+/i, '').trim();
            } else if (path.endsWith('nghe-thu.yml')) {
              engine = 'nghe_thu';
              jobId = 'giong-mau';
            }
            if (!engine) return null;
            if (currentUser.role !== 'admin') {
              if (engine === 'nghe_thu') return null;
              if (!ownedKeys.has(`${engine}:${jobId}`)) return null;
            }
            return {
              runId: r.id,
              id: jobId,
              engine,
              title,
              status: r.status,
              conclusion: r.conclusion || null,
              createdAt: r.created_at,
              updatedAt: r.updated_at || r.created_at,
              url: r.html_url,
            };
          })
          .filter(Boolean);
        return jsonRes({ runs: list });
      }

      let m: RegExpMatchArray | null = p.match(/^\/api\/runs\/(\d+)\/(retry|cancel)$/);
      if (m && req.method === 'POST') {
        const runId = m[1];
        const action = m[2];
        const runInfo = await ghJson<any>(env, `/actions/runs/${runId}`);
        if (!runInfo) return errRes('Không tìm thấy tác vụ.', 404);
        const rPath = String(runInfo.path || '');
        const rTitle = String(runInfo.display_title || runInfo.name || '');
        let rEngine = '';
        let rPrefix = '';
        let rWf = '';
        let rJobId = '';
        if (rPath.endsWith('render.yml')) {
          rEngine = 'vetay'; rPrefix = 'job'; rWf = WF_WHITEBOARD; rJobId = rTitle.replace(/^job\s+/i, '').trim();
        } else if (rPath.endsWith('ke-chuyen.yml')) {
          rEngine = 'ke_chuyen'; rPrefix = 'kc'; rWf = WF_STORY; rJobId = rTitle.replace(/^kc\s+/i, '').trim();
        } else if (rPath.endsWith('kich-tinh.yml')) {
          rEngine = 'kich_tinh'; rPrefix = 'kt'; rWf = WF_DRAMA; rJobId = rTitle.replace(/^kt\s+/i, '').trim();
        } else if (rPath.endsWith('anime.yml')) {
          rEngine = 'anime'; rPrefix = 'an'; rWf = WF_ANIME; rJobId = rTitle.replace(/^an\s+/i, '').trim();
        } else if (rPath.endsWith('ban-tin.yml')) {
          rEngine = 'ban_tin'; rPrefix = 'bt'; rWf = WF_NEWS; rJobId = rTitle.replace(/^bt\s+/i, '').trim();
        } else if (rPath.endsWith('triet-ly.yml')) {
          rEngine = 'triet_ly'; rPrefix = 'tl'; rWf = WF_PHILOSOPHY; rJobId = rTitle.replace(/^tl\s+/i, '').trim();
        } else if (rPath.endsWith('shotcraft.yml')) {
          rEngine = 'shotcraft'; rPrefix = 'sc'; rWf = WF_SHOTCRAFT; rJobId = rTitle.replace(/^sc\s+/i, '').trim();
        } else if (rPath.endsWith('cat-giay.yml')) {
          rEngine = 'cat_giay'; rPrefix = 'cg'; rWf = WF_PAPERCUT; rJobId = rTitle.replace(/^cg\s+/i, '').trim();
        } else if (rPath.endsWith('nghe-thu.yml')) {
          rEngine = 'nghe_thu';
        }
        if (currentUser.role !== 'admin') {
          if (rEngine === 'nghe_thu' || !rEngine || !(await assertCanAccessVideo(currentUser, env, rEngine, rJobId))) {
            return errRes('Bạn không có quyền thao tác tác vụ này.', 403);
          }
        }
        if (action === 'cancel') {
          const r = await gh(env, `/actions/runs/${runId}/cancel`, { method: 'POST' });
          if (!r.ok && r.status !== 202 && r.status !== 409) {
            return ghDispatchError(r, `actions/runs/${runId}/cancel`);
          }
          return jsonRes({ ok: true });
        }
        const run = runInfo;
        const prefix = rPrefix;
        const wf = rWf;
        const jobId = rJobId;
        if (rEngine === 'nghe_thu') {
          const r = await gh(env, `/actions/workflows/${WF_VOICE}/dispatches`, {
            method: 'POST',
            body: JSON.stringify({ ref: 'main' }),
          });
          if (!r.ok) return ghDispatchError(r, WF_VOICE);
          return jsonRes({ ok: true, mode: 'dispatch', jobId: 'giong-mau' });
        }
        if (prefix && jobId) {
          const rel = await ghJson<any>(env, `/releases/tags/${prefix}-${jobId}`);
          let savedJob: any = null;
          if (rel?.body) {
            try {
              const info = JSON.parse(rel.body);
              if (info && info.job && typeof info.job === 'object') savedJob = info.job;
            } catch {}
          }
          if (rel) {
            await deleteRelease(env, prefix, jobId).catch(() => {});
          }
          if (savedJob && wf) {
            if (rEngine && rEngine !== 'nghe_thu') {
              const quotaErr = await assertCanCreateVideo(env, currentUser, rEngine as VideoEngineKey);
              if (quotaErr) return quotaErr;
            }
            const dr = await gh(env, `/actions/workflows/${wf}/dispatches`, {
              method: 'POST',
              body: JSON.stringify({ ref: 'main', inputs: { job_id: jobId, job: JSON.stringify(savedJob) } }),
            });
            if (!dr.ok) return ghDispatchError(dr, wf);
            if (rEngine && rEngine !== 'nghe_thu' && currentUser.role !== 'admin') {
              await authDb(env).incrementVideosUsed(currentUser.id);
            }
            return jsonRes({ ok: true, mode: 'dispatch', jobId });
          }
        }
        // Chặn chạy lại commit cũ đã lỗi thời (trước bản sửa lỗi)
        const mainCommit = await ghJson<any>(env, '/commits/main');
        if (mainCommit?.sha && run.head_sha && mainCommit.sha !== run.head_sha) {
          return errRes(
            'Tác vụ này thuộc phiên bản cũ trước bản sửa lỗi. Hãy quay lại Studio bấm tạo mới để chạy trên bản đã sửa lỗi & tăng tốc mới nhất!',
            409
          );
        }
        if (currentUser.role !== 'admin' && rEngine && rEngine !== 'nghe_thu') {
          const quotaErr = await assertCanCreateVideo(env, currentUser, rEngine as VideoEngineKey);
          if (quotaErr) return quotaErr;
        }
        const rr = await gh(env, `/actions/runs/${runId}/rerun`, { method: 'POST' });
        if (!rr.ok && rr.status !== 201 && rr.status !== 202) {
          return ghDispatchError(rr, `actions/runs/${runId}/rerun`);
        }
        if (currentUser.role !== 'admin' && rEngine && rEngine !== 'nghe_thu') {
          await authDb(env).incrementVideosUsed(currentUser.id);
        }
        return jsonRes({ ok: true, mode: 'rerun', jobId });
      }

      // ---------- CHANNELS & WATERMARK LOGOS ----------
      if (p === '/api/channels' && req.method === 'GET') {
        const rows = await channelsDb(env).listChannelsByOwner(currentUser.id);
        return jsonRes({
          ok: true,
          channels: rows.map((c) => ({
            id: c.id,
            name: c.name,
            hasLogo: c.has_logo > 0,
            logoUrl: c.has_logo > 0 ? `/wmlogo/${c.id}/${c.logo_token}` : '',
            defaultPosition: c.default_position,
            defaultOpacity: c.default_opacity,
            defaultScale: c.default_scale,
            createdAt: c.created_at,
            updatedAt: c.updated_at,
          })),
        });
      }
      if (p === '/api/channels' && req.method === 'POST') {
        const d = (await req.json().catch(() => ({}))) as any;
        const name = String(d.name || '').trim().slice(0, 60);
        if (!name) return errRes('Vui lòng nhập tên kênh.');
        let logoData = '';
        let logoMime = 'image/png';
        if (d.logoBase64) {
          const rawB64 = String(d.logoBase64).replace(/^data:image\/(png|jpeg|jpg|webp);base64,/i, '');
          if (rawB64.length > 2_100_000) return errRes('Ảnh logo quá lớn (tối đa ~1.5 MB).');
          logoData = rawB64;
          const mMime = String(d.logoMime || '').toLowerCase();
          logoMime = mMime === 'image/jpeg' || mMime === 'image/webp' ? mMime : 'image/png';
        }
        const chId = 'ch_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const logoToken = generateRandomToken(12);
        const created = await channelsDb(env).createChannel({
          id: chId,
          owner_id: currentUser.id,
          name,
          logo_data: logoData,
          logo_mime: logoMime,
          logo_token: logoToken,
          default_position: normalizeWatermarkPosition(d.defaultPosition, 'top_right'),
          default_opacity: Math.max(0.15, Math.min(1.0, Number(d.defaultOpacity ?? 0.85) || 0.85)),
          default_scale: Math.max(0.08, Math.min(0.35, Number(d.defaultScale ?? 0.22) || 0.22)),
        });
        return jsonRes({
          ok: true,
          channel: {
            id: created.id,
            name: created.name,
            hasLogo: created.has_logo > 0,
            logoUrl: created.has_logo > 0 ? `/wmlogo/${created.id}/${created.logo_token}` : '',
            defaultPosition: created.default_position,
            defaultOpacity: created.default_opacity,
            defaultScale: created.default_scale,
            createdAt: created.created_at,
            updatedAt: created.updated_at,
          },
        }, 201);
      }
      m = p.match(/^\/api\/channels\/(ch_[a-z0-9]+)$/);
      if (m && req.method === 'PUT') {
        const chId = m[1];
        const existing = await channelsDb(env).getChannelById(chId);
        if (!existing) return errRes('Không tìm thấy kênh.', 404);
        if (existing.owner_id !== currentUser.id && currentUser.role !== 'admin') {
          return errRes('Không có quyền sửa kênh này.', 403);
        }
        const d = (await req.json().catch(() => ({}))) as any;
        const patch: any = {};
        if (d.name !== undefined) {
          const cleanName = String(d.name || '').trim().slice(0, 60);
          if (!cleanName) return errRes('Tên kênh không được để trống.');
          patch.name = cleanName;
        }
        if (d.defaultPosition !== undefined) patch.default_position = normalizeWatermarkPosition(d.defaultPosition, existing.default_position);
        if (d.defaultOpacity !== undefined) patch.default_opacity = Math.max(0.15, Math.min(1.0, Number(d.defaultOpacity) || 0.85));
        if (d.defaultScale !== undefined) patch.default_scale = Math.max(0.08, Math.min(0.35, Number(d.defaultScale) || 0.22));
        if (d.removeLogo === true) {
          patch.logo_data = '';
          patch.logo_token = generateRandomToken(12);
        } else if (d.logoBase64) {
          const rawB64 = String(d.logoBase64).replace(/^data:image\/(png|jpeg|jpg|webp);base64,/i, '');
          if (rawB64.length > 2_100_000) return errRes('Ảnh logo quá lớn (tối đa ~1.5 MB).');
          patch.logo_data = rawB64;
          const mMime = String(d.logoMime || '').toLowerCase();
          patch.logo_mime = mMime === 'image/jpeg' || mMime === 'image/webp' ? mMime : 'image/png';
          patch.logo_token = generateRandomToken(12);
        }
        const updated = await channelsDb(env).updateChannel(chId, patch);
        if (!updated) return errRes('Không cập nhật được kênh.', 500);
        return jsonRes({
          ok: true,
          channel: {
            id: updated.id,
            name: updated.name,
            hasLogo: updated.has_logo > 0,
            logoUrl: updated.has_logo > 0 ? `/wmlogo/${updated.id}/${updated.logo_token}` : '',
            defaultPosition: updated.default_position,
            defaultOpacity: updated.default_opacity,
            defaultScale: updated.default_scale,
            createdAt: updated.created_at,
            updatedAt: updated.updated_at,
          },
        });
      }
      if (m && req.method === 'DELETE') {
        const chId = m[1];
        const existing = await channelsDb(env).getChannelById(chId);
        if (!existing) return errRes('Không tìm thấy kênh.', 404);
        if (existing.owner_id !== currentUser.id && currentUser.role !== 'admin') {
          return errRes('Không có quyền xóa kênh này.', 403);
        }
        await channelsDb(env).deleteChannel(chId);
        return jsonRes({ ok: true });
      }

      // ---------- UNIFIED VIDEO LIST (1 GitHub Releases call + 20s cache) ----------
      if (p === '/api/videos' && req.method === 'GET') {
        const res = await listAllVideosUnified(env, currentUser, url);
        return jsonRes(res, 200);
      }

      // ---------- WHITEBOARD ENGINE ----------
      if (p === '/api/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'vetay');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildWhiteboardJob(id, d, env.STUDIO_NAME || 'AI VIDEO STUDIO PRO', wm));
        const r = await gh(env, `/actions/workflows/${WF_WHITEBOARD}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_WHITEBOARD);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'vetay',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `HD Vẽ Tay #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'vetay', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'job', WF_WHITEBOARD));
      }
      m = p.match(/^\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'vetay', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'job');
      }
      if (p === '/api/ds') {
        const res = await listReleases(env, url, 'job-', () => ({ engine: 'vetay' }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'vetay'));
      }
      if (p === '/api/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'vetay', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'job', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('vetay', vid),
          sharesDb(env).deleteSharesByVideo('vetay', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- STORY / STICKMAN ENGINE ----------
      const kcStatic: Record<string, [string, string, number]> = {
        '/kc/may_dien.js': ['ke_chuyen/may_dien.js', 'text/javascript; charset=utf-8', 120],
        '/kc/mau.txt': ['ke_chuyen/MAU_HU_RUOC.txt', 'text/plain; charset=utf-8', 300],
        '/kc/mau_ca_xom.txt': ['ke_chuyen/MAU_CA_XOM.txt', 'text/plain; charset=utf-8', 300],
        '/kc/mau_hoa_don.txt': ['ke_chuyen/MAU_HOA_DON.txt', 'text/plain; charset=utf-8', 300],
        '/kc/mau_phim.txt': ['ke_chuyen/MAU_PHIM.txt', 'text/plain; charset=utf-8', 300],
        '/kc/tay.ttf': ['engine/assets/PatrickHand-Regular.ttf', 'font/ttf', 604800],
        '/kc/chu.ttf': ['engine/assets/fonts/Montserrat.ttf', 'font/ttf', 604800],
      };
      if (kcStatic[p] || /^\/kc\/than-(500|700|800)\.otf$/.test(p)) {
        const [f, ct, age] = kcStatic[p] || [`ke_chuyen/chu/${p.slice(4)}`, 'font/otf', 604800];
        const r = await rawFile(env, f);
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': ct, 'cache-control': `private, max-age=${age}` } })
          : new Response('Not found', { status: 404 });
      }
      m = p.match(/^\/kc\/nen\/([a-z0-9_]+\.jpg)$/);
      if (m) {
        const r = await rawFile(env, `ke_chuyen/nen/${m[1]}`);
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'private, max-age=600' } })
          : new Response('Not found', { status: 404 });
      }
      if (p === '/api/kc/nen' && req.method === 'GET') {
        const ds = (await ghJson<any[]>(env, '/contents/ke_chuyen/nen')) || [];
        const r = await rawFile(env, 'ke_chuyen/nen/_them.json');
        return jsonRes({
          co: ds.filter((f) => /\.jpg$/.test(f.name)).map((f) => f.name.slice(0, -4)),
          them: r.ok ? await r.json().catch(() => []) : [],
        });
      }
      if (p === '/api/kc/nen' && req.method === 'POST') {
        const b = (await req.json()) as any;
        const id = String(b.id || '');
        if (!/^[a-z0-9_]{2,40}$/.test(id)) return errRes('Mã bối cảnh không hợp lệ (chỉ a-z, 0-9, _).');
        const b64 = String(b.b64 || '').replace(/^data:image\/jpeg;base64,/, '');
        if (b64.length < 1000 || b64.length > 9e6 || !/^\/9j\//.test(b64)) return errRes('Ảnh phải là JPG (<6.5 MB).');
        if (b.moi) {
          const ten = String(b.moi.ten || '').trim().slice(0, 40);
          const tu = String(b.moi.k || '').trim().slice(0, 200);
          const amb = String(b.moi.amb || 'phong').replace(/[^a-z]/g, '');
          const cu = await ghJson<any>(env, '/contents/ke_chuyen/nen/_them.json');
          const ds = cu ? JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(cu.content.replace(/\n/g, '')), (c) => c.charCodeAt(0)))) : [];
          await gh(env, '/contents/ke_chuyen/nen/_them.json', {
            method: 'PUT',
            body: JSON.stringify({
              message: `Studio: add scene ${ten}`,
              content: b64utf8(JSON.stringify([...ds.filter((x: any) => x.id !== id), { id, ten, k: tu, amb }], null, 1)),
              sha: cu?.sha,
            }),
          });
        }
        const old = await ghJson<any>(env, `/contents/ke_chuyen/nen/${id}.jpg`);
        const r = await gh(env, `/contents/ke_chuyen/nen/${id}.jpg`, {
          method: 'PUT',
          body: JSON.stringify({ message: `Studio: upload bg ${id}`, content: b64, sha: old?.sha }),
        });
        if (!r.ok) return ghDispatchError(r, 'contents/ke_chuyen/nen');
        return jsonRes({ ok: true });
      }
      if (p === '/api/kc/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'ke_chuyen');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản quá ngắn.');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildStoryJob(id, d, env.STUDIO_NAME || 'AI Video Studio', wm));
        const r = await gh(env, `/actions/workflows/${WF_STORY}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_STORY);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'ke_chuyen',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `Kể Chuyện 2D #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/kc\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'ke_chuyen', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'kc', WF_STORY));
      }
      m = p.match(/^\/kc\/v\/([a-z0-9]+)(?:\/(tai|bia|ngang|ngang_tai))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'ke_chuyen', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'kc');
      }
      if (p === '/api/kc/ds') {
        const res = await listReleases(env, url, 'kc-', (i) => ({
          engine: 'ke_chuyen',
          ngang: !!i.file_ngang,
          khung: i.khung || (i.file_ngang ? 'ca_hai' : 'doc'),
          che: i.che || 'yt',
        }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'ke_chuyen'));
      }
      if (p === '/api/kc/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'ke_chuyen', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'kc', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('ke_chuyen', vid),
          sharesDb(env).deleteSharesByVideo('ke_chuyen', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- DRAMA ENGINE ----------
      m = p.match(/^\/kt\/(nhan_vat|kho|do_vat|paper_cutout|may)\.js$/);
      if (m || p === '/kt/mau.txt' || p === '/kt/mau_ke.txt' || p === '/kt/mau_du_hoc.txt') {
        const target = m
          ? `tong_tai/${m[1]}.js`
          : p === '/kt/mau_du_hoc.txt'
          ? 'tong_tai/phim/du_hoc_mot_nguoi_ke.txt'
          : p === '/kt/mau_ke.txt'
          ? 'tong_tai/phim/hon_le_mot_nguoi_ke.txt'
          : 'tong_tai/phim/trong_sinh_thu.txt';
        const r = await rawFile(env, target);
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': (m ? 'text/javascript' : 'text/plain') + '; charset=utf-8', 'cache-control': 'private, max-age=120' } })
          : new Response('Not found', { status: 404 });
      }
      m = p.match(/^\/kt\/nen\/(cu\/)?([a-z0-9_]+\.jpg)$/);
      if (m) {
        const r = await rawFile(env, `${m[1] ? 'ke_chuyen' : 'tong_tai'}/nen/${m[2]}`);
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': 'image/jpeg', 'cache-control': 'private, max-age=604800' } })
          : new Response('Not found', { status: 404 });
      }
      if (p === '/api/kt/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'kich_tinh');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản quá ngắn.');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildDramaJob(id, d, wm));
        const r = await gh(env, `/actions/workflows/${WF_DRAMA}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_DRAMA);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'kich_tinh',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `Phim Kịch Tính #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/kt\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'kich_tinh', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'kt', WF_DRAMA));
      }
      m = p.match(/^\/kt\/v\/([a-z0-9]+)(?:\/(tai|bia|bia_ngang|ngang|ngang_tai))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'kich_tinh', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'kt');
      }
      if (p === '/api/kt/ds') {
        const res = await listReleases(env, url, 'kt-', (i) => ({
          engine: 'kich_tinh',
          file_ngang: i.file_ngang,
          co_doc: i.co_doc,
          bai: i.bai || '',
        }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'kich_tinh'));
      }
      if (p === '/api/kt/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'kich_tinh', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'kt', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('kich_tinh', vid),
          sharesDb(env).deleteSharesByVideo('kich_tinh', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- NEWS BROADCAST & EDITORIAL PRESS DOC ENGINE ----------
      if (p === '/api/bt/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'ban_tin');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản bản tin quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildNewsJob(id, d, wm));
        const r = await gh(env, `/actions/workflows/${WF_NEWS}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_NEWS);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'ban_tin',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `Bản Tin #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/bt\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'ban_tin', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'bt', WF_NEWS));
      }
      m = p.match(/^\/bt\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'ban_tin', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'bt');
      }
      if (p === '/api/bt/ds') {
        const res = await listReleases(env, url, 'bt-', (i) => ({ engine: 'ban_tin', template_id: i.template_id }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'ban_tin'));
      }
      if (p === '/api/bt/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'ban_tin', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'bt', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('ban_tin', vid),
          sharesDb(env).deleteSharesByVideo('ban_tin', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- NEON PHILOSOPHY MOTION-ESSAY ENGINE ----------
      if (p === '/api/tl/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'triet_ly');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản Triết Lý quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildPhilosophyJob(id, d, wm));
        const r = await gh(env, `/actions/workflows/${WF_PHILOSOPHY}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_PHILOSOPHY);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'triet_ly',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `Triết Lý #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/tl\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'triet_ly', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'tl', WF_PHILOSOPHY));
      }
      m = p.match(/^\/tl\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'triet_ly', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'tl');
      }
      if (p === '/api/tl/ds') {
        const res = await listReleases(env, url, 'tl-', (i) => ({ engine: 'triet_ly', khung: i.khung }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'triet_ly'));
      }
      if (p === '/api/tl/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'triet_ly', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'tl', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('triet_ly', vid),
          sharesDb(env).deleteSharesByVideo('triet_ly', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- SHOTCRAFT MOTION (125 RECIPES) ENGINE ----------
      if (p === '/api/sc/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'shotcraft');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản ShotCraft quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildShotCraftJob(id, d, env.STUDIO_NAME || 'STUDIO PRO', wm));
        const r = await gh(env, `/actions/workflows/${WF_SHOTCRAFT}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_SHOTCRAFT);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'shotcraft',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `ShotCraft #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/sc\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'shotcraft', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'sc', WF_SHOTCRAFT));
      }
      m = p.match(/^\/sc\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'shotcraft', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'sc');
      }
      if (p === '/api/sc/ds') {
        const res = await listReleases(env, url, 'sc-', (i) => ({ engine: 'shotcraft', khung: i.khung }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'shotcraft'));
      }
      if (p === '/api/sc/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'shotcraft', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'sc', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('shotcraft', vid),
          sharesDb(env).deleteSharesByVideo('shotcraft', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- CẮT GIẤY STUDIO (1.29M+ COMBINATIONS) ----------
      if (p === '/api/cg/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'cat_giay');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản Cắt Giấy quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const job = JSON.stringify(buildPaperCutJob(id, d, env.STUDIO_NAME || 'STUDIO PRO', wm));
        const r = await gh(env, `/actions/workflows/${WF_PAPERCUT}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_PAPERCUT);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'cat_giay',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: extractScriptTitle(script, `Cắt Giấy #${id}`),
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/cg\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'cat_giay', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'cg', WF_PAPERCUT));
      }
      m = p.match(/^\/cg\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'cat_giay', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'cg');
      }
      if (p === '/api/cg/ds') {
        const res = await listReleases(env, url, 'cg-', (i) => ({ engine: 'cat_giay', khung: i.khung }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'cat_giay'));
      }
      if (p === '/api/cg/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'cat_giay', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'cg', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('cat_giay', vid),
          sharesDb(env).deleteSharesByVideo('cat_giay', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- ANIME 3D WEBGL2 ENGINE ----------
      m = p.match(/^\/anime\/src\/([a-z0-9_]+\.(?:js|html))$/);
      if (m) {
        const r = await rawFile(env, `anime/${m[1]}`);
        const ct = m[1].endsWith('.html') ? 'text/html; charset=utf-8' : 'text/javascript; charset=utf-8';
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': ct, 'cache-control': 'private, max-age=120' } })
          : new Response('Not found', { status: 404 });
      }
      if (p === '/engine/assets/fonts/Montserrat.ttf') {
        const r = await rawFile(env, 'engine/assets/fonts/Montserrat.ttf');
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': 'font/ttf', 'cache-control': 'private, max-age=604800' } })
          : new Response('Not found', { status: 404 });
      }
      if (p === '/api/anime/tao' && req.method === 'POST') {
        const quotaErr = await assertCanCreateVideo(env, currentUser, 'anime');
        if (quotaErr) return quotaErr;
        const d = (await req.json()) as any;
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const wm = await resolveWatermarkForDispatch(env, currentUser, d.watermark, url.origin);
        const animePayload = buildAnimeJob(id, d, env.STUDIO_NAME || 'AI VIDEO STUDIO', wm);
        const totalSec = animePayload.seconds;
        const shots = animePayload.shots;
        const job = JSON.stringify(animePayload);
        const r = await gh(env, `/actions/workflows/${WF_ANIME}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_ANIME);
        invalidateReleasesCache();
        if (currentUser.role !== 'admin') await authDb(env).incrementVideosUsed(currentUser.id);
        await catalogDb(env).registerVideo({
          engine: 'anime',
          video_id: id,
          owner_id: currentUser.id,
          owner_email: currentUser.email,
          title: String(d.title || shots?.[0]?.scene || d.scene || `Anime 3D #${id}`).slice(0, 120),
          seconds: totalSec,
        });
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/anime\/trangthai\/([a-z0-9]+)$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'anime', m[1]))) return errRes('Không có quyền xem tác vụ này.', 403);
        return jsonRes(await jobStatus(env, m[1], 'an', WF_ANIME));
      }
      m = p.match(/^\/anime\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) {
        if (!(await assertCanAccessVideo(currentUser, env, 'anime', m[1]))) return errRes('Không có quyền xem video này.', 403);
        return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'an');
      }
      if (p === '/api/anime/ds') {
        const res = await listReleases(env, url, 'an-', (i) => ({ engine: 'anime', scene: i.scene }));
        return jsonRes(await decorateAndFilterVideos(env, currentUser, res, 'anime'));
      }
      if (p === '/api/anime/xoa' && req.method === 'POST') {
        const vid = String(((await req.json()) as any).id || '').replace(/[^a-z0-9]/g, '');
        if (!(await assertCanAccessVideo(currentUser, env, 'anime', vid))) return errRes('Không có quyền xóa video này.', 403);
        await deleteRelease(env, 'an', vid);
        await Promise.all([
          catalogDb(env).deleteVideoRecord('anime', vid),
          sharesDb(env).deleteSharesByVideo('anime', vid),
        ]);
        return jsonRes({ ok: true });
      }

      // ---------- SHARED ASSETS, AUDIO, VOICES & AI ----------
      if (p === '/api/kho') return jsonRes({ ...(await khoData(env)), ai: !!env.CLAUDE_KEY, link: !!env.SUPADATA_KEY });
      m = p.match(/^\/img\/kho\/([a-z0-9_]+)\.png$/);
      if (m) {
        const r = await rawFile(env, `engine/assets/kho/${m[1]}.png`);
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': 'image/png', 'cache-control': 'private, max-age=604800' } })
          : new Response('Not found', { status: 404 });
      }
      if (p === '/api/kho-them' && req.method === 'POST') {
        const b = (await req.json()) as any;
        const ext = String(b.ext || 'png').toLowerCase().replace(/[^a-z]/g, '');
        if (!['png', 'jpg', 'jpeg', 'webp'].includes(ext)) return errRes('Chỉ nhận png, jpg, webp.');
        const names = (Array.isArray(b.names) ? b.names : []).map((x: any) => String(x || '').trim().slice(0, 60));
        if (!b.b64 || !names.some((x: string) => x && x !== '-')) return errRes('Thiếu ảnh hoặc tên hình.');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        await gh(env, `/contents/engine/assets/kho_moi/${id}.json`, {
          method: 'PUT',
          body: JSON.stringify({ message: `Kho: meta ${id}`, content: b64utf8(JSON.stringify({ names, grid: !!b.grid, tu_khoa: b.tu_khoa || [] })) }),
        });
        const r = await gh(env, `/contents/engine/assets/kho_moi/${id}.${ext}`, {
          method: 'PUT',
          body: JSON.stringify({ message: `Kho: add ${names.join(', ')}`, content: b.b64 }),
        });
        if (!r.ok) return ghDispatchError(r, 'contents/engine/assets/kho_moi');
        KHO_MEMO = null;
        return jsonRes({ ok: true, id });
      }
      if (p === '/api/kho-xoa' && req.method === 'POST') {
        const nm = String(((await req.json()) as any).name || '').replace(/[^a-z0-9_]/g, '');
        const cur = await ghJson<any>(env, `/contents/engine/assets/kho/${nm}.png`);
        if (!cur) return errRes('Không thấy hình này.', 404);
        await gh(env, `/contents/engine/assets/kho/${nm}.png`, {
          method: 'DELETE',
          body: JSON.stringify({ message: `Kho: delete ${nm}`, sha: cur.sha }),
        });
        KHO_MEMO = null;
        return jsonRes({ ok: true });
      }
      if (p === '/api/nhac' && req.method === 'GET') {
        if (NHAC_MEMO && NHAC_MEMO.repo === env.REPO && Date.now() - NHAC_MEMO.t < 60_000) {
          return jsonRes({ list: NHAC_MEMO.list });
        }
        const [dir, ds] = await Promise.all([
          ghJson<any[]>(env, '/contents/engine/assets/nhac'),
          rawFile(env, 'engine/assets/nhac/_danh_sach.json'),
        ]);
        const meta = ds.ok ? ((await ds.json().catch(() => ({}))) as Record<string, any>) : {};
        const list = (dir || [])
          .map((f) => f.name)
          .filter((n: string) => /\.(m4a|mp3|aac|wav|ogg)$/i.test(n))
          .map((f: string) => {
            const k = f.replace(/\.[^.]+$/, '');
            const info = meta[k] || {};
            return { key: k, file: f, ten: info.ten || k.replace(/_/g, ' '), mo_ta: info.mo_ta || 'Nhạc tải lên', giay: info.giay || 0, tu_soan: !!info.tu_soan };
          })
          .sort((a, b) => Number(b.tu_soan) - Number(a.tu_soan));
        NHAC_MEMO = { t: Date.now(), repo: env.REPO, list };
        return jsonRes({ list });
      }
      m = p.match(/^\/a\/nhac\/([a-z0-9_]+\.(m4a|mp3|aac|wav|ogg))$/i);
      if (m) {
        const r = await rawFile(env, `engine/assets/nhac/${m[1]}`);
        const ct: Record<string, string> = { m4a: 'audio/mp4', mp3: 'audio/mpeg', aac: 'audio/aac', wav: 'audio/wav', ogg: 'audio/ogg' };
        return r.ok
          ? new Response(r.body, { headers: { 'content-type': ct[m[2].toLowerCase()] || 'audio/mp4', 'cache-control': 'private, max-age=86400' } })
          : new Response('Not found', { status: 404 });
      }
      if (p === '/api/nhac' && req.method === 'POST') {
        const b = (await req.json()) as any;
        const ext = String(b.ext || '').toLowerCase().replace(/[^a-z0-9]/g, '');
        if (!['m4a', 'mp3', 'aac', 'wav', 'ogg'].includes(ext)) return errRes('Chỉ nhận mp3, m4a, aac, wav, ogg.');
        const ten = String(b.ten || '').trim().slice(0, 50);
        const key = 'tl_' + ten.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 40);
        if (key === 'tl_' || !b.b64) return errRes('Thiếu tên bài nhạc hoặc file.');
        const r = await gh(env, `/contents/engine/assets/nhac/${key}.${ext}`, {
          method: 'PUT',
          body: JSON.stringify({ message: `Music: add ${ten}`, content: b.b64 }),
        });
        if (!r.ok) return ghDispatchError(r, 'contents/engine/assets/nhac');
        const cur = await ghJson<any>(env, '/contents/engine/assets/nhac/_danh_sach.json');
        const meta = cur ? JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(cur.content.replace(/\n/g, '')), (c) => c.charCodeAt(0)))) : {};
        meta[key] = { ten, mo_ta: String(b.nguon || 'Nhạc tải lên').slice(0, 120) };
        await gh(env, '/contents/engine/assets/nhac/_danh_sach.json', {
          method: 'PUT',
          body: JSON.stringify({ message: `Music: meta ${ten}`, content: b64utf8(JSON.stringify(meta, null, 1)), sha: cur?.sha }),
        });
        NHAC_MEMO = null;
        return jsonRes({ ok: true, key });
      }
      if (p === '/api/giong' && req.method === 'GET') {
        if (GIONG_MEMO && GIONG_MEMO.repo === env.REPO && Date.now() - GIONG_MEMO.t < 60_000) {
          return jsonRes({ voices: GIONG_MEMO.voices, clones: GIONG_MEMO.clones });
        }
        const DEFAULT_VIENEU_VOICES = [
          'Hải Đăng', 'Quốc Tuấn', 'Phạm Tuyên', 'Xuân Vĩnh', 'Thiện Minh',
          'Thanh Bình', 'Minh Đức', 'Thiền Tâm Đức', 'Adam bựa',
          'Đoan Trang', 'Ngọc Huyền', 'Trúc Ly', 'Ngọc Linh', 'Quỳnh Anh', 'Mai Anh',
          'Quang Sơn', 'Thái Sơn', 'Minh Triết', 'Đức Trí', 'Adam',
          'Ngọc Trân', 'Thùy Dung', 'Thục Đoan', 'Mỹ Duyên', 'Kim Thanh',
        ];
        const [gmRel, rels, dir] = await Promise.all([
          ghJson<any>(env, '/releases/tags/giong-mau'),
          ghJson<any[]>(env, '/releases?per_page=20'),
          ghJson<any[]>(env, '/contents/engine/assets/giong'),
        ]);
        const merged = new Set<string>(DEFAULT_VIENEU_VOICES);
        // Lấy thêm danh sách đầy đủ từ bản nghe thử `giong-mau` nếu có
        const metaAsset = (gmRel?.assets || []).find((a: any) => a.name === 'giong.json');
        if (metaAsset) {
          try {
            const mr = await gh(env, `/releases/assets/${metaAsset.id}`, { headers: { accept: 'application/octet-stream' } });
            const list = (await mr.json().catch(() => [])) as any[];
            for (const x of list || []) {
              if (x?.group === 'vina_mood' || x?.group === 'clone') continue;
              const lbl = String(x?.label || x?.voice || '').trim();
              if (!lbl || lbl.startsWith('clone:') || lbl.startsWith('edge:') || lbl.startsWith('vina:')) continue;
              if (lbl.includes('·')) continue;
              const clean = lbl.replace(/^Giọng nhân bản:\s*/i, '').trim();
              if (clean && !clean.includes('(')) merged.add(clean);
            }
          } catch {}
        }
        // Bổ sung mọi giọng VieNeu khác xuất hiện trong release gần đây (bỏ qua danh sách chỉ có 2 giọng edge:)
        for (const r of rels || []) {
          try {
            const info = JSON.parse(r.body || '{}');
            if (Array.isArray(info.voices)) {
              for (const v of info.voices) {
                const sv = String(v || '').trim();
                if (sv && !sv.startsWith('edge:') && !sv.startsWith('clone:') && !sv.startsWith('vina:')) merged.add(sv);
              }
            }
          } catch {}
        }
        const clones = (dir || []).map((f) => f.name).filter((n: string) => /\.(wav|mp3|m4a|aac|ogg|webm)$/i.test(n));
        const voices = Array.from(merged);
        GIONG_MEMO = { t: Date.now(), repo: env.REPO, voices, clones };
        return jsonRes({ voices, clones });
      }
      if (p === '/api/giong' && req.method === 'POST') {
        const { name, b64, ext } = (await req.json()) as any;
        const safe = String(name || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 40);
        const e = String(ext || 'm4a').toLowerCase().replace(/[^a-z0-9]/g, '');
        if (!safe || !b64) return errRes('Thiếu tên hoặc file ghi âm.');
        const path = `engine/assets/giong/${safe}.${e}`;
        const old = await ghJson<any>(env, `/contents/${path}`);
        const r = await gh(env, `/contents/${path}`, {
          method: 'PUT',
          body: JSON.stringify({ message: `Voice clone: ${safe}`, content: b64, sha: old?.sha }),
        });
        if (!r.ok) return ghDispatchError(r, path);
        GIONG_MEMO = null;
        return jsonRes({ ok: true, file: `${safe}.${e}` });
      }
      if (p === '/api/nghethu' && req.method === 'GET') {
        const rel = await ghJson<any>(env, '/releases/tags/giong-mau');
        const runs = await ghJson<any>(env, `/actions/workflows/${WF_VOICE}/runs?per_page=1`);
        const run = runs?.workflow_runs?.[0];
        if (!rel) return jsonRes({ items: [], running: !!(run && run.status !== 'completed'), at: null });
        const metaAsset = (rel.assets || []).find((a: any) => a.name === 'giong.json');
        let list: any[] = [];
        if (metaAsset) {
          const r = await gh(env, `/releases/assets/${metaAsset.id}`, { headers: { accept: 'application/octet-stream' } });
          list = (await r.json().catch(() => [])) as any[];
        }
        const ids = Object.fromEntries((rel.assets || []).map((a: any) => [a.name, a.id]));
        return jsonRes({
          items: list
            .filter((x) => ids[x.file])
            .map((x) => ({
              label: x.label,
              id: ids[x.file],
              engine: x.engine || 'vina',
              group: x.group || 'vina',
              mood: x.mood || '',
              note: x.note || '',
            })),
          at: rel.created_at,
          running: !!(run && run.status !== 'completed'),
        });
      }
      if (p === '/api/nghethu' && req.method === 'POST') {
        const r = await gh(env, `/actions/workflows/${WF_VOICE}/dispatches`, { method: 'POST', body: JSON.stringify({ ref: 'main' }) });
        if (!r.ok) return ghDispatchError(r, WF_VOICE);
        return jsonRes({ ok: true });
      }
      if (p === '/api/voice/elevenlabs/preview' && req.method === 'POST') {
        const body = (await req.json().catch(() => ({}))) as {
          text?: string;
          voiceId?: string;
          emotion?: string;
          apiKey?: string;
          modelId?: string;
        };
        const apiKey = String(body.apiKey || env.ELEVENLABS_API_KEY || '').trim();
        if (!apiKey) {
          return errRes('Chưa có khóa ElevenLabs API. Hãy nhập khóa ở Cài đặt hoặc cấu hình secret ELEVENLABS_API_KEY trên máy chủ.', 400);
        }
        const rawText = String(body.text || '').trim().slice(0, 600);
        if (!rawText) return errRes('Vui lòng nhập câu thoại mẫu để nghe thử.', 400);
        const EL_PRESETS: Record<string, string> = {
          storyteller: 'pNInz6obpgDQGcFmaJgB',
          narrator_f: 'EXAVITQu4vr4xnSDxMaL',
          drama_m: 'TxGEqnHWrfWFTfGW9XjX',
          drama_f: '21m00Tcm4TlvDq8ikWAM',
          deep_m: 'VR6AewLTigWG4xSOukaG',
          warm_f: 'MF3mGyEYCl7XYWbV9V6O',
        };
        const rawVid = String(body.voiceId || 'storyteller').replace(/^elevenlabs:/i, '').trim();
        const vid = EL_PRESETS[rawVid.toLowerCase()] || rawVid.replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64) || EL_PRESETS.storyteller;
        const emo = String(body.emotion || 'neutral').toLowerCase();
        const EMO_MAP: Record<string, [string, number, number, number, number]> = {
          neutral: ['', 0.5, 0.8, 0.35, 1.02],
          funny: ['[chuckles]', 0.34, 0.78, 0.65, 1.06],
          excited: ['[excited]', 0.3, 0.8, 0.72, 1.08],
          dramatic: ['[angry]', 0.28, 0.82, 0.78, 1.07],
          surprised: ['[gasps]', 0.28, 0.8, 0.75, 1.08],
          sad: ['[sad]', 0.36, 0.82, 0.68, 0.93],
          whisper: ['[whispers]', 0.35, 0.8, 0.6, 0.95],
          warm: ['', 0.45, 0.82, 0.52, 0.98],
        };
        const [prefix, stability, similarity_boost, style, speed] = EMO_MAP[emo] || EMO_MAP.neutral;
        const callEl = async (model: string) => {
          const useV3 = model === 'eleven_v3';
          const cleaned = useV3
            ? rawText
            : rawText.replace(/\[[^\]\n]{1,48}\]/g, ' ').replace(/\s+/g, ' ').trim();
          const finalText = useV3 && prefix && !cleaned.startsWith('[') ? `${prefix} ${cleaned}` : cleaned;
          return fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(vid)}?output_format=mp3_44100_128`, {
            method: 'POST',
            headers: {
              'xi-api-key': apiKey,
              Accept: 'audio/mpeg',
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              text: finalText,
              model_id: model,
              voice_settings: { stability, similarity_boost, style, use_speaker_boost: true, speed },
            }),
          });
        };
        const primaryModel = String(body.modelId || 'eleven_v3').trim();
        let elRes = await callEl(primaryModel);
        if (!elRes.ok && primaryModel === 'eleven_v3' && [400, 403, 404, 422].includes(elRes.status)) {
          elRes = await callEl('eleven_multilingual_v2');
        }
        if (!elRes.ok) {
          const detail = (await elRes.text().catch(() => '')).slice(0, 240);
          return errRes(`ElevenLabs trả lỗi (${elRes.status}): ${detail || 'Kiểm tra lại khóa API hoặc Voice ID.'}`, elRes.status >= 400 && elRes.status < 500 ? elRes.status : 502);
        }
        return new Response(elRes.body, {
          status: 200,
          headers: {
            'content-type': 'audio/mpeg',
            'cache-control': 'no-store',
          },
        });
      }
      m = p.match(/^\/a\/giong\/(\d+)$/);
      if (m) {
        const r = await gh(env, `/releases/assets/${m[1]}`, { headers: { accept: 'application/octet-stream' }, redirect: 'manual' });
        const loc = r.headers.get('location');
        const src = loc ? await fetch(loc) : r;
        return new Response(src.body, { headers: { 'content-type': 'audio/mp4', 'cache-control': 'private, max-age=86400' } });
      }
      if (p === '/api/phatam' && req.method === 'GET') return jsonRes((await phatAm(env)).map);
      if (p === '/api/phatam' && req.method === 'POST') {
        const body = (await req.json()) as any;
        const { map, sha } = await phatAm(env);
        for (const [k, v] of Object.entries(body.add || {})) {
          const kk = String(k).trim();
          const vv = String(v).trim();
          if (kk && vv) map[kk] = vv;
        }
        for (const k of body.remove || []) delete map[k];
        const r = await gh(env, '/contents/engine/phat_am.json', {
          method: 'PUT',
          body: JSON.stringify({ message: 'Update pronunciation dictionary', content: b64utf8(JSON.stringify(map, null, 2) + '\n'), sha }),
        });
        if (!r.ok) return ghDispatchError(r, 'contents/engine/phat_am.json');
        return jsonRes({ ok: true, map });
      }
      // ---------- MULTI-PROVIDER AI DIRECTOR ----------
      if (p === '/api/ai/director' && req.method === 'POST') {
        const d = (await req.json().catch(() => ({}))) as any;
        const userKey = (req.headers.get('x-ai-key') || '').trim();
        const requestedProvider = String(d.provider || 'auto');
        const provider =
          requestedProvider !== 'auto'
            ? requestedProvider
            : userKey
            ? 'gemini'
            : env.GEMINI_KEY
            ? 'gemini'
            : env.OPENAI_KEY
            ? 'openai'
            : env.CLAUDE_KEY
            ? 'claude'
            : '';

        const apiKey =
          userKey ||
          (provider === 'gemini' ? env.GEMINI_KEY : provider === 'openai' ? env.OPENAI_KEY : env.CLAUDE_KEY) ||
          '';

        if (!provider || !apiKey) {
          return errRes(
            'Chưa có API Key AI (Gemini / OpenAI / DeepSeek / Claude). Bạn có thể dán API Key miễn phí của Google Gemini trong mục Cài đặt hoặc bấm "Chép Prompt Đạo diễn AI" để dùng trên ChatGPT/Gemini web.',
            400
          );
        }

        const engine = String(d.engine || 'ke_chuyen');
        const topic = String(d.topic || '').trim();
        const niche = String(d.niche || 'Đa lĩnh vực');
        const tone = String(d.tone || 'Kể chuyện cuốn hút, tự nhiên như người thật');
        const durationSec = Math.max(20, Math.min(180, Number(d.durationSec) || 60));
        const avoidTitles = Array.isArray(d.avoidTitles) ? d.avoidTitles.slice(0, 15) : [];
        const avoidScenes = Array.isArray(d.avoidScenes) ? d.avoidScenes.slice(0, 15) : [];
        const extraNotes = String(d.extraNotes || '').slice(0, 600);

        const formatGuide =
          engine === 'vetay'
            ? `Định dạng kịch bản HD VẼ TAY:
TIÊU ĐỀ: ...
NGUỒN: ...

Chữ to (tối đa 18 ký tự) | chữ nhỏ
Lời đọc tiếng Việt tự nhiên, như người nói chuyện.

(Mỗi Ô cách nhau 1 dòng trống. Đánh số 1. 2. 3. cho ý chính. Ô cuối thêm @logo).`
            : engine === 'kich_tinh'
            ? `Định dạng kịch bản PHIM KỊCH TÍNH:
TÊN: ...
NHẠC: <chọn 1 mã nhạc hợp chủ đề trong 14 bài>
VAI: Tên = Vai trò (CEO Công nghệ, MC Bản tin, Chuyên gia tài chính, Streamer / Reviewer, HLV Gym, Luật sư, Nhà khoa học, Đầu bếp trưởng, Nhà đầu tư, Cô giáo trẻ, Kỹ sư AI, Chuyên gia tâm lý, Ca sĩ thần tượng, Nhà thiết kế, Phóng viên điều tra, Cơ trưởng phi công, Kiến trúc sư, Chủ shop thời trang, Tổng tài, Nữ tổng tài, Nữ chính nghèo, Nữ chính lột xác, Nữ phụ trà xanh, Thiếu gia ăn chơi, Trợ lý, Vệ sĩ, Bác sĩ, Lão gia chủ tịch, Mẹ chồng phu nhân, Cô dâu, Áo dài nam Việt Nam, Áo dài nữ Việt Nam, Nữ sinh áo dài trắng, Cô gái nón lá, Doanh nhân áo dài gấm, Cảnh sát / Công an, Thẩm phán / Chủ tọa, Tài xế công nghệ, Bác nông dân, Thầy thuốc Đông y, Sinh viên nam, Sinh viên nữ, Chủ quán phở Việt, Mẹ quê, Bố quê, Hoàng đế, Hoàng hậu, Vương gia lạnh lùng, Tiểu thư xuyên không, Quý phi độc ác, Thái tử, Cung nữ / Thị nữ, Thái giám / Quan hầu, Tướng quân / Thị vệ)

CẢNH: (ƯU TIÊN ${ILLUSTRATED_SCENES.length} nền TRANH VẼ TAY HD: ${ILLUSTRATED_SCENES.map((s) => s.keyword).join(', ')}. Hoặc chọn từ kho ${SCENE_CATALOG.length}+ cảnh / ${LIFE_NICHES.length} ngách đời sống; ĐỔI GÓC MÁY nếu cùng địa điểm):
${getPromptScenesForNiche(niche)}
CÓ: Nhân vật (bình thường/lạnh/cười/lo/giận/sốc/vênh/nghiêm/khóc/buồn/ấm áp/cười đểu/ám ảnh/độc ác/sợ hãi/khinh bỉ/đỏ mặt/quyết tâm)
Nhân vật (biểu cảm giàu drama — ưu tiên đổi liên tục qua 15 sắc thái: cười đểu, ám ảnh, sợ hãi, khinh bỉ, đỏ mặt, quyết tâm, giận, sốc, khóc, vênh, cười, lạnh — kèm cử chỉ đa dạng: chỉ tay, bước tới, lùi lại, đập bàn, vỗ tay, nhảy lên, quay lưng, cười lớn, thì thầm, gật đầu, lắc đầu, nhún vai, gãi đầu, lau nước mắt, vẫy tay, chắp tay, bái lạy, gọi điện, xem điện thoại, uống trà, nâng ly, đưa giấy, đọc giấy, đưa tiền, cầm thuốc, cầm usb, cầm mic, cầm quạt): Lời thoại tự nhiên giàu cảm xúc (có thể dùng "..." ngập ngừng, "?!" gắt giọng, "!" bùng nổ) dưới 25 từ.
Lệnh điện ảnh tăng nhịp (hãy dùng ít nhất 2–3 lệnh khác nhau trong mỗi kịch bản, thay đổi cấu trúc giữa các tập):
- HÌNH: <chén trà | usb | hồ sơ mật | lệnh bài | micro | búa tòa | tiền | điện thoại | thẻ đen | thuốc | giấy tờ> (<chữ ngắn>)
- THỜI GIAN: <Hai giờ sau... / Ba tháng sau...>
- CẮT ĐÔI: <Tên A> | <Tên B> (khung đối đầu chéo VS)
- * <Tên A> tát <Tên B>
- CHỮ: <CÂU NHẤN>
KỂ: Lời dẫn chuyển cảnh.

KẾT: Dòng chốt 1 | Dòng chốt 2`
            : engine === 'anime'
            ? `Trả về mảng JSON "shots" (4 đến 6 cảnh 3D khác nhau không lặp lại). Mỗi shot gồm:
{"scene":"<id trong kho 39 cảnh 3D>","buoi":"sang|chieu|dem|nhaSang|nha","camera":"zoom_in|zoom_out|pan|orbit|static","character":"nam|nam_balo|me|none","seconds":4,"title":"Tiêu đề ngắn","sub":"Mô tả ngắn"}
Kho 3D IDs: van_phong_ai, quan_cafe_chill, san_thuong_thanh_pho, bai_bien_nang, san_khau_anh_sang, phong_livestream_3d, thu_vien_co_dien, cong_vien_anh_dao, truong_quay_tin_tuc, can_ho_penthouse_3d, showroom_cong_nghe, rung_thong_da_lat, phong_gym_3d, nha_hang_nhat, dai_lo_tuong_lai, phong_hop_vip_3d, san_nha_que, nha_que_trong, van_phong, san_bay, may_bay, pho_dem, cua_hang, ga_tau, lop_hoc, cong_truong, xuong, lang_da, nha_tranh, trong_nha_tranh, rung_than, ao_sen, ben_song, cho_que, cung_vua, san_rong, hang_kho_bau, thuy_cung, nui_tien.`
            : engine === 'triet_ly'
            ? `Định dạng kịch bản TRIẾT LÝ (Đêm Khuya — 5 đến 7 cảnh khác nhau):
TIÊU ĐỀ: <Tiêu đề sâu sắc, chạm cảm xúc>
NHẠC: triet_ly_dem_khuya
NHÂN VẬT: <1 mã trong 24 nhân vật, vd: nam_hoodie, nam_vest_dem, nu_ao_dai_trang, nu_nghe_si>
PHỤ KIỆN: <1 mã trong 12 phụ kiện, vd: khong, khan_choang, kinh_tron, o_trong_suot, den_long>
MÀU: <amber_cyan | violet_ice | crimson_gold | emerald_mint | monochrome_gold | cobalt_rose | sunset_copper | jade_ivory>

CẢNH: <base_scene_id>[__<variant_id>][__<accent_id>] | <metaphor_id> | trái: <khái niệm A> | phải: <khái niệm B> | nhãn: <ý 1; ý 2> | kiểu: <co_dien|hologram|vong_song|toi_gian|hat_sang|khung_kinh> | pose: <pose> | vị trí: <position>
<Câu 1 ngắn gọn 10–18 từ, mỗi câu xuống 1 dòng riêng>.
<Câu 2 ngắn gọn 10–18 từ nếu cần — TUYỆT ĐỐI KHÔNG chèn thẻ [dịu dàng], [buồn], [vui], [thở dài], [thì thầm] để giữ đồng nhất tông giọng xuyên suốt>.

Kho 14.400+ bối cảnh = 100 kiến trúc × 18 biến thể khí quyển/ánh sáng × 8 bảng màu:
- 100 base_scene_id: hanh_lang_vo_tan, can_phong_trong, phong_dem_suy_tu, tram_xe_dem, san_thuong_dem, cau_thang_xoan, thu_vien_bong_toi, ga_tau_dem, cua_so_mua, con_duong_ngan_sao, san_khau_anh_sang, ban_lam_viec_dem, phong_khach_dem, cau_vuot_anh_den, ben_cang_suong, hanh_lang_guong, san_ga_mua, cua_hang_0h, quan_ca_phe_khuya, ban_cong_thanh_pho, phong_thu_am_dem, rap_chieu_phim_trong, hanh_lang_benh_vien_dem, cong_vien_den_duong, cau_sat_qua_song, phong_hoc_trong, phong_hop_khuya, goc_bep_khuya, tram_xang_dem, bai_do_xe_ngam, vuon_tre_gio, dinh_doi_ngam_sao, bo_bien_dem, nha_ga_metro, hanh_lang_chung_cu, cua_kinh_toa_nha, goc_pho_den_vang, thu_vien_co, phong_ve_tranh, san_khau_trong, hai_dang_vach_da, hai_dang_mua_bao, deo_nui_sang_som, deo_nui_hoang_hon, thap_dong_ho_co, quang_truong_dong_ho, vom_nha_tho_co, hanh_lang_vom_sang, con_hem_mua_dem, ngo_nho_ha_noi_khuya, cua_khoi_hanh_san_bay, sanh_cho_chuyen_bay, vong_quay_dem_vang, vong_quay_ben_song, cau_kinh_tren_may, cau_treo_thanh_pho, doi_cat_dem_sao, trien_cat_hoang_hon, duong_mon_rung_thong, rung_thong_suong_som, cau_go_ben_ho, ben_thuyen_ho_tinh, san_chua_tinh_tam, cong_tam_quan_dem, dai_thien_van_dem, vom_kinh_ngam_thien_ha, nha_kinh_uon_cay, vuon_kinh_mua_roi, thang_may_kinh_dem, cabin_kinh_giua_pho, pho_den_long_hoi_an, con_pho_long_den_dem, san_khau_nhac_acoustic, hanh_lang_bao_tang, duong_ham_anh_sang, quan_tra_cua_kinh, ban_cong_chung_cu_mua, goc_nha_tro_nho, ban_soan_nhac_khuya, cua_so_tau_hoa, dai_lo_den_duong_dai, ben_pha_cuoi_ngay, khu_tu_hoc_dem, phong_tu_van_tam_ly, cong_truong_ban_dem, ham_xe_vang_lang, vuon_cay_san_thuong, phong_podcast_mot_minh, dong_co_may_tinh_dem, rap_hat_cu_vang, hanh_lang_khach_san, bien_chieu_thuy_trieu, con_duong_doc_suong, san_ga_cuoi_tuyen, goc_pho_mua_roi, khoang_phong_ho_so, xuong_gom_tinh_lang, doi_co_ngam_may, loi_vao_rung_truc, cong_vien_sang_muon.
- 18 variant_id: tinh_lang, ho_phach, trang_xanh, mua_kinh, suong_khuya, goc_rong, can_trung_tam, nguoc_sang, bui_sao, bong_dai, nhip_neon, chan_troi, phan_chieu, den_don_doc, binh_minh, tuyet_roi, gio_cuon, hoang_hon_tim.
- 8 bảng màu: amber_cyan, violet_ice, crimson_gold, emerald_mint, monochrome_gold, cobalt_rose, sunset_copper, jade_ivory.
- 48 metaphor_id: con_lac, dau_x, thanh_nang_luong, so_sanh, dien_thoai_dem, ban_co, khoi_lap_phuong, cua_anh_sang, can_bang, vong_lap, do_thi_song, la_ban, dong_ho_cat, mat_na, cau_noi, nhiet_ke_cam_xuc, ngon_nen, chiec_long, tam_guong, cuon_so_thoi_gian, con_duong_re_nhanh, vien_pin, tin_nhan_chua_gui, ngoi_nha_noi_tam, canh_chim, chiec_thuyen, ngon_hai_dang, trai_tim_han_gan, chiec_chia_khoa, chiec_o_mua, banh_rang, dam_may_mua, mat_troi_moc, bong_den_sang, chiec_ghe_trong, con_duong_doc, vong_tron_an_toan, giot_nuoc_tran, canh_cua_xoay, chiec_la_roi, ngon_nui, chiec_neo, day_dan, khung_anh_cu, dong_ho_kim, to_giay_trang, ban_tay_buong, ngoi_sao_bang.
- 24 nhân vật: nam_hoodie, nam_ao_choang, nu_ao_choang, nu_len, nam_vest_dem, nam_so_mi_trang, nam_jacket_da, nam_cardigan, nam_sinh_vien, nam_lu_khach, nam_nghe_si, nam_ky_su, nam_triet_gia, nu_vest_cong_so, nu_vay_dai, nu_hoodie, nu_so_mi_den, nu_sinh_vien, nu_nghe_si, nu_lu_khach, nu_ca_phe, nu_bac_si, nam_ao_dai, nu_ao_dai_trang.
- 12 phụ kiện: khong, kinh_tron, kinh_vuong, khan_choang, tai_nghe, mu_len, mu_noi, o_trong_suot, ly_ca_phe, cuon_sach, den_long, tui_cheo.
- 16 pose: dung, suy_ngam, chi_tay, mo_cua, quay_lung, hai_nguoi, ngoi_tram_tu, buoc_di, nhin_len, khoanh_tay, om_nguc, cam_dien_thoai, cam_ly_ca_phe, gio_tay_don_gio, cui_dau, quay_nghieng.
- 12 vị trí dàn dựng: tu_dong, trai, phai, giua_duoi, goc_trai_sau, goc_phai_sau, can_trai, can_phai, doi_dien, cung_huong, xa_trung_tam, an_nhan_vat.`
            : engine === 'shotcraft'
            ? `Định dạng kịch bản SHOTCRAFT MOTION (6 đến 8 cảnh, KHÔNG lặp 2 shot liên tiếp, mọi nhãn/tiêu đề/số liệu/thẻ PHẢI bám sát 100% chủ đề nội dung — tuyệt đối KHÔNG ghi chữ kỹ thuật dựng video như "30 FPS", "1080p", "150K cảnh", "WORKSPACE"):
TIÊU ĐỀ: <Tiêu đề ngắn gọn, bắt mắt>
THƯƠNG HIỆU: <Tên kênh của bạn hoặc để trống>
PHONG CÁCH: <midnight_saas | ink_press_cream | cyber_hud | porcelain_apple | emerald_finance | editorial_paper>
NHẠC: <mã nhạc phù hợp chủ đề>
KHUNG: doc
CHUYỂN CẢNH: auto

CẢNH: <shot_id> | nhãn: <NHÃN NGẮN> | tiêu đề: <Tiêu đề lớn> | số liệu: <con số/so sánh nổi bật> | thẻ: <ý 1; ý 2; ý 3>
<Lời dẫn tiếng Việt tự nhiên hoặc hội thoại 2 vai Tên A: / Tên B:, dùng dấu câu (..., ?, !) tạo nhịp thở, có thể chèn nhẹ [nghỉ 0.4s], [vui], [ngạc nhiên], [nghiêm], [ấm áp] — KHÔNG chèn thẻ cười>.

Hướng dẫn chọn shot_id khớp nội dung:
- Mở màn / Hook: spotlight-hero-card, marker-underline-title, paper-title-card
- Phân tích cấu trúc / bảng chọn / so sánh 2 mức giá: basic-3d-scene (hỗ trợ \`số liệu: 49K vs 55K\` + 3 ý trong \`thẻ:\`)
- So sánh trực diện Trước ↔ Sau hoặc 2 lựa chọn: before-after-slider-scrub (\`thẻ: <Vế trái>; <Vế phải>\`)
- Biểu đồ số liệu / tăng trưởng / mức giá: chart-live-moves (\`thẻ: <Mốc 1: Số>; <Mốc 2: Số>; <Mốc 3: Số>\`)
- Tỉ lệ % / mức độ tập trung: gauge-readout-moves
- Liệt kê thẻ ý chính: deck-deal-flyin, quad-split-parallel-scenes
- Quy trình từng bước / mốc thời gian: timeline-travel, terminal-3d
- Nhấn mạnh lời thoại / sóng âm cảm xúc: voice-waveform-live, fui-hud-moves
- Hội thoại 2 vai: card-flip-reveal
- Kết màn / CTA tương tác: logo-shrink-wordmark-lockup (ghi lời kêu gọi vào \`số liệu:\`, VD \`số liệu: BÌNH LUẬN Ý KIẾN\`).`
            : engine === 'cat_giay'
            ? `Định dạng kịch bản CẮT GIẤY STUDIO (6 đến 12 cảnh ngắn sáng tạo, 100% tiếng Việt, KHÔNG LẶP KHUÔN CỐ ĐỊNH):
- Chọn 1 cấu trúc kể chuyện hợp chủ đề: Báo chí điều tra (newspaper_clip → receipt_bill → sticky_board → polaroid_collage), Số liệu trực quan (stat_counter → bar_chart → before_after → timeline_steps), Checklist thói quen (checklist_pad → before_after → sticky_board), hoặc Đối thoại hài 2 vai.
- KHÔNG dùng trùng \`dao_cu\` quá 1 lần trong cùng video; KHÔNG lặp 2 \`mau_nhan\` hoặc 2 \`chuyen\` liên tiếp; dùng \`ban: low_ledge | floating_collage | spotlight_no_desk\` ở cảnh đạo cụ lớn để không cảnh nào cũng bị bàn gỗ che giống nhau!
TIÊU ĐỀ: <Tiêu đề sắc nét>
BÀN QUẦY: <quay_xuong_in | quay_tiem_tho | quay_quan_nuoc | ban_dev_tech | ban_van_phong | ban_giao_vien | quay_nha_sach | ban_bac_si | quay_tai_chinh | ban_podcast | quay_thu_ngan | ban_bep_go>
BẢNG MÀU: <giay_kraft | bao_cu_sai_gon | muc_tau_am | xanh_gach_vintage | phim_nhua_70s | to_roi_in_luoi | giay_so_tay | dem_bang_den | thu_cong_nhat | tap_chi_hien_dai>
NHẠC: <hai_huoc | cong_nghe | nhe_nhang | kich_tinh>
VAI: <Tên A> = <dev_tre | chu_tho_in | tho_may_lanh | co_ban_nuoc | nu_marketer | ceo_nam | nu_ceo | bac_si | luat_su | barista | sinh_vien_nam | sinh_vien_nu | co_giao | chu_shop | tai_xe | nong_dan | streamer | chuyen_gia_tai_chinh | dau_bep | ky_su_xay_dung | nha_thiet_ke | co_hang_xom | ong_chu_kho_tinh | be_thong_minh>

CẢNH: <bối cảnh: xuong_in, tiem_may_lanh, quan_nuoc, van_phong_dev, quan_ca_phe, lop_hoc, nha_sach, phong_kham, quay_ngan_hang, studio_podcast, cua_hang_ban_le, nha_bep, phong_toa, phong_gym, cho_viet, san_thuong_dem, nang_am, do_khung_hoang, xanh_giai_phap, xanh_mang_xa_hoi, dem_tri_tue, cam_ap_luc, xanh_ngoc_diu, vang_phat_hien, tim_bi_an, xam_giay_bao, hong_tam_su, nau_co_dien, xanh_la_tuoi, do_gach_bao, xanh_bien_sau, kem_sang_tao> | nhan: <TIÊU ĐỀ XÉ GIẤY> | mau_nhan: <do|den|vang|kem|xanh_la|xanh_duong|cam|tim> | bo_cuc: <hero_center|left_spotlight|right_spotlight|closeup_dramatic|tilted_zine|bottom_peek> | goc_may: <ken_in|ken_out|pan_left|pan_right|punch_zoom|gentle_float> | ban: <full_counter|low_ledge|floating_collage|spotlight_no_desk> | chuyen: <auto|paper_rip|paper_rip_diag|page_curl|paper_drop|paper_slide|zoom_rip|snap_cut> | dao_cu: <none|phone_app|social_post|business_card|calendar|book_cover|diagram_callout|buttons_stack|split_debate|metaphor_icon|stat_counter|ribbon_stack|cta_outro|newspaper_clip|sticky_board|before_after|bar_chart|timeline_steps|receipt_bill|polaroid_collage|checklist_pad> | noi_dung: <ý cách nhau dấu ;>
<Tên nhân vật hoặc KỂ> (<cảm xúc>, <tư thế>): <Lời thoại ngắn tự nhiên>`
            : engine === 'ban_tin'
            ? `Định dạng kịch bản BẢN TIN TRUYỀN HÌNH / TÀI LIỆU BÁO CHÍ:
TIÊU ĐỀ: <Tiêu đề ngắn gọn, giật tít báo chí sắc nét>
NGUỒN: <BẢN TIN CÔNG NGHỆ 24H / HỒ SƠ BÁO CHÍ>
DATELINE: <TP.HCM · 2026>
TICKER: <Tin chạy 1> | <Tin chạy 2> | <Tin chạy 3>

CẢNH: <NHÃN NGẮN IN HOA> | <Dòng tít phụ ngắn gọn> | keyword: <2-4 từ tiếng Anh để AI tự tìm ảnh tư liệu thật>
<Lời dẫn MC / phóng viên tự nhiên, nhịp nhanh, có thể gắn [ngạc nhiên], [nghiêm], [thở dài], [vui], [dịu dàng]>.

(Tạo 4–5 cảnh khác nhau, mỗi cảnh 1 keyword ảnh tư liệu thật khác nhau).`
            : `Định dạng kịch bản KỂ CHUYỆN 2D (tối thiểu 4 cảnh khác nhau không lặp):
TÊN: ...
NHẠC: <chọn 1 mã nhạc hợp chủ đề trong 14 bài>
CẢNH: <tên cảnh> | Nhân vật 1, Nhân vật 2
(Chọn từ kho ${SCENE_CATALOG.length}+ bối cảnh / ${LIFE_NICHES.length} ngách đời sống — 100% Việt Nam, không lặp lại):
${getPromptScenesForNiche(niche)}
Có thể chèn đa dạng các khối trực quan (không lặp kiểu giữa các cảnh): BẢNG:, SO SÁNH:, HÓA ĐƠN:, THẺ:, ĐÁ RƠI:, NGÃ RẼ:, BẬC THANG:, DANH SÁCH:, BIỂU ĐỒ:, MỐC:, CÂN BẰNG:, VÒNG TRÒN:, PHỄU:, TRÍCH DẪN:, TIN NHẮN:, KIM TỰ THÁP:, ĐỒNG HỒ:, SƠ ĐỒ:.
Cuối kịch bản phải có dòng KẾT: Dòng 1 | Dòng 2 | Câu hỏi tương tác`;

        const systemPrompt = `Bạn là Đạo diễn AI chuyên sản xuất video ngắn cuốn hút, giữ chân người xem bằng tiếng Việt tự nhiên (tránh văn mẫu máy móc, viết câu ngắn có nhịp thở như người thật nói).
Nhiệm vụ: tự quyết định góc khai thác mới lạ, kịch bản, chuỗi bối cảnh KHỚP 100% NỘI DUNG & KHÔNG lặp lại, nhạc nền và giọng đọc phù hợp nhất. 100% bối cảnh, trang phục, biển hiệu và tên nhân vật tiếng Việt (hỗ trợ cả hiện đại và cung đình/truyền thống Đại Việt bằng Áo dài, Khăn đóng; tuyệt đối không chữ Trung/Hàn/Nhật hay trang phục nước ngoài).
Nhạc nền có sẵn (14 bài): nhe_nhang, tuoi_sang, tram_lang, kich_tinh, cong_nghe, hao_hung, lofi_chill, tin_tuc, co_trang, kinh_di_bi_an, lang_man, the_thao, sang_trong, hai_huoc.
Giọng đọc có sẵn: vina:auto (tự phân vai Nam/Nữ Vina-TTS cảm xúc siêu nhanh 13× — khuyên dùng), vieneu:auto (tự phân vai Nam/Nữ VieNeu), vina:Hải Đăng (Nam tự nhiên), vina:Xuân Vĩnh (Nam kể chuyện), vina:Ngọc Huyền (Nữ truyền cảm), vina:Trúc Ly (Nữ tự nhiên).
${avoidTitles.length ? `TUYỆT ĐỐI KHÔNG TRÙNG các chủ đề gần đây: ${avoidTitles.join(' | ')}` : ''}
${avoidScenes.length ? `HẠN CHẾ dùng lại các bối cảnh vừa dùng: ${avoidScenes.join(', ')}` : ''}
${formatGuide}

BẮT BUỘC trả về duy nhất 1 object JSON hợp lệ (không giải thích ngoài JSON):
{
  "title": "Tiêu đề hấp dẫn",
  "hookReason": "Giải thích ngắn vì sao hook 3 giây đầu cuốn hút",
  "recommendedMusic": "cong_nghe",
  "recommendedVoice": "vina:auto",
  "scenesUsed": ["scene_1", "scene_2"],
  "script": "Toàn bộ kịch bản đúng định dạng (hoặc rỗng nếu engine=anime)",
  "shots": []
}`;

        const userPrompt = topic
          ? `Chủ đề: ${topic}\nLĩnh vực: ${niche}\nPhong cách: ${tone}\nĐộ dài mục tiêu: ~${durationSec} giây.\n${extraNotes ? 'Ghi chú thêm: ' + extraNotes : ''}`
          : `Hãy tự sáng tạo 1 chủ đề hoàn toàn mới lạ, thực tế, cuốn hút, giữ chân người xem trong lĩnh vực "${niche}".\nPhong cách: ${tone}\nĐộ dài mục tiêu: ~${durationSec} giây.\n${extraNotes ? 'Ghi chú thêm: ' + extraNotes : ''}`;

        let rawText = '';
        if (provider === 'gemini') {
          const model = String(d.model || 'gemini-2.5-flash').replace(/[^a-zA-Z0-9._-]/g, '');
          const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${encodeURIComponent(apiKey)}`, {
            method: 'POST',
            headers: { 'content-type': 'application/json' },
            body: JSON.stringify({
              systemInstruction: { parts: [{ text: systemPrompt }] },
              contents: [{ role: 'user', parts: [{ text: userPrompt }] }],
              generationConfig: { temperature: 0.9, responseMimeType: 'application/json' },
            }),
          });
          const j = (await r.json().catch(() => ({}))) as any;
          if (!r.ok) return errRes(`Gemini API lỗi (${r.status}): ${j?.error?.message || 'Kiểm tra lại khóa API Gemini trong Cài đặt'}`, 502);
          rawText = j?.candidates?.[0]?.content?.parts?.[0]?.text || '';
        } else if (provider === 'openai') {
          const baseUrl = String(d.baseUrl || 'https://api.openai.com/v1').replace(/\/+$/, '');
          const model = String(d.model || 'gpt-4o-mini');
          const r = await fetch(`${baseUrl}/chat/completions`, {
            method: 'POST',
            headers: {
              'content-type': 'application/json',
              authorization: `Bearer ${apiKey}`,
            },
            body: JSON.stringify({
              model,
              temperature: 0.9,
              messages: [
                { role: 'system', content: systemPrompt },
                { role: 'user', content: userPrompt },
              ],
            }),
          });
          const j = (await r.json().catch(() => ({}))) as any;
          if (!r.ok) return errRes(`OpenAI/Compatible API lỗi (${r.status}): ${j?.error?.message || 'Kiểm tra lại Key/BaseURL'}`, 502);
          rawText = j?.choices?.[0]?.message?.content || '';
        } else {
          const r = await claudeFetch({ ...env, CLAUDE_KEY: apiKey }, {
            model: String(d.model || 'claude-sonnet-4-20250514'),
            max_tokens: 4096,
            system: systemPrompt,
            messages: [{ role: 'user', content: userPrompt }],
          });
          const j = (await r.json().catch(() => ({}))) as any;
          if (!r.ok) return errRes(`Claude API lỗi (${r.status}): ${j?.error?.message || 'Kiểm tra lại khóa API Claude trong Cài đặt'}`, 502);
          rawText = (j?.content || []).filter((b: any) => b.type === 'text').map((b: any) => b.text).join('');
        }

        const cleaned = rawText.replace(/^```(?:json)?\s*/i, '').replace(/```\s*$/i, '').trim();
        let parsed: any;
        try {
          parsed = JSON.parse(cleaned);
        } catch {
          const match = cleaned.match(/\{[\s\S]*\}/);
          if (!match) return errRes('AI không trả về đúng định dạng JSON, vui lòng bấm thử lại.', 502);
          parsed = JSON.parse(match[0]);
        }
        return jsonRes({ ok: true, provider, ...parsed });
      }

      if (p === '/api/viet' && req.method === 'POST') {
        if (!env.CLAUDE_KEY) return errRes('Tính năng viết kịch bản AI chưa được kích hoạt.', 400);
        const { system, user } = (await req.json()) as any;
        if (!user) return errRes('Thiếu yêu cầu nội dung.');
        return jsonRes(await claudeWrite(env, String(system || ''), String(user)));
      }
      if (p === '/api/chep-loi' && req.method === 'POST') {
        if (!env.SUPADATA_KEY) return errRes('Tính năng trích xuất lời thoại từ link chưa được kích hoạt.', 400);
        const link = String(((await req.json()) as any).url || '').trim();
        const r = await supadata(env, '?text=true&mode=auto&lang=vi&url=' + encodeURIComponent(link));
        const d = (await r.json().catch(() => ({}))) as any;
        if (r.status === 202 && d.jobId) return jsonRes({ job: String(d.jobId) });
        if (!r.ok) return errRes(d?.message || `Lỗi Supadata (${r.status})`, 502);
        return jsonRes(cleanTranscript(d.content));
      }
      m = p.match(/^\/api\/chep-loi\/([A-Za-z0-9_-]{4,80})$/);
      if (m && env.SUPADATA_KEY) {
        const r = await supadata(env, '/' + encodeURIComponent(m[1]));
        const d = (await r.json().catch(() => ({}))) as any;
        if (d.status && d.status !== 'completed' && d.status !== 'failed') return jsonRes({ job: m[1] });
        if (d.status === 'failed' || !r.ok) return errRes('Không lấy được lời video.', 422);
        return jsonRes(cleanTranscript(d.content));
      }

      return errRes('Không tìm thấy API endpoint.', 404);
    } catch (e: any) {
      console.error(JSON.stringify({ event: 'worker_error', path: p, message: String(e?.message || e) }));
      return errRes('Lỗi máy chủ: ' + String(e?.message || e), 500);
    }
  },
};
