import React from 'react';
import { Badge, Button, Card, Col, Row, Space, Statistic, Tag, Typography } from 'antd';
import {
  ArrowRightOutlined,
  BgColorsOutlined,
  CloudServerOutlined,
  CustomerServiceOutlined,
  EditOutlined,
  PlayCircleOutlined,
  RocketOutlined,
  VideoCameraOutlined,
} from '@ant-design/icons';
import { MeResponse, VideoItem } from '../lib/api';

interface Props {
  me: MeResponse | null;
  videos: VideoItem[];
  onNavigate: (key: string) => void;
}

const ENGINES = [
  {
    key: 'vetay',
    title: 'HD Vẽ Tay (Whiteboard)',
    tag: 'TikTok / Reels 9:16',
    color: '#2563eb',
    icon: <EditOutlined style={{ fontSize: 22 }} />,
    desc: 'Bàn tay cầm bút vẽ từng nét, tự khoanh tròn con số, phụ đề karaoke & nhạc nền auto-ducking.',
    features: ['Bố cục nhiều bảng', 'Từ điển phát âm', 'Voice Cloning'],
  },
  {
    key: 'ke_chuyen',
    title: 'Kể Chuyện 2D (Người que)',
    tag: '95+ Bối cảnh',
    color: '#16a34a',
    icon: <BgColorsOutlined style={{ fontSize: 22 }} />,
    desc: 'Hoạt hình Canvas 2D có sẵn 12 bối cảnh thương mại mới, bảng số liệu, so sánh, hóa đơn & xem trước trực tiếp.',
    features: ['Xem trước ngay', 'Xuất 9:16 & 16:9', 'Ảnh bìa tự động'],
  },
  {
    key: 'kich_tinh',
    title: 'Phim Kịch Tính & Hội Thoại',
    tag: '50+ Nhân vật',
    color: '#db2777',
    icon: <VideoCameraOutlined style={{ fontSize: 22 }} />,
    desc: 'Đa vai hội thoại hoặc một người kể. Thêm 8 vai mới: CEO, MC, Chuyên gia tài chính, Streamer, HLV...',
    features: ['Góc máy tự động', 'Lồng tiếng nhiều vai', 'Render song song'],
  },
  {
    key: 'anime',
    title: 'Anime 3D (WebGL2)',
    tag: '31 Cảnh 3D mới',
    color: '#7c3aed',
    icon: <RocketOutlined style={{ fontSize: 22 }} />,
    desc: 'Dựng 100% bằng shader WebGL2 GLSL ES 300 không cần Three.js. Gồm 8 cảnh hiện đại/studio, 11 du học, 12 cổ tích.',
    features: ['Preview WebGL2 thật', 'Camera chuyển động', 'Cel-shading 3D'],
  },
];

export const DashboardPage: React.FC<Props> = ({ me, videos, onNavigate }) => {
  const byEngine = (k: VideoItem['engine']) => videos.filter((v) => v.engine === k).length;

  return (
    <Space direction="vertical" size={20} style={{ width: '100%' }}>
      <Card className="studio-hero-card" styles={{ body: { padding: '28px 32px' } }}>
        <Row gutter={[24, 16]} align="middle">
          <Col xs={24} md={16}>
            <Space direction="vertical" size={10}>
              <Tag color="blue" style={{ borderRadius: 20, paddingInline: 12 }}>
                <Badge status="processing" color="#38bdf8" /> Độc lập 100% · {me?.repo || 'Letankim/video-generate-ai'}
              </Tag>
              <Typography.Title level={2} style={{ color: '#fff', margin: 0 }}>
                Chào mừng đến với {me?.studioName || 'AI Video Studio Pro'}
              </Typography.Title>
              <Typography.Paragraph style={{ color: 'rgba(226,232,240,0.82)', margin: 0, maxWidth: 640 }}>
                Sản xuất video thương mại hàng loạt từ kịch bản văn bản với 4 engine chuyên nghiệp,
                6 bản nhạc nền tự tổng hợp không bản quyền, giọng đọc VieNeu-TTS & Faster-Whisper kiểm định chất lượng.
              </Typography.Paragraph>
              <Space wrap style={{ marginTop: 6 }}>
                <Button type="primary" size="large" icon={<PlayCircleOutlined />} onClick={() => onNavigate('ke_chuyen')}>
                  Tạo video kể chuyện ngay
                </Button>
                <Button size="large" ghost icon={<RocketOutlined />} onClick={() => onNavigate('anime')}>
                  Mở Anime 3D Studio
                </Button>
              </Space>
            </Space>
          </Col>
          <Col xs={24} md={8}>
            <Row gutter={[12, 12]}>
              <Col span={12}>
                <Card size="small" style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.12)' }}>
                  <Statistic
                    title={<span style={{ color: '#cbd5e1' }}>Tổng video</span>}
                    value={videos.length}
                    valueStyle={{ color: '#fff', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.12)' }}>
                  <Statistic
                    title={<span style={{ color: '#cbd5e1' }}>Cảnh 3D / 2D</span>}
                    value={126}
                    suffix="+"
                    valueStyle={{ color: '#38bdf8', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.12)' }}>
                  <Statistic
                    title={<span style={{ color: '#cbd5e1' }}>Nhạc nền</span>}
                    value={6}
                    prefix={<CustomerServiceOutlined />}
                    valueStyle={{ color: '#4ade80', fontWeight: 700 }}
                  />
                </Card>
              </Col>
              <Col span={12}>
                <Card size="small" style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.12)' }}>
                  <Statistic
                    title={<span style={{ color: '#cbd5e1' }}>Engine</span>}
                    value={4}
                    prefix={<CloudServerOutlined />}
                    valueStyle={{ color: '#c084fc', fontWeight: 700 }}
                  />
                </Card>
              </Col>
            </Row>
          </Col>
        </Row>
      </Card>

      <Row gutter={[16, 16]}>
        {ENGINES.map((eng) => (
          <Col xs={24} md={12} xl={6} key={eng.key}>
            <Card
              className="engine-card"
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
                        <Tag>{v.engine}</Tag>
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
          <Card title="Trạng thái kết nối hệ thống">
            <Space direction="vertical" size={12} style={{ width: '100%' }}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>GitHub Actions Dispatch</span>
                <Tag color={me?.hasGitHub ? 'success' : 'warning'}>{me?.hasGitHub ? 'Đã kết nối' : 'Chưa đặt GH_PAT'}</Tag>
              </Space>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>Claude AI Writer</span>
                <Tag color={me?.capabilities.ai ? 'success' : 'default'}>{me?.capabilities.ai ? 'Sẵn sàng' : 'Tùy chọn'}</Tag>
              </Space>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <span>Chép lời từ URL</span>
                <Tag color={me?.capabilities.link ? 'success' : 'default'}>{me?.capabilities.link ? 'Sẵn sàng' : 'Tùy chọn'}</Tag>
              </Space>
              <Button block onClick={() => onNavigate('settings')}>
                Cấu hình thương hiệu & Secrets
              </Button>
            </Space>
          </Card>
        </Col>
      </Row>
    </Space>
  );
};
