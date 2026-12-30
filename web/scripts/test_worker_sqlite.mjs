// Automated verification for StudioSqlite schema, PBKDF2 auth, sessions, ownership, share links & 50-way concurrency.
// Uses esbuild to compile worker/auth.ts and worker/db.ts in memory with a fake cloudflare:workers DurableObject base
// backed by Node 22's built-in SQLite (node:sqlite).

import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const webDir = path.resolve(__dirname, '..');
const require = createRequire(import.meta.url);
const esbuild = require(path.join(webDir, 'node_modules/esbuild'));

// Mock cloudflare:workers DurableObject base class
const cfMockPlugin = {
  name: 'mock-cf-workers',
  setup(build) {
    build.onResolve({ filter: /^cloudflare:workers$/ }, () => ({
      path: 'cloudflare:workers',
      namespace: 'mock-cf',
    }));
    build.onLoad({ filter: /.*/, namespace: 'mock-cf' }, () => ({
      contents: `export class DurableObject { constructor(ctx, env) { this.ctx = ctx; this.env = env; } }`,
      loader: 'js',
    }));
  },
};

async function importTs(relPath) {
  const res = await esbuild.build({
    entryPoints: [path.join(webDir, relPath)],
    bundle: true,
    format: 'esm',
    platform: 'node',
    write: false,
    plugins: [cfMockPlugin],
  });
  const code = res.outputFiles[0].text;
  const b64 = Buffer.from(code, 'utf8').toString('base64');
  return import(`data:text/javascript;base64,${b64}`);
}

function makeSqliteStorage() {
  const db = new DatabaseSync(':memory:');
  return {
    raw: db,
    sql: {
      exec(query, ...params) {
        const trimmed = query.trim();
        if (params.length === 0 && trimmed.includes(';')) {
          db.exec(query);
          return { toArray: () => [], one: () => undefined };
        }
        if (/^\s*(SELECT|PRAGMA|WITH)\b/i.test(trimmed)) {
          const stmt = db.prepare(trimmed);
          const rows = stmt.all(...params);
          return { toArray: () => rows, one: () => rows[0] };
        }
        const stmt = db.prepare(trimmed);
        stmt.run(...params);
        return { toArray: () => [], one: () => undefined };
      },
    },
  };
}

function makeShard(StudioSqlite) {
  const storage = makeSqliteStorage();
  const ctx = {
    storage,
    blockConcurrencyWhile(fn) {
      return fn();
    },
  };
  return new StudioSqlite(ctx, {});
}

function makeMockEnv(StudioSqlite) {
  const shards = new Map();
  return {
    STUDIO_DB: {
      idFromName(name) {
        return name;
      },
      get(id) {
        if (!shards.has(id)) shards.set(id, makeShard(StudioSqlite));
        return shards.get(id);
      },
    },
    SESSION_SECRET: 'test-secret-for-unit-suite',
  };
}

async function main() {
  const auth = await importTs('worker/auth.ts');
  const dbMod = await importTs('worker/db.ts');
  const { StudioSqlite, ensureAdminSeeded, authDb, catalogDb, sharesDb } = dbMod;

  const env = makeMockEnv(StudioSqlite);

  // 1. Admin Seeder (idempotent, even called concurrently)
  await Promise.all([ensureAdminSeeded(env), ensureAdminSeeded(env), ensureAdminSeeded(env)]);
  const admin = authDb(env).getUserByEmail(auth.DEFAULT_ADMIN_EMAIL);
  assert.ok(admin, 'Seeded admin must exist');
  assert.equal(admin.role, 'admin');
  assert.equal(admin.email, 'letankim2003@gmail.com');
  assert.notEqual(admin.password_hash, 'Yenngoc2810', 'Password must be hashed, never plaintext');
  assert.ok(admin.password_hash.startsWith('pbkdf2$100000$'), 'Must use PBKDF2-SHA256 100k');

  // 2. PBKDF2 verify
  assert.equal(await auth.verifyPassword('Yenngoc2810', admin.password_hash), true);
  assert.equal(await auth.verifyPassword('WrongPass!', admin.password_hash), false);

  // Duplicate seed ignored cleanly
  authDb(env).seedAdminUser({
    id: 'admin-dup',
    email: auth.DEFAULT_ADMIN_EMAIL,
    password_hash: admin.password_hash,
    full_name: 'Dup',
  });
  assert.equal(authDb(env).listUsers().length, 1, 'Seeder must remain idempotent');

  // 3. Session signing, verification, tamper rejection
  const secret = auth.getSigningSecret(env);
  const tok = await auth.signSession(
    {
      uid: admin.id,
      email: admin.email,
      name: admin.full_name,
      role: 'admin',
      tv: admin.token_version,
      exp: Date.now() + 60_000,
    },
    secret
  );
  const verified = await auth.verifySession(tok, secret);
  assert.equal(verified?.uid, admin.id);
  assert.equal(verified?.role, 'admin');
  assert.equal(await auth.verifySession(tok.slice(0, -2) + 'xx', secret), null, 'Tampered token must fail');
  assert.equal(await auth.verifySession(tok, 'other-secret'), null, 'Wrong secret must fail');

  // 4. Create User A & User B, test video isolation + Admin visibility
  const pwA = await auth.hashPassword('userAPass123');
  const pwB = await auth.hashPassword('userBPass123');
  const resA = authDb(env).createUser({ id: 'u_a', email: 'a@test.vn', password_hash: pwA, full_name: 'User A', role: 'user' });
  const resB = authDb(env).createUser({ id: 'u_b', email: 'b@test.vn', password_hash: pwB, full_name: 'User B', role: 'user' });
  assert.equal(resA.ok, true);
  assert.equal(resB.ok, true);
  const dup = authDb(env).createUser({ id: 'u_a2', email: 'A@TEST.VN', password_hash: pwA, full_name: 'Dup', role: 'user' });
  assert.equal(dup.ok, false, 'Case-insensitive duplicate email must be rejected');

  catalogDb(env).registerVideo({ engine: 'vetay', video_id: 'v1', owner_id: 'u_a', owner_email: 'a@test.vn', title: 'Video A1' });
  catalogDb(env).registerVideo({ engine: 'kich_tinh', video_id: 'v2', owner_id: 'u_b', owner_email: 'b@test.vn', title: 'Video B1' });
  assert.equal(catalogDb(env).listVideosByOwner('u_a').length, 1);
  assert.equal(catalogDb(env).listVideosByOwner('u_a')[0].video_id, 'v1');
  assert.equal(catalogDb(env).listVideosByOwner('u_b').length, 1);
  assert.equal(catalogDb(env).listAllVideos().length, 2, 'Admin sees all videos');

  // Token version revocation on lock / password reset
  const updatedA = authDb(env).updateUser('u_a', { is_active: false });
  assert.equal(updatedA.is_active, 0);
  assert.equal(updatedA.token_version, 2, 'Locking user must bump token_version');

  // 5. Public & Password-Protected Share Links
  const pubShare = sharesDb(env).upsertShare({
    token: 'pub123456789',
    engine: 'vetay',
    video_id: 'v1',
    owner_id: 'u_a',
    owner_email: 'a@test.vn',
    title: 'Public Share',
    password_hash: null,
    is_active: true,
    expires_at: null,
  });
  assert.equal(pubShare.password_hash, null);
  sharesDb(env).incrementShareView('pub123456789');
  assert.equal(sharesDb(env).getShareByToken('pub123456789').view_count, 1);

  const sharePwHash = await auth.hashPassword('secret456');
  const lockShare = sharesDb(env).upsertShare({
    token: 'lock12345678',
    engine: 'kich_tinh',
    video_id: 'v2',
    owner_id: 'u_b',
    owner_email: 'b@test.vn',
    title: 'Locked Share',
    password_hash: sharePwHash,
    is_active: true,
    expires_at: null,
  });
  assert.equal(await auth.verifyPassword('wrong', lockShare.password_hash), false);
  assert.equal(await auth.verifyPassword('secret456', lockShare.password_hash), true);

  const unlockCookie = await auth.signShareUnlock(lockShare.token, lockShare.updated_at, secret);
  assert.equal(await auth.verifyShareUnlock(unlockCookie, lockShare.token, lockShare.updated_at, secret), true);

  // Changing password bumps updated_at and invalidates old unlock cookie
  await new Promise((r) => setTimeout(r, 15));
  const newSharePwHash = await auth.hashPassword('newSecret789');
  const updatedShare = sharesDb(env).updateShare(lockShare.token, { password_hash: newSharePwHash });
  assert.equal(
    await auth.verifyShareUnlock(unlockCookie, lockShare.token, updatedShare.updated_at, secret),
    false,
    'Old unlock cookie must be rejected after password change'
  );

  // Revoke share
  assert.equal(sharesDb(env).deleteShare('pub123456789'), true);
  assert.equal(sharesDb(env).getShareByToken('pub123456789'), null);

  // 6. 50 concurrent operations across all 3 shards
  await Promise.all(
    Array.from({ length: 50 }, async (_, i) => {
      catalogDb(env).registerVideo({
        engine: 'ke_chuyen',
        video_id: `job${i}`,
        owner_id: i % 2 === 0 ? 'u_a' : 'u_b',
        owner_email: i % 2 === 0 ? 'a@test.vn' : 'b@test.vn',
        title: `Concurrent ${i}`,
      });
      sharesDb(env).incrementShareView(lockShare.token);
      assert.ok(authDb(env).getUserById(admin.id));
    })
  );
  assert.equal(catalogDb(env).listAllVideos().length, 52);
  assert.equal(sharesDb(env).getShareByToken(lockShare.token).view_count, 50);

  console.log('ALL_SQLITE_AUTH_SHARE_CONCURRENCY_TESTS_PASSED');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
