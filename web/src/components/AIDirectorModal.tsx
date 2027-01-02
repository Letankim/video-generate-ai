import React, { useState } from 'react';
import {
  Alert,
  Button,
  Col,
  Collapse,
  Form,
  Input,
  InputNumber,
  Modal,
  Row,
  Select,
  Space,
  Tag,
  Typography,
  message,
} from 'antd';
import { CopyOutlined, ThunderboltOutlined } from '@ant-design/icons';
import { apiFetch, getAISettings, getUsedHistory, MeResponse, MusicTrack, recordUsedHistory } from '../lib/api';
import { Anime3DShot, MUSIC_OPTIONS_FALLBACK, VIRAL_IDEA_CHIPS } from '../data/templates';
import { buildExternalAIPrompt } from '../lib/promptBuilder';

export interface AIDirectorResult {
  title?: string;
  hookReason?: string;
  recommendedMusic?: string;
  recommendedVoice?: string;
  scenesUsed?: string[];
  script?: string;
  shots?: Anime3DShot[];
}

interface Props {
  open: boolean;
  onClose: () => void;
  engine: 'vetay' | 'ke_chuyen' | 'kich_tinh' | 'anime' | 'ban_tin' | 'triet_ly' | 'shotcraft' | 'cat_giay';
  me: MeResponse | null;
  musicList?: MusicTrack[];
  onApply: (result: AIDirectorResult) => void;
  onOpenSettings?: () => void;
}

const QUICK_DURATIONS: { label: string; value: number; unit: 'giay' | 'phut' }[] = [
  { label: '30s', value: 30, unit: 'giay' },
  { label: '60s', value: 60, unit: 'giay' },
  { label: '2p', value: 2, unit: 'phut' },
  { label: '3p', value: 3, unit: 'phut' },
  { label: '5p', value: 5, unit: 'phut' },
  { label: '10p', value: 10, unit: 'phut' },
];

export const AIDirectorModal: React.FC<Props> = ({ open, onClose, engine, me, musicList, onApply }) => {
  const [topic, setTopic] = useState('');
  const [niche, setNiche] = useState('Công nghệ & AI');
  const [tone, setTone] = useState('Kể chuyện tự nhiên, cuốn hút như người thật');
  const [durationValue, setDurationValue] = useState(60);
  const [durationUnit, setDurationUnit] = useState<'giay' | 'phut'>('giay');
  const [extraNotes, setExtraNotes] = useState('');
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  const durationSec = Math.max(
    10,
    Math.min(3600, Math.round(durationUnit === 'phut' ? (durationValue || 1) * 60 : durationValue || 60))
  );

  const aiCfg = getAISettings();
  const hasServerAI = !!me?.capabilities?.ai;
  const hasKey = hasServerAI || !!aiCfg.apiKey.trim();
  const history = getUsedHistory();

  const handleRun = async () => {
    setLoading(true);
    setErr(null);
    try {
      const headers: Record<string, string> = {};
      if (aiCfg.apiKey.trim()) headers['x-ai-key'] = aiCfg.apiKey.trim();
      const res = await apiFetch<AIDirectorResult & { provider?: string }>('/api/ai/director', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          engine,
          topic,
          niche,
          tone,
          durationSec,
          extraNotes,
          provider: aiCfg.provider || 'auto',
          model: aiCfg.model || undefined,
          baseUrl: aiCfg.baseUrl || undefined,
          avoidTitles: history.titles,
          avoidScenes: history.scenes,
        }),
      });
      recordUsedHistory(res.title, res.scenesUsed);
      onApply(res);
      message.success(`Đạo diễn AI (${res.provider || 'auto'}) đã lên kịch bản & bối cảnh mới!`);
      if (res.hookReason) message.info(`Hook: ${res.hookReason}`);
      onClose();
    } catch (e: any) {
      setErr(e.message);
    } finally {
      setLoading(false);
    }
  };

  const builtPrompt = buildExternalAIPrompt({
    engine,
    topic,
    niche,
    tone,
    durationSec,
    extraNotes,
    avoidTitles: history.titles,
    avoidScenes: history.scenes,
    musicList,
  });

  const handleCopyPrompt = () => {
    navigator.clipboard.writeText(builtPrompt);
    message.success(`Đã chép Prompt đầy đủ toàn bộ thư viện (bối cảnh, nhân vật, ${MUSIC_OPTIONS_FALLBACK.length - 1} nhạc nền)! Dán thẳng vào ChatGPT / Gemini / Claude.`);
  };

  return (
    <Modal
      open={open}
      onCancel={onClose}
      width={880}
      centered
      style={{ maxWidth: '94vw' }}
      styles={{ body: { maxHeight: '74vh', overflowY: 'auto', paddingTop: 8 } }}
      title={
        <Space size={8} wrap>
          <ThunderboltOutlined style={{ color: '#f59e0b' }} />
          <span>Đạo diễn AI</span>
          <Tag color={hasKey ? 'success' : 'warning'} style={{ margin: 0 }}>
            {hasKey ? 'AI Sẵn sàng' : 'Chưa gắn khóa'}
          </Tag>
        </Space>
      }
      footer={[
        <Button key="copy" icon={<CopyOutlined />} onClick={handleCopyPrompt}>
          Chép Prompt miễn phí
        </Button>,
        <Button key="run" type="primary" icon={<ThunderboltOutlined />} loading={loading} onClick={handleRun}>
          AI tự lên toàn bộ kịch bản
        </Button>,
      ]}
    >
      <Space direction="vertical" size={12} style={{ width: '100%' }}>
        {!hasKey && (
          <Alert
            type="info"
            showIcon
            message="Chưa gắn khóa kết nối AI"
            description='Vào mục Cài đặt → Cấu hình Đạo diễn AI để gắn khóa kết nối AI của bạn (lưu riêng tư trên trình duyệt), hoặc bấm "Chép Prompt miễn phí" để sử dụng ngay.'
          />
        )}
        {err && <Alert type="error" showIcon message={err} />}

        <div>
          <Typography.Text strong style={{ display: 'block', marginBottom: 6, fontSize: 12 }}>
            Kho ý tưởng gợi ý (bấm để chọn nhanh)
          </Typography.Text>
          <Space wrap size={[6, 6]}>
            {VIRAL_IDEA_CHIPS.map((chip) => (
              <Tag
                key={chip.label}
                color={topic === chip.topic ? 'blue' : undefined}
                style={{ cursor: 'pointer', margin: 0 }}
                onClick={() => {
                  setTopic(chip.topic);
                  setNiche(chip.niche);
                }}
              >
                {chip.label}
              </Tag>
            ))}
          </Space>
        </div>

        <Form layout="vertical">
          <Form.Item label="Chủ đề video (để trống = AI tự nghĩ ý tưởng mới hoàn toàn)">
            <Input
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="VD: Vì sao người làm việc 12 tiếng vẫn nghèo? Hoặc để trống..."
            />
          </Form.Item>
          <Row gutter={12}>
            <Col span={12}>
              <Form.Item label="Lĩnh vực nội dung">
                <Select
                  value={niche}
                  onChange={setNiche}
                  options={[
                    'Công nghệ & AI',
                    'Tài chính & Đầu tư',
                    'Marketing & Bán hàng',
                    'Kinh doanh thực chiến',
                    'Sức khỏe & Kỷ luật',
                    'Tâm lý học hành vi',
                    'Pháp lý & Đời sống',
                    'Du lịch & Khám phá',
                    'Ẩm thực & Review',
                    'Giáo dục & Ngoại ngữ',
                    'Cổ tích & Truyền thuyết',
                  ].map((x) => ({ value: x, label: x }))}
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item label="Thời lượng">
                <Space.Compact style={{ width: '100%' }}>
                  <InputNumber
                    min={1}
                    max={durationUnit === 'phut' ? 60 : 3600}
                    value={durationValue}
                    onChange={(v) => setDurationValue(Number(v) || 1)}
                    style={{ width: '58%' }}
                  />
                  <Select
                    value={durationUnit}
                    onChange={(u: 'giay' | 'phut') => {
                      if (u === durationUnit) return;
                      if (u === 'phut') {
                        setDurationValue(Math.max(1, Math.round((durationValue || 60) / 60)));
                      } else {
                        setDurationValue(Math.max(10, Math.round((durationValue || 1) * 60)));
                      }
                      setDurationUnit(u);
                    }}
                    style={{ width: '42%' }}
                    options={[
                      { value: 'giay', label: 'giây' },
                      { value: 'phut', label: 'phút' },
                    ]}
                  />
                </Space.Compact>
                <Space wrap size={4} style={{ marginTop: 6 }}>
                  {QUICK_DURATIONS.map((q) => {
                    const targetSec = q.unit === 'phut' ? q.value * 60 : q.value;
                    const active = durationSec === targetSec;
                    return (
                      <Tag
                        key={q.label}
                        color={active ? 'blue' : undefined}
                        style={{ cursor: 'pointer', margin: 0, fontSize: 11 }}
                        onClick={() => {
                          setDurationValue(q.value);
                          setDurationUnit(q.unit);
                        }}
                      >
                        {q.label}
                      </Tag>
                    );
                  })}
                </Space>
              </Form.Item>
            </Col>
          </Row>
          <Row gutter={16}>
            <Col xs={24} md={12}>
              <Form.Item label="Phong cách kể chuyện">
                <Select
                  value={tone}
                  onChange={setTone}
                  options={[
                    'Kể chuyện tự nhiên, cuốn hút như người thật',
                    'Lật ngược tư duy gây tò mò 3 giây đầu',
                    'Phân tích số liệu thực tế, dễ hiểu',
                    'Hài hước dí dỏm, bắt trend',
                    'Cảnh báo thẳng thắn, nhiều cao trào',
                    'Review chân thực & kêu gọi hành động',
                  ].map((x) => ({ value: x, label: x }))}
                />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item label="Yêu cầu thêm (tùy chọn)">
                <Input.TextArea
                  rows={2}
                  value={extraNotes}
                  onChange={(e) => setExtraNotes(e.target.value)}
                  placeholder="VD: Dùng giọng nữ ấm áp, nhấn mạnh con số, kết bài gợi mở bình luận..."
                />
              </Form.Item>
            </Col>
          </Row>
        </Form>

        {history.titles.length > 0 && (
          <Typography.Text type="secondary" style={{ fontSize: 12 }}>
            Bộ nhớ chống lặp đang loại trừ {history.titles.length} chủ đề & {history.scenes.length} bối cảnh vừa dùng.
          </Typography.Text>
        )}

        <Collapse
          size="small"
          items={[
            {
              key: 'preview',
              label: `Xem trước Prompt đầy đủ thư viện (bối cảnh, nhân vật, ${MUSIC_OPTIONS_FALLBACK.length - 1} nhạc nền)`,
              children: (
                <Input.TextArea
                  readOnly
                  value={builtPrompt}
                  autoSize={{ minRows: 8, maxRows: 14 }}
                  style={{ fontFamily: 'Consolas, monospace', fontSize: 12 }}
                />
              ),
            },
          ]}
        />
      </Space>
    </Modal>
  );
};
