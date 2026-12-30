import React, { useMemo, useState } from 'react';
import { Button, Drawer, Empty, Input, Space, Tag, Typography } from 'antd';
import { AppstoreOutlined, PlusOutlined, SearchOutlined } from '@ant-design/icons';
import { COMPONENT_DOMAINS, SKETCH_COMPONENTS, SketchComponentItem } from '../data/componentCatalog';

interface Props {
  open: boolean;
  onClose: () => void;
  onInsert: (item: SketchComponentItem) => void;
}

const PALETTE_DOT: Record<string, string> = {
  psych: '#9b76d6',
  finance: '#24a278',
  tech: '#3880e0',
  business: '#34568b',
  marketing: '#e87044',
  health: '#de5c68',
  education: '#e29c26',
  legal: '#705848',
  realestate: '#c6663e',
  food: '#d88034',
  eco: '#40a85c',
  lifestyle: '#d66894',
  heritage: '#c43830',
  parenting: '#ea885c',
  craft: '#3e6c92',
  mindful: '#4c9a8e',
  civic: '#2c5ca8',
  creator: '#e04876',
  quant: '#189484',
  cinema: '#8a4cc6',
};

const STATE_LABEL: Record<string, { label: string; color: string }> = {
  default: { label: 'Chuẩn', color: 'default' },
  rise: { label: 'Tăng', color: 'green' },
  drop: { label: 'Giảm', color: 'red' },
  alert: { label: 'Cảnh báo', color: 'orange' },
  loop: { label: 'Vòng lặp', color: 'purple' },
  lock: { label: 'Khóa', color: 'volcano' },
  spark: { label: 'Giải pháp', color: 'cyan' },
  timer: { label: 'Thời gian', color: 'blue' },
  split: { label: 'So sánh', color: 'geekblue' },
  shield: { label: 'Bảo vệ', color: 'lime' },
  drain: { label: 'Suy giảm', color: 'magenta' },
  target: { label: 'Trọng tâm', color: 'gold' },
  paper_cut: { label: 'Giấy cắt 2.5D', color: 'gold' },
  speech: { label: 'Hội thoại', color: 'cyan' },
  crown: { label: 'Đỉnh cao', color: 'orange' },
  stamp: { label: 'Chứng thực', color: 'red' },
};

const PAGE_SIZE = 48;

export const ComponentBrowserDrawer: React.FC<Props> = ({ open, onClose, onInsert }) => {
  const [query, setQuery] = useState('');
  const [domain, setDomain] = useState<string>('all');
  const [limit, setLimit] = useState(PAGE_SIZE);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return SKETCH_COMPONENTS.filter((it) => {
      if (domain !== 'all' && it.domain !== domain) return false;
      if (!q) return true;
      return (
        it.name.toLowerCase().includes(q) ||
        it.id.toLowerCase().includes(q) ||
        it.domainLabel.toLowerCase().includes(q) ||
        it.keywords.toLowerCase().includes(q)
      );
    });
  }, [query, domain]);

  const visible = filtered.slice(0, limit);

  return (
    <Drawer
      title={
        <Space>
          <AppstoreOutlined />
          <span>Kho thành phần vẽ tay ({SKETCH_COMPONENTS.length.toLocaleString('vi-VN')} hình · {COMPONENT_DOMAINS.length} lĩnh vực)</span>
        </Space>
      }
      open={open}
      onClose={onClose}
      width={660}
    >
      <Space direction="vertical" size={12} style={{ width: '100%' }}>
        <Input
          allowClear
          prefix={<SearchOutlined />}
          placeholder="Tìm theo chủ đề, lĩnh vực, từ khóa (vd: não bộ, lãi kép, AI, giấc ngủ, mua nhà...)"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setLimit(PAGE_SIZE);
          }}
        />

        <div className="scene-group-strip">
          <Tag
            color={domain === 'all' ? 'blue' : undefined}
            style={{ cursor: 'pointer', margin: 0, flexShrink: 0 }}
            onClick={() => {
              setDomain('all');
              setLimit(PAGE_SIZE);
            }}
          >
            Tất cả ({SKETCH_COMPONENTS.length.toLocaleString('vi-VN')})
          </Tag>
          {COMPONENT_DOMAINS.map((dm) => (
            <Tag
              key={dm.id}
              color={domain === dm.id ? 'blue' : undefined}
              style={{ cursor: 'pointer', margin: 0, flexShrink: 0 }}
              onClick={() => {
                setDomain(dm.id);
                setLimit(PAGE_SIZE);
              }}
            >
              <span
                style={{
                  width: 8,
                  height: 8,
                  borderRadius: '50%',
                  background: PALETTE_DOT[dm.palette] || '#3880e0',
                  display: 'inline-block',
                  marginRight: 5,
                }}
              />
              {dm.label} ({dm.count})
            </Tag>
          ))}
        </div>

        <Typography.Text type="secondary" style={{ fontSize: 12 }}>
          Đang hiện <strong>{visible.length}</strong> / <strong>{filtered.length.toLocaleString('vi-VN')}</strong> thành phần. Bấm <strong>+ Chèn</strong> để gắn mã <code>@ten_thanh_phan</code> vào tiêu đề ô vẽ (hệ thống cũng tự động chọn hình phù hợp nếu không gắn mã).
        </Typography.Text>

        {visible.length === 0 ? (
          <Empty description="Không tìm thấy thành phần phù hợp." />
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {visible.map((it) => {
              const st = STATE_LABEL[it.state] || STATE_LABEL.default;
              return (
                <div
                  key={it.id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                    padding: '9px 12px',
                    borderRadius: 10,
                    border: '1px solid var(--studio-border, rgba(148,163,184,0.22))',
                    background: 'rgba(148,163,184,0.04)',
                  }}
                >
                  <div
                    style={{
                      width: 12,
                      height: 36,
                      borderRadius: 6,
                      background: PALETTE_DOT[it.palette] || '#3880e0',
                      flexShrink: 0,
                    }}
                  />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <Typography.Text strong style={{ display: 'block', fontSize: 13 }} ellipsis>
                      {it.name}
                    </Typography.Text>
                    <Space size={[4, 4]} wrap style={{ marginTop: 3 }}>
                      <Tag bordered={false} style={{ margin: 0, fontSize: 10.5 }}>{it.domainLabel}</Tag>
                      <Tag color={st.color} style={{ margin: 0, fontSize: 10.5 }}>{st.label}</Tag>
                      {it.badge && <Tag color="gold" style={{ margin: 0, fontSize: 10.5 }}>{it.badge}</Tag>}
                      <Tag
                        style={{
                          margin: 0,
                          fontSize: 10.5,
                          fontFamily: 'Consolas, monospace',
                          maxWidth: 210,
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                        }}
                      >
                        @{it.id}
                      </Tag>
                    </Space>
                  </div>
                  <Button
                    size="small"
                    type="primary"
                    icon={<PlusOutlined />}
                    onClick={() => onInsert(it)}
                  >
                    Chèn
                  </Button>
                </div>
              );
            })}
          </div>
        )}

        {visible.length < filtered.length && (
          <Button block onClick={() => setLimit((n) => n + PAGE_SIZE)}>
            Xem thêm ({(filtered.length - visible.length).toLocaleString('vi-VN')} thành phần còn lại)
          </Button>
        )}
      </Space>
    </Drawer>
  );
};
