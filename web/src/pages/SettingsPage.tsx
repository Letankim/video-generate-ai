import React, { useCallback, useEffect, useRef, useState } from 'react';
import {
  Button,
  Card,
  Col,
  Empty,
  Form,
  Input,
  Modal,
  Popconfirm,
  Row,
  Select,
  Slider,
  Space,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  BgColorsOutlined,
  CheckCircleFilled,
  DeleteOutlined,
  EditOutlined,
  LockOutlined,
  PictureOutlined,
  PlusOutlined,
  SaveOutlined,
  SoundOutlined,
  ThunderboltOutlined,
  UploadOutlined,
  UserOutlined,
} from '@ant-design/icons';
import {
  apiFetch,
  ChannelProfile,
  compressLogoFile,
  createChannel,
  deleteChannel,
  fetchChannels,
  getAISettings,
  getBrandSettings,
  getVoiceSettings,
  MeResponse,
  saveAISettings,
  saveBrandSettings,
  saveVoiceSettings,
  updateChannel,
  WATERMARK_POSITION_OPTIONS,
  WatermarkPosition,
} from '../lib/api';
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

  // Multi-channel Watermark management
  const [channels, setChannels] = useState<ChannelProfile[]>([]);
  const [chLoading, setChLoading] = useState(false);
  const [chModalOpen, setChModalOpen] = useState(false);
  const [chEditing, setChEditing] = useState<ChannelProfile | null>(null);
  const [chName, setChName] = useState('');
  const [chPos, setChPos] = useState<WatermarkPosition>('top_right');
  const [chOpacity, setChOpacity] = useState(0.85);
  const [chScale, setChScale] = useState(0.22);
  const [chLogoPreview, setChLogoPreview] = useState('');
  const [chLogoBase64, setChLogoBase64] = useState('');
  const [chLogoMime, setChLogoMime] = useState<'image/png' | 'image/jpeg' | 'image/webp'>('image/png');
  const [chRemoveLogo, setChRemoveLogo] = useState(false);
  const [chSaving, setChSaving] = useState(false);
  const [failedLogos, setFailedLogos] = useState<Record<string, boolean>>({});
  const logoInputRef = useRef<HTMLInputElement | null>(null);

  const loadChannels = useCallback(async () => {
    setChLoading(true);
    try {
      const list = await fetchChannels();
      setChannels(list);
      setFailedLogos({});
    } catch {
      setChannels([]);
    } finally {
      setChLoading(false);
    }
  }, []);

  useEffect(() => {
    loadChannels();
  }, [loadChannels]);

  const openCreateChannel = () => {
    setChEditing(null);
    setChName('');
    setChPos('top_right');
    setChOpacity(0.85);
    setChScale(0.22);
    setChLogoPreview('');
    setChLogoBase64('');
    setChLogoMime('image/png');
    setChRemoveLogo(false);
    setChModalOpen(true);
  };

  const openEditChannel = (ch: ChannelProfile) => {
    setChEditing(ch);
    setChName(ch.name);
    setChPos(ch.defaultPosition);
    setChOpacity(ch.defaultOpacity);
    setChScale(ch.defaultScale);
    setChLogoPreview(ch.hasLogo ? ch.logoUrl : '');
    setChLogoBase64('');
    setChLogoMime('image/png');
    setChRemoveLogo(false);
    setChModalOpen(true);
  };

  const handlePickLogoFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    e.target.value = '';
    if (!file) return;
    try {
      const processed = await compressLogoFile(file, 1400);
      setChLogoPreview(processed.dataUrl);
      setChLogoBase64(processed.base64);
      setChLogoMime(processed.mime);
      setChRemoveLogo(false);
      message.success(`Đã tối ưu logo (${processed.width}×${processed.height}px, giữ nền trong suốt).`);
    } catch (err: any) {
      message.error(err?.message || 'Không xử lý được tệp logo.');
    }
  };

  const handleSaveChannel = async () => {
    const cleanName = chName.trim();
    if (!cleanName) {
      message.warning('Vui lòng nhập tên kênh.');
      return;
    }
    setChSaving(true);
    try {
      if (chEditing) {
        await updateChannel(chEditing.id, {
          name: cleanName,
          defaultPosition: chPos,
          defaultOpacity: chOpacity,
          defaultScale: chScale,
          ...(chLogoBase64 ? { logoBase64: chLogoBase64, logoMime: chLogoMime } : {}),
          ...(chRemoveLogo ? { removeLogo: true } : {}),
        });
        message.success(`Đã cập nhật kênh "${cleanName}"!`);
      } else {
        await createChannel({
          name: cleanName,
          ...(chLogoBase64 ? { logoBase64: chLogoBase64, logoMime: chLogoMime } : {}),
          defaultPosition: chPos,
          defaultOpacity: chOpacity,
          defaultScale: chScale,
        });
        message.success(`Đã thêm kênh "${cleanName}"!`);
      }
      setChModalOpen(false);
      await loadChannels();
    } catch (err: any) {
      message.error(err?.message || 'Không lưu được kênh.');
    } finally {
      setChSaving(false);
    }
  };

  const handleDeleteChannel = async (ch: ChannelProfile) => {
    try {
      await deleteChannel(ch.id);
      message.success(`Đã xóa kênh "${ch.name}"`);
      await loadChannels();
    } catch (err: any) {
      message.error(err?.message || 'Không xóa được kênh.');
    }
  };

  const posLabel = (pos: WatermarkPosition) =>
    WATERMARK_POSITION_OPTIONS.find((x) => x.value === pos)?.label || pos;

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
      <Col span={24}>
        <Card
          title={
            <Space>
              <PictureOutlined style={{ color: '#c48f36' }} />
              <span>Quản lý Kênh &amp; Logo Watermark (Đa kênh)</span>
              <Tag color="gold" style={{ margin: 0 }}>{channels.length} kênh</Tag>
            </Space>
          }
          extra={
            <Button type="primary" icon={<PlusOutlined />} onClick={openCreateChannel}>
              Thêm kênh mới
            </Button>
          }
          loading={chLoading}
        >
          <Typography.Paragraph type="secondary" style={{ marginBottom: 14 }}>
            Tải sẵn logo PNG trong suốt (hoặc WebP/JPG) cho nhiều kênh riêng biệt. Khi tạo video ở bất kỳ Studio nào, bật công tắc Watermark để chọn đúng logo kênh cần đóng dấu.
          </Typography.Paragraph>
          {channels.length === 0 ? (
            <Empty
              image={Empty.PRESENTED_IMAGE_SIMPLE}
              description="Chưa có kênh watermark nào. Bấm 'Thêm kênh mới' để tải logo PNG trong suốt."
            />
          ) : (
            <Row gutter={[12, 12]}>
              {channels.map((ch) => (
                <Col xs={24} sm={12} md={8} xl={6} key={ch.id}>
                  <Card
                    size="small"
                    styles={{ body: { display: 'flex', flexDirection: 'column', gap: 10, height: '100%' } }}
                  >
                    <div
                      style={{
                        height: 78,
                        borderRadius: 8,
                        backgroundColor: '#111318',
                        backgroundImage:
                          'linear-gradient(45deg, rgba(148,163,184,0.16) 25%, transparent 25%), ' +
                          'linear-gradient(-45deg, rgba(148,163,184,0.16) 25%, transparent 25%), ' +
                          'linear-gradient(45deg, transparent 75%, rgba(148,163,184,0.16) 75%), ' +
                          'linear-gradient(-45deg, transparent 75%, rgba(148,163,184,0.16) 75%)',
                        backgroundSize: '14px 14px',
                        backgroundPosition: '0 0, 0 7px, 7px -7px, -7px 0',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        padding: 10,
                      }}
                    >
                      {ch.hasLogo && !failedLogos[ch.logoUrl] ? (
                        <img
                          key={ch.logoUrl}
                          src={ch.logoUrl}
                          alt={ch.name}
                          onError={() => setFailedLogos((prev) => ({ ...prev, [ch.logoUrl]: true }))}
                          style={{
                            maxHeight: 54,
                            maxWidth: '92%',
                            objectFit: 'contain',
                            opacity: ch.defaultOpacity,
                          }}
                        />
                      ) : (
                        <Tag style={{ margin: 0, fontSize: 12 }}>{ch.name}</Tag>
                      )}
                    </div>
                    <Typography.Text strong ellipsis style={{ fontSize: 14 }}>
                      {ch.name}
                    </Typography.Text>
                    <Space wrap size={4}>
                      <Tag bordered={false} style={{ margin: 0, fontSize: 11 }}>{posLabel(ch.defaultPosition)}</Tag>
                      <Tag bordered={false} color="blue" style={{ margin: 0, fontSize: 11 }}>
                        Rõ {Math.round(ch.defaultOpacity * 100)}%
                      </Tag>
                      <Tag bordered={false} color="gold" style={{ margin: 0, fontSize: 11 }}>
                        Cỡ {Math.round(ch.defaultScale * 100)}%
                      </Tag>
                    </Space>
                    <Space style={{ marginTop: 'auto', width: '100%', justifyContent: 'space-between' }}>
                      <Button size="small" icon={<EditOutlined />} onClick={() => openEditChannel(ch)}>
                        Sửa
                      </Button>
                      <Popconfirm
                        title={`Xóa kênh "${ch.name}"?`}
                        okText="Xóa"
                        cancelText="Hủy"
                        okButtonProps={{ danger: true }}
                        onConfirm={() => handleDeleteChannel(ch)}
                      >
                        <Button size="small" danger icon={<DeleteOutlined />}>
                          Xóa
                        </Button>
                      </Popconfirm>
                    </Space>
                  </Card>
                </Col>
              ))}
            </Row>
          )}
        </Card>

        <Modal
          title={chEditing ? `Chỉnh sửa kênh: ${chEditing.name}` : 'Thêm kênh Watermark mới'}
          open={chModalOpen}
          onCancel={() => setChModalOpen(false)}
          onOk={handleSaveChannel}
          okText={chEditing ? 'Lưu thay đổi' : 'Tạo kênh'}
          cancelText="Hủy"
          confirmLoading={chSaving}
          width={560}
        >
          <Form layout="vertical" style={{ marginTop: 8 }}>
            <Form.Item label="Tên kênh" required>
              <Input
                value={chName}
                onChange={(e) => setChName(e.target.value)}
                maxLength={60}
                placeholder="VD: Chuyên Nói Xàm, AI Studio Official..."
              />
            </Form.Item>

            <Form.Item
              label="Logo Watermark (khuyên dùng PNG nền trong suốt)"
              extra="Hệ thống tự giữ kênh alpha trong suốt và tối ưu kích thước (tối đa 1400px, ~1.5 MB). Nếu không tải ảnh, video sẽ dùng nhãn chữ tên kênh."
            >
              <input
                ref={logoInputRef}
                type="file"
                accept="image/png,image/webp,image/jpeg"
                style={{ display: 'none' }}
                onChange={handlePickLogoFile}
              />
              <Space wrap style={{ marginBottom: 10 }}>
                <Button icon={<UploadOutlined />} onClick={() => logoInputRef.current?.click()}>
                  {chLogoPreview ? 'Đổi tệp logo khác' : 'Chọn tệp logo PNG / WebP / JPG'}
                </Button>
                {chLogoPreview && (
                  <Button
                    danger
                    icon={<DeleteOutlined />}
                    onClick={() => {
                      setChLogoPreview('');
                      setChLogoBase64('');
                      setChRemoveLogo(true);
                    }}
                  >
                    Gỡ logo
                  </Button>
                )}
              </Space>

              <Row gutter={10}>
                <Col span={12}>
                  <div
                    style={{
                      height: 82,
                      borderRadius: 8,
                      background: '#111318',
                      border: '1px solid rgba(148,163,184,0.28)',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      padding: 8,
                    }}
                  >
                    {chLogoPreview ? (
                      <img
                        src={chLogoPreview}
                        alt="Preview dark"
                        style={{ maxHeight: 52, maxWidth: '92%', objectFit: 'contain', opacity: chOpacity }}
                      />
                    ) : (
                      <Typography.Text style={{ color: '#94a3b8', fontSize: 11 }}>
                        {chName.trim() || 'Chưa có logo'}
                      </Typography.Text>
                    )}
                    <span style={{ fontSize: 9, color: '#64748b', marginTop: 4 }}>Xem trước nền tối</span>
                  </div>
                </Col>
                <Col span={12}>
                  <div
                    style={{
                      height: 82,
                      borderRadius: 8,
                      background: '#F4EFE6',
                      border: '1px solid rgba(148,163,184,0.35)',
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      justifyContent: 'center',
                      padding: 8,
                    }}
                  >
                    {chLogoPreview ? (
                      <img
                        src={chLogoPreview}
                        alt="Preview light"
                        style={{ maxHeight: 52, maxWidth: '92%', objectFit: 'contain', opacity: chOpacity }}
                      />
                    ) : (
                      <Typography.Text style={{ color: '#475569', fontSize: 11 }}>
                        {chName.trim() || 'Chưa có logo'}
                      </Typography.Text>
                    )}
                    <span style={{ fontSize: 9, color: '#64748b', marginTop: 4 }}>Xem trước nền sáng</span>
                  </div>
                </Col>
              </Row>
            </Form.Item>

            <Form.Item label="Vị trí mặc định khi đóng dấu">
              <Select
                value={chPos}
                onChange={(v) => setChPos(v as WatermarkPosition)}
                options={WATERMARK_POSITION_OPTIONS}
              />
            </Form.Item>
            <Row gutter={16}>
              <Col span={12}>
                <Form.Item label={`Độ rõ mặc định: ${Math.round(chOpacity * 100)}%`}>
                  <Slider
                    min={25}
                    max={100}
                    step={5}
                    value={Math.round(chOpacity * 100)}
                    onChange={(v) => setChOpacity(Number(v) / 100)}
                  />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item label={`Kích thước mặc định: ${Math.round(chScale * 100)}%`}>
                  <Slider
                    min={8}
                    max={30}
                    step={1}
                    value={Math.round(chScale * 100)}
                    onChange={(v) => setChScale(Number(v) / 100)}
                  />
                </Form.Item>
              </Col>
            </Row>
          </Form>
        </Modal>
      </Col>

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
