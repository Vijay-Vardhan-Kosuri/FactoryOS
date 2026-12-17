import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { CheckCircle, Plus, Star } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PaginatedResponse } from '@/types';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { Modal } from '@/components/ui/Modal';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { useToast } from '@/contexts/ToastContext';

interface Supplier {
  id: number;
  code: string;
  name: string;
  category: number;
  category_name: string;
  contact_person: string;
  email: string;
  phone: string;
  city: string;
  status: string;
  is_verified: boolean;
  rating: string;
  payment_terms: string;
  bank_account_number: string;
}

export const SuppliersPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [evalTarget, setEvalTarget] = useState<Supplier | null>(null);
  const [evalScores, setEvalScores] = useState({ quality_score: '4.5', delivery_score: '4.5', price_score: '4.5', comments: '' });
  const [form, setForm] = useState({
    code: '',
    name: '',
    category: '',
    contact_person: '',
    email: '',
    phone: '',
    address: '',
    city: '',
    tax_id: '',
    payment_terms: 'Net 30',
  });

  const { data, isLoading } = useQuery<PaginatedResponse<Supplier>>({
    queryKey: ['suppliers', search, page],
    queryFn: () => fetchList('/suppliers/', { search, page }),
  });

  const { data: cats } = useQuery({
    queryKey: ['supplier-categories'],
    queryFn: () => fetchList('/suppliers/categories/', { page_size: 50 }),
  });

  const createMut = useMutation({
    mutationFn: (payload: Record<string, unknown>) => postAction('/suppliers/', payload),
    onSuccess: () => {
      addToast('Supplier registered', 'success');
      qc.invalidateQueries({ queryKey: ['suppliers'] });
      setCreateOpen(false);
    },
    onError: () => addToast('Failed to register supplier', 'error'),
  });

  const verifyMut = useMutation({
    mutationFn: (id: number) => postAction(`/suppliers/${id}/verify/`),
    onSuccess: () => {
      addToast('Supplier verified and activated', 'success');
      qc.invalidateQueries({ queryKey: ['suppliers'] });
    },
  });

  const evalMut = useMutation({
    mutationFn: ({ id, payload }: { id: number; payload: Record<string, unknown> }) =>
      postAction(`/suppliers/${id}/evaluate/`, payload),
    onSuccess: () => {
      addToast('Supplier evaluation recorded', 'success');
      qc.invalidateQueries({ queryKey: ['suppliers'] });
      setEvalTarget(null);
    },
  });

  const columns: Column<Supplier>[] = [
    { key: 'code', header: 'Code', render: (r) => <span className="font-mono font-medium">{r.code}</span> },
    { key: 'name', header: 'Supplier Name', render: (r) => <span className="font-medium text-slate-900">{r.name}</span> },
    { key: 'category_name', header: 'Category' },
    { key: 'city', header: 'City' },
    { key: 'rating', header: 'Rating', render: (r) => <span className="font-medium text-amber-600">★ {r.rating}</span> },
    { key: 'bank_account_number', header: 'Bank Account', render: (r) => <span className="font-mono text-xs">{r.bank_account_number || '-'}</span> },
    { key: 'status', header: 'Status', render: (r) => <StatusBadge status={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <div className="flex items-center gap-1.5">
          {!r.is_verified && (
            <RequirePermission code="suppliers.approve">
              <button onClick={() => verifyMut.mutate(r.id)} className="erp-btn-secondary px-2 py-1 text-xs">
                <CheckCircle className="h-3.5 w-3.5 text-emerald-600" /> Verify
              </button>
            </RequirePermission>
          )}
          <RequirePermission code="suppliers.update">
            <button onClick={() => setEvalTarget(r)} className="erp-btn-secondary px-2 py-1 text-xs">
              <Star className="h-3.5 w-3.5 text-amber-500" /> Evaluate
            </button>
          </RequirePermission>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Supplier Management"
        subtitle="Manage approved vendors, compliance verification, catalogs, and performance evaluations"
        breadcrumbs={[{ label: 'Supply Chain' }, { label: 'Suppliers' }]}
        actions={
          <RequirePermission code="suppliers.create">
            <button onClick={() => setCreateOpen(true)} className="erp-btn-primary">
              <Plus className="h-4 w-4" /> Register Supplier
            </button>
          </RequirePermission>
        }
      />

      <DataTable
        columns={columns}
        data={data?.results || []}
        isLoading={isLoading}
        searchValue={search}
        onSearchChange={setSearch}
        page={page}
        totalPages={data?.total_pages || 1}
        onPageChange={setPage}
      />

      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Register New Supplier">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMut.mutate({ ...form, category: Number(form.category) });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Supplier Code</label>
              <input className="erp-input" required placeholder="SUP-020" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} />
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
            <label className="block text-xs font-medium mb-1">Company Name</label>
            <input className="erp-input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Contact Person</label>
              <input className="erp-input" required value={form.contact_person} onChange={(e) => setForm({ ...form, contact_person: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Email</label>
              <input type="email" className="erp-input" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Phone</label>
              <input className="erp-input" required value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">City</label>
              <input className="erp-input" required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Address</label>
            <input className="erp-input" required value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Register Supplier</button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={!!evalTarget} onClose={() => setEvalTarget(null)} title={`Evaluate ${evalTarget?.name || ''}`}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (evalTarget) evalMut.mutate({ id: evalTarget.id, payload: evalScores });
          }}
          className="space-y-3"
        >
          <div className="grid grid-cols-3 gap-3">
            <div>
              <label className="block text-xs font-medium mb-1">Quality (0-5)</label>
              <input type="number" step="0.1" min="0" max="5" className="erp-input" value={evalScores.quality_score} onChange={(e) => setEvalScores({ ...evalScores, quality_score: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Delivery (0-5)</label>
              <input type="number" step="0.1" min="0" max="5" className="erp-input" value={evalScores.delivery_score} onChange={(e) => setEvalScores({ ...evalScores, delivery_score: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-medium mb-1">Price (0-5)</label>
              <input type="number" step="0.1" min="0" max="5" className="erp-input" value={evalScores.price_score} onChange={(e) => setEvalScores({ ...evalScores, price_score: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium mb-1">Comments</label>
            <textarea className="erp-input" rows={2} value={evalScores.comments} onChange={(e) => setEvalScores({ ...evalScores, comments: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setEvalTarget(null)} className="erp-btn-secondary">Cancel</button>
            <button type="submit" className="erp-btn-primary">Submit Evaluation</button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
