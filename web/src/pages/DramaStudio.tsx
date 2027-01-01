import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Alert, Button, Card, Col, Collapse, Drawer, Dropdown, Form, Input, Modal, Pagination, Row, Segmented, Select, Slider, Space, Switch, Tag, Typography, message } from 'antd';
import { CheckCircleOutlined, CopyOutlined, MoreOutlined, PictureOutlined, RocketOutlined, SearchOutlined, TeamOutlined, ThunderboltOutlined, WarningOutlined } from '@ant-design/icons';
import {
  apiFetch,
  getVoiceSettings,
  getWatermarkPrefs,
  MeResponse,
  MusicTrack,
  saveWatermarkPrefs,
  WatermarkSelection,
} from '../lib/api';
import {
  DRAMA_SCENES,
  DRAMA_TEMPLATES,
  DramaGenreKey,
  generateCreativeDramaScript,
  MUSIC_OPTIONS_FALLBACK,
  PAPER_CUTOUT_TEMPLATES,
} from '../data/templates';
import {
  CHARACTER_CATALOG,
  CHARACTER_GROUPS,
  HAIR_LABELS,
  OUTFIT_LABELS,
  TOTAL_BASE_CHARACTERS,
  TOTAL_CHARACTERS,
} from '../data/characterCatalog';
import { validateDramaScript } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { buildVoiceSelectOptions, VOICE_SPEED_OPTIONS, VOICE_STYLE_OPTIONS, VoiceStyleId } from '../lib/voiceCatalog';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VideoPaintEffectsPanel } from '../components/VideoPaintEffectsPanel';
import { SceneBrowserDrawer } from '../components/SceneBrowserDrawer';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { ExternalPromptModal } from '../components/ExternalPromptModal';
import { DEFAULT_STUDIO_STYLE, StudioStyleState } from '../data/studioPresets';
import { TOTAL_COMPONENTS } from '../data/componentStats';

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

export const DramaStudio: React.FC<Props> = ({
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
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const handleWatermarkChange = (next: WatermarkSelection) => {
    setWatermark(next);
    saveWatermarkPrefs(next);
  };
  const [templateStyle, setTemplateStyle] = useState<'drama_classic' | 'paper_cutout_25d'>('drama_classic');
  const [script, setScript] = useState(DRAMA_TEMPLATES[0].script);
  const [music, setMusic] = useState(DRAMA_TEMPLATES[0].music || 'cong_nghe');
  const [musicVol, setMusicVol] = useState(50);
  const voiceDefaults = getVoiceSettings();
  const [voice, setVoice] = useState('vina:auto');
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>(voiceDefaults.defaultVoiceStyle || 'storyteller_pro');
  const [speed, setSpeed] = useState(1.0);
  const [showBrand, setShowBrand] = useState(true);
  const [studioStyle, setStudioStyle] = useState<StudioStyleState>(DEFAULT_STUDIO_STYLE);
  const [aiModal, setAiModal] = useState(false);
  const [promptModal, setPromptModal] = useState(false);
  const [genOpen, setGenOpen] = useState(false);
  const [genGenre, setGenGenre] = useState<DramaGenreKey>('auto');
  const [genTopic, setGenTopic] = useState('');
  const [genTwist, setGenTwist] = useState<'auto' | 'undercover' | 'evidence' | 'betrayal' | 'comedy' | 'redemption'>('auto');
  const [aspect, setAspect] = useState<'doc' | 'ngang' | 'ca'>('doc');
  const [charDrawer, setCharDrawer] = useState(false);
  const [charQuery, setCharQuery] = useState('');
  const [charGroup, setCharGroup] = useState<string>('all');
  const [charGender, setCharGender] = useState<'all' | 'nam' | 'nu'>('all');
  const [charMode, setCharMode] = useState<'all' | 'base' | 'variant'>('all');
  const [charPage, setCharPage] = useState(1);
  const [sceneDrawer, setSceneDrawer] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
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

  const totalRoles = TOTAL_CHARACTERS;
  const hdSceneCount = useMemo(() => DRAMA_SCENES.filter((s) => s.illustrated).length, []);
  const filteredChars = useMemo(() => {
    const q = charQuery.trim().toLowerCase();
    return CHARACTER_CATALOG.filter((ch) => {
      if (charGroup !== 'all' && ch.group !== charGroup) return false;
      if (charGender !== 'all' && ch.gender !== charGender) return false;
      if (charMode === 'base' && ch.isVariant) return false;
      if (charMode === 'variant' && !ch.isVariant) return false;
      if (q) {
        const hay = `${ch.name} ${ch.id} ${OUTFIT_LABELS[ch.outfit] || ch.outfit} ${HAIR_LABELS[ch.hair] || ch.hair}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [charQuery, charGroup, charGender, charMode]);
  const pagedChars = useMemo(() => filteredChars.slice((charPage - 1) * 36, charPage * 36), [filteredChars, charPage]);
  const report = useMemo(() => validateDramaScript(script, music), [script, music]);
  const estWords = useMemo(() => script.trim().split(/\s+/).filter(Boolean).length, [script]);
  const estSec = Math.max(10, Math.round(estWords / 4.2));

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: true, vieneuPrefix: 'vieneu:', customElevenLabsId: voiceDefaults.elevenlabsVoiceId }),
    [voices, clones, voiceDefaults.elevenlabsVoiceId]
  );

  const handleCopyPrompt = () => {
    const prompt = buildExternalAIPrompt({ engine: 'kich_tinh', musicList });
    navigator.clipboard.writeText(prompt);
    message.success(`Đã chép Prompt kèm đủ ${totalRoles} nhân vật, ${DRAMA_SCENES.length} bối cảnh & ${MUSIC_OPTIONS_FALLBACK.length - 1} nhạc nền!`);
  };

  const activePresets = templateStyle === 'paper_cutout_25d' ? PAPER_CUTOUT_TEMPLATES : DRAMA_TEMPLATES;

  const handleRender = async () => {
    if (!report.ok) {
      message.warning('Hãy sửa các mục báo đỏ ở thẻ "Kiểm tra chuẩn kịch bản" trước khi kết xuất.');
      return;
    }
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/kt/tao', {
        method: 'POST',
        body: JSON.stringify({
          script,
          template_style: templateStyle,
          nhac: music,
          nhac_vol: musicVol,
          khung: aspect,
          voice_engine: voice.startsWith('elevenlabs:') ? 'elevenlabs' : voice.startsWith('edge:') ? 'edge' : voice.startsWith('vina:') ? 'vina' : 'vieneu',
          voice,
          voice_style: voiceStyle,
          elevenlabs_voice_id: getVoiceSettings().elevenlabsVoiceId || undefined,
          toc_do: speed,
          show_brand: showBrand,
          look: studioStyle.look,
          transition: studioStyle.transition,
          sub_style: studioStyle.subStyle,
          studio_fx: studioStyle.studioFx,
          watermark: watermark.enabled ? watermark : { enabled: false },
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng #${res.id}`);
    } catch (e: any) {
      setSubmitErr(e.message);
      message.error('Không gửi được lệnh dựng — xem chi tiết lỗi bên trên.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      {submitErr && <Alert type="error" showIcon closable onClose={() => setSubmitErr(null)} message={submitErr} />}
      {activeJob && (
        <JobProgressCard engine="kich_tinh" jobId={activeJob} onDone={onVideoCreated} onReset={onJobReset} onRetry={handleRender} />
      )}

      {/* Visual Template Picker */}
      <Row gutter={[16, 16]}>
        <Col xs={24} md={12}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateStyle === 'drama_classic' ? 'active' : ''}`}
            onClick={() => {
              setTemplateStyle('drama_classic');
              setShowBrand(true);
              setSpeed(1.0);
              setScript(DRAMA_TEMPLATES[0].script);
              setMusic(DRAMA_TEMPLATES[0].music || 'cong_nghe');
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateStyle('drama_classic')}
          >
            <div className="template-pick-row">
              <div
                style={{
                  width: 96,
                  height: 64,
                  borderRadius: 10,
                  flexShrink: 0,
                  background: 'linear-gradient(135deg, #1e1b4b 0%, #db2777 100%)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fef08a',
                  fontWeight: 900,
                  fontSize: 11,
                  boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.2)',
                }}
              >
                DRAMA 2D
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <Space size={6} wrap style={{ marginBottom: 4 }}>
                  <Typography.Text strong style={{ fontSize: 15 }}>Phim Kịch Tính Điện Ảnh</Typography.Text>
                  <Tag color="magenta" style={{ margin: 0, fontSize: 10 }}>{totalRoles.toLocaleString('vi-VN')} vai</Tag>
                </Space>
                <Typography.Text type="secondary" style={{ fontSize: 12, display: 'block' }}>
                  Nhân vật đầu bánh bao biểu cảm, màu phim điện ảnh, khung chia chéo thanh lịch & phụ đề hộp dưới.
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
        <Col xs={24} md={12}>
          <div
            role="button"
            tabIndex={0}
            className={`template-pick-card ${templateStyle === 'paper_cutout_25d' ? 'active' : ''}`}
            onClick={() => {
              setTemplateStyle('paper_cutout_25d');
              setShowBrand(false);
              setSpeed(1.08);
              setScript(PAPER_CUTOUT_TEMPLATES[0].script);
              setMusic(PAPER_CUTOUT_TEMPLATES[0].music || 'vui_nhon_hai');
            }}
            onKeyDown={(e) => e.key === 'Enter' && setTemplateStyle('paper_cutout_25d')}
          >
            <div className="template-pick-row">
              <div
                style={{
                  width: 96,
                  height: 64,
                  borderRadius: 10,
                  flexShrink: 0,
                  background: 'linear-gradient(135deg, #0ea5e9 0%, #facc15 58%, #f97316 100%)',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#17120e',
                  fontWeight: 900,
                  fontSize: 11,
                  border: '2px solid #fffdf6',
                  boxShadow: '0 4px 12px rgba(249,115,22,0.28)',
                }}
              >
                <span>GIẤY CẮT</span>
                <span style={{ fontSize: 13 }}>2.5D</span>
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <Space size={6} wrap style={{ marginBottom: 4 }}>
                  <Typography.Text strong style={{ fontSize: 15 }}>Hoạt Hình Giấy Cắt 2.5D</Typography.Text>
                  <Tag color="gold" style={{ margin: 0, fontSize: 10 }}>{DRAMA_SCENES.length.toLocaleString('vi-VN')}+ cảnh · {TOTAL_COMPONENTS.toLocaleString('vi-VN')}+ hình</Tag>
                </Space>
                <Typography.Text type="secondary" style={{ fontSize: 12, display: 'block' }}>
                  Sticker chibi người que viền giấy trắng, bóng đổ nắng 2.5D, diều/giấy bay, mặt dày cầu vồng & chữ vàng ẦM!
                </Typography.Text>
              </div>
            </div>
          </div>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={15} xl={16}>
          <Card
            title={templateStyle === 'paper_cutout_25d' ? 'Biên kịch Hoạt Hình Giấy Cắt 2.5D' : 'Biên kịch Phim Kịch Tính'}
            extra={<Tag color={templateStyle === 'paper_cutout_25d' ? 'gold' : 'magenta'}>{activePresets.length} mẫu · {totalRoles} vai · {DRAMA_SCENES.length.toLocaleString('vi-VN')} cảnh</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder={`Chọn 1 trong ${activePresets.length} kịch bản mẫu`}
                style={{ minWidth: 180, maxWidth: '100%', flex: '1 1 220px' }}
                showSearch
                optionFilterProp="label"
                onChange={(id) => {
                  const t = activePresets.find((x) => x.id === id);
                  if (t) {
                    setScript(t.script);
                    if (t.music) setMusic(t.music);
                    message.success(`Đã nạp kịch bản: ${t.name}`);
                  }
                }}
                options={activePresets.map((t) => ({ value: t.id, label: `[${t.category}] ${t.name}` }))}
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
                        key: 'gen',
                        icon: <ThunderboltOutlined />,
                        label: 'Sinh kịch bản nhanh',
                        onClick: () => setGenOpen(true),
                      },
                      { type: 'divider' },
                      {
                        key: 'chars',
                        icon: <TeamOutlined />,
                        label: `Kho ${totalRoles} Nhân vật`,
                        onClick: () => setCharDrawer(true),
                      },
                      {
                        key: 'scenes',
                        icon: <PictureOutlined />,
                        label: `Kho ${DRAMA_SCENES.length.toLocaleString('vi-VN')} Bối cảnh (${hdSceneCount} HD)`,
                        onClick: () => setSceneDrawer(true),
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
              autoSize={{ minRows: 20, maxRows: 30 }}
            />
            <div className="editor-metrics-bar">
              <span><strong>{script.split(/\r?\n/).filter((l) => /^CẢNH\s*:/i.test(l.trim())).length}</strong> cảnh</span>
              <span><strong>{estWords}</strong> từ</span>
              <span>Ước lượng <strong>~{estSec}s</strong></span>
            </div>
          </Card>
        </Col>
        <Col xs={24} lg={9} xl={8}>
          <Space direction="vertical" size={16} className="studio-settings-sticky" style={{ width: '100%' }}>
            <Card title="Thiết lập video" className="studio-settings-card">
              {!report.ok || report.warnings.length > 0 ? (
                <Alert
                  type={!report.ok ? 'error' : 'warning'}
                  showIcon
                  style={{ marginBottom: 12 }}
                  message={
                    <span style={{ fontSize: 12.5, fontWeight: 600 }}>
                      {!report.ok ? 'Kịch bản chưa sẵn sàng' : 'Lưu ý trước khi tạo'}
                    </span>
                  }
                  description={
                    <Space direction="vertical" size={4} style={{ width: '100%', fontSize: 12 }}>
                      {report.errors.map((e, i) => (
                        <div key={`e${i}`}>• {e}</div>
                      ))}
                      {report.warnings.map((w, i) => (
                        <div key={`w${i}`}>• {w}</div>
                      ))}
                      {report.matchedScenes && report.matchedScenes.some((ms) => !ms.resolved) && (
                        <Space wrap size={[4, 4]}>
                          {report.matchedScenes.filter((ms) => !ms.resolved).map((ms, i) => (
                            <Tag key={`ms${i}`} color="red" style={{ margin: 0 }}>Cảnh: {ms.raw}</Tag>
                          ))}
                        </Space>
                      )}
                      {report.matchedRoles && report.matchedRoles.some((mr) => !mr.resolved) && (
                        <Space wrap size={[4, 4]}>
                          {report.matchedRoles.filter((mr) => !mr.resolved).map((mr, i) => (
                            <Tag key={`mr${i}`} color="red" style={{ margin: 0 }}>Vai: {mr.alias}</Tag>
                          ))}
                        </Space>
                      )}
                    </Space>
                  }
                />
              ) : (
                <div style={{ marginBottom: 10 }}>
                  <Tag icon={<CheckCircleOutlined />} color="success" style={{ margin: 0 }}>
                    {report.summary.join(' · ')}
                  </Tag>
                  {((report.matchedScenes && report.matchedScenes.length > 0) ||
                    (report.matchedRoles && report.matchedRoles.length > 0)) && (
                    <Collapse
                      ghost
                      size="small"
                      style={{ marginTop: 4 }}
                      items={[
                        {
                          key: 'details',
                          label: <Typography.Text type="secondary" style={{ fontSize: 12 }}>Xem chi tiết bối cảnh &amp; nhân vật khớp</Typography.Text>,
                          children: (
                            <Space direction="vertical" size={6} style={{ width: '100%', fontSize: 12 }}>
                              {report.matchedScenes && report.matchedScenes.length > 0 && (
                                <div>
                                  <Typography.Text strong>Bối cảnh: </Typography.Text>
                                  <Space wrap size={[4, 4]} style={{ marginTop: 4 }}>
                                    {report.matchedScenes.map((ms, i) => (
                                      <Tag key={i} color={ms.auto ? 'orange' : 'blue'} style={{ margin: 0 }}>
                                        {ms.raw} → {ms.resolved}
                                      </Tag>
                                    ))}
                                  </Space>
                                </div>
                              )}
                              {report.matchedRoles && report.matchedRoles.length > 0 && (
                                <div>
                                  <Typography.Text strong>Nhân vật: </Typography.Text>
                                  <Space wrap size={[4, 4]} style={{ marginTop: 4 }}>
                                    {report.matchedRoles.map((mr, i) => (
                                      <Tag key={i} color={mr.auto ? 'orange' : 'purple'} style={{ margin: 0 }}>
                                        {mr.alias}: {mr.resolved}
                                      </Tag>
                                    ))}
                                  </Space>
                                </div>
                              )}
                            </Space>
                          ),
                        },
                      ]}
                    />
                  )}
                </div>
              )}
              <Button type="primary" size="large" block className="render-cta-btn" icon={<RocketOutlined />} loading={submitting} onClick={handleRender} style={{ marginBottom: 14 }}>
                Tạo video
              </Button>
              <Form layout="vertical">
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
                          { value: 'ca', label: 'Cả dọc & ngang' },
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
                <Row gutter={12}>
                  <Col span={12}>
                    <Form.Item label="Phong cách đọc">
                      <Select value={voiceStyle} onChange={setVoiceStyle} options={VOICE_STYLE_OPTIONS} popupMatchSelectWidth={false} />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item label="Tốc độ đọc">
                      <Select value={speed} onChange={setSpeed} options={VOICE_SPEED_OPTIONS} popupMatchSelectWidth={false} />
                    </Form.Item>
                  </Col>
                </Row>
                <Form.Item extra="Tắt để ẩn thẻ tiêu đề đầu phim.">
                  <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                    <Typography.Text strong>Hiện tiêu đề đầu phim</Typography.Text>
                    <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
                  </Space>
                </Form.Item>
                <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
                  <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
                </Form.Item>
                <WatermarkSelector value={watermark} onChange={handleWatermarkChange} onOpenSettings={onOpenSettings} />
                <VideoPaintEffectsPanel value={studioStyle} onChange={setStudioStyle} />
              </Form>
              <Collapse
                size="small"
                items={[
                  {
                    key: 'syntax',
                    label: 'Xem cú pháp viết tay (nâng cao)',
                    children: (
                      <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                        • Khai báo vai: <code>VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin</code>
                        <br />• Phụ kiện riêng: <code>VAI: An = Kỹ sư AI (tai nghe, kính đen, khăn)</code>
                        <br />• Đổi cảnh: <code>CẢNH: khoang máy bay</code> / <code>CẢNH: tòa án</code>
                        <br />• Biểu cảm: <code>(cười) (lạnh) (giận) (sốc) (khóc) (lo) (vênh) (ấm áp)</code>
                        <br />• Biểu cảm nâng cao: <code>(cười đểu) (ám ảnh) (sợ hãi) (khinh bỉ) (đỏ mặt) (quyết tâm)</code>
                        <br />• Cử chỉ: <code>bước tới, lùi lại, đập bàn, vỗ tay, nhảy lên, quay lưng, gật đầu, lắc đầu, lau nước mắt</code>
                        <br />• Đạo cụ cầm tay: <code>gọi điện, uống trà, nâng ly, đưa giấy, đưa tiền, cầm usb, cầm mic</code>
                        <br />• Điện ảnh: <code>HÌNH: chén trà (ĐỘC)</code> · <code>THỜI GIAN: 2 giờ sau...</code> · <code>CẮT ĐÔI: A | B</code> · <code>* A tát B</code>
                      </Typography.Text>
                    ),
                  },
                ]}
              />
            </Card>
          </Space>
        </Col>
      </Row>

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="kich_tinh"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
        }}
      />

      <ExternalPromptModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        engine="kich_tinh"
        musicList={musicList}
        onApplyScript={(s) => {
          setScript(s);
          const m = s.match(/^NHẠC:\s*(\S+)/m);
          if (m) setMusic(m[1]);
          message.success('Đã đưa kịch bản vào Phim Kịch Tính!');
        }}
      />

      <Drawer
        title={`Kho ${totalRoles.toLocaleString('vi-VN')} nhân vật (${TOTAL_BASE_CHARACTERS} gốc × 15 biến thể)`}
        open={charDrawer}
        onClose={() => setCharDrawer(false)}
        width={640}
      >
        <Space direction="vertical" size={12} style={{ width: '100%' }}>
          <Input
            allowClear
            prefix={<SearchOutlined />}
            placeholder="Tìm theo tên, trang phục (áo bà ba, yếm jean, hoodie...), kiểu tóc (mũ len, rẽ ngôi...)"
            value={charQuery}
            onChange={(e) => { setCharQuery(e.target.value); setCharPage(1); }}
          />
          <Space wrap size={[8, 8]} style={{ width: '100%', justifyContent: 'space-between' }}>
            <Select
              value={charGroup}
              onChange={(v) => { setCharGroup(v); setCharPage(1); }}
              style={{ minWidth: 230 }}
              options={[
                { value: 'all', label: `Tất cả nhóm (${CHARACTER_GROUPS.length})` },
                ...CHARACTER_GROUPS.map((g) => ({ value: g, label: g })),
              ]}
            />
            <Segmented
              value={charGender}
              onChange={(v) => { setCharGender(v as 'all' | 'nam' | 'nu'); setCharPage(1); }}
              options={[
                { value: 'all', label: 'Tất cả' },
                { value: 'nam', label: 'Nam' },
                { value: 'nu', label: 'Nữ' },
              ]}
            />
            <Segmented
              value={charMode}
              onChange={(v) => { setCharMode(v as 'all' | 'base' | 'variant'); setCharPage(1); }}
              options={[
                { value: 'all', label: `Đủ ${totalRoles.toLocaleString('vi-VN')}` },
                { value: 'base', label: '100 gốc' },
                { value: 'variant', label: 'Biến thể' },
              ]}
            />
          </Space>
          <Typography.Text type="secondary" style={{ fontSize: 12 }}>
            Hiển thị <strong>{pagedChars.length}</strong> / <strong>{filteredChars.length.toLocaleString('vi-VN')}</strong> nhân vật khớp bộ lọc
          </Typography.Text>
          <Row gutter={[10, 10]}>
            {pagedChars.map((ch) => (
              <Col xs={24} sm={12} key={ch.id}>
                <Card size="small" styles={{ body: { padding: '10px 12px' } }}>
                  <Space align="start" size={10} style={{ width: '100%' }}>
                    <div
                      style={{
                        width: 28,
                        height: 28,
                        borderRadius: '50%',
                        flexShrink: 0,
                        background: ch.color || '#2563eb',
                        border: '2px solid rgba(255,255,255,0.65)',
                        display: 'grid',
                        placeItems: 'center',
                        fontSize: 11,
                        fontWeight: 800,
                        color: '#fff',
                        textShadow: '0 1px 2px rgba(0,0,0,0.45)',
                      }}
                    >
                      {ch.gender === 'nu' ? 'N' : 'M'}
                    </div>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <Typography.Text strong style={{ fontSize: 12, display: 'block' }} ellipsis={{ tooltip: ch.name }}>
                        {ch.name}
                      </Typography.Text>
                      <Space size={[4, 4]} wrap style={{ marginTop: 4 }}>
                        <Tag color="geekblue" style={{ margin: 0, fontSize: 10 }}>
                          {OUTFIT_LABELS[ch.outfit] || ch.outfit}
                        </Tag>
                        <Tag color="cyan" style={{ margin: 0, fontSize: 10 }}>
                          {HAIR_LABELS[ch.hair] || ch.hair}
                        </Tag>
                        <Tag color={ch.isVariant ? 'purple' : 'gold'} style={{ margin: 0, fontSize: 10 }}>
                          {ch.isVariant ? 'Biến thể' : 'Gốc'}
                        </Tag>
                      </Space>
                      <Space size={6} style={{ marginTop: 6 }}>
                        <Button
                          size="small"
                          type="primary"
                          ghost
                          style={{ fontSize: 11, height: 22, padding: '0 8px' }}
                          onClick={() => {
                            const alias = ch.name.split('·')[0].trim();
                            setScript((s) => {
                              const vaiLine = `VAI: ${alias} = ${ch.name}`;
                              return s.includes('VAI:') ? s.replace(/^(VAI:[^\n]*)/m, `$1; ${alias} = ${ch.name}`) : `${vaiLine}\n${s}`;
                            });
                            message.success(`Đã khai báo VAI: ${ch.name}`);
                          }}
                        >
                          + Khai báo VAI
                        </Button>
                        <Button
                          size="small"
                          style={{ fontSize: 11, height: 22, padding: '0 8px' }}
                          onClick={() => {
                            const alias = ch.name.split('·')[0].trim();
                            setScript((s) => `${s}\n${alias} (cười): ...\n`);
                            message.success(`Đã chèn thoại ${alias}`);
                          }}
                        >
                          + Thoại
                        </Button>
                      </Space>
                    </div>
                  </Space>
                </Card>
              </Col>
            ))}
          </Row>
          <div style={{ display: 'flex', justifyContent: 'center', paddingTop: 8 }}>
            <Pagination
              size="small"
              current={charPage}
              pageSize={36}
              total={filteredChars.length}
              showSizeChanger={false}
              onChange={(p) => setCharPage(p)}
            />
          </div>
        </Space>
      </Drawer>

      <Modal
        title="Sinh kịch bản Phim Kịch Tính nhanh (không lặp)"
        open={genOpen}
        onCancel={() => setGenOpen(false)}
        width={760}
        centered
        style={{ maxWidth: '94vw' }}
        onOk={() => {
          const out = generateCreativeDramaScript(genGenre, genTopic, genTwist);
          setScript(out);
          const m = out.match(/^NHẠC:\s*(\S+)/m);
          if (m) setMusic(m[1]);
          setGenOpen(false);
          message.success('Đã sinh kịch bản mới với nhịp đối thoại tự nhiên, góc quay đa dạng & cử chỉ động!');
        }}
        okText="Tạo kịch bản mới"
      >
        <Form layout="vertical">
          <Form.Item label="Tên phim / ý tưởng (để trống = tự chọn mới)">
            <Input
              value={genTopic}
              onChange={(e) => setGenTopic(e.target.value)}
              placeholder="VD: Chén trà lật mặt kẻ phản bội"
            />
          </Form.Item>
          <Row gutter={12}>
            <Col xs={24} sm={12}>
              <Form.Item label="Thể loại">
                <Select
                  value={genGenre}
                  onChange={setGenGenre}
                  options={[
                    { value: 'auto', label: 'Ngẫu nhiên không lặp' },
                    { value: 'cung_dinh', label: 'Cung đình Đại Việt' },
                    { value: 'tong_tai', label: 'Tổng tài & Hào môn' },
                    { value: 'dieu_tra', label: 'Điều tra & Trinh thám' },
                    { value: 'startup', label: 'Startup & Công nghệ' },
                    { value: 'phap_dinh', label: 'Pháp đình & Luật sư' },
                    { value: 'y_khoa', label: 'Y khoa & Phòng cấp cứu' },
                    { value: 'gia_dinh', label: 'Gia đình & Chữa lành' },
                    { value: 'hai_doi_thuong', label: 'Hài hước đời thường' },
                  ]}
                />
              </Form.Item>
            </Col>
            <Col xs={24} sm={12}>
              <Form.Item label="Kiểu cú twist">
                <Select
                  value={genTwist}
                  onChange={setGenTwist}
                  options={[
                    { value: 'auto', label: 'Ngẫu nhiên' },
                    { value: 'undercover', label: 'Cải trang lật mặt' },
                    { value: 'evidence', label: 'Tung bằng chứng gốc' },
                    { value: 'betrayal', label: 'Đồng minh phản bội' },
                    { value: 'comedy', label: 'Quay xe hài hước' },
                    { value: 'redemption', label: 'Chuộc lỗi cảm xúc' },
                  ]}
                />
              </Form.Item>
            </Col>
          </Row>
        </Form>
      </Modal>

      <SceneBrowserDrawer
        open={sceneDrawer}
        onClose={() => setSceneDrawer(false)}
        title="Kho bối cảnh Phim Kịch Tính"
        scenes={DRAMA_SCENES}
        insertLabel="Chèn"
        onInsert={(sc) => {
          setScript((s) => `${s}\n\nCẢNH: ${sc.keyword || sc.label.toLowerCase()}\n`);
          setSceneDrawer(false);
          message.success(`Đã chèn bối cảnh: ${sc.label}`);
        }}
      />
    </Space>
  );
};
