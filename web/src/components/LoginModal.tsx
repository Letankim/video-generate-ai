import React, { useState } from 'react';
import { Alert, Button, Card, ConfigProvider, Form, Input, Space, theme, Typography } from 'antd';
import { LockOutlined } from '@ant-design/icons';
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
    <ConfigProvider
      theme={{
        algorithm: theme.darkAlgorithm,
        token: {
          colorPrimary: '#3b82f6',
          colorBgContainer: '#0f172a',
          colorBgElevated: '#17233b',
          colorText: '#f8fafc',
          colorTextPlaceholder: '#94a3b8',
          colorBorder: 'rgba(148, 163, 184, 0.35)',
        },
        components: {
          Button: {
            primaryColor: '#ffffff',
          },
        },
      }}
    >
      <div className="login-backdrop">
        <Card className="login-card" styles={{ body: { padding: 36 } }}>
          <Space direction="vertical" size={20} style={{ width: '100%' }}>
            <div style={{ textAlign: 'center' }}>
              <img
                src="/icon-180.png"
                alt="AI Video Studio Pro"
                style={{
                  width: 64,
                  height: 64,
                  borderRadius: 16,
                  margin: '0 auto 14px',
                  display: 'block',
                  boxShadow: '0 10px 28px rgba(37,99,235,0.45)',
                }}
              />
              <Typography.Title level={3} style={{ color: '#fff', margin: 0 }}>
                {me?.studioName || 'AI Video Studio Pro'}
              </Typography.Title>
              <Typography.Text style={{ color: 'rgba(226,232,240,0.78)' }}>
                Không gian sản xuất Video AI tự động chuẩn thương mại
              </Typography.Text>
            </div>

            {me && !me.hasPassword && (
              <Alert
                type="warning"
                showIcon
                message="Hệ thống đang chờ kích hoạt mật khẩu"
                description="Vui lòng liên hệ quản trị viên để hoàn tất thiết lập quyền truy cập Studio."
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
                  placeholder="Nhập mật khẩu truy cập..."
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
    </ConfigProvider>
  );
};
