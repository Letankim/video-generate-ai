import React from 'react';
import { Tag, Tooltip, Typography } from 'antd';
import { SoundOutlined } from '@ant-design/icons';

interface Props {
  onInsert: (token: string) => void;
}

const QUICK_TAGS: { token: string; label: string; color: string; tip: string }[] = [
  { token: '[vui]', label: '[vui]', color: 'gold', tip: 'Sắc thái tươi sáng neural gốc trên Vina-TTS (giữ 1 người đọc) & chỉnh nhịp trên Edge/VieNeu' },
  { token: '[buồn]', label: '[buồn]', color: 'blue', tip: 'Sắc thái trầm lắng neural gốc trên Vina-TTS & chỉnh nhịp chậm sâu trên Edge/VieNeu' },
  { token: '[giận]', label: '[giận]', color: 'red', tip: 'Nhấn mạnh dứt khoát kịch tính (neural gốc Vina-TTS, ẩn khỏi phụ đề)' },
  { token: '[ngạc nhiên]', label: '[ngạc nhiên]', color: 'orange', tip: 'Lên giọng bất ngờ (neural gốc Vina-TTS, ẩn khỏi phụ đề)' },
  { token: '[dịu dàng]', label: '[dịu dàng]', color: 'pink', tip: 'Ấm áp nhẹ nhàng tâm sự (neural gốc Vina-TTS, ẩn khỏi phụ đề)' },
  { token: '[thở dài]', label: '[thở dài]', color: 'purple', tip: 'VieNeu: tiếng thở dài neural thật · Vina/Edge: khoảng nghỉ sâu + chuyển sắc thái buồn (ẩn khỏi phụ đề)' },
  { token: '[cười nhẹ]', label: '[cười nhẹ]', color: 'cyan', tip: 'VieNeu: tiếng cười neural thật · Vina/Edge: nhịp ngắt nhẹ + chuyển sắc thái vui (ẩn khỏi phụ đề)' },
  { token: '[cười]', label: '[cười]', color: 'lime', tip: 'VieNeu: tiếng cười neural thật · Vina/Edge: nhịp ngắt + chuyển sắc thái vui tươi (ẩn khỏi phụ đề)' },
  { token: '[há hốc]', label: '[há hốc]', color: 'volcano', tip: 'Khoảng ngắt nhanh + chuyển sắc thái ngạc nhiên (ẩn khỏi phụ đề)' },
  { token: '[thì thầm]', label: '[thì thầm]', color: 'magenta', tip: 'Hạ giọng thì thầm bí mật / căng thẳng (ElevenLabs v3 · Vina · Edge · ẩn khỏi phụ đề)' },
  { token: '[hắng giọng]', label: '[hắng giọng]', color: 'geekblue', tip: 'Dọn giọng nghiêm túc trước tuyên bố (ElevenLabs v3 · VieNeu · Vina · Edge · ẩn khỏi phụ đề)' },
  { token: '[hít thở]', label: '[hít thở]', color: 'geekblue', tip: 'Chèn khoảng lấy hơi nhẹ tự nhiên khi chuyển ý (ẩn khỏi phụ đề)' },
  { token: '[nghỉ 0.5s]', label: '[nghỉ 0.5s]', color: 'default', tip: 'Chèn khoảng lặng nửa giây (ẩn khỏi phụ đề)' },
];

export const VoiceTagToolbar: React.FC<Props> = ({ onInsert }) => (
  <div className="voice-tag-bar">
    <Tooltip title="ElevenLabs v3: diễn xuất đầy đủ [cười], [thở dài], [thì thầm], [há hốc]. Vina-TTS: 5 sắc thái neural gốc giữ 1 giọng + hơi thở/cười. VieNeu-TTS: [cười], [thở dài], [hắng giọng] gốc. Mọi thẻ [...] đều ẩn 100% khỏi phụ đề.">
      <Typography.Text type="secondary" style={{ fontSize: 11.5, marginRight: 4, display: 'inline-flex', alignItems: 'center', gap: 4, cursor: 'help' }}>
        <SoundOutlined /> Sắc thái ngầm:
      </Typography.Text>
    </Tooltip>
    {QUICK_TAGS.map((t) => (
      <Tooltip key={t.token} title={t.tip}>
        <Tag
          color={t.color}
          style={{ cursor: 'pointer', margin: 0, fontSize: 11.5, userSelect: 'none' }}
          onClick={() => onInsert(t.token)}
        >
          {t.label}
        </Tag>
      </Tooltip>
    ))}
  </div>
);
