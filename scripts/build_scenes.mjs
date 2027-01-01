#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const CATALOG_PATH = path.join(ROOT, 'shared', 'scene_catalog.json');
const OUT_JS = path.join(ROOT, 'shared', 'scene_data.js');
const OUT_TS = path.join(ROOT, 'web', 'src', 'data', 'sceneCatalog.ts');
const OUT_STATS_TS = path.join(ROOT, 'web', 'src', 'data', 'sceneStats.ts');
const CHECK_ONLY = process.argv.includes('--check');

const VALID_AMB = new Set(['phong', 'que', 'dem', 'mua', 'xuong', 'pho', 'san_bay', 'may_bay', 'bep', 'hoi_truong', 'cafe']);
const VALID_TIME = new Set(['sang', 'chieu', 'hoang_hon', 'dem', 'mua']);
const VALID_ANGLE = new Set(['wide', 'left', 'right', 'corner', 'hallway', 'balcony', 'counter', 'exterior']);
const VALID_FLOOR = new Set(['wood', 'marble', 'tile', 'asphalt', 'grass', 'sand', 'concrete', 'carpet', 'water', 'stage']);
const VALID_ARCH = new Set([
  'office_suite', 'cafe_dining', 'home_living', 'health_medical',
  'education_campus', 'law_public', 'finance_banking', 'retail_fashion',
  'tech_media_stage', 'transport_travel', 'street_urban_vn', 'nature_rural_vn',
  'industry_logistics', 'sports_wellness', 'hospitality_events', 'mystery_drama_night',
]);
const CJK_RE = /[\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]/;

function fail(msg) {
  console.error(`[build_scenes] ERROR: ${msg}`);
  process.exit(1);
}

if (!fs.existsSync(CATALOG_PATH)) {
  fail(`Missing ${CATALOG_PATH}`);
}

const raw = fs.readFileSync(CATALOG_PATH, 'utf8');
if (CJK_RE.test(raw)) {
  const m = raw.match(CJK_RE);
  fail(`Found disallowed CJK character "${m ? m[0] : ''}" in shared/scene_catalog.json`);
}

const data = JSON.parse(raw);
const niches = data.niches || [];
const scenes = data.scenes || [];

if (niches.length < 42) fail(`Expected at least 42 niches, got ${niches.length}`);
if (scenes.length < 840) fail(`Expected at least 840 base scenes, got ${scenes.length}`);

const nicheIds = new Set();
for (const n of niches) {
  if (!n.id || !n.label) fail(`Invalid niche entry: ${JSON.stringify(n)}`);
  if (nicheIds.has(n.id)) fail(`Duplicate niche id: ${n.id}`);
  if (!VALID_AMB.has(n.ambDefault)) fail(`Invalid ambDefault "${n.ambDefault}" in niche ${n.id}`);
  nicheIds.add(n.id);
}

const seenIds = new Set();
const perNiche = new Map();
const seenSig = new Map();

for (const sc of scenes) {
  if (!sc.id || !/^[a-z0-9_]+$/.test(sc.id)) fail(`Invalid scene id: ${sc.id}`);
  if (seenIds.has(sc.id)) fail(`Duplicate scene id: ${sc.id}`);
  seenIds.add(sc.id);
  if (!nicheIds.has(sc.niche)) fail(`Scene ${sc.id} references unknown niche "${sc.niche}"`);
  if (!VALID_AMB.has(sc.amb)) fail(`Scene ${sc.id} has invalid amb "${sc.amb}"`);
  if (!VALID_TIME.has(sc.time)) fail(`Scene ${sc.id} has invalid time "${sc.time}"`);
  if (!VALID_ANGLE.has(sc.angle)) fail(`Scene ${sc.id} has invalid angle "${sc.angle}"`);
  if (!VALID_FLOOR.has(sc.floor)) fail(`Scene ${sc.id} has invalid floor "${sc.floor}"`);
  if (!VALID_ARCH.has(sc.arch)) fail(`Scene ${sc.id} has invalid arch "${sc.arch}"`);
  if (!Array.isArray(sc.pal) || sc.pal.length !== 3) fail(`Scene ${sc.id} must have 3-color pal`);
  if (!Array.isArray(sc.props) || sc.props.length < 3) fail(`Scene ${sc.id} must have >=3 props`);
  if (!Array.isArray(sc.k) || sc.k.length < 1) fail(`Scene ${sc.id} must have >=1 keyword`);

  perNiche.set(sc.niche, (perNiche.get(sc.niche) || 0) + 1);
  const sig = `${sc.niche}|${sc.angle}|${sc.time}|${sc.floor}|${sc.sign}|${[...sc.props].sort().join(',')}`;
  if (seenSig.has(sig)) {
    fail(`Scene ${sc.id} duplicates visual signature of ${seenSig.get(sig)}: ${sig}`);
  }
  seenSig.set(sig, sc.id);
}

for (const n of niches) {
  const c = perNiche.get(n.id) || 0;
  if (c < 20) fail(`Niche ${n.id} has only ${c} scenes (need >= 20)`);
}

const EXPAND_HELPER_JS = `
const _VP_ALL_TIMES = ['sang', 'chieu', 'hoang_hon', 'dem', 'mua'];
const _VP_ALL_ANGLES = ['wide', 'left', 'right', 'corner', 'hallway', 'balcony', 'counter', 'exterior'];
const _VP_TIME_LABELS = { sang: 'Sáng', chieu: 'Chiều', hoang_hon: 'Hoàng hôn', dem: 'Đêm', mua: 'Mưa' };
const _VP_ANGLE_LABELS = { wide: 'Toàn cảnh', left: 'Góc trái', right: 'Góc phải', corner: 'Góc chéo', hallway: 'Hành lang', balcony: 'Ban công', counter: 'Quầy', exterior: 'Ngoại cảnh' };
const _VP_STYLES = [
  ['am', 'Tông ấm cổ điển', ['#fdf3e3', '#c2692b', '#4b2a16'], 'wood', 'pendant_lights'],
  ['toi', 'Tông tối hiện đại', ['#1e293b', '#334155', '#0f172a'], 'marble', 'street_lamp'],
  ['sang', 'Tông sáng tối giản', ['#f8fafc', '#475569', '#334155'], 'tile', 'potted_plant'],
];
function expandSceneCatalog(base) {
  const out = [];
  for (let i = 0; i < base.length; i++) {
    const sc = base[i];
    out.push(sc);
    const baseKw = (sc.k && sc.k[0]) || sc.ten.toLowerCase();
    // 4 other time-of-day variants
    const otherTimes = _VP_ALL_TIMES.filter((t) => t !== sc.time);
    for (let ti = 0; ti < 4; ti++) {
      const t = otherTimes[ti];
      const dark = (t === 'dem' || t === 'mua') ? 1 : 0;
      const amb = t === 'mua' ? 'mua' : (t === 'dem' && sc.amb === 'phong' ? 'dem' : sc.amb);
      out.push({
        ...sc,
        id: sc.id + '__t_' + t,
        ten: sc.ten + ' · ' + _VP_TIME_LABELS[t],
        time: t,
        dark,
        amb,
        k: [baseKw + ' ' + _VP_TIME_LABELS[t].toLowerCase()],
      });
    }
    // 4 other camera angle variants
    const otherAngles = _VP_ALL_ANGLES.filter((a) => a !== sc.angle);
    for (let ai = 0; ai < 4; ai++) {
      const a = otherAngles[(ai + i) % otherAngles.length];
      out.push({
        ...sc,
        id: sc.id + '__a_' + a,
        ten: sc.ten + ' · ' + _VP_ANGLE_LABELS[a],
        angle: a,
        k: [baseKw + ' ' + _VP_ANGLE_LABELS[a].toLowerCase()],
      });
    }
    // 3 decor style / palette & floor variants
    for (let si = 0; si < _VP_STYLES.length; si++) {
      const [sk, sLabel, sPal, sFloor, extraProp] = _VP_STYLES[si];
      const props = sc.props.includes(extraProp) ? sc.props : [...sc.props, extraProp];
      const dark = sk === 'toi' ? 1 : sc.dark;
      out.push({
        ...sc,
        id: sc.id + '__s_' + sk,
        ten: sc.ten + ' · ' + sLabel,
        pal: sPal,
        floor: sFloor,
        props,
        dark,
        k: [baseKw + ' ' + sLabel.toLowerCase()],
      });
    }
    // 3 cinematic time × angle combos
    for (let ci = 0; ci < 3; ci++) {
      const ct = otherTimes[ci];
      const ca = otherAngles[(ci + i + 3) % otherAngles.length];
      const dark = (ct === 'dem' || ct === 'mua') ? 1 : 0;
      const amb = ct === 'mua' ? 'mua' : (ct === 'dem' && sc.amb === 'phong' ? 'dem' : sc.amb);
      out.push({
        ...sc,
        id: sc.id + '__c_' + ci,
        ten: sc.ten + ' · ' + _VP_TIME_LABELS[ct] + ' · ' + _VP_ANGLE_LABELS[ca],
        time: ct,
        angle: ca,
        dark,
        amb,
        k: [baseKw + ' ' + _VP_TIME_LABELS[ct].toLowerCase() + ' ' + _VP_ANGLE_LABELS[ca].toLowerCase()],
      });
    }
  }
  return out;
}
`;

// Run and verify expanded 10,800+ catalog at build time
const expandFn = new Function(`${EXPAND_HELPER_JS}\nreturn expandSceneCatalog;`)();
const expandedScenes = expandFn(scenes);
if (expandedScenes.length < 10000) fail(`Expected >= 10000 expanded scenes, got ${expandedScenes.length}`);
const expIds = new Set();
const expNames = new Set();
for (const esc of expandedScenes) {
  if (expIds.has(esc.id)) fail(`Duplicate expanded scene id: ${esc.id}`);
  if (expNames.has(esc.ten)) fail(`Duplicate expanded scene name: ${esc.ten}`);
  expIds.add(esc.id);
  expNames.add(esc.ten);
}

const jsContent = `/* AUTO-GENERATED by scripts/build_scenes.mjs from shared/scene_catalog.json. DO NOT EDIT DIRECTLY. */
(function (root) {
${EXPAND_HELPER_JS}
  const _BASE = ${JSON.stringify(scenes)};
  root.VP_SCENE_NICHES = ${JSON.stringify(niches)};
  root.VP_SCENE_BASE = _BASE;
  root.VP_SCENE_CATALOG = expandSceneCatalog(_BASE);
})(typeof window !== 'undefined' ? window : globalThis);
`;

const tsContent = `/* AUTO-GENERATED by scripts/build_scenes.mjs from shared/scene_catalog.json. DO NOT EDIT DIRECTLY. */

export type SceneTime = 'sang' | 'chieu' | 'hoang_hon' | 'dem' | 'mua';
export type SceneAngle = 'wide' | 'left' | 'right' | 'corner' | 'hallway' | 'balcony' | 'counter' | 'exterior';
export type SceneFloor = 'wood' | 'marble' | 'tile' | 'asphalt' | 'grass' | 'sand' | 'concrete' | 'carpet' | 'water' | 'stage';

export interface LifeNiche {
  id: string;
  label: string;
  icon: string;
  ambDefault: string;
}

export interface SceneDefinition {
  id: string;
  ten: string;
  niche: string;
  group: string;
  arch: string;
  time: SceneTime;
  angle: SceneAngle;
  floor: SceneFloor;
  pal: [string, string, string];
  sign: string;
  props: string[];
  amb: string;
  dark: number;
  k: string[];
}

export interface DramaSceneItem {
  id: string;
  keyword: string;
  label: string;
  group: string;
  niche?: string;
  time?: SceneTime;
  angle?: SceneAngle;
  isNew?: boolean;
}

export interface StorySceneItem {
  id: string;
  label: string;
  group: string;
  niche?: string;
  time?: SceneTime;
  angle?: SceneAngle;
  isNew?: boolean;
}

export const LIFE_NICHES: LifeNiche[] = ${JSON.stringify(niches, null, 2)};

export const BASE_SCENE_CATALOG: SceneDefinition[] = ${JSON.stringify(scenes, null, 2)};

const _VP_ALL_TIMES: SceneTime[] = ['sang', 'chieu', 'hoang_hon', 'dem', 'mua'];
const _VP_ALL_ANGLES: SceneAngle[] = ['wide', 'left', 'right', 'corner', 'hallway', 'balcony', 'counter', 'exterior'];
const _VP_TIME_LABELS: Record<SceneTime, string> = { sang: 'Sáng', chieu: 'Chiều', hoang_hon: 'Hoàng hôn', dem: 'Đêm', mua: 'Mưa' };
const _VP_ANGLE_LABELS: Record<SceneAngle, string> = { wide: 'Toàn cảnh', left: 'Góc trái', right: 'Góc phải', corner: 'Góc chéo', hallway: 'Hành lang', balcony: 'Ban công', counter: 'Quầy', exterior: 'Ngoại cảnh' };
const _VP_STYLES: [string, string, [string, string, string], SceneFloor, string][] = [
  ['am', 'Tông ấm cổ điển', ['#fdf3e3', '#c2692b', '#4b2a16'], 'wood', 'pendant_lights'],
  ['toi', 'Tông tối hiện đại', ['#1e293b', '#334155', '#0f172a'], 'marble', 'street_lamp'],
  ['sang', 'Tông sáng tối giản', ['#f8fafc', '#475569', '#334155'], 'tile', 'potted_plant'],
];

function expandSceneCatalog(base: SceneDefinition[]): SceneDefinition[] {
  const out: SceneDefinition[] = [];
  for (let i = 0; i < base.length; i++) {
    const sc = base[i];
    out.push(sc);
    const baseKw = (sc.k && sc.k[0]) || sc.ten.toLowerCase();
    const otherTimes = _VP_ALL_TIMES.filter((t) => t !== sc.time);
    for (let ti = 0; ti < 4; ti++) {
      const t = otherTimes[ti];
      const dark = t === 'dem' || t === 'mua' ? 1 : 0;
      const amb = t === 'mua' ? 'mua' : t === 'dem' && sc.amb === 'phong' ? 'dem' : sc.amb;
      out.push({ ...sc, id: \`\${sc.id}__t_\${t}\`, ten: \`\${sc.ten} · \${_VP_TIME_LABELS[t]}\`, time: t, dark, amb, k: [\`\${baseKw} \${_VP_TIME_LABELS[t].toLowerCase()}\`] });
    }
    const otherAngles = _VP_ALL_ANGLES.filter((a) => a !== sc.angle);
    for (let ai = 0; ai < 4; ai++) {
      const a = otherAngles[(ai + i) % otherAngles.length];
      out.push({ ...sc, id: \`\${sc.id}__a_\${a}\`, ten: \`\${sc.ten} · \${_VP_ANGLE_LABELS[a]}\`, angle: a, k: [\`\${baseKw} \${_VP_ANGLE_LABELS[a].toLowerCase()}\`] });
    }
    for (let si = 0; si < _VP_STYLES.length; si++) {
      const [sk, sLabel, sPal, sFloor, extraProp] = _VP_STYLES[si];
      const props = sc.props.includes(extraProp) ? sc.props : [...sc.props, extraProp];
      const dark = sk === 'toi' ? 1 : sc.dark;
      out.push({ ...sc, id: \`\${sc.id}__s_\${sk}\`, ten: \`\${sc.ten} · \${sLabel}\`, pal: sPal, floor: sFloor, props, dark, k: [\`\${baseKw} \${sLabel.toLowerCase()}\`] });
    }
    for (let ci = 0; ci < 3; ci++) {
      const ct = otherTimes[ci];
      const ca = otherAngles[(ci + i + 3) % otherAngles.length];
      const dark = ct === 'dem' || ct === 'mua' ? 1 : 0;
      const amb = ct === 'mua' ? 'mua' : ct === 'dem' && sc.amb === 'phong' ? 'dem' : sc.amb;
      out.push({ ...sc, id: \`\${sc.id}__c_\${ci}\`, ten: \`\${sc.ten} · \${_VP_TIME_LABELS[ct]} · \${_VP_ANGLE_LABELS[ca]}\`, time: ct, angle: ca, dark, amb, k: [\`\${baseKw} \${_VP_TIME_LABELS[ct].toLowerCase()} \${_VP_ANGLE_LABELS[ca].toLowerCase()}\`] });
    }
  }
  return out;
}

export const SCENE_CATALOG: SceneDefinition[] = expandSceneCatalog(BASE_SCENE_CATALOG);
export const TOTAL_SCENES = SCENE_CATALOG.length;

export const SCENE_BY_ID: Record<string, SceneDefinition> = Object.fromEntries(
  SCENE_CATALOG.map((s) => [s.id, s])
);

export const SCENES_BY_NICHE: Record<string, SceneDefinition[]> = LIFE_NICHES.reduce((acc, n) => {
  acc[n.id] = BASE_SCENE_CATALOG.filter((s) => s.niche === n.id);
  return acc;
}, {} as Record<string, SceneDefinition[]>);

export const DRAMA_SCENES_ALL: DramaSceneItem[] = SCENE_CATALOG.map((s) => ({
  id: \`proc/\${s.id}\`,
  keyword: s.k[0] || s.ten.toLowerCase(),
  label: s.ten,
  group: s.group,
  niche: s.niche,
  time: s.time,
  angle: s.angle,
  isNew: true,
}));

export const STORY_SCENES_ALL: StorySceneItem[] = SCENE_CATALOG.map((s) => ({
  id: s.id,
  label: s.ten,
  group: s.group,
  niche: s.niche,
  time: s.time,
  angle: s.angle,
  isNew: true,
}));

export const SCENE_TIME_LABELS: Record<SceneTime, string> = {
  sang: 'Sáng',
  chieu: 'Chiều',
  hoang_hon: 'Hoàng hôn',
  dem: 'Đêm',
  mua: 'Mưa',
};

export const SCENE_ANGLE_LABELS: Record<SceneAngle, string> = {
  wide: 'Toàn cảnh',
  left: 'Góc trái',
  right: 'Góc phải',
  corner: 'Góc chéo',
  hallway: 'Hành lang',
  balcony: 'Ban công',
  counter: 'Quầy dịch vụ',
  exterior: 'Ngoại cảnh',
};

export function getPromptScenesForNiche(nicheText?: string): string {
  const norm = (nicheText || '').toLowerCase();
  const matched =
    LIFE_NICHES.find(
      (n) =>
        norm.includes(n.id.replace(/_/g, ' ')) ||
        norm.includes(n.label.toLowerCase().split(/[&,]/)[0].trim()) ||
        n.label.toLowerCase().includes(norm.trim() || '__none__')
    ) || null;

  const lines: string[] = [];
  if (matched) {
    const primary = SCENES_BY_NICHE[matched.id] || [];
    lines.push(\`• \${matched.label} (ƯU TIÊN — \${primary.length} bối cảnh gốc × 15 biến thể góc/buổi/tông): \${primary.map((s) => s.k[0]).join(', ')}\`);
  }
  for (const n of LIFE_NICHES) {
    if (matched && n.id === matched.id) continue;
    const sample = (SCENES_BY_NICHE[n.id] || []).slice(0, 6).map((s) => s.k[0]);
    lines.push(\`• \${n.label}: \${sample.join(', ')}\`);
  }
  return lines.join('\\n');
}
`;

const statsContent = `// AUTO-GENERATED by scripts/build_scenes.mjs — DO NOT EDIT MANUALLY.
export const TOTAL_SCENES = ${expandedScenes.length};
export const TOTAL_BASE_SCENES = ${scenes.length};
export const TOTAL_NICHES = ${niches.length};
`;

if (CHECK_ONLY) {
  const curJs = fs.existsSync(OUT_JS) ? fs.readFileSync(OUT_JS, 'utf8') : '';
  const curTs = fs.existsSync(OUT_TS) ? fs.readFileSync(OUT_TS, 'utf8') : '';
  const curStats = fs.existsSync(OUT_STATS_TS) ? fs.readFileSync(OUT_STATS_TS, 'utf8') : '';
  if (curJs !== jsContent) fail('shared/scene_data.js is out of sync. Run: node scripts/build_scenes.mjs');
  if (curTs !== tsContent) fail('web/src/data/sceneCatalog.ts is out of sync. Run: node scripts/build_scenes.mjs');
  if (curStats !== statsContent) fail('web/src/data/sceneStats.ts is out of sync. Run: node scripts/build_scenes.mjs');
  console.log(`[build_scenes] OK: ${expandedScenes.length} expanded scenes (${scenes.length} base × 15) across ${niches.length} niches verified & in sync (0 CJK, 0 duplicates).`);
  process.exit(0);
}

fs.mkdirSync(path.dirname(OUT_JS), { recursive: true });
fs.mkdirSync(path.dirname(OUT_TS), { recursive: true });
fs.writeFileSync(OUT_JS, jsContent, 'utf8');
fs.writeFileSync(OUT_TS, tsContent, 'utf8');
fs.writeFileSync(OUT_STATS_TS, statsContent, 'utf8');
console.log(`[build_scenes] Generated ${expandedScenes.length} expanded scenes (${scenes.length} base × 15) across ${niches.length} niches -> shared/scene_data.js, web/src/data/sceneCatalog.ts & web/src/data/sceneStats.ts`);
