// Multi-shard Cloudflare Workers SQLite Durable Object (StudioSqlite).
// Shards: 'auth' (users + app_settings), 'catalog' (videos ownership), 'shares' (video_shares).
// Every RPC method executes ONLY synchronous sub-millisecond SQLite queries — zero PBKDF2, zero fetch I/O.

import { DurableObject } from 'cloudflare:workers';
import { DEFAULT_ADMIN_EMAIL, DEFAULT_ADMIN_ID, DEFAULT_ADMIN_PASSWORD, hashPassword, UserPlan, UserRole } from './auth';

export type UserRow = {
  id: string;
  email: string;
  password_hash: string;
  full_name: string;
  role: UserRole;
  is_active: number;
  token_version: number;
  plan: UserPlan;
  video_limit: number | null;
  videos_used: number;
  allowed_engines: string;
  expires_at: string | null;
  note: string;
  created_at: string;
  updated_at: string;
};

export type VideoRecord = {
  engine: string;
  video_id: string;
  owner_id: string;
  owner_email: string;
  title: string;
  seconds: number;
  created_at: string;
};

export type VideoShareRow = {
  token: string;
  engine: string;
  video_id: string;
  owner_id: string;
  owner_email: string;
  title: string;
  password_hash: string | null;
  is_active: number;
  expires_at: string | null;
  view_count: number;
  created_at: string;
  updated_at: string;
};

export type WatermarkPosition =
  | 'top_left'
  | 'top_right'
  | 'bottom_left'
  | 'bottom_right'
  | 'top_center'
  | 'bottom_center';

export type ChannelRow = {
  id: string;
  owner_id: string;
  name: string;
  logo_data: string;
  logo_mime: string;
  logo_token: string;
  default_position: WatermarkPosition;
  default_opacity: number;
  default_scale: number;
  created_at: string;
  updated_at: string;
};

export type ChannelMetaRow = {
  id: string;
  owner_id: string;
  name: string;
  has_logo: number;
  logo_mime: string;
  logo_token: string;
  default_position: WatermarkPosition;
  default_opacity: number;
  default_scale: number;
  created_at: string;
  updated_at: string;
};

export class StudioSqlite extends DurableObject<any> {
  constructor(ctx: DurableObjectState, env: unknown) {
    super(ctx, env);
    ctx.blockConcurrencyWhile(async () => {
      this.initSchema();
    });
  }

  private initSchema(): void {
    const sql = this.ctx.storage.sql;
    sql.exec(`
      CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT NOT NULL UNIQUE COLLATE NOCASE,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL DEFAULT '',
        role TEXT NOT NULL DEFAULT 'user' CHECK(role IN ('admin','user')),
        is_active INTEGER NOT NULL DEFAULT 1,
        token_version INTEGER NOT NULL DEFAULT 1,
        plan TEXT NOT NULL DEFAULT 'unlimited',
        video_limit INTEGER,
        videos_used INTEGER NOT NULL DEFAULT 0,
        allowed_engines TEXT NOT NULL DEFAULT '',
        expires_at TEXT,
        note TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);

      CREATE TABLE IF NOT EXISTS app_settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        updated_at TEXT NOT NULL
      );

      CREATE TABLE IF NOT EXISTS videos (
        engine TEXT NOT NULL,
        video_id TEXT NOT NULL,
        owner_id TEXT NOT NULL,
        owner_email TEXT NOT NULL DEFAULT '',
        title TEXT NOT NULL DEFAULT '',
        seconds INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        PRIMARY KEY (engine, video_id)
      );
      CREATE INDEX IF NOT EXISTS idx_videos_owner ON videos(owner_id, created_at DESC);

      CREATE TABLE IF NOT EXISTS video_shares (
        token TEXT PRIMARY KEY,
        engine TEXT NOT NULL,
        video_id TEXT NOT NULL,
        owner_id TEXT NOT NULL,
        owner_email TEXT NOT NULL DEFAULT '',
        title TEXT NOT NULL DEFAULT '',
        password_hash TEXT,
        is_active INTEGER NOT NULL DEFAULT 1,
        expires_at TEXT,
        view_count INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_shares_owner ON video_shares(owner_id, created_at DESC);
      CREATE INDEX IF NOT EXISTS idx_shares_video ON video_shares(engine, video_id);

      CREATE TABLE IF NOT EXISTS channels (
        id TEXT PRIMARY KEY,
        owner_id TEXT NOT NULL,
        name TEXT NOT NULL,
        logo_data TEXT NOT NULL DEFAULT '',
        logo_mime TEXT NOT NULL DEFAULT 'image/png',
        logo_token TEXT NOT NULL DEFAULT '',
        default_position TEXT NOT NULL DEFAULT 'top_right',
        default_opacity REAL NOT NULL DEFAULT 0.85,
        default_scale REAL NOT NULL DEFAULT 0.22,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
      );
      CREATE INDEX IF NOT EXISTS idx_channels_owner ON channels(owner_id, created_at DESC);
    `);

    // Idempotent schema migration for existing live SQLite Durable Objects
    const existingCols = new Set(
      sql.exec<{ name: string }>('PRAGMA table_info(users)').toArray().map((c) => c.name)
    );
    const migrations: [string, string][] = [
      ['plan', "TEXT NOT NULL DEFAULT 'unlimited'"],
      ['video_limit', 'INTEGER'],
      ['videos_used', 'INTEGER NOT NULL DEFAULT 0'],
      ['allowed_engines', "TEXT NOT NULL DEFAULT ''"],
      ['expires_at', 'TEXT'],
      ['note', "TEXT NOT NULL DEFAULT ''"],
    ];
    for (const [col, def] of migrations) {
      if (!existingCols.has(col)) {
        sql.exec(`ALTER TABLE users ADD COLUMN ${col} ${def}`);
      }
    }
  }

  // ---------- AUTH SHARD ----------
  hasAdminSeed(email: string): boolean {
    const rows = this.ctx.storage.sql
      .exec<{ c: number }>('SELECT COUNT(*) AS c FROM users WHERE LOWER(email) = LOWER(?)', email)
      .toArray();
    return (rows[0]?.c || 0) > 0;
  }

  seedAdminUser(input: { id: string; email: string; password_hash: string; full_name: string }): boolean {
    const now = new Date().toISOString();
    this.ctx.storage.sql.exec(
      `INSERT OR IGNORE INTO users (id, email, password_hash, full_name, role, is_active, token_version, plan, video_limit, videos_used, allowed_engines, expires_at, note, created_at, updated_at)
       VALUES (?, ?, ?, ?, 'admin', 1, 1, 'unlimited', NULL, 0, '', NULL, '', ?, ?)`,
      input.id,
      input.email.trim().toLowerCase(),
      input.password_hash,
      input.full_name,
      now,
      now
    );
    return true;
  }

  getUserByEmail(email: string): UserRow | null {
    const rows = this.ctx.storage.sql
      .exec<UserRow>('SELECT * FROM users WHERE LOWER(email) = LOWER(?) LIMIT 1', email.trim())
      .toArray();
    return rows[0] || null;
  }

  getUserById(id: string): UserRow | null {
    const rows = this.ctx.storage.sql
      .exec<UserRow>('SELECT * FROM users WHERE id = ? LIMIT 1', id)
      .toArray();
    return rows[0] || null;
  }

  listUsers(): Omit<UserRow, 'password_hash'>[] {
    return this.ctx.storage.sql
      .exec<Omit<UserRow, 'password_hash'>>(
        `SELECT id, email, full_name, role, is_active, token_version, plan, video_limit, videos_used, allowed_engines, expires_at, note, created_at, updated_at
         FROM users
         ORDER BY CASE WHEN role = 'admin' THEN 0 ELSE 1 END, created_at ASC`
      )
      .toArray();
  }

  createUser(input: {
    id: string;
    email: string;
    password_hash: string;
    full_name: string;
    role: UserRole;
    plan?: UserPlan;
    video_limit?: number | null;
    allowed_engines?: string;
    expires_at?: string | null;
    note?: string;
  }): { ok: boolean; error?: string; user?: Omit<UserRow, 'password_hash'> } {
    const email = input.email.trim().toLowerCase();
    const existing = this.getUserByEmail(email);
    if (existing) {
      return { ok: false, error: 'Email này đã được đăng ký.' };
    }
    const now = new Date().toISOString();
    const role: UserRole = input.role === 'admin' ? 'admin' : 'user';
    const plan: UserPlan = role === 'admin' ? 'unlimited' : input.plan || 'unlimited';
    const videoLimit = role === 'admin' ? null : input.video_limit ?? null;
    const allowedEngines = role === 'admin' ? '' : String(input.allowed_engines || '');
    const expiresAt = role === 'admin' ? null : input.expires_at ?? null;
    const note = String(input.note || '').slice(0, 240);
    this.ctx.storage.sql.exec(
      `INSERT INTO users (id, email, password_hash, full_name, role, is_active, token_version, plan, video_limit, videos_used, allowed_engines, expires_at, note, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, 1, 1, ?, ?, 0, ?, ?, ?, ?, ?)`,
      input.id,
      email,
      input.password_hash,
      input.full_name.trim(),
      role,
      plan,
      videoLimit,
      allowedEngines,
      expiresAt,
      note,
      now,
      now
    );
    return {
      ok: true,
      user: {
        id: input.id,
        email,
        full_name: input.full_name.trim(),
        role,
        is_active: 1,
        token_version: 1,
        plan,
        video_limit: videoLimit,
        videos_used: 0,
        allowed_engines: allowedEngines,
        expires_at: expiresAt,
        note,
        created_at: now,
        updated_at: now,
      },
    };
  }

  updateUser(
    id: string,
    patch: {
      full_name?: string;
      role?: UserRole;
      is_active?: boolean;
      password_hash?: string;
      bump_token?: boolean;
      plan?: UserPlan;
      video_limit?: number | null;
      videos_used?: number;
      allowed_engines?: string;
      expires_at?: string | null;
      note?: string;
    }
  ): Omit<UserRow, 'password_hash'> | null {
    const cur = this.getUserById(id);
    if (!cur) return null;
    const fullName = patch.full_name !== undefined ? patch.full_name.trim() : cur.full_name;
    const role: UserRole = patch.role === 'admin' || patch.role === 'user' ? patch.role : cur.role;
    const isActive = patch.is_active !== undefined ? (patch.is_active ? 1 : 0) : cur.is_active;
    const passwordHash = patch.password_hash || cur.password_hash;
    const plan: UserPlan = patch.plan !== undefined ? patch.plan : cur.plan || 'unlimited';
    const videoLimit = patch.video_limit !== undefined ? patch.video_limit : cur.video_limit ?? null;
    const videosUsed = patch.videos_used !== undefined ? Math.max(0, Math.floor(patch.videos_used)) : Number(cur.videos_used || 0);
    const allowedEngines = patch.allowed_engines !== undefined ? String(patch.allowed_engines || '') : String(cur.allowed_engines || '');
    const expiresAt = patch.expires_at !== undefined ? patch.expires_at : cur.expires_at ?? null;
    const note = patch.note !== undefined ? String(patch.note || '').slice(0, 240) : String(cur.note || '');
    const shouldBump =
      !!patch.bump_token ||
      patch.password_hash !== undefined ||
      (patch.is_active !== undefined && !patch.is_active) ||
      (patch.role !== undefined && patch.role !== cur.role);
    const tokenVersion = shouldBump ? cur.token_version + 1 : cur.token_version;
    const now = new Date().toISOString();

    this.ctx.storage.sql.exec(
      `UPDATE users
       SET full_name = ?, role = ?, is_active = ?, password_hash = ?, token_version = ?,
           plan = ?, video_limit = ?, videos_used = ?, allowed_engines = ?, expires_at = ?, note = ?,
           updated_at = ?
       WHERE id = ?`,
      fullName,
      role,
      isActive,
      passwordHash,
      tokenVersion,
      plan,
      videoLimit,
      videosUsed,
      allowedEngines,
      expiresAt,
      note,
      now,
      id
    );

    return {
      id,
      email: cur.email,
      full_name: fullName,
      role,
      is_active: isActive,
      token_version: tokenVersion,
      plan,
      video_limit: videoLimit,
      videos_used: videosUsed,
      allowed_engines: allowedEngines,
      expires_at: expiresAt,
      note,
      created_at: cur.created_at,
      updated_at: now,
    };
  }

  incrementVideosUsed(id: string): number {
    const now = new Date().toISOString();
    this.ctx.storage.sql.exec(
      `UPDATE users
       SET videos_used = COALESCE(videos_used, 0) + 1, updated_at = ?
       WHERE id = ?`,
      now,
      id
    );
    const rows = this.ctx.storage.sql
      .exec<{ videos_used: number }>('SELECT videos_used FROM users WHERE id = ? LIMIT 1', id)
      .toArray();
    return Number(rows[0]?.videos_used || 0);
  }

  deleteUser(id: string): boolean {
    const cur = this.getUserById(id);
    if (!cur) return false;
    this.ctx.storage.sql.exec('DELETE FROM users WHERE id = ?', id);
    return true;
  }

  getSetting(key: string): string | null {
    const rows = this.ctx.storage.sql
      .exec<{ value: string }>('SELECT value FROM app_settings WHERE key = ? LIMIT 1', key)
      .toArray();
    return rows.length ? rows[0].value : null;
  }

  setSetting(key: string, value: string): void {
    const now = new Date().toISOString();
    this.ctx.storage.sql.exec(
      `INSERT INTO app_settings (key, value, updated_at)
       VALUES (?, ?, ?)
       ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at`,
      key,
      value,
      now
    );
  }

  // ---------- CATALOG SHARD ----------
  registerVideo(rec: {
    engine: string;
    video_id: string;
    owner_id: string;
    owner_email: string;
    title: string;
    seconds?: number;
  }): void {
    const now = new Date().toISOString();
    this.ctx.storage.sql.exec(
      `INSERT INTO videos (engine, video_id, owner_id, owner_email, title, seconds, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT(engine, video_id) DO UPDATE SET
         owner_id = excluded.owner_id,
         owner_email = excluded.owner_email,
         title = CASE WHEN excluded.title != '' THEN excluded.title ELSE videos.title END,
         seconds = CASE WHEN excluded.seconds > 0 THEN excluded.seconds ELSE videos.seconds END`,
      rec.engine,
      rec.video_id,
      rec.owner_id,
      rec.owner_email.trim().toLowerCase(),
      rec.title.slice(0, 140),
      Math.max(0, Math.round(rec.seconds || 0)),
      now
    );
  }

  getVideoOwner(engine: string, videoId: string): VideoRecord | null {
    const rows = this.ctx.storage.sql
      .exec<VideoRecord>('SELECT * FROM videos WHERE engine = ? AND video_id = ? LIMIT 1', engine, videoId)
      .toArray();
    return rows[0] || null;
  }

  listVideosByOwner(ownerId: string): VideoRecord[] {
    return this.ctx.storage.sql
      .exec<VideoRecord>('SELECT * FROM videos WHERE owner_id = ? ORDER BY created_at DESC', ownerId)
      .toArray();
  }

  listAllVideos(): VideoRecord[] {
    return this.ctx.storage.sql
      .exec<VideoRecord>('SELECT * FROM videos ORDER BY created_at DESC')
      .toArray();
  }

  countVideosByOwners(): Array<{ owner_id: string; count: number }> {
    return this.ctx.storage.sql
      .exec<{ owner_id: string; count: number }>(
        'SELECT owner_id, COUNT(*) AS count FROM videos GROUP BY owner_id'
      )
      .toArray();
  }

  deleteVideoRecord(engine: string, videoId: string): void {
    this.ctx.storage.sql.exec('DELETE FROM videos WHERE engine = ? AND video_id = ?', engine, videoId);
  }

  // ---------- SHARES SHARD ----------
  getShareByToken(token: string): VideoShareRow | null {
    const rows = this.ctx.storage.sql
      .exec<VideoShareRow>('SELECT * FROM video_shares WHERE token = ? LIMIT 1', token)
      .toArray();
    return rows[0] || null;
  }

  getShareByVideo(engine: string, videoId: string, ownerId?: string): VideoShareRow | null {
    const rows = ownerId
      ? this.ctx.storage.sql
          .exec<VideoShareRow>(
            'SELECT * FROM video_shares WHERE engine = ? AND video_id = ? AND owner_id = ? ORDER BY created_at DESC LIMIT 1',
            engine,
            videoId,
            ownerId
          )
          .toArray()
      : this.ctx.storage.sql
          .exec<VideoShareRow>(
            'SELECT * FROM video_shares WHERE engine = ? AND video_id = ? ORDER BY created_at DESC LIMIT 1',
            engine,
            videoId
          )
          .toArray();
    return rows[0] || null;
  }

  listSharesByOwner(ownerId: string): VideoShareRow[] {
    return this.ctx.storage.sql
      .exec<VideoShareRow>('SELECT * FROM video_shares WHERE owner_id = ? ORDER BY created_at DESC', ownerId)
      .toArray();
  }

  listAllShares(): VideoShareRow[] {
    return this.ctx.storage.sql
      .exec<VideoShareRow>('SELECT * FROM video_shares ORDER BY created_at DESC')
      .toArray();
  }

  countSharesByOwners(): Array<{ owner_id: string; count: number }> {
    return this.ctx.storage.sql
      .exec<{ owner_id: string; count: number }>(
        'SELECT owner_id, COUNT(*) AS count FROM video_shares WHERE is_active = 1 GROUP BY owner_id'
      )
      .toArray();
  }

  upsertShare(rec: {
    token: string;
    engine: string;
    video_id: string;
    owner_id: string;
    owner_email: string;
    title: string;
    password_hash: string | null;
    is_active: boolean;
    expires_at: string | null;
  }): VideoShareRow {
    const now = new Date().toISOString();
    const existing = this.getShareByToken(rec.token);
    if (existing) {
      this.ctx.storage.sql.exec(
        `UPDATE video_shares
         SET title = ?, password_hash = ?, is_active = ?, expires_at = ?, updated_at = ?
         WHERE token = ?`,
        rec.title.slice(0, 140),
        rec.password_hash,
        rec.is_active ? 1 : 0,
        rec.expires_at,
        now,
        rec.token
      );
    } else {
      this.ctx.storage.sql.exec(
        `INSERT INTO video_shares (token, engine, video_id, owner_id, owner_email, title, password_hash, is_active, expires_at, view_count, created_at, updated_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)`,
        rec.token,
        rec.engine,
        rec.video_id,
        rec.owner_id,
        rec.owner_email.trim().toLowerCase(),
        rec.title.slice(0, 140),
        rec.password_hash,
        rec.is_active ? 1 : 0,
        rec.expires_at,
        now,
        now
      );
    }
    return this.getShareByToken(rec.token)!;
  }

  updateShare(
    token: string,
    patch: {
      title?: string;
      password_hash?: string | null;
      is_active?: boolean;
      expires_at?: string | null;
    }
  ): VideoShareRow | null {
    const cur = this.getShareByToken(token);
    if (!cur) return null;
    const title = patch.title !== undefined ? patch.title.slice(0, 140) : cur.title;
    const passwordHash = patch.password_hash !== undefined ? patch.password_hash : cur.password_hash;
    const isActive = patch.is_active !== undefined ? (patch.is_active ? 1 : 0) : cur.is_active;
    const expiresAt = patch.expires_at !== undefined ? patch.expires_at : cur.expires_at;
    const now = new Date().toISOString();

    this.ctx.storage.sql.exec(
      `UPDATE video_shares
       SET title = ?, password_hash = ?, is_active = ?, expires_at = ?, updated_at = ?
       WHERE token = ?`,
      title,
      passwordHash,
      isActive,
      expiresAt,
      now,
      token
    );
    return this.getShareByToken(token);
  }

  incrementShareView(token: string): void {
    this.ctx.storage.sql.exec('UPDATE video_shares SET view_count = view_count + 1 WHERE token = ?', token);
  }

  deleteShare(token: string): boolean {
    const cur = this.getShareByToken(token);
    if (!cur) return false;
    this.ctx.storage.sql.exec('DELETE FROM video_shares WHERE token = ?', token);
    return true;
  }

  deleteSharesByVideo(engine: string, videoId: string): void {
    this.ctx.storage.sql.exec('DELETE FROM video_shares WHERE engine = ? AND video_id = ?', engine, videoId);
  }

  // ---------- CHANNELS / WATERMARK SHARD ----------
  listChannelsByOwner(ownerId: string): ChannelMetaRow[] {
    return this.ctx.storage.sql
      .exec<ChannelMetaRow>(
        `SELECT id, owner_id, name,
                CASE WHEN LENGTH(logo_data) > 0 THEN 1 ELSE 0 END AS has_logo,
                logo_mime, logo_token, default_position, default_opacity, default_scale,
                created_at, updated_at
         FROM channels
         WHERE owner_id = ?
         ORDER BY created_at DESC`,
        ownerId
      )
      .toArray();
  }

  getChannelById(id: string): ChannelRow | null {
    const rows = this.ctx.storage.sql
      .exec<ChannelRow>('SELECT * FROM channels WHERE id = ? LIMIT 1', id)
      .toArray();
    return rows[0] || null;
  }

  createChannel(input: {
    id: string;
    owner_id: string;
    name: string;
    logo_data: string;
    logo_mime: string;
    logo_token: string;
    default_position: WatermarkPosition;
    default_opacity: number;
    default_scale: number;
  }): ChannelMetaRow {
    const now = new Date().toISOString();
    this.ctx.storage.sql.exec(
      `INSERT INTO channels (id, owner_id, name, logo_data, logo_mime, logo_token, default_position, default_opacity, default_scale, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      input.id,
      input.owner_id,
      input.name.trim().slice(0, 60),
      input.logo_data,
      input.logo_mime || 'image/png',
      input.logo_token,
      input.default_position,
      input.default_opacity,
      input.default_scale,
      now,
      now
    );
    return {
      id: input.id,
      owner_id: input.owner_id,
      name: input.name.trim().slice(0, 60),
      has_logo: input.logo_data.length > 0 ? 1 : 0,
      logo_mime: input.logo_mime || 'image/png',
      logo_token: input.logo_token,
      default_position: input.default_position,
      default_opacity: input.default_opacity,
      default_scale: input.default_scale,
      created_at: now,
      updated_at: now,
    };
  }

  updateChannel(
    id: string,
    patch: {
      name?: string;
      logo_data?: string;
      logo_mime?: string;
      logo_token?: string;
      default_position?: WatermarkPosition;
      default_opacity?: number;
      default_scale?: number;
    }
  ): ChannelMetaRow | null {
    const cur = this.getChannelById(id);
    if (!cur) return null;
    const name = patch.name !== undefined ? patch.name.trim().slice(0, 60) : cur.name;
    const logoData = patch.logo_data !== undefined ? patch.logo_data : cur.logo_data;
    const logoMime = patch.logo_mime !== undefined ? patch.logo_mime : cur.logo_mime;
    const logoToken = patch.logo_token !== undefined ? patch.logo_token : cur.logo_token;
    const defaultPosition = patch.default_position ?? cur.default_position;
    const defaultOpacity = patch.default_opacity !== undefined ? patch.default_opacity : cur.default_opacity;
    const defaultScale = patch.default_scale !== undefined ? patch.default_scale : cur.default_scale;
    const now = new Date().toISOString();

    this.ctx.storage.sql.exec(
      `UPDATE channels
       SET name = ?, logo_data = ?, logo_mime = ?, logo_token = ?,
           default_position = ?, default_opacity = ?, default_scale = ?, updated_at = ?
       WHERE id = ?`,
      name,
      logoData,
      logoMime,
      logoToken,
      defaultPosition,
      defaultOpacity,
      defaultScale,
      now,
      id
    );
    return {
      id,
      owner_id: cur.owner_id,
      name,
      has_logo: logoData.length > 0 ? 1 : 0,
      logo_mime: logoMime,
      logo_token: logoToken,
      default_position: defaultPosition,
      default_opacity: defaultOpacity,
      default_scale: defaultScale,
      created_at: cur.created_at,
      updated_at: now,
    };
  }

  deleteChannel(id: string): boolean {
    const cur = this.getChannelById(id);
    if (!cur) return false;
    this.ctx.storage.sql.exec('DELETE FROM channels WHERE id = ?', id);
    return true;
  }
}

export interface DbEnv {
  STUDIO_DB: DurableObjectNamespace<StudioSqlite>;
}

export function authDb(env: DbEnv): DurableObjectStub<StudioSqlite> {
  return env.STUDIO_DB.get(env.STUDIO_DB.idFromName('auth'));
}

export function catalogDb(env: DbEnv): DurableObjectStub<StudioSqlite> {
  return env.STUDIO_DB.get(env.STUDIO_DB.idFromName('catalog'));
}

export function sharesDb(env: DbEnv): DurableObjectStub<StudioSqlite> {
  return env.STUDIO_DB.get(env.STUDIO_DB.idFromName('shares'));
}

export function channelsDb(env: DbEnv): DurableObjectStub<StudioSqlite> {
  return env.STUDIO_DB.get(env.STUDIO_DB.idFromName('channels'));
}

let _adminSeedDone = false;
let _adminSeedPromise: Promise<void> | null = null;

export async function ensureAdminSeeded(env: DbEnv): Promise<void> {
  if (_adminSeedDone || !env.STUDIO_DB) return;
  if (!_adminSeedPromise) {
    _adminSeedPromise = (async () => {
      const db = authDb(env);
      const exists = await db.hasAdminSeed(DEFAULT_ADMIN_EMAIL);
      if (!exists) {
        const password_hash = await hashPassword(DEFAULT_ADMIN_PASSWORD);
        await db.seedAdminUser({
          id: DEFAULT_ADMIN_ID,
          email: DEFAULT_ADMIN_EMAIL,
          password_hash,
          full_name: 'Quản trị viên',
        });
      }
      _adminSeedDone = true;
    })().finally(() => {
      _adminSeedPromise = null;
    });
  }
  await _adminSeedPromise;
}
