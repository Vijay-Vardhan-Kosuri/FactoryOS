import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ProductionPage } from '@/pages/ProductionPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('ProductionPage', () => {
  it('renders production planning and new order button', () => {
    renderWithProviders(<ProductionPage />);
    expect(screen.getByText('Production Planning & Orders')).toBeInTheDocument();
    expect(screen.getByText('New Production Order')).toBeInTheDocument();
    expect(screen.getByText('Bills of Materials')).toBeInTheDocument();
  });
});
