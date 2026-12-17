import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Play, Pause, CheckCircle } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useToast } from '@/contexts/ToastContext';

interface WorkOrder {
  id: number;
  wo_number: string;
  production_order_number: string;
  operation_name: string;
  machine_code: string | null;
  operator_name: string | null;
  target_quantity: string;
  completed_quantity: string;
  status: string;
}

export const WorkOrdersPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);

  const { data, isLoading } = useQuery({
    queryKey: ['work-orders', search, page],
    queryFn: () => fetchList('/work-orders/', { search, page }),
  });

  const woAction = useMutation({
    mutationFn: ({ id, action, body }: { id: number; action: string; body?: unknown }) =>
      postAction(`/work-orders/${id}/${action}/`, body),
    onSuccess: () => {
      addToast('Work order updated', 'success');
      qc.invalidateQueries({ queryKey: ['work-orders'] });
    },
  });

  const columns: Column<WorkOrder>[] = [
    { key: 'wo_number', header: 'Work Order #', render: (r) => <span className="font-mono font-medium">{r.wo_number}</span> },
    { key: 'production_order_number', header: 'Production Order' },
    { key: 'operation_name', header: 'Operation' },
    { key: 'machine_code', header: 'Machine', render: (r) => r.machine_code || 'Unassigned' },
    { key: 'operator_name', header: 'Operator', render: (r) => r.operator_name || 'Unassigned' },
    { key: 'completed_quantity', header: 'Completed / Target', render: (r) => `${r.completed_quantity} / ${r.target_quantity}` },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Shop-Floor Controls',
      render: (r) => (
        <div className="flex gap-1">
          {(r.status === 'PENDING' || r.status === 'ASSIGNED' || r.status === 'PAUSED') && (
            <button onClick={() => woAction.mutate({ id: r.id, action: 'start' })} className="erp-btn-primary px-2 py-1 text-xs">
              <Play className="h-3 w-3" /> Start
            </button>
          )}
          {r.status === 'IN_PROGRESS' && (
            <>
              <button onClick={() => woAction.mutate({ id: r.id, action: 'pause' })} className="erp-btn-secondary px-2 py-1 text-xs">
                <Pause className="h-3 w-3" /> Pause
              </button>
              <button onClick={() => woAction.mutate({ id: r.id, action: 'complete', body: { completed_quantity: r.target_quantity } })} className="erp-btn-primary px-2 py-1 text-xs">
                <CheckCircle className="h-3 w-3" /> Complete
              </button>
            </>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Shop-Floor Work Orders"
        subtitle="Real-time operator task execution, machine assignment, and progress tracking"
        breadcrumbs={[{ label: 'Manufacturing' }, { label: 'Work Orders' }]}
      />
      <DataTable columns={columns} data={data?.results || []} isLoading={isLoading} searchValue={search} onSearchChange={setSearch} page={page} totalPages={data?.total_pages || 1} onPageChange={setPage} />
    </div>
  );
};
