import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCircle, Play, Wrench } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface MWO {
  id: number;
  wo_number: string;
  machine_code: string;
  machine_name: string;
  maintenance_type: string;
  priority: string;
  title: string;
  technician_name: string | null;
  total_cost: string;
  status: string;
}

export const MaintenancePage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'orders' | 'schedules'>('orders');

  const { data: orders, isLoading } = useQuery({
    queryKey: ['maintenance-orders'],
    queryFn: () => fetchList('/maintenance/work-orders/'),
  });

  const { data: schedules, isLoading: schedLoading } = useQuery({
    queryKey: ['maintenance-schedules'],
    queryFn: () => fetchList('/maintenance/schedules/'),
  });

  const mwoAction = useMutation({
    mutationFn: ({ id, action, body }: { id: number; action: string; body?: unknown }) =>
      postAction(`/maintenance/work-orders/${id}/${action}/`, body),
    onSuccess: () => {
      addToast('Maintenance work order updated', 'success');
      qc.invalidateQueries({ queryKey: ['maintenance-orders'] });
      qc.invalidateQueries({ queryKey: ['machines'] });
    },
  });

  const orderCols: Column<MWO>[] = [
    { key: 'wo_number', header: 'MWO #', render: (r) => <span className="font-mono font-medium">{r.wo_number}</span> },
    { key: 'machine_code', header: 'Machine', render: (r) => `${r.machine_code} — ${r.machine_name}` },
    { key: 'maintenance_type', header: 'Type', render: (r) => <StatusBadge status={r.maintenance_type} /> },
    { key: 'priority', header: 'Priority', render: (r) => <StatusBadge status={r.priority} /> },
    { key: 'technician_name', header: 'Technician', render: (r) => r.technician_name || 'Unassigned' },
    { key: 'total_cost', header: 'Total Cost', render: (r) => `$${r.total_cost}` },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <div className="flex flex-wrap gap-1">
          {(r.status === 'OPEN' || r.status === 'ASSIGNED') && (
            <button onClick={() => mwoAction.mutate({ id: r.id, action: 'start' })} className="erp-btn-secondary px-2 py-1 text-xs">
              <Play className="h-3 w-3" /> Start Repair
            </button>
          )}
          {r.status === 'IN_PROGRESS' && (
            <button
              onClick={() =>
                mwoAction.mutate({
                  id: r.id,
                  action: 'submit-completion',
                  body: { resolution_notes: 'Repair completed and tested on shop floor.' },
                })
              }
              className="erp-btn-secondary px-2 py-1 text-xs"
            >
              <Wrench className="h-3 w-3" /> Submit Completion
            </button>
          )}
          {r.status === 'PENDING_APPROVAL' && (
            <RequirePermission code="maintenance.approve">
              <button onClick={() => mwoAction.mutate({ id: r.id, action: 'approve' })} className="erp-btn-primary px-2 py-1 text-xs">
                <CheckCircle className="h-3 w-3" /> Verify & Restore Machine
              </button>
            </RequirePermission>
          )}
        </div>
      ),
    },
  ];

  const schedCols: Column<{ id: number; machine_code: string; machine_name: string; title: string; frequency: string; next_due_date: string }>[] = [
    { key: 'machine_code', header: 'Machine', render: (r) => <span className="font-mono font-medium">{r.machine_code}</span> },
    { key: 'title', header: 'Schedule Title' },
    { key: 'frequency', header: 'Frequency' },
    { key: 'next_due_date', header: 'Next Due Date' },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Maintenance Management"
        subtitle="Preventive schedules, breakdown repair workflows, spare parts, and verification approvals"
        breadcrumbs={[{ label: 'Manufacturing' }, { label: 'Maintenance' }]}
      />

      <div className="flex gap-2 border-b border-slate-200">
        <button onClick={() => setTab('orders')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'orders' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Maintenance Work Orders
        </button>
        <button onClick={() => setTab('schedules')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'schedules' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Preventive Schedules
        </button>
      </div>

      {tab === 'orders' ? (
        <DataTable columns={orderCols} data={orders?.results || []} isLoading={isLoading} />
      ) : (
        <DataTable columns={schedCols} data={schedules?.results || []} isLoading={schedLoading} />
      )}
    </div>
  );
};
