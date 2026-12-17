import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { InventoryPage } from '@/pages/InventoryPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [], total_raw_material_value: 0, by_warehouse: [] }),
  postAction: vi.fn(),
}));

describe('InventoryPage', () => {
  it('renders inventory ledger and stock adjustment button', () => {
    renderWithProviders(<InventoryPage />);
    expect(screen.getByText('Inventory Ledger & Valuation')).toBeInTheDocument();
    expect(screen.getByText('Stock Adjustment')).toBeInTheDocument();
  });
});
