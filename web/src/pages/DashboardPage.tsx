import React from 'react';
import { Alert, Badge, Button, Card, Col, Row, Space, Statistic, Tag, Typography } from 'antd';
import {
  ArrowRightOutlined,
  BgColorsOutlined,
  BulbOutlined,
  EditOutlined,
  GlobalOutlined,
  PlayCircleOutlined,
  RocketOutlined,
  ScissorOutlined,
  SettingOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons';
import { MeResponse, RenderRun, USER_PLAN_OPTIONS, VIDEO_ENGINE_OPTIONS, VideoEngineKey, VideoItem } from '../lib/api';
import { TOTAL_COMPONENTS, TOTAL_DOMAINS } from '../data/componentStats';
import { TOTAL_SCENES } from '../data/sceneStats';
import {
  PHILOSOPHY_METAPHOR_COUNT_STAT as PHILOSOPHY_METAPHOR_COUNT,
  PHILOSOPHY_OUTFIT_COUNT_STAT as PHILOSOPHY_OUTFIT_COUNT,
  PHILOSOPHY_TOTAL_SCENES_STAT as PHILOSOPHY_TOTAL_SCENES,
  TOTAL_CHARACTERS_STAT as TOTAL_CHARACTERS,
  TOTAL_ILLUSTRATED_SCENES,
} from '../data/studioStats';

interface Props {
  me: MeResponse | null;
  videos: VideoItem[];
  runs: RenderRun[];
  themeName: string;
  onOpenQueue: () => void;
  onNavigate: (key: string) => void;
}

const ENGINES = [
  {
    key: 'vetay',
    title: 'HD Vẽ Tay & Sketch Cards',
    tag: `${TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ hình`,
    color: '#2563eb',
    icon: <EditOutlined style={{ fontSize: 22 }} />,
    desc: `Bàn tay cầm bút vẽ nét chì & màu nước 3 tầng, tự chọn từ ${TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ thành phần minh họa phủ ${TOTAL_DOMAINS} lĩnh vực cùng 4 phong cách.`,
    features: [`${TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ hình vẽ`, `${TOTAL_DOMAINS} lĩnh vực`, '4 mẫu trình bày'],
  },
  {
    key: 'ban_tin',
    title: 'Bản Tin & Tài Liệu Báo Chí',
    tag: '8 bố cục',
    color: '#dc2626',
    icon: <GlobalOutlined style={{ fontSize: 22 }} />,
    desc: 'Bản Tin Truyền Hình (TRỰC TIẾP) & Hồ sơ tài liệu báo chí tương phản mạnh, kết hợp ảnh tư liệu thật và đồ họa vẽ tay sắc nét.',
    features: ['12 chủ đề', '8 bảng màu TV', '8 bố cục khác biệt'],
  },
  {
    key: 'ke_chuyen',
    title: 'Kể Chuyện 2D (Người que)',
    tag: `${TOTAL_SCENES.toLocaleString('vi-VN')}+ cảnh`,
    color: '#16a34a',
    icon: <BgColorsOutlined style={{ fontSize: 22 }} />,
    desc: 'Hoạt hình Canvas 2D đa cảnh, 14 kịch bản mẫu sáng tạo + trình sinh kịch bản ngẫu nhiên không lặp.',
    features: ['14 kịch bản mẫu', 'Nhân vật đa dạng', 'Xuất 9:16 & 16:9'],
  },
  {
    key: 'kich_tinh',
    title: 'Kịch Tính & Giấy Cắt 2.5D',
    tag: `${TOTAL_CHARACTERS.toLocaleString('vi-VN')}+ vai`,
    color: '#db2777',
    icon: <VideoCameraOutlined style={{ fontSize: 22 }} />,
    desc: '2 phong cách: Phim Kịch Tính điện ảnh & Hoạt Hình Giấy Cắt 2.5D chibi viền sticker trắng, bóng đổ nắng & chữ vàng ẦM!',
    features: ['Giấy Cắt 2.5D', `${TOTAL_SCENES.toLocaleString('vi-VN')}+ cảnh`, `${TOTAL_ILLUSTRATED_SCENES} tranh HD`],
  },
  {
    key: 'triet_ly',
    title: 'Triết Lý',
    tag: `${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ cảnh`,
    color: '#0891b2',
    icon: <BulbOutlined style={{ fontSize: 22 }} />,
    desc: `Không gian chiều sâu tĩnh lặng, ${PHILOSOPHY_METAPHOR_COUNT} hình ảnh ẩn dụ chuyển động, ${PHILOSOPHY_OUTFIT_COUNT} nhân vật & giọng đọc đồng nhất.`,
    features: [`${PHILOSOPHY_TOTAL_SCENES.toLocaleString('vi-VN')}+ bối cảnh`, `${PHILOSOPHY_METAPHOR_COUNT} hình ảnh ẩn dụ`, `${PHILOSOPHY_OUTFIT_COUNT} nhân vật`],
  },
  {
    key: 'shotcraft',
    title: 'ShotCraft Motion',
    tag: '150.000+ cảnh',
    color: '#06b6d4',
    icon: <PlayCircleOutlined style={{ fontSize: 22 }} />,
    desc: '125 công thức × 12 bảng màu × 10 nền × 10 chuyển động = 150.000 tổ hợp cảnh, kèm giọng cảm xúc 0đ đa vai.',
    features: ['150.000+ tổ hợp cảnh', '12 theme Sáng/Tối', 'Giọng cảm xúc 0đ'],
  },
  {
    key: 'cat_giay',
    title: 'Cắt Giấy Studio',
    tag: '1,29M+ tổ hợp',
    color: '#c6392c',
    icon: <ScissorOutlined style={{ fontSize: 22 }} />,
    desc: 'Phong cách báo in cắt giấy vintage: nhân vật vẽ mực đan nét sau quầy gỗ, băng rôn xé giấy, đạo cụ bật nhảy & chuyển cảnh xé giấy dọc.',
    features: ['32 bối cảnh & tia nắng', '24 nhân vật × 144 dáng', 'Xé giấy dọc 2 lớp'],
  },
  {
    key: 'anime',
    title: 'Anime 3D',
    tag: '39 cảnh 3D',
    color: '#7c3aed',
    icon: <RocketOutlined style={{ fontSize: 22 }} />,
    desc: 'Ghép chuỗi 3–6 cảnh 3D khác nhau có chuyển cảnh mượt, ánh sáng & góc quay riêng từng shot.',
    features: ['14 preset phim', '39 bối cảnh 3D', 'Chuyển cảnh mượt'],
  },
];

const ENGINE_TAGS: Record<VideoItem['engine'], { label: string; color: string }> = {
  vetay: { label: 'Vẽ Tay', color: 'blue' },
  ke_chuyen: { label: 'Kể Chuyện 2D', color: 'green' },
  kich_tinh: { label: 'Kịch Tính', color: 'magenta' },
  ban_tin: { label: 'Bản Tin', color: 'red' },
  triet_ly: { label: 'Triết Lý', color: 'geekblue' },
  shotcraft: { label: 'ShotCraft', color: 'cyan' },
  cat_giay: { label: 'Cắt Giấy', color: 'volcano' },
  anime: { label: 'Anime 3D', color: 'purple' },
};

export const DashboardPage: React.FC<Props> = ({ me, videos, runs, themeName, onOpenQueue, onNavigate }) => {
  const byEngine = (k: VideoItem['engine']) => videos.filter((v) => v.engine === k).length;
  const runningRuns = runs.filter((r) => r.status !== 'completed');
  const curUser = me?.user;
  const isAdmin = curUser?.role === 'admin';
  const isEngineAllowed = (eng: string) => {
    if (!curUser || isAdmin) return true;
    const list = curUser.allowedEngines;
    if (!list || list.length === 0) return true;
    return list.includes(eng as VideoEngineKey);
  };
  const showPlanBanner =
    !isAdmin &&
    !!curUser &&
    (curUser.plan === 'trial' ||
      (curUser.videoLimit !== null && curUser.videoLimit !== undefined && curUser.videoLimit > 0) ||
      (curUser.allowedEngines && curUser.allowedEngines.length > 0) ||
      !!curUser.expiresAt);
  const planMeta = USER_PLAN_OPTIONS.find((p) => p.value === (curUser?.plan || 'unlimited')) || USER_PLAN_OPTIONS[3];
  const used = curUser?.videosUsed ?? 0;
  const limit = curUser?.videoLimit ?? null;
  const remaining = limit ? Math.max(0, limit - used) : null;
  const expStr = curUser?.expiresAt ? new Date(curUser.expiresAt).toLocaleDateString('vi-VN') : null;
  const visibleEngines = ENGINES.filter((eng) => isEngineAllowed(eng.key));
  const primaryEngine = visibleEngines[0];
  const secondaryEngine = visibleEngines[1];

  return (
    <Space direction="vertical" size={20} style={{ width: '100%' }}>
      <Card className="studio-hero-card">
        <Row gutter={[24, 16]} align="middle">
          <Col xs={24} xl={14}>
            <Space direction="vertical" size={10} style={{ width: '100%' }}>
              <Tag
                style={{
                  borderRadius: 20,
                  paddingInline: 12,
                  background: 'rgba(255,255,255,0.16)',
                  color: '#ffffff',
                  border: '1px solid rgba(255,255,255,0.28)',
                  width: 'fit-content',
                }}
              >
                <Badge status="processing" color="#7dd3fc" /> Cloud Studio · Sản xuất Video Tự Động
              </Tag>
              <Typography.Title
                level={2}
                style={{
                  color: '#fff',
                  margin: 0,
                  fontSize: 'clamp(20px, 2.6vw, 28px)',
                  lineHeight: 1.28,
                }}
              >
                Chào mừng đến với {me?.studioName || 'AI Video Studio Pro'}
              </Typography.Title>
              <Typography.Paragraph style={{ color: 'rgba(241,245,249,0.9)', margin: 0, maxWidth: 640 }}>
                6 Studio sản xuất video tự động, 63+ mẫu kịch bản sẵn có, {TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ thành phần vẽ tay ({TOTAL_DOMAINS} lĩnh vực),
                {' '}{TOTAL_SCENES.toLocaleString('vi-VN')}+ bối cảnh 2D/3D ({TOTAL_ILLUSTRATED_SCENES} tranh vẽ tay HD), {TOTAL_CHARACTERS.toLocaleString('vi-VN')}+ nhân vật Việt Nam, 21 nhạc nền & giọng đọc tự nhiên.
              </Typography.Paragraph>
              <Space wrap style={{ marginTop: 4 }}>
                {primaryEngine && (
                  <Button type="primary" size="large" icon={<PlayCircleOutlined />} onClick={() => onNavigate(primaryEngine.key)}>
                    Mở {primaryEngine.title}
                  </Button>
                )}
                {secondaryEngine && (
                  <Button size="large" className="hero-glass-btn" icon={secondaryEngine.icon} onClick={() => onNavigate(secondaryEngine.key)}>
                    Mở {secondaryEngine.title}
                  </Button>
                )}
              </Space>
            </Space>
          </Col>
          <Col xs={24} xl={10}>
            <Row gutter={[12, 12]}>
              <Col xs={12} sm={6} xl={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Mẫu kịch bản</span>}
                    value={63}
                    suffix="+"
                    valueStyle={{ color: '#ffffff', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6} xl={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Bối cảnh 2D/3D</span>}
                    value={TOTAL_SCENES.toLocaleString('vi-VN')}
                    suffix="+"
                    valueStyle={{ color: '#7dd3fc', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6} xl={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Nhân vật</span>}
                    value={TOTAL_CHARACTERS.toLocaleString('vi-VN')}
                    suffix="+"
                    valueStyle={{ color: '#86efac', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col xs={12} sm={6} xl={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Giao diện</span>}
                    value={6}
                    valueStyle={{ color: '#fde68a', fontWeight: 700 }}
                  />
                </Card>
              </Col>
            </Row>
          </Col>
        </Row>
      </Card>

      {showPlanBanner && curUser && (
        <Alert
          type={curUser.isExpired || (remaining !== null && remaining <= 0) ? 'error' : 'info'}
          showIcon
          message={
            <Space wrap size={8}>
              <span>Gói hiện tại:</span>
              <Tag color={planMeta.color} style={{ margin: 0, fontWeight: 600 }}>
                {planMeta.label}
              </Tag>
              {limit ? (
                <Tag color={remaining === 0 ? 'error' : 'processing'} style={{ margin: 0 }}>
                  Còn {remaining}/{limit} lượt tạo video
                </Tag>
              ) : (
                <Tag color="success" style={{ margin: 0 }}>Không giới hạn lượt</Tag>
              )}
              {expStr && (
                <Tag color={curUser.isExpired ? 'error' : 'cyan'} style={{ margin: 0 }}>
                  {curUser.isExpired ? `Đã hết hạn (${expStr})` : `Hạn dùng đến ${expStr}`}
                </Tag>
              )}
            </Space>
          }
          description={
            curUser.allowedEngines && curUser.allowedEngines.length > 0
              ? `Studio đang mở trên tài khoản: ${curUser.allowedEngines
                  .map((k) => VIDEO_ENGINE_OPTIONS.find((o) => o.value === k)?.label || k)
                  .join(', ')}.`
              : 'Bạn đang được mở tất cả 6 Studio tạo video.'
          }
        />
      )}

      {runningRuns.length > 0 && (
        <Alert
          type="info"
          showIcon
          message={`Đang kết xuất ${runningRuns.length} tác vụ trên Cloud Studio`}
          description={runningRuns
            .map((r) => `${r.engine === 'nghe_thu' ? 'Cập nhật mẫu giọng' : `#${r.id}`} (${r.status === 'queued' ? 'đang xếp hàng' : 'đang kết xuất'})`)
            .join(' · ')}
          action={
            <Button size="small" type="primary" onClick={onOpenQueue}>
              Xem tiến trình
            </Button>
          }
        />
      )}

      <div className="engine-card-grid">
        {visibleEngines.map((eng) => (
          <Card
            key={eng.key}
            className="engine-card"
            style={{ height: '100%' }}
            onClick={() => onNavigate(eng.key)}
            styles={{ body: { display: 'flex', flexDirection: 'column', gap: 12, height: '100%', padding: 18 } }}
          >
            <div className="engine-card-head">
              <div
                style={{
                  width: 44,
                  height: 44,
                  flexShrink: 0,
                  borderRadius: 12,
                  background: `${eng.color}1a`,
                  color: eng.color,
                  display: 'grid',
                  placeItems: 'center',
                }}
              >
                {eng.icon}
              </div>
              <Tag color={eng.color} style={{ margin: 0, fontWeight: 600 }}>
                {eng.tag}
              </Tag>
            </div>
            <Typography.Title level={5} style={{ margin: 0, lineHeight: 1.35 }}>
              {eng.title}
            </Typography.Title>
            <Typography.Text type="secondary" style={{ fontSize: 13, flex: 1, lineHeight: 1.55 }}>
              {eng.desc}
            </Typography.Text>
            <Space wrap size={[6, 6]}>
              {eng.features.map((f) => (
                <Tag key={f} bordered={false} style={{ fontSize: 11, margin: 0 }}>
                  {f}
                </Tag>
              ))}
            </Space>
            <div className="studio-kv-row" style={{ marginTop: 4 }}>
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                {byEngine(eng.key as VideoItem['engine'])} video gần đây
              </Typography.Text>
              <Typography.Link strong style={{ whiteSpace: 'nowrap' }}>
                Mở Studio <ArrowRightOutlined />
              </Typography.Link>
            </div>
          </Card>
        ))}
      </div>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={16}>
          <Card
            title="Video mới dựng gần đây"
            extra={<Button type="link" style={{ paddingInline: 4 }} onClick={() => onNavigate('library')}>Xem thư viện</Button>}
          >
            {videos.length === 0 ? (
              <Typography.Text type="secondary">
                Chưa có video nào trong 7 ngày gần đây. Chọn một Engine phía trên để bắt đầu dựng video đầu tiên!
              </Typography.Text>
            ) : (
              <Space direction="vertical" style={{ width: '100%' }} size={10}>
                {videos.slice(0, 5).map((v) => (
                  <Card size="small" key={`${v.engine}-${v.id}`}>
                    <div
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        flexWrap: 'wrap',
                        gap: 8,
                        width: '100%',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: 8, flex: '1 1 200px', minWidth: 0 }}>
                        <Tag color={ENGINE_TAGS[v.engine]?.color} style={{ margin: 0, flexShrink: 0 }}>
                          {ENGINE_TAGS[v.engine]?.label || v.engine}
                        </Tag>
                        <Typography.Text strong ellipsis={{ tooltip: v.title }} style={{ flex: 1, minWidth: 0 }}>
                          {v.title}
                        </Typography.Text>
                        <Typography.Text type="secondary" style={{ flexShrink: 0, fontSize: 12 }}>
                          {v.seconds}s
                        </Typography.Text>
                      </div>
                      <Typography.Text type="secondary" style={{ fontSize: 12, whiteSpace: 'nowrap' }}>
                        {new Date(v.at).toLocaleString('vi-VN')}
                      </Typography.Text>
                    </div>
                  </Card>
                ))}
              </Space>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="Gói tính năng Studio Pro">
            <Space direction="vertical" size={12} style={{ width: '100%' }}>
              <div className="studio-kv-row">
                <span>Cloud Render</span>
                <Tag color={me?.hasGitHub ? 'success' : 'warning'} style={{ margin: 0 }}>
                  {me?.hasGitHub ? 'Hoạt động' : 'Chờ kích hoạt'}
                </Tag>
              </div>
              <div className="studio-kv-row">
                <span>Giọng đọc Neural Tự nhiên</span>
                <Tag color="processing" style={{ margin: 0 }}>Studio HD</Tag>
              </div>
              <div className="studio-kv-row">
                <span>Đạo diễn AI Sáng tạo</span>
                <Tag color={me?.capabilities.ai ? 'success' : 'blue'} style={{ margin: 0 }}>
                  {me?.capabilities.ai ? 'Đã kết nối' : 'Hỗ trợ đa AI'}
                </Tag>
              </div>
              <div className="studio-kv-row">
                <span>Giao diện hiện tại</span>
                <Tag color="purple" style={{ margin: 0 }}>{themeName}</Tag>
              </div>
              <Button icon={<SettingOutlined />} block onClick={() => onNavigate('settings')}>
                Tùy chỉnh Thương hiệu & Giao diện
              </Button>
            </Space>
          </Card>
        </Col>
      </Row>
    </Space>
  );
};
