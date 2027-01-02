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
  ScissorOutlined,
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
  PAPERCUT_BACKDROP_PAPER_COUNT,
  PAPERCUT_BACKDROPS,
  PAPERCUT_CHAR_STATE_COUNT,
  PAPERCUT_CHARACTERS,
  PAPERCUT_COUNTERS,
  PAPERCUT_EXPRESSIONS,
  PAPERCUT_INSERT_RIBBON_COUNT,
  PAPERCUT_INSERTS,
  PAPERCUT_METAPHOR_ICONS,
  PAPERCUT_PAPER_GRADES,
  PAPERCUT_POSES,
  PAPERCUT_RIBBON_STYLES,
  PAPERCUT_TEMPLATES,
  PAPERCUT_TOTAL_COMBINATIONS,
  PAPERCUT_TRANSITIONS,
} from '../data/papercutCatalog';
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

function countScenes(script: string): number {
  return (script || '').split(/\r?\n/).filter((l) => /^\s*CẢNH\s*:/i.test(l)).length;
}

function extractTitle(script: string): string {
  const m = (script || '').match(/^\s*(?:TIÊU\s*ĐỀ|TÊN)\s*:\s*(.+)$/im);
  return m ? m[1].trim() : 'Video Cắt Giấy Studio';
}

export const PaperCutStudio: React.FC<Props> = ({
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
  const defaultTpl = PAPERCUT_TEMPLATES[0];
  const [script, setScript] = useState(defaultTpl.script);
  const [counterId, setCounterId] = useState(defaultTpl.counter);
  const [gradeId, setGradeId] = useState(defaultTpl.grade);
  const [transition, setTransition] = useState<string>('auto');
  const [khung, setKhung] = useState<'doc' | 'ngang'>('doc');
  const [music, setMusic] = useState(defaultTpl.music || 'hai_huoc');
  const [musicVol, setMusicVol] = useState(42);
  const [voice, setVoice] = useState('vina:auto');
  const [voiceStyle, setVoiceStyle] = useState<VoiceStyleId>('storyteller_pro');
  const [speed, setSpeed] = useState(1.08);
  const [strictVoiceLock, setStrictVoiceLock] = useState(true);
  const [showBrand, setShowBrand] = useState(true);
  const [brand, setBrand] = useState(me?.studioName || 'STUDIO PRO');
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const [submitting, setSubmitting] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [qSearch, setQSearch] = useState('');
  const [aiModal, setAiModal] = useState(false);
  const [promptModal, setPromptModal] = useState(false);
  const taRef = useRef<any>(null);

  const sceneCount = useMemo(() => countScenes(script), [script]);

  const musicOptions = useMemo(() => {
    const src = musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK;
    return src.map((m) => ({ value: m.key, label: m.ten || m.key }));
  }, [musicList]);

  const voiceOptions = useMemo(
    () => buildVoiceSelectOptions(voices, clones, { multiRole: true }),
    [voices, clones]
  );

  const handleWatermarkChange = (next: WatermarkSelection) => {
    setWatermark(next);
    saveWatermarkPrefs(next);
  };

  const insertAtCursor = (snippet: string) => {
    const el: HTMLTextAreaElement | undefined = taRef.current?.resizableTextArea?.textArea;
    if (!el) {
      setScript((prev) => `${prev.trimEnd()}\n${snippet}`);
      return;
    }
    const start = el.selectionStart ?? script.length;
    const end = el.selectionEnd ?? script.length;
    setScript(script.slice(0, start) + snippet + script.slice(end));
  };

  const randomizeVisualStyle = () => {
    const bgIds = PAPERCUT_BACKDROPS.map((b) => b.id);
    const ribIds = PAPERCUT_RIBBON_STYLES.map((r) => r.id);
    const framings = ['hero_center', 'left_spotlight', 'right_spotlight', 'closeup_dramatic', 'tilted_zine', 'bottom_peek'];
    const cams = ['ken_in', 'ken_out', 'pan_left', 'pan_right', 'punch_zoom', 'gentle_float'];
    const desks = ['full_counter', 'low_ledge', 'floating_collage', 'spotlight_no_desk'];
    const trans = ['paper_rip', 'paper_rip_diag', 'page_curl', 'paper_drop', 'paper_slide', 'zoom_rip'];
    const pick = <T,>(arr: T[], avoid?: T): T => {
      const pool = avoid ? arr.filter((x) => x !== avoid) : arr;
      return pool[Math.floor(Math.random() * pool.length)] ?? arr[0];
    };
    let prevBg = '';
    let prevRib = '';
    let prevTr = '';
    const updated = (script || '').split(/\r?\n/).map((line) => {
      if (!/^\s*CẢNH\s*:/i.test(line)) return line;
      const body = line.replace(/^\s*CẢNH\s*:\s*/i, '');
      const segs = body.split('|').map((s) => s.trim()).filter(Boolean);
      const nextBg = pick(bgIds, prevBg); prevBg = nextBg;
      const nextRib = pick(ribIds, prevRib); prevRib = nextRib;
      const nextTr = pick(trans, prevTr); prevTr = nextTr;
      const nextFr = pick(framings);
      const nextCam = pick(cams);
      const nextDesk = pick(desks);
      const kept = segs.slice(1).filter((s) => !/^(?:mau_nhan|bo_cuc|goc_may|ban|chuyen)\s*:/i.test(s));
      const hasBigProp = kept.some((s) => /^dao_cu\s*:\s*(?!none)/i.test(s));
      const finalDesk = hasBigProp && nextDesk === 'full_counter' ? 'low_ledge' : nextDesk;
      return `CẢNH: ${nextBg} | ${[...kept, `mau_nhan: ${nextRib}`, `bo_cuc: ${nextFr}`, `goc_may: ${nextCam}`, `ban: ${finalDesk}`, `chuyen: ${nextTr}`].join(' | ')}`;
    }).join('\n');
    setScript(updated);
    setGradeId(pick(PAPERCUT_PAPER_GRADES.map((g) => g.id), gradeId));
    setCounterId(pick(PAPERCUT_COUNTERS.map((c) => c.id), counterId));
    message.success('Đã biến hóa bối cảnh, màu nhãn, bố cục, góc máy & chuyển cảnh mới cho toàn bộ kịch bản!');
  };

  const applyTemplate = (tplId: string) => {
    const tpl = PAPERCUT_TEMPLATES.find((t) => t.id === tplId);
    if (!tpl) return;
    setScript(tpl.script);
    setCounterId(tpl.counter);
    setGradeId(tpl.grade);
    setMusic(tpl.music);
    message.success(`Đã nạp kịch bản mẫu: ${tpl.title}`);
  };

  const filteredBackdrops = useMemo(() => {
    const q = qSearch.trim().toLowerCase();
    if (!q) return PAPERCUT_BACKDROPS;
    return PAPERCUT_BACKDROPS.filter(
      (b) =>
        b.label.toLowerCase().includes(q) ||
        b.id.toLowerCase().includes(q) ||
        b.category.toLowerCase().includes(q)
    );
  }, [qSearch]);

  const filteredChars = useMemo(() => {
    const q = qSearch.trim().toLowerCase();
    if (!q) return PAPERCUT_CHARACTERS;
    return PAPERCUT_CHARACTERS.filter(
      (c) => c.label.toLowerCase().includes(q) || c.id.toLowerCase().includes(q)
    );
  }, [qSearch]);

  const handleSubmit = async () => {
    if (script.trim().length < 20) {
      message.warning('Kịch bản Cắt Giấy quá ngắn (tối thiểu 20 ký tự).');
      return;
    }
    setSubmitting(true);
    try {
      const res = await apiFetch<{ ok: boolean; id: string }>('/api/cg/tao', {
        method: 'POST',
        body: JSON.stringify({
          script,
          title: extractTitle(script),
          khung,
          counter_id: counterId,
          grade_id: gradeId,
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
        onJobStarted(res.id);
        message.success(`Đã gửi lệnh dựng Cắt Giấy #${res.id}!`);
      }
    } catch (err: any) {
      message.error(err?.message || 'Không thể gửi lệnh dựng Cắt Giấy.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={15} xl={16}>
          <Space direction="vertical" size={16} style={{ width: '100%' }}>
            {activeJob && (
              <JobProgressCard
                engine="cat_giay"
                jobId={activeJob}
                onReset={onJobReset}
                onDone={onVideoCreated}
              />
            )}

            <Card
              title={
                <Space wrap size={8}>
                  <ScissorOutlined style={{ color: '#e05a47' }} />
                  <span>Biên kịch Cắt Giấy Studio</span>
                  <Tag color="volcano">{sceneCount} cảnh</Tag>
                  <Tag color="gold">{PAPERCUT_TOTAL_COMBINATIONS.toLocaleString('vi-VN')}+ tổ hợp</Tag>
                </Space>
              }
              extra={
                <Space wrap size={8}>
                  <Button
                    icon={<AppstoreOutlined />}
                    onClick={() => setDrawerOpen(true)}
                  >
                    Kho {PAPERCUT_TOTAL_COMBINATIONS.toLocaleString('vi-VN')}+ Tổ hợp
                  </Button>
                  <Button icon={<CopyOutlined />} onClick={() => setPromptModal(true)}>
                    Chép Prompt AI ngoài
                  </Button>
                  <Dropdown
                    menu={{
                      items: [
                        {
                          key: 'ai',
                          icon: <BulbOutlined />,
                          label: 'Đạo diễn AI (tự viết kịch bản)',
                          onClick: () => setAiModal(true),
                        },
                      ],
                    }}
                  >
                    <Button icon={<MoreOutlined />} />
                  </Dropdown>
                </Space>
              }
            >
              <Space direction="vertical" size={12} style={{ width: '100%' }}>
                <Space wrap size={8}>
                  <Select
                    style={{ minWidth: 280 }}
                    value={undefined}
                    placeholder={`Chọn 1 trong ${PAPERCUT_TEMPLATES.length} kịch bản mẫu...`}
                    onChange={applyTemplate}
                    options={PAPERCUT_TEMPLATES.map((t) => ({ value: t.id, label: t.title }))}
                  />
                  <Button
                    size="small"
                    type="dashed"
                    icon={<ThunderboltOutlined />}
                    onClick={randomizeVisualStyle}
                  >
                    Đổi bố cục sáng tạo
                  </Button>
                  <Button
                    size="small"
                    icon={<PlusOutlined />}
                    onClick={() =>
                      insertAtCursor(
                        '\n\nCẢNH: | nhan: ĐIỂM NHẤN MỚI! | chuyen: auto | dao_cu: none\nBình: Câu thoại ngắn gọn, cuốn hút!\n'
                      )
                    }
                  >
                    Thêm cảnh
                  </Button>
                  <Dropdown
                    menu={{
                      items: [
                        { key: 'news', label: 'Báo in & Con dấu đỏ', onClick: () => insertAtCursor('\n\nCẢNH: xam_giay_bao | nhan: HỒ SƠ THỰC TẾ | ban: spotlight_no_desk | dao_cu: newspaper_clip | noi_dung: TIÊU ĐỀ BÁO CHÍ GÂY SỐC; SỰ THẬT\nKỂ: Nhìn kỹ mới thấy sự thật khác hẳn!\n') },
                        { key: 'sticky', label: 'Bảng ghim giấy nhớ', onClick: () => insertAtCursor('\n\nCẢNH: vang_phat_hien | nhan: 3 ĐIỂM CHÍNH | ban: floating_collage | dao_cu: sticky_board | noi_dung: Ý chính 1; Ý chính 2; Áp dụng ngay\nKỂ: Ghim lại ba ý này để khỏi quên nhé.\n') },
                        { key: 'ba', label: 'So sánh Trước / Sau', onClick: () => insertAtCursor('\n\nCẢNH: xanh_ngoc_diu | nhan: KHÁC BIỆT RÕ RỆT | ban: floating_collage | dao_cu: before_after | noi_dung: Làm tay 3 tiếng; Tự động 5 phút\nKỂ: Đổi cách làm là nhẹ hơn hẳn.\n') },
                        { key: 'bar', label: 'Biểu đồ cột vẽ mực', onClick: () => insertAtCursor('\n\nCẢNH: xanh_mang_xa_hoi | nhan: CON SỐ BIẾT NÓI | ban: low_ledge | dao_cu: bar_chart | noi_dung: Cũ: 20; Thử: 45; Mới: 85; Tối ưu: 120\nKỂ: Dữ liệu nói lên tất cả.\n') },
                        { key: 'tl', label: 'Lộ trình dấu sáp', onClick: () => insertAtCursor('\n\nCẢNH: xanh_giai_phap | nhan: LỘ TRÌNH 4 BƯỚC | ban: low_ledge | dao_cu: timeline_steps | noi_dung: Khởi động; Thử nghiệm; Tối ưu; Bứt phá\nKỂ: Cứ đi từng bước chắc chắn.\n') },
                        { key: 'bill', label: 'Cuộn hóa đơn giấy xé', onClick: () => insertAtCursor('\n\nCẢNH: quan_ca_phe | nhan: TỜ HÓA ĐƠN | ban: low_ledge | dao_cu: receipt_bill | noi_dung: Trà sữa = 45K; Ăn vặt = 60K; TỔNG = 105K\nKỂ: Nhìn hóa đơn mới thấy bất ngờ.\n') },
                        { key: 'pol', label: 'Ảnh Polaroid dán keo', onClick: () => insertAtCursor('\n\nCẢNH: tim_bi_an | nhan: KHOẢNH KHẮC ĐÁNG NHỚ | ban: floating_collage | dao_cu: polaroid_collage | noi_dung: Bối cảnh; Bước ngoặt; Thành quả\nKỂ: Ba tấm ảnh tóm gọn cả hành trình.\n') },
                        { key: 'chk', label: 'Bảng kẹp Checklist', onClick: () => insertAtCursor('\n\nCẢNH: phong_kham | nhan: KIỂM TRA NHANH | ban: low_ledge | dao_cu: checklist_pad | noi_dung: x Bỏ qua dữ liệu; Ghi chép rõ ràng; Làm đều mỗi ngày\nKỂ: Gạch đỏ chỗ sai, tích xanh chỗ đúng.\n') },
                        { type: 'divider' as const },
                        { key: 'soc', label: 'Bài đăng MXH', onClick: () => insertAtCursor('\n\nCẢNH: xanh_mang_xa_hoi | nhan: BÀI ĐĂNG GÂY SỐT | ban: low_ledge | dao_cu: social_post | noi_dung: TÊN KÊNH; CHỦ ĐỀ HOT!; 512; 0->200 NGƯỜI\nKỂ: Nhìn con số nhảy lên mới bất ngờ.\n') },
                        { key: 'card', label: 'Danh thiếp khoanh đỏ', onClick: () => insertAtCursor('\n\nCẢNH: dem_tri_tue | nhan: ĐIỂM CẦN CHÚ Ý | ban: low_ledge | dao_cu: business_card | noi_dung: TÊN; DỊCH VỤ; 0900 123 456; CHI TIẾT QUAN TRỌNG\nChú (giai_thich, cam_but_do): Khoanh đỏ một phát là thấy ngay!\n') },
                        { key: 'deb', label: 'Tranh luận chia đôi', onClick: () => insertAtCursor('\n\nCẢNH: do_khung_hoang | nhan: BẠN CHỌN BÊN NÀO? | ban: low_ledge | doi: Bình | dao_cu: split_debate | noi_dung: PHƯƠNG ÁN A?; PHƯƠNG ÁN B?\nKỂ: Để lại bình luận của bạn nhé!\n') },
                      ],
                    }}
                  >
                    <Button size="small" icon={<AppstoreOutlined />}>
                      + Đạo cụ sáng tạo ({PAPERCUT_INSERTS.length})
                    </Button>
                  </Dropdown>
                </Space>

                <VoiceTagToolbar onInsert={(tag) => insertAtCursor(` ${tag} `)} />

                <Input.TextArea
                  ref={taRef}
                  value={script}
                  onChange={(e) => setScript(e.target.value)}
                  autoSize={{ minRows: 18, maxRows: 34 }}
                  style={{ fontFamily: 'ui-monospace, SFMono-Regular, Menlo, monospace', fontSize: 13 }}
                  placeholder="Nhập kịch bản Cắt Giấy Studio..."
                />
              </Space>
            </Card>
          </Space>
        </Col>

        <Col xs={24} lg={9} xl={8}>
          <Card title="Thiết lập Cắt Giấy Studio">
            <Form layout="vertical" size="middle">
              <Button
                type="primary"
                size="large"
                block
                icon={<RocketOutlined />}
                loading={submitting}
                onClick={handleSubmit}
                style={{ marginBottom: 16, height: 46, fontWeight: 700 }}
              >
                Tạo Video Cắt Giấy
              </Button>

              <Row gutter={12}>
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
                      options={PAPERCUT_TRANSITIONS.map((t) => ({ value: t.id, label: t.label }))}
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item label={`Bàn quầy gỗ tiền cảnh (${PAPERCUT_COUNTERS.length} mẫu)`}>
                <Select
                  value={counterId}
                  onChange={setCounterId}
                  options={PAPERCUT_COUNTERS.map((c) => ({ value: c.id, label: c.label }))}
                  showSearch
                  optionFilterProp="label"
                />
              </Form.Item>

              <Form.Item label={`Màu giấy in vintage (${PAPERCUT_PAPER_GRADES.length} lớp)`}>
                <Select
                  value={gradeId}
                  onChange={setGradeId}
                  options={PAPERCUT_PAPER_GRADES.map((g) => ({ value: g.id, label: g.label }))}
                />
              </Form.Item>

              <Divider style={{ margin: '10px 0 14px' }} />

              <Form.Item label="Giọng đọc (đa vai tự động)">
                <Select
                  value={voice}
                  onChange={setVoice}
                  options={voiceOptions}
                  showSearch
                  optionFilterProp="label"
                />
              </Form.Item>

              <Row gutter={12}>
                <Col span={12}>
                  <Form.Item label="Phong cách đọc">
                    <Select
                      value={voiceStyle}
                      onChange={setVoiceStyle}
                      options={VOICE_STYLE_OPTIONS}
                      popupMatchSelectWidth={false}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Tốc độ đọc">
                    <Select
                      value={speed}
                      onChange={(v) => setSpeed(Number(v))}
                      options={VOICE_SPEED_OPTIONS}
                      popupMatchSelectWidth={false}
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item label="Nhạc nền">
                <Select
                  value={music}
                  onChange={setMusic}
                  options={musicOptions}
                  showSearch
                  optionFilterProp="label"
                />
              </Form.Item>

              <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
                <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
              </Form.Item>

              <Form.Item style={{ marginBottom: 10 }}>
                <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Typography.Text strong>Khóa đồng nhất giọng tuyệt đối</Typography.Text>
                  <Switch checked={strictVoiceLock} onChange={setStrictVoiceLock} checkedChildren="Bật" unCheckedChildren="Tắt" />
                </Space>
              </Form.Item>

              <Divider style={{ margin: '10px 0 14px' }} />

              <WatermarkSelector
                value={watermark}
                onChange={handleWatermarkChange}
                onOpenSettings={onOpenSettings}
              />

              <Form.Item style={{ marginTop: 12, marginBottom: showBrand ? 8 : 0 }}>
                <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                  <Typography.Text strong>Hiện nhãn thương hiệu nhỏ</Typography.Text>
                  <Switch checked={showBrand} onChange={setShowBrand} checkedChildren="Hiện" unCheckedChildren="Ẩn" />
                </Space>
              </Form.Item>
              {showBrand && (
                <Form.Item style={{ marginBottom: 0 }}>
                  <Input
                    value={brand}
                    onChange={(e) => setBrand(e.target.value)}
                    maxLength={42}
                    placeholder="Tên kênh hiển thị góc trên trái"
                  />
                </Form.Item>
              )}
            </Form>
          </Card>
        </Col>
      </Row>

      {/* Searchable 4-tab Component Drawer */}
      <Drawer
        title={`Kho ${PAPERCUT_TOTAL_COMBINATIONS.toLocaleString('vi-VN')}+ Tổ hợp Cắt Giấy`}
        open={drawerOpen}
        onClose={() => setDrawerOpen(false)}
        width={680}
      >
        <Input
          prefix={<SearchOutlined />}
          placeholder="Tìm bối cảnh, nhân vật, đạo cụ..."
          value={qSearch}
          onChange={(e) => setQSearch(e.target.value)}
          allowClear
          style={{ marginBottom: 14 }}
        />
        <Tabs
          items={[
            {
              key: 'bg',
              label: `Bối cảnh & Giấy (${PAPERCUT_BACKDROP_PAPER_COUNT})`,
              children: (
                <List
                  dataSource={filteredBackdrops}
                  locale={{ emptyText: <Empty description="Không tìm thấy bối cảnh" /> }}
                  renderItem={(item) => (
                    <List.Item
                      actions={[
                        <Button
                          key="add"
                          size="small"
                          type="primary"
                          onClick={() => {
                            insertAtCursor(`\n\nCẢNH: ${item.id} | nhan: TIÊU ĐỀ MỚI | mau_nhan: do\n`);
                            setDrawerOpen(false);
                            message.success(`Đã chèn bối cảnh: ${item.label}`);
                          }}
                        >
                          Chèn cảnh
                        </Button>,
                      ]}
                    >
                      <List.Item.Meta
                        title={
                          <Space>
                            <Typography.Text strong>{item.label}</Typography.Text>
                            <Tag color={item.kind === 'interior' ? 'blue' : 'gold'}>
                              {item.kind === 'interior' ? 'Nội thất vẽ mực' : 'Tia nắng / Bảng đen'}
                            </Tag>
                          </Space>
                        }
                        description={
                          <Space size={6} wrap>
                            <code>{item.id}</code>
                            <Typography.Text type="secondary">· {item.category}</Typography.Text>
                            {item.palette.slice(0, 3).map((hex) => (
                              <span
                                key={hex}
                                style={{
                                  display: 'inline-block',
                                  width: 14,
                                  height: 14,
                                  borderRadius: 4,
                                  background: hex,
                                  border: '1px solid rgba(0,0,0,0.2)',
                                }}
                              />
                            ))}
                          </Space>
                        }
                      />
                    </List.Item>
                  )}
                />
              ),
            },
            {
              key: 'char',
              label: `Nhân vật (${PAPERCUT_CHAR_STATE_COUNT.toLocaleString('vi-VN')} trạng thái)`,
              children: (
                <Space direction="vertical" size={12} style={{ width: '100%' }}>
                  <Space wrap size={6}>
                    <Typography.Text type="secondary">Cảm xúc:</Typography.Text>
                    {PAPERCUT_EXPRESSIONS.map((ex) => (
                      <Tag key={ex.id}>{ex.id}</Tag>
                    ))}
                  </Space>
                  <Space wrap size={6}>
                    <Typography.Text type="secondary">Tư thế:</Typography.Text>
                    {PAPERCUT_POSES.map((p) => (
                      <Tag color="geekblue" key={p.id}>{p.id}</Tag>
                    ))}
                  </Space>
                  <List
                    dataSource={filteredChars}
                    renderItem={(ch) => (
                      <List.Item
                        actions={[
                          <Button
                            key="add"
                            size="small"
                            onClick={() => {
                              insertAtCursor(`\n${ch.id} (vui, chi_tay): Lời thoại ở đây!\n`);
                              setDrawerOpen(false);
                            }}
                          >
                            Chèn thoại
                          </Button>,
                        ]}
                      >
                        <List.Item.Meta
                          title={ch.label}
                          description={
                            <Space size={8}>
                              <code>{ch.id}</code>
                              <Tag>{ch.gender === 'f' ? 'Nữ' : 'Nam'}</Tag>
                              <Tag color="orange">{ch.outfit}</Tag>
                            </Space>
                          }
                        />
                      </List.Item>
                    )}
                  />
                </Space>
              ),
            },
            {
              key: 'inserts',
              label: `Đạo cụ & Băng rôn (${PAPERCUT_INSERT_RIBBON_COUNT})`,
              children: (
                <Space direction="vertical" size={12} style={{ width: '100%' }}>
                  <Space wrap size={6}>
                    <Typography.Text type="secondary">Màu băng rôn:</Typography.Text>
                    {PAPERCUT_RIBBON_STYLES.map((rb) => (
                      <Tag key={rb.id} color={rb.bg} style={{ color: rb.fg }}>
                        {rb.id}
                      </Tag>
                    ))}
                  </Space>
                  <Space wrap size={6}>
                    <Typography.Text type="secondary">Icon ẩn dụ:</Typography.Text>
                    {PAPERCUT_METAPHOR_ICONS.map((ic) => (
                      <Tag key={ic.id}>{ic.id}</Tag>
                    ))}
                  </Space>
                  <List
                    dataSource={PAPERCUT_INSERTS}
                    renderItem={(ins) => (
                      <List.Item
                        actions={[
                          <Button
                            key="add"
                            size="small"
                            type="primary"
                            onClick={() => {
                              insertAtCursor(`\n\nCẢNH: nang_am | nhan: TIÊU ĐỀ | mau_nhan: do | ${ins.snippet}\nKỂ: Lời dẫn minh họa.\n`);
                              setDrawerOpen(false);
                            }}
                          >
                            Chèn mẫu
                          </Button>,
                        ]}
                      >
                        <List.Item.Meta
                          title={ins.label}
                          description={
                            <>
                              <div>{ins.desc}</div>
                              <code>{ins.snippet}</code>
                            </>
                          }
                        />
                      </List.Item>
                    )}
                  />
                </Space>
              ),
            },
            {
              key: 'counters',
              label: `Bàn Quầy Gỗ (${PAPERCUT_COUNTERS.length})`,
              children: (
                <List
                  dataSource={PAPERCUT_COUNTERS}
                  renderItem={(ctr) => (
                    <List.Item
                      actions={[
                        <Button
                          key="use"
                          size="small"
                          onClick={() => {
                            setCounterId(ctr.id);
                            setDrawerOpen(false);
                            message.success(`Đã chọn bàn quầy: ${ctr.label}`);
                          }}
                        >
                          Dùng ngay
                        </Button>,
                      ]}
                    >
                      <List.Item.Meta
                        title={ctr.label}
                        description={<code>{ctr.id}</code>}
                      />
                    </List.Item>
                  )}
                />
              ),
            },
          ]}
        />
      </Drawer>

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="cat_giay"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
          if (res.recommendedVoice && !voice) setVoice(res.recommendedVoice);
          message.success(`Đạo diễn AI đã viết xong: ${res.title || 'Kịch bản mới'}`);
        }}
        onOpenSettings={onOpenSettings}
      />

      <ExternalPromptModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        engine="cat_giay"
        musicList={musicList}
        onApplyScript={(s) => {
          setScript(s);
          message.success('Đã nạp kịch bản Cắt Giấy từ AI ngoài!');
        }}
      />
    </div>
  );
};
