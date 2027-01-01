import React, { useCallback, useEffect, useState } from 'react';
import { Alert, Button, Col, Form, Row, Select, Slider, Space, Switch, Tag, Typography } from 'antd';
import { PictureOutlined, ReloadOutlined, SettingOutlined } from '@ant-design/icons';
import {
  ChannelProfile,
  fetchChannels,
  WATERMARK_POSITION_OPTIONS,
  WatermarkPosition,
  WatermarkSelection,
} from '../lib/api';

interface Props {
  value: WatermarkSelection;
  onChange: (next: WatermarkSelection) => void;
  onOpenSettings?: () => void;
}

const CHECKER_BG: React.CSSProperties = {
  backgroundImage:
    'linear-gradient(45deg, rgba(148,163,184,0.16) 25%, transparent 25%), ' +
    'linear-gradient(-45deg, rgba(148,163,184,0.16) 25%, transparent 25%), ' +
    'linear-gradient(45deg, transparent 75%, rgba(148,163,184,0.16) 75%), ' +
    'linear-gradient(-45deg, transparent 75%, rgba(148,163,184,0.16) 75%)',
  backgroundSize: '12px 12px',
  backgroundPosition: '0 0, 0 6px, 6px -6px, -6px 0',
};

export const WatermarkSelector: React.FC<Props> = ({ value, onChange, onOpenSettings }) => {
  const [channels, setChannels] = useState<ChannelProfile[]>([]);
  const [loading, setLoading] = useState(false);
  const [failedLogos, setFailedLogos] = useState<Record<string, boolean>>({});

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const list = await fetchChannels();
      setChannels(list);
      setFailedLogos({});
    } catch {
      setChannels([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  // Auto-select first channel if watermark is turned on and current selection is empty/missing
  useEffect(() => {
    if (!value.enabled || channels.length === 0) return;
    const exists = channels.some((c) => c.id === value.channel_id);
    if (!exists) {
      const first = channels[0];
      onChange({
        ...value,
        channel_id: first.id,
        position: first.defaultPosition,
        opacity: first.defaultOpacity,
        scale: first.defaultScale,
      });
    }
  }, [value.enabled, value.channel_id, channels]);

  const selected = channels.find((c) => c.id === value.channel_id) || null;

  const handleToggle = (enabled: boolean) => {
    if (enabled && !value.channel_id && channels.length > 0) {
      const first = channels[0];
      onChange({
        enabled: true,
        channel_id: first.id,
        position: first.defaultPosition,
        opacity: first.defaultOpacity,
        scale: first.defaultScale,
      });
    } else {
      onChange({ ...value, enabled });
    }
  };

  const handleSelectChannel = (chId: string) => {
    const ch = channels.find((c) => c.id === chId);
    if (ch) {
      onChange({
        ...value,
        channel_id: ch.id,
        position: ch.defaultPosition,
        opacity: ch.defaultOpacity,
        scale: ch.defaultScale,
      });
    } else {
      onChange({ ...value, channel_id: chId });
    }
  };

  return (
    <div
      style={{
        border: '1px solid rgba(148,163,184,0.25)',
        borderRadius: 10,
        padding: '10px 12px',
        marginBottom: 14,
        background: 'rgba(148,163,184,0.05)',
      }}
    >
      <Space style={{ width: '100%', justifyContent: 'space-between', marginBottom: value.enabled ? 10 : 0 }}>
        <Space size={6}>
          <PictureOutlined style={{ color: '#c48f36' }} />
          <Typography.Text strong>Chèn logo watermark kênh</Typography.Text>
        </Space>
        <Switch
          checked={value.enabled}
          onChange={handleToggle}
          checkedChildren="Bật"
          unCheckedChildren="Tắt"
        />
      </Space>

      {value.enabled && (
        <>
          {channels.length === 0 ? (
            <Alert
              type="info"
              showIcon
              message="Chưa có kênh watermark nào"
              description={
                <Space direction="vertical" size={6} style={{ width: '100%' }}>
                  <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                    Vào Cài đặt → Quản lý Kênh &amp; Logo Watermark để tạo kênh và tải logo PNG trong suốt.
                  </Typography.Text>
                  <Space wrap>
                    {onOpenSettings && (
                      <Button size="small" type="primary" icon={<SettingOutlined />} onClick={onOpenSettings}>
                        Mở Cài đặt Kênh
                      </Button>
                    )}
                    <Button size="small" icon={<ReloadOutlined />} loading={loading} onClick={load}>
                      Tải lại
                    </Button>
                  </Space>
                </Space>
              }
            />
          ) : (
            <Space direction="vertical" size={8} style={{ width: '100%' }}>
              <Space style={{ width: '100%' }} align="center">
                <Select
                  style={{ flex: 1, minWidth: 160 }}
                  loading={loading}
                  value={selected ? selected.id : undefined}
                  onChange={handleSelectChannel}
                  placeholder="Chọn kênh watermark..."
                  popupMatchSelectWidth={false}
                  options={channels.map((ch) => ({
                    value: ch.id,
                    label: (
                      <Space size={8}>
                        {ch.hasLogo && !failedLogos[ch.logoUrl] ? (
                          <img
                            key={ch.logoUrl}
                            src={ch.logoUrl}
                            alt={ch.name}
                            onError={() => setFailedLogos((prev) => ({ ...prev, [ch.logoUrl]: true }))}
                            style={{ width: 28, height: 18, objectFit: 'contain', borderRadius: 3, background: '#0f172a', padding: 1 }}
                          />
                        ) : (
                          <Tag style={{ margin: 0, fontSize: 10 }}>Chữ</Tag>
                        )}
                        <span>{ch.name}</span>
                      </Space>
                    ),
                  }))}
                />
                <Button size="small" icon={<ReloadOutlined />} loading={loading} onClick={load} title="Tải lại danh sách kênh" />
                {onOpenSettings && (
                  <Button size="small" icon={<SettingOutlined />} onClick={onOpenSettings} title="Quản lý kênh & logo" />
                )}
              </Space>

              {selected && (
                <div
                  style={{
                    ...CHECKER_BG,
                    backgroundColor: '#111318',
                    borderRadius: 8,
                    padding: '8px 12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    gap: 10,
                    minHeight: 46,
                  }}
                >
                  {selected.hasLogo && !failedLogos[selected.logoUrl] ? (
                    <img
                      key={selected.logoUrl}
                      src={selected.logoUrl}
                      alt={selected.name}
                      onError={() => setFailedLogos((prev) => ({ ...prev, [selected.logoUrl]: true }))}
                      style={{
                        maxHeight: 34,
                        maxWidth: '65%',
                        objectFit: 'contain',
                        opacity: value.opacity,
                      }}
                    />
                  ) : (
                    <Tag color="default" style={{ margin: 0, opacity: value.opacity }}>
                      {selected.name}
                    </Tag>
                  )}
                  <Tag bordered={false} style={{ margin: 0, fontSize: 10 }}>
                    {Math.round(value.opacity * 100)}% · {Math.round(value.scale * 100)}%
                  </Tag>
                </div>
              )}

              <Row gutter={[10, 6]}>
                <Col span={24}>
                  <Form.Item label="Vị trí hiển thị" style={{ marginBottom: 4 }}>
                    <Select
                      size="small"
                      value={value.position}
                      onChange={(pos) => onChange({ ...value, position: pos as WatermarkPosition })}
                      options={WATERMARK_POSITION_OPTIONS}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                    Độ rõ: {Math.round(value.opacity * 100)}%
                  </Typography.Text>
                  <Slider
                    min={25}
                    max={100}
                    step={5}
                    value={Math.round(value.opacity * 100)}
                    onChange={(v) => onChange({ ...value, opacity: Number(v) / 100 })}
                    style={{ margin: '4px 0 2px' }}
                  />
                </Col>
                <Col span={12}>
                  <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                    Kích thước: {Math.round(value.scale * 100)}%
                  </Typography.Text>
                  <Slider
                    min={8}
                    max={30}
                    step={1}
                    value={Math.round(value.scale * 100)}
                    onChange={(v) => onChange({ ...value, scale: Number(v) / 100 })}
                    style={{ margin: '4px 0 2px' }}
                  />
                </Col>
              </Row>
            </Space>
          )}
        </>
      )}
    </div>
  );
};
