import React from 'react';
import { Button, Card, Drawer, Empty, Space, Tag, Typography } from 'antd';
import {
  CheckCircleOutlined,
  ClockCircleOutlined,
  CloseCircleOutlined,
  DownloadOutlined,
  LoadingOutlined,
  PlayCircleOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { RenderRun, VideoItem, videoUrl } from '../lib/api';

interface Props {
  open: boolean;
  onClose: () => void;
  runs: RenderRun[];
  onRefresh: () => void;
  onOpenLibrary: () => void;
  onOpenVoices: () => void;
}

const ENGINE_META: Record<RenderRun['engine'], { label: string; color: string }> = {
  vetay: { label: 'HD Vẽ Tay', color: 'blue' },
  ke_chuyen: { label: 'Kể Chuyện 2D', color: 'green' },
  kich_tinh: { label: 'Kịch Tính', color: 'magenta' },
  anime: { label: 'Anime 3D', color: 'purple' },
  nghe_thu: { label: 'Nghe thử giọng', color: 'cyan' },
};

const conclusionLabel = (c?: string | null) => {
  if (c === 'cancelled') return 'Đã hủy';
  if (c === 'timed_out') return 'Quá thời gian';
  return 'Tạm gián đoạn';
};

export const RenderQueueDrawer: React.FC<Props> = ({
  open,
  onClose,
  runs,
  onRefresh,
  onOpenLibrary,
  onOpenVoices,
}) => {
  const activeCount = runs.filter((r) => r.status !== 'completed').length;

  return (
    <Drawer
      title={
        <Space>
          <span>Tiến trình kết xuất Cloud</span>
          {activeCount > 0 && <Tag color="processing">{activeCount} đang chạy</Tag>}
        </Space>
      }
      open={open}
      onClose={onClose}
      width={480}
      extra={
        <Button size="small" icon={<ReloadOutlined />} onClick={onRefresh}>
          Làm mới
        </Button>
      }
    >
      {runs.length === 0 ? (
        <Empty description="Chưa có tác vụ dựng video hoặc nghe thử nào gần đây." />
      ) : (
        <Space direction="vertical" size={10} style={{ width: '100%' }}>
          {runs.map((r) => {
            const meta = ENGINE_META[r.engine] || { label: r.engine, color: 'default' };
            const isRunning = r.status !== 'completed';
            const isOk = r.status === 'completed' && r.conclusion === 'success';
            const isFail = r.status === 'completed' && r.conclusion !== 'success';
            const isVideo = r.engine !== 'nghe_thu';
            const startMs = Date.parse(r.createdAt);
            const endMs = isRunning ? Date.now() : Date.parse(r.updatedAt);
            const mins = Math.max(0, Math.round((endMs - startMs) / 60000));

            return (
              <Card size="small" key={r.runId}>
                <Space style={{ width: '100%', justifyContent: 'space-between', marginBottom: 6 }} wrap>
                  <Space size={6}>
                    <Tag color={meta.color}>{meta.label}</Tag>
                    <Typography.Text strong style={{ fontSize: 13 }}>
                      {isVideo ? `#${r.id}` : 'Cập nhật mẫu giọng'}
                    </Typography.Text>
                  </Space>
                  {isRunning ? (
                    <Tag icon={<LoadingOutlined />} color="processing">
                      {r.status === 'queued' ? 'Đang xếp hàng' : 'Đang kết xuất'}
                    </Tag>
                  ) : isOk ? (
                    <Tag icon={<CheckCircleOutlined />} color="success">Hoàn tất</Tag>
                  ) : isFail ? (
                    <Tag icon={<CloseCircleOutlined />} color="error">{conclusionLabel(r.conclusion)}</Tag>
                  ) : (
                    <Tag icon={<ClockCircleOutlined />}>Đang chờ</Tag>
                  )}
                </Space>

                <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12, marginBottom: 8 }}>
                  Bắt đầu: {new Date(r.createdAt).toLocaleString('vi-VN')} · {isRunning ? `Đã chạy ~${mins} phút` : `Hoàn thành (~${mins} phút)`}
                </Typography.Text>

                <Space wrap size={6}>
                  {isOk && isVideo && (
                    <>
                      <Button
                        size="small"
                        type="primary"
                        icon={<DownloadOutlined />}
                        href={videoUrl(r.engine as VideoItem['engine'], r.id, 'tai')}
                      >
                        Tải MP4
                      </Button>
                      <Button
                        size="small"
                        icon={<PlayCircleOutlined />}
                        onClick={() => {
                          onOpenLibrary();
                          onClose();
                        }}
                      >
                        Thư viện
                      </Button>
                    </>
                  )}
                  {isOk && !isVideo && (
                    <Button
                      size="small"
                      type="primary"
                      icon={<PlayCircleOutlined />}
                      onClick={() => {
                        onOpenVoices();
                        onClose();
                      }}
                    >
                      Mở nghe thử giọng
                    </Button>
                  )}
                </Space>
              </Card>
            );
          })}
        </Space>
      )}
    </Drawer>
  );
};
