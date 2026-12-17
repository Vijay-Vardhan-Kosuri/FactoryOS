import React from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { RefreshCw } from 'lucide-react';
import { fetchList, postAction } from '@/services/api';
import { PageHeader } from '@/components/ui/PageHeader';
import { DataTable, Column } from '@/components/ui/DataTable';
import { useToast } from '@/contexts/ToastContext';

interface CostRow {
  id: number;
  production_order: number;
  order_number: string;
  product_name: string;
  raw_material_cost: string;
  labor_cost: string;
  machine_cost: string;
  overhead_cost: string;
  total_actual_cost: string;
  planned_cost: string;
  cost_variance: string;
  cost_per_unit: string;
}

export const CostingPage: React.FC = () => {
  const { addToast } = useToast();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ['manufacturing-costs'],
    queryFn: () => fetchList('/costing/manufacturing-costs/'),
  });

  const recalcMut = useMutation({
    mutationFn: (production_order_id: number) =>
      postAction('/costing/manufacturing-costs/recalculate/', { production_order_id }),
    onSuccess: () => {
      addToast('Manufacturing cost recalculated', 'success');
      qc.invalidateQueries({ queryKey: ['manufacturing-costs'] });
    },
  });

  const columns: Column<CostRow>[] = [
    { key: 'order_number', header: 'Order #', render: (r) => <span className="font-mono font-medium">{r.order_number}</span> },
    { key: 'product_name', header: 'Product' },
    { key: 'raw_material_cost', header: 'Material', render: (r) => `$${r.raw_material_cost}` },
    { key: 'labor_cost', header: 'Labor', render: (r) => `$${r.labor_cost}` },
    { key: 'machine_cost', header: 'Machine', render: (r) => `$${r.machine_cost}` },
    { key: 'overhead_cost', header: 'Overhead', render: (r) => `$${r.overhead_cost}` },
    { key: 'total_actual_cost', header: 'Actual Total', render: (r) => <span className="font-semibold">${r.total_actual_cost}</span> },
    {
      key: 'cost_variance',
      header: 'Variance',
      render: (r) => (
        <span className={Number(r.cost_variance) > 0 ? 'text-red-600 font-medium' : 'text-emerald-600 font-medium'}>
          ${r.cost_variance}
        </span>
      ),
    },
    { key: 'cost_per_unit', header: 'Unit Cost', render: (r) => `$${r.cost_per_unit}` },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) => (
        <button onClick={() => recalcMut.mutate(r.production_order)} className="erp-btn-secondary px-2 py-1 text-xs">
          <RefreshCw className="h-3 w-3" /> Recalculate
        </button>
      ),
    },
  ];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Manufacturing Cost Management"
        subtitle="Batch-wise material, labor, machine, overhead, wastage costing and variance analysis"
        breadcrumbs={[{ label: 'Fulfillment & Finance' }, { label: 'Manufacturing Costing' }]}
      />
      <DataTable columns={columns} data={data?.results || []} isLoading={isLoading} />
    </div>
  );
};
