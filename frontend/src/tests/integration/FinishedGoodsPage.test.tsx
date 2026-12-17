import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { FinishedGoodsPage } from '@/pages/FinishedGoodsPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    total_pages: 1,
    results: [
      {
        id: 1,
        batch_number: 'FG-BAT-01',
        product_sku: 'FG-01',
        product_name: 'Valve V1',
        warehouse_name: 'FG WH',
        available_quantity: '100',
        dispatchable_quantity: '100',
        quality_status: 'PASSED',
        packaging_status: 'UNPACKED',
      },
    ],
  }),
  postAction: vi.fn(),
}));

describe('FinishedGoodsPage Integration', () => {
  it('displays finished goods batch and Mark Packaged button', async () => {
    renderWithProviders(<FinishedGoodsPage />);
    expect(await screen.findByText('FG-BAT-01')).toBeInTheDocument();
    expect(screen.getByText('Mark Packaged')).toBeInTheDocument();
  });
});
