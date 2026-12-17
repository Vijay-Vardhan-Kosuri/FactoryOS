import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, X } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

export const WorkforcePage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'assignments' | 'attendance' | 'leaves'>('assignments');

  const { data: assignments, isLoading: aLoading } = useQuery({
    queryKey: ['workforce-assignments'],
    queryFn: () => fetchList('/workforce/assignments/'),
  });

  const { data: attendance, isLoading: attLoading } = useQuery({
    queryKey: ['workforce-attendance'],
    queryFn: () => fetchList('/workforce/attendance/'),
  });

  const { data: leaves, isLoading: lLoading } = useQuery({
    queryKey: ['workforce-leaves'],
    queryFn: () => fetchList('/workforce/leaves/'),
  });

  const leaveMut = useMutation({
    mutationFn: ({ id, action }: { id: number; action: string }) => postAction(`/workforce/leaves/${id}/${action}/`),
    onSuccess: () => {
      addToast('Leave request updated', 'success');
      qc.invalidateQueries({ queryKey: ['workforce-leaves'] });
    },
  });

  const assignCols: Column<{ id: number; employee_name: string; shift_name: string; department_name: string | null; date: string }>[] = [
    { key: 'employee_name', header: 'Employee', render: (r) => <span className="font-medium text-slate-900">{r.employee_name}</span> },
    { key: 'shift_name', header: 'Shift' },
    { key: 'department_name', header: 'Department', render: (r) => r.department_name || '-' },
    { key: 'date', header: 'Date' },
  ];

  const attCols: Column<{ id: number; employee_id_code: string; employee_name: string; date: string; hours_worked: string; overtime_hours: string; status: string }>[] = [
    { key: 'employee_id_code', header: 'Emp ID', render: (r) => <span className="font-mono">{r.employee_id_code}</span> },
    { key: 'employee_name', header: 'Employee' },
    { key: 'date', header: 'Date' },
    { key: 'hours_worked', header: 'Hours Worked' },
    { key: 'overtime_hours', header: 'Overtime' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  const leaveCols: Column<{ id: number; employee_name: string; leave_type: string; start_date: string; end_date: string; status: string }>[] = [
    { key: 'employee_name', header: 'Employee' },
    { key: 'leave_type', header: 'Type' },
    { key: 'start_date', header: 'From' },
    { key: 'end_date', header: 'To' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) =>
        r.status === 'PENDING' && (
          <RequirePermission code="workforce.approve">
            <div className="flex gap-1">
              <button onClick={() => leaveMut.mutate({ id: r.id, action: 'approve' })} className="erp-btn-primary px-2 py-1 text-xs">
                <Check className="h-3 w-3" /> Approve
              </button>
              <button onClick={() => leaveMut.mutate({ id: r.id, action: 'reject' })} className="erp-btn-danger px-2 py-1 text-xs">
                <X className="h-3 w-3" /> Reject
              </button>
            </div>
          </RequirePermission>
        ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Workforce & Shift Management"
        subtitle="Manage shift schedules, operator assignments, attendance, overtime, and leave approvals"
        breadcrumbs={[{ label: 'Workforce & Admin' }, { label: 'Workforce & Shifts' }]}
      />
      <div className="flex gap-2 border-b border-slate-200">
        {(['assignments', 'attendance', 'leaves'] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)} className={`px-4 py-2 text-xs font-semibold border-b-2 capitalize ${tab === t ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
            {t === 'assignments' ? 'Shift Assignments' : t === 'attendance' ? 'Attendance Records' : 'Leave Requests'}
          </button>
        ))}
      </div>
      {tab === 'assignments' && <DataTable columns={assignCols} data={assignments?.results || []} isLoading={aLoading} />}
      {tab === 'attendance' && <DataTable columns={attCols} data={attendance?.results || []} isLoading={attLoading} />}
      {tab === 'leaves' && <DataTable columns={leaveCols} data={leaves?.results || []} isLoading={lLoading} />}
    </div>
  );
};
