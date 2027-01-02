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
  const [transition, setTransition] = useState<'paper_rip' | 'paper_slide' | 'snap_cut'>('paper_rip');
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
                    placeholder="Chọn 1 trong 4 kịch bản mẫu..."
                    onChange={applyTemplate}
                    options={PAPERCUT_TEMPLATES.map((t) => ({ value: t.id, label: t.title }))}
                  />
                  <Button
                    size="small"
                    icon={<PlusOutlined />}
                    onClick={() =>
                      insertAtCursor(
                        '\n\nCẢNH: do_khung_hoang | nhan: ĐIỂM NHẤN MỚI! | mau_nhan: vang | chuyen: paper_rip | dao_cu: none\nBình (hoang_loan, om_dau): Câu thoại ngắn gọn, cuốn hút!\n'
                      )
                    }
                  >
                    Thêm cảnh
                  </Button>
                  <Button
                    size="small"
                    onClick={() =>
                      insertAtCursor(
                        '\n\nCẢNH: xanh_mang_xa_hoi | nhan: BÀI ĐĂNG GÂY SỐT | mau_nhan: vang | dao_cu: social_post | noi_dung: TÊN KÊNH; CHỦ ĐỀ HOT!; 512; 0->200 NGƯỜI\nKỂ: Nhìn con số nhảy lên mới bất ngờ.\n'
                      )
                    }
                  >
                    + Bài đăng MXH
                  </Button>
                  <Button
                    size="small"
                    onClick={() =>
                      insertAtCursor(
                        '\n\nCẢNH: dem_tri_tue | nhan: LỖI SAI CHÍ MẠNG | mau_nhan: vang | dao_cu: business_card | noi_dung: TÊN; DỊCH VỤ; 0900 123 45; THIẾU 1 SỐ!\nChú (giai_thich, cam_but_do): Khoanh đỏ một phát là thấy ngay!\n'
                      )
                    }
                  >
                    + Danh thiếp khoanh đỏ
                  </Button>
                  <Button
                    size="small"
                    onClick={() =>
                      insertAtCursor(
                        '\n\nCẢNH: do_khung_hoang | nhan: BẠN CHỌN BÊN NÀO? | mau_nhan: den | chuyen: paper_rip | doi: Bình | dao_cu: split_debate | noi_dung: LẤY TIỀN?; LÀM GIÚP?\nKỂ: Để lại bình luận của bạn nhé!\n'
                      )
                    }
                  >
                    + Tranh luận chia đôi
                  </Button>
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
