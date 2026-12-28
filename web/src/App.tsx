import React, { useCallback, useEffect, useState } from 'react';
import {
  Button,
  ConfigProvider,
  Layout,
  Menu,
  Space,
  Switch,
  Tag,
  theme,
  Typography,
} from 'antd';
import viVN from 'antd/locale/vi_VN';
import {
  BgColorsOutlined,
  DashboardOutlined,
  EditOutlined,
  FolderOpenOutlined,
  LogoutOutlined,
  MoonOutlined,
  RocketOutlined,
  SettingOutlined,
  SunOutlined,
  VideoCameraAddOutlined,
  VideoCameraOutlined,
  DatabaseOutlined,
} from '@ant-design/icons';
import { apiFetch, MeResponse, MusicTrack, VideoItem } from './lib/api';
import { LoginModal } from './components/LoginModal';
import { DashboardPage } from './pages/DashboardPage';
import { WhiteboardStudio } from './pages/WhiteboardStudio';
import { StoryStudio } from './pages/StoryStudio';
import { DramaStudio } from './pages/DramaStudio';
import { Anime3DStudio } from './pages/Anime3DStudio';
import { MediaLibraryPage } from './pages/MediaLibraryPage';
import { AssetsManagerPage } from './pages/AssetsManagerPage';
import { SettingsPage } from './pages/SettingsPage';

const { Header, Sider, Content } = Layout;

const TITLES: Record<string, string> = {
  dashboard: 'Tổng quan Studio',
  vetay: 'HD Vẽ Tay Studio',
  ke_chuyen: 'Kể Chuyện 2D Studio',
  kich_tinh: 'Phim Kịch Tính Studio',
  anime: 'Anime 3D WebGL2 Studio',
  library: 'Thư viện Video',
  assets: 'Kho Tài nguyên & Giọng đọc',
  settings: 'Thương hiệu & Kết nối',
};

export const App: React.FC = () => {
  const [dark, setDark] = useState(true);
  const [collapsed, setCollapsed] = useState(false);
  const [activeKey, setActiveKey] = useState('dashboard');
  const [me, setMe] = useState<MeResponse | null>(null);
  const [checked, setChecked] = useState(false);
  const [videos, setVideos] = useState<VideoItem[]>([]);
  const [musicList, setMusicList] = useState<MusicTrack[]>([]);
  const [voices, setVoices] = useState<string[]>([]);
  const [clones, setClones] = useState<string[]>([]);

  const loadMe = useCallback(async () => {
    try {
      const res = await apiFetch<MeResponse>('/api/me');
      setMe(res);
    } catch {
      setMe(null);
    } finally {
      setChecked(true);
    }
  }, []);

  const loadVideos = useCallback(async (all = false) => {
    const q = all ? '?het=1' : '';
    const settled = await Promise.allSettled([
      apiFetch<{ items: VideoItem[] }>(`/api/ds${q}`),
      apiFetch<{ items: VideoItem[] }>(`/api/kc/ds${q}`),
      apiFetch<{ items: VideoItem[] }>(`/api/kt/ds${q}`),
      apiFetch<{ items: VideoItem[] }>(`/api/anime/ds${q}`),
    ]);
    const merged: VideoItem[] = [];
    for (const r of settled) {
      if (r.status === 'fulfilled' && Array.isArray(r.value.items)) {
        merged.push(...r.value.items);
      }
    }
    merged.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
    setVideos(merged);
  }, []);

  const loadMeta = useCallback(async () => {
    const [m, g] = await Promise.allSettled([
      apiFetch<{ list: MusicTrack[] }>('/api/nhac'),
      apiFetch<{ voices: string[]; clones: string[] }>('/api/giong'),
    ]);
    if (m.status === 'fulfilled') setMusicList(m.value.list || []);
    if (g.status === 'fulfilled') {
      setVoices(g.value.voices || []);
      setClones(g.value.clones || []);
    }
  }, []);

  useEffect(() => {
    loadMe();
  }, [loadMe]);

  useEffect(() => {
    if (me?.authed) {
      loadVideos();
      loadMeta();
    }
  }, [me?.authed, loadVideos, loadMeta]);

  const handleLogout = async () => {
    await apiFetch('/api/logout', { method: 'POST' }).catch(() => {});
    setMe((prev) => (prev ? { ...prev, authed: false } : prev));
  };

  return (
    <ConfigProvider
      locale={viVN}
      theme={{
        algorithm: dark ? theme.darkAlgorithm : theme.defaultAlgorithm,
        token: {
          colorPrimary: '#3b82f6',
          borderRadius: 10,
          fontFamily: "'Be Vietnam Pro', system-ui, -apple-system, sans-serif",
        },
      }}
    >
      {!checked ? (
        <div className="login-backdrop">
          <Typography.Text style={{ color: '#fff' }}>Đang khởi động AI Video Studio...</Typography.Text>
        </div>
      ) : !me?.authed ? (
        <LoginModal me={me} onSuccess={loadMe} />
      ) : (
        <Layout className="studio-shell">
          <Sider
            collapsible
            collapsed={collapsed}
            onCollapse={setCollapsed}
            width={248}
            theme={dark ? 'dark' : 'light'}
            style={{ borderRight: dark ? '1px solid rgba(148,163,184,0.12)' : '1px solid #e5e7eb' }}
          >
            <div className="studio-logo">
              <div className="studio-logo-badge">
                <VideoCameraAddOutlined />
              </div>
              {!collapsed && <span>Video Studio Pro</span>}
            </div>
            <Menu
              mode="inline"
              theme={dark ? 'dark' : 'light'}
              selectedKeys={[activeKey]}
              onClick={({ key }) => setActiveKey(key)}
              items={[
                { key: 'dashboard', icon: <DashboardOutlined />, label: 'Tổng quan' },
                { type: 'divider' },
                { key: 'vetay', icon: <EditOutlined />, label: 'HD Vẽ Tay' },
                { key: 'ke_chuyen', icon: <BgColorsOutlined />, label: 'Kể Chuyện 2D' },
                { key: 'kich_tinh', icon: <VideoCameraOutlined />, label: 'Phim Kịch Tính' },
                { key: 'anime', icon: <RocketOutlined />, label: 'Anime 3D (WebGL2)' },
                { type: 'divider' },
                { key: 'library', icon: <FolderOpenOutlined />, label: 'Thư viện Video' },
                { key: 'assets', icon: <DatabaseOutlined />, label: 'Tài nguyên & Giọng' },
                { key: 'settings', icon: <SettingOutlined />, label: 'Cài đặt' },
              ]}
            />
          </Sider>
          <Layout>
            <Header
              style={{
                padding: '0 24px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                background: dark ? '#0f172a' : '#ffffff',
                borderBottom: dark ? '1px solid rgba(148,163,184,0.12)' : '1px solid #e5e7eb',
              }}
            >
              <Space>
                <Typography.Title level={4} style={{ margin: 0 }}>
                  {TITLES[activeKey]}
                </Typography.Title>
                <Tag color="blue">{me.repo}</Tag>
              </Space>
              <Space size={14}>
                <Switch
                  checked={dark}
                  onChange={setDark}
                  checkedChildren={<MoonOutlined />}
                  unCheckedChildren={<SunOutlined />}
                />
                <Button icon={<LogoutOutlined />} onClick={handleLogout}>
                  Đăng xuất
                </Button>
              </Space>
            </Header>
            <Content style={{ padding: 24, maxWidth: 1480, width: '100%', margin: '0 auto' }}>
              {activeKey === 'dashboard' && <DashboardPage me={me} videos={videos} onNavigate={setActiveKey} />}
              {activeKey === 'vetay' && (
                <WhiteboardStudio
                  me={me}
                  musicList={musicList}
                  voices={voices}
                  clones={clones}
                  onVideoCreated={() => loadVideos()}
                />
              )}
              {activeKey === 'ke_chuyen' && (
                <StoryStudio musicList={musicList} onVideoCreated={() => loadVideos()} />
              )}
              {activeKey === 'kich_tinh' && (
                <DramaStudio musicList={musicList} onVideoCreated={() => loadVideos()} />
              )}
              {activeKey === 'anime' && (
                <Anime3DStudio musicList={musicList} onVideoCreated={() => loadVideos()} />
              )}
              {activeKey === 'library' && <MediaLibraryPage videos={videos} onRefresh={loadVideos} />}
              {activeKey === 'assets' && (
                <AssetsManagerPage musicList={musicList} clones={clones} onReloadMeta={loadMeta} />
              )}
              {activeKey === 'settings' && <SettingsPage me={me} />}
            </Content>
          </Layout>
        </Layout>
      )}
    </ConfigProvider>
  );
};
