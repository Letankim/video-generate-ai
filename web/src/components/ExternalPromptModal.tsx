import React, { useMemo, useState } from 'react';
import {
  Alert,
  Button,
  Collapse,
  Input,
  Modal,
  Segmented,
  Space,
  Steps,
  Typography,
  message,
} from 'antd';
import {
  CheckOutlined,
  CopyOutlined,
  ExportOutlined,
  ImportOutlined,
} from '@ant-design/icons';
import { buildExternalAIPrompt, PromptBuilderOptions } from '../lib/promptBuilder';
import { MusicTrack } from '../lib/api';

interface Props {
  open: boolean;
  onClose: () => void;
  engine: PromptBuilderOptions['engine'];
  musicList?: MusicTrack[];
  onApplyScript?: (script: string) => void;
  defaultTopic?: string;
  isJsonOutput?: boolean;
}

const TOPIC_PLACEHOLDERS: Record<PromptBuilderOptions['engine'], string> = {
  kich_tinh: 'VD: Sếp gài bẫy nhân viên giỏi nhưng bị lật ngược thế cờ ngay trong buổi họp cổ đông...',
  ke_chuyen: 'VD: Câu chuyện 5 năm từ căn phòng trọ chật chội tới căn nhà đầu tiên...',
  vetay: 'VD: Tại sao càng cố làm hoàn hảo bạn lại càng hay trì hoãn?',
  ban_tin: 'VD: Làn sóng AI tự động hóa đang thay đổi ngành sáng tạo nội dung ra sao?',
  triet_ly: 'VD: Đừng cố giữ cửa cho một căn phòng đã không còn ai chờ mình...',
  anime: 'VD: Chiều mưa cuối hẻm cũ và lời hẹn bị bỏ quên của tuổi thanh xuân...',
};

function stripCodeFences(raw: string): string {
  const s = (raw || '').trim();
  const m = s.match(/```[a-zA-Z0-9_-]*\s*\n([\s\S]*?)```/);
  return (m ? m[1] : s).trim();
}

export const ExternalPromptModal: React.FC<Props> = ({
  open,
  onClose,
  engine,
  musicList,
  onApplyScript,
  defaultTopic = '',
  isJsonOutput = false,
}) => {
  const [topic, setTopic] = useState(defaultTopic);
  const [durationSec, setDurationSec] = useState<number>(60);
  const [extraNotes, setExtraNotes] = useState('');
  const [pasted, setPasted] = useState('');
  const [copied, setCopied] = useState(false);

  const generatedPrompt = useMemo(
    () =>
      buildExternalAIPrompt({
        engine,
        topic: topic.trim() || undefined,
        durationSec,
        extraNotes: extraNotes.trim() || undefined,
        musicList,
      }),
    [engine, topic, durationSec, extraNotes, musicList]
  );

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(generatedPrompt);
      setCopied(true);
      message.success('Đã chép Prompt kèm chủ đề! Giờ bạn dán sang ChatGPT / Gemini / Claude nhé.');
      window.setTimeout(() => setCopied(false), 3000);
    } catch {
      message.error('Trình duyệt không cho phép copy tự động, hãy mở xem Prompt để copy thủ công.');
    }
  };

  const handleApplyPasted = () => {
    const cleaned = stripCodeFences(pasted);
    if (!cleaned || cleaned.length < 15) {
      message.warning(isJsonOutput ? 'Hãy dán đoạn JSON kịch bản do AI trả về.' : 'Hãy dán nội dung kịch bản do AI trả về.');
      return;
    }
    if (onApplyScript) {
      onApplyScript(cleaned);
      setPasted('');
      onClose();
    }
  };

  const currentStep = pasted.trim() ? 2 : copied ? 1 : 0;

  return (
    <Modal
      open={open}
      onCancel={onClose}
      title="Chép Prompt tạo kịch bản bằng AI bên ngoài"
      width={680}
      footer={[
        <Button key="close" onClick={onClose}>
          Đóng
        </Button>,
      ]}
    >
      <Space direction="vertical" size={14} style={{ width: '100%' }}>
        <Steps
          size="small"
          current={currentStep}
          items={[
            { title: 'Nhập chủ đề' },
            { title: 'Copy gửi AI' },
            { title: 'Dán kịch bản về' },
          ]}
        />

        {/* Bước 1 */}
        <div>
          <Typography.Text strong style={{ display: 'block', marginBottom: 6 }}>
            Bước 1: Nhập chủ đề kịch bản bạn muốn tạo
          </Typography.Text>
          <Input.TextArea
            rows={2}
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder={TOPIC_PLACEHOLDERS[engine]}
          />
          <Space wrap size={10} style={{ marginTop: 8, width: '100%', justifyContent: 'space-between' }}>
            <Space size={8}>
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>Thời lượng:</Typography.Text>
              <Segmented
                size="small"
                value={durationSec}
                onChange={(v) => setDurationSec(Number(v))}
                options={[
                  { value: 30, label: '30 giây' },
                  { value: 60, label: '60 giây' },
                  { value: 90, label: '90 giây' },
                ]}
              />
            </Space>
            <Input
              size="small"
              value={extraNotes}
              onChange={(e) => setExtraNotes(e.target.value)}
              placeholder="Ghi chú thêm (giọng hài, căng thẳng...)"
              style={{ width: 250, maxWidth: '100%' }}
            />
          </Space>
        </div>

        {/* Bước 2 */}
        <div
          style={{
            padding: 12,
            borderRadius: 10,
            border: '1px solid rgba(148,163,184,0.25)',
            background: 'rgba(59,130,246,0.06)',
          }}
        >
          <Typography.Text strong style={{ display: 'block', marginBottom: 8 }}>
            Bước 2: Bấm sao chép Prompt &amp; gửi cho AI bất kỳ (miễn phí)
          </Typography.Text>
          <Space wrap>
            <Button
              type="primary"
              size="large"
              icon={copied ? <CheckOutlined /> : <CopyOutlined />}
              onClick={handleCopy}
            >
              {copied ? 'Đã sao chép Prompt!' : 'Sao chép Prompt (kèm chủ đề)'}
            </Button>
            <Button size="small" icon={<ExportOutlined />} href="https://chatgpt.com" target="_blank" rel="noreferrer">
              Mở ChatGPT
            </Button>
            <Button size="small" icon={<ExportOutlined />} href="https://gemini.google.com" target="_blank" rel="noreferrer">
              Mở Gemini
            </Button>
            <Button size="small" icon={<ExportOutlined />} href="https://claude.ai" target="_blank" rel="noreferrer">
              Mở Claude
            </Button>
          </Space>
          <Alert
            type="info"
            showIcon
            style={{ marginTop: 10 }}
            message="Hướng dẫn nhanh"
            description="Mở ChatGPT / Gemini / Claude → Dán Prompt (Ctrl+V) và bấm Gửi → Copy toàn bộ kịch bản AI viết ra → Quay lại Bước 3 bên dưới để dán vào Studio."
          />
          <Collapse
            size="small"
            style={{ marginTop: 8 }}
            items={[
              {
                key: 'preview',
                label: 'Xem nội dung Prompt sẽ copy (tự động kèm đủ bối cảnh, nhân vật, nhạc nền)',
                children: (
                  <Input.TextArea
                    readOnly
                    rows={6}
                    value={generatedPrompt}
                    style={{ fontSize: 12, fontFamily: 'monospace' }}
                  />
                ),
              },
            ]}
          />
        </div>

        {/* Bước 3 */}
        {onApplyScript && (
          <div>
            <Typography.Text strong style={{ display: 'block', marginBottom: 6 }}>
              Bước 3: Dán kịch bản AI trả về vào đây rồi bấm đưa vào Studio
            </Typography.Text>
            <Input.TextArea
              rows={4}
              value={pasted}
              onChange={(e) => setPasted(e.target.value)}
              placeholder={
                isJsonOutput
                  ? 'Dán toàn bộ đoạn JSON mà AI trả về vào đây...'
                  : 'Dán toàn bộ kịch bản AI trả về vào đây (hệ thống tự lọc dấu ``` thừa)...'
              }
            />
            <Button
              type="primary"
              block
              icon={<ImportOutlined />}
              style={{ marginTop: 8 }}
              onClick={handleApplyPasted}
            >
              {isJsonOutput ? 'Nạp JSON vào Timeline' : 'Đưa kịch bản vào Studio'}
            </Button>
          </div>
        )}
      </Space>
    </Modal>
  );
};
