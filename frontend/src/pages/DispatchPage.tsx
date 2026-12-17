import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, Package, Plus, Truck, CheckCircle2 } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface DispatchOrder {
  id: number;
  dispatch_number: string;
  customer_name: string;
  transporter_name: string | null;
  vehicle_number: string;
  scheduled_date: string;
  status: string;
}

export const DispatchPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [createOpen, setCreateOpen] = useState(false);
  const [form, setForm] = useState({
    dispatch_number: `DSP-${Date.now().toString().slice(-6)}`,
    customer_name: '',
    customer_address: '',
    finished_batch: '',
    quantity: '10',
  });

  const { data, isLoading } = useQuery({
    queryKey: ['dispatch-orders'],
    queryFn: () => fetchList('/dispatch/orders/'),
  });

  const { data: fgBatches } = useQuery({
    queryKey: ['dispatch-fg-batches'],
    queryFn: () => fetchList('/finished-goods/batches/', { quality_status: 'PASSED', page_size: 50 }),
  });

  const dispatchAction = useMutation({
    mutationFn: ({ id, action }: { id: number; action: string }) => postAction(`/dispatch/orders/${id}/${action}/`),
    onSuccess: () => {
      addToast('Dispatch order updated', 'success');
      qc.invalidateQueries({ queryKey: ['dispatch-orders'] });
    },
    onError: (err: unknown) => {
      const msg = (err as { response?: { data?: { error?: string } } })?.response?.data?.error || 'Dispatch action failed';
      addToast(msg, 'error');
    },
  });

  const createMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/dispatch/orders/', payload),
    onSuccess: () => {
      addToast('Dispatch order created', 'success');
      qc.invalidateQueries({ queryKey: ['dispatch-orders'] });
      setCreateOpen(false);
    },
  });

  const columns: Column<DispatchOrder>[] = [
    { key: 'dispatch_number', header: 'Dispatch #', render: (r) => <span className="font-mono font-medium">{r.dispatch_number}</span> },
    { key: 'customer_name', header: 'Customer', render: (r) => <span className="font-medium text-slate-900">{r.customer_name}</span> },
    { key: 'transporter_name', header: 'Transporter', render: (r) => r.transporter_name || '-' },
    { key: 'vehicle_number', header: 'Vehicle', render: (r) => r.vehicle_number || '-' },
    { key: 'scheduled_date', header: 'Scheduled' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Workflow Actions',
      render: (r) => (
        <div className="flex flex-wrap gap-1">
          {(r.status === 'DRAFT' || r.status === 'PENDING_APPROVAL') && (
            <RequirePermission code="dispatch.approve">
              <button onClick={() => dispatchAction.mutate({ id: r.id, action: 'approve' })} className="erp-btn-primary px-2 py-1 text-xs">
                <Check className="h-3 w-3" /> Approve
              </button>
            </RequirePermission>
          )}
          {r.status === 'APPROVED' && (
            <button onClick={() => dispatchAction.mutate({ id: r.id, action: 'pick-and-pack' })} className="erp-btn-secondary px-2 py-1 text-xs">
              <Package className="h-3 w-3" /> Pick & Pack
            </button>
          )}
          {(r.status === 'APPROVED' || r.status === 'PACKED') && (
            <button onClick={() => dispatchAction.mutate({ id: r.id, action: 'complete-dispatch' })} className="erp-btn-primary px-2 py-1 text-xs">
              <Truck className="h-3 w-3" /> Dispatch
            </button>
          )}
          {r.status === 'DISPATCHED' && (
            <button onClick={() => dispatchAction.mutate({ id: r.id, action: 'confirm-delivery' })} className="erp-btn-secondary px-2 py-1 text-xs">
              <CheckCircle2 className="h-3 w-3 text-emerald-600" /> Confirm Delivery
            </button>
          )}
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Dispatch & Logistics Management"
        subtitle="Verify QC-approved finished goods, generate picking/packing lists, and manage shipments"
        breadcrumbs={[{ label: 'Fulfillment & Finance' }, { label: 'Dispatch & Logistics' }]}
        actions={
          <RequirePermission code="dispatch.create">
            <button onClick={() => setCreateOpen(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> New Dispatch Order
            </button>
          </RequirePermission>
        }
      />
      <DataTable columns={columns} data={data?.results || []} isLoading={isLoading} />

      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Create Dispatch Order">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const batchObj = (fgBatches?.results || []).find((b: { id: number }) => b.id === Number(form.finished_batch));
            createMut.mutate({
              dispatch_number: form.dispatch_number,
              customer_name: form.customer_name,
              customer_address: form.customer_address,
              items: batchObj
                ? [{ product: batchObj.product, finished_batch: batchObj.id, quantity: form.quantity }]
                : [],
            });
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium mb-1">Dispatch #</label>
            <input className="erp-input" required value={form.dispatch_number} onChange={(e) => setForm({ ...form, dispatch_number: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Customer Name</label>
            <input className="erp-input" required value={form.customer_name} onChange={(e) => setForm({ ...form, customer_name: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Shipping Address</label>
            <input className="erp-input" required value={form.customer_address} onChange={(e) => setForm({ ...form, customer_address: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">QC-Passed Batch</label>
              <select className="erp-input" required value={form.finished_batch} onChange={(e) => setForm({ ...form, finished_batch: e.target.value })}>
                <option value="">Select Batch</option>
                {(fgBatches?.results || []).map((b: { id: number; batch_number: string; product_name: string; dispatchable_quantity: string }) => (
                  <option key={b.id} value={b.id}>
                    {b.batch_number} ({b.dispatchable_quantity} avail)
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Quantity</label>
              <input type="number" className="erp-input" required value={form.quantity} onChange={(e) => setForm({ ...form, quantity: e.target.value })} />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Create Dispatch</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
