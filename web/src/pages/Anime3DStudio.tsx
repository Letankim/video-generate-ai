import React, { useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Form,
  Input,
  InputNumber,
  Row,
  Segmented,
  Select,
  Slider,
  Space,
  Tag,
  Typography,
  message,
} from 'antd';
import { EyeOutlined, RocketOutlined } from '@ant-design/icons';
import { apiFetch, getBrandSettings, MusicTrack } from '../lib/api';
import { ANIME_3D_SCENES, MUSIC_OPTIONS_FALLBACK } from '../data/templates';
import { JobProgressCard } from '../components/JobProgressCard';

interface Props {
  musicList: MusicTrack[];
  onVideoCreated: () => void;
}

export const Anime3DStudio: React.FC<Props> = ({ musicList, onVideoCreated }) => {
  const brand = getBrandSettings();
  const [category, setCategory] = useState<'all' | 'hien_dai' | 'duhoc' | 'cotich'>('all');
  const [scene, setScene] = useState('van_phong_ai');
  const [buoi, setBuoi] = useState('nhaSang');
  const [camera, setCamera] = useState('zoom_in');
  const [character, setCharacter] = useState('nam');
  const [seconds, setSeconds] = useState(10);
  const [title, setTitle] = useState('Giới thiệu AI Video Studio 3D');
  const [captionText, setCaptionText] = useState('Tạo phim 3D bằng code!\nChạy thẳng trên WebGL2\nKhông cần phần mềm nặng');
  const [music, setMusic] = useState('cong_nghe');
  const [musicVol, setMusicVol] = useState(55);
  const [submitting, setSubmitting] = useState(false);
  const [activeJob, setActiveJob] = useState<string | null>(null);
  const [previewKey, setPreviewKey] = useState(0);

  const selectedScene = ANIME_3D_SCENES.find((s) => s.id === scene) || ANIME_3D_SCENES[0];
  const filtered = ANIME_3D_SCENES.filter((s) => category === 'all' || s.kenh === category);

  const musicOptions = (musicList.length ? musicList : MUSIC_OPTIONS_FALLBACK).map((m) => ({
    value: m.key,
    label: m.ten,
  }));

  const handleRender = async () => {
    setSubmitting(true);
    try {
      const captions = captionText
        .split('\n')
        .map((l) => l.trim())
        .filter(Boolean)
        .map((l) => {
          const [t, sub = ''] = l.split('|').map((x) => x.trim());
          return { title: t, sub };
        });
      const res = await apiFetch<{ id: string }>('/api/anime/tao', {
        method: 'POST',
        body: JSON.stringify({
          title,
          scene,
          buoi,
          camera,
          character,
          seconds,
          captions,
          nhac: music,
          nhac_vol: musicVol,
          brand: brand.brandName,
        }),
      });
      setActiveJob(res.id);
      message.success(`Đã gửi lệnh dựng Anime 3D #${res.id}`);
    } catch (e: any) {
      message.error(e.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      {activeJob && (
        <JobProgressCard engine="anime" jobId={activeJob} onDone={onVideoCreated} onReset={() => setActiveJob(null)} />
      )}

      <Alert
        type="info"
        showIcon
        message="Kho 31 cảnh 3D WebGL2 dựng hoàn toàn bằng GLSL ES 300 shader"
        description="Đã bổ sung 8 bối cảnh Hiện đại / Studio / Công nghệ mới. Chọn bất kỳ cảnh nào bên dưới, tùy chỉnh ánh sáng, góc máy, nhân vật và phụ đề rồi bấm Render MP4."
      />

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={14}>
          <Card
            title="Chọn bối cảnh 3D (31 cảnh)"
            extra={
              <Segmented
                value={category}
                onChange={(v) => setCategory(v as any)}
                options={[
                  { value: 'all', label: 'Tất cả (31)' },
                  { value: 'hien_dai', label: 'Hiện đại (8 mới)' },
                  { value: 'duhoc', label: 'Du học (11)' },
                  { value: 'cotich', label: 'Cổ tích (12)' },
                ]}
              />
            }
          >
            <Row gutter={[10, 10]} style={{ maxHeight: 540, overflowY: 'auto', paddingRight: 4 }}>
              {filtered.map((s) => {
                const active = s.id === scene;
                return (
                  <Col xs={12} sm={8} key={s.id}>
                    <Card
                      size="small"
                      hoverable
                      onClick={() => {
                        setScene(s.id);
                        setBuoi(s.buoi[0]);
                        setPreviewKey((k) => k + 1);
                      }}
                      style={{
                        borderColor: active ? '#7c3aed' : undefined,
                        borderWidth: active ? 2 : 1,
                      }}
                      cover={
                        <div
                          style={{
                            height: 68,
                            background: `linear-gradient(135deg, ${s.color}, #0f172a)`,
                            display: 'flex',
                            alignItems: 'flex-end',
                            justifyContent: 'space-between',
                            padding: 8,
                          }}
                        >
                          <Tag bordered={false} style={{ margin: 0, fontSize: 10 }}>
                            {s.kenh}
                          </Tag>
                          {s.isNew && <Tag color="green" style={{ margin: 0, fontSize: 10 }}>MỚI</Tag>}
                        </div>
                      }
                    >
                      <Typography.Text strong style={{ fontSize: 12 }} ellipsis>
                        {s.ten}
                      </Typography.Text>
                    </Card>
                  </Col>
                );
              })}
            </Row>
          </Card>
        </Col>

        <Col xs={24} lg={10}>
          <Card title={`Cấu hình cảnh: ${selectedScene.ten}`}>
            <Form layout="vertical">
              <Form.Item label="Tiêu đề video">
                <Input value={title} onChange={(e) => setTitle(e.target.value)} />
              </Form.Item>
              <Row gutter={12}>
                <Col span={12}>
                  <Form.Item label="Ánh sáng / Thời điểm">
                    <Select
                      value={buoi}
                      onChange={setBuoi}
                      options={selectedScene.buoi.map((b) => ({
                        value: b,
                        label:
                          b === 'sang'
                            ? 'Buổi sáng'
                            : b === 'chieu'
                            ? 'Hoàng hôn / Chiều'
                            : b === 'dem'
                            ? 'Ban đêm'
                            : b === 'nhaSang'
                            ? 'Trong nhà (sáng)'
                            : 'Trong nhà (ấm)',
                      }))}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Chuyển động camera">
                    <Select
                      value={camera}
                      onChange={setCamera}
                      options={[
                        { value: 'zoom_in', label: 'Zoom tiến vào' },
                        { value: 'zoom_out', label: 'Zoom lùi ra' },
                        { value: 'pan', label: 'Lia ngang mượt' },
                        { value: 'orbit', label: 'Xoay cung tròn' },
                        { value: 'static', label: 'Cố định' },
                      ]}
                    />
                  </Form.Item>
                </Col>
              </Row>
              <Row gutter={12}>
                <Col span={12}>
                  <Form.Item label="Nhân vật 3D">
                    <Select
                      value={character}
                      onChange={setCharacter}
                      options={[
                        { value: 'nam', label: 'Nhân vật Nam' },
                        { value: 'nam_balo', label: 'Nam đeo balo' },
                        { value: 'me', label: 'Người mẹ' },
                        { value: 'none', label: 'Chỉ cảnh (không người)' },
                      ]}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Thời lượng (giây)">
                    <InputNumber min={4} max={60} value={seconds} onChange={(v) => setSeconds(v || 10)} style={{ width: '100%' }} />
                  </Form.Item>
                </Col>
              </Row>
              <Form.Item label="Phụ đề theo đoạn (mỗi dòng 1 cảnh, dùng | để thêm dòng phụ)">
                <Input.TextArea
                  rows={4}
                  value={captionText}
                  onChange={(e) => setCaptionText(e.target.value)}
                  placeholder="Tiêu đề chính | Dòng phụ nhỏ"
                />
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
              <Space direction="vertical" style={{ width: '100%' }}>
                <Button type="primary" size="large" block icon={<RocketOutlined />} loading={submitting} onClick={handleRender}>
                  Kết xuất Video Anime 3D (MP4)
                </Button>
                <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                  <EyeOutlined /> Preview ID #{previewKey}: <code>{selectedScene.id}</code> · {buoi} · {camera}
                </Typography.Text>
              </Space>
            </Form>
          </Card>
        </Col>
      </Row>
    </Space>
  );
};
