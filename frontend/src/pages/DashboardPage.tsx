import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import {
  Factory,
  AlertTriangle,
  Cog,
  CheckCircle2,
  Package,
  DollarSign,
  ShoppingCart,
  Clock,
} from 'lucide-react';
import { fetchList } from '@/services/api';
import { DashboardData, Department, PaginatedResponse } from '@/types';
import { PageHeader } from '@/components/ui/PageHeader';
import { KpiCard } from '@/components/ui/KpiCard';
import { StatusBadge } from '@/components/ui/StatusBadge';

const PIE_COLORS = ['#1d4ed8', '#059669', '#d97706', '#6366f1', '#dc2626'];

export const DashboardPage: React.FC = () => {
  const [departmentId, setDepartmentId] = useState('');
  const [lineId, setLineId] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');

  const { data: departments } = useQuery<PaginatedResponse<Department>>({
    queryKey: ['departments-filter'],
    queryFn: () => fetchList('/auth/departments/', { page_size: 50 }),
  });

  const { data: lines } = useQuery({
    queryKey: ['lines-filter'],
    queryFn: () => fetchList('/production/lines/', { page_size: 50 }),
  });

  const { data, isLoading, error } = useQuery<DashboardData>({
    queryKey: ['executive-dashboard', departmentId, lineId, dateFrom, dateTo],
    queryFn: () =>
      fetchList('/dashboard/executive/', {
        ...(departmentId ? { department_id: departmentId } : {}),
        ...(lineId ? { line_id: lineId } : {}),
        ...(dateFrom ? { date_from: dateFrom } : {}),
        ...(dateTo ? { date_to: dateTo } : {}),
      }),
  });

  const kpis = data?.kpis;

  return (
    <div className="space-y-5">
      <PageHeader
        title="Executive Manufacturing Dashboard"
        subtitle="Real-time plant operations, inventory valuation, machine health, and quality metrics"
        breadcrumbs={[{ label: 'FactoryOS' }, { label: 'Executive Dashboard' }]}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={departmentId}
              onChange={(e) => setDepartmentId(e.target.value)}
              className="erp-input w-44"
              aria-label="Filter by department"
            >
              <option value="">All Departments</option>
              {departments?.results?.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
            <select
              value={lineId}
              onChange={(e) => setLineId(e.target.value)}
              className="erp-input w-44"
              aria-label="Filter by production line"
            >
              <option value="">All Production Lines</option>
              {(lines?.results || []).map((l: { id: number; name: string }) => (
                <option key={l.id} value={l.id}>
                  {l.name}
                </option>
              ))}
            </select>
            <input
              type="date"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
              className="erp-input w-36"
              aria-label="Date from"
            />
            <input
              type="date"
              value={dateTo}
              onChange={(e) => setDateTo(e.target.value)}
              className="erp-input w-36"
              aria-label="Date to"
            />
          </div>
        }
      />

      {isLoading ? (
        <div className="erp-card p-10 text-center text-sm text-slate-500">Loading plant metrics...</div>
      ) : error || !kpis ? (
        <div className="erp-card p-10 text-center text-sm text-red-600">
          Failed to load dashboard metrics. Please verify backend connectivity.
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            <KpiCard
              label="Total Production Output"
              value={kpis.total_production_output.toLocaleString()}
              subtext={`Efficiency: ${kpis.production_efficiency_pct}% | Monthly: ${kpis.monthly_production}`}
              icon={<Factory className="h-5 w-5" />}
              accent="blue"
            />
            <KpiCard
              label="Active / Delayed Orders"
              value={`${kpis.active_production_orders} / ${kpis.delayed_production_orders}`}
              subtext={`Pending Approval: ${kpis.pending_production_orders}`}
              icon={<Clock className="h-5 w-5" />}
              accent={kpis.delayed_production_orders > 0 ? 'amber' : 'emerald'}
            />
            <KpiCard
              label="Machine Utilization"
              value={`${kpis.machine_utilization_pct}%`}
              subtext={`Downtime (30d): ${kpis.machine_downtime_minutes} min`}
              icon={<Cog className="h-5 w-5" />}
              accent="emerald"
            />
            <KpiCard
              label="Quality Rejection Rate"
              value={`${kpis.quality_rejection_rate_pct}%`}
              subtext={`Avg Supplier Rating: ${kpis.avg_supplier_rating} / 5.0`}
              icon={<CheckCircle2 className="h-5 w-5" />}
              accent={kpis.quality_rejection_rate_pct > 5 ? 'red' : 'emerald'}
            />
            <KpiCard
              label="Inventory Valuation"
              value={`$${kpis.inventory_valuation.toLocaleString()}`}
              subtext={`Raw Material Units: ${kpis.total_raw_material_units.toLocaleString()}`}
              icon={<DollarSign className="h-5 w-5" />}
              accent="blue"
            />
            <KpiCard
              label="Low-Stock Alerts"
              value={kpis.low_stock_alerts_count}
              subtext="Materials at or below reorder level"
              icon={<AlertTriangle className="h-5 w-5" />}
              accent={kpis.low_stock_alerts_count > 0 ? 'red' : 'emerald'}
            />
            <KpiCard
              label="Finished Goods Available"
              value={kpis.finished_goods_available.toLocaleString()}
              subtext="QC-approved dispatchable units"
              icon={<Package className="h-5 w-5" />}
              accent="emerald"
            />
            <KpiCard
              label="Pending Procurement"
              value={kpis.pending_procurement_requests}
              subtext="Requisitions awaiting review/approval"
              icon={<ShoppingCart className="h-5 w-5" />}
              accent="amber"
            />
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="erp-card p-4 lg:col-span-2">
              <h2 className="text-sm font-semibold text-slate-800 mb-3">7-Day Production Output vs. Wastage</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.production_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="output" name="Produced Units" fill="#1d4ed8" radius={[3, 3, 0, 0]} />
                    <Bar dataKey="wastage" name="Wastage" fill="#dc2626" radius={[3, 3, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="erp-card p-4">
              <h2 className="text-sm font-semibold text-slate-800 mb-3">Manufacturing Cost Breakdown</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data.cost_breakdown}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      outerRadius={75}
                      label={({ name }) => name}
                    >
                      {data.cost_breakdown.map((_, i) => (
                        <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <div className="erp-card p-4">
              <h2 className="text-sm font-semibold text-slate-800 mb-3">Low-Stock Raw Material Alerts</h2>
              {data.low_stock_alerts.length === 0 ? (
                <p className="text-xs text-slate-500 py-4">All raw materials are above reorder levels.</p>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500">
                        <th className="py-2">SKU</th>
                        <th className="py-2">Material</th>
                        <th className="py-2">Available</th>
                        <th className="py-2">Reorder Level</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {data.low_stock_alerts.map((m) => (
                        <tr key={m.id}>
                          <td className="py-2 font-mono font-medium">{m.sku}</td>
                          <td className="py-2">{m.name}</td>
                          <td className="py-2 text-red-600 font-semibold">
                            {m.available} {m.uom}
                          </td>
                          <td className="py-2 text-slate-500">
                            {m.reorder_level} {m.uom}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            <div className="erp-card p-4">
              <h2 className="text-sm font-semibold text-slate-800 mb-3">Recent Operational Activities</h2>
              <div className="divide-y divide-slate-100 max-h-64 overflow-y-auto">
                {data.recent_activities.map((act) => (
                  <div key={act.id} className="flex items-center justify-between py-2 text-xs">
                    <div className="min-w-0 pr-2">
                      <span className="font-medium text-slate-800">{act.actor_email || 'System'}</span>{' '}
                      <span className="text-slate-500">• {act.module}</span>
                      <div className="text-slate-600 truncate">{act.entity_repr || act.action}</div>
                    </div>
                    <StatusBadge status={act.action} />
                  </div>
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
};
