import React, { useMemo, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Divider,
  Form,
  Input,
  Modal,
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
import { validateWhiteboardScript } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';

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
  const [voice, setVoice] = useState('edge:vi-VN-HoaiMyNeural');
  const [speed, setSpeed] = useState(1.0);
  const [music, setMusic] = useState(WHITEBOARD_TEMPLATES[0].music || 'cong_nghe');
  const [musicVol, setMusicVol] = useState(50);
  const [colorMode, setColorMode] = useState<'it' | 'het'>('het');
  const [paperStyle, setPaperStyle] = useState<'paper' | 'whiteboard' | 'kraft' | 'notebook' | 'chalkboard'>('paper');
  const [painterMode, setPainterMode] = useState<'vp3stage' | 'classic'>('vp3stage');
  const [brand, setBrand] = useState(brandDefaults.brandName);
  const [phone, setPhone] = useState(brandDefaults.hotline);
  const [cta, setCta] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const [aiTopic, setAiTopic] = useState('');
  const [aiLoading, setAiLoading] = useState(false);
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

  const voiceOptions = [
    { value: 'edge:vi-VN-HoaiMyNeural', label: '★ Neural Tự nhiên — Hoài My (Nữ)' },
    { value: 'edge:vi-VN-NamMinhNeural', label: '★ Neural Tự nhiên — Nam Minh (Nam)' },
    { value: 'auto:nam', label: 'VieNeu-TTS — Tự động (Nam Bắc)' },
    { value: 'auto:nu', label: 'VieNeu-TTS — Tự động (Nữ Bắc)' },
    ...voices.map((v) => ({ value: v, label: `VieNeu — ${v}` })),
    ...clones.map((c) => ({ value: `clone:${c}`, label: `🎙 Giọng nhân bản: ${c}` })),
  ];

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
          phone,
          brand,
          cta,
          nhac: music,
          nhac_vol: musicVol,
          mau: colorMode,
          paper_style: paperStyle,
          painter_mode: painterMode,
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

  const handleClaudeWrite = async () => {
    if (!aiTopic.trim()) return;
    setAiLoading(true);
    try {
      const system =
        'Bạn là biên kịch video vẽ tay ngắn dọc 9:16 tiếng Việt. Trả về kịch bản gồm TIÊU ĐỀ:, NGUỒN:, rồi các Ô cách nhau 1 dòng trống. Dòng đầu mỗi Ô dạng: "Chữ to | chữ nhỏ", các dòng sau là lời đọc tự nhiên. Ô cuối thêm @logo.';
      const res = await apiFetch<{ script: string }>('/api/viet', {
        method: 'POST',
        body: JSON.stringify({ system, user: `Viết kịch bản ~45-60 giây về chủ đề: ${aiTopic}` }),
      });
      setScript(res.script);
      setAiModal(false);
      message.success('Claude đã viết xong kịch bản!');
    } catch (e: any) {
      message.error(e.message);
    } finally {
      setAiLoading(false);
    }
  };

  const handleCopyPrompt = () => {
    const p = `Viết kịch bản video vẽ tay dọc 9:16 (~60 giây) bằng tiếng Việt về chủ đề: "${aiTopic || '[Nhập chủ đề của bạn]'}".\nĐịnh dạng:\nTIÊU ĐỀ: ...\nNGUỒN: ...\n\nChữ to tối đa 18 ký tự | chữ nhỏ\nLời đọc tự nhiên, dễ hiểu.\n\n(Mỗi ô cách nhau 1 dòng trống, ô cuối thêm @logo)`;
    navigator.clipboard.writeText(p);
    message.success('Đã chép câu lệnh mẫu cho ChatGPT / Gemini!');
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
        setAiTopic(res.text.slice(0, 1000));
        setAiModal(true);
        message.success('Đã lấy lời video thành công!');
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
        />
      )}

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={14}>
          <Card
            title={
              <Space>
                <EditOutlined />
                <span>Soạn kịch bản Video Vẽ Tay (14 chủ đề không trùng)</span>
              </Space>
            }
            extra={
              <Space wrap>
                <Select
                  placeholder="Chọn 1 trong 14 mẫu"
                  style={{ width: 230 }}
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
                <Button icon={<ThunderboltOutlined />} onClick={() => setAiModal(true)}>
                  AI viết kịch bản
                </Button>
              </Space>
            }
          >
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
                    <Form.Item label="Giọng đọc VieNeu-TTS">
                      <Select value={voice} onChange={setVoice} options={voiceOptions} showSearch />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item label="Nhạc nền (Auto-Ducking)">
                      <Select value={music} onChange={setMusic} options={musicOptions} />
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
                      { value: 1.0, label: 'Tự nhiên như người nói (1.0×)' },
                      { value: 1.08, label: 'Năng động / Nhanh gọn (1.08×)' },
                    ]}
                  />
                </Form.Item>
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
                      <Switch checked={cta} onChange={setCta} checkedChildren="Bật" unCheckedChildren="Tắt" />
                    </Form.Item>
                  </Col>
                </Row>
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
