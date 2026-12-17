import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { WorkOrdersPage } from '@/pages/WorkOrdersPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('WorkOrdersPage', () => {
  it('renders shop-floor work orders header', () => {
    renderWithProviders(<WorkOrdersPage />);
    expect(screen.getByText('Shop-Floor Work Orders')).toBeInTheDocument();
  });
});
