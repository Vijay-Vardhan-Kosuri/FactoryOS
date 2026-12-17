import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ReportsPage } from '@/pages/ReportsPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  apiClient: { get: vi.fn() },
  fetchList: vi.fn().mockImplementation((url: string) => {
    if (url.includes('catalog')) {
      return Promise.resolve([{ key: 'production_order_status', title: 'Production Order Status Report' }]);
    }
    return Promise.resolve({
      title: 'Production Order Status Report',
      headers: ['Order #', 'Status'],
      rows: [['PO-01', 'COMPLETED']],
      total_rows: 1,
    });
  }),
}));

describe('ReportsPage Integration', () => {
  it('renders report catalog, preview table and export buttons', async () => {
    renderWithProviders(<ReportsPage />);
    expect(screen.getByText('Export CSV')).toBeInTheDocument();
    expect(screen.getByText('Export PDF')).toBeInTheDocument();
    expect(await screen.findByText('PO-01')).toBeInTheDocument();
  });
});
