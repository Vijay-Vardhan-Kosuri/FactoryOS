import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Check, Play, Plus, ClipboardCheck, Lock, PackagePlus } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface ProdOrder {
  id: number;
  order_number: string;
  product_name: string;
  bom_code: string;
  line_name: string;
  planned_quantity: string;
  actual_quantity: string;
  completion_pct: number;
  priority: string;
  status: string;
  is_delayed: boolean;
}

export const ProductionPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'orders' | 'boms' | 'plans'>('orders');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [progressOrder, setProgressOrder] = useState<ProdOrder | null>(null);
  const [progressForm, setProgressForm] = useState({ produced_quantity: '50', wastage_quantity: '1', notes: '' });
  const [orderForm, setOrderForm] = useState({
    order_number: `PO-MFG-${Date.now().toString().slice(-6)}`,
    product: '',
    bom: '',
    production_line: '',
    planned_quantity: '100',
    planned_start_date: new Date().toISOString().slice(0, 10),
    planned_end_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
    priority: 'HIGH',
  });

  const { data: ordersData, isLoading } = useQuery({
    queryKey: ['production-orders', search, page],
    queryFn: () => fetchList('/production/orders/', { search, page }),
  });

  const { data: bomsData, isLoading: bomsLoading } = useQuery({
    queryKey: ['production-boms'],
    queryFn: () => fetchList('/production/boms/', { page_size: 50 }),
  });

  const { data: plansData, isLoading: plansLoading } = useQuery({
    queryKey: ['production-plans'],
    queryFn: () => fetchList('/production/plans/', { page_size: 50 }),
  });

  const { data: productsData } = useQuery({
    queryKey: ['fg-products-select'],
    queryFn: () => fetchList('/finished-goods/products/', { page_size: 50 }),
  });

  const { data: linesData } = useQuery({
    queryKey: ['prod-lines-select'],
    queryFn: () => fetchList('/production/lines/', { page_size: 50 }),
  });

  const orderAction = useMutation({
    mutationFn: ({ id, action, body }: { id: number; action: string; body?: unknown }) =>
      postAction(`/production/orders/${id}/${action}/`, body),
    onSuccess: () => {
      addToast('Production order updated', 'success');
      qc.invalidateQueries({ queryKey: ['production-orders'] });
      setProgressOrder(null);
    },
    onError: (err: unknown) => {
      const msg = (err as { response?: { data?: { error?: string } } })?.response?.data?.error || 'Action failed';
      addToast(msg, 'error');
    },
  });

  const createMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/production/orders/', payload),
    onSuccess: () => {
      addToast('Production order created', 'success');
      qc.invalidateQueries({ queryKey: ['production-orders'] });
      setCreateOpen(false);
    },
  });

  const orderCols: Column<ProdOrder>[] = [
    { key: 'order_number', header: 'Order #', render: (r) => <span className="font-mono font-medium">{r.order_number}</span> },
    { key: 'product_name', header: 'Product', render: (r) => <span className="font-medium text-slate-900">{r.product_name}</span> },
    { key: 'line_name', header: 'Line' },
    {
      key: 'progress',
      header: 'Output / Planned',
      render: (r) => (
        <div className="w-32">
          <div className="flex justify-between text-xs mb-1">
            <span>{r.actual_quantity} / {r.planned_quantity}</span>
            <span className="font-medium">{r.completion_pct}%</span>
          </div>
          <div className="h-1.5 w-full rounded bg-slate-200">
            <div className="h-1.5 rounded bg-blue-600" style={{ width: `${r.completion_pct}%` }} />
          </div>
        </div>
      ),
    },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Workflow Actions',
      render: (r) => (
        <div className="flex flex-wrap gap-1">
          {r.status === 'DRAFT' && (
            <RequirePermission code="production.approve">
              <button onClick={() => orderAction.mutate({ id: r.id, action: 'approve' })} className="erp-btn-primary px-2 py-1 text-xs">
                <Check className="h-3 w-3" /> Approve
              </button>
            </RequirePermission>
          )}
          {r.status === 'APPROVED' && (
            <button onClick={() => orderAction.mutate({ id: r.id, action: 'schedule' })} className="erp-btn-secondary px-2 py-1 text-xs">
              Schedule
            </button>
          )}
          {(r.status === 'APPROVED' || r.status === 'SCHEDULED') && (
            <button onClick={() => orderAction.mutate({ id: r.id, action: 'reserve-materials' })} className="erp-btn-secondary px-2 py-1 text-xs">
              <Lock className="h-3 w-3" /> Reserve Materials
            </button>
          )}
          {(r.status === 'MATERIALS_RESERVED' || r.status === 'SCHEDULED') && (
            <button onClick={() => orderAction.mutate({ id: r.id, action: 'start' })} className="erp-btn-primary px-2 py-1 text-xs">
              <Play className="h-3 w-3" /> Start
            </button>
          )}
          {r.status === 'IN_PROGRESS' && (
            <>
              <button onClick={() => setProgressOrder(r)} className="erp-btn-secondary px-2 py-1 text-xs">
                <PackagePlus className="h-3 w-3" /> Log Output
              </button>
              <button onClick={() => orderAction.mutate({ id: r.id, action: 'submit-qc' })} className="erp-btn-primary px-2 py-1 text-xs">
                <ClipboardCheck className="h-3 w-3" /> Submit QC
              </button>
            </>
          )}
          {r.status === 'QUALITY_INSPECTION' && (
            <button onClick={() => orderAction.mutate({ id: r.id, action: 'complete' })} className="erp-btn-primary px-2 py-1 text-xs">
              Complete Order
            </button>
          )}
        </div>
      ),
    },
  ];

  const bomCols: Column<{ id: number; bom_code: string; product_name: string; version: string; items: unknown[] }>[] = [
    { key: 'bom_code', header: 'BOM Code', render: (r) => <span className="font-mono font-medium">{r.bom_code}</span> },
    { key: 'product_name', header: 'Finished Product' },
    { key: 'version', header: 'Version' },
    { key: 'items', header: 'Components', render: (r) => `${r.items?.length || 0} raw materials` },
  ];

  const planCols: Column<{ id: number; plan_number: string; name: string; line_name: string; start_date: string; end_date: string; status: string }>[] = [
    { key: 'plan_number', header: 'Plan #', render: (r) => <span className="font-mono font-medium">{r.plan_number}</span> },
    { key: 'name', header: 'Plan Name' },
    { key: 'line_name', header: 'Production Line' },
    { key: 'start_date', header: 'Start' },
    { key: 'end_date', header: 'End' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Production Planning & Orders"
        subtitle="Manage Bills of Materials, capacity plans, material reservations, and shop-floor execution"
        breadcrumbs={[{ label: 'Manufacturing' }, { label: 'Production & BOM' }]}
        actions={
          <RequirePermission code="production.create">
            <button onClick={() => setCreateOpen(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> New Production Order
            </button>
          </RequirePermission>
        }
      />

      <div className="flex gap-2 border-b border-slate-200">
        {(['orders', 'boms', 'plans'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-xs font-semibold border-b-2 capitalize ${
              tab === t ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'
            }`}
          >
            {t === 'boms' ? 'Bills of Materials' : `Production ${t}`}
          </button>
        ))}
      </div>

      {tab === 'orders' && (
        <DataTable columns={orderCols} data={ordersData?.results || []} isLoading={isLoading} searchValue={search} onSearchChange={setSearch} page={page} totalPages={ordersData?.total_pages || 1} onPageChange={setPage} />
      )}
      {tab === 'boms' && <DataTable columns={bomCols} data={bomsData?.results || []} isLoading={bomsLoading} />}
      {tab === 'plans' && <DataTable columns={planCols} data={plansData?.results || []} isLoading={plansLoading} />}

      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Create Production Order">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMut.mutate({
              ...orderForm,
              product: Number(orderForm.product),
              bom: Number(orderForm.bom),
              production_line: Number(orderForm.production_line),
            });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Order #</label>
              <input className="erp-input" required value={orderForm.order_number} onChange={(e) => setOrderForm({ ...orderForm, order_number: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Planned Qty</label>
              <input type="number" className="erp-input" required value={orderForm.planned_quantity} onChange={(e) => setOrderForm({ ...orderForm, planned_quantity: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Finished Product</label>
            <select className="erp-input" required value={orderForm.product} onChange={(e) => setOrderForm({ ...orderForm, product: e.target.value })}>
              <option value="">Select Product</option>
              {(productsData?.results || []).map((p: { id: number; sku: string; name: string }) => (
                <option key={p.id} value={p.id}>{p.sku} - {p.name}</option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Bill of Materials</label>
              <select className="erp-input" required value={orderForm.bom} onChange={(e) => setOrderForm({ ...orderForm, bom: e.target.value })}>
                <option value="">Select BOM</option>
                {(bomsData?.results || []).map((b: { id: number; bom_code: string }) => (
                  <option key={b.id} value={b.id}>{b.bom_code}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Production Line</label>
              <select className="erp-input" required value={orderForm.production_line} onChange={(e) => setOrderForm({ ...orderForm, production_line: e.target.value })}>
                <option value="">Select Line</option>
                {(linesData?.results || []).map((l: { id: number; name: string }) => (
                  <option key={l.id} value={l.id}>{l.name}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Create Order</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={!!progressOrder} onClose={() => setProgressOrder(null)} title={`Record Production Output — ${progressOrder?.order_number || ''}`}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (progressOrder) {
              orderAction.mutate({ id: progressOrder.id, action: 'record-progress', body: progressForm });
            }
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Produced Quantity</label>
              <input type="number" className="erp-input" required value={progressForm.produced_quantity} onChange={(e) => setProgressForm({ ...progressForm, produced_quantity: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Wastage Quantity</label>
              <input type="number" className="erp-input" value={progressForm.wastage_quantity} onChange={(e) => setProgressForm({ ...progressForm, wastage_quantity: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Shift / Operator Notes</label>
            <textarea className="erp-input" rows={2} value={progressForm.notes} onChange={(e) => setProgressForm({ ...progressForm, notes: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setProgressOrder(null)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Record Output</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
