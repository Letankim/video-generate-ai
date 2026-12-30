import React, { useCallback, useEffect, useState } from 'react';
import {
  Button,
  Card,
  Col,
  Form,
  Input,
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
  DatabaseOutlined,
  DeleteOutlined,
  KeyOutlined,
  LockOutlined,
  PlusOutlined,
  ReloadOutlined,
  UnlockOutlined,
} from '@ant-design/icons';
import { AdminUserRow, apiFetch } from '../lib/api';

interface AdminStats {
  totalUsers: number;
  adminCount: number;
  totalVideos: number;
  activeShares: number;
  dbEngine: string;
}

interface Props {
  currentUserId?: string;
}

export const AdminUsersPage: React.FC<Props> = ({ currentUserId }) => {
  const [users, setUsers] = useState<AdminUserRow[]>([]);
  const [allowRegister, setAllowRegister] = useState(true);
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [loading, setLoading] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [resetTarget, setResetTarget] = useState<AdminUserRow | null>(null);
  const [saving, setSaving] = useState(false);
  const [createForm] = Form.useForm();
  const [resetForm] = Form.useForm();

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

  const handleCreate = async (values: { fullName: string; email: string; password: string; role: 'admin' | 'user' }) => {
    setSaving(true);
    try {
      await apiFetch('/api/admin/users', {
        method: 'POST',
        body: JSON.stringify(values),
      });
      message.success(`Đã tạo tài khoản ${values.email}`);
      setCreateOpen(false);
      createForm.resetFields();
      load();
    } catch (e: any) {
      message.error(e?.message || 'Tạo tài khoản thất bại.');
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
            <Statistic title="Quản trị viên" value={stats?.adminCount ?? 0} />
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
            <span>Quản trị Tài khoản &amp; Phân quyền</span>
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
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateOpen(true)}>
              Tạo tài khoản
            </Button>
          </Space>
        }
      >
        <Table<AdminUserRow>
          rowKey="id"
          loading={loading}
          dataSource={users}
          scroll={{ x: 760 }}
          pagination={{ pageSize: 10 }}
          columns={[
            {
              title: 'Tài khoản',
              key: 'account',
              render: (_, r) => (
                <div>
                  <Typography.Text strong>{r.fullName || 'Chưa đặt tên'}</Typography.Text>
                  <div style={{ fontSize: 12, opacity: 0.72 }}>{r.email}</div>
                </div>
              ),
            },
            {
              title: 'Vai trò',
              dataIndex: 'role',
              width: 150,
              render: (role: 'admin' | 'user', r) => (
                <Select
                  size="small"
                  value={role}
                  disabled={r.id === currentUserId}
                  style={{ width: 126 }}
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
              title: 'Trạng thái',
              dataIndex: 'isActive',
              width: 120,
              render: (active: boolean) => (
                <Tag color={active ? 'success' : 'error'} style={{ margin: 0 }}>
                  {active ? 'Hoạt động' : 'Đã khóa'}
                </Tag>
              ),
            },
            {
              title: 'Video',
              dataIndex: 'videoCount',
              width: 80,
              align: 'center',
            },
            {
              title: 'Link chia sẻ',
              dataIndex: 'shareCount',
              width: 110,
              align: 'center',
            },
            {
              title: 'Ngày tạo',
              dataIndex: 'createdAt',
              width: 150,
              render: (v: string) => new Date(v).toLocaleDateString('vi-VN'),
            },
            {
              title: 'Thao tác',
              key: 'actions',
              width: 190,
              render: (_, r) => (
                <Space size={4}>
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

      <Modal
        open={createOpen}
        title="Tạo tài khoản mới"
        onCancel={() => setCreateOpen(false)}
        footer={null}
        destroyOnClose
      >
        <Form form={createForm} layout="vertical" onFinish={handleCreate} initialValues={{ role: 'user' }}>
          <Form.Item name="fullName" label="Họ và tên" rules={[{ required: true, message: 'Nhập họ và tên' }]}>
            <Input placeholder="Nguyễn Văn A" />
          </Form.Item>
          <Form.Item
            name="email"
            label="Email"
            rules={[
              { required: true, message: 'Nhập email' },
              { type: 'email', message: 'Email không hợp lệ' },
            ]}
          >
            <Input placeholder="user@congty.com" />
          </Form.Item>
          <Form.Item
            name="password"
            label="Mật khẩu"
            rules={[
              { required: true, message: 'Nhập mật khẩu' },
              { min: 6, message: 'Tối thiểu 6 ký tự' },
            ]}
          >
            <Input.Password placeholder="Tối thiểu 6 ký tự" />
          </Form.Item>
          <Form.Item name="role" label="Vai trò">
            <Select
              options={[
                { value: 'user', label: 'Thành viên (chỉ quản lý video của mình)' },
                { value: 'admin', label: 'Quản trị viên (toàn quyền)' },
              ]}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" block loading={saving}>
            Tạo tài khoản
          </Button>
        </Form>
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
