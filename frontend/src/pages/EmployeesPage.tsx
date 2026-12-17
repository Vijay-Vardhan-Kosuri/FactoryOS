import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus, UserCheck, UserX } from 'lucide-react';
import { fetchList, postAction, patchAction } from '@/services/api';
import { Department, PaginatedResponse, User } from '@/types';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

export const EmployeesPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'employees' | 'departments'>('employees');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [deptOpen, setDeptOpen] = useState(false);

  const [form, setForm] = useState({
    email: '',
    first_name: '',
    last_name: '',
    employee_id: '',
    designation: '',
    department: '',
    phone: '',
    shift_preference: 'GENERAL',
    password: 'FactoryOS@User2026!',
  });

  const [deptForm, setDeptForm] = useState({ code: '', name: '', cost_center_code: '', description: '' });

  const { data: usersData, isLoading } = useQuery<PaginatedResponse<User>>({
    queryKey: ['users', search, page],
    queryFn: () => fetchList('/auth/users/', { search, page }),
  });

  const { data: deptsData, isLoading: deptsLoading } = useQuery<PaginatedResponse<Department>>({
    queryKey: ['departments', search],
    queryFn: () => fetchList('/auth/departments/', { search, page_size: 50 }),
  });

  const createUserMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/auth/users/', payload),
    onSuccess: () => {
      addToast('Employee registered successfully', 'success');
      qc.invalidateQueries({ queryKey: ['users'] });
      setCreateOpen(false);
    },
    onError: () => addToast('Failed to register employee', 'error'),
  });

  const toggleActiveMut = useMutation({
    mutationFn: ({ id, active }: { id: number; active: boolean }) =>
      postAction(`/auth/users/${id}/${active ? 'deactivate' : 'activate'}/`),
    onSuccess: () => {
      addToast('Employee status updated', 'success');
      qc.invalidateQueries({ queryKey: ['users'] });
    },
    onError: () => addToast('Action failed', 'error'),
  });

  const createDeptMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/auth/departments/', payload),
    onSuccess: () => {
      addToast('Department created', 'success');
      qc.invalidateQueries({ queryKey: ['departments'] });
      setDeptOpen(false);
    },
  });

  const userColumns: Column<User>[] = [
    { key: 'employee_id', header: 'Emp ID', render: (r) => <span className="font-mono font-medium">{r.employee_id}</span> },
    { key: 'full_name', header: 'Name', render: (r) => <span className="font-medium text-slate-900">{r.full_name}</span> },
    { key: 'email', header: 'Email' },
    { key: 'department_name', header: 'Department', render: (r) => r.department_name || '-' },
    { key: 'designation', header: 'Designation' },
    {
      key: 'is_active',
      header: 'Status',
      render: (r) => <StatusBadge status={r.is_active ? r.employment_status : 'SUSPENDED'} />,
    },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <RequirePermission code="users.update">
          <button
            onClick={() => toggleActiveMut.mutate({ id: r.id, active: r.is_active })}
            className="erp-btn-secondary px-2 py-1 text-xs"
          >
            {r.is_active ? (
              <>
                <UserX className="h-3.5 w-3.5 text-red-600" /> Deactivate
              </>
            ) : (
              <>
                <UserCheck className="h-3.5 w-3.5 text-emerald-600" /> Activate
              </>
            )}
          </button>
        </RequirePermission>
      ),
    },
  ];

  const deptColumns: Column<Department>[] = [
    { key: 'code', header: 'Code', render: (r) => <span className="font-mono font-medium">{r.code}</span> },
    { key: 'name', header: 'Department Name' },
    { key: 'cost_center_code', header: 'Cost Center' },
    { key: 'employee_count', header: 'Active Staff' },
    { key: 'is_active', header: 'Status', render: (r) => <StatusBadge status={r.is_active ? 'ACTIVE' : 'INACTIVE'} /> },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Users, Employees & Departments"
        subtitle="Manage workforce directory, department assignments, and account access"
        breadcrumbs={[{ label: 'Workforce & Admin' }, { label: 'Users & Employees' }]}
        actions={
          <div className="flex gap-2">
            <RequirePermission code="departments.create">
              <button onClick={() => setDeptOpen(true)} className="erp-btn-secondary">
                <Plus className="h-4 w-4" /> New Department
              </button>
            </RequirePermission>
            <RequirePermission code="users.create">
              <button onClick={() => setCreateOpen(true)} className="erp-btn-primary">
                <Plus className="h-4 w-4" /> Register Employee
              </button>
            </RequirePermission>
          </div>
        }
      />

      <div className="flex gap-2 border-b border-slate-200">
        <button
          onClick={() => setTab('employees')}
          className={`px-4 py-2 text-xs font-semibold border-b-2 ${
            tab === 'employees' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'
          }`}
        >
          Employees ({usersData?.count ?? 0})
        </button>
        <button
          onClick={() => setTab('departments')}
          className={`px-4 py-2 text-xs font-semibold border-b-2 ${
            tab === 'departments' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'
          }`}
        >
          Departments ({deptsData?.count ?? 0})
        </button>
      </div>

      {tab === 'employees' ? (
        <DataTable
          columns={userColumns}
          data={usersData?.results || []}
          isLoading={isLoading}
          searchValue={search}
          onSearchChange={setSearch}
          page={page}
          totalPages={usersData?.total_pages || 1}
          onPageChange={setPage}
        />
      ) : (
        <DataTable
          columns={deptColumns}
          data={deptsData?.results || []}
          isLoading={deptsLoading}
          searchValue={search}
          onSearchChange={setSearch}
        />
      )}

      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Register New Employee">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createUserMut.mutate({
              ...form,
              department: form.department ? Number(form.department) : null,
            });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">First Name</label>
              <input className="erp-input" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Last Name</label>
              <input className="erp-input" required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Email</label>
              <input type="email" className="erp-input" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Employee ID (optional)</label>
              <input className="erp-input" placeholder="EMP-00100" value={form.employee_id} onChange={(e) => setForm({ ...form, employee_id: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Department</label>
              <select className="erp-input" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })}>
                <option value="">Select Department</option>
                {deptsData?.results?.map((d) => (
                  <option key={d.id} value={d.id}>{d.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Designation</label>
              <input className="erp-input" value={form.designation} onChange={(e) => setForm({ ...form, designation: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" disabled={createUserMut.isPending} className="erp-btn-primary">Register Employee</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={deptOpen} onClose={() => setDeptOpen(false)} title="Create Department">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createDeptMut.mutate(deptForm);
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Code</label>
              <input className="erp-input" required value={deptForm.code} onChange={(e) => setDeptForm({ ...deptForm, code: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Cost Center</label>
              <input className="erp-input" value={deptForm.cost_center_code} onChange={(e) => setDeptForm({ ...deptForm, cost_center_code: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Department Name</label>
            <input className="erp-input" required value={deptForm.name} onChange={(e) => setDeptForm({ ...deptForm, name: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setDeptOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Save Department</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
