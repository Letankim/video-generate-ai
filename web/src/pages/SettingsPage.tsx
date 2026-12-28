import React, { useState } from 'react';
import { Alert, Button, Card, Col, Descriptions, Form, Input, Row, Space, Tag, Typography, message } from 'antd';
import { CheckCircleOutlined, SafetyCertificateOutlined, SaveOutlined, ThunderboltOutlined } from '@ant-design/icons';
import { getAISettings, getBrandSettings, MeResponse, saveAISettings, saveBrandSettings, apiFetch } from '../lib/api';

interface Props {
  me: MeResponse | null;
}

export const SettingsPage: React.FC<Props> = ({ me }) => {
  const [brand, setBrand] = useState(getBrandSettings());
  const [aiCfg, setAiCfg] = useState(getAISettings());
  const [diag, setDiag] = useState<any>(null);
  const [checking, setChecking] = useState(false);

  const handleSave = () => {
    saveBrandSettings(brand);
    message.success('Đã lưu thông tin thương hiệu mặc định trên trình duyệt!');
  };

  const handleSaveAI = () => {
    saveAISettings(aiCfg);
    message.success('Đã lưu cấu hình Đạo diễn AI ngay trên trình duyệt (không gửi lên GitHub)!');
  };

  const handleCheck = async () => {
    setChecking(true);
    try {
      setDiag(await apiFetch('/api/gh-check'));
    } catch (e: any) {
      setDiag({ ok: false, detail: e.message });
    } finally {
      setChecking(false);
    }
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

        <Card title={<Space><ThunderboltOutlined style={{ color: '#f59e0b' }} /><span>Cấu hình Đạo diễn AI (Đa nhà cung cấp)</span></Space>} style={{ marginTop: 16 }}>
          <Form layout="vertical">
            <Form.Item label="Nhà cung cấp AI">
              <select
                value={aiCfg.provider}
                onChange={(e) => setAiCfg({ ...aiCfg, provider: e.target.value as any })}
                style={{ width: '100%', padding: '8px 10px', borderRadius: 8, border: '1px solid #475569', background: 'transparent', color: 'inherit' }}
              >
                <option value="auto">Tự động (ưu tiên Secret trên Cloudflare)</option>
                <option value="gemini">Google Gemini (có gói miễn phí)</option>
                <option value="openai">OpenAI / DeepSeek / OpenRouter</option>
                <option value="claude">Anthropic Claude</option>
              </select>
            </Form.Item>
            <Form.Item label="API Key (lưu bảo mật ngay trên trình duyệt của bạn)">
              <Input.Password
                value={aiCfg.apiKey}
                onChange={(e) => setAiCfg({ ...aiCfg, apiKey: e.target.value })}
                placeholder="Dán key Gemini (AIza...) / OpenAI (sk-...) / DeepSeek / Claude..."
              />
            </Form.Item>
            <Row gutter={12}>
              <Col span={12}>
                <Form.Item label="Model (tùy chọn)">
                  <Input
                    value={aiCfg.model}
                    onChange={(e) => setAiCfg({ ...aiCfg, model: e.target.value })}
                    placeholder="vd: gemini-2.5-flash"
                  />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item label="Base URL (nếu dùng DeepSeek/OpenRouter)">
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
      </Col>

      <Col xs={24} lg={12}>
        <Card
          title="Cấu hình Cloudflare Workers & GitHub Actions"
          extra={
            <Button icon={<SafetyCertificateOutlined />} loading={checking} onClick={handleCheck}>
              Kiểm tra GitHub PAT
            </Button>
          }
        >
          {diag && (
            <Alert
              style={{ marginBottom: 16 }}
              type={diag.ok ? 'success' : 'error'}
              showIcon
              message={diag.ok ? 'Token hoạt động chính xác!' : `Lỗi xác thực (${diag.status || 'PAT'})`}
              description={
                <>
                  <div>{diag.detail}</div>
                  {diag.fixHint && <div style={{ marginTop: 4, fontWeight: 600 }}>{diag.fixHint}</div>}
                </>
              }
            />
          )}

          <Descriptions column={1} bordered size="small" style={{ marginBottom: 16 }}>
            <Descriptions.Item label="GitHub Repository">
              <code>{me?.repo || 'Letankim/video-generate-ai'}</code>
            </Descriptions.Item>
            <Descriptions.Item label="Cloudflare Account ID">
              <code>4c58602dac07709e9895504d1cbb0451</code>
            </Descriptions.Item>
            <Descriptions.Item label="Worker Name">
              <code>video-generate-ai</code>
            </Descriptions.Item>
            <Descriptions.Item label="Trạng thái GH_PAT">
              <Tag color={me?.hasGitHub ? 'success' : 'warning'}>{me?.hasGitHub ? 'Đã cấu hình' : 'Chưa cấu hình'}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="Trạng thái APP_PASSWORD">
              <Tag color={me?.hasPassword ? 'success' : 'warning'}>{me?.hasPassword ? 'Đã cấu hình' : 'Chưa cấu hình'}</Tag>
            </Descriptions.Item>
          </Descriptions>

          <Alert
            type="info"
            showIcon
            icon={<CheckCircleOutlined />}
            message="Nếu gặp lỗi 'GitHub không nhận lệnh (403/404)'"
            description={
              <Typography.Paragraph style={{ margin: '6px 0 0', fontSize: 13 }}>
                1. Vào <b>GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens</b>.
                <br />2. Chọn <b>Only select repositories → Letankim/video-generate-ai</b>.
                <br />3. Trong <b>Repository permissions</b>, bật:
                <br />   • <b>Actions</b> = <code>Read and write</code>
                <br />   • <b>Contents</b> = <code>Read and write</code>
                <br />4. Dán token mới vào Secret <b>GH_PAT</b> của repo → chạy lại workflow <b>Deploy Web</b>.
              </Typography.Paragraph>
            }
          />
        </Card>
      </Col>
    </Row>
  );
};
