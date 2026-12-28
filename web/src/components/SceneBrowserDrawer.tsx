import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Button, Card, Drawer, Empty, Input, Pagination, Segmented, Space, Tag, Typography } from 'antd';
import { EyeOutlined, PlusOutlined } from '@ant-design/icons';
import { SCENE_TIME_LABELS, SceneTime } from '../data/sceneCatalog';

export interface SceneBrowserItem {
  id: string;
  label: string;
  group: string;
  keyword?: string;
  time?: SceneTime;
  isNew?: boolean;
}

interface Props {
  open: boolean;
  onClose: () => void;
  title: string;
  scenes: SceneBrowserItem[];
  onInsert: (item: SceneBrowserItem) => void;
  insertLabel?: string;
}

declare global {
  interface Window {
    VP_SCENES?: {
      has: (k: string) => boolean;
      render: (k: string, w: number, h: number) => HTMLCanvasElement | null;
      get: (k: string) => any;
    };
  }
}

function loadScriptOnce(src: string): Promise<void> {
  return new Promise((resolve, reject) => {
    const existing = document.querySelector(`script[src="${src}"]`) as HTMLScriptElement | null;
    if (existing) {
      if (existing.dataset.loaded === '1') resolve();
      else existing.addEventListener('load', () => resolve(), { once: true });
      return;
    }
    const s = document.createElement('script');
    s.src = src;
    s.async = false;
    s.onload = () => {
      s.dataset.loaded = '1';
      resolve();
    };
    s.onerror = () => reject(new Error(`Không tải được ${src}`));
    document.head.appendChild(s);
  });
}

const TIME_COLORS: Record<string, string> = {
  sang: 'gold',
  chieu: 'orange',
  hoang_hon: 'volcano',
  dem: 'geekblue',
  mua: 'cyan',
};

const PAGE_SIZE = 24;

export const SceneBrowserDrawer: React.FC<Props> = ({
  open,
  onClose,
  title,
  scenes,
  onInsert,
  insertLabel = 'Chèn',
}) => {
  const [search, setSearch] = useState('');
  const [group, setGroup] = useState('Tất cả');
  const [timeFilter, setTimeFilter] = useState<'all' | SceneTime>('all');
  const [page, setPage] = useState(1);
  const [previewItem, setPreviewItem] = useState<SceneBrowserItem | null>(null);
  const [engineReady, setEngineReady] = useState(false);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  useEffect(() => {
    if (!open) return;
    if (window.VP_SCENES) {
      setEngineReady(true);
      return;
    }
    loadScriptOnce('/shared/scene_data.js')
      .then(() => loadScriptOnce('/shared/scene_engine.js'))
      .then(() => {
        if (window.VP_SCENES) setEngineReady(true);
      })
      .catch(() => setEngineReady(false));
  }, [open]);

  const groups = useMemo(
    () => ['Tất cả', ...Array.from(new Set(scenes.map((s) => s.group)))],
    [scenes]
  );

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    return scenes.filter((sc) => {
      if (group !== 'Tất cả' && sc.group !== group) return false;
      if (timeFilter !== 'all' && sc.time !== timeFilter) return false;
      if (!q) return true;
      return (
        sc.label.toLowerCase().includes(q) ||
        (sc.keyword || '').toLowerCase().includes(q) ||
        sc.group.toLowerCase().includes(q) ||
        sc.id.toLowerCase().includes(q)
      );
    });
  }, [scenes, group, timeFilter, search]);

  useEffect(() => {
    setPage(1);
  }, [search, group, timeFilter]);

  useEffect(() => {
    if (!open || !engineReady || !previewItem || !canvasRef.current || !window.VP_SCENES) return;
    const rawId = previewItem.id.replace(/^proc\//, '');
    if (!window.VP_SCENES.has(rawId)) return;
    const cv = window.VP_SCENES.render(rawId, 520, 290);
    if (!cv) return;
    const ctx = canvasRef.current.getContext('2d');
    if (ctx) {
      ctx.clearRect(0, 0, 520, 290);
      ctx.drawImage(cv, 0, 0, 520, 290);
    }
  }, [open, engineReady, previewItem]);

  const pageItems = filtered.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE);
  const canPreviewSelected = !!(previewItem && engineReady && window.VP_SCENES?.has(previewItem.id.replace(/^proc\//, '')));

  return (
    <Drawer
      title={
        <Space>
          <span>{title}</span>
          <Tag color="blue">{filtered.length}/{scenes.length} bối cảnh</Tag>
        </Space>
      }
      open={open}
      onClose={onClose}
      width={560}
    >
      <Space direction="vertical" size={10} style={{ width: '100%' }}>
        <Input.Search
          allowClear
          placeholder="Tìm theo địa điểm, ngách, góc máy (vd: phòng họp kính, chợ đêm, tòa án, spa...)"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        <Segmented
          block
          size="small"
          value={timeFilter}
          onChange={(v) => setTimeFilter(v as any)}
          options={[
            { value: 'all', label: 'Mọi lúc' },
            { value: 'sang', label: 'Sáng' },
            { value: 'chieu', label: 'Chiều' },
            { value: 'hoang_hon', label: 'Hoàng hôn' },
            { value: 'dem', label: 'Đêm' },
            { value: 'mua', label: 'Mưa' },
          ]}
        />

        <div style={{ maxHeight: 112, overflowY: 'auto', display: 'flex', flexWrap: 'wrap', gap: 6 }}>
          {groups.map((grp) => (
            <Tag.CheckableTag
              key={grp}
              checked={group === grp}
              onChange={() => setGroup(grp)}
              style={{ border: '1px solid rgba(148,163,184,.35)', borderRadius: 6, padding: '2px 8px', margin: 0 }}
            >
              {grp}
            </Tag.CheckableTag>
          ))}
        </div>

        {canPreviewSelected && previewItem && (
          <Card size="small" bodyStyle={{ padding: 8 }}>
            <canvas
              ref={canvasRef}
              width={520}
              height={290}
              style={{ width: '100%', height: 'auto', borderRadius: 8, display: 'block', background: '#0f172a' }}
            />
            <Space style={{ width: '100%', justifyContent: 'space-between', marginTop: 8 }}>
              <div>
                <Typography.Text strong>{previewItem.label}</Typography.Text>
                <Typography.Text type="secondary" style={{ display: 'block', fontSize: 12 }}>
                  {previewItem.group}
                </Typography.Text>
              </div>
              <Button
                type="primary"
                size="small"
                icon={<PlusOutlined />}
                onClick={() => onInsert(previewItem)}
              >
                {insertLabel}
              </Button>
            </Space>
          </Card>
        )}

        {pageItems.length === 0 ? (
          <Empty description="Không tìm thấy bối cảnh phù hợp" />
        ) : (
          <Space direction="vertical" size={8} style={{ width: '100%' }}>
            {pageItems.map((sc) => {
              const hasLive = engineReady && !!window.VP_SCENES?.has(sc.id.replace(/^proc\//, ''));
              return (
                <Card size="small" key={sc.id} bodyStyle={{ padding: '8px 12px' }}>
                  <Space style={{ width: '100%', justifyContent: 'space-between' }} align="center">
                    <div style={{ minWidth: 0 }}>
                      <Space size={4} wrap>
                        <Typography.Text strong style={{ fontSize: 13 }}>{sc.label}</Typography.Text>
                        {sc.time && (
                          <Tag color={TIME_COLORS[sc.time] || 'default'} style={{ margin: 0, fontSize: 11 }}>
                            {SCENE_TIME_LABELS[sc.time]}
                          </Tag>
                        )}
                      </Space>
                      <Typography.Text type="secondary" style={{ display: 'block', fontSize: 11.5 }}>
                        {sc.group} · <code>{sc.keyword ? `CẢNH: ${sc.keyword}` : sc.id}</code>
                      </Typography.Text>
                    </div>
                    <Space size={4}>
                      {hasLive && (
                        <Button
                          size="small"
                          icon={<EyeOutlined />}
                          onClick={() => setPreviewItem(sc)}
                          title="Xem thử bối cảnh"
                        />
                      )}
                      <Button
                        size="small"
                        type="primary"
                        ghost
                        onClick={() => onInsert(sc)}
                      >
                        {insertLabel}
                      </Button>
                    </Space>
                  </Space>
                </Card>
              );
            })}
          </Space>
        )}

        {filtered.length > PAGE_SIZE && (
          <div style={{ display: 'flex', justifyContent: 'center', marginTop: 8 }}>
            <Pagination
              size="small"
              current={page}
              pageSize={PAGE_SIZE}
              total={filtered.length}
              showSizeChanger={false}
              onChange={setPage}
            />
          </div>
        )}
      </Space>
    </Drawer>
  );
};
