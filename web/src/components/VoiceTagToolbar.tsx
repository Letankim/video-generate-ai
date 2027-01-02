import React, { useState } from 'react';
import { Tag, Tooltip, Typography } from 'antd';
import { DownOutlined, RightOutlined, SoundOutlined } from '@ant-design/icons';

interface Props {
  onInsert: (token: string) => void;
}

const QUICK_TAGS: { token: string; label: string; color: string; tip: string }[] = [
  { token: '[vui]', label: '[vui]', color: 'gold', tip: 'Giọng tươi sáng, hào hứng (ẩn khỏi phụ đề)' },
  { token: '[buồn]', label: '[buồn]', color: 'blue', tip: 'Giọng trầm lắng, sâu hơn (ẩn khỏi phụ đề)' },
  { token: '[giận]', label: '[giận]', color: 'red', tip: 'Nhấn mạnh dứt khoát, kịch tính (ẩn khỏi phụ đề)' },
  { token: '[ngạc nhiên]', label: '[ngạc nhiên]', color: 'orange', tip: 'Lên giọng bất ngờ (ẩn khỏi phụ đề)' },
  { token: '[dịu dàng]', label: '[dịu dàng]', color: 'pink', tip: 'Ấm áp, nhẹ nhàng tâm sự (ẩn khỏi phụ đề)' },
  { token: '[cười nhẹ]', label: '[cười nhẹ]', color: 'cyan', tip: 'Tiếng cười mỉm thật (ẩn khỏi phụ đề)' },
  { token: '[cười lớn]', label: '[cười lớn]', color: 'lime', tip: 'Tiếng cười sảng khoái thật (ẩn khỏi phụ đề)' },
  { token: '[cười khẩy]', label: '[cười khẩy]', color: 'cyan', tip: 'Cười nhếch/khẩy tự nhiên (ẩn khỏi phụ đề)' },
  { token: '[thở dài]', label: '[thở dài]', color: 'purple', tip: 'Tiếng thở dài thật & nhịp nghỉ sâu (ẩn khỏi phụ đề)' },
  { token: '[hắt xì]', label: '[hắt xì]', color: 'volcano', tip: 'Tiếng hắt xì hài hước thật (ẩn khỏi phụ đề)' },
  { token: '[hét]', label: '[hét]', color: 'red', tip: 'Tiếng hét/la mở màn ấn tượng (ẩn khỏi phụ đề)' },
  { token: '[lắp bắp]', label: '[lắp bắp]', color: 'gold', tip: 'Lặp từ đầu câu tự nhiên như người thật (ẩn khỏi phụ đề)' },
  { token: '[nức nở]', label: '[nức nở]', color: 'blue', tip: 'Tiếng hức/nức nở cảm xúc (ẩn khỏi phụ đề)' },
  { token: '[há hốc]', label: '[há hốc]', color: 'volcano', tip: 'Ngắt nhanh + giọng bất ngờ (ẩn khỏi phụ đề)' },
  { token: '[thì thầm]', label: '[thì thầm]', color: 'magenta', tip: 'Hạ giọng thì thầm bí mật (ẩn khỏi phụ đề)' },
  { token: '[hắng giọng]', label: '[hắng giọng]', color: 'geekblue', tip: 'Dọn giọng nghiêm túc trước ý chính (ẩn khỏi phụ đề)' },
  { token: '[hít thở]', label: '[hít thở]', color: 'geekblue', tip: 'Lấy hơi nhẹ tự nhiên khi chuyển ý (ẩn khỏi phụ đề)' },
  { token: '[nghỉ 0.5s]', label: '[nghỉ 0.5s]', color: 'default', tip: 'Khoảng lặng nửa giây (ẩn khỏi phụ đề)' },
];

export const VoiceTagToolbar: React.FC<Props> = ({ onInsert }) => {
  const [open, setOpen] = useState(false);

  return (
    <div className="voice-tag-bar" style={{ flexDirection: 'column', alignItems: 'stretch', gap: open ? 8 : 0, padding: open ? '8px 10px' : '6px 10px' }}>
      <div
        role="button"
        tabIndex={0}
        onClick={() => setOpen((v) => !v)}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            setOpen((v) => !v);
          }
        }}
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          cursor: 'pointer',
          userSelect: 'none',
        }}
      >
        <Typography.Text type="secondary" style={{ fontSize: 12, display: 'inline-flex', alignItems: 'center', gap: 6 }}>
          <SoundOutlined />
          <span>Thêm sắc thái giọng đọc (tùy chọn)</span>
        </Typography.Text>
        <span style={{ fontSize: 11, color: 'var(--studio-text-secondary, #94a3b8)' }}>
          {open ? <DownOutlined /> : <RightOutlined />}
        </span>
      </div>
      {open && (
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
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
      )}
    </div>
  );
};
