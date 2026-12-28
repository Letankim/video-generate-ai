import React, { useEffect, useState } from 'react';
import { Alert, Button, Card, Space, Steps, Tag, Typography } from 'antd';
import {
  CheckCircleOutlined,
  CloudUploadOutlined,
  DownloadOutlined,
  ExportOutlined,
  LoadingOutlined,
} from '@ant-design/icons';
import { apiFetch, JobStatusResponse, statusPath, VideoItem, videoUrl } from '../lib/api';

interface Props {
  engine: VideoItem['engine'];
  jobId: string;
  onDone?: () => void;
  onReset?: () => void;
}

export const JobProgressCard: React.FC<Props> = ({ engine, jobId, onDone, onReset }) => {
  const [status, setStatus] = useState<JobStatusResponse>({ state: 'cho' });
  const [elapsed, setElapsed] = useState(0);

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

  const currentStep =
    status.state === 'cho' ? 0 : status.state === 'dang' ? 1 : status.state === 'xong' ? 2 : 1;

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
        </Space>
      }
      extra={onReset && <Button size="small" onClick={onReset}>Đóng</Button>}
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
          message={status.error || 'Quá trình dựng gặp lỗi.'}
          action={
            status.url && (
              <Button size="small" href={status.url} target="_blank" icon={<ExportOutlined />}>
                Xem log
              </Button>
            )
          }
        />
      )}

      {status.state === 'dang' && status.url && (
        <Space>
          <Typography.Text type="secondary">
            GitHub Actions đang tạo giọng đọc & kết xuất video (thường 2–6 phút).
          </Typography.Text>
          <Button size="small" type="link" href={status.url} target="_blank" icon={<ExportOutlined />}>
            Mở Actions
          </Button>
        </Space>
      )}

      {status.state === 'xong' && (
        <Space direction="vertical" style={{ width: '100%' }}>
          <video
            src={videoUrl(engine, jobId)}
            controls
            style={{ width: '100%', maxHeight: 360, borderRadius: 10, background: '#000' }}
          />
          <Space wrap>
            <Button type="primary" icon={<DownloadOutlined />} href={videoUrl(engine, jobId, 'tai')}>
              Tải video chính (.mp4)
            </Button>
            {status.info?.file_ngang && (
              <Button icon={<DownloadOutlined />} href={videoUrl(engine, jobId, 'ngang_tai')}>
                Tải bản ngang 16:9
              </Button>
            )}
            <Button icon={<DownloadOutlined />} href={videoUrl(engine, jobId, 'bia')} target="_blank">
              Ảnh bìa
            </Button>
          </Space>
        </Space>
      )}
    </Card>
  );
};
