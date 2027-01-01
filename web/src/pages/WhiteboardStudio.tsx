import React, { Suspense, lazy, useMemo, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Divider,
  Dropdown,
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
  AppstoreOutlined,
  CheckCircleOutlined,
  CopyOutlined,
  EditOutlined,
  LinkOutlined,
  MoreOutlined,
  RocketOutlined,
  ThunderboltOutlined,
  WarningOutlined,
} from '@ant-design/icons';
import {
  apiFetch,
  getBrandSettings,
  getVoiceSettings,
  getWatermarkPrefs,
  MeResponse,
  MusicTrack,
  saveWatermarkPrefs,
  WatermarkSelection,
} from '../lib/api';
import { MUSIC_OPTIONS_FALLBACK, WHITEBOARD_TEMPLATES } from '../data/templates';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VideoPaintEffectsPanel } from '../components/VideoPaintEffectsPanel';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { ExternalPromptModal } from '../components/ExternalPromptModal';
import { TOTAL_COMPONENTS, TOTAL_DOMAINS } from '../data/componentStats';

const ComponentBrowserDrawer = lazy(() =>
  import('../components/ComponentBrowserDrawer').then((m) => ({ default: m.ComponentBrowserDrawer }))
);
import { DEFAULT_STUDIO_STYLE, StudioStyleState } from '../data/studioPresets';
import { validateWhiteboardScript } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { buildVoiceSelectOptions, VOICE_SPEED_OPTIONS, VOICE_STYLE_OPTIONS, VoiceStyleId } from '../lib/voiceCatalog';

interface Props {
  me: MeResponse | null;
  musicList: MusicTrack[];
  voices: string[];
  clones: string[];
  activeJob: string | null;
  onJobStarted: (id: string) => void;
  onJobReset: () => void;
  onVideoCreated: () => void;
  onOpenSettings?: () => void;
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
  onOpenSettings,
}) => {
  const brandDefaults = getBrandSettings();
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const handleWatermarkChange = (next: WatermarkSelection) => {
    setWatermark(next);
    saveWatermarkPrefs(next);
  };
  const [script, setScript] = useState(WHITEBOARD_TEMPLATES[0].script);
  const [voice, setVoice] = useState('vina:Hải Đăng');
  const voiceDefaults = getVoiceSettings();
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>(voiceDefaults.defaultVoiceStyle || 'storyteller_pro');
  const [speed, setSpeed] = useState(1.0);
  const [music, setMusic] = useState(WHITEBOARD_TEMPLATES[0].music || 'cong_nghe');
  const [musicVol, setMusicVol] = useState(50);
  const [colorMode, setColorMode] = useState<'it' | 'het'>('het');
  const [templateId, setTemplateId] = useState<
    'classic_whiteboard' | 'creative/sketch-cards-explainer' | 'creative/editorial-mindmap' | 'creative/dark-chalk-explainer'
  >('classic_whiteboard');
  const [paperStyle, setPaperStyle] = useState<'paper' | 'whiteboard' | 'kraft' | 'notebook' | 'chalkboard' | 'sketch_cream'>('paper');
  const [painterMode, setPainterMode] = useState<'vp3stage' | 'classic'>('vp3stage');
  const [studioStyle, setStudioStyle] = useState<StudioStyleState>(DEFAULT_STUDIO_STYLE);
  const [brand, setBrand] = useState(brandDefaults.brandName);
  const [phone, setPhone] = useState(brandDefaults.hotline);
  const [showBrand, setShowBrand] = useState(true);
  const [cta, setCta] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const [promptModal, setPromptModal] = useState(false);
  const [compDrawer, setCompDrawer] = useState(false);
  const [urlInput, setUrlInput] = useState('');
  const [urlLoading, setUrlLoading] = useState(false);
  const taRef = useRef<any>(null);

  const handleInsertTag = (tag: string) => {
    const el: HTMLTextAreaElement | undefined = taRef.current?.resizableTextArea?.textArea;
    if (!el) {
      setScript((prev) => `${prev.trimEnd()} ${tag} `);
      return;
    }
    const start = el.selectionStart ?? script.length;
    const end = el.selectionEnd ?? script.length;
    const next = `${script.slice(0, start)}${tag} ${script.slice(end)}`;
    setScript(next);
    requestAnimationFrame(() => {
      el.focus();
      const pos = start + tag.length + 1;
      el.setSelectionRange(pos, pos);
    });
  };

  const parsed = useMemo(() => parseWhiteboardScript(script), [script]);
  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));
  if (!musicOptions.some((m) => m.value === 'tat')) {
    musicOptions.push({ value: 'tat', label: 'Tắt nhạc nền' });
  }

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: false, vieneuPrefix: 'vieneu:', customElevenLabsId: voiceDefaults.elevenlabsVoiceId }),
    [voices, clones, voiceDefaults.elevenlabsVoiceId]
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
          voice_style: voiceStyle,
          elevenlabs_voice_id: getVoiceSettings().elevenlabsVoiceId || undefined,
          toc_do: speed,
          tu_nhien: true,
          show_brand: showBrand,
          phone: showBrand ? phone : '',
          brand: showBrand ? brand : '',
          cta: showBrand ? cta : false,
          nhac: music,
          nhac_vol: musicVol,
          mau: colorMode,
          template_id: templateId,
          paper_style:
            templateId === 'creative/sketch-cards-explainer'
              ? 'sketch_cream'
              : templateId === 'creative/editorial-mindmap'
              ? 'kraft'
              : templateId === 'creative/dark-chalk-explainer'
              ? 'chalkboard'
              : paperStyle,
          painter_mode: painterMode,
          look: studioStyle.look,
          transition: studioStyle.transition,
          sub_style: studioStyle.subStyle,
          studio_fx: studioStyle.studioFx,
          watermark: watermark.enabled ? watermark : { enabled: false },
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

      <Row gutter={[12, 12]}>
        <Col xs={24} sm={12} xl={6}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateId === 'classic_whiteboard' ? 'active' : ''}`}
            onClick={() => {
              setTemplateId('classic_whiteboard');
              if (paperStyle === 'sketch_cream') setPaperStyle('paper');
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateId('classic_whiteboard')}
          >
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <div style={{ width: 64, height: 48, borderRadius: 8, background: '#fdfbf4', border: '2px solid #1e293b', display: 'grid', placeItems: 'center', flexShrink: 0, color: '#0f172a', fontWeight: 800, fontSize: 10 }}>
                VẼ TAY
              </div>
              <div style={{ minWidth: 0 }}>
                <Typography.Text strong style={{ display: 'block', fontSize: 13 }}>HD Vẽ Tay Cổ Điển</Typography.Text>
                <Typography.Text type="secondary" style={{ fontSize: 11, display: 'block' }}>
                  5 nền giấy + màu nước 3 tầng.
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateId === 'creative/sketch-cards-explainer' ? 'active' : ''}`}
            onClick={() => {
              setTemplateId('creative/sketch-cards-explainer');
              setPaperStyle('sketch_cream');
              const sk = WHITEBOARD_TEMPLATES.find((x) => x.template_id === 'creative/sketch-cards-explainer');
              if (sk && !WHITEBOARD_TEMPLATES.some((x) => x.script === script && x.template_id)) {
                setScript(sk.script);
                if (sk.music) setMusic(sk.music);
              }
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateId('creative/sketch-cards-explainer')}
          >
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <div style={{ width: 64, height: 48, borderRadius: 8, background: '#F4F0E2', border: '2px solid #C94A38', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: 4, flexShrink: 0 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontSize: 6, background: '#C94A38', color: '#fff', borderRadius: 99, padding: '1px 3px', fontWeight: 700 }}>B1</span>
                  <span style={{ width: 5, height: 5, borderRadius: '50%', background: '#E87A2E' }} />
                </div>
                <div style={{ height: 12, borderRadius: 3, background: '#FAF3C8', border: '1px solid #1E1B18' }} />
              </div>
              <div style={{ minWidth: 0 }}>
                <Typography.Text strong style={{ display: 'block', fontSize: 13 }}>Sketch Cards Explainer</Typography.Text>
                <Typography.Text type="secondary" style={{ fontSize: 11, display: 'block' }}>
                  Giấy kem ấm & nhãn vàng kem.
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateId === 'creative/editorial-mindmap' ? 'active' : ''}`}
            onClick={() => {
              setTemplateId('creative/editorial-mindmap');
              setPaperStyle('kraft');
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateId('creative/editorial-mindmap')}
          >
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <div style={{ width: 64, height: 48, borderRadius: 8, background: '#E8DCC4', border: '2px solid #9A3412', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 3, flexShrink: 0 }}>
                <span style={{ width: 8, height: 8, borderRadius: '50%', background: '#C2410C', border: '1px solid #382214' }} />
                <div style={{ width: 42, height: 16, borderRadius: 4, background: '#FCF6E8', border: '1.5px solid #784A2A' }} />
              </div>
              <div style={{ minWidth: 0 }}>
                <Typography.Text strong style={{ display: 'block', fontSize: 13 }}>Editorial Mindmap</Typography.Text>
                <Typography.Text type="secondary" style={{ fontSize: 11, display: 'block' }}>
                  Giấy Kraft ấm & thẻ ghim nét đôi.
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
        <Col xs={24} sm={12} xl={6}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateId === 'creative/dark-chalk-explainer' ? 'active' : ''}`}
            onClick={() => {
              setTemplateId('creative/dark-chalk-explainer');
              setPaperStyle('chalkboard');
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateId('creative/dark-chalk-explainer')}
          >
            <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
              <div style={{ width: 64, height: 48, borderRadius: 8, background: '#161E22', border: '2px solid #FACC15', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: 4, padding: 4, flexShrink: 0 }}>
                <div style={{ width: 40, height: 6, borderRadius: 2, background: '#FACC15' }} />
                <div style={{ width: 46, height: 16, borderRadius: 4, background: '#202E34', border: '1px dashed rgba(250,204,21,0.8)' }} />
              </div>
              <div style={{ minWidth: 0 }}>
                <Typography.Text strong style={{ display: 'block', fontSize: 13 }}>Bảng Đen Phấn Vàng</Typography.Text>
                <Typography.Text type="secondary" style={{ fontSize: 11, display: 'block' }}>
                  Nền tối tương phản cao & phấn vàng.
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={15} xl={16}>
          <Card
            title={
              <Space>
                <EditOutlined />
                <span>Soạn kịch bản Video Vẽ Tay</span>
              </Space>
            }
            extra={<Tag color="blue">{WHITEBOARD_TEMPLATES.length} chủ đề không trùng</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder={`Chọn 1 trong ${WHITEBOARD_TEMPLATES.length} mẫu`}
                style={{ minWidth: 200, maxWidth: '100%', flex: '1 1 240px' }}
                showSearch
                optionFilterProp="label"
                onChange={(id) => {
                  const t = WHITEBOARD_TEMPLATES.find((x) => x.id === id);
                  if (t) {
                    setScript(t.script);
                    if (t.music) setMusic(t.music);
                    if (t.template_id === 'creative/sketch-cards-explainer') {
                      setTemplateId('creative/sketch-cards-explainer');
                      setPaperStyle('sketch_cream');
                    } else {
                      setTemplateId('classic_whiteboard');
                    }
                    message.success(`Đã nạp mẫu: ${t.name}`);
                  }
                }}
                options={WHITEBOARD_TEMPLATES.map((t) => ({ value: t.id, label: `[${t.category}] ${t.name}` }))}
              />
              <div className="studio-toolbar-actions">
                <Button type="primary" icon={<CopyOutlined />} onClick={() => setPromptModal(true)}>
                  Chép Prompt AI ngoài
                </Button>
                <Dropdown
                  trigger={['click']}
                  placement="bottomRight"
                  menu={{
                    items: [
                      {
                        key: 'ai_director',
                        icon: <ThunderboltOutlined />,
                        label: 'Đạo diễn AI',
                        onClick: () => setAiModal(true),
                      },
                      {
                        key: 'components',
                        icon: <AppstoreOutlined />,
                        label: `Kho ${TOTAL_COMPONENTS.toLocaleString('vi-VN')} Thành phần (${TOTAL_DOMAINS} lĩnh vực)`,
                        onClick: () => setCompDrawer(true),
                      },
                    ],
                  }}
                >
                  <Button icon={<MoreOutlined />} aria-label="Thêm công cụ" />
                </Dropdown>
              </div>
            </div>
            <VoiceTagToolbar onInsert={handleInsertTag} />
            <Input.TextArea
              ref={taRef}
              spellCheck={false}
              className="script-editor"
              value={script}
              onChange={(e) => setScript(e.target.value)}
              autoSize={{ minRows: 18, maxRows: 28 }}
              placeholder="Nhập kịch bản theo mẫu..."
            />
            <div className="editor-metrics-bar">
              <span><strong>{parsed.cells.length}</strong> ô vẽ</span>
              <span><strong>{script.trim().split(/\s+/).filter(Boolean).length}</strong> từ</span>
              <span>Ước lượng <strong>~{parsed.estSec}s</strong></span>
            </div>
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
                placeholder="Dán link video để trích xuất lời thoại nhanh"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
              />
              <Button loading={urlLoading} onClick={handleExtractUrl}>
                Lấy lời
              </Button>
            </Space.Compact>
          </Card>
        </Col>

        <Col xs={24} lg={9} xl={8}>
          <Space direction="vertical" size={16} className="studio-settings-sticky" style={{ width: '100%' }}>
            <Card title="Cấu hình kết xuất (Render)" className="studio-settings-card">
              <Button
                type="primary"
                size="large"
                className="render-cta-btn"
                icon={<RocketOutlined />}
                block
                loading={submitting}
                onClick={handleRender}
                style={{ marginBottom: 14 }}
              >
                Tạo video
              </Button>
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
                <Form.Item label="Phong cách diễn xuất">
                  <Select value={voiceStyle} onChange={setVoiceStyle} options={VOICE_STYLE_OPTIONS} />
                </Form.Item>
                <Form.Item label="Tốc độ giọng đọc">
                  <Select value={speed} onChange={setSpeed} options={VOICE_SPEED_OPTIONS} />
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
                          { value: 'sketch_cream', label: '★ Giấy Kem Ấm (Sketch Cards)' },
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
                <WatermarkSelector value={watermark} onChange={handleWatermarkChange} onOpenSettings={onOpenSettings} />
                <VideoPaintEffectsPanel value={studioStyle} onChange={setStudioStyle} />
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

      {compDrawer && (
        <Suspense fallback={null}>
          <ComponentBrowserDrawer
            open={compDrawer}
            onClose={() => setCompDrawer(false)}
            onInsert={(it) => {
              const token = ` @${it.id}`;
              const el: HTMLTextAreaElement | undefined = taRef.current?.resizableTextArea?.textArea;
              if (!el) {
                setScript((prev) => `${prev.trimEnd()}${token}`);
              } else {
                const start = el.selectionStart ?? script.length;
                const end = el.selectionEnd ?? script.length;
                setScript(`${script.slice(0, start)}${token}${script.slice(end)}`);
              }
              setCompDrawer(false);
              message.success(`Đã chèn thành phần @${it.id} (${it.name})`);
            }}
          />
        </Suspense>
      )}

      <ExternalPromptModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        engine="vetay"
        musicList={musicList}
        onApplyScript={(s) => {
          setScript(s);
          message.success('Đã đưa kịch bản vào HD Vẽ Tay!');
        }}
      />

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="vetay"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
        }}
      />
    </Space>
  );
};
