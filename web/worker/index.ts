// AI Video Studio Pro — Cloudflare Workers API Backend (100% self-contained)
// Serves React + Ant Design SPA via Workers Static Assets and dispatches renders to Letankim/video-generate-ai.

import { getPromptScenesForNiche, LIFE_NICHES, SCENE_CATALOG } from '../src/data/sceneCatalog';
import { ILLUSTRATED_SCENES } from '../src/data/illustratedScenes';

export interface Env {
  REPO: string;
  STUDIO_NAME?: string;
  GH_TOKEN?: string;
  APP_PASSWORD?: string;
  CLAUDE_KEY?: string;
  GEMINI_KEY?: string;
  OPENAI_KEY?: string;
  SUPADATA_KEY?: string;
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
const WF_VOICE = 'nghe-thu.yml';
const KEEP_DAYS = 7;

const enc = new TextEncoder();

async function sha256(s: string): Promise<string> {
  const d = await crypto.subtle.digest('SHA-256', enc.encode(s));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

function jsonRes(data: unknown, status = 200, extra: Record<string, string> = {}): Response {
  return new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...extra },
  });
}

const errRes = (msg: string, status = 400) => jsonRes({ error: msg }, status);

function cookieVal(req: Request, name: string): string | null {
  const m = (req.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + name + '=([^;]+)'));
  return m ? m[1] : null;
}

async function isAuthed(req: Request, env: Env): Promise<boolean> {
  if (!env.APP_PASSWORD) return false;
  return cookieVal(req, 'aivs') === (await sha256(env.APP_PASSWORD + '|aivideostudio'));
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

async function listReleases(env: Env, url: URL, prefix: string, extra: (i: any) => Record<string, unknown>) {
  const all = url.searchParams.get('het') === '1';
  const cutoff = Date.now() - KEEP_DAYS * 864e5;
  const items: any[] = [];
  let hidden = 0;
  for (let page = 1; page <= (all ? 5 : 1); page++) {
    const rels = (await ghJson<any[]>(env, `/releases?per_page=100&page=${page}`)) || [];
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
    if (rels.length < 100) break;
  }
  items.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
  return { items, an: hidden };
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
  const rel = await ghJson<any>(env, `/releases/tags/${prefix}-${id}`);
  if (rel) {
    await gh(env, `/releases/${rel.id}`, { method: 'DELETE' });
    await gh(env, `/git/refs/tags/${prefix}-${id}`, { method: 'DELETE' });
  }
}

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const url = new URL(req.url);
    const p = url.pathname;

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

    // Auth endpoints (public)
    if (p === '/api/me' && req.method === 'GET') {
      return jsonRes({
        authed: await isAuthed(req, env),
        configured: !!env.APP_PASSWORD && !!env.GH_TOKEN,
        hasPassword: !!env.APP_PASSWORD,
        hasGitHub: !!env.GH_TOKEN,
        repo: env.REPO,
        studioName: env.STUDIO_NAME || 'AI Video Studio Pro',
        capabilities: {
          ai: !!(env.CLAUDE_KEY || env.GEMINI_KEY || env.OPENAI_KEY),
          claude: !!env.CLAUDE_KEY,
          gemini: !!env.GEMINI_KEY,
          openai: !!env.OPENAI_KEY,
          link: !!env.SUPADATA_KEY,
        },
      });
    }
    if (p === '/api/login' && req.method === 'POST') {
      const { pw } = (await req.json().catch(() => ({}))) as { pw?: string };
      if (!env.APP_PASSWORD) return errRes('Chưa cấu hình Secret APP_PASSWORD trên Cloudflare Worker.', 503);
      if (pw !== env.APP_PASSWORD) return errRes('Mật khẩu không đúng.', 401);
      const token = await sha256(env.APP_PASSWORD + '|aivideostudio');
      const secure = url.protocol === 'https:' ? '; Secure' : '';
      return jsonRes({ ok: true }, 200, {
        'set-cookie': `aivs=${token}; Path=/; Max-Age=31536000; HttpOnly${secure}; SameSite=Lax`,
      });
    }
    if (p === '/api/logout' && req.method === 'POST') {
      return jsonRes({ ok: true }, 200, {
        'set-cookie': 'aivs=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax',
      });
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
      p.startsWith('/anime/') ||
      p.startsWith('/img/') ||
      p.startsWith('/a/');

    if (!isProtected) {
      return env.ASSETS.fetch(req);
    }

    if (!(await isAuthed(req, env))) {
      return errRes('Vui lòng đăng nhập để sử dụng Studio.', 401);
    }

    try {
      // ---------- GITHUB DIAGNOSTICS ----------
      if (p === '/api/gh-check' && req.method === 'GET') {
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
        const data = await ghJson<any>(env, '/actions/runs?per_page=25');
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
            } else if (path.endsWith('nghe-thu.yml')) {
              engine = 'nghe_thu';
              jobId = 'giong-mau';
            }
            if (!engine) return null;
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
        if (action === 'cancel') {
          const r = await gh(env, `/actions/runs/${runId}/cancel`, { method: 'POST' });
          if (!r.ok && r.status !== 202 && r.status !== 409) {
            return ghDispatchError(r, `actions/runs/${runId}/cancel`);
          }
          return jsonRes({ ok: true });
        }
        const run = await ghJson<any>(env, `/actions/runs/${runId}`);
        if (!run) return errRes('Không tìm thấy tác vụ cần thử lại.', 404);
        const path = String(run.path || '');
        const title = String(run.display_title || run.name || '');
        let prefix = '';
        let wf = '';
        let jobId = '';
        if (path.endsWith('render.yml')) {
          prefix = 'job'; wf = WF_WHITEBOARD; jobId = title.replace(/^job\s+/i, '').trim();
        } else if (path.endsWith('ke-chuyen.yml')) {
          prefix = 'kc'; wf = WF_STORY; jobId = title.replace(/^kc\s+/i, '').trim();
        } else if (path.endsWith('kich-tinh.yml')) {
          prefix = 'kt'; wf = WF_DRAMA; jobId = title.replace(/^kt\s+/i, '').trim();
        } else if (path.endsWith('anime.yml')) {
          prefix = 'an'; wf = WF_ANIME; jobId = title.replace(/^an\s+/i, '').trim();
        } else if (path.endsWith('ban-tin.yml')) {
          prefix = 'bt'; wf = WF_NEWS; jobId = title.replace(/^bt\s+/i, '').trim();
        } else if (path.endsWith('nghe-thu.yml')) {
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
            const dr = await gh(env, `/actions/workflows/${wf}/dispatches`, {
              method: 'POST',
              body: JSON.stringify({ ref: 'main', inputs: { job_id: jobId, job: JSON.stringify(savedJob) } }),
            });
            if (!dr.ok) return ghDispatchError(dr, wf);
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
        const rr = await gh(env, `/actions/runs/${runId}/rerun`, { method: 'POST' });
        if (!rr.ok && rr.status !== 201 && rr.status !== 202) {
          return ghDispatchError(rr, `actions/runs/${runId}/rerun`);
        }
        return jsonRes({ ok: true, mode: 'rerun', jobId });
      }

      // ---------- WHITEBOARD ENGINE ----------
      if (p === '/api/tao' && req.method === 'POST') {
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const job = JSON.stringify({
          id,
          script,
          voice: d.voice || 'vina:auto:nam',
          phone: String(d.phone || '').slice(0, 60),
          brand: String(d.brand || env.STUDIO_NAME || 'AI VIDEO STUDIO PRO').slice(0, 40),
          cta: d.cta !== false,
          nhac: String(d.nhac ?? 'nhe_nhang').replace(/[^a-z0-9_]/g, '').slice(0, 50) || 'tat',
          nhac_vol: Math.max(0, Math.min(100, Number(d.nhac_vol ?? 50) || 0)),
          toc_do: Math.max(0.8, Math.min(1.3, Number(d.toc_do ?? 1.0) || 1.0)),
          tu_nhien: d.tu_nhien !== false,
          mau: d.mau === 'it' ? 'it' : 'het',
          paper_style: ['paper', 'whiteboard', 'kraft', 'notebook', 'chalkboard', 'sketch_cream'].includes(d.paper_style) ? d.paper_style : 'paper',
          template_id: ['classic_whiteboard', 'creative/sketch-cards-explainer', 'creative/editorial-mindmap', 'creative/dark-chalk-explainer'].includes(d.template_id) ? d.template_id : 'classic_whiteboard',
          painter_mode: d.painter_mode === 'classic' ? 'classic' : 'vp3stage',
          look: ['studio_paint', 'warm_cinema', 'noir_thriller', 'clean_broadcast'].includes(d.look) ? d.look : 'studio_paint',
          transition: ['auto', 'paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus'].includes(d.transition) ? d.transition : 'auto',
          sub_style: ['cinema_pill', 'highlighter', 'clean_stroke'].includes(d.sub_style) ? d.sub_style : 'cinema_pill',
          studio_fx: d.studio_fx !== false,
          show_brand: d.show_brand !== false,
        });
        const r = await gh(env, `/actions/workflows/${WF_WHITEBOARD}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_WHITEBOARD);
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/trangthai\/([a-z0-9]+)$/);
      if (m) return jsonRes(await jobStatus(env, m[1], 'job', WF_WHITEBOARD));
      m = p.match(/^\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'job');
      if (p === '/api/ds') return jsonRes(await listReleases(env, url, 'job-', () => ({ engine: 'vetay' })));
      if (p === '/api/xoa' && req.method === 'POST') {
        await deleteRelease(env, 'job', ((await req.json()) as any).id);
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
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản quá ngắn.');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const job = JSON.stringify({
          id,
          script,
          nhac: String(d.nhac || 'nhe_nhang').replace(/[^a-z0-9_]/g, '').slice(0, 50),
          nhac_vol: Math.max(0, Math.min(100, Number(d.nhac_vol ?? 50) || 0)),
          voice_engine: d.voice_engine === 'edge' || String(d.voice || '').startsWith('edge:') ? 'edge' : d.voice_engine === 'vina' || String(d.voice || '').startsWith('vina:') ? 'vina' : 'vieneu',
          voice: String(d.voice || '').slice(0, 80),
          toc_do: Math.max(0.8, Math.min(1.3, Number(d.toc_do ?? 1.0) || 1.0)),
          look: ['studio_paint', 'warm_cinema', 'noir_thriller', 'clean_broadcast'].includes(d.look) ? d.look : 'studio_paint',
          transition: ['auto', 'paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus'].includes(d.transition) ? d.transition : 'auto',
          sub_style: ['cinema_pill', 'highlighter', 'clean_stroke'].includes(d.sub_style) ? d.sub_style : 'cinema_pill',
          studio_fx: d.studio_fx !== false,
          show_brand: d.show_brand !== false,
          kenh: d.show_brand === false ? '' : String(d.kenh ?? env.STUDIO_NAME ?? 'AI Video Studio').slice(0, 60),
          ghichu: d.show_brand === false ? '' : String(d.ghichu ?? '').slice(0, 80),
          che: ['yt', 'doi', 'sankhau', 'phim', 'duhoc'].includes(d.che) ? d.che : 'yt',
          khung: ['doc', 'ngang', 'ca_hai'].includes(d.khung) ? d.khung : 'doc',
          bia: d.bia ? { k: Number(d.bia.k) || 0, d1: String(d.bia.d1 ?? '').slice(0, 60), d2: String(d.bia.d2 ?? '').slice(0, 60) } : undefined,
        });
        const r = await gh(env, `/actions/workflows/${WF_STORY}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_STORY);
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/kc\/trangthai\/([a-z0-9]+)$/);
      if (m) return jsonRes(await jobStatus(env, m[1], 'kc', WF_STORY));
      m = p.match(/^\/kc\/v\/([a-z0-9]+)(?:\/(tai|bia|ngang|ngang_tai))?$/);
      if (m) return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'kc');
      if (p === '/api/kc/ds')
        return jsonRes(
          await listReleases(env, url, 'kc-', (i) => ({
            engine: 'ke_chuyen',
            ngang: !!i.file_ngang,
            khung: i.khung || (i.file_ngang ? 'ca_hai' : 'doc'),
            che: i.che || 'yt',
          }))
        );
      if (p === '/api/kc/xoa' && req.method === 'POST') {
        await deleteRelease(env, 'kc', ((await req.json()) as any).id);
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
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản quá ngắn.');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const job = JSON.stringify({
          id,
          script,
          khung: ['doc', 'ngang', 'ca'].includes(d.khung) ? d.khung : 'doc',
          nhac: String(d.nhac || 'kich_tinh').replace(/[^a-z0-9_]/g, '').slice(0, 50),
          nhac_vol: Math.max(0, Math.min(100, Number(d.nhac_vol ?? 50) || 0)),
          template_style: d.template_style === 'paper_cutout_25d' ? 'paper_cutout_25d' : 'drama_classic',
          voice_engine: d.voice_engine === 'edge' || String(d.voice || '').startsWith('edge:') ? 'edge' : d.voice_engine === 'vina' || String(d.voice || '').startsWith('vina:') ? 'vina' : 'vieneu',
          voice: String(d.voice || '').slice(0, 80),
          toc_do: Math.max(0.8, Math.min(1.3, Number(d.toc_do ?? 1.0) || 1.0)),
          look: ['studio_paint', 'warm_cinema', 'noir_thriller', 'clean_broadcast'].includes(d.look) ? d.look : 'studio_paint',
          transition: ['auto', 'paper_flip', 'whip_pan', 'cinema_fade', 'shutter_wipe', 'iris_focus'].includes(d.transition) ? d.transition : 'auto',
          sub_style: ['cinema_pill', 'highlighter', 'clean_stroke'].includes(d.sub_style) ? d.sub_style : 'cinema_pill',
          studio_fx: d.studio_fx !== false,
          show_brand: d.show_brand !== false,
        });
        const r = await gh(env, `/actions/workflows/${WF_DRAMA}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_DRAMA);
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/kt\/trangthai\/([a-z0-9]+)$/);
      if (m) return jsonRes(await jobStatus(env, m[1], 'kt', WF_DRAMA));
      m = p.match(/^\/kt\/v\/([a-z0-9]+)(?:\/(tai|bia|bia_ngang|ngang|ngang_tai))?$/);
      if (m) return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'kt');
      if (p === '/api/kt/ds')
        return jsonRes(
          await listReleases(env, url, 'kt-', (i) => ({
            engine: 'kich_tinh',
            file_ngang: i.file_ngang,
            co_doc: i.co_doc,
            bai: i.bai || '',
          }))
        );
      if (p === '/api/kt/xoa' && req.method === 'POST') {
        await deleteRelease(env, 'kt', ((await req.json()) as any).id);
        return jsonRes({ ok: true });
      }

      // ---------- NEWS BROADCAST & EDITORIAL PRESS DOC ENGINE ----------
      if (p === '/api/bt/tao' && req.method === 'POST') {
        const d = (await req.json()) as any;
        const script = String(d.script || '');
        if (script.trim().length < 20) return errRes('Kịch bản bản tin quá ngắn (tối thiểu 20 ký tự).');
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const job = JSON.stringify({
          id,
          script,
          template_id: d.template_id === 'news/editorial-press-doc' ? 'news/editorial-press-doc' : 'news/broadcast-modern',
          color_theme: ['navy_crimson', 'obsidian_amber', 'emerald_slate', 'indigo_cyan', 'burgundy_gold', 'royal_violet', 'graphite_coral', 'sapphire_gold'].includes(d.color_theme) ? d.color_theme : 'navy_crimson',
          editorial_palette: ['crimson_press', 'noir_ink', 'slate_news', 'ivory_times'].includes(d.editorial_palette) ? d.editorial_palette : 'crimson_press',
          khung: d.khung === 'ngang' ? 'ngang' : 'doc',
          nhac: String(d.nhac || 'tin_tuc').replace(/[^a-z0-9_]/g, '').slice(0, 50),
          nhac_vol: Math.max(0, Math.min(100, Number(d.nhac_vol ?? 45) || 0)),
          voice: String(d.voice || 'vina:Hải Đăng').slice(0, 80),
          toc_do: Math.max(0.8, Math.min(1.3, Number(d.toc_do ?? 1.0) || 1.0)),
          auto_media: d.auto_media !== false,
          show_brand: d.show_brand !== false,
          brand: d.show_brand === false ? '' : String(d.brand || '').trim().slice(0, 40),
        });
        const r = await gh(env, `/actions/workflows/${WF_NEWS}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_NEWS);
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/bt\/trangthai\/([a-z0-9]+)$/);
      if (m) return jsonRes(await jobStatus(env, m[1], 'bt', WF_NEWS));
      m = p.match(/^\/bt\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'bt');
      if (p === '/api/bt/ds')
        return jsonRes(await listReleases(env, url, 'bt-', (i) => ({ engine: 'ban_tin', template_id: i.template_id })));
      if (p === '/api/bt/xoa' && req.method === 'POST') {
        await deleteRelease(env, 'bt', ((await req.json()) as any).id);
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
        const d = (await req.json()) as any;
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const shots = Array.isArray(d.shots)
          ? d.shots.slice(0, 8).map((s: any) => ({
              scene: String(s.scene || 'van_phong_ai').replace(/[^a-z0-9_]/g, ''),
              buoi: String(s.buoi || '').replace(/[^a-zA-Z]/g, ''),
              camera: String(s.camera || 'zoom_in').replace(/[^a-z_]/g, ''),
              character: String(s.character || 'nam').replace(/[^a-z_]/g, ''),
              seconds: Math.max(2, Math.min(20, Number(s.seconds) || 4)),
              title: String(s.title || '').slice(0, 80),
              sub: String(s.sub || '').slice(0, 120),
            }))
          : undefined;
        const totalSec = shots?.length
          ? shots.reduce((acc: number, s: any) => acc + s.seconds, 0)
          : Math.max(4, Math.min(60, Number(d.seconds) || 10));
        const job = JSON.stringify({
          id,
          title: String(d.title || shots?.[0]?.scene || d.scene || 'Anime 3D').slice(0, 80),
          scene: String(shots?.[0]?.scene || d.scene || 'van_phong_ai').replace(/[^a-z0-9_]/g, ''),
          buoi: String(d.buoi || '').replace(/[^a-zA-Z]/g, ''),
          camera: String(d.camera || 'zoom_in').replace(/[^a-z_]/g, ''),
          character: String(d.character || 'nam').replace(/[^a-z_]/g, ''),
          seconds: totalSec,
          shots,
          captions: Array.isArray(d.captions) ? d.captions.slice(0, 12) : [],
          nhac: String(d.nhac || 'cong_nghe').replace(/[^a-z0-9_]/g, '').slice(0, 50),
          nhac_vol: Math.max(0, Math.min(100, Number(d.nhac_vol ?? 55) || 0)),
          brand: String(d.brand || env.STUDIO_NAME || 'AI VIDEO STUDIO').slice(0, 40),
        });
        const r = await gh(env, `/actions/workflows/${WF_ANIME}/dispatches`, {
          method: 'POST',
          body: JSON.stringify({ ref: 'main', inputs: { job_id: id, job } }),
        });
        if (!r.ok) return ghDispatchError(r, WF_ANIME);
        return jsonRes({ ok: true, id });
      }
      m = p.match(/^\/api\/anime\/trangthai\/([a-z0-9]+)$/);
      if (m) return jsonRes(await jobStatus(env, m[1], 'an', WF_ANIME));
      m = p.match(/^\/anime\/v\/([a-z0-9]+)(?:\/(tai|bia))?$/);
      if (m) return videoProxy(req, env, m[1], m[2] === 'tai' ? '1' : m[2] || '', 'an');
      if (p === '/api/anime/ds') return jsonRes(await listReleases(env, url, 'an-', (i) => ({ engine: 'anime', scene: i.scene })));
      if (p === '/api/anime/xoa' && req.method === 'POST') {
        await deleteRelease(env, 'an', ((await req.json()) as any).id);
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
        return jsonRes({ ok: true, key });
      }
      if (p === '/api/giong' && req.method === 'GET') {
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
        return jsonRes({ voices: Array.from(merged), clones });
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
Có thể chèn các khối trực quan: BẢNG:, SO SÁNH:, HÓA ĐƠN:, THẺ:, ĐÁ RƠI:, NGÃ RẼ:, BẬC THANG:, DANH SÁCH:.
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
