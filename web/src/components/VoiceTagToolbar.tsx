import React from 'react';
import { Tag, Tooltip, Typography } from 'antd';
import { SoundOutlined } from '@ant-design/icons';

interface Props {
  onInsert: (token: string) => void;
}

const QUICK_TAGS: { token: string; label: string; color: string; tip: string }[] = [
  { token: '[vui]', label: '[vui]', color: 'gold', tip: 'Nhịp tươi sáng, giữ nguyên giọng đang chọn (ẩn khỏi phụ đề)' },
  { token: '[buồn]', label: '[buồn]', color: 'blue', tip: 'Nhịp trầm lắng, giữ nguyên giọng đang chọn (ẩn khỏi phụ đề)' },
  { token: '[giận]', label: '[giận]', color: 'red', tip: 'Nhấn mạnh, dứt khoát, giữ nguyên giọng đang chọn (ẩn khỏi phụ đề)' },
  { token: '[ngạc nhiên]', label: '[ngạc nhiên]', color: 'orange', tip: 'Nhịp nhanh, nhấn bất ngờ (ẩn khỏi phụ đề)' },
  { token: '[dịu dàng]', label: '[dịu dàng]', color: 'pink', tip: 'Nhịp ấm áp, nhẹ nhàng (ẩn khỏi phụ đề)' },
  { token: '[nghiêm túc]', label: '[nghiêm túc]', color: 'geekblue', tip: 'Giọng chững chạc, rõ ràng (ẩn khỏi phụ đề)' },
  { token: '[cười]', label: '[cười]', color: 'lime', tip: 'Tạo sắc thái vui (VieNeu có tiếng cười gốc; ẩn khỏi phụ đề)' },
  { token: '[thở dài]', label: '[thở dài]', color: 'purple', tip: 'Nhịp chậm lắng (VieNeu có tiếng thở dài gốc; ẩn khỏi phụ đề)' },
  { token: '[nghỉ 0.5s]', label: '[nghỉ 0.5s]', color: 'default', tip: 'Chèn khoảng lặng nửa giây (ẩn khỏi phụ đề)' },
];

export const VoiceTagToolbar: React.FC<Props> = ({ onInsert }) => (
  <div className="voice-tag-bar">
    <Tooltip title="Mọi thẻ [...] chỉ điều chỉnh nhịp/sắc thái ngầm — KHÔNG hiện lên phụ đề và KHÔNG đổi giọng đọc đã chọn.">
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
