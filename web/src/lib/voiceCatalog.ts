export interface VoiceOptionItem {
  value: string;
  label: string;
}

export interface VoiceOptionGroup {
  label: string;
  options: VoiceOptionItem[];
}

export const DEFAULT_VIENEU_NORTH: string[] = [
  'Hải Đăng',
  'Xuân Vĩnh',
  'Ngọc Huyền',
  'Trúc Ly',
  'Quỳnh Anh',
  'Thiện Minh',
  'Mai Anh',
  'Quốc Tuấn',
  'Phạm Tuyên',
  'Thanh Bình',
  'Minh Đức',
  'Ngọc Linh',
  'Đoan Trang',
  'Thiền Tâm Đức',
  'Adam bựa',
];

export const DEFAULT_VIENEU_SOUTH: string[] = [
  'Quang Sơn',
  'Thái Sơn',
  'Minh Triết',
  'Đức Trí',
  'Adam',
  'Ngọc Trân',
  'Thùy Dung',
  'Thục Đoan',
  'Mỹ Duyên',
  'Kim Thanh',
];

const FEMALE_NAMES = new Set([
  'Đoan Trang',
  'Ngọc Huyền',
  'Trúc Ly',
  'Ngọc Linh',
  'Quỳnh Anh',
  'Mai Anh',
  'Ngọc Trân',
  'Thùy Dung',
  'Thục Đoan',
  'Mỹ Duyên',
  'Kim Thanh',
]);

function formatVieneuLabel(name: string, region: 'Bắc' | 'Nam/Trung'): string {
  const gender = FEMALE_NAMES.has(name) ? 'Nữ' : 'Nam';
  return `${name} (${gender} · ${region})`;
}

/**
 * Xây dựng danh sách giọng đọc đầy đủ theo nhóm cho Ant Design `<Select>`:
 * - Edge Neural tự nhiên (chuẩn nhịp đọc VideoPaint Studio)
 * - 15 giọng VieNeu Miền Bắc
 * - 10 giọng VieNeu Miền Nam & Trung
 * - Giọng nhân bản (Voice Clone) nếu người dùng đã tải lên
 */
export function buildVoiceSelectOptions(
  voices: string[] = [],
  clones: string[] = [],
  opts: { multiRole?: boolean; vieneuPrefix?: string } = {}
): VoiceOptionGroup[] {
  const { multiRole = false, vieneuPrefix = 'vieneu:' } = opts;

  const neuralOpts: VoiceOptionItem[] = [];
  if (multiRole) {
    neuralOpts.push({
      value: 'edge:auto',
      label: 'Tự động phân vai Nam/Nữ — Edge Neural (phát thanh)',
    });
  }
  neuralOpts.push(
    {
      value: 'edge:vi-VN-HoaiMyNeural',
      label: 'Hoài My — Nữ phát thanh (Edge Neural)',
    },
    {
      value: 'edge:vi-VN-NamMinhNeural',
      label: 'Nam Minh — Nam phát thanh (Edge Neural)',
    }
  );

  // Gộp giọng từ server (giong-mau / API) nhưng luôn giữ đầy đủ 25 giọng mặc định
  const northSet = new Set(DEFAULT_VIENEU_NORTH);
  const southSet = new Set(DEFAULT_VIENEU_SOUTH);
  const extras: string[] = [];
  for (const raw of voices || []) {
    const v = String(raw || '').trim();
    if (!v || v.startsWith('edge:') || v.startsWith('clone:') || v.startsWith('vina:')) continue;
    const clean = v.startsWith('vieneu:') ? v.slice(7).trim() : v;
    if (!clean || clean === 'auto' || clean === 'auto:nam' || clean === 'auto:nu') continue;
    if (!northSet.has(clean) && !southSet.has(clean) && !extras.includes(clean)) {
      extras.push(clean);
    }
  }

  // Nhóm hàng đầu: Vina-TTS (Rust · Siêu nhanh 13× · 5 sắc thái gốc + 16 biểu cảm drama)
  const vinaOpts: VoiceOptionItem[] = [];
  if (multiRole) {
    vinaOpts.push({
      value: 'vina:auto',
      label: '★ Tự động phân vai Nam/Nữ — Vina-TTS Cảm Xúc (Khuyên dùng · 13×)',
    });
  } else {
    vinaOpts.push(
      { value: 'vina:auto:nam', label: '★ Tự động Nam Bắc — Vina-TTS Cảm Xúc (Khuyên dùng · 13×)' },
      { value: 'vina:auto:nu', label: '★ Tự động Nữ Bắc — Vina-TTS Cảm Xúc (13×)' }
    );
  }
  for (const name of DEFAULT_VIENEU_NORTH) {
    vinaOpts.push({
      value: `vina:${name}`,
      label: `${formatVieneuLabel(name, 'Bắc')} · Vina-TTS`,
    });
  }
  for (const name of DEFAULT_VIENEU_SOUTH) {
    vinaOpts.push({
      value: `vina:${name}`,
      label: `${formatVieneuLabel(name, 'Nam/Trung')} · Vina-TTS`,
    });
  }

  const northOpts: VoiceOptionItem[] = [];
  if (multiRole) {
    northOpts.push({
      value: 'vieneu:auto',
      label: 'Tự động phân vai Nam/Nữ — VieNeu Python',
    });
  } else {
    northOpts.push(
      { value: 'auto:nam', label: 'Tự động chọn Nam Bắc — VieNeu Python' },
      { value: 'auto:nu', label: 'Tự động chọn Nữ Bắc — VieNeu Python' }
    );
  }
  for (const name of DEFAULT_VIENEU_NORTH) {
    northOpts.push({
      value: `${vieneuPrefix}${name}`,
      label: formatVieneuLabel(name, 'Bắc'),
    });
  }

  const southOpts: VoiceOptionItem[] = DEFAULT_VIENEU_SOUTH.map((name) => ({
    value: `${vieneuPrefix}${name}`,
    label: formatVieneuLabel(name, 'Nam/Trung'),
  }));
  for (const name of extras) {
    southOpts.push({
      value: `${vieneuPrefix}${name}`,
      label: `VieNeu — ${name}`,
    });
  }

  const groups: VoiceOptionGroup[] = [
    { label: '🔥 Giọng Vina-TTS Cảm Xúc (Rust · Siêu nhanh 13× · 5 sắc thái gốc + 16 biểu cảm)', options: vinaOpts },
    { label: '★ Giọng người thật VieNeu v3-Turbo Python (chuẩn VideoPaint)', options: northOpts },
    { label: `🎙 Giọng VieNeu Miền Nam & Trung (${southOpts.length} giọng)`, options: southOpts },
    { label: '⚡ Giọng Edge Neural phổ thông (tạo nhanh, kiểu phát thanh)', options: neuralOpts },
  ];

  if (clones && clones.length > 0) {
    const cloneOpts: VoiceOptionItem[] = [];
    for (const c of clones) {
      cloneOpts.push({ value: `vina:clone:${c}`, label: `Giọng nhân bản (Vina-TTS siêu nhanh): ${c}` });
      cloneOpts.push({ value: `clone:${c}`, label: `Giọng nhân bản (VieNeu): ${c}` });
    }
    groups.push({
      label: `🧬 Giọng nhân bản của bạn (${clones.length})`,
      options: cloneOpts,
    });
  }

  return groups;
}
