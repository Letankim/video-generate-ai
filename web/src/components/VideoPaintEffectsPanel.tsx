import React from 'react';
import { Col, Collapse, Form, Row, Select, Space, Switch, Tag, Tooltip, Typography } from 'antd';
import { BgColorsOutlined } from '@ant-design/icons';
import {
  COMMERCIAL_STYLE_PRESETS,
  STUDIO_LOOK_OPTIONS,
  STUDIO_TRANSITION_OPTIONS,
  StudioStyleState,
  SUBTITLE_STYLE_OPTIONS,
} from '../data/studioPresets';

interface Props {
  value: StudioStyleState;
  onChange: (next: StudioStyleState) => void;
  compact?: boolean;
}

export const VideoPaintEffectsPanel: React.FC<Props> = ({ value, onChange }) => {
  const update = (patch: Partial<StudioStyleState>) => onChange({ ...value, ...patch });
  const activeLookLabel =
    STUDIO_LOOK_OPTIONS.find((o) => o.value === value.look)?.label || 'Mặc định';

  return (
    <Collapse
      size="small"
      style={{ marginBottom: 12 }}
      items={[
        {
          key: 'fx',
          label: (
            <Space size={6} style={{ width: '100%', justifyContent: 'space-between' }}>
              <Space size={6}>
                <BgColorsOutlined style={{ fontSize: 14, color: '#d97706' }} />
                <span style={{ fontSize: 13 }}>Hiệu ứng &amp; màu phim (tùy chọn)</span>
              </Space>
              <Tag bordered={false} style={{ margin: 0, fontSize: 11 }}>
                {activeLookLabel}
              </Tag>
            </Space>
          ),
          children: (
            <>
              <Space size={[6, 6]} wrap style={{ marginBottom: 10 }}>
                {COMMERCIAL_STYLE_PRESETS.map((p) => {
                  const active =
                    value.look === p.value.look &&
                    value.transition === p.value.transition &&
                    value.subStyle === p.value.subStyle;
                  return (
                    <Tooltip key={p.id} title={p.desc}>
                      <Tag.CheckableTag
                        checked={active}
                        onChange={() => onChange({ ...p.value })}
                        style={{
                          border: `1px solid ${active ? p.color : 'rgba(148,163,184,0.35)'}`,
                          background: active ? p.color : undefined,
                          color: active ? '#fff' : undefined,
                          borderRadius: 6,
                          padding: '2px 8px',
                          margin: 0,
                          fontSize: 11.5,
                          cursor: 'pointer',
                        }}
                      >
                        {p.label}
                      </Tag.CheckableTag>
                    </Tooltip>
                  );
                })}
              </Space>

              <Row gutter={[10, 8]}>
                <Col span={12}>
                  <Form.Item label="Màu phim" style={{ marginBottom: 6 }}>
                    <Select
                      size="small"
                      value={value.look}
                      onChange={(look) => update({ look })}
                      options={STUDIO_LOOK_OPTIONS}
                      popupMatchSelectWidth={false}
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item label="Chuyển cảnh" style={{ marginBottom: 6 }}>
                    <Select
                      size="small"
                      value={value.transition}
                      onChange={(transition) => update({ transition })}
                      options={STUDIO_TRANSITION_OPTIONS}
                      popupMatchSelectWidth={false}
                    />
                  </Form.Item>
                </Col>
                <Col span={14}>
                  <Form.Item label="Phụ đề" style={{ marginBottom: 0 }}>
                    <Select
                      size="small"
                      value={value.subStyle}
                      onChange={(subStyle) => update({ subStyle })}
                      options={SUBTITLE_STYLE_OPTIONS}
                      popupMatchSelectWidth={false}
                    />
                  </Form.Item>
                </Col>
                <Col span={10}>
                  <Form.Item label="Hiệu ứng" style={{ marginBottom: 0 }}>
                    <Space>
                      <Switch
                        size="small"
                        checked={value.studioFx}
                        onChange={(studioFx) => update({ studioFx })}
                      />
                      <Typography.Text type="secondary" style={{ fontSize: 11.5 }}>
                        {value.studioFx ? 'Bật' : 'Tắt'}
                      </Typography.Text>
                    </Space>
                  </Form.Item>
                </Col>
              </Row>
            </>
          ),
        },
      ]}
    />
  );
};
