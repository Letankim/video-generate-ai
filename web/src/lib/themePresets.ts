export type StudioThemeId = 'midnight' | 'royal' | 'cyber' | 'emerald' | 'daylight' | 'editorial';

export interface StudioThemePreset {
  id: StudioThemeId;
  name: string;
  subtitle: string;
  isDark: boolean;
  colorPrimary: string;
  primaryTextColor: string;
  colorBgBase: string;
  colorBgLayout: string;
  colorBgContainer: string;
  colorBgElevated: string;
  colorText: string;
  colorTextSecondary: string;
  colorBorder: string;
  headerBg: string;
  siderBg: string;
  menuItemSelectedBg: string;
  menuItemSelectedColor: string;
  codeBg: string;
  codeText: string;
  heroGradient: string;
  badgeGradient: string;
  previewSwatches: [string, string, string];
}

export const STUDIO_THEMES: StudioThemePreset[] = [
  {
    id: 'midnight',
    name: 'Midnight Studio',
    subtitle: 'Xanh đêm hiện đại, dịu mắt cho sản xuất dài giờ',
    isDark: true,
    colorPrimary: '#3b82f6',
    primaryTextColor: '#ffffff',
    colorBgBase: '#0b1120',
    colorBgLayout: '#080e1a',
    colorBgContainer: '#111a2e',
    colorBgElevated: '#17233b',
    colorText: '#f1f5f9',
    colorTextSecondary: '#94a3b8',
    colorBorder: 'rgba(148, 163, 184, 0.22)',
    headerBg: '#0f172a',
    siderBg: '#0b1222',
    menuItemSelectedBg: 'rgba(59, 130, 246, 0.22)',
    menuItemSelectedColor: '#93c5fd',
    codeBg: 'rgba(59, 130, 246, 0.16)',
    codeText: '#93c5fd',
    heroGradient: 'linear-gradient(125deg, #0f172a 0%, #1e1b4b 55%, #1d4ed8 100%)',
    badgeGradient: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)',
    previewSwatches: ['#0b1222', '#111a2e', '#3b82f6'],
  },
  {
    id: 'royal',
    name: 'Royal Cinema',
    subtitle: 'Hổ phách điện ảnh sang trọng, hợp kênh cao cấp',
    isDark: true,
    colorPrimary: '#d97706',
    primaryTextColor: '#ffffff',
    colorBgBase: '#120d16',
    colorBgLayout: '#0d0911',
    colorBgContainer: '#1c1522',
    colorBgElevated: '#261d2e',
    colorText: '#fafaf9',
    colorTextSecondary: '#c7b8c9',
    colorBorder: 'rgba(245, 158, 11, 0.22)',
    headerBg: '#17101d',
    siderBg: '#120c18',
    menuItemSelectedBg: 'rgba(217, 119, 6, 0.24)',
    menuItemSelectedColor: '#fcd34d',
    codeBg: 'rgba(217, 119, 6, 0.2)',
    codeText: '#fde68a',
    heroGradient: 'linear-gradient(125deg, #1c1224 0%, #4c1d3d 55%, #b45309 100%)',
    badgeGradient: 'linear-gradient(135deg, #d97706 0%, #be185d 100%)',
    previewSwatches: ['#120c18', '#1c1522', '#d97706'],
  },
  {
    id: 'cyber',
    name: 'Neon Cyber',
    subtitle: 'Tương phản cao nổi bật, chất sáng tạo & công nghệ',
    isDark: true,
    colorPrimary: '#db2777',
    primaryTextColor: '#ffffff',
    colorBgBase: '#090915',
    colorBgLayout: '#06060f',
    colorBgContainer: '#131328',
    colorBgElevated: '#1d1c3a',
    colorText: '#f8fafc',
    colorTextSecondary: '#b4b8d6',
    colorBorder: 'rgba(236, 72, 153, 0.24)',
    headerBg: '#0d0d1f',
    siderBg: '#080814',
    menuItemSelectedBg: 'rgba(219, 39, 119, 0.24)',
    menuItemSelectedColor: '#f9a8d4',
    codeBg: 'rgba(236, 72, 153, 0.18)',
    codeText: '#fbcfe8',
    heroGradient: 'linear-gradient(125deg, #090915 0%, #3b0764 55%, #db2777 100%)',
    badgeGradient: 'linear-gradient(135deg, #ec4899 0%, #8b5cf6 100%)',
    previewSwatches: ['#080814', '#131328', '#db2777'],
  },
  {
    id: 'emerald',
    name: 'Emerald Pro',
    subtitle: 'Sắc xanh ngọc cân bằng, chuyên nghiệp & tinh tế',
    isDark: true,
    colorPrimary: '#059669',
    primaryTextColor: '#ffffff',
    colorBgBase: '#071612',
    colorBgLayout: '#05100d',
    colorBgContainer: '#0d221c',
    colorBgElevated: '#143028',
    colorText: '#ecfdf5',
    colorTextSecondary: '#9ec4b8',
    colorBorder: 'rgba(16, 185, 129, 0.22)',
    headerBg: '#091b16',
    siderBg: '#061410',
    menuItemSelectedBg: 'rgba(16, 185, 129, 0.22)',
    menuItemSelectedColor: '#6ee7b7',
    codeBg: 'rgba(16, 185, 129, 0.18)',
    codeText: '#a7f3d0',
    heroGradient: 'linear-gradient(125deg, #052e16 0%, #065f46 55%, #0284c7 100%)',
    badgeGradient: 'linear-gradient(135deg, #10b981 0%, #0284c7 100%)',
    previewSwatches: ['#061410', '#0d221c', '#059669'],
  },
  {
    id: 'daylight',
    name: 'Clean Daylight',
    subtitle: 'Nền sáng tối giản, sắc nét cho làm việc ban ngày',
    isDark: false,
    colorPrimary: '#2563eb',
    primaryTextColor: '#ffffff',
    colorBgBase: '#f8fafc',
    colorBgLayout: '#f1f5f9',
    colorBgContainer: '#ffffff',
    colorBgElevated: '#ffffff',
    colorText: '#0f172a',
    colorTextSecondary: '#475569',
    colorBorder: '#e2e8f0',
    headerBg: '#ffffff',
    siderBg: '#ffffff',
    menuItemSelectedBg: '#eff6ff',
    menuItemSelectedColor: '#1d4ed8',
    codeBg: '#eff6ff',
    codeText: '#1e40af',
    heroGradient: 'linear-gradient(125deg, #0f172a 0%, #1d4ed8 55%, #0284c7 100%)',
    badgeGradient: 'linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%)',
    previewSwatches: ['#ffffff', '#f1f5f9', '#2563eb'],
  },
  {
    id: 'editorial',
    name: 'Warm Editorial',
    subtitle: 'Tông kem ấm tạp chí, thân thiện & giàu cảm xúc',
    isDark: false,
    colorPrimary: '#c2410c',
    primaryTextColor: '#ffffff',
    colorBgBase: '#fdf8f3',
    colorBgLayout: '#f5ede3',
    colorBgContainer: '#fffcfa',
    colorBgElevated: '#ffffff',
    colorText: '#1c1917',
    colorTextSecondary: '#57534e',
    colorBorder: '#e7ddd3',
    headerBg: '#fffaf5',
    siderBg: '#faf3eb',
    menuItemSelectedBg: '#ffedd5',
    menuItemSelectedColor: '#9a3412',
    codeBg: '#ffedd5',
    codeText: '#9a3412',
    heroGradient: 'linear-gradient(125deg, #431407 0%, #9a3412 55%, #ea580c 100%)',
    badgeGradient: 'linear-gradient(135deg, #c2410c 0%, #f59e0b 100%)',
    previewSwatches: ['#faf3eb', '#fffcfa', '#c2410c'],
  },
];

const THEME_STORAGE_KEY = 'aivs_theme';

export function getStudioThemeId(): StudioThemeId {
  try {
    const saved = localStorage.getItem(THEME_STORAGE_KEY);
    if (saved && STUDIO_THEMES.some((t) => t.id === saved)) {
      return saved as StudioThemeId;
    }
  } catch {}
  return 'midnight';
}

export function saveStudioThemeId(id: StudioThemeId): void {
  try {
    localStorage.setItem(THEME_STORAGE_KEY, id);
  } catch {}
}

export function getStudioTheme(id: StudioThemeId): StudioThemePreset {
  return STUDIO_THEMES.find((t) => t.id === id) || STUDIO_THEMES[0];
}
