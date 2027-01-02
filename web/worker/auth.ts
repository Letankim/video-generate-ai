// Server-only WebCrypto auth, PBKDF2 password hashing, HMAC-SHA256 stateless sessions & share unlock tokens.
// NEVER import this module from web/src/**.

export const DEFAULT_ADMIN_EMAIL = 'letankim2003@gmail.com';
export const DEFAULT_ADMIN_PASSWORD = 'Yenngoc2810';
export const DEFAULT_ADMIN_ID = 'admin-seed';
export const SESSION_COOKIE = 'aivs_session';
export const LEGACY_COOKIE = 'aivs';
export const SESSION_TTL_MS = 30 * 24 * 60 * 60 * 1000; // 30 days
export const SHARE_UNLOCK_TTL_SEC = 7 * 24 * 60 * 60; // 7 days

const PBKDF2_ITERATIONS = 100000;
const SALT_BYTES = 16;
const HASH_BYTES = 32;

const enc = new TextEncoder();
const dec = new TextDecoder();

export type UserRole = 'admin' | 'user';
export type UserPlan = 'trial' | 'standard' | 'pro' | 'unlimited';
export type VideoEngineKey = 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay' | 'anime';
export const VALID_VIDEO_ENGINES: readonly VideoEngineKey[] = [
  'vetay',
  'ke_chuyen',
  'kich_tinh',
  'ban_tin',
  'triet_ly',
  'shotcraft',
  'cat_giay',
  'anime',
];

export interface SessionPayload {
  uid: string;
  email: string;
  name: string;
  role: UserRole;
  tv: number;
  exp: number;
}

export interface AuthUserPublic {
  id: string;
  email: string;
  fullName: string;
  role: UserRole;
  plan?: UserPlan;
  videoLimit?: number | null;
  videosUsed?: number;
  allowedEngines?: VideoEngineKey[] | null;
  expiresAt?: string | null;
  isExpired?: boolean;
}

function bytesToHex(bytes: Uint8Array): string {
  let out = '';
  for (let i = 0; i < bytes.length; i++) out += bytes[i].toString(16).padStart(2, '0');
  return out;
}

function hexToBytes(hex: string): Uint8Array | null {
  if (!hex || hex.length % 2 !== 0 || !/^[0-9a-f]+$/i.test(hex)) return null;
  const out = new Uint8Array(hex.length / 2);
  for (let i = 0; i < out.length; i++) out[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  return out;
}

function bytesToBase64Url(bytes: Uint8Array): string {
  let bin = '';
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/g, '');
}

function base64UrlToBytes(b64u: string): Uint8Array | null {
  try {
    const pad = '='.repeat((4 - (b64u.length % 4)) % 4);
    const b64 = (b64u + pad).replace(/-/g, '+').replace(/_/g, '/');
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  } catch {
    return null;
  }
}

async function constantTimeEqualBytes(a: Uint8Array, b: Uint8Array): Promise<boolean> {
  const [da, db] = await Promise.all([
    crypto.subtle.digest('SHA-256', a),
    crypto.subtle.digest('SHA-256', b),
  ]);
  const subtle = crypto.subtle as SubtleCrypto & {
    timingSafeEqual?: (x: ArrayBuffer | ArrayBufferView, y: ArrayBuffer | ArrayBufferView) => boolean;
  };
  if (typeof subtle.timingSafeEqual === 'function') {
    return subtle.timingSafeEqual(da, db);
  }
  const va = new Uint8Array(da);
  const vb = new Uint8Array(db);
  let diff = va.length ^ vb.length;
  for (let i = 0; i < Math.min(va.length, vb.length); i++) diff |= va[i] ^ vb[i];
  return diff === 0;
}

export async function sha256Hex(input: string): Promise<string> {
  const d = await crypto.subtle.digest('SHA-256', enc.encode(input));
  return bytesToHex(new Uint8Array(d));
}

export function generateRandomToken(byteLen = 12): string {
  const bytes = new Uint8Array(byteLen);
  crypto.getRandomValues(bytes);
  return bytesToBase64Url(bytes);
}

export function generateUserId(): string {
  return 'u_' + crypto.randomUUID().replace(/-/g, '').slice(0, 16);
}

export async function hashPassword(password: string): Promise<string> {
  const salt = new Uint8Array(SALT_BYTES);
  crypto.getRandomValues(salt);
  const key = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits(
    {
      name: 'PBKDF2',
      hash: 'SHA-256',
      salt,
      iterations: PBKDF2_ITERATIONS,
    },
    key,
    HASH_BYTES * 8
  );
  return `pbkdf2$${PBKDF2_ITERATIONS}$${bytesToHex(salt)}$${bytesToHex(new Uint8Array(bits))}`;
}

export async function verifyPassword(password: string, stored: string | null | undefined): Promise<boolean> {
  if (!password || !stored) return false;
  const parts = stored.split('$');
  if (parts.length !== 4 || parts[0] !== 'pbkdf2') return false;
  const iterations = Number(parts[1]);
  if (!Number.isFinite(iterations) || iterations < 10000 || iterations > 500000) return false;
  const salt = hexToBytes(parts[2]);
  const expected = hexToBytes(parts[3]);
  if (!salt || !expected || expected.length !== HASH_BYTES) return false;

  const key = await crypto.subtle.importKey('raw', enc.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits(
    {
      name: 'PBKDF2',
      hash: 'SHA-256',
      salt,
      iterations,
    },
    key,
    HASH_BYTES * 8
  );
  return constantTimeEqualBytes(new Uint8Array(bits), expected);
}

export function getSigningSecret(env: {
  SESSION_SECRET?: string;
  APP_PASSWORD?: string;
  GH_TOKEN?: string;
}): string {
  return (env.SESSION_SECRET || env.APP_PASSWORD || env.GH_TOKEN || 'aivs-studio-signing-fallback-v2').trim();
}

async function hmacSign(data: string, secret: string): Promise<Uint8Array> {
  const key = await crypto.subtle.importKey(
    'raw',
    enc.encode(secret),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['sign']
  );
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode(data));
  return new Uint8Array(sig);
}

export async function signSession(payload: SessionPayload, secret: string): Promise<string> {
  const body = bytesToBase64Url(enc.encode(JSON.stringify(payload)));
  const sig = bytesToBase64Url(await hmacSign(body, secret));
  return `${body}.${sig}`;
}

export async function verifySession(token: string | null, secret: string): Promise<SessionPayload | null> {
  if (!token) return null;
  const dot = token.indexOf('.');
  if (dot <= 0) return null;
  const body = token.slice(0, dot);
  const sigStr = token.slice(dot + 1);
  const sigBytes = base64UrlToBytes(sigStr);
  if (!sigBytes) return null;
  const expected = await hmacSign(body, secret);
  if (!(await constantTimeEqualBytes(sigBytes, expected))) return null;
  const rawBytes = base64UrlToBytes(body);
  if (!rawBytes) return null;
  try {
    const payload = JSON.parse(dec.decode(rawBytes)) as SessionPayload;
    if (!payload?.uid || !payload?.email || !payload?.exp) return null;
    if (payload.role !== 'admin' && payload.role !== 'user') return null;
    if (payload.exp <= Date.now()) return null;
    return payload;
  } catch {
    return null;
  }
}

export async function signShareUnlock(shareToken: string, version: string, secret: string): Promise<string> {
  const data = `share:${shareToken}:${version}`;
  return bytesToBase64Url(await hmacSign(data, secret));
}

export async function verifyShareUnlock(
  cookieValue: string | null,
  shareToken: string,
  version: string,
  secret: string
): Promise<boolean> {
  if (!cookieValue) return false;
  const actual = base64UrlToBytes(cookieValue);
  if (!actual) return false;
  const expected = await hmacSign(`share:${shareToken}:${version}`, secret);
  return constantTimeEqualBytes(actual, expected);
}

export function cookieVal(req: Request, name: string): string | null {
  const escaped = name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const m = (req.headers.get('cookie') || '').match(new RegExp('(?:^|;\\s*)' + escaped + '=([^;]+)'));
  return m ? decodeURIComponent(m[1]) : null;
}

export function makeSessionCookie(token: string, isHttps: boolean): string {
  const secure = isHttps ? '; Secure' : '';
  const maxAge = Math.floor(SESSION_TTL_MS / 1000);
  return `${SESSION_COOKIE}=${encodeURIComponent(token)}; Path=/; Max-Age=${maxAge}; HttpOnly${secure}; SameSite=Lax`;
}

export function clearSessionCookies(): string[] {
  return [
    `${SESSION_COOKIE}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax`,
    `${LEGACY_COOKIE}=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax`,
  ];
}

export function makeShareUnlockCookie(shareToken: string, val: string, isHttps: boolean): string {
  const secure = isHttps ? '; Secure' : '';
  return `aivs_share_${shareToken}=${encodeURIComponent(val)}; Path=/; Max-Age=${SHARE_UNLOCK_TTL_SEC}; HttpOnly${secure}; SameSite=Lax`;
}

export function normalizeEmail(raw: unknown): string {
  return String(raw || '').trim().toLowerCase();
}

export function isValidEmail(email: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) && email.length <= 160;
}
