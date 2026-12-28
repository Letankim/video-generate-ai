import React, { useMemo, useState } from 'react';
import { Alert, Button, Card, Col, Drawer, Form, Input, Row, Select, Slider, Space, Switch, Tag, Typography, message } from 'antd';
import { CheckCircleOutlined, CopyOutlined, PictureOutlined, RocketOutlined, TeamOutlined, ThunderboltOutlined, WarningOutlined } from '@ant-design/icons';
import { apiFetch, MeResponse, MusicTrack } from '../lib/api';
import { DRAMA_CHARACTERS, DRAMA_SCENES, DRAMA_TEMPLATES, MUSIC_OPTIONS_FALLBACK } from '../data/templates';
import { validateDramaScript } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { buildVoiceSelectOptions } from '../lib/voiceCatalog';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VideoPaintEffectsPanel } from '../components/VideoPaintEffectsPanel';
import { DEFAULT_STUDIO_STYLE, StudioStyleState } from '../data/studioPresets';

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

export const DramaStudio: React.FC<Props> = ({
  me,
  musicList,
  voices,
  clones,
  activeJob,
  onJobStarted,
  onJobReset,
  onVideoCreated,
}) => {
  const [script, setScript] = useState(DRAMA_TEMPLATES[0].script);
  const [music, setMusic] = useState(DRAMA_TEMPLATES[0].music || 'cong_nghe');
  const [musicVol, setMusicVol] = useState(50);
  const [voice, setVoice] = useState('vieneu:auto');
  const [speed, setSpeed] = useState(1.0);
  const [showBrand, setShowBrand] = useState(true);
  const [studioStyle, setStudioStyle] = useState<StudioStyleState>(DEFAULT_STUDIO_STYLE);
  const [aiModal, setAiModal] = useState(false);
  const [aspect, setAspect] = useState<'doc' | 'ngang' | 'ca'>('doc');
  const [charDrawer, setCharDrawer] = useState(false);
  const [sceneDrawer, setSceneDrawer] = useState(false);
  const [sceneFilter, setSceneFilter] = useState('');
  const [sceneGroup, setSceneGroup] = useState('Tất cả');
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);

  const report = useMemo(() => validateDramaScript(script, music), [script, music]);

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: true, vieneuPrefix: 'vieneu:' }),
    [voices, clones]
  );

  const sceneGroups = useMemo(
    () => ['Tất cả', ...Array.from(new Set(DRAMA_SCENES.map((s) => s.group)))],
    []
  );

  const filteredScenes = DRAMA_SCENES.filter(
    (sc) =>
      (sceneGroup === 'Tất cả' || sc.group === sceneGroup) &&
      (!sceneFilter ||
        sc.label.toLowerCase().includes(sceneFilter.toLowerCase()) ||
        sc.keyword.toLowerCase().includes(sceneFilter.toLowerCase()) ||
        sc.group.toLowerCase().includes(sceneFilter.toLowerCase()))
  );

  const handleCopyPrompt = () => {
    const prompt = buildExternalAIPrompt({ engine: 'kich_tinh', musicList });
    navigator.clipboard.writeText(prompt);
    message.success(`Đã chép Prompt kèm đủ 62 nhân vật, ${DRAMA_SCENES.length} bối cảnh nhiều góc & 14 nhạc nền!`);
  };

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
          nhac: music,
          nhac_vol: musicVol,
          khung: aspect,
          voice_engine: voice.startsWith('edge:') ? 'edge' : 'vieneu',
          voice,
          toc_do: speed,
          show_brand: showBrand,
          look: studioStyle.look,
          transition: studioStyle.transition,
          sub_style: studioStyle.subStyle,
          studio_fx: studioStyle.studioFx,
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng Phim Kịch Tính #${res.id}`);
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

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={15}>
          <Card
            title="Biên kịch Phim Kịch Tính"
            extra={<Tag color="magenta">12 chủ đề · 62 nhân vật</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder="Chọn 1 trong 12 kịch bản"
                style={{ width: 240 }}
                showSearch
                optionFilterProp="label"
                onChange={(id) => {
                  const t = DRAMA_TEMPLATES.find((x) => x.id === id);
                  if (t) {
                    setScript(t.script);
                    if (t.music) setMusic(t.music);
                    message.success(`Đã nạp kịch bản: ${t.name}`);
                  }
                }}
                options={DRAMA_TEMPLATES.map((t) => ({ value: t.id, label: `[${t.category}] ${t.name}` }))}
              />
              <Button icon={<CopyOutlined />} onClick={handleCopyPrompt}>
                Chép Prompt AI ngoài
              </Button>
              <Button type="primary" icon={<ThunderboltOutlined />} onClick={() => setAiModal(true)}>
                Đạo diễn AI
              </Button>
              <Button icon={<TeamOutlined />} onClick={() => setCharDrawer(true)}>
                62 Nhân vật
              </Button>
              <Button icon={<PictureOutlined />} onClick={() => setSceneDrawer(true)}>
                {DRAMA_SCENES.length} Bối cảnh
              </Button>
            </div>
            <Input.TextArea
              className="script-editor"
              value={script}
              onChange={(e) => setScript(e.target.value)}
              autoSize={{ minRows: 20, maxRows: 30 }}
            />
          </Card>
        </Col>
        <Col xs={24} lg={9}>
          <Space direction="vertical" size={16} style={{ width: '100%' }}>
            <Card
              size="small"
              title={
                <Space>
                  {report.ok ? (
                    <CheckCircleOutlined style={{ color: '#22c55e' }} />
                  ) : (
                    <WarningOutlined style={{ color: '#ef4444' }} />
                  )}
                  <span>Kiểm tra chuẩn kịch bản</span>
                </Space>
              }
              extra={
                <Tag color={report.ok ? 'success' : 'error'} style={{ margin: 0 }}>
                  {report.ok ? 'Đạt chuẩn' : 'Cần sửa'}
                </Tag>
              }
            >
              <Space direction="vertical" size={8} style={{ width: '100%' }}>
                <Space size={[6, 6]} wrap>
                  {report.summary.map((s) => (
                    <Tag key={s} color={report.ok ? 'success' : 'error'} style={{ margin: 0, fontSize: 11 }}>
                      {s}
                    </Tag>
                  ))}
                </Space>
                {report.errors.map((e, i) => (
                  <Alert key={i} type="error" showIcon message={e} style={{ padding: '6px 10px', fontSize: 12 }} />
                ))}
                {report.warnings.map((w, i) => (
                  <Alert key={i} type="warning" showIcon message={w} style={{ padding: '6px 10px', fontSize: 12 }} />
                ))}
                {report.matchedScenes && report.matchedScenes.length > 0 && (
                  <div style={{ fontSize: 12 }}>
                    <Typography.Text strong>Bối cảnh sẽ dựng: </Typography.Text>
                    <Space wrap size={[4, 4]} style={{ marginTop: 4 }}>
                      {report.matchedScenes.map((ms, i) => (
                        <Tag key={i} color={ms.resolved ? 'blue' : 'red'} style={{ margin: 0 }}>
                          {ms.raw} → {ms.resolved || 'KHÔNG KHỚP'}
                        </Tag>
                      ))}
                    </Space>
                  </div>
                )}
                {report.matchedRoles && report.matchedRoles.length > 0 && (
                  <div style={{ fontSize: 12 }}>
                    <Typography.Text strong>Nhân vật khớp: </Typography.Text>
                    <Space wrap size={[4, 4]} style={{ marginTop: 4 }}>
                      {report.matchedRoles.map((mr, i) => (
                        <Tag key={i} color={mr.resolved ? 'purple' : 'red'} style={{ margin: 0 }}>
                          {mr.alias}: {mr.resolved || 'CHƯA CÓ'}
                        </Tag>
                      ))}
                    </Space>
                  </div>
                )}
              </Space>
            </Card>

            <Card title="Thiết lập dựng phim">
              <Form layout="vertical">
                <Form.Item label="Khung hình xuất">
                  <Select
                    value={aspect}
                    onChange={setAspect}
                    options={[
                      { value: 'doc', label: 'Dọc 9:16 (TikTok / Shorts)' },
                      { value: 'ngang', label: 'Ngang 16:9 (YouTube)' },
                      { value: 'ca', label: 'Cả hai bản dọc & ngang' },
                    ]}
                  />
                </Form.Item>
                <Form.Item label={`Nhạc nền (${musicOptions.length} lựa chọn)`}>
                  <Select value={music} onChange={setMusic} options={musicOptions} showSearch optionFilterProp="label" />
                </Form.Item>
                <Form.Item label="Giọng đọc (27+ giọng)">
                  <Select
                    value={voice}
                    onChange={setVoice}
                    options={voiceOptions}
                    showSearch
                    optionFilterProp="label"
                    popupMatchSelectWidth={false}
                  />
                </Form.Item>
                <Form.Item label="Nhịp đọc">
                  <Select
                    value={speed}
                    onChange={setSpeed}
                    options={[
                      { value: 0.92, label: 'Chậm kịch tính (0.92×)' },
                      { value: 1.0, label: 'Tự nhiên như người nói chuyện (1.0×)' },
                      { value: 1.08, label: 'Dồn dập năng động (1.08×)' },
                      { value: 1.15, label: 'Rất nhanh / Kịch tính cao (1.15×)' },
                    ]}
                  />
                </Form.Item>
                <Form.Item extra="Tắt nếu muốn ẩn thẻ tiêu đề phim nổi ở phía trên khung hình.">
                  <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                    <Typography.Text strong>Hiện thẻ tiêu đề / kênh trên video</Typography.Text>
                    <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
                  </Space>
                </Form.Item>
                <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
                  <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
                </Form.Item>
                <VideoPaintEffectsPanel value={studioStyle} onChange={setStudioStyle} />
                <Button type="primary" size="large" block icon={<RocketOutlined />} loading={submitting} onClick={handleRender}>
                  Kết xuất Phim Kịch Tính MP4
                </Button>
              </Form>
              <Card size="small" style={{ marginTop: 16 }} title="Ghi chú kịch bản nhanh">
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                  • Khai báo vai: <code>VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin</code>
                  <br />• Phụ kiện riêng: <code>VAI: An = Kỹ sư AI (tai nghe, kính đen, khăn)</code>
                  <br />• Đổi cảnh: <code>CẢNH: khoang máy bay</code> / <code>CẢNH: tòa án</code>
                  <br />• Biểu cảm: <code>(cười) (lạnh) (giận) (sốc) (khóc) (lo) (vênh)</code>
                  <br />• Cử chỉ: <code>chỉ tay, khoanh tay, chống nạnh, ôm đầu, quỳ, cúi chào</code>
                </Typography.Text>
              </Card>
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

      <Drawer title="Kho 62 nhân vật (bấm để chèn thoại)" open={charDrawer} onClose={() => setCharDrawer(false)} width={460}>
        <Space direction="vertical" size={14} style={{ width: '100%' }}>
          {DRAMA_CHARACTERS.map((grp) => (
            <div key={grp.group}>
              <Typography.Text strong style={{ display: 'block', marginBottom: 8 }}>{grp.group}</Typography.Text>
              <Space wrap>
                {grp.items.map((ch) => (
                  <Tag
                    key={ch.id}
                    color="blue"
                    style={{ cursor: 'pointer', padding: '4px 10px' }}
                    onClick={() => {
                      setScript((s) => `${s}\n${ch.label} (cười): ...\n`);
                      message.success(`Đã chèn thoại ${ch.label}`);
                    }}
                  >
                    {ch.label}
                  </Tag>
                ))}
              </Space>
            </div>
          ))}
        </Space>
      </Drawer>

      <Drawer title={`Kho ${DRAMA_SCENES.length} bối cảnh nhiều góc quay`} open={sceneDrawer} onClose={() => setSceneDrawer(false)} width={480}>
        <Space direction="vertical" size={10} style={{ width: '100%' }}>
          <Input
            allowClear
            placeholder="Tìm bối cảnh (vd: văn phòng đêm, phòng họp kính, xe hơi, thẩm vấn...)"
            value={sceneFilter}
            onChange={(e) => setSceneFilter(e.target.value)}
          />
          <Space size={[6, 6]} wrap>
            {sceneGroups.map((grp) => (
              <Tag.CheckableTag
                key={grp}
                checked={sceneGroup === grp}
                onChange={() => setSceneGroup(grp)}
                style={{ border: '1px solid rgba(148,163,184,.35)', borderRadius: 6, padding: '2px 8px', margin: 0 }}
              >
                {grp}
              </Tag.CheckableTag>
            ))}
          </Space>
          {filteredScenes.map((sc) => (
            <Card size="small" key={sc.id}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <div>
                  <Typography.Text strong>{sc.label}</Typography.Text>
                  <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12 }}>
                    {sc.group} · <code>CẢNH: {sc.keyword}</code>
                  </Typography.Text>
                </div>
                <Button
                  size="small"
                  onClick={() => {
                    setScript((s) => `${s}\n\nCẢNH: ${sc.keyword}\n`);
                    setSceneDrawer(false);
                    message.success(`Đã chèn bối cảnh: ${sc.label}`);
                  }}
                >
                  Chèn
                </Button>
              </Space>
            </Card>
          ))}
        </Space>
      </Drawer>
    </Space>
  );
};
