import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { CostingPage } from '@/pages/CostingPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    total_pages: 1,
    results: [
      {
        id: 1,
        production_order: 10,
        order_number: 'PO-MFG-10',
        product_name: 'Valve V1',
        raw_material_cost: '1000.00',
        labor_cost: '120.00',
        machine_cost: '95.00',
        overhead_cost: '182.25',
        total_actual_cost: '1397.25',
        planned_cost: '1250.00',
        cost_variance: '147.25',
        cost_per_unit: '13.9725',
      },
    ],
  }),
  postAction: vi.fn(),
}));

describe('CostingPage Integration', () => {
  it('renders costing row and Recalculate button', async () => {
    renderWithProviders(<CostingPage />);
    expect(await screen.findByText('PO-MFG-10')).toBeInTheDocument();
    expect(screen.getByText('Recalculate')).toBeInTheDocument();
  });
});
