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
  FileImageOutlined,
  GlobalOutlined,
  MoreOutlined,
  RocketOutlined,
  ThunderboltOutlined,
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
import {
  BROADCAST_COLOR_THEMES,
  MUSIC_OPTIONS_FALLBACK,
  NEWS_TEMPLATES,
} from '../data/templates';
import { buildVoiceSelectOptions, VOICE_SPEED_OPTIONS, VOICE_STYLE_OPTIONS, VoiceStyleId } from '../lib/voiceCatalog';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { ExternalPromptModal } from '../components/ExternalPromptModal';
import { TOTAL_COMPONENTS } from '../data/componentStats';

const ComponentBrowserDrawer = lazy(() =>
  import('../components/ComponentBrowserDrawer').then((m) => ({ default: m.ComponentBrowserDrawer }))
);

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

type NewsTemplateId = 'news/broadcast-modern' | 'news/editorial-press-doc';

function parseNewsStats(script: string) {
  const scenes = (script.match(/^CẢNH\s*:/gim) || []).length;
  const keywords = (script.match(/keyword\s*:\s*[^|\n]+/gi) || []).length;
  const bodyLines = script
    .split(/\r?\n/)
    .filter((l) => l.trim() && !/^(TIÊU ĐỀ|NGUỒN|DATELINE|TICKER|CẢNH|NHẠC)\s*:/i.test(l.trim()));
  const words = bodyLines.join(' ').trim().split(/\s+/).filter(Boolean).length;
  const estSec = Math.max(8, Math.round(words / 4.2));
  return { scenes, keywords, words, estSec };
}

export const NewsBroadcastStudio: React.FC<Props> = ({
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
  const [templateId, setTemplateId] = useState<NewsTemplateId>('news/broadcast-modern');
  const [colorTheme, setColorTheme] = useState(BROADCAST_COLOR_THEMES[0].id);
  const [editorialPalette, setEditorialPalette] = useState<'crimson_press' | 'noir_ink' | 'slate_news' | 'ivory_times'>('crimson_press');
  const [autoMedia, setAutoMedia] = useState(true);
  const [script, setScript] = useState(NEWS_TEMPLATES[0].script);
  const [music, setMusic] = useState(NEWS_TEMPLATES[0].music || 'tin_tuc');
  const [musicVol, setMusicVol] = useState(35);
  const voiceDefaults = getVoiceSettings();
  const [voice, setVoice] = useState('vina:Ngọc Huyền');
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>('news_anchor');
  const [speed, setSpeed] = useState(1.02);
  const [aspect, setAspect] = useState<'doc' | 'ngang'>('doc');
  const [showBrand, setShowBrand] = useState(true);
  const [brandName, setBrandName] = useState(brandDefaults.brandName);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const [promptModal, setPromptModal] = useState(false);
  const [compDrawer, setCompDrawer] = useState(false);
  const taRef = useRef<any>(null);

  const stats = useMemo(() => parseNewsStats(script), [script]);

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: false, vieneuPrefix: 'vieneu:', customElevenLabsId: voiceDefaults.elevenlabsVoiceId }),
    [voices, clones, voiceDefaults.elevenlabsVoiceId]
  );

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

  const handleRender = async () => {
    if (stats.scenes === 0) {
      message.warning('Kịch bản cần ít nhất 1 dòng CẢNH: để dựng bản tin.');
      return;
    }
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/bt/tao', {
        method: 'POST',
        body: JSON.stringify({
          template_id: templateId,
          script,
          nhac: music,
          nhac_vol: musicVol,
          voice,
          voice_style: voiceStyle,
          elevenlabs_voice_id: getVoiceSettings().elevenlabsVoiceId || undefined,
          voice_engine: voice.startsWith('elevenlabs:') ? 'elevenlabs' : voice.startsWith('edge:') ? 'edge' : voice.startsWith('vina:') ? 'vina' : 'vieneu',
          toc_do: speed,
          khung: aspect,
          show_brand: showBrand,
          brand: showBrand ? brandName : '',
          auto_media: autoMedia,
          color_theme: colorTheme,
          editorial_palette: editorialPalette,
          watermark: watermark.enabled ? watermark : { enabled: false },
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng Bản Tin #${res.id}`);
    } catch (e: any) {
      setSubmitErr(e.message);
      message.error('Không gửi được lệnh dựng — xem lỗi bên trên.');
    } finally {
      setSubmitting(false);
    }
  };

  const filteredTemplates = NEWS_TEMPLATES.filter((t) => t.template_id === templateId);

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      {submitErr && <Alert type="error" showIcon closable onClose={() => setSubmitErr(null)} message={submitErr} />}
      {activeJob && (
        <JobProgressCard
          engine="ban_tin"
          jobId={activeJob}
          onDone={onVideoCreated}
          onReset={onJobReset}
          onRetry={handleRender}
        />
      )}

      {/* Visual Template Picker */}
      <Row gutter={[16, 16]}>
        <Col xs={24} md={12}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateId === 'news/broadcast-modern' ? 'active' : ''}`}
            onClick={() => {
              setTemplateId('news/broadcast-modern');
              const first = NEWS_TEMPLATES.find((t) => t.template_id === 'news/broadcast-modern');
              if (first) setScript(first.script);
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateId('news/broadcast-modern')}
          >
            <div style={{ display: 'flex', gap: 14, alignItems: 'center' }}>
              <div
                style={{
                  width: 96,
                  height: 64,
                  borderRadius: 10,
                  flexShrink: 0,
                  background: 'linear-gradient(135deg, #0f2b5b 0%, #1e3a8a 65%, #dc2626 100%)',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  padding: 7,
                  boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.18)',
                }}
              >
                <span style={{ fontSize: 8, fontWeight: 800, color: '#fff', background: '#ef4444', borderRadius: 4, padding: '1px 5px', width: 'fit-content' }}>● TRỰC TIẾP</span>
                <div style={{ height: 14, background: '#fff', borderRadius: 3, width: '92%' }} />
                <div style={{ height: 6, background: 'rgba(255,255,255,0.35)', borderRadius: 2, width: '75%' }} />
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <Space size={6} wrap style={{ marginBottom: 4 }}>
                  <Typography.Text strong style={{ fontSize: 15 }}>Bản Tin Truyền Hình 24H</Typography.Text>
                </Space>
                <Typography.Text type="secondary" style={{ fontSize: 12, display: 'block' }}>
                  Nền studio cầu địa lý, thẻ TRỰC TIẾP nhấp nháy, thanh tiêu đề trắng sắc nét, hộp điểm nhấn viền vàng & ticker tin chạy dưới.
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
        <Col xs={24} md={12}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateId === 'news/editorial-press-doc' ? 'active' : ''}`}
            onClick={() => {
              setTemplateId('news/editorial-press-doc');
              const first = NEWS_TEMPLATES.find((t) => t.template_id === 'news/editorial-press-doc');
              if (first) setScript(first.script);
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateId('news/editorial-press-doc')}
          >
            <div style={{ display: 'flex', gap: 14, alignItems: 'center' }}>
              <div
                style={{
                  width: 96,
                  height: 64,
                  borderRadius: 10,
                  flexShrink: 0,
                  background: 'linear-gradient(135deg, #b61c22 0%, #7f1d1d 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: 7,
                  boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.18)',
                }}
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: 4, width: '52%' }}>
                  <div style={{ height: 7, background: '#fff', borderRadius: 2 }} />
                  <div style={{ height: 7, background: '#f5efe2', borderRadius: 2, width: '80%' }} />
                  <div style={{ height: 5, background: '#111827', borderRadius: 2, width: '65%' }} />
                </div>
                <div style={{ width: '40%', height: '84%', background: '#d4d4d8', borderRadius: 4, border: '2px solid #fff' }} />
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <Space size={6} wrap style={{ marginBottom: 4 }}>
                  <Typography.Text strong style={{ fontSize: 15 }}>Bản Tin Tài Liệu Báo Chí</Typography.Text>
                </Space>
                <Typography.Text type="secondary" style={{ fontSize: 12, display: 'block' }}>
                  Tương phản mạnh kiểu tạp chí báo chí, AI tự tìm ảnh tư liệu thật đúng nội dung mỗi cảnh + 8 bố cục xoay vòng chống trùng.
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
                {templateId === 'news/broadcast-modern' ? <GlobalOutlined /> : <FileImageOutlined />}
                <span>Soạn kịch bản {templateId === 'news/broadcast-modern' ? 'Bản Tin Truyền Hình' : 'Tài Liệu Báo Chí'}</span>
              </Space>
            }
            extra={<Tag color={templateId === 'news/broadcast-modern' ? 'red' : 'volcano'}>{stats.scenes} cảnh · ~{stats.estSec}s</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder={`Chọn mẫu (${NEWS_TEMPLATES.length} kịch bản)`}
                style={{ minWidth: 200, maxWidth: '100%', flex: '1 1 240px' }}
                showSearch
                optionFilterProp="label"
                onChange={(id) => {
                  const t = NEWS_TEMPLATES.find((x) => x.id === id);
                  if (t) {
                    setScript(t.script);
                    if (t.music) setMusic(t.music);
                    if (t.template_id) setTemplateId(t.template_id as NewsTemplateId);
                    message.success(`Đã nạp mẫu: ${t.name}`);
                  }
                }}
                options={[
                  {
                    label: templateId === 'news/broadcast-modern' ? 'Mẫu TRỰC TIẾP hiện tại' : 'Mẫu Tài liệu hiện tại',
                    options: filteredTemplates.map((t) => ({ value: t.id, label: t.name })),
                  },
                  {
                    label: 'Tất cả mẫu bản tin',
                    options: NEWS_TEMPLATES.map((t) => ({ value: t.id, label: `[${t.category}] ${t.name}` })),
                  },
                ]}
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
                        key: 'graphics',
                        icon: <AppstoreOutlined />,
                        label: `Kho ${TOTAL_COMPONENTS.toLocaleString('vi-VN')} Đồ họa`,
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
              autoSize={{ minRows: 17, maxRows: 26 }}
              placeholder="TIÊU ĐỀ: ...\nNGUỒN: ...\nTICKER: ...\n\nCẢNH: BÁO CÁO NÓNG | Tít phụ | keyword: vietnam city\nLời dẫn biên tập viên..."
            />

            <div className="editor-metrics-bar">
              <span><strong>{stats.scenes}</strong> cảnh</span>
              <span><strong>{stats.keywords}</strong> từ khóa ảnh thật</span>
              <span><strong>{stats.words}</strong> từ</span>
              <span>Ước lượng <strong>~{stats.estSec}s</strong></span>
            </div>
          </Card>
        </Col>

        <Col xs={24} lg={9} xl={8}>
          <Card title="Thiết lập video" className="studio-settings-card studio-settings-sticky">
            {stats.scenes === 0 ? (
              <Alert
                type="warning"
                showIcon
                style={{ marginBottom: 12 }}
                message={<span style={{ fontSize: 12.5 }}>Chưa có cảnh nào (thêm ít nhất 1 dòng CẢNH: ...)</span>}
              />
            ) : (
              <div style={{ marginBottom: 10 }}>
                <Tag icon={<CheckCircleOutlined />} color="success" style={{ margin: 0 }}>
                  {stats.scenes} cảnh · ~{stats.estSec}s
                </Tag>
              </div>
            )}
            <Button
              type="primary"
              size="large"
              block
              className="render-cta-btn"
              icon={<RocketOutlined />}
              loading={submitting}
              onClick={handleRender}
              style={{ marginBottom: 14 }}
            >
              Tạo video
            </Button>
            <Form layout="vertical">
              {templateId === 'news/broadcast-modern' ? (
                <Form.Item label="Màu trường quay">
                  <Space wrap size={[8, 8]}>
                    {BROADCAST_COLOR_THEMES.map((th) => (
                      <Tag
                        key={th.id}
                        style={{
                          cursor: 'pointer',
                          padding: '4px 10px',
                          borderRadius: 999,
                          border: colorTheme === th.id ? `2px solid ${th.accent}` : '1px solid rgba(148,163,184,0.35)',
                          background: colorTheme === th.id ? `${th.accent}22` : undefined,
                          margin: 0,
                        }}
                        onClick={() => setColorTheme(th.id)}
                      >
                        <span
                          style={{
                            width: 10,
                            height: 10,
                            borderRadius: '50%',
                            background: th.accent,
                            display: 'inline-block',
                            marginRight: 6,
                          }}
                        />
                        {th.label}
                      </Tag>
                    ))}
                  </Space>
                </Form.Item>
              ) : (
                <Form.Item label="Màu báo chí">
                  <Select
                    value={editorialPalette}
                    onChange={setEditorialPalette}
                    options={[
                      { value: 'crimson_press', label: 'Đỏ Báo Chí' },
                      { value: 'noir_ink', label: 'Đen Trắng Hồ Sơ' },
                      { value: 'slate_news', label: 'Xám Xanh Phóng Sự' },
                      { value: 'ivory_times', label: 'Giấy Kem Cổ Điển' },
                    ]}
                  />
                </Form.Item>
              )}

              <Form.Item
                extra="Tự tìm ảnh tư liệu thật khớp với từ khóa từng cảnh."
              >
                <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Typography.Text strong>Tự tìm ảnh tư liệu thật</Typography.Text>
                  <Switch checked={autoMedia} onChange={setAutoMedia} checkedChildren="Bật" unCheckedChildren="Tắt" />
                </Space>
              </Form.Item>

              <Divider style={{ margin: '10px 0 14px' }} />

              <Row gutter={12}>
                <Col span={12}>
                  <Form.Item label="Khung hình">
                    <Select
                      value={aspect}
                      onChange={setAspect}
                      popupMatchSelectWidth={false}
                      options={[
                        { value: 'doc', label: 'Dọc 9:16' },
                        { value: 'ngang', label: 'Ngang 16:9' },
                      ]}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Nhạc nền">
                    <Select value={music} onChange={setMusic} options={musicOptions} showSearch optionFilterProp="label" popupMatchSelectWidth={false} />
                  </Form.Item>
                </Col>
              </Row>

              <Row gutter={12}>
                <Col span={14}>
                  <Form.Item label="Giọng đọc">
                    <Select
                      value={voice}
                      onChange={setVoice}
                      options={voiceOptions}
                      showSearch
                      optionFilterProp="label"
                      popupMatchSelectWidth={false}
                    />
                  </Form.Item>
                </Col>
                <Col span={10}>
                  <Form.Item label="Tốc độ đọc">
                    <Select value={speed} onChange={setSpeed} options={VOICE_SPEED_OPTIONS} popupMatchSelectWidth={false} />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item label="Phong cách đọc">
                <Select value={voiceStyle} onChange={setVoiceStyle} options={VOICE_STYLE_OPTIONS} popupMatchSelectWidth={false} />
              </Form.Item>

              <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
                <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
              </Form.Item>

              <Form.Item style={{ marginBottom: showBrand ? 10 : 14 }}>
                <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Typography.Text strong>Hiện tên kênh</Typography.Text>
                  <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
                </Space>
              </Form.Item>
              {showBrand && (
                <Form.Item label="Tên kênh">
                  <Input value={brandName} onChange={(e) => setBrandName(e.target.value)} placeholder="VD: BẢN TIN 24H" />
                </Form.Item>
              )}

              <WatermarkSelector value={watermark} onChange={handleWatermarkChange} onOpenSettings={onOpenSettings} />
            </Form>
          </Card>
        </Col>
      </Row>

      {compDrawer && (
        <Suspense fallback={null}>
          <ComponentBrowserDrawer
            open={compDrawer}
            onClose={() => setCompDrawer(false)}
            onInsert={(it) => {
              const snippet = ` | keyword: ${it.keywords.split(',')[0]?.trim() || it.name}`;
              handleInsertTag(snippet);
              setCompDrawer(false);
              message.success(`Đã gợi ý đồ họa "${it.name}" cho cảnh bản tin`);
            }}
          />
        </Suspense>
      )}

      <ExternalPromptModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        engine="ban_tin"
        musicList={musicList}
        onApplyScript={(s) => {
          setScript(s);
          message.success('Đã đưa kịch bản vào Bản Tin & Tài Liệu!');
        }}
      />

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="ban_tin"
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
