import React, { useEffect, useState } from 'react';
import {
  Alert,
  Button,
  Divider,
  Input,
  Modal,
  Popconfirm,
  Select,
  Space,
  Spin,
  Switch,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  CopyOutlined,
  DeleteOutlined,
  ExportOutlined,
  EyeOutlined,
  LinkOutlined,
  LockOutlined,
  SaveOutlined,
} from '@ant-design/icons';
import { apiFetch, VideoItem, VideoShareItem } from '../lib/api';

interface ShareTarget {
  engine: VideoItem['engine'];
  id: string;
  title: string;
}

interface Props {
  open: boolean;
  video: ShareTarget | null;
  onClose: () => void;
  onChanged?: () => void;
}

export const ShareVideoModal: React.FC<Props> = ({ open, video, onClose, onChanged }) => {
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [share, setShare] = useState<VideoShareItem | null>(null);
  const [isActive, setIsActive] = useState(true);
  const [requirePassword, setRequirePassword] = useState(false);
  const [password, setPassword] = useState('');
  const [expiresInDays, setExpiresInDays] = useState<number>(0);

  useEffect(() => {
    if (!open || !video) return;
    let mounted = true;
    setLoading(true);
    setPassword('');
    apiFetch<{ shares: VideoShareItem[] }>('/api/shares')
      .then((res) => {
        if (!mounted) return;
        const found = (res.shares || []).find(
          (s) => s.engine === video.engine && s.videoId === video.id
        );
        if (found) {
          setShare(found);
          setIsActive(found.isActive);
          setRequirePassword(found.hasPassword);
          setExpiresInDays(0);
        } else {
          setShare(null);
          setIsActive(true);
          setRequirePassword(false);
          setExpiresInDays(0);
        }
      })
      .catch((e: any) => {
        if (mounted) message.error(e?.message || 'Không tải được trạng thái chia sẻ.');
      })
      .finally(() => {
        if (mounted) setLoading(false);
      });
    return () => {
      mounted = false;
    };
  }, [open, video?.engine, video?.id]);

  const handleSave = async () => {
    if (!video) return;
    if (requirePassword && !share?.hasPassword && password.trim().length < 4) {
      message.warning('Vui lòng nhập mật khẩu chia sẻ tối thiểu 4 ký tự.');
      return;
    }
    if (requirePassword && password.length > 0 && password.length < 4) {
      message.warning('Mật khẩu mới phải có ít nhất 4 ký tự.');
      return;
    }
    setSaving(true);
    try {
      let saved: VideoShareItem;
      if (!share) {
        const res = await apiFetch<{ ok: boolean; share: VideoShareItem }>('/api/shares', {
          method: 'POST',
          body: JSON.stringify({
            engine: video.engine,
            videoId: video.id,
            title: video.title,
            requirePassword,
            password: requirePassword ? password : '',
            expiresInDays: expiresInDays > 0 ? expiresInDays : null,
          }),
        });
        saved = res.share;
        message.success('Đã tạo liên kết chia sẻ video!');
      } else {
        const res = await apiFetch<{ ok: boolean; share: VideoShareItem }>(`/api/shares/${share.token}`, {
          method: 'PATCH',
          body: JSON.stringify({
            isActive,
            requirePassword,
            ...(password.length > 0 ? { password } : {}),
            ...(expiresInDays > 0 ? { expiresInDays } : {}),
          }),
        });
        saved = res.share;
        message.success('Đã cập nhật cài đặt chia sẻ!');
      }
      setShare(saved);
      setPassword('');
      onChanged?.();
    } catch (e: any) {
      message.error(e?.message || 'Không lưu được liên kết chia sẻ.');
    } finally {
      setSaving(false);
    }
  };

  const handleClearExpiry = async () => {
    if (!share) return;
    setSaving(true);
    try {
      const res = await apiFetch<{ ok: boolean; share: VideoShareItem }>(`/api/shares/${share.token}`, {
        method: 'PATCH',
        body: JSON.stringify({ expiresInDays: null }),
      });
      setShare(res.share);
      setExpiresInDays(0);
      message.success('Đã đặt liên kết không giới hạn thời gian.');
      onChanged?.();
    } catch (e: any) {
      message.error(e?.message || 'Không thể cập nhật.');
    } finally {
      setSaving(false);
    }
  };

  const handleRevoke = async () => {
    if (!share) return;
    setSaving(true);
    try {
      await apiFetch(`/api/shares/${share.token}`, { method: 'DELETE' });
      setShare(null);
      setRequirePassword(false);
      setPassword('');
      message.success('Đã thu hồi liên kết chia sẻ.');
      onChanged?.();
    } catch (e: any) {
      message.error(e?.message || 'Không thể thu hồi liên kết.');
    } finally {
      setSaving(false);
    }
  };

  const copyLink = async () => {
    if (!share?.url) return;
    try {
      await navigator.clipboard.writeText(share.url);
      message.success('Đã sao chép liên kết chia sẻ!');
    } catch {
      message.info('Hãy bôi đen đường dẫn và nhấn Ctrl+C để sao chép.');
    }
  };

  return (
    <Modal
      open={open}
      onCancel={onClose}
      title={
        <Space>
          <LinkOutlined />
          <span>Chia sẻ Video</span>
        </Space>
      }
      width={700}
      centered
      style={{ maxWidth: '94vw' }}
      destroyOnClose
      footer={[
        share && (
          <Popconfirm
            key="revoke"
            title="Thu hồi liên kết chia sẻ này? Người có link cũ sẽ không xem được nữa."
            onConfirm={handleRevoke}
          >
            <Button danger icon={<DeleteOutlined />} loading={saving}>
              Thu hồi link
            </Button>
          </Popconfirm>
        ),
        <Button key="close" onClick={onClose}>
          Đóng
        </Button>,
        <Button key="save" type="primary" icon={<SaveOutlined />} loading={saving} onClick={handleSave}>
          {share ? 'Lưu thay đổi' : 'Tạo link chia sẻ'}
        </Button>,
      ]}
    >
      {loading ? (
        <div style={{ textAlign: 'center', padding: 32 }}>
          <Spin />
        </div>
      ) : (
        <Space direction="vertical" size={14} style={{ width: '100%' }}>
          <div>
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              Video đang chia sẻ
            </Typography.Text>
            <Typography.Title level={5} style={{ margin: '2px 0 0' }} ellipsis={{ rows: 2 }}>
              {video?.title}
            </Typography.Title>
          </div>

          {share ? (
            <Alert
              type={isActive ? 'success' : 'warning'}
              showIcon
              message={
                <Space wrap size={6}>
                  <span>{isActive ? 'Liên kết đang hoạt động' : 'Liên kết đang tạm khóa'}</span>
                  <Tag icon={<EyeOutlined />} style={{ margin: 0 }}>
                    {share.viewCount} lượt xem
                  </Tag>
                  {share.hasPassword && (
                    <Tag icon={<LockOutlined />} color="gold" style={{ margin: 0 }}>
                      Có mật khẩu
                    </Tag>
                  )}
                </Space>
              }
              description={
                <Space direction="vertical" size={8} style={{ width: '100%', marginTop: 6 }}>
                  <Input.Group compact style={{ display: 'flex', width: '100%' }}>
                    <Input readOnly value={share.url} style={{ flex: 1 }} />
                    <Button icon={<CopyOutlined />} type="primary" onClick={copyLink}>
                      Sao chép
                    </Button>
                    <Button
                      icon={<ExportOutlined />}
                      href={share.url}
                      target="_blank"
                      rel="noreferrer"
                      title="Mở trang xem công khai"
                    />
                  </Input.Group>
                  {share.expiresAt && (
                    <Space size={8} wrap>
                      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                        Hết hạn: {new Date(share.expiresAt).toLocaleString('vi-VN')}
                      </Typography.Text>
                      <Button size="small" type="link" onClick={handleClearExpiry}>
                        Gỡ hạn dùng
                      </Button>
                    </Space>
                  )}
                </Space>
              }
            />
          ) : (
            <Alert
              type="info"
              showIcon
              message="Chưa có liên kết chia sẻ cho video này"
              description='Thiết lập mật khẩu (tùy chọn) bên dưới rồi nhấn "Tạo link chia sẻ" để gửi cho người xem không cần đăng nhập Studio.'
            />
          )}

          <Divider style={{ margin: '4px 0' }} />

          {share && (
            <div className="studio-kv-row">
              <span>Cho phép người có link truy cập</span>
              <Switch checked={isActive} onChange={setIsActive} checkedChildren="Bật" unCheckedChildren="Khóa" />
            </div>
          )}

          <div className="studio-kv-row">
            <Space size={6}>
              <LockOutlined />
              <span>Yêu cầu mật khẩu để xem</span>
            </Space>
            <Switch
              checked={requirePassword}
              onChange={(checked) => {
                setRequirePassword(checked);
                if (!checked) setPassword('');
              }}
              checkedChildren="Bật"
              unCheckedChildren="Tắt"
            />
          </div>

          {requirePassword && (
            <div>
              <Typography.Text type="secondary" style={{ display: 'block', marginBottom: 6, fontSize: 12 }}>
                {share?.hasPassword
                  ? 'Đang bật mật khẩu bảo vệ. Nhập mật khẩu mới nếu muốn đổi (tối thiểu 4 ký tự):'
                  : 'Nhập mật khẩu cho người xem (tối thiểu 4 ký tự):'}
              </Typography.Text>
              <Input.Password
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={share?.hasPassword ? 'Để trống để giữ nguyên mật khẩu cũ' : 'Nhập mật khẩu xem video...'}
                prefix={<LockOutlined />}
              />
            </div>
          )}

          <div className="studio-kv-row">
            <span>Thời hạn liên kết</span>
            <Select
              value={expiresInDays}
              onChange={setExpiresInDays}
              style={{ width: 190 }}
              options={[
                { value: 0, label: share?.expiresAt ? 'Giữ nguyên hạn cũ' : 'Không giới hạn' },
                { value: 1, label: '1 ngày' },
                { value: 7, label: '7 ngày' },
                { value: 30, label: '30 ngày' },
                { value: 90, label: '90 ngày' },
              ]}
            />
          </div>
        </Space>
      )}
    </Modal>
  );
};
