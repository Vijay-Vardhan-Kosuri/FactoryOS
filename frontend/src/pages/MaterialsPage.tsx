import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface RawMaterial {
  id: number;
  sku: string;
  name: string;
  category_name: string;
  uom: string;
  reorder_level: string;
  standard_cost: string;
  total_available_stock: string;
  is_low_stock: boolean;
}

export const MaterialsPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'materials' | 'batches'>('materials');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({ sku: '', name: '', category: '', uom: 'KG', reorder_level: '100', standard_cost: '25.00' });

  const { data: matsData, isLoading } = useQuery({
    queryKey: ['raw-materials', search, page],
    queryFn: () => fetchList('/materials/raw-materials/', { search, page }),
  });

  const { data: batchesData, isLoading: batchesLoading } = useQuery({
    queryKey: ['material-batches', search],
    queryFn: () => fetchList('/materials/batches/', { search }),
  });

  const { data: cats } = useQuery({
    queryKey: ['material-categories'],
    queryFn: () => fetchList('/materials/categories/', { page_size: 50 }),
  });

  const createMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/materials/raw-materials/', payload),
    onSuccess: () => {
      addToast('Raw material registered', 'success');
      qc.invalidateQueries({ queryKey: ['raw-materials'] });
      setCreateOpen(false);
    },
  });

  const matCols: Column<RawMaterial>[] = [
    { key: 'sku', header: 'SKU', render: (r) => <span className="font-mono font-medium">{r.sku}</span> },
    { key: 'name', header: 'Material Name', render: (r) => <span className="font-medium text-slate-900">{r.name}</span> },
    { key: 'category_name', header: 'Category' },
    { key: 'uom', header: 'UoM' },
    {
      key: 'total_available_stock',
      header: 'Available Stock',
      render: (r) => (
        <span className={r.is_low_stock ? 'font-semibold text-red-600' : 'font-medium text-slate-800'}>
          {r.total_available_stock} {r.uom}
        </span>
      ),
    },
    { key: 'reorder_level', header: 'Reorder Level' },
    { key: 'standard_cost', header: 'Std Cost', render: (r) => `$${r.standard_cost}` },
    {
      key: 'is_low_stock',
      header: 'Stock Status',
      render: (r) => <StatusBadge status={r.is_low_stock ? 'FAILED' : 'ACTIVE'} />,
    },
  ];

  const batchCols: Column<{
    id: number;
    material_sku: string;
    material_name: string;
    batch_number: string;
    warehouse_name: string;
    remaining_quantity: string;
    reserved_quantity: string;
    available_quantity: string;
    quality_status: string;
  }>[] = [
    { key: 'batch_number', header: 'Batch #', render: (r) => <span className="font-mono font-medium">{r.batch_number}</span> },
    { key: 'material_sku', header: 'SKU' },
    { key: 'material_name', header: 'Material' },
    { key: 'warehouse_name', header: 'Warehouse' },
    { key: 'remaining_quantity', header: 'Remaining' },
    { key: 'reserved_quantity', header: 'Reserved' },
    { key: 'available_quantity', header: 'Available' },
    { key: 'quality_status', header: 'QC Status', render: (r) => <StatusBadge status={r.quality_status} /> },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Raw Material Management"
        subtitle="Track material SKUs, batch/lot traceability, expiry dates, and reorder thresholds"
        breadcrumbs={[{ label: 'Supply Chain' }, { label: 'Raw Materials' }]}
        actions={
          <RequirePermission code="materials.create">
            <button onClick={() => setCreateOpen(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> Register Material
            </button>
          </RequirePermission>
        }
      />

      <div className="flex gap-2 border-b border-slate-200">
        <button onClick={() => setTab('materials')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'materials' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Raw Materials ({matsData?.count ?? 0})
        </button>
        <button onClick={() => setTab('batches')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'batches' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Material Batches ({batchesData?.count ?? 0})
        </button>
      </div>

      {tab === 'materials' ? (
        <DataTable columns={matCols} data={matsData?.results || []} isLoading={isLoading} searchValue={search} onSearchChange={setSearch} page={page} totalPages={matsData?.total_pages || 1} onPageChange={setPage} />
      ) : (
        <DataTable columns={batchCols} data={batchesData?.results || []} isLoading={batchesLoading} searchValue={search} onSearchChange={setSearch} />
      )}

      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Register Raw Material">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMut.mutate({ ...form, category: Number(form.category) });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">SKU</label>
              <input className="erp-input" required value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Category</label>
              <select className="erp-input" required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                <option value="">Select Category</option>
                {(cats?.results || []).map((c: { id: number; name: string }) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Material Name</label>
            <input className="erp-input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">UoM</label>
              <select className="erp-input" value={form.uom} onChange={(e) => setForm({ ...form, uom: e.target.value })}>
                <option value="KG">KG</option>
                <option value="UNIT">UNIT</option>
                <option value="LITER">LITER</option>
                <option value="METER">METER</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Reorder Level</label>
              <input type="number" className="erp-input" value={form.reorder_level} onChange={(e) => setForm({ ...form, reorder_level: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Std Cost ($)</label>
              <input type="number" step="0.01" className="erp-input" value={form.standard_cost} onChange={(e) => setForm({ ...form, standard_cost: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Register Material</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
