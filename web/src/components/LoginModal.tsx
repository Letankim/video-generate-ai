import React, { useState } from 'react';
import { Alert, Button, Card, Form, Input, Space, Typography } from 'antd';
import { LockOutlined, VideoCameraAddOutlined } from '@ant-design/icons';
import { apiFetch, MeResponse } from '../lib/api';

interface Props {
  me: MeResponse | null;
  onSuccess: () => void;
}

export const LoginModal: React.FC<Props> = ({ me, onSuccess }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onFinish = async (values: { password: string }) => {
    setLoading(true);
    setError(null);
    try {
      await apiFetch('/api/login', {
        method: 'POST',
        body: JSON.stringify({ pw: values.password }),
      });
      onSuccess();
    } catch (e: any) {
      setError(e?.message || 'Đăng nhập thất bại.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-backdrop">
      <Card className="login-card" styles={{ body: { padding: 36 } }}>
        <Space direction="vertical" size={20} style={{ width: '100%' }}>
          <div style={{ textAlign: 'center' }}>
            <div
              className="studio-logo-badge"
              style={{ width: 56, height: 56, borderRadius: 16, fontSize: 26, margin: '0 auto 14px' }}
            >
              <VideoCameraAddOutlined />
            </div>
            <Typography.Title level={3} style={{ color: '#fff', margin: 0 }}>
              {me?.studioName || 'AI Video Studio Pro'}
            </Typography.Title>
            <Typography.Text style={{ color: 'rgba(226,232,240,0.72)' }}>
              Nền tảng sản xuất Video AI đa engine · {me?.repo || 'Letankim/video-generate-ai'}
            </Typography.Text>
          </div>

          {me && !me.hasPassword && (
            <Alert
              type="warning"
              showIcon
              message="Chưa cấu hình Secret APP_PASSWORD"
              description="Thêm APP_PASSWORD và GH_PAT trong GitHub Secrets → chạy workflow Deploy Web để kích hoạt đăng nhập."
            />
          )}

          {error && <Alert type="error" showIcon message={error} />}

          <Form layout="vertical" onFinish={onFinish}>
            <Form.Item
              name="password"
              label={<span style={{ color: '#e2e8f0' }}>Mật khẩu truy cập Studio</span>}
              rules={[{ required: true, message: 'Vui lòng nhập mật khẩu' }]}
            >
              <Input.Password
                size="large"
                prefix={<LockOutlined />}
                placeholder="Nhập APP_PASSWORD..."
                autoFocus
              />
            </Form.Item>
            <Button type="primary" htmlType="submit" size="large" block loading={loading}>
              Đăng nhập Studio
            </Button>
          </Form>
        </Space>
      </Card>
    </div>
  );
};
