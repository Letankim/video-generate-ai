import React, { useState } from 'react';
import { Button, Card, Col, Form, Input, Row, Select, Space, Tag, Typography, message } from 'antd';
import { BgColorsOutlined, CheckCircleFilled, LockOutlined, SaveOutlined, ThunderboltOutlined, UserOutlined } from '@ant-design/icons';
import { apiFetch, getAISettings, getBrandSettings, MeResponse, saveAISettings, saveBrandSettings } from '../lib/api';
import { STUDIO_THEMES, StudioThemeId } from '../lib/themePresets';

interface Props {
  me?: MeResponse | null;
  themeId: StudioThemeId;
  onChangeTheme: (id: StudioThemeId) => void;
}

export const SettingsPage: React.FC<Props> = ({ me, themeId, onChangeTheme }) => {
  const [brand, setBrand] = useState(getBrandSettings());
  const [aiCfg, setAiCfg] = useState(getAISettings());
  const [pwLoading, setPwLoading] = useState(false);
  const [pwForm] = Form.useForm();

  const handleChangePassword = async (values: { currentPassword: string; newPassword: string }) => {
    setPwLoading(true);
    try {
      await apiFetch('/api/account/password', {
        method: 'POST',
        body: JSON.stringify(values),
      });
      message.success('Đã đổi mật khẩu thành công!');
      pwForm.resetFields();
    } catch (e: any) {
      message.error(e?.message || 'Không đổi được mật khẩu.');
    } finally {
      setPwLoading(false);
    }
  };

  const handleSave = () => {
    saveBrandSettings(brand);
    message.success('Đã lưu thông tin thương hiệu mặc định trên trình duyệt!');
  };

  const handleSaveAI = () => {
    saveAISettings(aiCfg);
    message.success('Đã lưu cấu hình Đạo diễn AI trên trình duyệt!');
  };

  return (
    <Row gutter={[16, 16]}>
      <Col xs={24} lg={12}>
        <Card title="Trung tâm Thương hiệu (Commercial Branding)">
          <Form layout="vertical">
            <Form.Item label="Tên thương hiệu (hiển thị góc trên video Vẽ Tay / Anime 3D)">
              <Input value={brand.brandName} onChange={(e) => setBrand({ ...brand, brandName: e.target.value })} />
            </Form.Item>
            <Form.Item label="Tên kênh mặc định (Kể chuyện 2D)">
              <Input value={brand.channelName} onChange={(e) => setBrand({ ...brand, channelName: e.target.value })} />
            </Form.Item>
            <Form.Item label="Hotline / Zalo / Website kêu gọi hành động">
              <Input value={brand.hotline} onChange={(e) => setBrand({ ...brand, hotline: e.target.value })} placeholder="Để trống nếu không hiển thị" />
            </Form.Item>
            <Form.Item label="Dòng ghi chú nhỏ cuối video">
              <Input value={brand.disclaimer} onChange={(e) => setBrand({ ...brand, disclaimer: e.target.value })} />
            </Form.Item>
            <Button type="primary" icon={<SaveOutlined />} onClick={handleSave}>
              Lưu mặc định thương hiệu
            </Button>
          </Form>
        </Card>

        <Card
          title={
            <Space>
              <ThunderboltOutlined style={{ color: '#f59e0b' }} />
              <span>Cấu hình Đạo diễn AI</span>
            </Space>
          }
          style={{ marginTop: 16 }}
        >
          <Form layout="vertical">
            <Form.Item label="Nhà cung cấp AI">
              <Select
                value={aiCfg.provider}
                onChange={(v) => setAiCfg({ ...aiCfg, provider: v as any })}
                options={[
                  { value: 'auto', label: 'Tự động (mặc định hệ thống)' },
                  { value: 'gemini', label: 'Google Gemini' },
                  { value: 'openai', label: 'OpenAI / DeepSeek / OpenRouter' },
                  { value: 'claude', label: 'Anthropic Claude' },
                ]}
              />
            </Form.Item>
            <Form.Item label="Khóa kết nối AI (lưu riêng tư ngay trên trình duyệt của bạn)">
              <Input.Password
                value={aiCfg.apiKey}
                onChange={(e) => setAiCfg({ ...aiCfg, apiKey: e.target.value })}
                placeholder="Dán khóa API Gemini / OpenAI / DeepSeek / Claude..."
              />
            </Form.Item>
            <Row gutter={12}>
              <Col xs={24} sm={12}>
                <Form.Item label="Model (tùy chọn)">
                  <Input
                    value={aiCfg.model}
                    onChange={(e) => setAiCfg({ ...aiCfg, model: e.target.value })}
                    placeholder="vd: gemini-2.5-flash"
                  />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12}>
                <Form.Item label="Base URL (nếu dùng cổng tương thích)">
                  <Input
                    value={aiCfg.baseUrl}
                    onChange={(e) => setAiCfg({ ...aiCfg, baseUrl: e.target.value })}
                    placeholder="https://api.openai.com/v1"
                  />
                </Form.Item>
              </Col>
            </Row>
            <Button type="primary" icon={<SaveOutlined />} onClick={handleSaveAI}>
              Lưu cấu hình Đạo diễn AI
            </Button>
          </Form>
        </Card>

        {me?.user && (
          <Card
            title={
              <Space>
                <UserOutlined />
                <span>Tài khoản &amp; Đổi mật khẩu</span>
                <Tag color={me.user.role === 'admin' ? 'gold' : 'blue'} style={{ margin: 0 }}>
                  {me.user.role === 'admin' ? 'Quản trị viên' : 'Thành viên'}
                </Tag>
              </Space>
            }
            style={{ marginTop: 16 }}
          >
            <Space direction="vertical" size={4} style={{ marginBottom: 14 }}>
              <Typography.Text strong>{me.user.fullName || 'Người dùng Studio'}</Typography.Text>
              <Typography.Text type="secondary">{me.user.email}</Typography.Text>
            </Space>
            <Form form={pwForm} layout="vertical" onFinish={handleChangePassword}>
              <Form.Item
                name="currentPassword"
                label="Mật khẩu hiện tại"
                rules={[{ required: true, message: 'Vui lòng nhập mật khẩu hiện tại' }]}
              >
                <Input.Password prefix={<LockOutlined />} placeholder="Nhập mật khẩu hiện tại" />
              </Form.Item>
              <Row gutter={12}>
                <Col xs={24} sm={12}>
                  <Form.Item
                    name="newPassword"
                    label="Mật khẩu mới"
                    rules={[
                      { required: true, message: 'Nhập mật khẩu mới' },
                      { min: 6, message: 'Tối thiểu 6 ký tự' },
                    ]}
                  >
                    <Input.Password prefix={<LockOutlined />} placeholder="Tối thiểu 6 ký tự" />
                  </Form.Item>
                </Col>
                <Col xs={24} sm={12}>
                  <Form.Item
                    name="confirmPassword"
                    dependencies={['newPassword']}
                    label="Nhập lại mật khẩu mới"
                    rules={[
                      { required: true, message: 'Xác nhận mật khẩu mới' },
                      ({ getFieldValue }) => ({
                        validator(_, value) {
                          if (!value || getFieldValue('newPassword') === value) return Promise.resolve();
                          return Promise.reject(new Error('Không khớp mật khẩu mới'));
                        },
                      }),
                    ]}
                  >
                    <Input.Password prefix={<LockOutlined />} placeholder="Nhập lại mật khẩu mới" />
                  </Form.Item>
                </Col>
              </Row>
              <Button type="primary" icon={<LockOutlined />} htmlType="submit" loading={pwLoading}>
                Cập nhật mật khẩu
              </Button>
            </Form>
          </Card>
        )}
      </Col>

      <Col xs={24} lg={12}>
        <Card
          title={
            <Space>
              <BgColorsOutlined />
              <span>Giao diện & Bảng màu Studio (6 Themes)</span>
            </Space>
          }
        >
          <Typography.Paragraph type="secondary" style={{ marginBottom: 16 }}>
            Chọn phong cách hiển thị phù hợp thương hiệu và môi trường làm việc. Hệ thống tự động ghi nhớ cho lần mở sau.
          </Typography.Paragraph>
          <Row gutter={[12, 12]}>
            {STUDIO_THEMES.map((t) => {
              const selected = t.id === themeId;
              return (
                <Col xs={24} sm={12} key={t.id}>
                  <Card
                    size="small"
                    hoverable
                    onClick={() => {
                      onChangeTheme(t.id);
                      message.success(`Đã chuyển sang giao diện ${t.name}`);
                    }}
                    style={{
                      height: '100%',
                      borderWidth: selected ? 2 : 1,
                      borderColor: selected ? t.colorPrimary : undefined,
                    }}
                  >
                    <div
                      style={{
                        height: 44,
                        borderRadius: 8,
                        background: t.heroGradient,
                        marginBottom: 10,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        padding: '0 10px',
                      }}
                    >
                      <Space size={4}>
                        {t.previewSwatches.map((hex) => (
                          <span
                            key={hex}
                            style={{
                              width: 14,
                              height: 14,
                              borderRadius: '50%',
                              background: hex,
                              border: '1.5px solid rgba(255,255,255,0.6)',
                              display: 'inline-block',
                            }}
                          />
                        ))}
                      </Space>
                      {selected && <CheckCircleFilled style={{ color: '#fff', fontSize: 16 }} />}
                    </div>
                    <Space style={{ width: '100%', justifyContent: 'space-between', marginBottom: 4 }}>
                      <Typography.Text strong>{t.name}</Typography.Text>
                      <Tag bordered={false} color={t.isDark ? 'blue' : 'gold'} style={{ margin: 0, fontSize: 11 }}>
                        {t.isDark ? 'Nền tối' : 'Nền sáng'}
                      </Tag>
                    </Space>
                    <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                      {t.subtitle}
                    </Typography.Text>
                  </Card>
                </Col>
              );
            })}
          </Row>
        </Card>
      </Col>
    </Row>
  );
};
