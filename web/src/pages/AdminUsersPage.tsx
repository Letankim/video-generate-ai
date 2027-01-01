import React, { useCallback, useEffect, useState } from 'react';
import {
  Alert,
  Button,
  Card,
  Checkbox,
  Col,
  Form,
  Input,
  InputNumber,
  Modal,
  Popconfirm,
  Row,
  Select,
  Space,
  Statistic,
  Switch,
  Table,
  Tag,
  Typography,
  message,
} from 'antd';
import {
  CopyOutlined,
  DatabaseOutlined,
  DeleteOutlined,
  EditOutlined,
  GiftOutlined,
  KeyOutlined,
  LockOutlined,
  PlusOutlined,
  ReloadOutlined,
  ThunderboltOutlined,
  UnlockOutlined,
} from '@ant-design/icons';
import {
  AdminUserRow,
  apiFetch,
  USER_PLAN_OPTIONS,
  UserPlan,
  VIDEO_ENGINE_OPTIONS,
  VideoEngineKey,
} from '../lib/api';

interface AdminStats {
  totalUsers: number;
  adminCount: number;
  trialCount?: number;
  totalVideos: number;
  activeShares: number;
  dbEngine: string;
}

interface CreatedHandover {
  email: string;
  password: string;
  fullName: string;
  plan: UserPlan;
  videoLimit: number | null;
  expiresInDays: number | null;
  allowedEngines: VideoEngineKey[];
}

interface Props {
  currentUserId?: string;
}

function genQuickPassword(): string {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789';
  let out = '';
  for (let i = 0; i < 8; i++) out += chars[Math.floor(Math.random() * chars.length)];
  return out;
}

function formatExpiryShort(expiresAt: string | null | undefined): { text: string; color: string } {
  if (!expiresAt) return { text: 'Không giới hạn ngày', color: 'default' };
  const diffMs = Date.parse(expiresAt) - Date.now();
  const dateStr = new Date(expiresAt).toLocaleDateString('vi-VN');
  if (diffMs <= 0) return { text: `Hết hạn (${dateStr})`, color: 'error' };
  const days = Math.ceil(diffMs / 864e5);
  return { text: `Còn ${days} ngày (${dateStr})`, color: days <= 2 ? 'warning' : 'cyan' };
}

function engineLabelList(engines: VideoEngineKey[] | null | undefined): string {
  if (!engines || engines.length === 0 || engines.length === VIDEO_ENGINE_OPTIONS.length) {
    return 'Tất cả 6 loại video';
  }
  return engines
    .map((k) => VIDEO_ENGINE_OPTIONS.find((x) => x.value === k)?.label || k)
    .join(', ');
}

export const AdminUsersPage: React.FC<Props> = ({ currentUserId }) => {
  const [users, setUsers] = useState<AdminUserRow[]>([]);
  const [allowRegister, setAllowRegister] = useState(true);
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [loading, setLoading] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [createMode, setCreateMode] = useState<'trial' | 'normal'>('trial');
  const [editTarget, setEditTarget] = useState<AdminUserRow | null>(null);
  const [resetTarget, setResetTarget] = useState<AdminUserRow | null>(null);
  const [handover, setHandover] = useState<CreatedHandover | null>(null);
  const [saving, setSaving] = useState(false);
  const [createForm] = Form.useForm();
  const [editForm] = Form.useForm();
  const [resetForm] = Form.useForm();
  const createRoleWatch = Form.useWatch('role', createForm);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await apiFetch<{ users: AdminUserRow[]; allowRegister: boolean; stats: AdminStats }>(
        '/api/admin/users'
      );
      setUsers(res.users || []);
      setAllowRegister(res.allowRegister !== false);
      setStats(res.stats || null);
    } catch (e: any) {
      message.error(e?.message || 'Không tải được danh sách tài khoản.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const openCreateModal = (mode: 'trial' | 'normal') => {
    setCreateMode(mode);
    createForm.resetFields();
    if (mode === 'trial') {
      createForm.setFieldsValue({
        role: 'user',
        plan: 'trial',
        videoLimit: 3,
        expiresInDays: 3,
        password: genQuickPassword(),
        allowedEngines: [],
        note: 'Khách dùng thử',
      });
    } else {
      createForm.setFieldsValue({
        role: 'user',
        plan: 'unlimited',
        videoLimit: null,
        expiresInDays: null,
        password: '',
        allowedEngines: [],
        note: '',
      });
    }
    setCreateOpen(true);
  };

  const openEditModal = (u: AdminUserRow) => {
    setEditTarget(u);
    editForm.setFieldsValue({
      fullName: u.fullName,
      plan: u.plan || 'unlimited',
      videoLimit: u.videoLimit ?? null,
      allowedEngines: u.allowedEngines || [],
      expiresInDays: null,
      clearExpiry: false,
      resetVideosUsed: false,
      note: u.note || '',
    });
  };

  const handleToggleRegister = async (checked: boolean) => {
    try {
      await apiFetch('/api/admin/settings', {
        method: 'POST',
        body: JSON.stringify({ allowRegister: checked }),
      });
      setAllowRegister(checked);
      message.success(checked ? 'Đã bật tự đăng ký tài khoản.' : 'Đã tạm tắt tự đăng ký tài khoản.');
    } catch (e: any) {
      message.error(e?.message || 'Không cập nhật được cài đặt.');
    }
  };

  const handleCreate = async (values: {
    fullName: string;
    email: string;
    password: string;
    role: 'admin' | 'user';
    plan?: UserPlan;
    videoLimit?: number | null;
    expiresInDays?: number | null;
    allowedEngines?: VideoEngineKey[];
    note?: string;
  }) => {
    setSaving(true);
    try {
      const payload = {
        fullName: values.fullName,
        email: values.email,
        password: values.password,
        role: values.role,
        plan: values.role === 'admin' ? 'unlimited' : values.plan || 'trial',
        videoLimit: values.role === 'admin' ? null : values.videoLimit || null,
        expiresInDays: values.role === 'admin' ? null : values.expiresInDays || null,
        allowedEngines: values.role === 'admin' ? [] : values.allowedEngines || [],
        note: values.note || '',
      };
      await apiFetch('/api/admin/users', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      message.success(`Đã tạo tài khoản ${values.email}`);
      setCreateOpen(false);
      setHandover({
        email: values.email,
        password: values.password,
        fullName: values.fullName,
        plan: payload.plan,
        videoLimit: payload.videoLimit,
        expiresInDays: payload.expiresInDays,
        allowedEngines: payload.allowedEngines,
      });
      createForm.resetFields();
      load();
    } catch (e: any) {
      message.error(e?.message || 'Tạo tài khoản thất bại.');
    } finally {
      setSaving(false);
    }
  };

  const handleEditSave = async (values: {
    fullName: string;
    plan: UserPlan;
    videoLimit?: number | null;
    allowedEngines?: VideoEngineKey[];
    expiresInDays?: number | null;
    clearExpiry?: boolean;
    resetVideosUsed?: boolean;
    note?: string;
  }) => {
    if (!editTarget) return;
    setSaving(true);
    try {
      const patch: Record<string, unknown> = {
        fullName: values.fullName,
        plan: values.plan,
        videoLimit: values.videoLimit && values.videoLimit > 0 ? Math.floor(values.videoLimit) : null,
        allowedEngines: values.allowedEngines || [],
        resetVideosUsed: !!values.resetVideosUsed,
        note: values.note || '',
      };
      if (values.clearExpiry) {
        patch.expiresAt = null;
      } else if (values.expiresInDays && values.expiresInDays > 0) {
        patch.expiresInDays = values.expiresInDays;
      }
      await apiFetch(`/api/admin/users/${editTarget.id}`, {
        method: 'PATCH',
        body: JSON.stringify(patch),
      });
      message.success(`Đã cập nhật hạn mức & quyền cho ${editTarget.email}`);
      setEditTarget(null);
      load();
    } catch (e: any) {
      message.error(e?.message || 'Không cập nhật được tài khoản.');
    } finally {
      setSaving(false);
    }
  };

  const handlePatch = async (id: string, patch: Record<string, unknown>, okText: string) => {
    try {
      await apiFetch(`/api/admin/users/${id}`, {
        method: 'PATCH',
        body: JSON.stringify(patch),
      });
      message.success(okText);
      load();
    } catch (e: any) {
      message.error(e?.message || 'Cập nhật thất bại.');
    }
  };

  const handleResetPassword = async (values: { newPassword: string }) => {
    if (!resetTarget) return;
    setSaving(true);
    try {
      await apiFetch(`/api/admin/users/${resetTarget.id}`, {
        method: 'PATCH',
        body: JSON.stringify({ newPassword: values.newPassword }),
      });
      message.success(`Đã đặt lại mật khẩu cho ${resetTarget.email}`);
      setResetTarget(null);
      resetForm.resetFields();
    } catch (e: any) {
      message.error(e?.message || 'Không đặt lại được mật khẩu.');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await apiFetch(`/api/admin/users/${id}`, { method: 'DELETE' });
      message.success('Đã xóa tài khoản.');
      load();
    } catch (e: any) {
      message.error(e?.message || 'Không xóa được tài khoản.');
    }
  };

  const buildHandoverText = (h: CreatedHandover) => {
    const appUrl = typeof window !== 'undefined' ? window.location.origin : '';
    const limitTxt = h.videoLimit ? `${h.videoLimit} video` : 'Không giới hạn';
    const expTxt = h.expiresInDays ? `${h.expiresInDays} ngày kể từ hôm nay` : 'Không giới hạn thời gian';
    return [
      `Thông tin đăng nhập AI Video Studio Pro:`,
      `• Link truy cập: ${appUrl}`,
      `• Tài khoản (Email): ${h.email}`,
      `• Mật khẩu: ${h.password}`,
      `• Hạn mức tạo video: ${limitTxt}`,
      `• Thời hạn dùng: ${expTxt}`,
      `• Loại video được phép tạo: ${engineLabelList(h.allowedEngines)}`,
    ].join('\n');
  };

  return (
    <Space direction="vertical" size={16} style={{ width: '100%' }}>
      <Row gutter={[16, 16]}>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="Tổng tài khoản" value={stats?.totalUsers ?? users.length} />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="Tài khoản dùng thử / giới hạn" value={stats?.trialCount ?? 0} valueStyle={{ color: '#d97706' }} />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="Video đã ghi nhận" value={stats?.totalVideos ?? 0} />
          </Card>
        </Col>
        <Col xs={12} sm={6}>
          <Card size="small">
            <Statistic title="Link chia sẻ đang bật" value={stats?.activeShares ?? 0} />
          </Card>
        </Col>
      </Row>

      <Card
        title={
          <Space wrap>
            <DatabaseOutlined />
            <span>Quản trị Tài khoản, Dùng thử &amp; Giới hạn Video</span>
            {stats?.dbEngine && (
              <Tag color="blue" style={{ margin: 0 }}>
                {stats.dbEngine}
              </Tag>
            )}
          </Space>
        }
        extra={
          <Space wrap>
            <Space size={6}>
              <Typography.Text type="secondary" style={{ fontSize: 12 }}>
                Cho phép tự đăng ký
              </Typography.Text>
              <Switch checked={allowRegister} onChange={handleToggleRegister} size="small" />
            </Space>
            <Button icon={<ReloadOutlined />} onClick={load}>
              Làm mới
            </Button>
            <Button icon={<GiftOutlined />} style={{ borderColor: '#f59e0b', color: '#f59e0b' }} onClick={() => openCreateModal('trial')}>
              Tạo tài khoản Dùng thử
            </Button>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => openCreateModal('normal')}>
              Tạo tài khoản
            </Button>
          </Space>
        }
      >
        <Table<AdminUserRow>
          rowKey="id"
          loading={loading}
          dataSource={users}
          scroll={{ x: 1080 }}
          pagination={{ pageSize: 10 }}
          columns={[
            {
              title: 'Tài khoản',
              key: 'account',
              width: 220,
              render: (_, r) => (
                <div>
                  <Typography.Text strong>{r.fullName || 'Chưa đặt tên'}</Typography.Text>
                  <div style={{ fontSize: 12, opacity: 0.72 }}>{r.email}</div>
                  {r.note && (
                    <Typography.Text type="secondary" style={{ fontSize: 11, fontStyle: 'italic' }}>
                      {r.note}
                    </Typography.Text>
                  )}
                </div>
              ),
            },
            {
              title: 'Vai trò',
              dataIndex: 'role',
              width: 140,
              render: (role: 'admin' | 'user', r) => (
                <Select
                  size="small"
                  value={role}
                  disabled={r.id === currentUserId}
                  style={{ width: 122 }}
                  onChange={(val) =>
                    handlePatch(r.id, { role: val }, `Đã đổi quyền ${r.email} thành ${val === 'admin' ? 'Admin' : 'Thành viên'}`)
                  }
                  options={[
                    { value: 'admin', label: 'Quản trị viên' },
                    { value: 'user', label: 'Thành viên' },
                  ]}
                />
              ),
            },
            {
              title: 'Gói & Hạn mức video',
              key: 'quota',
              width: 210,
              render: (_, r) => {
                if (r.role === 'admin') {
                  return <Tag color="gold" style={{ margin: 0 }}>Toàn quyền · Không giới hạn</Tag>;
                }
                const planMeta = USER_PLAN_OPTIONS.find((p) => p.value === r.plan) || USER_PLAN_OPTIONS[3];
                const reached = r.videoLimit !== null && r.videoLimit > 0 && r.videosUsed >= r.videoLimit;
                const exp = formatExpiryShort(r.expiresAt);
                return (
                  <Space direction="vertical" size={4}>
                    <Space size={4} wrap>
                      <Tag color={planMeta.color} style={{ margin: 0 }}>
                        {planMeta.label}
                      </Tag>
                      <Tag color={reached ? 'error' : r.videoLimit ? 'processing' : 'success'} style={{ margin: 0 }}>
                        {r.videoLimit ? `${r.videosUsed} / ${r.videoLimit} video` : `${r.videosUsed} / ∞ video`}
                      </Tag>
                    </Space>
                    <Tag color={exp.color} bordered={false} style={{ margin: 0, fontSize: 11 }}>
                      {exp.text}
                    </Tag>
                  </Space>
                );
              },
            },
            {
              title: 'Loại video được phép tạo',
              key: 'engines',
              width: 210,
              render: (_, r) => {
                if (r.role === 'admin' || !r.allowedEngines || r.allowedEngines.length === 0) {
                  return <Tag color="green" style={{ margin: 0 }}>Tất cả 6 loại</Tag>;
                }
                return (
                  <Space wrap size={[4, 4]}>
                    {r.allowedEngines.map((k) => {
                      const meta = VIDEO_ENGINE_OPTIONS.find((x) => x.value === k);
                      return (
                        <Tag key={k} color={meta?.color || 'default'} style={{ margin: 0, fontSize: 11 }}>
                          {meta?.short || k}
                        </Tag>
                      );
                    })}
                  </Space>
                );
              },
            },
            {
              title: 'Trạng thái',
              dataIndex: 'isActive',
              width: 110,
              render: (active: boolean, r) => (
                <Tag color={!active ? 'error' : r.isExpired ? 'warning' : 'success'} style={{ margin: 0 }}>
                  {!active ? 'Đã khóa' : r.isExpired ? 'Hết hạn' : 'Hoạt động'}
                </Tag>
              ),
            },
            {
              title: 'Thao tác',
              key: 'actions',
              width: 190,
              fixed: 'right',
              render: (_, r) => (
                <Space size={4}>
                  {r.role !== 'admin' && (
                    <Button
                      size="small"
                      type="primary"
                      ghost
                      icon={<EditOutlined />}
                      title="Sửa gói, hạn mức & loại video"
                      onClick={() => openEditModal(r)}
                    />
                  )}
                  <Button
                    size="small"
                    icon={<KeyOutlined />}
                    title="Đặt lại mật khẩu"
                    onClick={() => {
                      setResetTarget(r);
                      resetForm.resetFields();
                    }}
                  />
                  {r.id !== currentUserId && (
                    <>
                      <Button
                        size="small"
                        icon={r.isActive ? <LockOutlined /> : <UnlockOutlined />}
                        title={r.isActive ? 'Khóa tài khoản' : 'Mở khóa tài khoản'}
                        onClick={() =>
                          handlePatch(
                            r.id,
                            { isActive: !r.isActive },
                            r.isActive ? `Đã khóa ${r.email}` : `Đã mở khóa ${r.email}`
                          )
                        }
                      />
                      <Popconfirm
                        title={`Xóa tài khoản ${r.email}?`}
                        onConfirm={() => handleDelete(r.id)}
                      >
                        <Button size="small" danger icon={<DeleteOutlined />} title="Xóa tài khoản" />
                      </Popconfirm>
                    </>
                  )}
                </Space>
              ),
            },
          ]}
        />
      </Card>

      {/* CREATE ACCOUNT / TRIAL MODAL */}
      <Modal
        open={createOpen}
        title={createMode === 'trial' ? 'Tạo tài khoản Dùng thử cho khách' : 'Tạo tài khoản mới'}
        onCancel={() => setCreateOpen(false)}
        footer={null}
        destroyOnClose
        width={740}
        centered
        style={{ maxWidth: '94vw' }}
        styles={{ body: { maxHeight: '74vh', overflowY: 'auto' } }}
      >
        <Form form={createForm} layout="vertical" onFinish={handleCreate} initialValues={{ role: 'user', plan: 'trial', videoLimit: 3, expiresInDays: 3 }}>
          <Row gutter={12}>
            <Col xs={24} sm={12}>
              <Form.Item name="fullName" label="Họ và tên / Tên khách" rules={[{ required: true, message: 'Nhập họ và tên' }]}>
                <Input placeholder="VD: Khách TikTok Anh Nam" />
              </Form.Item>
            </Col>
            <Col xs={24} sm={12}>
              <Form.Item
                name="email"
                label="Email đăng nhập"
                rules={[
                  { required: true, message: 'Nhập email' },
                  { type: 'email', message: 'Email không hợp lệ' },
                ]}
              >
                <Input placeholder="khach@gmail.com" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={12}>
            <Col xs={24} sm={14}>
              <Form.Item
                name="password"
                label={
                  <Space size={8}>
                    <span>Mật khẩu</span>
                    <Button
                      size="small"
                      type="link"
                      icon={<ThunderboltOutlined />}
                      style={{ padding: 0, height: 'auto' }}
                      onClick={() => createForm.setFieldValue('password', genQuickPassword())}
                    >
                      Tạo ngẫu nhiên
                    </Button>
                  </Space>
                }
                rules={[
                  { required: true, message: 'Nhập mật khẩu' },
                  { min: 6, message: 'Tối thiểu 6 ký tự' },
                ]}
              >
                <Input placeholder="Tối thiểu 6 ký tự" />
              </Form.Item>
            </Col>
            <Col xs={24} sm={10}>
              <Form.Item name="role" label="Vai trò">
                <Select
                  options={[
                    { value: 'user', label: 'Thành viên / Khách' },
                    { value: 'admin', label: 'Quản trị viên' },
                  ]}
                />
              </Form.Item>
            </Col>
          </Row>

          {createRoleWatch !== 'admin' && (
            <>
              <Row gutter={12}>
                <Col xs={24} sm={8}>
                  <Form.Item name="plan" label="Gói tài khoản">
                    <Select options={USER_PLAN_OPTIONS.map((p) => ({ value: p.value, label: p.label }))} />
                  </Form.Item>
                </Col>
                <Col xs={12} sm={8}>
                  <Form.Item name="videoLimit" label="Số video tối đa" extra="Để trống = không giới hạn">
                    <InputNumber min={1} max={10000} style={{ width: '100%' }} placeholder="vd: 3" />
                  </Form.Item>
                </Col>
                <Col xs={12} sm={8}>
                  <Form.Item name="expiresInDays" label="Hạn dùng (ngày)" extra="Để trống = vĩnh viễn">
                    <InputNumber min={1} max={365} style={{ width: '100%' }} placeholder="vd: 3" />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item
                name="allowedEngines"
                label="Loại video được phép tạo"
                extra="Không chọn mục nào = mở tất cả 6 Studio. Chọn cụ thể để chỉ cho khách test đúng dòng video đó."
              >
                <Checkbox.Group style={{ width: '100%' }}>
                  <Row gutter={[8, 8]}>
                    {VIDEO_ENGINE_OPTIONS.map((eng) => (
                      <Col span={12} key={eng.value}>
                        <Checkbox value={eng.value}>
                          <Tag color={eng.color} style={{ margin: 0 }}>{eng.label}</Tag>
                        </Checkbox>
                      </Col>
                    ))}
                  </Row>
                </Checkbox.Group>
              </Form.Item>

              <Form.Item name="note" label="Ghi chú nội bộ (Zalo / SĐT khách)">
                <Input placeholder="VD: Khách hỏi làm kênh triết lý, chốt thử 3 clip" />
              </Form.Item>
            </>
          )}

          <Button type="primary" htmlType="submit" block loading={saving}>
            {createMode === 'trial' ? 'Tạo tài khoản Dùng thử ngay' : 'Tạo tài khoản'}
          </Button>
        </Form>
      </Modal>

      {/* EDIT QUOTA & ENGINE PERMISSIONS MODAL */}
      <Modal
        open={!!editTarget}
        title={`Phân quyền & Hạn mức: ${editTarget?.email || ''}`}
        onCancel={() => setEditTarget(null)}
        footer={null}
        destroyOnClose
        width={740}
        centered
        style={{ maxWidth: '94vw' }}
        styles={{ body: { maxHeight: '74vh', overflowY: 'auto' } }}
      >
        {editTarget && (
          <Form form={editForm} layout="vertical" onFinish={handleEditSave}>
            <Alert
              type="info"
              showIcon
              style={{ marginBottom: 14 }}
              message={`Đã tạo: ${editTarget.videosUsed} video${editTarget.videoLimit ? ` / giới hạn ${editTarget.videoLimit} video` : ' (chưa giới hạn)'}`}
              description="Số lượt đã tạo sẽ tăng khi khách bấm xuất video (xóa video cũ không hoàn lại lượt)."
            />
            <Form.Item name="fullName" label="Họ và tên / Tên khách" rules={[{ required: true, message: 'Nhập tên' }]}>
              <Input />
            </Form.Item>
            <Row gutter={12}>
              <Col xs={24} sm={12}>
                <Form.Item name="plan" label="Gói tài khoản">
                  <Select options={USER_PLAN_OPTIONS.map((p) => ({ value: p.value, label: p.label }))} />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12}>
                <Form.Item name="videoLimit" label="Tổng số video tối đa" extra="Để trống = Không giới hạn">
                  <InputNumber min={1} max={10000} style={{ width: '100%' }} placeholder="Không giới hạn" />
                </Form.Item>
              </Col>
            </Row>
            <Row gutter={12}>
              <Col xs={24} sm={12}>
                <Form.Item name="expiresInDays" label="Gia hạn thêm (số ngày từ hôm nay)" extra="Bỏ trống nếu giữ nguyên hạn cũ">
                  <InputNumber min={1} max={365} style={{ width: '100%' }} placeholder="VD: 7, 30..." />
                </Form.Item>
              </Col>
              <Col xs={24} sm={12} style={{ display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 6 }}>
                <Form.Item name="resetVideosUsed" valuePropName="checked" style={{ marginBottom: 0 }}>
                  <Checkbox>Đặt lại lượt đã dùng về 0</Checkbox>
                </Form.Item>
                <Form.Item name="clearExpiry" valuePropName="checked" style={{ marginBottom: 0 }}>
                  <Checkbox>Bỏ giới hạn ngày hết hạn</Checkbox>
                </Form.Item>
              </Col>
            </Row>
            <Form.Item
              name="allowedEngines"
              label="Loại video được phép tạo"
              extra="Không chọn mục nào = mở tất cả 6 loại."
            >
              <Checkbox.Group style={{ width: '100%' }}>
                <Row gutter={[8, 8]}>
                  {VIDEO_ENGINE_OPTIONS.map((eng) => (
                    <Col span={12} key={eng.value}>
                      <Checkbox value={eng.value}>
                        <Tag color={eng.color} style={{ margin: 0 }}>{eng.label}</Tag>
                      </Checkbox>
                    </Col>
                  ))}
                </Row>
              </Checkbox.Group>
            </Form.Item>
            <Form.Item name="note" label="Ghi chú nội bộ">
              <Input />
            </Form.Item>
            <Button type="primary" htmlType="submit" block loading={saving}>
              Lưu phân quyền &amp; hạn mức
            </Button>
          </Form>
        )}
      </Modal>

      {/* HANDOVER MODAL WITH 1-CLICK COPY */}
      <Modal
        open={!!handover}
        title="Đã tạo tài khoản — Copy gửi cho khách"
        onCancel={() => setHandover(null)}
        width={640}
        centered
        style={{ maxWidth: '94vw' }}
        footer={[
          <Button key="close" onClick={() => setHandover(null)}>
            Đóng
          </Button>,
          <Button
            key="copy"
            type="primary"
            icon={<CopyOutlined />}
            onClick={() => {
              if (!handover) return;
              navigator.clipboard.writeText(buildHandoverText(handover));
              message.success('Đã copy toàn bộ thông tin gửi khách!');
            }}
          >
            Copy gửi khách
          </Button>,
        ]}
      >
        {handover && (
          <Input.TextArea
            readOnly
            autoSize={{ minRows: 7, maxRows: 10 }}
            value={buildHandoverText(handover)}
            style={{ fontFamily: 'monospace', fontSize: 13 }}
          />
        )}
      </Modal>

      <Modal
        open={!!resetTarget}
        title={`Đặt lại mật khẩu: ${resetTarget?.email || ''}`}
        onCancel={() => setResetTarget(null)}
        footer={null}
        destroyOnClose
      >
        <Form form={resetForm} layout="vertical" onFinish={handleResetPassword}>
          <Form.Item
            name="newPassword"
            label="Mật khẩu mới"
            rules={[
              { required: true, message: 'Nhập mật khẩu mới' },
              { min: 6, message: 'Tối thiểu 6 ký tự' },
            ]}
          >
            <Input.Password placeholder="Tối thiểu 6 ký tự" autoFocus />
          </Form.Item>
          <Button type="primary" htmlType="submit" block loading={saving}>
            Lưu mật khẩu mới
          </Button>
        </Form>
      </Modal>
    </Space>
  );
};
