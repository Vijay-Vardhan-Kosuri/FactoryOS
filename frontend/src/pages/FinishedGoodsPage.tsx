import React, { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { PackageCheck } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { StatusBadge } from '@/components/ui/StatusBadge';
import { useToast } from '@/contexts/ToastContext';

export const FinishedGoodsPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();
  const [tab, setTab] = useState<'batches' | 'products'>('batches');

  const { data: batches, isLoading: bLoading } = useQuery({
    queryKey: ['fg-batches'],
    queryFn: () => fetchList('/finished-goods/batches/'),
  });

  const { data: products, isLoading: pLoading } = useQuery({
    queryKey: ['fg-products'],
    queryFn: () => fetchList('/finished-goods/products/'),
  });

  const packMut = useMutation({
    mutationFn: (id: number) => postAction(`/finished-goods/batches/${id}/mark-packaged/`),
    onSuccess: () => {
      addToast('Batch marked packaged & labeled', 'success');
      qc.invalidateQueries({ queryKey: ['fg-batches'] });
    },
  });

  const batchCols: Column<{
    id: number;
    batch_number: string;
    product_sku: string;
    product_name: string;
    warehouse_name: string;
    available_quantity: string;
    dispatchable_quantity: string;
    quality_status: string;
    packaging_status: string;
  }>[] = [
    { key: 'batch_number', header: 'Batch #', render: (r) => <span className="font-mono font-medium">{r.batch_number}</span> },
    { key: 'product_name', header: 'Product', render: (r) => `${r.product_sku} — ${r.product_name}` },
    { key: 'warehouse_name', header: 'Warehouse' },
    { key: 'available_quantity', header: 'Available' },
    { key: 'dispatchable_quantity', header: 'Dispatchable' },
    { key: 'quality_status', header: 'Quality', render: (r) => <StatusBadge status={r.quality_status} /> },
    { key: 'packaging_status', header: 'Packaging', render: (r) => <StatusBadge status={r.packaging_status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) =>
        r.packaging_status !== 'PACKAGED' && (
          <button onClick={() => packMut.mutate(r.id)} className="erp-btn-secondary px-2 py-1 text-xs">
            <PackageCheck className="h-3 w-3" /> Mark Packaged
          </button>
        ),
    },
  ];

  const prodCols: Column<{ id: number; sku: string; name: string; category: string; standard_selling_price: string; total_available_stock: string }>[] = [
    { key: 'sku', header: 'SKU', render: (r) => <span className="font-mono font-medium">{r.sku}</span> },
    { key: 'name', header: 'Product Name' },
    { key: 'category', header: 'Category' },
    { key: 'standard_selling_price', header: 'Selling Price', render: (r) => `$${r.standard_selling_price}` },
    { key: 'total_available_stock', header: 'Available Stock' },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Finished Goods Management"
        subtitle="Track production batches, packaging, labeling, and QC-approved dispatchable inventory"
        breadcrumbs={[{ label: 'Fulfillment & Finance' }, { label: 'Finished Goods' }]}
      />
      <div className="flex gap-2 border-b border-slate-200">
        <button onClick={() => setTab('batches')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'batches' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Finished Goods Batches
        </button>
        <button onClick={() => setTab('products')} className={`px-4 py-2 text-xs font-semibold border-b-2 ${tab === 'products' ? 'border-blue-700 text-blue-700' : 'border-transparent text-slate-500'}`}>
          Product Catalog
        </button>
      </div>
      {tab === 'batches' ? (
        <DataTable columns={batchCols} data={batches?.results || []} isLoading={bLoading} />
      ) : (
        <DataTable columns={prodCols} data={products?.results || []} isLoading={pLoading} />
      )}
    </div>
  );
};
