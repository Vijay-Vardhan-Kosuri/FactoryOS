import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { DashboardPage } from '@/pages/DashboardPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    kpis: {
      total_production_output: 1200,
      daily_production: 150,
      weekly_production: 600,
      monthly_production: 1200,
      active_production_orders: 8,
      pending_production_orders: 3,
      delayed_production_orders: 1,
      total_raw_material_units: 5400,
      low_stock_alerts_count: 2,
      finished_goods_available: 420,
      machine_utilization_pct: 82.4,
      machine_downtime_minutes: 90,
      quality_rejection_rate_pct: 1.5,
      production_efficiency_pct: 91.2,
      avg_supplier_rating: 4.5,
      inventory_valuation: 45000,
      pending_procurement_requests: 4,
    },
    machines_by_status: { OPERATIONAL: 18 },
    low_stock_alerts: [],
    production_trend: [],
    cost_breakdown: [],
    inventory_by_warehouse: [],
    recent_activities: [],
  }),
}));

describe('DashboardPage', () => {
  it('renders executive dashboard header and KPIs', async () => {
    renderWithProviders(<DashboardPage />);
    expect(screen.getByText('Executive Manufacturing Dashboard')).toBeInTheDocument();
    expect(await screen.findByText('82.4%')).toBeInTheDocument();
  });
});
