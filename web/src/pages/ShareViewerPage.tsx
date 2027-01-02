import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  ConfigProvider,
  Form,
  Input,
  Result,
  Segmented,
  Space,
  Spin,
  Tag,
  theme,
  Typography,
  message,
} from 'antd';
import {
  CopyOutlined,
  DownloadOutlined,
  EyeOutlined,
  LockOutlined,
  PlayCircleOutlined,
} from '@ant-design/icons';
import { apiFetch, PublicShareMeta, VideoItem } from '../lib/api';

interface Props {
  token: string;
}

const ENGINE_LABELS: Record<VideoItem['engine'], { name: string; color: string }> = {
  vetay: { name: 'HD Vẽ Tay', color: 'blue' },
  ke_chuyen: { name: 'Kể Chuyện 2D', color: 'green' },
  kich_tinh: { name: 'Phim Kịch Tính', color: 'magenta' },
  ban_tin: { name: 'Bản Tin', color: 'red' },
  triet_ly: { name: 'Triết Lý', color: 'geekblue' },
  shotcraft: { name: 'ShotCraft Motion', color: 'cyan' },
  cat_giay: { name: 'Cắt Giấy Studio', color: 'volcano' },
  anime: { name: 'Anime 3D', color: 'purple' },
};

export const ShareViewerPage: React.FC<Props> = ({ token }) => {
  const [meta, setMeta] = useState<PublicShareMeta | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [unlocking, setUnlocking] = useState(false);
  const [unlockError, setUnlockError] = useState<string | null>(null);
  const [variant, setVariant] = useState<'main' | 'wide'>('main');
  const videoRef = useRef<HTMLVideoElement | null>(null);

  const loadMeta = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiFetch<PublicShareMeta>(`/api/share/${encodeURIComponent(token)}`);
      setMeta(data);
    } catch (e: any) {
      setError(e?.message || 'Liên kết chia sẻ không tồn tại hoặc đã hết hạn.');
      setMeta(null);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    loadMeta();
    return () => {
      const el = videoRef.current;
      if (el) {
        el.pause();
        el.muted = true;
        el.removeAttribute('src');
        el.load();
      }
    };
  }, [loadMeta]);

  const handleUnlock = async (values: { password: string }) => {
    setUnlocking(true);
    setUnlockError(null);
    try {
      await apiFetch(`/api/share/${encodeURIComponent(token)}/unlock`, {
        method: 'POST',
        body: JSON.stringify({ password: values.password }),
      });
      await loadMeta();
    } catch (e: any) {
      setUnlockError(e?.message || 'Mật khẩu không đúng.');
    } finally {
      setUnlocking(false);
    }
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href);
      message.success('Đã sao chép đường dẫn video!');
    } catch {
      message.info('Hãy sao chép đường dẫn trên thanh địa chỉ trình duyệt.');
    }
  };

  const streamUrl =
    variant === 'wide'
      ? `/api/share/${encodeURIComponent(token)}/stream-wide`
      : `/api/share/${encodeURIComponent(token)}/stream`;
  const downloadUrl =
    variant === 'wide'
      ? `/api/share/${encodeURIComponent(token)}/download-wide`
      : `/api/share/${encodeURIComponent(token)}/download`;
  const coverUrl = `/api/share/${encodeURIComponent(token)}/cover`;

  return (
    <ConfigProvider
      theme={{
        algorithm: theme.darkAlgorithm,
        token: {
          colorPrimary: '#3b82f6',
          colorBgContainer: '#0f172a',
          colorBgElevated: '#17233b',
          colorText: '#f8fafc',
          colorBorder: 'rgba(148, 163, 184, 0.28)',
        },
        components: {
          Button: { primaryColor: '#ffffff' },
        },
      }}
    >
      <div
        className="login-backdrop"
        style={{ padding: '24px 16px', alignItems: 'center', justifyContent: 'center' }}
      >
        <div style={{ width: '100%', maxWidth: meta?.unlocked ? 880 : 460 }}>
          <Space
            style={{ width: '100%', justifyContent: 'space-between', marginBottom: 14 }}
            wrap
          >
            <Space size={10}>
              <img
                src="/icon-180.png"
                alt="AI Video Studio Pro"
                style={{ width: 32, height: 32, borderRadius: 9 }}
              />
              <Typography.Text strong style={{ color: '#fff', fontSize: 15 }}>
                AI Video Studio Pro
              </Typography.Text>
            </Space>
            <Button size="small" icon={<CopyOutlined />} onClick={handleCopy}>
              Chép link
            </Button>
          </Space>

          {loading ? (
            <Card className="login-card" style={{ maxWidth: '100%', textAlign: 'center' }}>
              <Spin size="large" tip="Đang tải video được chia sẻ..." />
            </Card>
          ) : error || !meta ? (
            <Card className="login-card" style={{ maxWidth: '100%' }}>
              <Result
                status="warning"
                title="Không thể mở video chia sẻ"
                subTitle={error || 'Liên kết không hợp lệ hoặc đã bị chủ sở hữu thu hồi.'}
                extra={
                  <Button type="primary" href="/">
                    Về trang chủ Studio
                  </Button>
                }
              />
            </Card>
          ) : meta.requiresPassword && !meta.unlocked ? (
            <Card className="login-card" style={{ maxWidth: '100%' }} styles={{ body: { padding: 30 } }}>
              <Space direction="vertical" size={16} style={{ width: '100%' }}>
                <div style={{ textAlign: 'center' }}>
                  <div
                    style={{
                      width: 56,
                      height: 56,
                      borderRadius: 16,
                      background: 'rgba(59,130,246,0.18)',
                      color: '#60a5fa',
                      display: 'grid',
                      placeItems: 'center',
                      fontSize: 26,
                      margin: '0 auto 12px',
                    }}
                  >
                    <LockOutlined />
                  </div>
                  <Typography.Title level={4} style={{ color: '#fff', margin: 0 }}>
                    Video được bảo vệ bằng mật khẩu
                  </Typography.Title>
                  <Typography.Text type="secondary" style={{ display: 'block', marginTop: 6 }}>
                    {meta.title}
                  </Typography.Text>
                </div>

                {unlockError && <Alert type="error" showIcon message={unlockError} />}

                <Form layout="vertical" onFinish={handleUnlock}>
                  <Form.Item
                    name="password"
                    label={<span style={{ color: '#e2e8f0' }}>Nhập mật khẩu xem video</span>}
                    rules={[{ required: true, message: 'Vui lòng nhập mật khẩu' }]}
                  >
                    <Input.Password
                      size="large"
                      prefix={<LockOutlined />}
                      placeholder="Nhập mật khẩu..."
                      autoFocus
                    />
                  </Form.Item>
                  <Button type="primary" htmlType="submit" size="large" block loading={unlocking} icon={<PlayCircleOutlined />}>
                    Mở khóa &amp; Xem video
                  </Button>
                </Form>
              </Space>
            </Card>
          ) : (
            <Card className="login-card" style={{ maxWidth: '100%' }} styles={{ body: { padding: 20 } }}>
              <Space direction="vertical" size={14} style={{ width: '100%' }}>
                <Space wrap style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Space wrap size={6}>
                    <Tag color={ENGINE_LABELS[meta.engine]?.color || 'blue'} style={{ margin: 0 }}>
                      {ENGINE_LABELS[meta.engine]?.name || meta.engine}
                    </Tag>
                    {meta.seconds > 0 && <Tag style={{ margin: 0 }}>{meta.seconds}s</Tag>}
                    <Tag icon={<EyeOutlined />} style={{ margin: 0 }}>
                      {meta.views} lượt xem
                    </Tag>
                    {meta.requiresPassword && (
                      <Tag icon={<LockOutlined />} color="gold" style={{ margin: 0 }}>
                        Đã mở khóa
                      </Tag>
                    )}
                  </Space>
                  {meta.hasWide && (
                    <Segmented
                      size="small"
                      value={variant}
                      onChange={(v) => setVariant(v as 'main' | 'wide')}
                      options={[
                        { value: 'main', label: 'Bản chính' },
                        { value: 'wide', label: 'Bản ngang 16:9' },
                      ]}
                    />
                  )}
                </Space>

                <Typography.Title level={4} style={{ color: '#fff', margin: 0 }}>
                  {meta.title}
                </Typography.Title>

                <div
                  style={{
                    width: '100%',
                    borderRadius: 12,
                    overflow: 'hidden',
                    background: '#000',
                    display: 'flex',
                    justifyContent: 'center',
                  }}
                >
                  <video
                    key={streamUrl}
                    ref={videoRef}
                    src={streamUrl}
                    poster={coverUrl}
                    controls
                    playsInline
                    preload="metadata"
                    style={{ width: '100%', maxHeight: '68vh', background: '#000' }}
                  />
                </div>

                <Space wrap style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                    Chia sẻ từ AI Video Studio Pro
                    {meta.expiresAt ? ` · Hết hạn ${new Date(meta.expiresAt).toLocaleDateString('vi-VN')}` : ''}
                  </Typography.Text>
                  <Button type="primary" icon={<DownloadOutlined />} href={downloadUrl}>
                    Tải video (.mp4)
                  </Button>
                </Space>
              </Space>
            </Card>
          )}
        </div>
      </div>
    </ConfigProvider>
  );
};
