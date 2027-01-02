import React, { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react';
import {
  Alert,
  Badge,
  Button,
  ConfigProvider,
  Drawer,
  Dropdown,
  Grid,
  Layout,
  Menu,
  notification,
  Result,
  Select,
  Space,
  Spin,
  Tag,
  theme,
  Typography,
} from 'antd';
import viVN from 'antd/locale/vi_VN';
import {
  BgColorsOutlined,
  BulbOutlined,
  CloudSyncOutlined,
  DashboardOutlined,
  DatabaseOutlined,
  EditOutlined,
  FolderOpenOutlined,
  GlobalOutlined,
  LoadingOutlined,
  LockOutlined,
  LogoutOutlined,
  MenuOutlined,
  RocketOutlined,
  ScissorOutlined,
  SettingOutlined,
  TeamOutlined,
  UserOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons';
import { apiFetch, MeResponse, MusicTrack, RenderRun, VIDEO_ENGINE_OPTIONS, VideoEngineKey, VideoItem } from './lib/api';
import {
  getStudioTheme,
  getStudioThemeId,
  saveStudioThemeId,
  STUDIO_THEMES,
  StudioThemeId,
} from './lib/themePresets';
import { LoginModal } from './components/LoginModal';
import { RenderQueueDrawer } from './components/RenderQueueDrawer';
const DashboardPage = lazy(() => import('./pages/DashboardPage').then((m) => ({ default: m.DashboardPage })));
const WhiteboardStudio = lazy(() => import('./pages/WhiteboardStudio').then((m) => ({ default: m.WhiteboardStudio })));
const StoryStudio = lazy(() => import('./pages/StoryStudio').then((m) => ({ default: m.StoryStudio })));
const DramaStudio = lazy(() => import('./pages/DramaStudio').then((m) => ({ default: m.DramaStudio })));
const Anime3DStudio = lazy(() => import('./pages/Anime3DStudio').then((m) => ({ default: m.Anime3DStudio })));
const NewsBroadcastStudio = lazy(() => import('./pages/NewsBroadcastStudio').then((m) => ({ default: m.NewsBroadcastStudio })));
const NeonPhilosophyStudio = lazy(() => import('./pages/NeonPhilosophyStudio').then((m) => ({ default: m.NeonPhilosophyStudio })));
const ShotCraftStudio = lazy(() => import('./pages/ShotCraftStudio').then((m) => ({ default: m.ShotCraftStudio })));
const PaperCutStudio = lazy(() => import('./pages/PaperCutStudio').then((m) => ({ default: m.PaperCutStudio })));
const MediaLibraryPage = lazy(() => import('./pages/MediaLibraryPage').then((m) => ({ default: m.MediaLibraryPage })));
const AssetsManagerPage = lazy(() => import('./pages/AssetsManagerPage').then((m) => ({ default: m.AssetsManagerPage })));
const SettingsPage = lazy(() => import('./pages/SettingsPage').then((m) => ({ default: m.SettingsPage })));
const AdminUsersPage = lazy(() => import('./pages/AdminUsersPage').then((m) => ({ default: m.AdminUsersPage })));
const ShareViewerPage = lazy(() => import('./pages/ShareViewerPage').then((m) => ({ default: m.ShareViewerPage })));

const { Header, Sider, Content } = Layout;

function activeJobsKeyFor(userId?: string): string {
  return `aivs_active_jobs_${userId || 'anon'}`;
}

function loadSavedActiveJobs(userId?: string): Partial<Record<VideoItem['engine'], string>> {
  try {
    return JSON.parse(localStorage.getItem(activeJobsKeyFor(userId)) || '{}') || {};
  } catch {
    return {};
  }
}

const ME_CACHE_KEY = 'aivs_me_cache';
const META_CACHE_KEY = 'aivs_meta_cache';

function loadCachedMe(): MeResponse | null {
  try {
    const raw = sessionStorage.getItem(ME_CACHE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as MeResponse;
    return parsed?.authed ? parsed : null;
  } catch {
    return null;
  }
}

function loadCachedMeta(): { musicList: MusicTrack[]; voices: string[]; clones: string[] } | null {
  try {
    const raw = sessionStorage.getItem(META_CACHE_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

const TITLES: Record<string, string> = {
  dashboard: 'Tổng quan Studio',
  vetay: 'HD Vẽ Tay Studio',
  ke_chuyen: 'Kể Chuyện 2D Studio',
  kich_tinh: 'Phim Kịch Tính Studio',
  ban_tin: 'Bản Tin & Tài Liệu Studio',
  triet_ly: 'Triết Lý Studio',
  shotcraft: 'ShotCraft Motion Studio',
  cat_giay: 'Cắt Giấy Studio',
  anime: 'Anime 3D Studio',
  library: 'Thư viện Video',
  assets: 'Kho Tài nguyên & Giọng đọc',
  admin: 'Quản trị Tài khoản',
  settings: 'Thương hiệu & Giao diện',
};

export const App: React.FC = () => {
  const [themeId, setThemeId] = useState<StudioThemeId>(getStudioThemeId);
  const activeTheme = getStudioTheme(themeId);
  const dark = activeTheme.isDark;
  const screens = Grid.useBreakpoint();
  const isDesktop = screens.lg !== false;
  const [collapsed, setCollapsed] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  const handleChangeTheme = useCallback((nextId: StudioThemeId) => {
    setThemeId(nextId);
    saveStudioThemeId(nextId);
  }, []);

  useEffect(() => {
    const root = document.documentElement.style;
    root.setProperty('--hero-gradient', activeTheme.heroGradient);
    root.setProperty('--badge-gradient', activeTheme.badgeGradient);
    root.setProperty('--studio-code-bg', activeTheme.codeBg);
    root.setProperty('--studio-code-text', activeTheme.codeText);
    root.setProperty('--studio-text', activeTheme.colorText);
    root.setProperty('--studio-border', activeTheme.colorBorder);
    root.setProperty('--studio-bg-layout', activeTheme.colorBgLayout);
  }, [activeTheme]);
  const [activeKey, setActiveKey] = useState('dashboard');
  const cachedMeInit = useRef<MeResponse | null>(loadCachedMe()).current;
  const cachedMetaInit = useRef(loadCachedMeta()).current;
  const [me, setMe] = useState<MeResponse | null>(cachedMeInit);
  const [checked, setChecked] = useState(!!cachedMeInit);
  const [videos, setVideos] = useState<VideoItem[]>([]);
  const [musicList, setMusicList] = useState<MusicTrack[]>(cachedMetaInit?.musicList || []);
  const [voices, setVoices] = useState<string[]>(cachedMetaInit?.voices || []);
  const [clones, setClones] = useState<string[]>(cachedMetaInit?.clones || []);
  const [runs, setRuns] = useState<RenderRun[]>([]);
  const [queueOpen, setQueueOpen] = useState(false);
  const [activeJobs, setActiveJobs] = useState<Partial<Record<VideoItem['engine'], string>>>({});
  const prevRunningRef = useRef<Set<number>>(new Set());
  const hasRunningRef = useRef(false);
  const pollTimerRef = useRef<number | null>(null);
  const [api, contextHolder] = notification.useNotification();
  const shareMatch =
    typeof window !== 'undefined'
      ? window.location.pathname.match(/^\/share\/([A-Za-z0-9_-]{6,64})\/?$/)
      : null;

  const saveActiveJob = useCallback((engine: VideoItem['engine'], jobId: string | null) => {
    if (jobId) hasRunningRef.current = true;
    const key = activeJobsKeyFor(me?.user?.id);
    setActiveJobs((prev) => {
      const next = { ...prev };
      if (jobId) next[engine] = jobId;
      else delete next[engine];
      localStorage.setItem(key, JSON.stringify(next));
      return next;
    });
  }, [me?.user?.id]);

  const loadMe = useCallback(async () => {
    try {
      const res = await apiFetch<MeResponse>('/api/me');
      setMe(res);
      try {
        if (res?.authed) sessionStorage.setItem(ME_CACHE_KEY, JSON.stringify(res));
        else sessionStorage.removeItem(ME_CACHE_KEY);
      } catch {}
    } catch {
      setMe(null);
      try {
        sessionStorage.removeItem(ME_CACHE_KEY);
      } catch {}
    } finally {
      setChecked(true);
    }
  }, []);

  const loadVideos = useCallback(async (all = false) => {
    const q = all ? '?het=1' : '';
    try {
      const res = await apiFetch<{ items: VideoItem[] }>(`/api/videos${q}`);
      if (Array.isArray(res.items)) {
        setVideos(res.items);
      }
    } catch {
      // Fallback safely if endpoint temporarily unavailable
    }
  }, []);

  const loadMeta = useCallback(async () => {
    const [m, g] = await Promise.allSettled([
      apiFetch<{ list: MusicTrack[] }>('/api/nhac'),
      apiFetch<{ voices: string[]; clones: string[] }>('/api/giong'),
    ]);
    const nextMusic = m.status === 'fulfilled' ? m.value.list || [] : musicList;
    const nextVoices = g.status === 'fulfilled' ? g.value.voices || [] : voices;
    const nextClones = g.status === 'fulfilled' ? g.value.clones || [] : clones;
    if (m.status === 'fulfilled') setMusicList(nextMusic);
    if (g.status === 'fulfilled') {
      setVoices(nextVoices);
      setClones(nextClones);
    }
    try {
      sessionStorage.setItem(
        META_CACHE_KEY,
        JSON.stringify({ musicList: nextMusic, voices: nextVoices, clones: nextClones })
      );
    } catch {}
  }, []);

  const loadRuns = useCallback(async () => {
    try {
      const res = await apiFetch<{ runs: RenderRun[] }>('/api/runs');
      const list = res.runs || [];
      setRuns(list);

      // Notify whenever a previously running job completes
      const nowRunning = new Set<number>();
      for (const r of list) {
        if (r.status !== 'completed') {
          nowRunning.add(r.runId);
        } else if (prevRunningRef.current.has(r.runId)) {
          if (r.conclusion === 'success') {
            loadVideos();
            api.success({
              message: r.engine === 'nghe_thu' ? 'Đã tạo xong 25 mẫu nghe thử giọng!' : `Video #${r.id} đã dựng xong!`,
              description: r.engine === 'nghe_thu'
                ? 'Vào mục Tài nguyên & Giọng đọc để nghe thử.'
                : 'Bấm để mở Thư viện Video xem & tải MP4 ngay.',
              duration: 10,
              btn: (
                <Button
                  type="primary"
                  size="small"
                  onClick={() => setActiveKey(r.engine === 'nghe_thu' ? 'assets' : 'library')}
                >
                  {r.engine === 'nghe_thu' ? 'Mở Giọng đọc' : 'Mở Thư viện'}
                </Button>
              ),
            });
          } else {
            api.error({
              message: `Tác vụ #${r.id} tạm gián đoạn`,
              description: 'Mở mục Tiến trình để kiểm tra hoặc thử tạo lại.',
              duration: 10,
            });
          }
        }
      }
      prevRunningRef.current = nowRunning;
      hasRunningRef.current = nowRunning.size > 0;

      // Also restore any currently-running job per engine if not already shown
      setActiveJobs((prev) => {
        const next = { ...prev };
        let changed = false;
        for (const r of list) {
          if (r.engine !== 'nghe_thu' && r.status !== 'completed' && !next[r.engine]) {
            next[r.engine] = r.id;
            changed = true;
          }
        }
        if (changed) localStorage.setItem(activeJobsKeyFor(me?.user?.id), JSON.stringify(next));
        return changed ? next : prev;
      });
    } catch {}
  }, [api, loadVideos, me?.user?.id]);

  useEffect(() => {
    if (shareMatch) return;
    loadMe();
  }, [loadMe, !!shareMatch]);

  useEffect(() => {
    if (!me?.authed || shareMatch) return;
    setActiveJobs(loadSavedActiveJobs(me?.user?.id));
    loadVideos();
    loadMeta();

    let cancelled = false;
    const scheduleNext = () => {
      if (cancelled) return;
      if (pollTimerRef.current !== null) window.clearTimeout(pollTimerRef.current);
      const delayMs = hasRunningRef.current ? 8000 : 45000;
      pollTimerRef.current = window.setTimeout(async () => {
        if (cancelled) return;
        if (document.visibilityState === 'visible') {
          await loadRuns();
        }
        scheduleNext();
      }, delayMs);
    };

    const handleVisibility = () => {
      if (document.visibilityState === 'visible' && !cancelled) {
        loadRuns().finally(scheduleNext);
      }
    };

    loadRuns().finally(scheduleNext);
    document.addEventListener('visibilitychange', handleVisibility);
    return () => {
      cancelled = true;
      if (pollTimerRef.current !== null) window.clearTimeout(pollTimerRef.current);
      document.removeEventListener('visibilitychange', handleVisibility);
    };
  }, [me?.authed, me?.user?.id, loadVideos, loadMeta, loadRuns, !!shareMatch]);

  const handleLogout = async () => {
    await apiFetch('/api/logout', { method: 'POST' }).catch(() => {});
    try {
      sessionStorage.removeItem(ME_CACHE_KEY);
      sessionStorage.removeItem(META_CACHE_KEY);
    } catch {}
    setVideos([]);
    setRuns([]);
    setActiveJobs({});
    setActiveKey('dashboard');
    setMe((prev) => (prev ? { ...prev, authed: false, user: null } : prev));
  };

  if (shareMatch) {
    return (
      <ConfigProvider locale={viVN}>
        <Suspense
          fallback={
            <div className="login-backdrop">
              <Spin size="large" tip="Đang mở video chia sẻ..." />
            </div>
          }
        >
          <ShareViewerPage token={shareMatch[1]} />
        </Suspense>
      </ConfigProvider>
    );
  }

  const runningCount = runs.filter((r) => r.status !== 'completed').length;
  const isAdmin = me?.user?.role === 'admin';
  const curUser = me?.user;
  const isEngineAllowed = (eng: VideoEngineKey) => {
    if (!curUser || isAdmin) return true;
    const list = curUser.allowedEngines;
    if (!list || list.length === 0) return true;
    return list.includes(eng);
  };
  const usedCount = curUser?.videosUsed ?? 0;
  const limitCount = curUser?.videoLimit ?? null;
  const quotaReached = !isAdmin && limitCount !== null && limitCount > 0 && usedCount >= limitCount;
  const accountExpired = !isAdmin && !!curUser?.isExpired;
  const hasQuotaBadge = !isAdmin && !!curUser && (curUser.plan === 'trial' || (limitCount !== null && limitCount > 0) || accountExpired);
  const studioKeys: VideoEngineKey[] = ['vetay', 'ke_chuyen', 'kich_tinh', 'ban_tin', 'triet_ly', 'shotcraft', 'cat_giay', 'anime'];
  const isCurrentLocked = studioKeys.includes(activeKey as VideoEngineKey) && !isEngineAllowed(activeKey as VideoEngineKey);

  useEffect(() => {
    if (isCurrentLocked) setActiveKey('dashboard');
  }, [isCurrentLocked]);

  const studioNavItems = [
    { key: 'vetay' as VideoEngineKey, icon: <EditOutlined />, label: 'HD Vẽ Tay' },
    { key: 'ke_chuyen' as VideoEngineKey, icon: <BgColorsOutlined />, label: 'Kể Chuyện 2D' },
    { key: 'kich_tinh' as VideoEngineKey, icon: <VideoCameraOutlined />, label: 'Phim Kịch Tính' },
    { key: 'ban_tin' as VideoEngineKey, icon: <GlobalOutlined />, label: 'Bản Tin & Tài Liệu' },
    { key: 'triet_ly' as VideoEngineKey, icon: <BulbOutlined />, label: 'Triết Lý' },
    { key: 'shotcraft' as VideoEngineKey, icon: <VideoCameraOutlined />, label: 'ShotCraft Motion' },
    { key: 'cat_giay' as VideoEngineKey, icon: <ScissorOutlined />, label: 'Cắt Giấy' },
    { key: 'anime' as VideoEngineKey, icon: <RocketOutlined />, label: 'Anime 3D' },
  ].filter((item) => isEngineAllowed(item.key));

  const navItems = [
    { key: 'dashboard', icon: <DashboardOutlined />, label: 'Tổng quan' },
    ...(studioNavItems.length > 0 ? [{ type: 'divider' as const }, ...studioNavItems] : []),
    { type: 'divider' as const },
    { key: 'library', icon: <FolderOpenOutlined />, label: 'Thư viện Video' },
    { key: 'assets', icon: <DatabaseOutlined />, label: 'Tài nguyên & Giọng' },
    ...(isAdmin ? [{ key: 'admin', icon: <TeamOutlined />, label: 'Quản trị Tài khoản' }] : []),
    { key: 'settings', icon: <SettingOutlined />, label: 'Cài đặt' },
  ];

  return (
    <ConfigProvider
      locale={viVN}
      theme={{
        algorithm: dark ? theme.darkAlgorithm : theme.defaultAlgorithm,
        token: {
          colorPrimary: activeTheme.colorPrimary,
          colorBgBase: activeTheme.colorBgBase,
          colorBgLayout: activeTheme.colorBgLayout,
          colorBgContainer: activeTheme.colorBgContainer,
          colorBgElevated: activeTheme.colorBgElevated,
          colorText: activeTheme.colorText,
          colorTextSecondary: activeTheme.colorTextSecondary,
          colorBorder: activeTheme.colorBorder,
          colorBorderSecondary: activeTheme.colorBorder,
          borderRadius: 10,
          fontFamily: "'Be Vietnam Pro', system-ui, -apple-system, sans-serif",
        },
        components: {
          Layout: {
            siderBg: activeTheme.siderBg,
            headerBg: activeTheme.headerBg,
            bodyBg: activeTheme.colorBgLayout,
            triggerBg: activeTheme.headerBg,
            triggerColor: activeTheme.colorText,
          },
          Menu: {
            darkItemBg: 'transparent',
            darkSubMenuItemBg: 'transparent',
            itemBg: 'transparent',
            darkItemSelectedBg: activeTheme.menuItemSelectedBg,
            itemSelectedBg: activeTheme.menuItemSelectedBg,
            darkItemColor: activeTheme.colorTextSecondary,
            darkItemSelectedColor: activeTheme.menuItemSelectedColor,
            itemColor: activeTheme.colorTextSecondary,
            itemSelectedColor: activeTheme.menuItemSelectedColor,
          },
          Button: {
            primaryColor: activeTheme.primaryTextColor,
          },
          Card: {
            headerBg: 'transparent',
          },
        },
      }}
    >
      {contextHolder}
      {!checked ? (
        <div className="login-backdrop">
          <Typography.Text style={{ color: '#fff' }}>Đang khởi động AI Video Studio...</Typography.Text>
        </div>
      ) : !me?.authed ? (
        <LoginModal me={me} onSuccess={loadMe} />
      ) : (
        <Layout className="studio-shell">
          {isDesktop ? (
            <Sider
              collapsible
              collapsed={collapsed}
              onCollapse={setCollapsed}
              width={248}
              theme={dark ? 'dark' : 'light'}
              style={{
                background: activeTheme.siderBg,
                borderRight: dark ? '1px solid rgba(148,163,184,0.12)' : '1px solid #e5e7eb',
              }}
            >
              <div className="studio-logo" style={{ color: activeTheme.colorText }}>
                <img
                  src="/icon-180.png"
                  alt="AI Video Studio Pro"
                  style={{ width: 34, height: 34, minWidth: 34, borderRadius: 10, boxShadow: '0 6px 18px rgba(37,99,235,0.32)' }}
                />
                {!collapsed && <span style={{ color: activeTheme.colorText }}>Studio Pro</span>}
              </div>
              <Menu
                mode="inline"
                theme={dark ? 'dark' : 'light'}
                selectedKeys={[activeKey]}
                onClick={({ key }) => setActiveKey(key)}
                items={navItems}
              />
            </Sider>
          ) : (
            <Drawer
              placement="left"
              width={260}
              open={mobileNavOpen}
              onClose={() => setMobileNavOpen(false)}
              title={
                <Space size={10}>
                  <img
                    src="/icon-180.png"
                    alt="AI Video Studio Pro"
                    style={{ width: 28, height: 28, borderRadius: 8 }}
                  />
                  <span>Studio Pro</span>
                </Space>
              }
              styles={{
                body: { padding: 0, background: activeTheme.siderBg },
                header: { background: activeTheme.siderBg, borderBottom: `1px solid ${activeTheme.colorBorder}` },
              }}
            >
              <Menu
                mode="inline"
                theme={dark ? 'dark' : 'light'}
                selectedKeys={[activeKey]}
                onClick={({ key }) => {
                  setActiveKey(key);
                  setMobileNavOpen(false);
                }}
                items={navItems}
              />
            </Drawer>
          )}
          <Layout className="studio-main-layout">
            <Header
              className="studio-header"
              style={{
                height: 'auto',
                minHeight: 64,
                lineHeight: 1.4,
                padding: '10px 20px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: 10,
                background: activeTheme.headerBg,
                borderBottom: `1px solid ${activeTheme.colorBorder}`,
              }}
            >
              <Space wrap size={8} style={{ minWidth: 0 }}>
                {!isDesktop && (
                  <Button
                    icon={<MenuOutlined />}
                    aria-label="Mở menu điều hướng"
                    onClick={() => setMobileNavOpen(true)}
                  />
                )}
                <Typography.Title level={4} style={{ margin: 0, lineHeight: 1.3 }}>
                  {TITLES[activeKey]}
                </Typography.Title>
                {screens.sm !== false && (
                  <Tag color="gold" style={{ fontWeight: 600, margin: 0 }}>Studio Pro</Tag>
                )}
              </Space>
              <Space wrap size={8}>
                {hasQuotaBadge && (
                  <Tag
                    color={accountExpired || quotaReached ? 'error' : 'gold'}
                    style={{ margin: 0, fontWeight: 600 }}
                  >
                    {accountExpired
                      ? 'Tài khoản đã hết hạn'
                      : limitCount
                      ? `Còn ${Math.max(0, limitCount - usedCount)}/${limitCount} video`
                      : 'Tài khoản Dùng thử'}
                  </Tag>
                )}
                <Select
                  size="small"
                  value={themeId}
                  onChange={(v) => handleChangeTheme(v as StudioThemeId)}
                  style={{ width: 146 }}
                  aria-label="Chọn giao diện Studio"
                  options={STUDIO_THEMES.map((t) => ({
                    value: t.id,
                    label: (
                      <Space size={6}>
                        <span
                          style={{
                            width: 10,
                            height: 10,
                            borderRadius: '50%',
                            background: t.colorPrimary,
                            display: 'inline-block',
                          }}
                        />
                        <span style={{ fontSize: 12 }}>{t.name}</span>
                      </Space>
                    ),
                  }))}
                />
                <Badge count={runningCount} size="small" color={runningCount > 0 ? activeTheme.colorPrimary : undefined}>
                  <Button
                  size={isDesktop ? 'middle' : 'small'}
                  icon={runningCount > 0 ? <LoadingOutlined /> : <CloudSyncOutlined />}
                  type={runningCount > 0 ? 'primary' : 'default'}
                  ghost={runningCount > 0}
                  onClick={() => {
                    loadRuns();
                    setQueueOpen(true);
                  }}
                >
                  {runningCount > 0 ? `Đang dựng (${runningCount})` : 'Tiến trình'}
                </Button>
                </Badge>
                {me?.user && (
                  <Dropdown
                    trigger={['click']}
                    placement="bottomRight"
                    menu={{
                      items: [
                        {
                          key: 'account-info',
                          disabled: true,
                          label: (
                            <div style={{ lineHeight: 1.35, paddingBlock: 2, cursor: 'default' }}>
                              <div style={{ fontWeight: 600, color: activeTheme.colorText }}>{me.user.fullName || me.user.email}</div>
                              <div style={{ fontSize: 12, color: activeTheme.colorTextSecondary }}>
                                {me.user.email} · {isAdmin ? 'Admin' : 'Thành viên'}
                              </div>
                            </div>
                          ),
                        },
                        { type: 'divider' },
                        {
                          key: 'settings',
                          icon: <SettingOutlined />,
                          label: 'Thương hiệu & Giao diện',
                          onClick: () => setActiveKey('settings'),
                        },
                        ...(isAdmin
                          ? [
                              {
                                key: 'admin',
                                icon: <TeamOutlined />,
                                label: 'Quản trị Tài khoản',
                                onClick: () => setActiveKey('admin'),
                              },
                            ]
                          : []),
                        { type: 'divider' },
                        {
                          key: 'logout',
                          icon: <LogoutOutlined />,
                          label: 'Đăng xuất',
                          danger: true,
                          onClick: handleLogout,
                        },
                      ],
                    }}
                  >
                    <Button
                      size={isDesktop ? 'middle' : 'small'}
                      icon={<UserOutlined />}
                      style={{ maxWidth: screens.md !== false ? 210 : undefined }}
                      title={`${me.user.fullName} (${me.user.email})`}
                    >
                      {screens.md !== false ? (
                        <span style={{ display: 'inline-block', maxWidth: 145, overflow: 'hidden', textOverflow: 'ellipsis', verticalAlign: 'bottom' }}>
                          {me.user.email}
                        </span>
                      ) : null}
                    </Button>
                  </Dropdown>
                )}
              </Space>
            </Header>
            <Content className="studio-content">
              {(accountExpired || quotaReached) && activeKey !== 'library' && activeKey !== 'settings' && (
                <Alert
                  type={accountExpired ? 'error' : 'warning'}
                  showIcon
                  style={{ marginBottom: 16 }}
                  message={
                    accountExpired
                      ? 'Tài khoản dùng thử của bạn đã hết hạn sử dụng'
                      : `Bạn đã dùng hết hạn mức tạo video (${usedCount}/${limitCount} video)`
                  }
                  description="Bạn vẫn có thể xem, chia sẻ và tải về các video đã tạo trong Thư viện. Vui lòng liên hệ quản trị viên để gia hạn hoặc nâng cấp gói."
                  action={
                    <Button size="small" onClick={() => setActiveKey('library')}>
                      Mở Thư viện
                    </Button>
                  }
                />
              )}
              {isCurrentLocked ? (
                <Result
                  status="403"
                  icon={<LockOutlined />}
                  title={`Chưa mở quyền tạo video ${VIDEO_ENGINE_OPTIONS.find((x) => x.value === activeKey)?.label || ''}`}
                  subTitle="Tài khoản của bạn hiện chỉ mở một số Studio nhất định. Bạn có thể chuyển sang các Studio đã mở bên dưới hoặc liên hệ quản trị viên để nâng cấp."
                  extra={
                    <Space wrap>
                      {VIDEO_ENGINE_OPTIONS.filter((opt) => isEngineAllowed(opt.value)).map((opt) => (
                        <Button key={opt.value} type="primary" onClick={() => setActiveKey(opt.value)}>
                          Mở {opt.label}
                        </Button>
                      ))}
                      <Button onClick={() => setActiveKey('dashboard')}>Về Tổng quan</Button>
                    </Space>
                  }
                />
              ) : (
              <Suspense
                fallback={
                  <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', minHeight: 280 }}>
                    <Spin size="large" tip="Đang tải Studio..." />
                  </div>
                }
              >
              {activeKey === 'dashboard' && (
                <DashboardPage
                  me={me}
                  videos={videos}
                  runs={runs}
                  themeName={activeTheme.name}
                  onOpenQueue={() => setQueueOpen(true)}
                  onNavigate={setActiveKey}
                />
              )}
              {activeKey === 'vetay' && (
                <WhiteboardStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.vetay || null}
                  onJobStarted={(id) => {
                    saveActiveJob('vetay', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('vetay', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'ke_chuyen' && (
                <StoryStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.ke_chuyen || null}
                  onJobStarted={(id) => {
                    saveActiveJob('ke_chuyen', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('ke_chuyen', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'kich_tinh' && (
                <DramaStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.kich_tinh || null}
                  onJobStarted={(id) => {
                    saveActiveJob('kich_tinh', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('kich_tinh', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'ban_tin' && (
                <NewsBroadcastStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.ban_tin || null}
                  onJobStarted={(id) => {
                    saveActiveJob('ban_tin', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('ban_tin', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'triet_ly' && (
                <NeonPhilosophyStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.triet_ly || null}
                  onJobStarted={(id) => {
                    saveActiveJob('triet_ly', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('triet_ly', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'shotcraft' && (
                <ShotCraftStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.shotcraft || null}
                  onJobStarted={(id) => {
                    saveActiveJob('shotcraft', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('shotcraft', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'cat_giay' && (
                <PaperCutStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  activeJob={activeJobs.cat_giay || null}
                  onJobStarted={(id) => {
                    saveActiveJob('cat_giay', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('cat_giay', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'anime' && (
                <Anime3DStudio
                  me={me}
                  musicList={musicList}
                  activeJob={activeJobs.anime || null}
                  onJobStarted={(id) => {
                    saveActiveJob('anime', id);
                    loadRuns();
                    loadMe();
                  }}
                  onJobReset={() => saveActiveJob('anime', null)}
                  onVideoCreated={() => loadVideos()}
                  onOpenSettings={() => setActiveKey('settings')}
                />
              )}
              {activeKey === 'library' && <MediaLibraryPage me={me} videos={videos} onRefresh={loadVideos} />}
              {activeKey === 'assets' && (
                <AssetsManagerPage musicList={musicList} clones={clones} onReloadMeta={loadMeta} />
              )}
              {activeKey === 'admin' && isAdmin && <AdminUsersPage currentUserId={me?.user?.id} />}
              {activeKey === 'settings' && (
                <SettingsPage me={me} themeId={themeId} onChangeTheme={handleChangeTheme} />
              )}
              </Suspense>
              )}
            </Content>
          </Layout>
          <RenderQueueDrawer
            open={queueOpen}
            onClose={() => setQueueOpen(false)}
            runs={runs}
            onRefresh={loadRuns}
            onOpenLibrary={() => setActiveKey('library')}
            onOpenVoices={() => setActiveKey('assets')}
            onRetryStarted={(eng, id) => {
              if (eng !== 'nghe_thu') saveActiveJob(eng, id);
              loadRuns();
            }}
          />
        </Layout>
      )}
    </ConfigProvider>
  );
};
