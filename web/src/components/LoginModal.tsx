import React, { useState } from 'react';
import { Alert, Button, Card, ConfigProvider, Form, Input, Space, Tabs, theme, Typography } from 'antd';
import { LockOutlined, MailOutlined, UserOutlined } from '@ant-design/icons';
import { apiFetch, MeResponse } from '../lib/api';

interface Props {
  me: MeResponse | null;
  onSuccess: () => void;
}

export const LoginModal: React.FC<Props> = ({ me, onSuccess }) => {
  const [tab, setTab] = useState<'login' | 'register'>('login');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const allowRegister = me?.allowRegister !== false;

  const onLogin = async (values: { email: string; password: string }) => {
    setLoading(true);
    setError(null);
    try {
      await apiFetch('/api/login', {
        method: 'POST',
        body: JSON.stringify({ email: values.email.trim(), password: values.password }),
      });
      onSuccess();
    } catch (e: any) {
      setError(e?.message || 'Đăng nhập thất bại.');
    } finally {
      setLoading(false);
    }
  };

  const onRegister = async (values: { fullName: string; email: string; password: string; confirm: string }) => {
    setLoading(true);
    setError(null);
    try {
      await apiFetch('/api/register', {
        method: 'POST',
        body: JSON.stringify({
          fullName: values.fullName.trim(),
          email: values.email.trim(),
          password: values.password,
        }),
      });
      onSuccess();
    } catch (e: any) {
      setError(e?.message || 'Đăng ký thất bại.');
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
        <Card className="login-card" styles={{ body: { padding: 32 } }}>
          <Space direction="vertical" size={18} style={{ width: '100%' }}>
            <div style={{ textAlign: 'center' }}>
              <img
                src="/icon-180.png"
                alt="AI Video Studio Pro"
                style={{
                  width: 60,
                  height: 60,
                  borderRadius: 16,
                  margin: '0 auto 12px',
                  display: 'block',
                  boxShadow: '0 10px 28px rgba(37,99,235,0.45)',
                }}
              />
              <Typography.Title level={3} style={{ color: '#fff', margin: 0 }}>
                {me?.studioName || 'AI Video Studio Pro'}
              </Typography.Title>
              <Typography.Text style={{ color: 'rgba(226,232,240,0.78)' }}>
                Không gian sản xuất &amp; quản lý Video AI theo tài khoản
              </Typography.Text>
            </div>

            {error && <Alert type="error" showIcon message={error} />}

            <Tabs
              centered
              activeKey={tab}
              onChange={(k) => {
                setTab(k as 'login' | 'register');
                setError(null);
              }}
              items={[
                {
                  key: 'login',
                  label: 'Đăng nhập',
                  children: (
                    <Form layout="vertical" onFinish={onLogin} requiredMark={false}>
                      <Form.Item
                        name="email"
                        label={<span style={{ color: '#e2e8f0' }}>Email</span>}
                        rules={[
                          { required: true, message: 'Vui lòng nhập email' },
                          { type: 'email', message: 'Email không hợp lệ' },
                        ]}
                      >
                        <Input
                          size="large"
                          prefix={<MailOutlined />}
                          placeholder="ten@congty.com"
                          autoComplete="email"
                          autoFocus
                        />
                      </Form.Item>
                      <Form.Item
                        name="password"
                        label={<span style={{ color: '#e2e8f0' }}>Mật khẩu</span>}
                        rules={[{ required: true, message: 'Vui lòng nhập mật khẩu' }]}
                      >
                        <Input.Password
                          size="large"
                          prefix={<LockOutlined />}
                          placeholder="Nhập mật khẩu..."
                          autoComplete="current-password"
                        />
                      </Form.Item>
                      <Button type="primary" htmlType="submit" size="large" block loading={loading}>
                        Đăng nhập Studio
                      </Button>
                    </Form>
                  ),
                },
                ...(allowRegister
                  ? [
                      {
                        key: 'register',
                        label: 'Tạo tài khoản',
                        children: (
                          <Form layout="vertical" onFinish={onRegister} requiredMark={false}>
                            <Form.Item
                              name="fullName"
                              label={<span style={{ color: '#e2e8f0' }}>Họ và tên</span>}
                              rules={[{ required: true, message: 'Vui lòng nhập họ và tên' }]}
                            >
                              <Input size="large" prefix={<UserOutlined />} placeholder="Nguyễn Văn A" />
                            </Form.Item>
                            <Form.Item
                              name="email"
                              label={<span style={{ color: '#e2e8f0' }}>Email</span>}
                              rules={[
                                { required: true, message: 'Vui lòng nhập email' },
                                { type: 'email', message: 'Email không hợp lệ' },
                              ]}
                            >
                              <Input
                                size="large"
                                prefix={<MailOutlined />}
                                placeholder="ten@congty.com"
                                autoComplete="email"
                              />
                            </Form.Item>
                            <Form.Item
                              name="password"
                              label={<span style={{ color: '#e2e8f0' }}>Mật khẩu</span>}
                              rules={[
                                { required: true, message: 'Vui lòng nhập mật khẩu' },
                                { min: 6, message: 'Mật khẩu tối thiểu 6 ký tự' },
                              ]}
                            >
                              <Input.Password
                                size="large"
                                prefix={<LockOutlined />}
                                placeholder="Tối thiểu 6 ký tự"
                                autoComplete="new-password"
                              />
                            </Form.Item>
                            <Form.Item
                              name="confirm"
                              dependencies={['password']}
                              label={<span style={{ color: '#e2e8f0' }}>Nhập lại mật khẩu</span>}
                              rules={[
                                { required: true, message: 'Vui lòng xác nhận mật khẩu' },
                                ({ getFieldValue }) => ({
                                  validator(_, value) {
                                    if (!value || getFieldValue('password') === value) return Promise.resolve();
                                    return Promise.reject(new Error('Mật khẩu nhập lại không khớp'));
                                  },
                                }),
                              ]}
                            >
                              <Input.Password
                                size="large"
                                prefix={<LockOutlined />}
                                placeholder="Nhập lại mật khẩu"
                                autoComplete="new-password"
                              />
                            </Form.Item>
                            <Button type="primary" htmlType="submit" size="large" block loading={loading}>
                              Đăng ký &amp; vào Studio
                            </Button>
                          </Form>
                        ),
                      },
                    ]
                  : []),
              ]}
            />
          </Space>
        </Card>
      </div>
    </ConfigProvider>
  );
};
