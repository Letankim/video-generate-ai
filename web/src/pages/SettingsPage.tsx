import React, { useState } from 'react';
import { Alert, Button, Card, Col, Descriptions, Form, Input, Row, Space, Tag, Typography, message } from 'antd';
import { CheckCircleOutlined, SafetyCertificateOutlined, SaveOutlined } from '@ant-design/icons';
import { apiFetch, getBrandSettings, MeResponse, saveBrandSettings } from '../lib/api';

interface Props {
  me: MeResponse | null;
}

export const SettingsPage: React.FC<Props> = ({ me }) => {
  const [brand, setBrand] = useState(getBrandSettings());
  const [diag, setDiag] = useState<any>(null);
  const [checking, setChecking] = useState(false);

  const handleSave = () => {
    saveBrandSettings(brand);
    message.success('Đã lưu thông tin thương hiệu mặc định trên trình duyệt!');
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
