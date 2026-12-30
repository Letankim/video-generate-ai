import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Button,
  Card,
  Col,
  Empty,
  Input,
  Modal,
  Popconfirm,
  Row,
  Segmented,
  Select,
  Space,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  DeleteOutlined,
  DownloadOutlined,
  LinkOutlined,
  LockOutlined,
  PlayCircleOutlined,
  ReloadOutlined,
  ShareAltOutlined,
} from '@ant-design/icons';
import { apiFetch, deletePath, MeResponse, VideoItem, videoUrl } from '../lib/api';
import { ShareVideoModal } from '../components/ShareVideoModal';

interface Props {
  me?: MeResponse | null;
  videos: VideoItem[];
  onRefresh: (all?: boolean) => void;
}

const LABELS: Record<VideoItem['engine'], { name: string; color: string }> = {
  vetay: { name: 'Vẽ Tay', color: 'blue' },
  ke_chuyen: { name: 'Kể Chuyện 2D', color: 'green' },
  kich_tinh: { name: 'Kịch Tính', color: 'magenta' },
  ban_tin: { name: 'Bản Tin', color: 'red' },
  triet_ly: { name: 'Triết Lý Neon', color: 'geekblue' },
  anime: { name: 'Anime 3D', color: 'purple' },
};

export const MediaLibraryPage: React.FC<Props> = ({ me, videos, onRefresh }) => {
  const [filter, setFilter] = useState<string>('all');
  const [ownerFilter, setOwnerFilter] = useState<string>('all');
  const [q, setQ] = useState('');
  const [playing, setPlaying] = useState<VideoItem | null>(null);
  const [sharing, setSharing] = useState<VideoItem | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const isAdmin = me?.user?.role === 'admin';

  const ownerOptions = useMemo(() => {
    if (!isAdmin) return [];
    const emails = [...new Set(videos.map((v) => v.ownerEmail).filter(Boolean) as string[])];
    return [
      { value: 'all', label: 'Tất cả tài khoản' },
      ...(me?.user?.email ? [{ value: me.user.email, label: 'Video của tôi' }] : []),
      ...emails
        .filter((e) => e !== me?.user?.email)
        .map((e) => ({ value: e, label: e })),
    ];
  }, [isAdmin, videos, me?.user?.email]);

  const stopVideo = () => {
    const el = videoRef.current;
    if (el) {
      el.pause();
      el.muted = true;
      el.currentTime = 0;
      el.removeAttribute('src');
      el.load();
    }
  };

  const handleClose = () => {
    stopVideo();
    setPlaying(null);
  };

  useEffect(() => {
    return () => {
      stopVideo();
    };
  }, [playing?.engine, playing?.id]);

  const list = videos.filter(
    (v) =>
      (filter === 'all' || v.engine === filter) &&
      (!isAdmin || ownerFilter === 'all' || v.ownerEmail === ownerFilter) &&
      (!q || v.title.toLowerCase().includes(q.toLowerCase()))
  );

  const handleDelete = async (v: VideoItem) => {
    try {
      await apiFetch(deletePath(v.engine), {
        method: 'POST',
        body: JSON.stringify({ id: v.id }),
      });
      message.success('Đã xóa video');
      onRefresh();
    } catch (e: any) {
      message.error(e.message);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      <Card>
        <Space wrap style={{ width: '100%', justifyContent: 'space-between' }}>
          <Segmented
            value={filter}
            onChange={(v) => setFilter(String(v))}
            options={[
              { value: 'all', label: `Tất cả (${videos.length})` },
              { value: 'vetay', label: 'Vẽ Tay' },
              { value: 'ke_chuyen', label: 'Kể Chuyện 2D' },
              { value: 'kich_tinh', label: 'Kịch Tính' },
              { value: 'ban_tin', label: 'Bản Tin' },
              { value: 'triet_ly', label: 'Triết Lý Neon' },
              { value: 'anime', label: 'Anime 3D' },
            ]}
          />
          <Space wrap>
            {isAdmin && ownerOptions.length > 1 && (
              <Select
                value={ownerFilter}
                onChange={setOwnerFilter}
                style={{ width: 190 }}
                options={ownerOptions}
              />
            )}
            <Input.Search
              placeholder="Tìm tiêu đề video..."
              allowClear
              onChange={(e) => setQ(e.target.value)}
              style={{ width: '100%', maxWidth: 220 }}
            />
            <Button icon={<ReloadOutlined />} onClick={() => onRefresh(false)}>
              Làm mới
            </Button>
            <Button onClick={() => onRefresh(true)}>Hiện toàn bộ lịch sử</Button>
          </Space>
        </Space>
      </Card>

      {list.length === 0 ? (
        <Card>
          <Empty description="Chưa có video nào khớp bộ lọc." />
        </Card>
      ) : (
        <Row gutter={[16, 16]}>
          {list.map((v) => (
            <Col xs={24} sm={12} md={8} xl={6} key={`${v.engine}-${v.id}`}>
              <Card
                hoverable
                cover={
                  <div
                    style={{
                      height: 170,
                      background: '#0f172a',
                      display: 'grid',
                      placeItems: 'center',
                      overflow: 'hidden',
                      position: 'relative',
                    }}
                    onClick={() => setPlaying(v)}
                  >
                    <img
                      src={videoUrl(v.engine, v.id, 'bia')}
                      alt={v.title}
                      style={{ width: '100%', height: '100%', objectFit: 'cover', opacity: 0.85 }}
                      onError={(e) => ((e.target as HTMLImageElement).style.display = 'none')}
                    />
                    <PlayCircleOutlined
                      style={{ position: 'absolute', fontSize: 42, color: 'rgba(255,255,255,0.9)', cursor: 'pointer' }}
                    />
                  </div>
                }
                actions={[
                  <Button type="text" size="small" icon={<PlayCircleOutlined />} onClick={() => setPlaying(v)}>
                    Xem
                  </Button>,
                  <Button type="text" size="small" icon={<ShareAltOutlined />} onClick={() => setSharing(v)}>
                    Chia sẻ
                  </Button>,
                  <Button type="text" size="small" icon={<DownloadOutlined />} href={videoUrl(v.engine, v.id, 'tai')}>
                    Tải
                  </Button>,
                  <Popconfirm title="Bạn có chắc muốn xóa video này khỏi thư viện?" onConfirm={() => handleDelete(v)}>
                    <Button type="text" size="small" danger icon={<DeleteOutlined />} />
                  </Popconfirm>,
                ]}
              >
                <Space wrap size={[4, 4]} style={{ marginBottom: 6 }}>
                  <Tag color={LABELS[v.engine].color} style={{ margin: 0 }}>{LABELS[v.engine].name}</Tag>
                  <Tag style={{ margin: 0 }}>{v.seconds}s</Tag>
                  {v.shareToken && v.shareActive && (
                    <Tag
                      color={v.shareProtected ? 'gold' : 'cyan'}
                      icon={v.shareProtected ? <LockOutlined /> : <LinkOutlined />}
                      style={{ margin: 0, fontSize: 11 }}
                    >
                      {v.shareProtected ? 'Share (MK)' : 'Đã share'}
                    </Tag>
                  )}
                </Space>
                <Typography.Title level={5} ellipsis={{ rows: 2 }} style={{ margin: 0, fontSize: 14 }}>
                  {v.title}
                </Typography.Title>
                <div style={{ marginTop: 4 }}>
                  <Typography.Text type="secondary" style={{ fontSize: 11, display: 'block' }}>
                    {new Date(v.at).toLocaleString('vi-VN')}
                  </Typography.Text>
                  {isAdmin && v.ownerEmail && (
                    <Typography.Text type="secondary" ellipsis style={{ fontSize: 11, display: 'block' }}>
                      Chủ sở hữu: {v.ownerEmail}
                    </Typography.Text>
                  )}
                </div>
              </Card>
            </Col>
          ))}
        </Row>
      )}

      <Modal
        open={!!playing}
        title={playing?.title}
        onCancel={handleClose}
        afterClose={stopVideo}
        destroyOnClose
        width={680}
        footer={
          playing && [
            <Button
              key="share"
              icon={<ShareAltOutlined />}
              onClick={() => setSharing(playing)}
            >
              Chia sẻ link
            </Button>,
            <Button key="bia" href={videoUrl(playing.engine, playing.id, 'bia')} target="_blank">
              Ảnh bìa
            </Button>,
            <Button key="dl" type="primary" icon={<DownloadOutlined />} href={videoUrl(playing.engine, playing.id, 'tai')}>
              Tải MP4
            </Button>,
          ]
        }
      >
        {playing && (
          <video
            key={`${playing.engine}-${playing.id}`}
            ref={videoRef}
            src={videoUrl(playing.engine, playing.id)}
            controls
            autoPlay
            style={{ width: '100%', maxHeight: 480, borderRadius: 10, background: '#000' }}
          />
        )}
      </Modal>

      <ShareVideoModal
        open={!!sharing}
        video={sharing ? { engine: sharing.engine, id: sharing.id, title: sharing.title } : null}
        onClose={() => setSharing(null)}
        onChanged={() => onRefresh(false)}
      />
    </Space>
  );
};
