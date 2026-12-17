import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertOctagon, Plus } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface Machine {
  id: number;
  machine_code: string;
  name: string;
  category_name: string;
  location: string;
  status: string;
  utilization_pct: string;
  operating_hours: string;
}

export const MachinesPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [breakdownTarget, setBreakdownTarget] = useState<Machine | null>(null);
  const [desc, setDesc] = useState('');
  const [createOpen, setCreateOpen] = useState(false);
  const [mForm, setMForm] = useState({ machine_code: '', name: '', category: '', location: 'Bay 1 - Shop Floor' });

  const { data, isLoading } = useQuery({
    queryKey: ['machines', search, page],
    queryFn: () => fetchList('/machines/', { search, page }),
  });

  const { data: cats } = useQuery({
    queryKey: ['machine-cats'],
    queryFn: () => fetchList('/machines/categories/', { page_size: 50 }),
  });

  const breakdownMut = useMutation({
    mutationFn: ({ id, description }: { id: number; description: string }) =>
      postAction(`/machines/${id}/report-breakdown/`, { description, priority: 'HIGH' }),
    onSuccess: (res: { maintenance_wo_number?: string }) => {
      addToast(`Breakdown reported — Maintenance WO ${res.maintenance_wo_number || ''} created`, 'warning');
      qc.invalidateQueries({ queryKey: ['machines'] });
      setBreakdownTarget(null);
      setDesc('');
    },
  });

  const createMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/machines/', payload),
    onSuccess: () => {
      addToast('Machine registered', 'success');
      qc.invalidateQueries({ queryKey: ['machines'] });
      setCreateOpen(false);
    },
  });

  const columns: Column<Machine>[] = [
    { key: 'machine_code', header: 'Code', render: (r) => <span className="font-mono font-medium">{r.machine_code}</span> },
    { key: 'name', header: 'Machine Name', render: (r) => <span className="font-medium text-slate-900">{r.name}</span> },
    { key: 'category_name', header: 'Category' },
    { key: 'location', header: 'Location' },
    { key: 'utilization_pct', header: 'Utilization', render: (r) => `${r.utilization_pct}%` },
    { key: 'operating_hours', header: 'Op. Hours', render: (r) => `${r.operating_hours} hrs` },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) =>
        r.status === 'OPERATIONAL' || r.status === 'IDLE' ? (
          <button onClick={() => setBreakdownTarget(r)} className="erp-btn-danger px-2 py-1 text-xs">
            <AlertOctagon className="h-3.5 w-3.5" /> Report Breakdown
          </button>
        ) : null,
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Machine & Equipment Management"
        subtitle="Monitor shop-floor equipment status, utilization, operating hours, and breakdown alerts"
        breadcrumbs={[{ label: 'Manufacturing' }, { label: 'Machines & Equipment' }]}
        actions={
          <RequirePermission code="machines.create">
            <button onClick={() => setCreateOpen(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> Register Machine
            </button>
          </RequirePermission>
        }
      />

      <DataTable columns={columns} data={data?.results || []} isLoading={isLoading} searchValue={search} onSearchChange={setSearch} page={page} totalPages={data?.total_pages || 1} onPageChange={setPage} />

      <Modal isOpen={!!breakdownTarget} onClose={() => setBreakdownTarget(null)} title={`Report Breakdown — ${breakdownTarget?.machine_code || ''}`}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (breakdownTarget) breakdownMut.mutate({ id: breakdownTarget.id, description: desc });
          }}
          className="space-y-3"
        >
          <p className="text-xs text-slate-600">
            Reporting a breakdown will immediately take the machine offline and generate a high-priority Maintenance Work Order.
          </p>
          <div>
            <label className="block text-xs font-medium mb-1">Fault Description</label>
            <textarea className="erp-input" required rows={3} value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Describe symptoms, error codes, or safety observations..." />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setBreakdownTarget(null)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-danger">Confirm Breakdown</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Register New Machine">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMut.mutate({ ...mForm, category: Number(mForm.category) });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Machine Code</label>
              <input className="erp-input" required placeholder="MCH-CNC-30" value={mForm.machine_code} onChange={(e) => setMForm({ ...mForm, machine_code: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Category</label>
              <select className="erp-input" required value={mForm.category} onChange={(e) => setMForm({ ...mForm, category: e.target.value })}>
                <option value="">Select Category</option>
                {(cats?.results || []).map((c: { id: number; name: string }) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Machine Name</label>
            <input className="erp-input" required value={mForm.name} onChange={(e) => setMForm({ ...mForm, name: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Location</label>
            <input className="erp-input" value={mForm.location} onChange={(e) => setMForm({ ...mForm, location: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Register Machine</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
