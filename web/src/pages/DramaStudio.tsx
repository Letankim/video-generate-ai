import React, { useMemo, useRef, useState } from 'react';
import { Alert, Button, Card, Col, Drawer, Form, Input, Modal, Row, Select, Slider, Space, Switch, Tag, Typography, message } from 'antd';
import { CheckCircleOutlined, CopyOutlined, PictureOutlined, RocketOutlined, TeamOutlined, ThunderboltOutlined, WarningOutlined } from '@ant-design/icons';
import { apiFetch, MeResponse, MusicTrack } from '../lib/api';
import {
  DRAMA_CHARACTERS,
  DRAMA_SCENES,
  DRAMA_TEMPLATES,
  DramaGenreKey,
  generateCreativeDramaScript,
  MUSIC_OPTIONS_FALLBACK,
} from '../data/templates';
import { validateDramaScript } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { buildVoiceSelectOptions } from '../lib/voiceCatalog';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { VideoPaintEffectsPanel } from '../components/VideoPaintEffectsPanel';
import { SceneBrowserDrawer } from '../components/SceneBrowserDrawer';
import { VoiceTagToolbar } from '../components/VoiceTagToolbar';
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
  const [voice, setVoice] = useState('vina:auto');
  const [speed, setSpeed] = useState(1.0);
  const [showBrand, setShowBrand] = useState(true);
  const [studioStyle, setStudioStyle] = useState<StudioStyleState>(DEFAULT_STUDIO_STYLE);
  const [aiModal, setAiModal] = useState(false);
  const [genOpen, setGenOpen] = useState(false);
  const [genGenre, setGenGenre] = useState<DramaGenreKey>('auto');
  const [genTopic, setGenTopic] = useState('');
  const [genTwist, setGenTwist] = useState<'auto' | 'undercover' | 'evidence' | 'betrayal' | 'comedy' | 'redemption'>('auto');
  const [aspect, setAspect] = useState<'doc' | 'ngang' | 'ca'>('doc');
  const [charDrawer, setCharDrawer] = useState(false);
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

  const totalRoles = useMemo(() => DRAMA_CHARACTERS.reduce((s, g) => s + g.items.length, 0), []);
  const hdSceneCount = useMemo(() => DRAMA_SCENES.filter((s) => s.illustrated).length, []);
  const report = useMemo(() => validateDramaScript(script, music), [script, music]);
  const estWords = useMemo(() => script.trim().split(/\s+/).filter(Boolean).length, [script]);
  const estSec = Math.max(10, Math.round(estWords / 4.2));

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: true, vieneuPrefix: 'vieneu:' }),
    [voices, clones]
  );

  const handleCopyPrompt = () => {
    const prompt = buildExternalAIPrompt({ engine: 'kich_tinh', musicList });
    navigator.clipboard.writeText(prompt);
    message.success(`Đã chép Prompt kèm đủ ${totalRoles} nhân vật, ${DRAMA_SCENES.length} bối cảnh & 14 nhạc nền!`);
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
          voice_engine: voice.startsWith('edge:') ? 'edge' : voice.startsWith('vina:') ? 'vina' : 'vieneu',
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
            extra={<Tag color="magenta">{DRAMA_TEMPLATES.length} chủ đề · {totalRoles} nhân vật · {hdSceneCount} tranh HD</Tag>}
          >
            <div className="studio-toolbar">
              <Select
                placeholder={`Chọn 1 trong ${DRAMA_TEMPLATES.length} kịch bản`}
                style={{ minWidth: 230, flex: '1 1 230px' }}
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
              <Button type="primary" icon={<ThunderboltOutlined />} onClick={() => setAiModal(true)}>
                Đạo diễn AI
              </Button>
              <Button icon={<ThunderboltOutlined />} onClick={() => setGenOpen(true)}>
                Sinh nhanh
              </Button>
            </div>
            <Space wrap size={[8, 8]} style={{ marginBottom: 10 }}>
              <Button size="small" icon={<CopyOutlined />} onClick={handleCopyPrompt}>
                Chép Prompt AI ngoài
              </Button>
              <Button size="small" icon={<TeamOutlined />} onClick={() => setCharDrawer(true)}>
                {totalRoles} Nhân vật
              </Button>
              <Button size="small" icon={<PictureOutlined />} onClick={() => setSceneDrawer(true)}>
                {DRAMA_SCENES.length} Bối cảnh ({hdSceneCount} HD)
              </Button>
            </Space>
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
                        <Tag key={i} color={ms.auto ? 'orange' : ms.resolved ? 'blue' : 'red'} style={{ margin: 0 }}>
                          {ms.raw} → {ms.resolved || 'KHÔNG KHỚP'}{ms.auto ? ' (tự khớp)' : ''}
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
                        <Tag key={i} color={mr.auto ? 'orange' : mr.resolved ? 'purple' : 'red'} style={{ margin: 0 }}>
                          {mr.alias}: {mr.resolved || 'CHƯA CÓ'}{mr.auto ? ' (tự khớp)' : ''}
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
                      { value: 'doc', label: 'Dọc 9:16 (Video dọc)' },
                      { value: 'ngang', label: 'Ngang 16:9 (Màn hình ngang)' },
                      { value: 'ca', label: 'Cả hai bản dọc & ngang' },
                    ]}
                  />
                </Form.Item>
                <Form.Item label={`Nhạc nền (${musicOptions.length} lựa chọn)`}>
                  <Select value={music} onChange={setMusic} options={musicOptions} showSearch optionFilterProp="label" />
                </Form.Item>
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
                <Button type="primary" size="large" block className="render-cta-btn" icon={<RocketOutlined />} loading={submitting} onClick={handleRender}>
                  Kết xuất Phim Kịch Tính MP4
                </Button>
              </Form>
              <Card size="small" style={{ marginTop: 16 }} title="Ghi chú kịch bản nhanh">
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                  • Khai báo vai: <code>VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin</code>
                  <br />• Phụ kiện riêng: <code>VAI: An = Kỹ sư AI (tai nghe, kính đen, khăn)</code>
                  <br />• Đổi cảnh: <code>CẢNH: khoang máy bay</code> / <code>CẢNH: tòa án</code>
                  <br />• Biểu cảm (15 sắc thái): <code>(cười) (lạnh) (giận) (sốc) (khóc) (lo) (vênh) (ấm áp)</code>
                  <br />• Biểu cảm kịch tính mới: <code>(cười đểu) (ám ảnh) (sợ hãi) (khinh bỉ) (đỏ mặt) (quyết tâm)</code>
                  <br />• Thẻ nội tuyến Vina-TTS: <code>[vui] [buồn] [giận] [ngạc nhiên] [dịu dàng] [bình thường] [nghỉ 0.5s]</code>
                  <br />• Cử chỉ mới: <code>bước tới, lùi lại, đập bàn, vỗ tay, nhảy lên, quay lưng, cười lớn, gật đầu, lắc đầu, nhún vai, lau nước mắt, chắp tay, bái lạy</code>
                  <br />• Đạo cụ cầm tay: <code>gọi điện, uống trà, nâng ly, đưa giấy, đưa tiền, cầm thuốc, cầm usb, cầm mic, cầm quạt</code>
                  <br />• Điện ảnh: <code>HÌNH: chén trà (ĐỘC)</code> · <code>THỜI GIAN: 2 giờ sau...</code> · <code>CẮT ĐÔI: A | B</code> · <code>* A tát B</code>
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

      <Drawer title={`Kho ${totalRoles} nhân vật (bấm để chèn thoại)`} open={charDrawer} onClose={() => setCharDrawer(false)} width={460}>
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

      <Modal
        title="Sinh kịch bản Phim Kịch Tính nhanh (không lặp)"
        open={genOpen}
        onCancel={() => setGenOpen(false)}
        onOk={() => {
          const out = generateCreativeDramaScript(genGenre, genTopic, genTwist);
          setScript(out);
          const m = out.match(/^NHẠC:\s*(\S+)/m);
          if (m) setMusic(m[1]);
          setGenOpen(false);
          message.success('Đã sinh kịch bản mới kèm cảnh cắt đôi, cận cảnh đạo cụ & cử chỉ động!');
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
            <Col span={12}>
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
            <Col span={12}>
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
