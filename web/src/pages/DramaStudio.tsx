import React, { useState } from 'react';
import { Alert, Button, Card, Col, Drawer, Form, Input, Row, Select, Slider, Space, Tag, Typography, message } from 'antd';
import { PictureOutlined, RocketOutlined, TeamOutlined, ThunderboltOutlined } from '@ant-design/icons';
import { apiFetch, MeResponse, MusicTrack } from '../lib/api';
import { DRAMA_CHARACTERS, DRAMA_SCENES, DRAMA_TEMPLATES, MUSIC_OPTIONS_FALLBACK } from '../data/templates';
import { JobProgressCard } from '../components/JobProgressCard';
import { AIDirectorModal } from '../components/AIDirectorModal';

interface Props {
  me: MeResponse | null;
  musicList: MusicTrack[];
  activeJob: string | null;
  onJobStarted: (id: string) => void;
  onJobReset: () => void;
  onVideoCreated: () => void;
}

export const DramaStudio: React.FC<Props> = ({ me, musicList, activeJob, onJobStarted, onJobReset, onVideoCreated }) => {
  const [script, setScript] = useState(DRAMA_TEMPLATES[0].script);
  const [music, setMusic] = useState(DRAMA_TEMPLATES[0].music || 'kich_tinh');
  const [musicVol, setMusicVol] = useState(50);
  const [voiceEngine, setVoiceEngine] = useState<'edge' | 'vieneu'>('edge');
  const [speed, setSpeed] = useState(1.0);
  const [aiModal, setAiModal] = useState(false);
  const [aspect, setAspect] = useState<'doc' | 'ngang' | 'ca'>('doc');
  const [charDrawer, setCharDrawer] = useState(false);
  const [sceneDrawer, setSceneDrawer] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitErr, setSubmitErr] = useState<string | null>(null);

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const handleRender = async () => {
    setSubmitting(true);
    setSubmitErr(null);
    try {
      const res = await apiFetch<{ id: string }>('/api/kt/tao', {
        method: 'POST',
        body: JSON.stringify({ script, nhac: music, nhac_vol: musicVol, khung: aspect, voice_engine: voiceEngine, toc_do: speed }),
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
        <JobProgressCard engine="kich_tinh" jobId={activeJob} onDone={onVideoCreated} onReset={onJobReset} />
      )}

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={15}>
          <Card
            title="Biên kịch Phim Kịch Tính (8 chủ đề riêng biệt)"
            extra={
              <Space wrap>
                <Select
                  placeholder="Chọn 1 trong 8 kịch bản"
                  style={{ width: 250 }}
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
                <Button icon={<TeamOutlined />} onClick={() => setCharDrawer(true)}>
                  50+ Nhân vật
                </Button>
                <Button icon={<PictureOutlined />} onClick={() => setSceneDrawer(true)}>
                  Bối cảnh
                </Button>
              </Space>
            }
          >
            <Input.TextArea
              className="script-editor"
              value={script}
              onChange={(e) => setScript(e.target.value)}
              autoSize={{ minRows: 20, maxRows: 30 }}
            />
          </Card>
        </Col>
        <Col xs={24} lg={9}>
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
              <Form.Item label="Nhạc nền">
                <Select value={music} onChange={setMusic} options={musicOptions} />
              </Form.Item>
              <Form.Item label="Công nghệ giọng đọc">
                <Select
                  value={voiceEngine}
                  onChange={setVoiceEngine}
                  options={[
                    { value: 'edge', label: '★ Neural Tự nhiên (tự đổi pitch/tốc độ từng vai)' },
                    { value: 'vieneu', label: 'VieNeu-TTS + Whisper (25 giọng)' },
                  ]}
                />
              </Form.Item>
              <Form.Item label="Nhịp đọc">
                <Select
                  value={speed}
                  onChange={setSpeed}
                  options={[
                    { value: 0.92, label: 'Chậm kịch tính (0.92×)' },
                    { value: 1.0, label: 'Tự nhiên (1.0×)' },
                    { value: 1.08, label: 'Dồn dập năng động (1.08×)' },
                  ]}
                />
              </Form.Item>
              <Form.Item label={`Âm lượng nhạc: ${musicVol}%`}>
                <Slider value={musicVol} onChange={setMusicVol} min={0} max={100} />
              </Form.Item>
              <Button type="primary" size="large" block icon={<RocketOutlined />} loading={submitting} onClick={handleRender}>
                Kết xuất Phim Kịch Tính MP4
              </Button>
            </Form>
            <Card size="small" style={{ marginTop: 16 }} title="Ghi chú kịch bản nhanh">
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                • Khai báo vai: <code>VAI: Khôi = CEO Công nghệ; Linh = MC Bản tin</code>
                <br />• Đổi cảnh: <code>CẢNH: sân khấu diễn thuyết</code>
                <br />• Biểu cảm: <code>(cười) (lạnh) (giận) (sốc) (khóc) (lo) (vênh)</code>
                <br />• Cử chỉ: <code>chỉ tay, khoanh tay, chống nạnh, ôm đầu, quỳ, cúi chào</code>
              </Typography.Text>
            </Card>
          </Card>
        </Col>
      </Row>

      <AIDirectorModal
        open={aiModal}
        onClose={() => setAiModal(false)}
        engine="kich_tinh"
        me={me}
        onApply={(res) => {
          if (res.script) setScript(res.script);
          if (res.recommendedMusic) setMusic(res.recommendedMusic);
        }}
      />

      <Drawer title="Kho nhân vật (gồm 8 vai mới)" open={charDrawer} onClose={() => setCharDrawer(false)} width={440}>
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

      <Drawer title="Kho bối cảnh Kịch Tính" open={sceneDrawer} onClose={() => setSceneDrawer(false)} width={420}>
        <Space direction="vertical" size={8} style={{ width: '100%' }}>
          {DRAMA_SCENES.map((sc) => (
            <Card size="small" key={sc.id}>
              <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                <div>
                  <Typography.Text strong>{sc.label}</Typography.Text>
                  <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12 }}>{sc.group}</Typography.Text>
                </div>
                <Button
                  size="small"
                  onClick={() => {
                    setScript((s) => `${s}\n\nCẢNH: ${sc.label.replace(' (Mới)', '').toLowerCase()}\n`);
                    setSceneDrawer(false);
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
