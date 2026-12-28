export type StudioThemeId = 'midnight' | 'royal' | 'cyber' | 'emerald' | 'daylight' | 'editorial';

export interface StudioThemePreset {
  id: StudioThemeId;
  name: string;
  subtitle: string;
  isDark: boolean;
  colorPrimary: string;
  colorBgBase: string;
  colorBgContainer: string;
  headerBg: string;
  siderBg: string;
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
    colorBgBase: '#0b1120',
    colorBgContainer: '#111a2e',
    headerBg: '#0f172a',
    siderBg: '#0b1222',
    heroGradient: 'linear-gradient(125deg, #0f172a 0%, #1e1b4b 55%, #1d4ed8 100%)',
    badgeGradient: 'linear-gradient(135deg, #2563eb 0%, #7c3aed 100%)',
    previewSwatches: ['#0f172a', '#1e1b4b', '#3b82f6'],
  },
  {
    id: 'royal',
    name: 'Royal Cinema',
    subtitle: 'Hổ phách điện ảnh sang trọng, hợp kênh cao cấp',
    isDark: true,
    colorPrimary: '#f59e0b',
    colorBgBase: '#120d16',
    colorBgContainer: '#1c1522',
    headerBg: '#17101d',
    siderBg: '#120c18',
    heroGradient: 'linear-gradient(125deg, #1c1224 0%, #4c1d3d 55%, #b45309 100%)',
    badgeGradient: 'linear-gradient(135deg, #d97706 0%, #be185d 100%)',
    previewSwatches: ['#1c1224', '#4c1d3d', '#f59e0b'],
  },
  {
    id: 'cyber',
    name: 'Neon Cyber',
    subtitle: 'Tương phản cao nổi bật, chất sáng tạo & công nghệ',
    isDark: true,
    colorPrimary: '#ec4899',
    colorBgBase: '#090915',
    colorBgContainer: '#121226',
    headerBg: '#0d0d1f',
    siderBg: '#080814',
    heroGradient: 'linear-gradient(125deg, #090915 0%, #3b0764 55%, #db2777 100%)',
    badgeGradient: 'linear-gradient(135deg, #ec4899 0%, #8b5cf6 100%)',
    previewSwatches: ['#090915', '#3b0764', '#ec4899'],
  },
  {
    id: 'emerald',
    name: 'Emerald Pro',
    subtitle: 'Sắc xanh ngọc cân bằng, chuyên nghiệp & tinh tế',
    isDark: true,
    colorPrimary: '#10b981',
    colorBgBase: '#071612',
    colorBgContainer: '#0d221c',
    headerBg: '#091b16',
    siderBg: '#061410',
    heroGradient: 'linear-gradient(125deg, #052e16 0%, #065f46 55%, #0284c7 100%)',
    badgeGradient: 'linear-gradient(135deg, #10b981 0%, #0284c7 100%)',
    previewSwatches: ['#052e16', '#065f46', '#10b981'],
  },
  {
    id: 'daylight',
    name: 'Clean Daylight',
    subtitle: 'Nền sáng tối giản, sắc nét cho làm việc ban ngày',
    isDark: false,
    colorPrimary: '#2563eb',
    colorBgBase: '#f8fafc',
    colorBgContainer: '#ffffff',
    headerBg: '#ffffff',
    siderBg: '#ffffff',
    heroGradient: 'linear-gradient(125deg, #0f172a 0%, #1d4ed8 55%, #0ea5e9 100%)',
    badgeGradient: 'linear-gradient(135deg, #2563eb 0%, #0ea5e9 100%)',
    previewSwatches: ['#f8fafc', '#1d4ed8', '#0ea5e9'],
  },
  {
    id: 'editorial',
    name: 'Warm Editorial',
    subtitle: 'Tông kem ấm tạp chí, thân thiện & giàu cảm xúc',
    isDark: false,
    colorPrimary: '#c2410c',
    colorBgBase: '#fdf8f3',
    colorBgContainer: '#fffcfa',
    headerBg: '#fffaf5',
    siderBg: '#faf3eb',
    heroGradient: 'linear-gradient(125deg, #431407 0%, #9a3412 55%, #ea580c 100%)',
    badgeGradient: 'linear-gradient(135deg, #c2410c 0%, #f59e0b 100%)',
    previewSwatches: ['#fdf8f3', '#9a3412', '#ea580c'],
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
