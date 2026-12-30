import React, { useState } from 'react';
import { Button, Card, Col, Form, Input, Row, Select, Space, Tag, Typography, message } from 'antd';
import { BgColorsOutlined, CheckCircleFilled, LockOutlined, SaveOutlined, ThunderboltOutlined, UserOutlined } from '@ant-design/icons';
import { SoundOutlined } from '@ant-design/icons';
import { apiFetch, getAISettings, getBrandSettings, getVoiceSettings, MeResponse, saveAISettings, saveBrandSettings, saveVoiceSettings } from '../lib/api';
import { VOICE_STYLE_OPTIONS } from '../lib/voiceCatalog';
import { STUDIO_THEMES, StudioThemeId } from '../lib/themePresets';

interface Props {
  me?: MeResponse | null;
  themeId: StudioThemeId;
  onChangeTheme: (id: StudioThemeId) => void;
}

export const SettingsPage: React.FC<Props> = ({ me, themeId, onChangeTheme }) => {
  const [brand, setBrand] = useState(getBrandSettings());
  const [aiCfg, setAiCfg] = useState(getAISettings());
  const [voiceCfg, setVoiceCfg] = useState(getVoiceSettings());
  const [elPreviewPreset, setElPreviewPreset] = useState('storyteller');
  const [elPreviewEmo, setElPreviewEmo] = useState('funny');
  const [elPreviewText, setElPreviewText] = useState('[chuckles] Ở cái xóm này, ai cũng tưởng ảnh lạnh lùng lắm... nhưng hóa ra ảnh thương cả nhà nhất đó!');
  const [elPreviewUrl, setElPreviewUrl] = useState<string>('');
  const [elPreviewLoading, setElPreviewLoading] = useState(false);
  const [pwLoading, setPwLoading] = useState(false);
  const [pwForm] = Form.useForm();

  const handleSaveVoice = () => {
    saveVoiceSettings(voiceCfg);
    message.success('Đã lưu cấu hình Giọng đọc Biểu Cảm trên trình duyệt!');
  };

  const handlePreviewElevenLabs = async () => {
    setElPreviewLoading(true);
    try {
      const res = await fetch('/api/voice/elevenlabs/preview', {
        method: 'POST',
        credentials: 'include',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({
          text: elPreviewText,
          voiceId: elPreviewPreset === 'custom' && voiceCfg.elevenlabsVoiceId ? voiceCfg.elevenlabsVoiceId : elPreviewPreset,
          emotion: elPreviewEmo,
          apiKey: voiceCfg.elevenlabsKey || undefined,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({} as any));
        throw new Error(err?.error || `Lỗi nghe thử (${res.status})`);
      }
      const blob = await res.blob();
      if (elPreviewUrl) URL.revokeObjectURL(elPreviewUrl);
      const nextUrl = URL.createObjectURL(blob);
      setElPreviewUrl(nextUrl);
      message.success('Đã tạo mẫu nghe thử ElevenLabs!');
    } catch (e: any) {
      message.error(e?.message || 'Không tạo được mẫu nghe thử ElevenLabs.');
    } finally {
      setElPreviewLoading(false);
    }
  };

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

        <Card
          title={
            <Space>
              <SoundOutlined style={{ color: '#22c55e' }} />
              <span>Giọng đọc Biểu Cảm Cao (ElevenLabs v3 &amp; Huấn luyện Model)</span>
              <Tag color={me?.capabilities?.elevenlabs ? 'green' : 'default'} style={{ margin: 0 }}>
                {me?.capabilities?.elevenlabs ? 'Máy chủ đã bật ElevenLabs' : 'Dùng khóa trình duyệt hoặc thêm Secret'}
              </Tag>
            </Space>
          }
          style={{ marginTop: 16 }}
        >
          <Form layout="vertical">
            <Form.Item
              label="Khóa ElevenLabs API (chỉ dùng nghe thử trực tiếp trên trình duyệt)"
              extra="Để kết xuất video trên cloud bằng ElevenLabs, hãy thêm GitHub Secret: ELEVENLABS_API_KEY (và tùy chọn VIENEU_BACKBONE_REPO nếu dùng model đã fine-tune)."
            >
              <Input.Password
                value={voiceCfg.elevenlabsKey}
                onChange={(e) => setVoiceCfg({ ...voiceCfg, elevenlabsKey: e.target.value })}
                placeholder="sk_..."
              />
            </Form.Item>
            <Row gutter={12}>
              <Col xs={24} sm={12}>
                <Form.Item label="Voice ID ElevenLabs riêng (tùy chọn)">
                  <Input
                    value={voiceCfg.elevenlabsVoiceId}
                    onChange={(e) => setVoiceCfg({ ...voiceCfg, elevenlabsVoiceId: e.target.value })}
                    placeholder="vd: pNInz6obpgDQGcFmaJgB"
                  />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12}>
                <Form.Item label="Phong cách diễn xuất mặc định">
                  <Select
                    value={voiceCfg.defaultVoiceStyle}
                    onChange={(v) => setVoiceCfg({ ...voiceCfg, defaultVoiceStyle: v })}
                    options={VOICE_STYLE_OPTIONS}
                  />
                </Form.Item>
              </Col>
            </Row>
            <Button type="primary" icon={<SaveOutlined />} onClick={handleSaveVoice}>
              Lưu cấu hình Giọng đọc
            </Button>
          </Form>

          <div style={{ marginTop: 16, paddingTop: 14, borderTop: '1px solid rgba(148,163,184,0.22)' }}>
            <Typography.Text strong style={{ display: 'block', marginBottom: 8 }}>
              Nghe thử ElevenLabs ngay
            </Typography.Text>
            <Row gutter={[8, 8]} style={{ marginBottom: 8 }}>
              <Col xs={24} sm={12}>
                <Select
                  style={{ width: '100%' }}
                  value={elPreviewPreset}
                  onChange={setElPreviewPreset}
                  options={[
                    { value: 'storyteller', label: 'Nam Kể Chuyện Biểu Cảm' },
                    { value: 'narrator_f', label: 'Nữ Kể Chuyện Ấm Áp' },
                    { value: 'drama_m', label: 'Nam Kịch Tính Năng Động' },
                    { value: 'drama_f', label: 'Nữ Sắc Sảo Điện Ảnh' },
                    { value: 'deep_m', label: 'Nam Trầm Quyền Lực' },
                    { value: 'warm_f', label: 'Nữ Dịu Dàng Cảm Xúc' },
                    ...(voiceCfg.elevenlabsVoiceId ? [{ value: 'custom', label: `Giọng riêng (${voiceCfg.elevenlabsVoiceId.slice(0, 10)})` }] : []),
                  ]}
                />
              </Col>
              <Col xs={24} sm={12}>
                <Select
                  style={{ width: '100%' }}
                  value={elPreviewEmo}
                  onChange={setElPreviewEmo}
                  options={[
                    { value: 'funny', label: 'Cười / Hài hước' },
                    { value: 'excited', label: 'Hào hứng / Vui' },
                    { value: 'dramatic', label: 'Giận dữ / Kịch tính' },
                    { value: 'surprised', label: 'Bất ngờ / Sốc' },
                    { value: 'sad', label: 'Buồn / Xúc động' },
                    { value: 'whisper', label: 'Thì thầm / Căng thẳng' },
                    { value: 'warm', label: 'Ấm áp / Dịu dàng' },
                    { value: 'neutral', label: 'Tự nhiên' },
                  ]}
                />
              </Col>
            </Row>
            <Input.TextArea
              rows={2}
              value={elPreviewText}
              onChange={(e) => setElPreviewText(e.target.value)}
              style={{ marginBottom: 8 }}
            />
            <Space wrap>
              <Button icon={<SoundOutlined />} loading={elPreviewLoading} onClick={handlePreviewElevenLabs}>
                Tạo &amp; Nghe thử
              </Button>
              {elPreviewUrl && <audio controls src={elPreviewUrl} style={{ height: 32 }} />}
            </Space>
          </div>

          <div style={{ marginTop: 16, paddingTop: 14, borderTop: '1px solid rgba(148,163,184,0.22)' }}>
            <Typography.Text strong style={{ display: 'block', marginBottom: 6 }}>
              Hiệu chuẩn phong cách &amp; Huấn luyện model riêng (CLI)
            </Typography.Text>
            <Typography.Paragraph type="secondary" style={{ fontSize: 12, marginBottom: 6 }}>
              Hiệu chuẩn nhịp nghỉ / EQ / độ nảy từ bất kỳ video mẫu nào:
            </Typography.Paragraph>
            <Typography.Text code copyable style={{ fontSize: 11, display: 'block', marginBottom: 8 }}>
              python scripts/train_voice_style.py --input mau.mp4 --profile storyteller_pro
            </Typography.Text>
            <Typography.Paragraph type="secondary" style={{ fontSize: 12, marginBottom: 6 }}>
              Tạo dataset &amp; fine-tune LoRA cho VieNeu-TTS v3-Turbo trên GPU (Colab / RunPod):
            </Typography.Paragraph>
            <Typography.Text code copyable style={{ fontSize: 11, display: 'block' }}>
              python scripts/train_vieneu_lora.py prepare-dataset --input-dir ./voices --out-dir ./ds_vn
            </Typography.Text>
          </div>
        </Card>
      </Col>
    </Row>
  );
};
