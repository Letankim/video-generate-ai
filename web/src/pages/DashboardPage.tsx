import React from 'react';
import { Alert, Badge, Button, Card, Col, Row, Space, Statistic, Tag, Typography } from 'antd';
import {
  ArrowRightOutlined,
  BgColorsOutlined,
  CloudServerOutlined,
  CustomerServiceOutlined,
  EditOutlined,
  GlobalOutlined,
  PlayCircleOutlined,
  RocketOutlined,
  SettingOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons';
import { MeResponse, RenderRun, VideoItem } from '../lib/api';
import { TOTAL_COMPONENTS, TOTAL_DOMAINS } from '../data/componentStats';
import { TOTAL_CHARACTERS } from '../data/characterCatalog';
import { SCENE_CATALOG } from '../data/sceneCatalog';
import { ILLUSTRATED_SCENES } from '../data/illustratedScenes';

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
    tag: `${TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ hình · 4 mẫu`,
    color: '#2563eb',
    icon: <EditOutlined style={{ fontSize: 22 }} />,
    desc: `Bàn tay cầm bút vẽ nét chì & màu nước 3 tầng, tự chọn từ ${TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ thành phần minh họa phủ ${TOTAL_DOMAINS} lĩnh vực cùng 4 phong cách.`,
    features: [`${TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ hình vẽ`, `${TOTAL_DOMAINS} lĩnh vực`, '4 mẫu trình bày'],
  },
  {
    key: 'ban_tin',
    title: 'Bản Tin & Tài Liệu Báo Chí',
    tag: '12 chủ đề · 8 bố cục',
    color: '#dc2626',
    icon: <GlobalOutlined style={{ fontSize: 22 }} />,
    desc: 'Modern TV Breaking News (TRỰC TIẾP) & Hồ sơ tài liệu báo chí tương phản mạnh, kết hợp ảnh tư liệu thật và đồ họa vẽ tay sắc nét.',
    features: ['8 bảng màu TV', '8 bố cục khác biệt', 'Đồ họa vẽ tay'],
  },
  {
    key: 'ke_chuyen',
    title: 'Kể Chuyện 2D (Người que)',
    tag: `${SCENE_CATALOG.length.toLocaleString('vi-VN')}+ cảnh · 14 mẫu`,
    color: '#16a34a',
    icon: <BgColorsOutlined style={{ fontSize: 22 }} />,
    desc: 'Hoạt hình Canvas 2D đa cảnh, 14 kịch bản mẫu sáng tạo + trình sinh kịch bản ngẫu nhiên không lặp.',
    features: ['Đạo diễn AI', 'Xem trước trực tiếp', 'Xuất 9:16 & 16:9'],
  },
  {
    key: 'kich_tinh',
    title: 'Kịch Tính & Giấy Cắt 2.5D',
    tag: `Giấy Cắt 2.5D · ${SCENE_CATALOG.length.toLocaleString('vi-VN')}+ cảnh`,
    color: '#db2777',
    icon: <VideoCameraOutlined style={{ fontSize: 22 }} />,
    desc: '2 phong cách: Phim Kịch Tính điện ảnh & Hoạt Hình Giấy Cắt 2.5D chibi viền sticker trắng, bóng đổ nắng, diều/giấy bay & chữ vàng ẦM!',
    features: ['Giấy Cắt 2.5D', `${TOTAL_CHARACTERS.toLocaleString('vi-VN')}+ nhân vật`, `${ILLUSTRATED_SCENES.length} tranh HD`],
  },
  {
    key: 'anime',
    title: 'Anime 3D (WebGL2)',
    tag: '39 cảnh 3D · 14 preset',
    color: '#7c3aed',
    icon: <RocketOutlined style={{ fontSize: 22 }} />,
    desc: 'Ghép chuỗi 3–6 cảnh 3D khác nhau có chuyển cảnh mượt, ánh sáng & góc quay riêng từng shot.',
    features: ['Timeline đa cảnh', '39 bối cảnh 3D', 'Cel-shading GLSL'],
  },
];

const ENGINE_TAGS: Record<VideoItem['engine'], { label: string; color: string }> = {
  vetay: { label: 'Vẽ Tay', color: 'blue' },
  ke_chuyen: { label: 'Kể Chuyện 2D', color: 'green' },
  kich_tinh: { label: 'Kịch Tính', color: 'magenta' },
  ban_tin: { label: 'Bản Tin', color: 'red' },
  anime: { label: 'Anime 3D', color: 'purple' },
};

export const DashboardPage: React.FC<Props> = ({ me, videos, runs, themeName, onOpenQueue, onNavigate }) => {
  const byEngine = (k: VideoItem['engine']) => videos.filter((v) => v.engine === k).length;
  const runningRuns = runs.filter((r) => r.status !== 'completed');

  return (
    <Space direction="vertical" size={20} style={{ width: '100%' }}>
      <Card className="studio-hero-card" styles={{ body: { padding: '28px 32px' } }}>
        <Row gutter={[24, 16]} align="middle">
          <Col xs={24} md={16}>
            <Space direction="vertical" size={10}>
              <Tag
                style={{
                  borderRadius: 20,
                  paddingInline: 12,
                  background: 'rgba(255,255,255,0.16)',
                  color: '#ffffff',
                  border: '1px solid rgba(255,255,255,0.28)',
                }}
              >
                <Badge status="processing" color="#7dd3fc" /> Cloud Studio · Sản xuất Video Tự Động
              </Tag>
              <Typography.Title level={2} style={{ color: '#fff', margin: 0 }}>
                Chào mừng đến với {me?.studioName || 'AI Video Studio Pro'}
              </Typography.Title>
              <Typography.Paragraph style={{ color: 'rgba(241,245,249,0.9)', margin: 0, maxWidth: 640 }}>
                5 Engine sản xuất chuyên nghiệp, 63+ mẫu kịch bản thương mại, {TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ thành phần vẽ tay ({TOTAL_DOMAINS} lĩnh vực),
                {SCENE_CATALOG.length.toLocaleString('vi-VN')}+ bối cảnh 2D/3D ({ILLUSTRATED_SCENES.length} tranh vẽ tay HD), {TOTAL_CHARACTERS.toLocaleString('vi-VN')}+ nhân vật Việt Nam, 14 nhạc nền & giọng đọc Vina-TTS/VieNeu ổn định.
              </Typography.Paragraph>
              <Space wrap style={{ marginTop: 6 }}>
                <Button type="primary" size="large" icon={<PlayCircleOutlined />} onClick={() => onNavigate('ke_chuyen')}>
                  Mở Kể Chuyện 2D
                </Button>
                <Button size="large" className="hero-glass-btn" icon={<RocketOutlined />} onClick={() => onNavigate('anime')}>
                  Timeline Anime 3D
                </Button>
              </Space>
            </Space>
          </Col>
          <Col xs={24} md={8}>
            <Row gutter={[12, 12]}>
              <Col span={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Mẫu kịch bản</span>}
                    value={63}
                    suffix="+"
                    valueStyle={{ color: '#ffffff', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Bối cảnh 2D/3D</span>}
                    value={450}
                    suffix="+"
                    valueStyle={{ color: '#7dd3fc', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Nhân vật</span>}
                    value={TOTAL_CHARACTERS}
                    suffix="+"
                    prefix={<CustomerServiceOutlined />}
                    valueStyle={{ color: '#86efac', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" className="hero-stat-card">
                  <Statistic
                    title={<span style={{ color: '#e2e8f0' }}>Giao diện</span>}
                    value={6}
                    prefix={<CloudServerOutlined />}
                    valueStyle={{ color: '#fde68a', fontWeight: 700 }}
                  />
                </Card>
              </Col>
            </Row>
          </Col>
        </Row>
      </Card>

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

      <Row gutter={[16, 16]}>
        {ENGINES.map((eng) => (
          <Col xs={24} md={12} xl={6} key={eng.key}>
            <Card
              className="engine-card"
              style={{ height: '100%' }}
              onClick={() => onNavigate(eng.key)}
              styles={{ body: { display: 'flex', flexDirection: 'column', gap: 12, height: '100%' } }}
            >
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <div
                  style={{
                    width: 44,
                    height: 44,
                    borderRadius: 12,
                    background: `${eng.color}1a`,
                    color: eng.color,
                    display: 'grid',
                    placeItems: 'center',
                  }}
                >
                  {eng.icon}
                </div>
                <Tag color={eng.color}>{eng.tag}</Tag>
              </Space>
              <Typography.Title level={5} style={{ margin: 0 }}>
                {eng.title}
              </Typography.Title>
              <Typography.Text type="secondary" style={{ fontSize: 13, flex: 1 }}>
                {eng.desc}
              </Typography.Text>
              <Space wrap size={[4, 4]}>
                {eng.features.map((f) => (
                  <Tag key={f} bordered={false} style={{ fontSize: 11 }}>
                    {f}
                  </Tag>
                ))}
              </Space>
              <Space style={{ width: '100%', justifyContent: 'space-between', marginTop: 4 }}>
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                  {byEngine(eng.key as VideoItem['engine'])} video gần đây
                </Typography.Text>
                <Typography.Link strong>
                  Mở Studio <ArrowRightOutlined />
                </Typography.Link>
              </Space>
            </Card>
          </Col>
        ))}
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={16}>
          <Card
            title="Video mới dựng gần đây"
            extra={<Button type="link" onClick={() => onNavigate('library')}>Xem thư viện</Button>}
          >
            {videos.length === 0 ? (
              <Typography.Text type="secondary">
                Chưa có video nào trong 7 ngày gần đây. Chọn một Engine phía trên để bắt đầu dựng video đầu tiên!
              </Typography.Text>
            ) : (
              <Space direction="vertical" style={{ width: '100%' }} size={10}>
                {videos.slice(0, 5).map((v) => (
                  <Card size="small" key={`${v.engine}-${v.id}`}>
                    <Space style={{ width: '100%', justifyContent: 'space-between' }} wrap>
                      <Space>
                        <Tag color={ENGINE_TAGS[v.engine]?.color}>{ENGINE_TAGS[v.engine]?.label || v.engine}</Tag>
                        <Typography.Text strong>{v.title}</Typography.Text>
                        <Typography.Text type="secondary">{v.seconds}s</Typography.Text>
                      </Space>
                      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                        {new Date(v.at).toLocaleString('vi-VN')}
                      </Typography.Text>
                    </Space>
                  </Card>
                ))}
              </Space>
            )}
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="Gói tính năng Studio Pro">
            <Space direction="vertical" size={12} style={{ width: '100%' }}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>Cloud Render</span>
                <Tag color={me?.hasGitHub ? 'success' : 'warning'}>
                  {me?.hasGitHub ? 'Hoạt động' : 'Chờ kích hoạt'}
                </Tag>
              </Space>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>Giọng đọc Neural Tự nhiên</span>
                <Tag color="processing">Studio HD</Tag>
              </Space>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>Đạo diễn AI Sáng tạo</span>
                <Tag color={me?.capabilities.ai ? 'success' : 'blue'}>
                  {me?.capabilities.ai ? 'Đã kết nối' : 'Hỗ trợ đa AI'}
                </Tag>
              </Space>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>Giao diện hiện tại</span>
                <Tag color="purple">{themeName}</Tag>
              </Space>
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
