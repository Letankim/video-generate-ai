import React, { useMemo, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Divider,
  Form,
  Input,
  Row,
  Select,
  Slider,
  Space,
  Switch,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  CheckCircleOutlined,
  CopyOutlined,
  EditOutlined,
  LinkOutlined,
  RocketOutlined,
  ThunderboltOutlined,
  WarningOutlined,
} from '@ant-design/icons';
import { apiFetch, getBrandSettings, MeResponse, MusicTrack } from '../lib/api';
import { MUSIC_OPTIONS_FALLBACK, WHITEBOARD_TEMPLATES } from '../data/templates';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VideoPaintEffectsPanel } from '../components/VideoPaintEffectsPanel';
import { DEFAULT_STUDIO_STYLE, StudioStyleState } from '../data/studioPresets';
import { validateWhiteboardScript } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { buildVoiceSelectOptions } from '../lib/voiceCatalog';

interface Props {
  me: MeResponse | null;
  musicList: MusicTrack[];
  voices: string[];
  clones: string[];
  activeJob: string | null;
  onJobStarted: (id: string) => void;
  onJobReset: () => void;
  onVideoCreated: () => void;
}

interface ParsedCell {
  index: number;
  big: string;
  small: string;
  say: string;
  img?: string;
  cta: boolean;
}

function parseWhiteboardScript(script: string): { title: string; cells: ParsedCell[]; estSec: number } {
  const lines = script.split(/\r?\n/);
  let title = '';
  const body: string[] = [];
  for (const l of lines) {
    if (/^TIÊU ĐỀ\s*:/i.test(l.trim())) title = l.replace(/^TIÊU ĐỀ\s*:/i, '').trim();
    else if (/^NGUỒN\s*:/i.test(l.trim())) continue;
    else if (/^KIỂM TRA/i.test(l.trim())) break;
    else body.push(l);
  }
  const chunks = body.join('\n').split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean);
  const cells: ParsedCell[] = chunks.map((ch, idx) => {
    const ls = ch.split('\n').map((x) => x.trim()).filter(Boolean);
    const head = ls[0] || '';
    const imgMatch = head.match(/@([a-z0-9_]+)/i);
    const cleanHead = head.replace(/@[a-z0-9_]+/gi, '').trim();
    const [big, small = ''] = cleanHead.split('|').map((s) => s.trim());
    return {
      index: idx + 1,
      big,
      small,
      say: ls.slice(1).join(' '),
      img: imgMatch?.[1],
      cta: head.includes('@logo'),
    };
  });
  const words = cells.reduce((acc, c) => acc + (c.say ? c.say.split(/\s+/).length : 0), 0);
  return { title: title || cells[0]?.big || 'Video mới', cells, estSec: Math.round(words / 3.2) };
}

export const WhiteboardStudio: React.FC<Props> = ({
  me,
  musicList,
  voices,
  clones,
  activeJob,
  onJobStarted,
  onJobReset,
  onVideoCreated,
}) => {
  const brandDefaults = getBrandSettings();
  const [script, setScript] = useState(WHITEBOARD_TEMPLATES[0].script);
  const [voice, setVoice] = useState('vina:Hải Đăng');
  const [speed, setSpeed] = useState(1.0);
  const [music, setMusic] = useState(WHITEBOARD_TEMPLATES[0].music || 'cong_nghe');
  const [musicVol, setMusicVol] = useState(50);
  const [colorMode, setColorMode] = useState<'it' | 'het'>('het');
  const [paperStyle, setPaperStyle] = useState<'paper' | 'whiteboard' | 'kraft' | 'notebook' | 'chalkboard'>('paper');
  const [painterMode, setPainterMode] = useState<'vp3stage' | 'classic'>('vp3stage');
  const [studioStyle, setStudioStyle] = useState<StudioStyleState>(DEFAULT_STUDIO_STYLE);
  const [brand, setBrand] = useState(brandDefaults.brandName);
  const [phone, setPhone] = useState(brandDefaults.hotline);
  const [showBrand, setShowBrand] = useState(true);
  const [cta, setCta] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const [urlInput, setUrlInput] = useState('');
  const [urlLoading, setUrlLoading] = useState(false);

  const parsed = useMemo(() => parseWhiteboardScript(script), [script]);
  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));
  if (!musicOptions.some((m) => m.value === 'tat')) {
    musicOptions.push({ value: 'tat', label: 'Tắt nhạc nền' });
  }

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: false, vieneuPrefix: 'vieneu:' }),
    [voices, clones]
  );

  const handleRender = async () => {
    if (parsed.cells.length === 0) {
      message.warning('Kịch bản đang trống!');
      return;
    }
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/tao', {
        method: 'POST',
        body: JSON.stringify({
          script,
          voice,
          toc_do: speed,
          tu_nhien: true,
          show_brand: showBrand,
          phone: showBrand ? phone : '',
          brand: showBrand ? brand : '',
          cta: showBrand ? cta : false,
          nhac: music,
          nhac_vol: musicVol,
          mau: colorMode,
          paper_style: paperStyle,
          painter_mode: painterMode,
          look: studioStyle.look,
          transition: studioStyle.transition,
          sub_style: studioStyle.subStyle,
          studio_fx: studioStyle.studioFx,
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng video #${res.id}`);
    } catch (e: any) {
      setSubmitErr(e.message);
      message.error('Không gửi được lệnh dựng — xem hướng dẫn chi tiết bên trên.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleExtractUrl = async () => {
    if (!urlInput.trim()) return;
    setUrlLoading(true);
    try {
      const res = await apiFetch<{ text?: string; job?: string }>('/api/chep-loi', {
        method: 'POST',
        body: JSON.stringify({ url: urlInput.trim() }),
      });
      if (res.text) {
        setAiModal(true);
        message.success('Đã lấy lời video thành công! Bấm "AI tự lên toàn bộ kịch bản" để chuyển hóa.');
      } else {
        message.info('Đang xử lý video dài, vui lòng thử lại sau vài giây.');
      }
    } catch (e: any) {
      message.error(e.message);
    } finally {
      setUrlLoading(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      {submitErr && <Alert type="error" showIcon closable onClose={() => setSubmitErr(null)} message={submitErr} />}
      {activeJob && (
        <JobProgressCard
          engine="vetay"
          jobId={activeJob}
          onDone={onVideoCreated}
          onReset={onJobReset}
          onRetry={handleRender}
        />
      )}

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={14}>
          <Card
            title={
              <Space>
                <EditOutlined />
                <span>Soạn kịch bản Video Vẽ Tay</span>
              </Space>
            }
            extra={<Tag color="blue">14 chủ đề không trùng</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder="Chọn 1 trong 14 mẫu"
                style={{ width: 240 }}
                showSearch
                optionFilterProp="label"
                onChange={(id) => {
                  const t = WHITEBOARD_TEMPLATES.find((x) => x.id === id);
                  if (t) {
                    setScript(t.script);
                    if (t.music) setMusic(t.music);
                    message.success(`Đã nạp mẫu: ${t.name}`);
                  }
                }}
                options={WHITEBOARD_TEMPLATES.map((t) => ({ value: t.id, label: `[${t.category}] ${t.name}` }))}
              />
              <Button
                icon={<CopyOutlined />}
                onClick={() => {
                  navigator.clipboard.writeText(buildExternalAIPrompt({ engine: 'vetay', musicList }));
                  message.success('Đã chép Prompt HD Vẽ Tay kèm 14 mã nhạc nền!');
                }}
              >
                Chép Prompt AI
              </Button>
              <Button type="primary" icon={<ThunderboltOutlined />} onClick={() => setAiModal(true)}>
                Đạo diễn AI
              </Button>
            </div>
            <Input.TextArea
              className="script-editor"
              value={script}
              onChange={(e) => setScript(e.target.value)}
              autoSize={{ minRows: 18, maxRows: 28 }}
              placeholder="Nhập kịch bản theo mẫu..."
            />
            {(() => {
              const r = validateWhiteboardScript(script);
              return (
                <Space size={6} wrap style={{ marginTop: 10 }}>
                  <Tag icon={r.ok ? <CheckCircleOutlined /> : <WarningOutlined />} color={r.ok ? 'success' : 'error'}>
                    {r.summary.join(' · ')}
                  </Tag>
                  {r.errors.map((e, i) => <Tag key={`e${i}`} color="red">{e}</Tag>)}
                  {r.warnings.slice(0, 2).map((w, i) => <Tag key={`w${i}`} color="orange">{w}</Tag>)}
                </Space>
              );
            })()}
            <Divider style={{ margin: '14px 0' }} />
            <Space.Compact style={{ width: '100%' }}>
              <Input
                prefix={<LinkOutlined />}
                placeholder="Dán link TikTok / YouTube / Reels để trích xuất lời thoại nhanh"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
              />
              <Button loading={urlLoading} onClick={handleExtractUrl}>
                Lấy lời
              </Button>
            </Space.Compact>
          </Card>
        </Col>

        <Col xs={24} lg={10}>
          <Space direction="vertical" size={16} style={{ width: '100%' }}>
            <Card title="Cấu hình kết xuất (Render)">
              <Form layout="vertical" size="middle">
                <Row gutter={12}>
                  <Col span={12}>
                    <Form.Item label="Giọng đọc (Vina-TTS cảm xúc · VieNeu · Edge)">
                      <Select
                        value={voice}
                        onChange={setVoice}
                        options={voiceOptions}
                        showSearch
                        optionFilterProp="label"
                        popupMatchSelectWidth={false}
                        placeholder="Chọn giọng đọc..."
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item label="Nhạc nền (Auto-Duck)">
                      <Select value={music} onChange={setMusic} options={musicOptions} showSearch optionFilterProp="label" />
                    </Form.Item>
                  </Col>
                </Row>
                <Form.Item label={`Âm lượng nhạc nền: ${musicVol}%`}>
                  <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
                </Form.Item>
                <Form.Item label="Nhịp đọc giọng nói">
                  <Select
                    value={speed}
                    onChange={setSpeed}
                    options={[
                      { value: 0.92, label: 'Chậm rõ ràng (0.92×)' },
                      { value: 1.0, label: 'Tự nhiên như người nói chuyện (1.0×)' },
                      { value: 1.08, label: 'Năng động / Nhanh gọn (1.08×)' },
                      { value: 1.15, label: 'Rất nhanh / Kịch tính cao (1.15×)' },
                    ]}
                  />
                </Form.Item>
                <Row gutter={12} align="middle" style={{ marginBottom: showBrand ? 0 : 12 }}>
                  <Col span={24}>
                    <Form.Item
                      style={{ marginBottom: showBrand ? 10 : 0 }}
                      extra="Tắt nếu muốn xuất video nền sạch (ẩn logo, nhãn góc trên, hotline và ô kết thương hiệu)."
                    >
                      <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                        <Typography.Text strong>Hiện thông tin kênh / thương hiệu</Typography.Text>
                        <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
                      </Space>
                    </Form.Item>
                  </Col>
                </Row>
                {showBrand && (
                  <Row gutter={12}>
                    <Col span={12}>
                      <Form.Item label="Nhãn thương hiệu góc trên">
                        <Input value={brand} onChange={(e) => setBrand(e.target.value)} placeholder="AI VIDEO STUDIO" />
                      </Form.Item>
                    </Col>
                    <Col span={12}>
                      <Form.Item label="Hotline / Zalo cuối video">
                        <Input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="Để trống nếu không cần" />
                      </Form.Item>
                    </Col>
                  </Row>
                )}
                <Row gutter={12}>
                  <Col span={12}>
                    <Form.Item label="Chất liệu giấy (VideoPaint)">
                      <Select
                        value={paperStyle}
                        onChange={setPaperStyle}
                        options={[
                          { value: 'paper', label: 'Giấy Kem Mỹ Thuật' },
                          { value: 'whiteboard', label: 'Bảng Trắng Marker' },
                          { value: 'kraft', label: 'Giấy Kraft Cổ Điển' },
                          { value: 'notebook', label: 'Sổ Tay Kẻ Ô' },
                          { value: 'chalkboard', label: 'Bảng Đen Phấn Trắng' },
                        ]}
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item label="Hiệu ứng vẽ tay">
                      <Select
                        value={painterMode}
                        onChange={setPainterMode}
                        options={[
                          { value: 'vp3stage', label: '★ VideoPaint 3 tầng (Chì → Màu nước)' },
                          { value: 'classic', label: 'Cổ điển (Nét mực)' },
                        ]}
                      />
                    </Form.Item>
                  </Col>
                </Row>
                <Row gutter={12} align="middle">
                  <Col span={12}>
                    <Form.Item label="Chế độ màu">
                      <Select
                        value={colorMode}
                        onChange={setColorMode}
                        options={[
                          { value: 'het', label: 'Tô màu watercolor toàn bộ' },
                          { value: 'it', label: 'Nét đen + điểm nhấn màu' },
                        ]}
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item label="Tự thêm kêu gọi hành động">
                      <Switch
                        checked={showBrand && cta}
                        disabled={!showBrand}
                        onChange={setCta}
                        checkedChildren="Bật"
                        unCheckedChildren="Tắt"
                      />
                    </Form.Item>
                  </Col>
                </Row>
                <VideoPaintEffectsPanel value={studioStyle} onChange={setStudioStyle} />
                <Button
                  type="primary"
                  size="large"
                  icon={<RocketOutlined />}
                  block
                  loading={submitting}
                  onClick={handleRender}
                >
                  Tạo video MP4 ({parsed.cells.length} ô · ~{parsed.estSec}s)
                </Button>
              </Form>
            </Card>

            <Card
              title={
                <Space>
                  <span>Xem trước từng Ô</span>
                  <Tag color="blue">{parsed.cells.length} ô</Tag>
                  <Tag color="green">~{parsed.estSec} giây</Tag>
                </Space>
              }
              styles={{ body: { maxHeight: 420, overflowY: 'auto' } }}
            >
              <Space direction="vertical" size={10} style={{ width: '100%' }}>
                {parsed.cells.map((c) => (
                  <Card size="small" key={c.index}>
                    <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                      <Typography.Text strong>
                        {c.index}. {c.big}
                      </Typography.Text>
                      {c.cta ? <Tag color="gold">Ô kết @logo</Tag> : c.img ? <Tag color="purple">@{c.img}</Tag> : <Tag>Tự chọn hình</Tag>}
                    </Space>
                    {c.small && <Typography.Text type="danger" style={{ display: 'block', fontSize: 12 }}>{c.small}</Typography.Text>}
                    <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                      {c.say}
                    </Typography.Text>
                  </Card>
                ))}
              </Space>
            </Card>
          </Space>
        </Col>
      </Row>

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="vetay"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
          if (res.recommendedVoice) setVoice(res.recommendedVoice);
        }}
      />
    </Space>
  );
};
