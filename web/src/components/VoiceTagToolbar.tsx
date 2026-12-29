import React from 'react';
import { Tag, Tooltip, Typography } from 'antd';
import { SoundOutlined } from '@ant-design/icons';

interface Props {
  onInsert: (token: string) => void;
}

const QUICK_TAGS: { token: string; label: string; color: string; tip: string }[] = [
  { token: '[vui]', label: '[vui]', color: 'gold', tip: 'Giọng hào hứng, tươi sáng' },
  { token: '[buồn]', label: '[buồn]', color: 'blue', tip: 'Giọng lắng buồn, cảm xúc' },
  { token: '[giận]', label: '[giận]', color: 'red', tip: 'Giọng mạnh mẽ, kịch tính' },
  { token: '[ngạc nhiên]', label: '[ngạc nhiên]', color: 'orange', tip: 'Giọng bất ngờ, bật nhấn' },
  { token: '[dịu dàng]', label: '[dịu dàng]', color: 'pink', tip: 'Giọng ấm áp, nhẹ nhàng' },
  { token: '[cười]', label: '[cười] / haha', color: 'lime', tip: 'Tiếng cười tự nhiên (VieNeu gốc / Vina Ha ha)' },
  { token: '[thở dài]', label: '[thở dài]', color: 'purple', tip: 'Tiếng thở dài (VieNeu gốc / Vina Haizz)' },
  { token: '[hắng giọng]', label: '[hắng giọng]', color: 'cyan', tip: 'Hắng giọng (VieNeu gốc / Vina Khụ)' },
  { token: '[nghỉ 0.5s]', label: '[nghỉ 0.5s]', color: 'default', tip: 'Chèn khoảng lặng nửa giây kịch tính' },
];

export const VoiceTagToolbar: React.FC<Props> = ({ onInsert }) => (
  <div className="voice-tag-bar">
    <Typography.Text type="secondary" style={{ fontSize: 11.5, marginRight: 4, display: 'inline-flex', alignItems: 'center', gap: 4 }}>
      <SoundOutlined /> Chèn sắc thái giọng:
    </Typography.Text>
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
