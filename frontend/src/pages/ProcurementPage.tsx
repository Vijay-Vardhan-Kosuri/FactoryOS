import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Plus, Check, Send, PackageCheck, ArrowRight } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface PR {
  id: number;
  req_number: string;
  department_name: string;
  requested_by_name: string;
  required_by_date: string;
  priority: string;
  status: string;
}

interface PO {
  id: number;
  po_number: string;
  supplier_name: string;
  order_date: string;
  expected_delivery_date: string;
  total_amount: string;
  status: string;
  items: Array<{ id: number; material_name: string; ordered_quantity: string; received_quantity: string }>;
}

export const ProcurementPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'requisitions' | 'orders' | 'grns'>('requisitions');
  const [prModal, setPrModal] = useState(false);
  const [convertPr, setConvertPr] = useState<PR | null>(null);
  const [selectedSupplierId, setSelectedSupplierId] = useState('');
  const [prForm, setPrForm] = useState({
    req_number: `PR-${Date.now().toString().slice(-6)}`,
    department: '',
    required_by_date: new Date(Date.now() + 7 * 86400000).toISOString().slice(0, 10),
    priority: 'HIGH',
    justification: '',
    material: '',
    quantity: '200',
  });

  const { data: prs, isLoading: prsLoading } = useQuery({
    queryKey: ['procurement-prs'],
    queryFn: () => fetchList('/procurement/requisitions/'),
  });

  const { data: pos, isLoading: posLoading } = useQuery({
    queryKey: ['procurement-pos'],
    queryFn: () => fetchList('/procurement/purchase-orders/'),
  });

  const { data: grns, isLoading: grnsLoading } = useQuery({
    queryKey: ['procurement-grns'],
    queryFn: () => fetchList('/procurement/grns/'),
  });

  const { data: depts } = useQuery({ queryKey: ['depts-list'], queryFn: () => fetchList('/auth/departments/', { page_size: 50 }) });
  const { data: mats } = useQuery({ queryKey: ['mats-list'], queryFn: () => fetchList('/materials/raw-materials/', { page_size: 100 }) });
  const { data: sups } = useQuery({ queryKey: ['sups-list'], queryFn: () => fetchList('/suppliers/', { page_size: 50 }) });

  const invalidateAll = () => {
    qc.invalidateQueries({ queryKey: ['procurement-prs'] });
    qc.invalidateQueries({ queryKey: ['procurement-pos'] });
    qc.invalidateQueries({ queryKey: ['procurement-grns'] });
  };

  const prAction = useMutation({
    mutationFn: ({ id, action, body }: { id: number; action: string; body?: unknown }) =>
      postAction(`/procurement/requisitions/${id}/${action}/`, body),
    onSuccess: () => {
      addToast('Requisition updated', 'success');
      invalidateAll();
      setConvertPr(null);
    },
    onError: () => addToast('Action failed', 'error'),
  });

  const poAction = useMutation({
    mutationFn: ({ id, action, body }: { id: number; action: string; body?: unknown }) =>
      postAction(`/procurement/purchase-orders/${id}/${action}/`, body),
    onSuccess: () => {
      addToast('Purchase order updated', 'success');
      invalidateAll();
    },
    onError: () => addToast('Action failed', 'error'),
  });

  const createPrMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/procurement/requisitions/', payload),
    onSuccess: () => {
      addToast('Purchase requisition created', 'success');
      invalidateAll();
      setPrModal(false);
    },
  });

  const prColumns: Column<PR>[] = [
    { key: 'req_number', header: 'Req #', render: (r) => <span className="font-mono font-medium">{r.req_number}</span> },
    { key: 'department_name', header: 'Department' },
    { key: 'requested_by_name', header: 'Requested By' },
    { key: 'required_by_date', header: 'Required By' },
    { key: 'priority', header: 'Priority', render: (r) => <StatusBadge status={r.priority} /> },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Workflow Actions',
      render: (r) => (
        <div className="flex flex-wrap gap-1">
          {r.status === 'DRAFT' && (
            <button onClick={() => prAction.mutate({ id: r.id, action: 'submit' })} className="erp-btn-secondary px-2 py-1 text-xs">
              Submit
            </button>
          )}
          {r.status === 'SUBMITTED' && (
            <button onClick={() => prAction.mutate({ id: r.id, action: 'review' })} className="erp-btn-secondary px-2 py-1 text-xs">
              Review
            </button>
          )}
          {(r.status === 'SUBMITTED' || r.status === 'REVIEWED') && (
            <RequirePermission code="procurement.approve">
              <button onClick={() => prAction.mutate({ id: r.id, action: 'approve' })} className="erp-btn-primary px-2 py-1 text-xs">
                <Check className="h-3 w-3" /> Approve
              </button>
            </RequirePermission>
          )}
          {r.status === 'APPROVED' && (
            <button onClick={() => setConvertPr(r)} className="erp-btn-primary px-2 py-1 text-xs">
              <ArrowRight className="h-3 w-3" /> Convert to PO
            </button>
          )}
        </div>
      ),
    },
  ];

  const poColumns: Column<PO>[] = [
    { key: 'po_number', header: 'PO #', render: (r) => <span className="font-mono font-medium">{r.po_number}</span> },
    { key: 'supplier_name', header: 'Supplier' },
    { key: 'order_date', header: 'Order Date' },
    { key: 'expected_delivery_date', header: 'Expected Delivery' },
    { key: 'total_amount', header: 'Total', render: (r) => `$${Number(r.total_amount).toLocaleString()}` },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <div className="flex flex-wrap gap-1">
          {(r.status === 'DRAFT' || r.status === 'PENDING_APPROVAL') && (
            <RequirePermission code="procurement.approve">
              <button onClick={() => poAction.mutate({ id: r.id, action: 'approve' })} className="erp-btn-primary px-2 py-1 text-xs">
                Approve PO
              </button>
            </RequirePermission>
          )}
          {r.status === 'APPROVED' && (
            <button onClick={() => poAction.mutate({ id: r.id, action: 'send-to-supplier' })} className="erp-btn-secondary px-2 py-1 text-xs">
              <Send className="h-3 w-3" /> Send
            </button>
          )}
          {(r.status === 'SENT_TO_SUPPLIER' || r.status === 'PARTIALLY_RECEIVED') && r.items?.length > 0 && (
            <button
              onClick={() =>
                poAction.mutate({
                  id: r.id,
                  action: 'receive-goods',
                  body: {
                    auto_pass_qc: true,
                    items: r.items.map((it) => ({
                      po_item_id: it.id,
                      received_quantity: Math.max(0, Number(it.ordered_quantity) - Number(it.received_quantity)),
                    })),
                  },
                })
              }
              className="erp-btn-primary px-2 py-1 text-xs"
            >
              <PackageCheck className="h-3 w-3" /> Receive Goods (GRN)
            </button>
          )}
        </div>
      ),
    },
  ];

  const grnColumns: Column<{ id: number; grn_number: string; po_number: string; warehouse_name: string; received_date: string; status: string }>[] = [
    { key: 'grn_number', header: 'GRN #', render: (r) => <span className="font-mono font-medium">{r.grn_number}</span> },
    { key: 'po_number', header: 'PO #' },
    { key: 'warehouse_name', header: 'Warehouse' },
    { key: 'received_date', header: 'Received Date' },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Procurement Management"
        subtitle="End-to-end purchase requisitions, PO approvals, and goods receipt notes"
        breadcrumbs={[{ label: 'Supply Chain' }, { label: 'Procurement' }]}
        actions={
          <RequirePermission code="procurement.create">
            <button onClick={() => setPrModal(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> New Requisition
            </button>
          </RequirePermission>
        }
      />

      <div className="flex gap-2 border-b border-slate-200">
        {(['requisitions', 'orders', 'grns'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-xs font-semibold border-b-2 capitalize ${
              tab === t ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'
            }`}
          >
            {t === 'grns' ? 'Goods Receipt Notes' : `Purchase ${t}`}
          </button>
        ))}
      </div>

      {tab === 'requisitions' && <DataTable columns={prColumns} data={prs?.results || []} isLoading={prsLoading} />}
      {tab === 'orders' && <DataTable columns={poColumns} data={pos?.results || []} isLoading={posLoading} />}
      {tab === 'grns' && <DataTable columns={grnColumns} data={grns?.results || []} isLoading={grnsLoading} />}

      <Modal isOpen={prModal} onClose={() => setPrModal(false)} title="Create Purchase Requisition">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createPrMut.mutate({
              req_number: prForm.req_number,
              department: Number(prForm.department),
              required_by_date: prForm.required_by_date,
              priority: prForm.priority,
              justification: prForm.justification,
              items: [{ material: Number(prForm.material), quantity: prForm.quantity }],
            });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Requisition #</label>
              <input className="erp-input" required value={prForm.req_number} onChange={(e) => setPrForm({ ...prForm, req_number: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Department</label>
              <select className="erp-input" required value={prForm.department} onChange={(e) => setPrForm({ ...prForm, department: e.target.value })}>
                <option value="">Select Department</option>
                {(depts?.results || []).map((d: { id: number; name: string }) => (
                  <option key={d.id} value={d.id}>{d.name}</option>
                ))}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Raw Material</label>
              <select className="erp-input" required value={prForm.material} onChange={(e) => setPrForm({ ...prForm, material: e.target.value })}>
                <option value="">Select Material</option>
                {(mats?.results || []).map((m: { id: number; sku: string; name: string }) => (
                  <option key={m.id} value={m.id}>{m.sku} - {m.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Quantity</label>
              <input type="number" className="erp-input" required value={prForm.quantity} onChange={(e) => setPrForm({ ...prForm, quantity: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Justification</label>
            <textarea className="erp-input" rows={2} value={prForm.justification} onChange={(e) => setPrForm({ ...prForm, justification: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setPrModal(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Create Requisition</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={!!convertPr} onClose={() => setConvertPr(null)} title={`Convert ${convertPr?.req_number || ''} to PO`}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (convertPr) {
              prAction.mutate({
                id: convertPr.id,
                action: 'convert-to-po',
                body: { supplier_id: Number(selectedSupplierId) },
              });
            }
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium mb-1">Select Approved Supplier</label>
            <select className="erp-input" required value={selectedSupplierId} onChange={(e) => setSelectedSupplierId(e.target.value)}>
              <option value="">Choose Supplier</option>
              {(sups?.results || []).map((s: { id: number; name: string }) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setConvertPr(null)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Generate Purchase Order</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
