import React, { useEffect, useRef, useState } from 'react';
import { Alert, Button, Card, Dropdown, Space, Steps, Tag, Tooltip, Typography, message } from 'antd';
import {
  CheckCircleOutlined,
  CloudUploadOutlined,
  DownloadOutlined,
  LoadingOutlined,
  MoreOutlined,
  PictureOutlined,
  RedoOutlined,
  ShareAltOutlined,
  StopOutlined,
} from '@ant-design/icons';
import { apiFetch, JobStatusResponse, statusPath, VideoItem, videoUrl } from '../lib/api';
import { ShareVideoModal } from './ShareVideoModal';

interface Props {
  engine: VideoItem['engine'];
  jobId: string;
  onDone?: () => void;
  onReset?: () => void;
  onRetry?: () => void;
}

export const JobProgressCard: React.FC<Props> = ({ engine, jobId, onDone, onReset, onRetry }) => {
  const [status, setStatus] = useState<JobStatusResponse>({ state: 'cho' });
  const [elapsed, setElapsed] = useState(0);
  const [busy, setBusy] = useState(false);
  const [shareOpen, setShareOpen] = useState(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);

  useEffect(() => {
    return () => {
      const el = videoRef.current;
      if (el) {
        el.pause();
        el.muted = true;
        el.removeAttribute('src');
        el.load();
      }
    };
  }, [engine, jobId]);

  useEffect(() => {
    let active = true;
    const poll = async () => {
      try {
        const res = await apiFetch<JobStatusResponse>(statusPath(engine, jobId));
        if (!active) return;
        setStatus(res);
        if (res.state === 'xong') onDone?.();
      } catch {}
    };
    poll();
    const timer = setInterval(() => {
      if (status.state !== 'xong' && status.state !== 'loi') poll();
    }, 6000);
    const tick = setInterval(() => {
      if (status.state !== 'xong' && status.state !== 'loi') setElapsed((s) => s + 1);
    }, 1000);
    return () => {
      active = false;
      clearInterval(timer);
      clearInterval(tick);
    };
  }, [engine, jobId, status.state]);

  const handleRetryClick = async () => {
    if (status.runId) {
      setBusy(true);
      try {
        await apiFetch(`/api/runs/${status.runId}/retry`, { method: 'POST' });
        message.success(`Đã kích hoạt dựng lại #${jobId}!`);
        setElapsed(0);
        setStatus({ state: 'cho', runId: status.runId });
        return;
      } catch (e: any) {
        if (!onRetry) {
          message.error(e.message || 'Không thể thử lại tác vụ.');
          return;
        }
      } finally {
        setBusy(false);
      }
    }
    onRetry?.();
  };

  const handleCancelClick = async () => {
    if (!status.runId) return;
    setBusy(true);
    try {
      await apiFetch(`/api/runs/${status.runId}/cancel`, { method: 'POST' });
      message.info(`Đã gửi yêu cầu hủy #${jobId}.`);
    } catch (e: any) {
      message.error(e.message || 'Không thể hủy tác vụ.');
    } finally {
      setBusy(false);
    }
  };

  const currentStep =
    status.state === 'cho' ? 0 : status.state === 'dang' ? 1 : status.state === 'xong' ? 2 : 1;
  const isActive = status.state === 'cho' || status.state === 'dang';

  return (
    <Card
      size="small"
      title={
        <Space>
          <CloudUploadOutlined />
          <span>Tiến trình kết xuất #{jobId}</span>
          <Tag color={status.state === 'xong' ? 'success' : status.state === 'loi' ? 'error' : 'processing'}>
            {status.state === 'cho' && 'Đang xếp hàng'}
            {status.state === 'dang' && `Đang dựng (${elapsed}s)`}
            {status.state === 'xong' && 'Hoàn tất'}
            {status.state === 'loi' && 'Lỗi'}
          </Tag>
          {status.state === 'xong' && status.info?.voice_qa?.score != null && (
            <Tooltip
              title={`Sim: ${(Number(status.info.voice_qa.min_similarity || 0) * 100).toFixed(1)}% · F0 lệch: ${Number(status.info.voice_qa.f0_spread_st || 0).toFixed(2)} st · RMS lệch: ${Number(status.info.voice_qa.rms_spread_db || 0).toFixed(2)} dB`}
            >
              <Tag color={status.info.voice_qa.score >= 85 ? 'success' : status.info.voice_qa.score >= 70 ? 'gold' : 'orange'}>
                Đồng nhất giọng: {status.info.voice_qa.score}/100
              </Tag>
            </Tooltip>
          )}
        </Space>
      }
      extra={
        <Space size={6}>
          {isActive && status.runId && (
            <Button size="small" danger ghost icon={<StopOutlined />} loading={busy} onClick={handleCancelClick}>
              Hủy
            </Button>
          )}
          {onReset && <Button size="small" onClick={onReset}>Đóng</Button>}
        </Space>
      }
    >
      <Steps
        size="small"
        current={currentStep}
        status={status.state === 'loi' ? 'error' : undefined}
        items={[
          { title: 'Gửi lệnh' },
          {
            title: 'Đang dựng MP4',
            icon: status.state === 'dang' ? <LoadingOutlined /> : undefined,
          },
          {
            title: 'Sẵn sàng tải',
            icon: status.state === 'xong' ? <CheckCircleOutlined /> : undefined,
          },
        ]}
        style={{ marginBottom: 16 }}
      />

      {status.state === 'loi' && (
        <Alert
          type="error"
          showIcon
          message={status.error || 'Quá trình kết xuất tạm gián đoạn. Bấm "Thử dựng lại" để chạy lại ngay.'}
          action={
            (status.runId || onRetry) && (
              <Button
                size="small"
                type="primary"
                danger
                icon={<RedoOutlined />}
                loading={busy}
                onClick={handleRetryClick}
              >
                Thử dựng lại
              </Button>
            )
          }
        />
      )}

      {status.state === 'dang' && (
        <Typography.Text type="secondary">
          Cloud Render Studio đang tạo giọng đọc tự nhiên & kết xuất video Full HD (thường 1–4 phút). Bạn có thể chuyển tab thoải mái, tiến trình vẫn tiếp tục chạy.
        </Typography.Text>
      )}

      {status.state === 'xong' && (
        <Space direction="vertical" style={{ width: '100%' }}>
          <video
            ref={videoRef}
            src={videoUrl(engine, jobId)}
            controls
            style={{ width: '100%', maxHeight: 340, borderRadius: 10, background: '#000' }}
          />
          <Space wrap size={8}>
            <Button type="primary" icon={<DownloadOutlined />} href={videoUrl(engine, jobId, 'tai')}>
              Tải video (.mp4)
            </Button>
            <Button icon={<ShareAltOutlined />} onClick={() => setShareOpen(true)}>
              Chia sẻ link
            </Button>
            <Dropdown
              trigger={['click']}
              placement="bottomRight"
              menu={{
                items: [
                  ...(status.info?.file_ngang
                    ? [
                        {
                          key: 'dl_169',
                          icon: <DownloadOutlined />,
                          label: 'Tải bản ngang 16:9',
                          onClick: () => window.open(videoUrl(engine, jobId, 'ngang_tai'), '_self'),
                        },
                      ]
                    : []),
                  {
                    key: 'cover',
                    icon: <PictureOutlined />,
                    label: 'Xem / Tải ảnh bìa',
                    onClick: () => window.open(videoUrl(engine, jobId, 'bia'), '_blank', 'noopener'),
                  },
                ],
              }}
            >
              <Button icon={<MoreOutlined />} aria-label="Thêm tùy chọn tải" />
            </Dropdown>
          </Space>
          <ShareVideoModal
            open={shareOpen}
            video={{ engine, id: jobId, title: status.info?.title || `Video #${jobId}` }}
            onClose={() => setShareOpen(false)}
          />
        </Space>
      )}
    </Card>
  );
};
