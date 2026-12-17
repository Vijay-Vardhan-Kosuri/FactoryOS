import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { SlidersHorizontal } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { KpiCard } from '@/components/ui/KpiCard';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface InvTx {
  id: number;
  transaction_number: string;
  transaction_type: string;
  warehouse_name: string;
  material_sku: string | null;
  material_name: string | null;
  quantity: string;
  balance_after: string;
  total_value: string;
  created_at: string;
}

export const InventoryPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [adjustOpen, setAdjustOpen] = useState(false);
  const [adjustForm, setAdjustForm] = useState({ batch_id: '', delta_quantity: '10', reason: 'Cycle count reconciliation' });

  const { data: txData, isLoading } = useQuery({
    queryKey: ['inventory-transactions', search, page],
    queryFn: () => fetchList('/inventory/transactions/', { search, page }),
  });

  const { data: valuation } = useQuery({
    queryKey: ['inventory-valuation'],
    queryFn: () => fetchList('/inventory/transactions/valuation/'),
  });

  const { data: batches } = useQuery({
    queryKey: ['inv-batches-select'],
    queryFn: () => fetchList('/materials/batches/', { page_size: 100 }),
  });

  const adjustMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/inventory/transactions/adjust/', payload),
    onSuccess: () => {
      addToast('Inventory adjusted and ledger updated', 'success');
      qc.invalidateQueries({ queryKey: ['inventory-transactions'] });
      qc.invalidateQueries({ queryKey: ['inventory-valuation'] });
      setAdjustOpen(false);
    },
    onError: (err: unknown) => {
      const msg = (err as { response?: { data?: { error?: string } } })?.response?.data?.error || 'Adjustment failed';
      addToast(msg, 'error');
    },
  });

  const columns: Column<InvTx>[] = [
    { key: 'transaction_number', header: 'Tx #', render: (r) => <span className="font-mono text-xs font-medium">{r.transaction_number}</span> },
    { key: 'transaction_type', header: 'Type', render: (r) => <StatusBadge status={r.transaction_type} /> },
    { key: 'warehouse_name', header: 'Warehouse' },
    { key: 'material_name', header: 'Item', render: (r) => r.material_name || 'Finished Goods' },
    { key: 'quantity', header: 'Quantity' },
    { key: 'balance_after', header: 'Balance After' },
    { key: 'total_value', header: 'Value', render: (r) => `$${Number(r.total_value).toFixed(2)}` },
    { key: 'created_at', header: 'Timestamp', render: (r) => new Date(r.created_at).toLocaleString() },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Inventory Ledger & Valuation"
        subtitle="Immutable transaction ledger, real-time stock valuation, and cycle count adjustments"
        breadcrumbs={[{ label: 'Supply Chain' }, { label: 'Inventory Ledger' }]}
        actions={
          <RequirePermission code="inventory.manage">
            <button onClick={() => setAdjustOpen(true)} className="erp-btn-primary">
              <SlidersHorizontal className="h-4 w-4" /> Stock Adjustment
            </button>
          </RequirePermission>
        }
      />

      {valuation && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <KpiCard
            label="Total Raw Material Valuation"
            value={`$${Number(valuation.total_raw_material_value || 0).toLocaleString()}`}
            accent="blue"
          />
          <KpiCard label="Total Ledger Entries" value={txData?.count ?? 0} accent="slate" />
          <KpiCard label="Active Warehouses" value={(valuation.by_warehouse || []).length} accent="emerald" />
        </div>
      )}

      <DataTable
        columns={columns}
        data={txData?.results || []}
        isLoading={isLoading}
        searchValue={search}
        onSearchChange={setSearch}
        page={page}
        totalPages={txData?.total_pages || 1}
        onPageChange={setPage}
      />

      <Modal isOpen={adjustOpen} onClose={() => setAdjustOpen(false)} title="Record Stock Adjustment">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            adjustMut.mutate({
              batch_id: Number(adjustForm.batch_id),
              delta_quantity: adjustForm.delta_quantity,
              reason: adjustForm.reason,
            });
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium mb-1">Material Batch</label>
            <select className="erp-input" required value={adjustForm.batch_id} onChange={(e) => setAdjustForm({ ...adjustForm, batch_id: e.target.value })}>
              <option value="">Select Batch</option>
              {(batches?.results || []).map((b: { id: number; batch_number: string; material_name: string; remaining_quantity: string }) => (
                <option key={b.id} value={b.id}>
                  {b.batch_number} — {b.material_name} (Rem: {b.remaining_quantity})
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Delta Quantity (+ or -)</label>
            <input type="number" step="0.001" className="erp-input" required value={adjustForm.delta_quantity} onChange={(e) => setAdjustForm({ ...adjustForm, delta_quantity: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Reconciliation Reason</label>
            <input className="erp-input" required value={adjustForm.reason} onChange={(e) => setAdjustForm({ ...adjustForm, reason: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setAdjustOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Apply Adjustment</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
