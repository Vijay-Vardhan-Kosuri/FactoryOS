import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus, Shield } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PaginatedResponse, Permission, Role, User } from '@/types';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

export const RbacPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [selectedRole, setSelectedRole] = useState<Role | null>(null);
  const [selectedPerms, setSelectedPerms] = useState<string[]>([]);
  const [assignOpen, setAssignOpen] = useState(false);
  const [assignForm, setAssignForm] = useState({ user: '', role: '' });

  const { data: rolesData, isLoading } = useQuery<PaginatedResponse<Role>>({
    queryKey: ['rbac-roles'],
    queryFn: () => fetchList('/rbac/roles/', { page_size: 50 }),
  });

  const { data: permsData } = useQuery<PaginatedResponse<Permission>>({
    queryKey: ['rbac-permissions'],
    queryFn: () => fetchList('/rbac/permissions/', { page_size: 200 }),
  });

  const { data: usersData } = useQuery<PaginatedResponse<User>>({
    queryKey: ['rbac-users'],
    queryFn: () => fetchList('/auth/users/', { page_size: 100 }),
  });

  const savePermsMut = useMutation({
    mutationFn: ({ roleId, codes }: { roleId: number; codes: string[] }) =>
      postAction(`/rbac/roles/${roleId}/set-permissions/`, { permission_codes: codes }),
    onSuccess: () => {
      addToast('Role permissions updated', 'success');
      qc.invalidateQueries({ queryKey: ['rbac-roles'] });
      setSelectedRole(null);
    },
  });

  const assignRoleMut = useMutation({
    mutationFn: (payload: { user: number; role: number }) => postAction('/rbac/user-roles/', payload),
    onSuccess: () => {
      addToast('Role assigned to user', 'success');
      qc.invalidateQueries({ queryKey: ['rbac-roles'] });
      setAssignOpen(false);
    },
    onError: () => addToast('Role assignment failed', 'error'),
  });

  const columns: Column<Role>[] = [
    { key: 'name', header: 'Role Name', render: (r) => <span className="font-medium text-slate-900">{r.name}</span> },
    { key: 'code', header: 'Code', render: (r) => <span className="font-mono text-xs">{r.code}</span> },
    { key: 'hierarchy_level', header: 'Level', render: (r) => `L${r.hierarchy_level}` },
    { key: 'permission_codes', header: 'Permissions', render: (r) => `${r.permission_codes.length} permissions` },
    { key: 'user_count', header: 'Assigned Users' },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <RequirePermission code="rbac.update">
          <button
            onClick={() => {
              setSelectedRole(r);
              setSelectedPerms(r.permission_codes);
            }}
            className="erp-btn-secondary px-2.5 py-1 text-xs"
          >
            <Shield className="h-3.5 w-3.5" /> Configure Permissions
          </button>
        </RequirePermission>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="RBAC & Access Management"
        subtitle="Manage enterprise roles, granular module permissions, and user role assignments"
        breadcrumbs={[{ label: 'Workforce & Admin' }, { label: 'RBAC & Permissions' }]}
        actions={
          <RequirePermission code="rbac.manage">
            <button onClick={() => setAssignOpen(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> Assign Role to User
            </button>
          </RequirePermission>
        }
      />

      <DataTable columns={columns} data={rolesData?.results || []} isLoading={isLoading} />

      <Modal
        isOpen={!!selectedRole}
        onClose={() => setSelectedRole(null)}
        title={`Configure Permissions — ${selectedRole?.name || ''}`}
        maxWidth="max-w-3xl"
      >
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 max-h-96 overflow-y-auto p-1">
          {(permsData?.results || []).map((p) => {
            const checked = selectedPerms.includes(p.code);
            return (
              <label key={p.id} className="flex items-center gap-2 rounded border border-slate-200 p-2 text-xs hover:bg-slate-50 cursor-pointer">
                <input
                  type="checkbox"
                  checked={checked}
                  onChange={(e) => {
                    if (e.target.checked) setSelectedPerms([...selectedPerms, p.code]);
                    else setSelectedPerms(selectedPerms.filter((c) => c !== p.code));
                  }}
                />
                <span className="font-mono text-[11px]">{p.code}</span>
              </label>
            );
          })}
        </div>
        <div className="mt-4 flex justify-end gap-2">
          <button onClick={() => setSelectedRole(null)} className="erp-btn-secondary">Cancel</button>
          <button
            onClick={() => selectedRole && savePermsMut.mutate({ roleId: selectedRole.id, codes: selectedPerms })}
            className="erp-btn-primary"
          >
            Save Permissions
          </button>
        </div>
      </Modal>

      <Modal isOpen={assignOpen} onClose={() => setAssignOpen(false)} title="Assign Role to User">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            assignRoleMut.mutate({ user: Number(assignForm.user), role: Number(assignForm.role) });
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Employee</label>
            <select className="erp-input" required value={assignForm.user} onChange={(e) => setAssignForm({ ...assignForm, user: e.target.value })}>
              <option value="">Select Employee</option>
              {(usersData?.results || []).map((u) => (
                <option key={u.id} value={u.id}>{u.full_name} ({u.email})</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Role</label>
            <select className="erp-input" required value={assignForm.role} onChange={(e) => setAssignForm({ ...assignForm, role: e.target.value })}>
              <option value="">Select Role</option>
              {(rolesData?.results || []).map((r) => (
                <option key={r.id} value={r.id}>{r.name}</option>
              ))}
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setAssignOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Assign Role</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
