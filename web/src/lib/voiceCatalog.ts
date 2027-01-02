export interface VoiceOptionItem {
  value: string;
  label: string;
}

export interface VoiceOptionGroup {
  label: string;
  options: VoiceOptionItem[];
}

export type VoiceStyleId = 'expressive_viral' | 'storyteller_pro' | 'midnight_essay' | 'cinematic_drama' | 'news_anchor' | 'natural';

export const VOICE_STYLE_OPTIONS: VoiceOptionItem[] = [
  { value: 'expressive_viral', label: 'Biểu cảm tự nhiên · Sôi nổi kiểu Creator (Nhịp nhanh, hội thoại 2 vai)' },
  { value: 'natural', label: 'Tự nhiên · Truyền cảm chuẩn phòng thu (Khuyên dùng)' },
  { value: 'storyteller_pro', label: 'Kể chuyện giàu nhịp điệu (nhanh gọn, cuốn hút)' },
  { value: 'midnight_essay', label: 'Radio Đêm Khuya (trầm ấm, tự nhiên)' },
  { value: 'cinematic_drama', label: 'Điện ảnh kịch tính (tương phản trầm - cao sâu)' },
  { value: 'news_anchor', label: 'Phát thanh viên sắc nét (chuẩn bản tin)' },
];

export const VOICE_SPEED_OPTIONS: { value: number; label: string }[] = [
  { value: 0.85, label: 'Chậm sâu lắng (0.85×)' },
  { value: 0.92, label: 'Hơi chậm rõ chữ (0.92×)' },
  { value: 1.0, label: 'Tự nhiên chuẩn nhịp (1.0× · Khuyên dùng)' },
  { value: 1.08, label: 'Nhanh gọn cuốn hút (1.08×)' },
  { value: 1.15, label: 'Nhanh năng động (1.15×)' },
  { value: 1.25, label: 'Rất nhanh (1.25×)' },
  { value: 1.35, label: 'Siêu nhanh (1.35×)' },
];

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
  opts: { multiRole?: boolean; vieneuPrefix?: string; customElevenLabsId?: string; philosophyMode?: boolean } = {}
): VoiceOptionGroup[] {
  const { multiRole = false, vieneuPrefix = 'vieneu:', customElevenLabsId = '', philosophyMode = false } = opts;

  const elOpts: VoiceOptionItem[] = [];
  if (multiRole) {
    elOpts.push({
      value: 'elevenlabs:auto',
      label: '★ Tự động phân vai Nam/Nữ — ElevenLabs v3',
    });
  }
  elOpts.push(
    { value: 'elevenlabs:storyteller', label: 'ElevenLabs · Nam Kể Chuyện Biểu Cảm' },
    { value: 'elevenlabs:narrator_f', label: 'ElevenLabs · Nữ Kể Chuyện Ấm Áp' },
    { value: 'elevenlabs:drama_m', label: 'ElevenLabs · Nam Kịch Tính Năng Động' },
    { value: 'elevenlabs:drama_f', label: 'ElevenLabs · Nữ Sắc Sảo Điện Ảnh' }
  );
  const cleanCustomEl = String(customElevenLabsId || '').trim();
  if (cleanCustomEl) {
    elOpts.push({
      value: `elevenlabs:${cleanCustomEl}`,
      label: `ElevenLabs · Giọng riêng của bạn (${cleanCustomEl.slice(0, 10)})`,
    });
  }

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
    if (!v || v.startsWith('edge:') || v.startsWith('clone:') || v.startsWith('vina:') || v.startsWith('elevenlabs:')) continue;
    const clean = v.startsWith('vieneu:') ? v.slice(7).trim() : v;
    if (!clean || clean === 'auto' || clean === 'auto:nam' || clean === 'auto:nu' || clean === 'auto:nam_bo') continue;
    if (!northSet.has(clean) && !southSet.has(clean) && !extras.includes(clean)) {
      extras.push(clean);
    }
  }

  // Nhóm hàng đầu: Vina-TTS (Rust · Siêu nhanh 13× · 5 sắc thái gốc + 16 biểu cảm drama)
  const vinaOpts: VoiceOptionItem[] = [];
  if (multiRole) {
    vinaOpts.push(
      {
        value: 'vina:auto',
        label: '★ Tự động phân vai Nam/Nữ (Khuyên dùng)',
      },
      {
        value: 'vina:auto:nam_bo',
        label: '★ Tự động Kể Chuyện Miền Nam',
      }
    );
  } else {
    vinaOpts.push(
      { value: 'vina:auto:nam', label: '★ Tự động Nam Bắc (Khuyên dùng)' },
      { value: 'vina:auto:nu', label: '★ Tự động Nữ Bắc' },
      { value: 'vina:auto:nam_bo', label: '★ Tự động Kể Chuyện Miền Nam' }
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
    ...(philosophyMode
      ? [
          {
            label: '🌙 Giọng Triết Lý Đêm Khuya (Đồng nhất · Truyền cảm)',
            options: [
              { value: 'vina:clone:triet_ly_dem_khuya.wav', label: '★ Giọng Triết Lý Đêm Khuya (Giọng mẫu tối ưu)' },
              { value: 'vina:clone:nu_truyen_cam.wav', label: '★ Giọng Nữ Truyền Cảm · Chữa Lành (Tâm sự dịu dàng)' },
              { value: 'vina:Đức Trí', label: 'Đức Trí — Nam Miền Nam Trầm Ấm Radio Đêm Khuya' },
              { value: 'vina:Thái Sơn', label: 'Thái Sơn — Nam Miền Nam Kể Chuyện Sâu Lắng' },
              { value: 'vina:Thiền Tâm Đức', label: 'Thiền Tâm Đức — Nam Miền Bắc Thiền Tĩnh Triết Lý' },
              { value: 'vina:Thanh Bình', label: 'Thanh Bình — Nam Miền Bắc Trầm Ổn Kể Chuyện' },
              { value: 'vina:Thục Đoan', label: 'Thục Đoan — Nữ Miền Nam Dịu Dàng Tâm Sự' },
              { value: 'vina:Ngọc Linh', label: 'Ngọc Linh — Nữ Miền Bắc Trầm Ấm Sâu Lắng' },
            ],
          },
        ]
      : []),
    {
      label: '🔥 Giọng cảm xúc tự nhiên (Khuyên dùng)',
      options: [
        { value: 'clone:cam_xuc_tu_nhien.wav', label: '★ Giọng Biểu Cảm Mẫu · 0đ (Từ sound_train_cam_xuc)' },
        { value: 'vina:clone:nu_truyen_cam.wav', label: '★ Giọng Nữ Truyền Cảm · Chữa Lành (Vina-TTS Clone)' },
        ...vinaOpts,
      ],
    },
    { label: '🎙 Giọng miền Bắc tự nhiên', options: northOpts },
    { label: '🎙 Giọng miền Nam & Trung', options: southOpts },
    { label: '⚡ Giọng đọc nhanh', options: neuralOpts },
  ];

  if (clones && clones.length > 0) {
    const cloneOpts: VoiceOptionItem[] = [];
    for (const c of clones) {
      if (c === 'triet_ly_dem_khuya.wav') {
        cloneOpts.push({
          value: `vina:clone:${c}`,
          label: '★ Giọng Triết Lý Đêm Khuya (Giọng mẫu tối ưu)',
        });
      } else if (c === 'nu_truyen_cam.wav') {
        cloneOpts.push({
          value: `vina:clone:${c}`,
          label: '★ Giọng Nữ Truyền Cảm · Chữa Lành (Tâm sự dịu dàng)',
        });
      } else if (c === 'cam_xuc_tu_nhien.wav') {
        cloneOpts.push({
          value: `vina:clone:${c}`,
          label: '★ Giọng Biểu Cảm Mẫu (Từ sound_train_cam_xuc)',
        });
      } else {
        cloneOpts.push({ value: `vina:clone:${c}`, label: `Giọng nhân bản: ${c}` });
      }
    }
    groups.push({
      label: `🧬 Giọng nhân bản của bạn (${clones.length})`,
      options: cloneOpts,
    });
  }

  return groups;
}
