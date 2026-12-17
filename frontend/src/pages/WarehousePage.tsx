import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { ArrowRightLeft, CheckCircle, Plus } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

export const WarehousePage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'warehouses' | 'transfers'>('warehouses');
  const [transferOpen, setTransferOpen] = useState(false);
  const [tForm, setTForm] = useState({
    transfer_number: `TRF-${Date.now().toString().slice(-6)}`,
    from_warehouse: '',
    to_warehouse: '',
    material: '',
    batch_number: '',
    quantity: '25',
  });

  const { data: whData, isLoading: whLoading } = useQuery({
    queryKey: ['warehouses'],
    queryFn: () => fetchList('/warehouse/warehouses/'),
  });

  const { data: trData, isLoading: trLoading } = useQuery({
    queryKey: ['warehouse-transfers'],
    queryFn: () => fetchList('/warehouse/transfers/'),
  });

  const { data: mats } = useQuery({
    queryKey: ['wh-mats'],
    queryFn: () => fetchList('/materials/raw-materials/', { page_size: 100 }),
  });

  const createTrMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/warehouse/transfers/', payload),
    onSuccess: () => {
      addToast('Warehouse transfer initiated', 'success');
      qc.invalidateQueries({ queryKey: ['warehouse-transfers'] });
      setTransferOpen(false);
    },
  });

  const completeTrMut = useMutation({
    mutationFn: (id: number) => postAction(`/warehouse/transfers/${id}/complete/`),
    onSuccess: () => {
      addToast('Warehouse transfer completed', 'success');
      qc.invalidateQueries({ queryKey: ['warehouse-transfers'] });
    },
    onError: (err: unknown) => {
      const msg = (err as { response?: { data?: { error?: string } } })?.response?.data?.error || 'Transfer failed';
      addToast(msg, 'error');
    },
  });

  const whCols: Column<{ id: number; code: string; name: string; warehouse_type: string; manager_name: string | null; capacity_units: string; zones_count: number; is_active: boolean }>[] = [
    { key: 'code', header: 'Code', render: (r) => <span className="font-mono font-medium">{r.code}</span> },
    { key: 'name', header: 'Warehouse Name', render: (r) => <span className="font-medium text-slate-900">{r.name}</span> },
    { key: 'warehouse_type', header: 'Type', render: (r) => <StatusBadge status={r.warehouse_type} /> },
    { key: 'manager_name', header: 'Manager', render: (r) => r.manager_name || '-' },
    { key: 'zones_count', header: 'Zones' },
    { key: 'capacity_units', header: 'Capacity' },
    { key: 'is_active', header: 'Status', render: (r) => <StatusBadge status={r.is_active ? 'ACTIVE' : 'INACTIVE'} /> },
  ];

  const trCols: Column<{ id: number; transfer_number: string; from_warehouse_name: string; to_warehouse_name: string; material_name: string | null; quantity: string; status: string }>[] = [
    { key: 'transfer_number', header: 'Transfer #', render: (r) => <span className="font-mono font-medium">{r.transfer_number}</span> },
    { key: 'from_warehouse_name', header: 'From' },
    { key: 'to_warehouse_name', header: 'To' },
    { key: 'material_name', header: 'Material', render: (r) => r.material_name || '-' },
    { key: 'quantity', header: 'Qty' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) =>
        r.status === 'DRAFT' && (
          <RequirePermission code="warehouse.manage">
            <button onClick={() => completeTrMut.mutate(r.id)} className="erp-btn-primary px-2 py-1 text-xs">
              <CheckCircle className="h-3 w-3" /> Complete Transfer
            </button>
          </RequirePermission>
        ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Warehouse Management"
        subtitle="Multi-warehouse storage zones, racks, bins, and inter-warehouse stock transfers"
        breadcrumbs={[{ label: 'Supply Chain' }, { label: 'Warehouses' }]}
        actions={
          <RequirePermission code="warehouse.create">
            <button onClick={() => setTransferOpen(true)} className="erp-btn-primary">
              <ArrowRightLeft className="h-4 w-4" /> New Transfer
            </button>
          </RequirePermission>
        }
      />

      <div className="flex gap-2 border-b border-slate-200">
        <button onClick={() => setTab('warehouses')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'warehouses' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Warehouses ({whData?.count ?? 0})
        </button>
        <button onClick={() => setTab('transfers')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'transfers' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Stock Transfers ({trData?.count ?? 0})
        </button>
      </div>

      {tab === 'warehouses' ? (
        <DataTable columns={whCols} data={whData?.results || []} isLoading={whLoading} />
      ) : (
        <DataTable columns={trCols} data={trData?.results || []} isLoading={trLoading} />
      )}

      <Modal isOpen={transferOpen} onClose={() => setTransferOpen(false)} title="Initiate Warehouse Transfer">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createTrMut.mutate({
              transfer_number: tForm.transfer_number,
              from_warehouse: Number(tForm.from_warehouse),
              to_warehouse: Number(tForm.to_warehouse),
              material: tForm.material ? Number(tForm.material) : null,
              batch_number: tForm.batch_number,
              quantity: tForm.quantity,
            });
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium mb-1">Transfer #</label>
            <input className="erp-input" required value={tForm.transfer_number} onChange={(e) => setTForm({ ...tForm, transfer_number: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">From Warehouse</label>
              <select className="erp-input" required value={tForm.from_warehouse} onChange={(e) => setTForm({ ...tForm, from_warehouse: e.target.value })}>
                <option value="">Select Source</option>
                {(whData?.results || []).map((w: { id: number; name: string }) => (
                  <option key={w.id} value={w.id}>{w.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">To Warehouse</label>
              <select className="erp-input" required value={tForm.to_warehouse} onChange={(e) => setTForm({ ...tForm, to_warehouse: e.target.value })}>
                <option value="">Select Destination</option>
                {(whData?.results || []).map((w: { id: number; name: string }) => (
                  <option key={w.id} value={w.id}>{w.name}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Material</label>
              <select className="erp-input" value={tForm.material} onChange={(e) => setTForm({ ...tForm, material: e.target.value })}>
                <option value="">Optional Material</option>
                {(mats?.results || []).map((m: { id: number; sku: string; name: string }) => (
                  <option key={m.id} value={m.id}>{m.sku} - {m.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Quantity</label>
              <input type="number" className="erp-input" required value={tForm.quantity} onChange={(e) => setTForm({ ...tForm, quantity: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setTransferOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Create Transfer</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
