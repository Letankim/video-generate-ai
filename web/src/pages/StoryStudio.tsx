import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Drawer,
  Dropdown,
  Form,
  Input,
  InputNumber,
  Modal,
  Row,
  Segmented,
  Select,
  Slider,
  Space,
  Switch,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  AppstoreAddOutlined,
  CheckCircleOutlined,
  CopyOutlined,
  MoreOutlined,
  PauseCircleOutlined,
  PlayCircleOutlined,
  RedoOutlined,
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
import {
  generateCreativeStoryScript,
  MUSIC_OPTIONS_FALLBACK,
  STORY_BLOCKS,
  STORY_SCENES_CATALOG,
  STORY_TEMPLATES,
  StoryArchetype,
} from '../data/templates';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VideoPaintEffectsPanel } from '../components/VideoPaintEffectsPanel';
import { SceneBrowserDrawer } from '../components/SceneBrowserDrawer';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { DEFAULT_STUDIO_STYLE, StudioStyleState } from '../data/studioPresets';
import { validateStoryScript } from '../lib/scriptValidator';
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

declare global {
  interface Window {
    KC?: any;
  }
}

function loadScriptOnce(src: string): Promise<void> {
  return new Promise((resolve, reject) => {
    if (document.querySelector(`script[src="${src}"]`)) {
      resolve();
      return;
    }
    const s = document.createElement('script');
    s.src = src;
    s.onload = () => resolve();
    s.onerror = () => reject(new Error(`Không tải được ${src}`));
    document.head.appendChild(s);
  });
}

export const StoryStudio: React.FC<Props> = ({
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
  const brand = getBrandSettings();
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const handleWatermarkChange = (next: WatermarkSelection) => {
    setWatermark(next);
    saveWatermarkPrefs(next);
  };
  const [script, setScript] = useState(STORY_TEMPLATES[0].script);
  const [mode, setMode] = useState<'yt' | 'phim' | 'sankhau' | 'duhoc'>('yt');
  const [aspect, setAspect] = useState<'doc' | 'ngang' | 'ca_hai'>('doc');
  const [music, setMusic] = useState(STORY_TEMPLATES[0].music || 'cong_nghe');
  const [musicVol, setMusicVol] = useState(50);
  const [voice, setVoice] = useState('vina:auto');
  const voiceDefaults = getVoiceSettings();
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>(voiceDefaults.defaultVoiceStyle || 'storyteller_pro');
  const [speed, setSpeed] = useState(1.0);
  const [aiModal, setAiModal] = useState(false);
  const [showBrand, setShowBrand] = useState(true);
  const [studioStyle, setStudioStyle] = useState<StudioStyleState>(DEFAULT_STUDIO_STYLE);
  const [channel, setChannel] = useState(brand.channelName);
  const [drawerOpen, setDrawerOpen] = useState(false);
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

  // Creative Multi-Scene Generator Modal
  const [genOpen, setGenOpen] = useState(false);
  const [genTopic, setGenTopic] = useState('');
  const [genNiche, setGenNiche] = useState('cong_nghe');
  const [genAngle, setGenAngle] = useState<StoryArchetype>('auto');
  const [genCount, setGenCount] = useState(4);

  // Live Canvas Preview
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [engineReady, setEngineReady] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [curTime, setCurTime] = useState(0);
  const [duration, setDuration] = useState(1);
  const [previewErr, setPreviewErr] = useState<string | null>(null);
  const tlRef = useRef<any>(null);

  useEffect(() => {
    loadScriptOnce('/shared/scene_data.js')
      .then(() => loadScriptOnce('/shared/scene_engine.js'))
      .then(() => loadScriptOnce('/kc/may_dien.js'))
      .then(() => {
        if (window.KC) setEngineReady(true);
      })
      .catch(() => setPreviewErr('Không tải được trình xem trước trực tiếp. Vui lòng tải lại trang.'));
  }, []);

  const buildPreview = async () => {
    if (!window.KC || !canvasRef.current) return;
    try {
      setPreviewErr(null);
      window.KC.dat({
        kenh: showBrand ? channel : '',
        ghichu: showBrand ? brand.disclaimer : '',
        che: mode,
        nhan: 'huy',
        look: studioStyle.look,
        transition: studioStyle.transition,
        sub_style: studioStyle.subStyle,
        studio_fx: studioStyle.studioFx,
      });
      const kb = window.KC.parse(script);
      const tl = window.KC.build(kb);
      await window.KC.load([tl], '/kc/nen/');
      tlRef.current = tl;
      setDuration(Math.max(1, tl.T || 1));
      setCurTime(0);
      const cv = canvasRef.current;
      const isWide = aspect === 'ngang';
      cv.width = isWide ? 1920 : 1080;
      cv.height = isWide ? 1080 : 1920;
      const ctx = cv.getContext('2d', { alpha: false });
      if (ctx) window.KC.draw(ctx, tl, 0, null, isWide ? 1 : 0);
      setPlaying(true);
    } catch (e: any) {
      setPreviewErr(e?.message || 'Lỗi phân tích kịch bản.');
    }
  };

  useEffect(() => {
    if (!playing || !tlRef.current || !canvasRef.current || !window.KC) return;
    let raf = 0;
    let last = performance.now();
    let t = curTime;
    const isWide = aspect === 'ngang';
    const loop = (now: number) => {
      const dt = (now - last) / 1000;
      last = now;
      t = (t + dt) % Math.max(1, tlRef.current.T);
      const ctx = canvasRef.current?.getContext('2d', { alpha: false });
      if (ctx) window.KC.draw(ctx, tlRef.current, t, null, isWide ? 1 : 0);
      setCurTime(t);
      raf = requestAnimationFrame(loop);
    };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, [playing, aspect]);

  const insertText = (txt: string) => {
    setScript((prev) => prev.trimEnd() + '\n' + txt);
    message.success('Đã chèn vào cuối kịch bản');
  };

  const handleRender = async () => {
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/kc/tao', {
        method: 'POST',
        body: JSON.stringify({
          script,
          nhac: music,
          nhac_vol: musicVol,
          voice_engine: voice.startsWith('elevenlabs:') ? 'elevenlabs' : voice.startsWith('edge:') ? 'edge' : voice.startsWith('vina:') ? 'vina' : 'vieneu',
          voice,
          voice_style: voiceStyle,
          elevenlabs_voice_id: getVoiceSettings().elevenlabsVoiceId || undefined,
          toc_do: speed,
          show_brand: showBrand,
          kenh: showBrand ? channel : '',
          ghichu: showBrand ? brand.disclaimer : '',
          che: mode,
          khung: aspect,
          look: studioStyle.look,
          transition: studioStyle.transition,
          sub_style: studioStyle.subStyle,
          studio_fx: studioStyle.studioFx,
          watermark: watermark.enabled ? watermark : { enabled: false },
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng Kể Chuyện 2D #${res.id}`);
    } catch (e: any) {
      setSubmitErr(e.message);
      message.error('Không gửi được lệnh dựng — xem chi tiết lỗi bên trên.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleGenerate = () => {
    const out = generateCreativeStoryScript(genTopic, genNiche, genAngle, genCount);
    setScript(out);
    setGenOpen(false);
    message.success(`Đã sinh kịch bản ${genCount} cảnh không trùng bối cảnh!`);
  };

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: true, vieneuPrefix: 'vieneu:', customElevenLabsId: voiceDefaults.elevenlabsVoiceId }),
    [voices, clones, voiceDefaults.elevenlabsVoiceId]
  );

  const storyReport = useMemo(() => validateStoryScript(script, music), [script, music]);

  const handleCopyPrompt = () => {
    navigator.clipboard.writeText(buildExternalAIPrompt({ engine: 'ke_chuyen', musicList }));
    message.success(`Đã chép Prompt Kể Chuyện 2D kèm đủ bối cảnh, nhân vật, khối hình & ${MUSIC_OPTIONS_FALLBACK.length - 1} nhạc nền!`);
  };

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      {submitErr && <Alert type="error" showIcon closable onClose={() => setSubmitErr(null)} message={submitErr} />}
      {activeJob && (
        <JobProgressCard
          engine="ke_chuyen"
          jobId={activeJob}
          onDone={onVideoCreated}
          onReset={onJobReset}
          onRetry={handleRender}
        />
      )}

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={14} xl={15}>
          <Card
            title="Soạn kịch bản Kể Chuyện 2D"
            extra={<Tag color="green">14 mẫu · 4–5 cảnh/video</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder="Chọn 1 trong 14 mẫu"
                style={{ minWidth: 180, maxWidth: '100%', flex: '1 1 220px' }}
                showSearch
                optionFilterProp="label"
                onChange={(id) => {
                  const t = STORY_TEMPLATES.find((x) => x.id === id);
                  if (t) {
                    setScript(t.script);
                    if (t.music) setMusic(t.music);
                    message.success(`Đã nạp mẫu: ${t.name}`);
                  }
                }}
                options={STORY_TEMPLATES.map((t) => ({ value: t.id, label: `[${t.category}] ${t.name}` }))}
              />
              <div className="studio-toolbar-actions">
                <Button type="primary" icon={<ThunderboltOutlined />} onClick={() => setAiModal(true)}>
                  Đạo diễn AI
                </Button>
                <Button icon={<AppstoreAddOutlined />} onClick={() => setDrawerOpen(true)}>
                  Kho bối cảnh
                </Button>
                <Dropdown
                  trigger={['click']}
                  placement="bottomRight"
                  menu={{
                    items: [
                      {
                        key: 'gen',
                        icon: <ThunderboltOutlined />,
                        label: 'Sinh đa cảnh tự động',
                        onClick: () => setGenOpen(true),
                      },
                      {
                        key: 'copy_prompt',
                        icon: <CopyOutlined />,
                        label: 'Chép Prompt AI ngoài',
                        onClick: handleCopyPrompt,
                      },
                      { type: 'divider' },
                      ...STORY_BLOCKS.map((b, idx) => ({
                        key: `blk_${idx}`,
                        label: `+ ${b.label}`,
                        onClick: () => insertText(b.snippet),
                      })),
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
            />
            <Space size={6} wrap style={{ marginTop: 10 }}>
              <Tag
                icon={storyReport.ok ? <CheckCircleOutlined /> : <WarningOutlined />}
                color={storyReport.ok ? 'success' : 'error'}
              >
                {storyReport.summary.join(' · ')}
              </Tag>
              {storyReport.errors.map((e, i) => <Tag key={`e${i}`} color="red">{e}</Tag>)}
              {storyReport.warnings.slice(0, 2).map((w, i) => <Tag key={`w${i}`} color="orange">{w}</Tag>)}
            </Space>
          </Card>
        </Col>

        <Col xs={24} lg={10} xl={9}>
          <Space direction="vertical" size={16} className="studio-settings-sticky" style={{ width: '100%' }}>
            <Card
              title="Xem trước trực tiếp (HTML5 Canvas)"
              extra={
                <Tag color={engineReady ? 'success' : 'default'}>
                  {engineReady ? 'Engine sẵn sàng' : 'Chưa nạp engine'}
                </Tag>
              }
            >
              {previewErr && <Alert type="warning" showIcon message={previewErr} style={{ marginBottom: 12 }} />}
              <div className="preview-stage">
                <canvas
                  ref={canvasRef}
                  width={1080}
                  height={1920}
                  className={aspect === 'ngang' ? 'preview-canvas-ngang' : 'preview-canvas-doc'}
                />
                <Space wrap style={{ marginTop: 12 }}>
                  <Button
                    type="primary"
                    icon={playing ? <PauseCircleOutlined /> : <PlayCircleOutlined />}
                    disabled={!engineReady}
                    onClick={() => {
                      if (!tlRef.current) buildPreview();
                      else setPlaying((p) => !p);
                    }}
                  >
                    {playing ? 'Tạm dừng' : 'Xem trước'}
                  </Button>
                  <Button icon={<RedoOutlined />} disabled={!engineReady} onClick={buildPreview}>
                    Nạp lại
                  </Button>
                  <Tag color="blue">{curTime.toFixed(1)}s / {duration.toFixed(1)}s</Tag>
                </Space>
              </div>
            </Card>

            <Card title="Cấu hình dựng phim">
              <Form layout="vertical">
                <Form.Item label="Phong cách hiển thị">
                  <Segmented
                    block
                    value={mode}
                    onChange={(v) => setMode(v as any)}
                    options={[
                      { value: 'yt', label: 'Nét que hiện đại' },
                      { value: 'phim', label: 'Nền tranh' },
                      { value: 'sankhau', label: 'Sân khấu ẩn dụ' },
                      { value: 'duhoc', label: 'Kể chuyện' },
                    ]}
                  />
                </Form.Item>
                <Row gutter={12}>
                  <Col span={12}>
                    <Form.Item label="Khung hình xuất">
                      <Select
                        value={aspect}
                        onChange={setAspect}
                        options={[
                          { value: 'doc', label: 'Dọc 9:16 (Video dọc)' },
                          { value: 'ngang', label: 'Ngang 16:9 (Màn hình ngang)' },
                          { value: 'ca_hai', label: 'Xuất cả 2 bản' },
                        ]}
                      />
                    </Form.Item>
                  </Col>
                  <Col span={12}>
                    <Form.Item label="Nhạc nền">
                      <Select value={music} onChange={setMusic} options={musicOptions} />
                    </Form.Item>
                  </Col>
                </Row>
                <Row gutter={12}>
                  <Col span={14}>
                    <Form.Item label="Giọng đọc (Vina-TTS cảm xúc · VieNeu · Edge)">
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
                    <Form.Item label="Tốc độ giọng đọc">
                      <Select value={speed} onChange={setSpeed} options={VOICE_SPEED_OPTIONS} />
                    </Form.Item>
                  </Col>
                </Row>
                <Form.Item label="Phong cách diễn xuất">
                  <Select value={voiceStyle} onChange={setVoiceStyle} options={VOICE_STYLE_OPTIONS} />
                </Form.Item>
                <Form.Item
                  style={{ marginBottom: showBrand ? 10 : 12 }}
                  extra="Tắt để ẩn tên kênh và dòng ghi chú cuối khung hình."
                >
                  <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                    <Typography.Text strong>Hiện tên kênh & ghi chú trên video</Typography.Text>
                    <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
                  </Space>
                </Form.Item>
                {showBrand && (
                  <Form.Item label="Tên kênh hiển thị">
                    <Input value={channel} onChange={(e) => setChannel(e.target.value)} />
                  </Form.Item>
                )}
                <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
                  <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
                </Form.Item>
                <WatermarkSelector value={watermark} onChange={handleWatermarkChange} onOpenSettings={onOpenSettings} />
                <VideoPaintEffectsPanel value={studioStyle} onChange={setStudioStyle} />
                <Button type="primary" size="large" block className="render-cta-btn" icon={<RocketOutlined />} loading={submitting} onClick={handleRender}>
                  Kết xuất Video 2D MP4
                </Button>
              </Form>
            </Card>
          </Space>
        </Col>
      </Row>

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="ke_chuyen"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
        }}
      />

      <Modal
        title="Sinh kịch bản đa cảnh sáng tạo (không trùng bối cảnh)"
        open={genOpen}
        onCancel={() => setGenOpen(false)}
        onOk={handleGenerate}
        okText="Tạo kịch bản ngay"
      >
        <Form layout="vertical">
          <Form.Item label="Chủ đề video bạn muốn làm">
            <Input
              value={genTopic}
              onChange={(e) => setGenTopic(e.target.value)}
              placeholder="VD: 5 sai lầm khi bắt đầu kinh doanh online"
            />
          </Form.Item>
          <Row gutter={12}>
            <Col span={12}>
              <Form.Item label="Lĩnh vực (chọn bộ cảnh phù hợp)">
                <Select
                  value={genNiche}
                  onChange={setGenNiche}
                  options={[
                    { value: 'cong_nghe', label: 'Công nghệ & AI' },
                    { value: 'tai_chinh', label: 'Tài chính & Đầu tư' },
                    { value: 'marketing', label: 'Marketing & Bán hàng' },
                    { value: 'suc_khoe', label: 'Sức khỏe & Kỷ luật' },
                    { value: 'doi_song', label: 'Đời sống & Tư duy' },
                    { value: 'phap_ly', label: 'Pháp lý & Đời sống' },
                    { value: 'giao_duc', label: 'Giáo dục & Sinh viên' },
                    { value: 'am_thuc', label: 'Ẩm thực & F&B' },
                    { value: 'gia_dinh', label: 'Gia đình & Ngày Tết' },
                    { value: 'cung_dinh', label: 'Cung đình & Dân gian Việt' },
                  ]}
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item label="Số cảnh khác nhau">
                <InputNumber min={3} max={6} value={genCount} onChange={(v) => setGenCount(v || 4)} style={{ width: '100%' }} />
              </Form.Item>
            </Col>
          </Row>
          <Form.Item label="Cấu trúc kể sáng tạo (không lặp mô-típ)">
            <Select
              value={genAngle}
              onChange={(v) => setGenAngle(v as StoryArchetype)}
              options={[
                { value: 'auto', label: 'Ngẫu nhiên không lặp' },
                { value: 'twist', label: 'Cú Twist đảo ngược' },
                { value: 'diary', label: 'Nhật ký 24H' },
                { value: 'compare', label: 'So sánh 2 con đường' },
                { value: 'warning', label: 'Bóc trần sai lầm' },
                { value: 'roadmap', label: 'Lộ trình thực chiến' },
                { value: 'comedy', label: 'Hài đời thường' },
              ]}
            />
          </Form.Item>
        </Form>
      </Modal>

      <SceneBrowserDrawer
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        title="Kho bối cảnh Kể Chuyện 2D"
        scenes={STORY_SCENES_CATALOG}
        insertLabel="Chèn cảnh"
        onInsert={(s) => {
          insertText(`\nCẢNH: ${s.label.split('/')[0].trim().toLowerCase()} | Minh\nKỂ: ...\n`);
          setDrawerOpen(false);
        }}
      />
    </Space>
  );
};
