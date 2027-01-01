import React, { useMemo, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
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
  Tag,
  Typography,
  message,
} from 'antd';
import { CheckCircleOutlined, CopyOutlined, DeleteOutlined, ImportOutlined, MoreOutlined, PlusOutlined, RocketOutlined, ThunderboltOutlined, WarningOutlined } from '@ant-design/icons';
import {
  apiFetch,
  getBrandSettings,
  getWatermarkPrefs,
  MeResponse,
  MusicTrack,
  saveWatermarkPrefs,
  WatermarkSelection,
} from '../lib/api';
import {
  ANIME_3D_PRESETS,
  ANIME_3D_SCENES,
  Anime3DShot,
  MUSIC_OPTIONS_FALLBACK,
} from '../data/templates';
import { validateAnime3DShots } from '../lib/scriptValidator';
import { buildExternalAIPrompt } from '../lib/promptBuilder';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';
import { WatermarkSelector } from '../components/WatermarkSelector';
import { ExternalPromptModal } from '../components/ExternalPromptModal';

interface Props {
  me: MeResponse | null;
  musicList: MusicTrack[];
  activeJob: string | null;
  onJobStarted: (id: string) => void;
  onJobReset: () => void;
  onVideoCreated: () => void;
  onOpenSettings?: () => void;
}

export const Anime3DStudio: React.FC<Props> = ({ me, musicList, activeJob, onJobStarted, onJobReset, onVideoCreated, onOpenSettings }) => {
  const brand = getBrandSettings();
  const [watermark, setWatermark] = useState<WatermarkSelection>(() => getWatermarkPrefs());
  const handleWatermarkChange = (next: WatermarkSelection) => {
    setWatermark(next);
    saveWatermarkPrefs(next);
  };
  const [title, setTitle] = useState(ANIME_3D_PRESETS[0].name);
  const [shots, setShots] = useState<Anime3DShot[]>(ANIME_3D_PRESETS[0].shots);
  const [category, setCategory] = useState<'all' | 'hien_dai' | 'duhoc' | 'cotich'>('all');
  const [music, setMusic] = useState(ANIME_3D_PRESETS[0].music);
  const [musicVol, setMusicVol] = useState(55);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);
  const [aiModal, setAiModal] = useState(false);
  const [promptModal, setPromptModal] = useState(false);
  const [importModal, setImportModal] = useState(false);
  const [importText, setImportText] = useState('');

  const animeReport = useMemo(() => validateAnime3DShots(shots, music), [shots, music]);

  const handleCopyPrompt = () => {
    navigator.clipboard.writeText(buildExternalAIPrompt({ engine: 'anime', musicList }));
    message.success(`Đã chép Prompt Anime 3D kèm đủ 39 cảnh 3D, ánh sáng hợp lệ & ${MUSIC_OPTIONS_FALLBACK.length - 1} nhạc nền!`);
  };

  const applyJsonString = (rawText: string): boolean => {
    try {
      const cleaned = rawText.replace(/^```(?:json)?\s*/i, '').replace(/```\s*$/i, '').trim();
      const raw = JSON.parse(cleaned);
      const list = Array.isArray(raw) ? raw : Array.isArray(raw.shots) ? raw.shots : [];
      if (!list.length) throw new Error('Không tìm thấy mảng "shots" hợp lệ trong JSON.');
      const sceneMap = new Map(ANIME_3D_SCENES.map((s) => [s.id, s]));
      const normalized: Anime3DShot[] = list.slice(0, 8).map((item: any) => {
        const meta = sceneMap.get(String(item.scene || '')) || ANIME_3D_SCENES[0];
        const buoi = meta.buoi.includes(item.buoi) ? item.buoi : meta.buoi[0];
        const camera = ['zoom_in', 'zoom_out', 'pan', 'orbit', 'static'].includes(item.camera) ? item.camera : 'zoom_in';
        const character = ['nam', 'nam_balo', 'me', 'none'].includes(item.character) ? item.character : 'nam';
        return {
          scene: meta.id,
          buoi,
          camera,
          character,
          seconds: Math.max(2, Math.min(12, Number(item.seconds) || 4)),
          title: String(item.title || meta.ten),
          sub: String(item.sub || ''),
        };
      });
      setShots(normalized);
      if (!Array.isArray(raw) && raw.title) setTitle(String(raw.title));
      if (!Array.isArray(raw) && raw.recommendedMusic) setMusic(String(raw.recommendedMusic));
      message.success(`Đã nạp ${normalized.length} cảnh 3D từ JSON AI ngoài (đã tự kiểm chuẩn ánh sáng)!`);
      return true;
    } catch (e: any) {
      message.error(`JSON chưa hợp lệ: ${e.message}`);
      return false;
    }
  };

  const handleImportJson = () => {
    if (applyJsonString(importText)) {
      setImportModal(false);
      setImportText('');
    }
  };

  const totalSec = shots.reduce((a, s) => a + (Number(s.seconds) || 0), 0);
  const filteredScenes = ANIME_3D_SCENES.filter((s) => category === 'all' || s.kenh === category);

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const updateShot = (idx: number, patch: Partial<Anime3DShot>) => {
    setShots((prev) => prev.map((s, i) => (i === idx ? { ...s, ...patch } : s)));
  };

  const addShotFromScene = (sceneId: string) => {
    if (shots.length >= 8) {
      message.warning('Tối đa 8 cảnh 3D trong 1 video.');
      return;
    }
    const meta = ANIME_3D_SCENES.find((s) => s.id === sceneId) || ANIME_3D_SCENES[0];
    setShots((prev) => [
      ...prev,
      {
        scene: meta.id,
        buoi: meta.buoi[0],
        camera: prev.length % 2 === 0 ? 'zoom_in' : 'pan',
        character: 'nam',
        seconds: 4,
        title: meta.ten,
        sub: 'Chuyển cảnh 3D mượt mà',
      },
    ]);
    message.success(`Đã thêm cảnh: ${meta.ten}`);
  };

  const handleRender = async () => {
    if (shots.length === 0) {
      message.warning('Hãy thêm ít nhất 1 cảnh 3D!');
      return;
    }
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/anime/tao', {
        method: 'POST',
        body: JSON.stringify({
          title,
          shots,
          seconds: totalSec,
          nhac: music,
          nhac_vol: musicVol,
          brand: brand.brandName,
          watermark: watermark.enabled ? watermark : { enabled: false },
        }),
      });
      onJobStarted(res.id);
      message.success(`Đã gửi lệnh dựng Anime 3D đa cảnh #${res.id}`);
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
        <JobProgressCard engine="anime" jobId={activeJob} onDone={onVideoCreated} onReset={onJobReset} onRetry={handleRender} />
      )}

      <Card
        title="14 Preset phim Anime 3D đa cảnh"
        extra={
          <Tag color={animeReport.ok ? 'purple' : 'red'} icon={animeReport.ok ? <CheckCircleOutlined /> : <WarningOutlined />}>
            {shots.length} cảnh · {totalSec.toFixed(1)}s
          </Tag>
        }
      >
        <div className="studio-toolbar">
          <Button type="primary" icon={<CopyOutlined />} onClick={() => setPromptModal(true)}>
            Chép Prompt AI ngoài
          </Button>
          <Button icon={<ImportOutlined />} onClick={() => setImportModal(true)}>
            Dán JSON AI
          </Button>
          <Dropdown
            trigger={['click']}
            placement="bottomRight"
            menu={{
              items: [
                {
                  key: 'ai_director',
                  icon: <ThunderboltOutlined />,
                  label: 'Đạo diễn AI chọn cảnh 3D',
                  onClick: () => setAiModal(true),
                },
              ],
            }}
          >
            <Button icon={<MoreOutlined />} aria-label="Thêm công cụ" />
          </Dropdown>
        </div>
        <Select
          style={{ width: '100%' }}
          size="large"
          showSearch
          optionFilterProp="label"
          placeholder="Chọn 1 trong 14 kịch bản đa cảnh 3D..."
          onChange={(id) => {
            const p = ANIME_3D_PRESETS.find((x) => x.id === id);
            if (p) {
              setTitle(p.name);
              setShots(p.shots.map((s) => ({ ...s })));
              setMusic(p.music);
              message.success(`Đã nạp preset: ${p.name}`);
            }
          }}
          options={ANIME_3D_PRESETS.map((p) => ({
            value: p.id,
            label: `[${p.category}] ${p.name} — ${p.description}`,
          }))}
        />
        {(animeReport.errors.length > 0 || animeReport.warnings.length > 0) && (
          <Space wrap size={[6, 6]} style={{ marginTop: 10 }}>
            {animeReport.errors.map((e, i) => <Tag key={`e${i}`} color="red">{e}</Tag>)}
            {animeReport.warnings.map((w, i) => <Tag key={`w${i}`} color="orange">{w}</Tag>)}
          </Space>
        )}
      </Card>

      <Modal
        title="Dán JSON cảnh 3D từ AI bên ngoài (ChatGPT / Gemini / Claude)"
        open={importModal}
        onCancel={() => setImportModal(false)}
        onOk={handleImportJson}
        okText="Kiểm chuẩn & Nạp vào Timeline"
      >
        <Typography.Paragraph type="secondary" style={{ fontSize: 12 }}>
          Bấm &quot;Chép Prompt AI ngoài&quot; → gửi sang AI → dán nguyên khối JSON trả về vào ô dưới. Hệ thống tự kiểm tra 39 mã cảnh 3D và ánh sáng hợp lệ.
        </Typography.Paragraph>
        <Input.TextArea
          spellCheck={false}
          rows={10}
          value={importText}
          onChange={(e) => setImportText(e.target.value)}
          placeholder='{"title":"...","recommendedMusic":"tin_tuc","shots":[...]}'
          style={{ fontFamily: 'Consolas, monospace', fontSize: 12 }}
        />
      </Modal>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={13}>
          <Card
            title={`Timeline đa cảnh (${shots.length}/8 cảnh)`}
            extra={
              <Button size="small" icon={<PlusOutlined />} onClick={() => addShotFromScene('van_phong_ai')}>
                Thêm cảnh
              </Button>
            }
          >
            <Space direction="vertical" size={12} style={{ width: '100%' }}>
              {shots.map((sh, idx) => {
                const scMeta = ANIME_3D_SCENES.find((s) => s.id === sh.scene) || ANIME_3D_SCENES[0];
                return (
                  <Card
                    size="small"
                    key={idx}
                    title={
                      <Space>
                        <Tag color="purple">Cảnh {idx + 1}</Tag>
                        <Typography.Text strong>{scMeta.ten}</Typography.Text>
                      </Space>
                    }
                    extra={
                      <Button
                        size="small"
                        danger
                        type="text"
                        icon={<DeleteOutlined />}
                        disabled={shots.length <= 1}
                        onClick={() => setShots((prev) => prev.filter((_, i) => i !== idx))}
                      />
                    }
                  >
                    <Row gutter={[8, 8]}>
                      <Col xs={24} sm={13}>
                        <Select
                          size="small"
                          style={{ width: '100%' }}
                          value={sh.scene}
                          showSearch
                          optionFilterProp="label"
                          onChange={(val) => {
                            const m = ANIME_3D_SCENES.find((x) => x.id === val);
                            updateShot(idx, { scene: val, buoi: m?.buoi[0] || 'sang' });
                          }}
                          options={ANIME_3D_SCENES.map((s) => ({ value: s.id, label: `${s.isNew ? '★ ' : ''}${s.ten}` }))}
                        />
                      </Col>
                      <Col xs={12} sm={6}>
                        <Select
                          size="small"
                          style={{ width: '100%' }}
                          value={sh.buoi}
                          onChange={(v) => updateShot(idx, { buoi: v })}
                          options={scMeta.buoi.map((b) => ({
                            value: b,
                            label:
                              b === 'sang' ? 'Sáng' : b === 'chieu' ? 'Chiều' : b === 'dem' ? 'Đêm' : b === 'nhaSang' ? 'Trong nhà (sáng)' : 'Trong nhà',
                          }))}
                        />
                      </Col>
                      <Col xs={12} sm={5}>
                        <Select
                          size="small"
                          style={{ width: '100%' }}
                          value={sh.camera}
                          onChange={(v) => updateShot(idx, { camera: v })}
                          options={[
                            { value: 'zoom_in', label: 'Zoom in' },
                            { value: 'zoom_out', label: 'Zoom out' },
                            { value: 'pan', label: 'Pan' },
                            { value: 'orbit', label: 'Orbit' },
                            { value: 'static', label: 'Tĩnh' },
                          ]}
                        />
                      </Col>
                      <Col xs={24} sm={8}>
                        <Input
                          size="small"
                          placeholder="Tiêu đề phụ đề chính"
                          value={sh.title}
                          onChange={(e) => updateShot(idx, { title: e.target.value })}
                        />
                      </Col>
                      <Col xs={24} sm={7}>
                        <Input
                          size="small"
                          placeholder="Dòng mô tả nhỏ"
                          value={sh.sub}
                          onChange={(e) => updateShot(idx, { sub: e.target.value })}
                        />
                      </Col>
                      <Col xs={12} sm={5}>
                        <Select
                          size="small"
                          style={{ width: '100%' }}
                          value={sh.character}
                          onChange={(v) => updateShot(idx, { character: v })}
                          options={[
                            { value: 'nam', label: 'Nam' },
                            { value: 'nam_balo', label: 'Balo' },
                            { value: 'me', label: 'Mẹ' },
                            { value: 'none', label: 'Trống' },
                          ]}
                        />
                      </Col>
                      <Col xs={12} sm={4}>
                        <InputNumber
                          size="small"
                          min={2}
                          max={20}
                          step={0.5}
                          value={sh.seconds}
                          addonAfter="s"
                          style={{ width: '100%' }}
                          onChange={(v) => updateShot(idx, { seconds: Number(v) || 4 })}
                        />
                      </Col>
                    </Row>
                  </Card>
                );
              })}
            </Space>
          </Card>
        </Col>

        <Col xs={24} lg={11}>
          <Space direction="vertical" size={16} style={{ width: '100%' }}>
            <Card title="Cấu hình xuất video 3D">
              <Button type="primary" size="large" block className="render-cta-btn" icon={<RocketOutlined />} loading={submitting} onClick={handleRender} style={{ marginBottom: 14 }}>
                Tạo video
              </Button>
              <Form layout="vertical">
                <Form.Item label="Tên video">
                  <Input value={title} onChange={(e) => setTitle(e.target.value)} />
                </Form.Item>
                <Row gutter={12}>
                  <Col span={14}>
                    <Form.Item label="Nhạc nền">
                      <Select value={music} onChange={setMusic} options={musicOptions} />
                    </Form.Item>
                  </Col>
                  <Col span={10}>
                    <Form.Item label={`Âm lượng: ${musicVol}%`}>
                      <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
                    </Form.Item>
                  </Col>
                </Row>
                <WatermarkSelector value={watermark} onChange={handleWatermarkChange} onOpenSettings={onOpenSettings} />
              </Form>
            </Card>

            <Card
              title="Kho 39 bối cảnh 3D"
              extra={<Tag color="purple">Bấm để thêm</Tag>}
              styles={{ body: { maxHeight: 420, overflowY: 'auto' } }}
            >
              <Segmented
                block
                size="small"
                value={category}
                onChange={(v) => setCategory(v as any)}
                style={{ marginBottom: 12 }}
                options={[
                  { value: 'all', label: 'Tất cả' },
                  { value: 'hien_dai', label: 'Hiện đại' },
                  { value: 'duhoc', label: 'Đời sống' },
                  { value: 'cotich', label: 'Cổ tích' },
                ]}
              />
              <Row gutter={[8, 8]}>
                {filteredScenes.map((s) => (
                  <Col span={12} key={s.id}>
                    <Card
                      size="small"
                      hoverable
                      onClick={() => addShotFromScene(s.id)}
                      cover={
                        <div
                          style={{
                            height: 44,
                            background: `linear-gradient(135deg, ${s.color}, #0f172a)`,
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            paddingInline: 8,
                          }}
                        >
                          <Tag
                            bordered={false}
                            style={{
                              margin: 0,
                              fontSize: 10,
                              background: 'rgba(15,23,42,0.72)',
                              color: '#ffffff',
                            }}
                          >
                            {s.kenh === 'hien_dai' ? 'Hiện đại' : s.kenh === 'duhoc' ? 'Đời sống' : 'Cổ tích'}
                          </Tag>
                          {s.isNew && <Tag color="green" style={{ margin: 0, fontSize: 10 }}>MỚI</Tag>}
                        </div>
                      }
                    >
                      <Typography.Text strong style={{ fontSize: 11 }} ellipsis>
                        + {s.ten}
                      </Typography.Text>
                    </Card>
                  </Col>
                ))}
              </Row>
            </Card>
          </Space>
        </Col>
      </Row>
      <ExternalPromptModal
        open={promptModal}
        onClose={() => setPromptModal(false)}
        engine="anime"
        musicList={musicList}
        isJsonOutput
        onApplyScript={(s) => {
          applyJsonString(s);
        }}
      />
      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="anime"
        me={me}
        musicList={musicList}
        onApply={(res) => {
          if (res.title) setTitle(res.title);
          if (Array.isArray(res.shots) && res.shots.length) setShots(res.shots);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
        }}
      />
    </Space>
  );
};
