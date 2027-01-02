import React, { useMemo, useRef, useState } from 'react';
import {
  Button,
  Card,
  Col,
  Divider,
  Drawer,
  Dropdown,
  Empty,
  Form,
  Input,
  List,
  Row,
  Select,
  Slider,
  Space,
  Switch,
  Tabs,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  AppstoreOutlined,
  BulbOutlined,
  CopyOutlined,
  MoreOutlined,
  PlusOutlined,
  RocketOutlined,
  SearchOutlined,
  ThunderboltOutlined,
} from '@ant-design/icons';
import {
  apiFetch,
  getWatermarkPrefs,
  MeResponse,
  MusicTrack,
  saveWatermarkPrefs,
  WatermarkSelection,
} from '../lib/api';
import { MUSIC_OPTIONS_FALLBACK } from '../data/templates';
import {
  SHOTCRAFT_BACKGROUNDS,
  SHOTCRAFT_CATEGORIES,
  SHOTCRAFT_MOTIONS,
  SHOTCRAFT_RECIPES,
  SHOTCRAFT_TEMPLATES,
  SHOTCRAFT_THEMES,
  SHOTCRAFT_TOTAL_COMBINATIONS,
  SHOTCRAFT_TOTAL_SHOTS,
  SHOTCRAFT_TRANSITIONS,
  ShotCraftRecipe,
} from '../data/shotcraftCatalog';
import { buildVoiceSelectOptions, VOICE_SPEED_OPTIONS, VOICE_STYLE_OPTIONS, VoiceStyleId } from '../lib/voiceCatalog';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { ExternalPromptModal } from '../components/ExternalPromptModal';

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

interface ParsedShotScene {
  shotId: string;
  bgId?: string;
  motionId?: string;
  badge: string;
  headline: string;
  metric: string;
  text: string;
  isDialogue: boolean;
}

function parsePreviewScenes(script: string): ParsedShotScene[] {
  const out: ParsedShotScene[] = [];
  let cur: { shotId: string; bgId?: string; motionId?: string; badge: string; headline: string; metric: string; lines: string[] } | null = null;
  const flush = () => {
    if (!cur) return;
    const text = cur.lines.join('\n').trim();
    const isDialogue = cur.lines.length >= 2 && cur.lines.every((l) => /^[^:]{1,20}:\s*.+/.test(l));
    out.push({
      shotId: cur.shotId,
      bgId: cur.bgId,
      motionId: cur.motionId,
      badge: cur.badge,
      headline: cur.headline,
      metric: cur.metric,
      text,
      isDialogue,
    });
    cur = null;
  };
  for (const raw of String(script || '').split(/\r?\n/)) {
    const ln = raw.trim();
    if (!ln) continue;
    if (/^(?:CẢNH|CANH)\s*:/i.test(ln)) {
      flush();
      const parts = ln.split(':').slice(1).join(':').split('|').map((s: string) => s.trim()).filter(Boolean);
      const composite = (parts[0] || 'spotlight-hero-card').toLowerCase().split('__');
      const shotId = composite[0] || 'spotlight-hero-card';
      const bgId = composite[1] || undefined;
      const motionId = composite[2] || undefined;
      let badge = '';
      let headline = '';
      let metric = '';
      for (const kv of parts.slice(1)) {
        const idx = kv.indexOf(':');
        if (idx === -1) continue;
        const k = kv.slice(0, idx).trim().toLowerCase();
        const v = kv.slice(idx + 1).trim();
        if (k === 'nhãn' || k === 'nhan' || k === 'badge') badge = v;
        else if (k === 'tiêu đề' || k === 'tieu de' || k === 'headline') headline = v;
        else if (k === 'số liệu' || k === 'so lieu' || k === 'metric') metric = v;
      }
      cur = { shotId, bgId, motionId, badge, headline: headline || shotId, metric, lines: [] };
      continue;
    }
    if (cur) cur.lines.push(ln);
  }
  flush();
  return out;
}

export const ShotCraftStudio: React.FC<Props> = ({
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
  const defaultTpl = SHOTCRAFT_TEMPLATES[0];
  const [script, setScript] = useState(defaultTpl.script);
  const [themeId, setThemeId] = useState(defaultTpl.theme);
  const [bgId, setBgId] = useState('auto');
  const [motionId, setMotionId] = useState('auto');
  const [khung, setKhung] = useState<'doc' | 'ngang'>(defaultTpl.khung);
  const [transition, setTransition] = useState('auto');
  const [music, setMusic] = useState(defaultTpl.music);
  const [musicVol, setMusicVol] = useState(45);
  const [showBrand, setShowBrand] = useState(true);
  const [strictVoiceLock, setStrictVoiceLock] = useState(true);
  const [brand, setBrand] = useState('STUDIO PRO');
  const [voice, setVoice] = useState<string>('edge:vi-VN-NamMinhNeural');
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>('expressive_viral');
  const [speed, setSpeed] = useState(1.0);
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const [submitting, setSubmitting] = useState(false);

  const [drawerOpen, setDrawerOpen] = useState(false);
  const [drawerCat, setDrawerCat] = useState('all');
  const [drawerQuery, setDrawerQuery] = useState('');
  const [pickBg, setPickBg] = useState('aurora_mesh');
  const [pickMotion, setPickMotion] = useState('tilt_3d_left');
  const [pickTheme, setPickTheme] = useState(defaultTpl.theme);
  const [aiOpen, setAiOpen] = useState(false);
  const [extOpen, setExtOpen] = useState(false);
  const textAreaRef = useRef<any>(null);

  const voiceGroups = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: true }),
    [voices, clones]
  );

  const musicOptions = useMemo(() => {
    const src = musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK;
    return [{ value: 'tat', label: 'Tắt nhạc nền' }, ...src.map((m) => ({ value: m.key, label: m.ten }))];
  }, [musicList]);

  const parsedScenes = useMemo(() => parsePreviewScenes(script), [script]);

  const filteredShots = useMemo(() => {
    const q = drawerQuery.trim().toLowerCase();
    return SHOTCRAFT_RECIPES.filter((r) => {
      if (drawerCat !== 'all' && r.category !== drawerCat) return false;
      if (!q) return true;
      return (
        r.id.toLowerCase().includes(q) ||
        r.title.toLowerCase().includes(q) ||
        r.desc.toLowerCase().includes(q)
      );
    });
  }, [drawerCat, drawerQuery]);

  const applyTemplate = (tplId: string) => {
    const tpl = SHOTCRAFT_TEMPLATES.find((t) => t.id === tplId);
    if (!tpl) return;
    setScript(tpl.script);
    setThemeId(tpl.theme);
    setPickTheme(tpl.theme);
    setMusic(tpl.music);
    setKhung(tpl.khung);
    message.success(`Đã nạp mẫu: ${tpl.label}`);
  };

  const insertShotRecipe = (recipe: ShotCraftRecipe) => {
    const compositeId = `${recipe.id}__${pickBg}__${pickMotion}__${pickTheme}`;
    const snippet = `\n\nCẢNH: ${compositeId} | nhãn: ${recipe.category.toUpperCase()} | tiêu đề: ${recipe.title} | số liệu: 100% | thẻ: Nhanh; Sắc nét; Chuyên nghiệp\nLời dẫn ngắn gọn cho cảnh này.`;
    setScript((prev) => prev.trimEnd() + snippet);
    message.success(`Đã chèn "${compositeId}" vào cuối kịch bản.`);
  };

  const insertVoiceTag = (token: string) => {
    const el: HTMLTextAreaElement | undefined = textAreaRef.current?.resizableTextArea?.textArea;
    if (!el) {
      setScript((prev) => `${prev} ${token}`);
      return;
    }
    const start = el.selectionStart ?? script.length;
    const end = el.selectionEnd ?? script.length;
    const next = `${script.slice(0, start)}${token} ${script.slice(end)}`;
    setScript(next);
    setTimeout(() => {
      el.focus();
      const pos = start + token.length + 1;
      el.setSelectionRange(pos, pos);
    }, 10);
  };

  const handleSubmit = async () => {
    if (script.trim().length < 20) {
      message.warning('Vui lòng nhập kịch bản tối thiểu 20 ký tự.');
      return;
    }
    setSubmitting(true);
    try {
      const res = await apiFetch<{ ok: boolean; id: string }>('/api/sc/tao', {
        method: 'POST',
        body: JSON.stringify({
          script,
          theme_id: themeId,
          bg_id: bgId,
          motion_id: motionId,
          khung,
          transition,
          nhac: music,
          nhac_vol: musicVol,
          voice,
          voice_style: voiceStyle,
          toc_do: speed,
          strict_voice_lock: strictVoiceLock,
          show_brand: showBrand,
          brand,
          watermark,
        }),
      });
      if (res.ok && res.id) {
        message.success(`Đã gửi lệnh dựng ShotCraft #${res.id}!`);
        onJobStarted(res.id);
      }
    } catch (err: any) {
      message.error(err?.message || 'Không thể gửi lệnh dựng ShotCraft.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Row gutter={[16, 16]}>
        <Col xs={24} xl={15}>
          {activeJob && (
            <div style={{ marginBottom: 16 }}>
              <JobProgressCard
                engine="shotcraft"
                jobId={activeJob}
                onReset={onJobReset}
                onDone={() => onVideoCreated()}
              />
            </div>
          )}

          <Card
            title={
              <span style={{ display: 'inline-flex', alignItems: 'center', gap: 8, whiteSpace: 'nowrap' }}>
                <ThunderboltOutlined style={{ color: '#06b6d4' }} />
                <span>Biên kịch ShotCraft</span>
              </span>
            }
            extra={
              <Tag color="cyan" style={{ margin: 0, whiteSpace: 'nowrap' }}>
                {SHOTCRAFT_TOTAL_COMBINATIONS.toLocaleString('vi-VN')}+ cảnh · {parsedScenes.length} cảnh
              </Tag>
            }
          >
            {/* Clean wrapped toolbar inside card body so header never wraps/breaks */}
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, alignItems: 'center', marginBottom: 12 }}>
              <Select
                placeholder="Chọn 1 trong 4 kịch bản mẫu..."
                style={{ minWidth: 220, flex: 1 }}
                onChange={applyTemplate}
                options={SHOTCRAFT_TEMPLATES.map((t) => ({ value: t.id, label: t.label }))}
              />
              <Button icon={<AppstoreOutlined />} onClick={() => setDrawerOpen(true)}>
                Kho {SHOTCRAFT_TOTAL_COMBINATIONS.toLocaleString('vi-VN')}+ Cảnh
              </Button>
              <Button icon={<CopyOutlined />} onClick={() => setExtOpen(true)}>
                Chép Prompt AI ngoài
              </Button>
              <Dropdown
                menu={{
                  items: [
                    {
                      key: 'ai',
                      icon: <BulbOutlined />,
                      label: 'Đạo diễn AI (tự viết)',
                      onClick: () => setAiOpen(true),
                    },
                  ],
                }}
              >
                <Button icon={<MoreOutlined />} />
              </Dropdown>
            </div>

            <div style={{ marginBottom: 10 }}>
              <VoiceTagToolbar onInsert={insertVoiceTag} />
            </div>

            <Input.TextArea
              ref={textAreaRef}
              value={script}
              onChange={(e) => setScript(e.target.value)}
              rows={16}
              style={{ fontFamily: 'Consolas, ui-monospace, monospace', fontSize: 13 }}
              placeholder="CẢNH: spotlight-hero-card__aurora_mesh__tilt_3d_left | nhãn: MỚI | tiêu đề: Tiêu đề | số liệu: 150K | thẻ: Nhanh; Đẹp; 0đ"
            />

            <Divider style={{ margin: '14px 0 10px' }} />
            <Typography.Text strong style={{ fontSize: 12.5, display: 'block', marginBottom: 8 }}>
              Cấu trúc phân cảnh ({parsedScenes.length} cảnh)
            </Typography.Text>
            {parsedScenes.length === 0 ? (
              <Empty description="Chưa nhận diện được dòng CẢNH:" image={Empty.PRESENTED_IMAGE_SIMPLE} />
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {parsedScenes.map((sc, i) => (
                  <div
                    key={`${sc.shotId}-${i}`}
                    style={{
                      padding: '8px 12px',
                      borderRadius: 8,
                      border: '1px solid var(--studio-border, #24324a)',
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      gap: 10,
                      flexWrap: 'wrap',
                    }}
                  >
                    <Space wrap size={6}>
                      <Tag color="cyan" style={{ margin: 0 }}>#{i + 1}</Tag>
                      <Tag color="geekblue" style={{ margin: 0 }}>{sc.shotId}</Tag>
                      {sc.bgId && <Tag color="blue" style={{ margin: 0 }}>{sc.bgId}</Tag>}
                      {sc.motionId && <Tag color="purple" style={{ margin: 0 }}>{sc.motionId}</Tag>}
                      <Typography.Text strong>{sc.headline}</Typography.Text>
                      {sc.metric && <Tag color="gold" style={{ margin: 0 }}>{sc.metric}</Tag>}
                      {sc.isDialogue && <Tag color="magenta" style={{ margin: 0 }}>Hội thoại 2 vai</Tag>}
                    </Space>
                    <Typography.Text type="secondary" ellipsis style={{ maxWidth: 260, fontSize: 12 }}>
                      {sc.text.replace(/\[[^\]]+\]/g, '').trim()}
                    </Typography.Text>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </Col>

        <Col xs={24} xl={9}>
          <Card title="Thiết lập ShotCraft">
            <Button
              type="primary"
              size="large"
              block
              icon={<RocketOutlined />}
              loading={submitting}
              onClick={handleSubmit}
              style={{ marginBottom: 16, height: 44, fontWeight: 700 }}
            >
              Tạo video
            </Button>

            <Form layout="vertical" size="middle">
              <Row gutter={10}>
                <Col span={12}>
                  <Form.Item label="Khung hình">
                    <Select
                      value={khung}
                      onChange={setKhung}
                      options={[
                        { value: 'doc', label: 'Dọc 9:16 (TikTok)' },
                        { value: 'ngang', label: 'Ngang 16:9 (YouTube)' },
                      ]}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Chuyển cảnh">
                    <Select
                      value={transition}
                      onChange={setTransition}
                      options={SHOTCRAFT_TRANSITIONS.map((tr) =>
                        tr.value === 'auto' ? { ...tr, label: 'Tự động theo shot' } : tr
                      )}
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item label={`Bảng màu (${SHOTCRAFT_THEMES.length} Theme)`}>
                <Select
                  value={themeId}
                  onChange={setThemeId}
                  options={SHOTCRAFT_THEMES.map((t) => ({ value: t.id, label: t.label }))}
                />
              </Form.Item>

              <Row gutter={10}>
                <Col span={12}>
                  <Form.Item label="Hiệu ứng nền (10 kiểu)">
                    <Select
                      value={bgId}
                      onChange={setBgId}
                      options={[
                        { value: 'auto', label: 'Tự luân phiên' },
                        ...SHOTCRAFT_BACKGROUNDS.map((b) => ({ value: b.id, label: b.label.split(' (')[0] })),
                      ]}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Chuyển động máy (10 kiểu)">
                    <Select
                      value={motionId}
                      onChange={setMotionId}
                      options={[
                        { value: 'auto', label: 'Tự luân phiên' },
                        ...SHOTCRAFT_MOTIONS.map((m) => ({ value: m.id, label: m.label.split(' (')[0] })),
                      ]}
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item label="Giọng đọc (0đ)">
                <Select value={voice} onChange={setVoice} options={voiceGroups} showSearch />
              </Form.Item>

              <Form.Item label="Phong cách diễn xuất">
                <Select
                  value={voiceStyle}
                  onChange={(v) => setVoiceStyle(v as VoiceStyleId)}
                  options={VOICE_STYLE_OPTIONS}
                />
              </Form.Item>

              <Form.Item label={`Tốc độ đọc: ${speed.toFixed(2)}×`}>
                <Select value={speed} onChange={setSpeed} options={VOICE_SPEED_OPTIONS} />
              </Form.Item>

              <Form.Item label="Nhạc nền">
                <Select value={music} onChange={setMusic} options={musicOptions} showSearch />
              </Form.Item>

              <Form.Item label={`Âm lượng nhạc nền: ${musicVol}%`}>
                <Slider min={0} max={100} value={musicVol} onChange={setMusicVol} />
              </Form.Item>

              <Form.Item style={{ marginBottom: 10 }}>
                <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Typography.Text strong>Khóa đồng nhất giọng tuyệt đối</Typography.Text>
                  <Switch checked={strictVoiceLock} onChange={setStrictVoiceLock} checkedChildren="Bật" unCheckedChildren="Tắt" />
                </Space>
              </Form.Item>

              <Form.Item label="Nhãn thương hiệu đầu khung">
                <Space>
                  <Switch checked={showBrand} onChange={setShowBrand} />
                  {showBrand && (
                    <Input
                      value={brand}
                      onChange={(e) => setBrand(e.target.value)}
                      placeholder="STUDIO PRO"
                      style={{ width: 200 }}
                    />
                  )}
                </Space>
              </Form.Item>

              <Form.Item label="Đóng dấu Watermark kênh">
                <WatermarkSelector
                  value={watermark}
                  onChange={(v) => {
                    setWatermark(v);
                    saveWatermarkPrefs(v);
                  }}
                  onOpenSettings={onOpenSettings}
                />
              </Form.Item>
            </Form>
          </Card>
        </Col>
      </Row>

      <Drawer
        title={`Kho ${SHOTCRAFT_TOTAL_COMBINATIONS.toLocaleString('vi-VN')}+ Cảnh (${SHOTCRAFT_TOTAL_SHOTS} Shot × ${SHOTCRAFT_THEMES.length} Màu × ${SHOTCRAFT_BACKGROUNDS.length} Nền × ${SHOTCRAFT_MOTIONS.length} Chuyển Động)`}
        placement="right"
        width={680}
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
      >
        <Row gutter={8} style={{ marginBottom: 12 }}>
          <Col span={8}>
            <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Nền khi chèn:</Typography.Text>
            <Select
              size="small"
              style={{ width: '100%', marginTop: 4 }}
              value={pickBg}
              onChange={setPickBg}
              options={SHOTCRAFT_BACKGROUNDS.map((b) => ({ value: b.id, label: b.label.split(' (')[0] }))}
            />
          </Col>
          <Col span={8}>
            <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Chuyển động:</Typography.Text>
            <Select
              size="small"
              style={{ width: '100%', marginTop: 4 }}
              value={pickMotion}
              onChange={setPickMotion}
              options={SHOTCRAFT_MOTIONS.map((m) => ({ value: m.id, label: m.label.split(' (')[0] }))}
            />
          </Col>
          <Col span={8}>
            <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>Bảng màu:</Typography.Text>
            <Select
              size="small"
              style={{ width: '100%', marginTop: 4 }}
              value={pickTheme}
              onChange={setPickTheme}
              options={SHOTCRAFT_THEMES.map((t) => ({ value: t.id, label: t.label.split(' (')[0] }))}
            />
          </Col>
        </Row>

        <Input
          prefix={<SearchOutlined />}
          placeholder="Tìm công thức (vd: 3d, chart, flip, before, gauge, terminal...)"
          value={drawerQuery}
          onChange={(e) => setDrawerQuery(e.target.value)}
          allowClear
          style={{ marginBottom: 12 }}
        />
        <Tabs
          activeKey={drawerCat}
          onChange={setDrawerCat}
          size="small"
          items={[
            { key: 'all', label: `Tất cả (${SHOTCRAFT_RECIPES.length})` },
            ...SHOTCRAFT_CATEGORIES.map((c) => ({ key: c.id, label: c.short })),
          ]}
        />
        <List
          dataSource={filteredShots}
          pagination={{ pageSize: 12, size: 'small' }}
          renderItem={(item) => (
            <List.Item
              actions={[
                <Button
                  key="add"
                  type="primary"
                  size="small"
                  icon={<PlusOutlined />}
                  onClick={() => insertShotRecipe(item)}
                >
                  Chèn
                </Button>,
              ]}
            >
              <List.Item.Meta
                title={
                  <Space wrap size={6}>
                    <Typography.Text strong>{item.title}</Typography.Text>
                    <Tag color={item.color} style={{ margin: 0 }}>{item.id}</Tag>
                  </Space>
                }
                description={item.desc}
              />
            </List.Item>
          )}
        />
      </Drawer>

      <AIDirectorModal
        open={aiOpen}
        engine="shotcraft"
        me={me}
        musicList={musicList}
        onClose={() => setAiOpen(false)}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          setAiOpen(false);
        }}
        onOpenSettings={onOpenSettings}
      />

      <ExternalPromptModal
        open={extOpen}
        engine="shotcraft"
        musicList={musicList}
        onClose={() => setExtOpen(false)}
        onApplyScript={(s) => {
          setScript(s);
          setExtOpen(false);
        }}
      />
    </div>
  );
};
