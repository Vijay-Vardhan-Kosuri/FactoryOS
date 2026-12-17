import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ProcurementPage } from '@/pages/ProcurementPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('ProcurementPage', () => {
  it('renders procurement tabs and new requisition button', () => {
    renderWithProviders(<ProcurementPage />);
    expect(screen.getByText('Procurement Management')).toBeInTheDocument();
    expect(screen.getByText('New Requisition')).toBeInTheDocument();
    expect(screen.getByText('Goods Receipt Notes')).toBeInTheDocument();
  });
});
