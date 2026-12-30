import React, { useEffect, useRef, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Col,
  Form,
  Input,
  Popconfirm,
  Row,
  Segmented,
  Space,
  Table,
  Tabs,
  Tag,
  Typography,
  Upload,
  message,
} from 'antd';
import {
  CustomerServiceOutlined,
  DeleteOutlined,
  PlusOutlined,
  ReloadOutlined,
  SoundOutlined,
  UploadOutlined,
} from '@ant-design/icons';
import { apiFetch, fileToBase64, MusicTrack } from '../lib/api';

interface Props {
  musicList: MusicTrack[];
  clones: string[];
  onReloadMeta: () => void;
}

interface VoiceSampleItem {
  label: string;
  id: number;
  engine?: string;
  group?: string;
  mood?: string;
  note?: string;
}

type VoiceFilterKey = 'all' | 'vina_mood' | 'vina' | 'vieneu' | 'clone';

export const AssetsManagerPage: React.FC<Props> = ({ musicList, clones, onReloadMeta }) => {
  const [dict, setDict] = useState<Record<string, string>>({});
  const [word, setWord] = useState('');
  const [reading, setReading] = useState('');
  const [dictSearch, setDictSearch] = useState('');
  const [musicName, setMusicName] = useState('');
  const [cloneName, setCloneName] = useState('');
  const [voiceSamples, setVoiceSamples] = useState<VoiceSampleItem[]>([]);
  const [samplesRunning, setSamplesRunning] = useState(false);
  const [voiceFilter, setVoiceFilter] = useState<VoiceFilterKey>('all');
  const [actionErr, setActionErr] = useState<string | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  const handleAudioPlay = (e: React.SyntheticEvent<HTMLAudioElement>) => {
    const cur = e.currentTarget;
    containerRef.current?.querySelectorAll('audio').forEach((a) => {
      if (a !== cur && !a.paused) a.pause();
    });
  };

  useEffect(() => {
    return () => {
      containerRef.current?.querySelectorAll('audio').forEach((a) => {
        a.pause();
        a.currentTime = 0;
      });
    };
  }, []);

  const loadDict = async () => {
    try {
      setDict(await apiFetch<Record<string, string>>('/api/phatam'));
    } catch {}
  };

  const loadSamples = async () => {
    try {
      const r = await apiFetch<{ items: VoiceSampleItem[]; running?: boolean }>('/api/nghethu');
      setVoiceSamples(r.items || []);
      setSamplesRunning(!!r.running);
    } catch {}
  };

  useEffect(() => {
    loadDict();
    loadSamples();
  }, []);

  const addWord = async () => {
    if (!word.trim() || !reading.trim()) return;
    setActionErr(null);
    try {
      const r = await apiFetch<{ map: Record<string, string> }>('/api/phatam', {
        method: 'POST',
        body: JSON.stringify({ add: { [word.trim()]: reading.trim() } }),
      });
      setDict(r.map);
      setWord('');
      setReading('');
      message.success('Đã thêm vào từ điển phát âm!');
    } catch (e: any) {
      setActionErr(e.message);
      message.error(e.message);
    }
  };

  const removeWord = async (k: string) => {
    setActionErr(null);
    try {
      const r = await apiFetch<{ map: Record<string, string> }>('/api/phatam', {
        method: 'POST',
        body: JSON.stringify({ remove: [k] }),
      });
      setDict(r.map);
      message.success(`Đã xóa "${k}"`);
    } catch (e: any) {
      setActionErr(e.message);
      message.error(e.message);
    }
  };

  const dictRows = Object.entries(dict)
    .filter(([k, v]) => !dictSearch || k.toLowerCase().includes(dictSearch.toLowerCase()) || v.toLowerCase().includes(dictSearch.toLowerCase()))
    .map(([key, value]) => ({ key, word: key, reading: value }));

  return (
    <div ref={containerRef}>
    <Card title="Quản lý Tài nguyên, Nhạc nền, Giọng đọc & Từ điển">
      {actionErr && (
        <Alert
          type="error"
          showIcon
          closable
          onClose={() => setActionErr(null)}
          message={actionErr}
          style={{ marginBottom: 16 }}
        />
      )}
      <Tabs
        items={[
          {
            key: 'music',
            label: (
              <span>
                <CustomerServiceOutlined /> Kho nhạc nền ({musicList.length})
              </span>
            ),
            children: (
              <Space direction="vertical" size={16} style={{ width: '100%' }}>
                <Row gutter={[12, 12]}>
                  {musicList.map((m) => (
                    <Col xs={24} md={12} xl={8} key={m.key}>
                      <Card size="small">
                        <Space style={{ width: '100%', justifyContent: 'space-between' }}>
                          <Typography.Text strong>{m.ten}</Typography.Text>
                          {m.tu_soan && <Tag color="green">Tự tổng hợp</Tag>}
                        </Space>
                        <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12, marginBottom: 8 }}>
                          {m.mo_ta} {m.giay ? `(${m.giay}s loop)` : ''}
                        </Typography.Text>
                        <audio controls src={`/a/nhac/${m.file}`} onPlay={handleAudioPlay} style={{ width: '100%', height: 32 }} preload="none" />
                      </Card>
                    </Col>
                  ))}
                </Row>
                <Card size="small" title="Tải nhạc nền riêng (mp3 / m4a / wav)">
                  <Space wrap>
                    <Input placeholder="Tên bài nhạc..." value={musicName} onChange={(e) => setMusicName(e.target.value)} style={{ width: 220 }} />
                    <Upload
                      accept=".mp3,.m4a,.aac,.wav,.ogg"
                      showUploadList={false}
                      beforeUpload={async (file) => {
                        if (!musicName.trim()) {
                          message.warning('Hãy nhập tên bài nhạc trước');
                          return false;
                        }
                        try {
                          setActionErr(null);
                          const b64 = await fileToBase64(file);
                          const ext = file.name.split('.').pop() || 'mp3';
                          await apiFetch('/api/nhac', { method: 'POST', body: JSON.stringify({ ten: musicName, ext, b64 }) });
                          setMusicName('');
                          onReloadMeta();
                          message.success('Đã tải nhạc lên kho!');
                        } catch (e: any) {
                          setActionErr(e.message);
                          message.error(e.message);
                        }
                        return false;
                      }}
                    >
                      <Button icon={<UploadOutlined />}>Chọn file nhạc</Button>
                    </Upload>
                  </Space>
                </Card>
              </Space>
            ),
          },
          {
            key: 'voices',
            label: (
              <span>
                <SoundOutlined /> Giọng đọc & Voice Clone
              </span>
            ),
            children: (
              <Space direction="vertical" size={16} style={{ width: '100%' }}>
                <Card
                  size="small"
                  title="Nghe thử giọng đọc (Vina-TTS Cảm Xúc & VieNeu-TTS)"
                  extra={
                    <Space>
                      <Button icon={<ReloadOutlined />} onClick={loadSamples}>
                        Tải lại
                      </Button>
                      <Button
                        type="primary"
                        onClick={async () => {
                          setActionErr(null);
                          try {
                            await apiFetch('/api/nghethu', { method: 'POST' });
                            setSamplesRunning(true);
                            message.success('Đã gửi yêu cầu tạo bộ giọng mẫu Vina-TTS & VieNeu-TTS! Hoàn tất sau ~1–2 phút.');
                          } catch (e: any) {
                            setActionErr(e.message);
                            message.error('Không kích hoạt được tác vụ nghe thử — xem chi tiết lỗi phía trên.');
                          }
                        }}
                      >
                        Cập nhật bản nghe thử
                      </Button>
                    </Space>
                  }
                >
                  <Space direction="vertical" size={12} style={{ width: '100%' }}>
                    {samplesRunning && (
                      <Alert
                        type="info"
                        showIcon
                        message="Hệ thống đang tổng hợp bộ nghe thử mới (6 sắc thái Vina-TTS + 25 giọng Vina-TTS + so sánh VieNeu-TTS) trên máy chủ. Bấm 'Tải lại' sau ít phút."
                      />
                    )}
                    {voiceSamples.length === 0 ? (
                      <Typography.Text type="secondary">
                        Chưa có mẫu nghe thử. Bấm &quot;Cập nhật bản nghe thử&quot; để khởi tạo thư viện giọng mẫu.
                      </Typography.Text>
                    ) : (() => {
                      const countOf = (g: string) => voiceSamples.filter((x) => (x.group || 'vina') === g).length;
                      const cloneCount = countOf('clone');
                      const opts: { value: VoiceFilterKey; label: string }[] = [
                        { value: 'all', label: `Tất cả (${voiceSamples.length})` },
                        { value: 'vina_mood', label: `🔥 Demo sắc thái Vina-TTS (${countOf('vina_mood')})` },
                        { value: 'vina', label: `⚡ 25 giọng Vina-TTS (${countOf('vina')})` },
                        { value: 'vieneu', label: `🎙 So sánh VieNeu-TTS (${countOf('vieneu')})` },
                      ];
                      if (cloneCount > 0) {
                        opts.push({ value: 'clone', label: `🧬 Giọng nhân bản (${cloneCount})` });
                      }
                      const shown = voiceFilter === 'all'
                        ? voiceSamples
                        : voiceSamples.filter((x) => (x.group || 'vina') === voiceFilter);
                      return (
                        <>
                          <Segmented
                            value={voiceFilter}
                            onChange={(v) => setVoiceFilter(v as VoiceFilterKey)}
                            options={opts}
                            style={{ flexWrap: 'wrap' }}
                          />
                          <Row gutter={[12, 12]}>
                            {shown.map((s) => {
                              const isMood = s.group === 'vina_mood';
                              const isVieneu = s.engine === 'vieneu';
                              return (
                                <Col xs={24} md={12} key={s.id}>
                                  <Card size="small">
                                    <Space style={{ width: '100%', justifyContent: 'space-between', marginBottom: 4 }} wrap size={4}>
                                      <Typography.Text strong>{s.label}</Typography.Text>
                                      {isMood ? (
                                        <Tag color="magenta" style={{ margin: 0 }}>
                                          Vina-TTS · {s.mood || 'cảm xúc'}
                                        </Tag>
                                      ) : isVieneu ? (
                                        <Tag color="blue" style={{ margin: 0 }}>VieNeu-TTS</Tag>
                                      ) : (
                                        <Tag color="volcano" style={{ margin: 0 }}>Vina-TTS (Rust)</Tag>
                                      )}
                                    </Space>
                                    {s.note && (
                                      <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12, marginBottom: 6 }}>
                                        {s.note}
                                      </Typography.Text>
                                    )}
                                    <audio controls src={`/a/giong/${s.id}`} onPlay={handleAudioPlay} style={{ width: '100%', height: 32 }} preload="none" />
                                  </Card>
                                </Col>
                              );
                            })}
                          </Row>
                        </>
                      );
                    })()}
                  </Space>
                </Card>

                <Card size="small" title={`Nhân bản giọng nói (Voice Clone — hiện có ${clones.length})`}>
                  <Space wrap style={{ marginBottom: 12 }}>
                    <Input placeholder="Tên giọng (vd: giong_ceo)" value={cloneName} onChange={(e) => setCloneName(e.target.value)} style={{ width: 220 }} />
                    <Upload
                      accept=".wav,.mp3,.m4a,.ogg"
                      showUploadList={false}
                      beforeUpload={async (file) => {
                        if (!cloneName.trim()) {
                          message.warning('Nhập tên giọng trước khi tải lên');
                          return false;
                        }
                        try {
                          setActionErr(null);
                          const b64 = await fileToBase64(file);
                          const ext = file.name.split('.').pop() || 'm4a';
                          await apiFetch('/api/giong', { method: 'POST', body: JSON.stringify({ name: cloneName, ext, b64 }) });
                          setCloneName('');
                          onReloadMeta();
                          message.success('Đã lưu giọng mẫu!');
                        } catch (e: any) {
                          setActionErr(e.message);
                          message.error(e.message);
                        }
                        return false;
                      }}
                    >
                      <Button icon={<UploadOutlined />}>Tải ghi âm mẫu 10–15s</Button>
                    </Upload>
                  </Space>
                  <Space wrap>
                    {clones.map((c) => (
                      <Tag key={c} color="purple">{c}</Tag>
                    ))}
                  </Space>
                </Card>
              </Space>
            ),
          },
          {
            key: 'dict',
            label: `Từ điển phát âm (${Object.keys(dict).length})`,
            children: (
              <Space direction="vertical" size={14} style={{ width: '100%' }}>
                <Row gutter={[8, 8]} align="middle">
                  <Col xs={24} sm={7}>
                    <Input placeholder="Từ gốc (vd: OpenAI, TOPIK)" value={word} onChange={(e) => setWord(e.target.value)} />
                  </Col>
                  <Col xs={24} sm={8}>
                    <Input placeholder="Cách đọc tiếng Việt (vd: ô pần ây ai)" value={reading} onChange={(e) => setReading(e.target.value)} />
                  </Col>
                  <Col xs={12} sm={3}>
                    <Button type="primary" icon={<PlusOutlined />} block onClick={addWord}>Thêm</Button>
                  </Col>
                  <Col xs={12} sm={6}>
                    <Input.Search placeholder="Tìm từ..." allowClear onChange={(e) => setDictSearch(e.target.value)} />
                  </Col>
                </Row>
                <Table
                  size="small"
                  dataSource={dictRows}
                  pagination={{ pageSize: 12 }}
                  columns={[
                    { title: 'Từ gốc', dataIndex: 'word', key: 'word' },
                    { title: 'Phiên âm đọc TTS', dataIndex: 'reading', key: 'reading' },
                    {
                      title: '',
                      width: 60,
                      render: (_: any, r: any) => (
                        <Popconfirm title={`Xóa "${r.word}"?`} onConfirm={() => removeWord(r.word)}>
                          <Button type="text" danger size="small" icon={<DeleteOutlined />} />
                        </Popconfirm>
                      ),
                    },
                  ]}
                />
              </Space>
            ),
          },
        ]}
      />
    </Card>
    </div>
  );
};
