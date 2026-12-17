import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, XCircle } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface Inspection {
  id: number;
  inspection_number: string;
  inspection_type: string;
  material_batch_number: string | null;
  finished_batch_number: string | null;
  sample_size: string;
  passed_quantity: string;
  failed_quantity: string;
  status: string;
}

export const QualityPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'inspections' | 'ncrs'>('inspections');

  const { data: inspections, isLoading } = useQuery({
    queryKey: ['quality-inspections'],
    queryFn: () => fetchList('/quality/inspections/'),
  });

  const { data: ncrs, isLoading: ncrsLoading } = useQuery({
    queryKey: ['quality-ncrs'],
    queryFn: () => fetchList('/quality/ncrs/'),
  });

  const decideMut = useMutation({
    mutationFn: ({ id, decision }: { id: number; decision: string }) =>
      postAction(`/quality/inspections/${id}/decide/`, { status: decision }),
    onSuccess: () => {
      addToast('Quality decision recorded', 'success');
      qc.invalidateQueries({ queryKey: ['quality-inspections'] });
      qc.invalidateQueries({ queryKey: ['quality-ncrs'] });
    },
  });

  const closeNcrMut = useMutation({
    mutationFn: (id: number) => postAction(`/quality/ncrs/${id}/close/`),
    onSuccess: () => {
      addToast('NCR closed', 'success');
      qc.invalidateQueries({ queryKey: ['quality-ncrs'] });
    },
  });

  const inspCols: Column<Inspection>[] = [
    { key: 'inspection_number', header: 'Inspection #', render: (r) => <span className="font-mono font-medium">{r.inspection_number}</span> },
    { key: 'inspection_type', header: 'Type', render: (r) => <StatusBadge status={r.inspection_type} /> },
    { key: 'batch', header: 'Target Batch', render: (r) => r.finished_batch_number || r.material_batch_number || '-' },
    { key: 'sample_size', header: 'Sample' },
    { key: 'passed_quantity', header: 'Passed' },
    { key: 'failed_quantity', header: 'Failed' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'QA Decision',
      render: (r) =>
        r.status === 'PENDING_INSPECTION' && (
          <RequirePermission code="quality.approve">
            <div className="flex gap-1">
              <button onClick={() => decideMut.mutate({ id: r.id, decision: 'PASSED' })} className="erp-btn-primary px-2 py-1 text-xs">
                <Check className="h-3 w-3" /> Pass
              </button>
              <button onClick={() => decideMut.mutate({ id: r.id, decision: 'FAILED' })} className="erp-btn-danger px-2 py-1 text-xs">
                <XCircle className="h-3 w-3" /> Fail
              </button>
            </div>
          </RequirePermission>
        ),
    },
  ];

  const ncrCols: Column<{ id: number; ncr_number: string; title: string; root_cause: string; corrective_action: string; status: string }>[] = [
    { key: 'ncr_number', header: 'NCR #', render: (r) => <span className="font-mono font-medium">{r.ncr_number}</span> },
    { key: 'title', header: 'Title' },
    { key: 'root_cause', header: 'Root Cause', render: (r) => r.root_cause || 'Under investigation' },
    { key: 'corrective_action', header: 'CAPA', render: (r) => r.corrective_action || '-' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) =>
        r.status !== 'CLOSED' && (
          <RequirePermission code="quality.approve">
            <button onClick={() => closeNcrMut.mutate(r.id)} className="erp-btn-secondary px-2 py-1 text-xs">
              Close CAPA
            </button>
          </RequirePermission>
        ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Quality Management & CAPA"
        subtitle="Incoming material checks, in-process inspections, finished goods release, and non-conformance reports"
        breadcrumbs={[{ label: 'Manufacturing' }, { label: 'Quality & CAPA' }]}
      />

      <div className="flex gap-2 border-b border-slate-200">
        <button onClick={() => setTab('inspections')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'inspections' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Quality Inspections
        </button>
        <button onClick={() => setTab('ncrs')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'ncrs' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Non-Conformance Reports (NCR)
        </button>
      </div>

      {tab === 'inspections' ? (
        <DataTable columns={inspCols} data={inspections?.results || []} isLoading={isLoading} />
      ) : (
        <DataTable columns={ncrCols} data={ncrs?.results || []} isLoading={ncrsLoading} />
      )}
    </div>
  );
};
