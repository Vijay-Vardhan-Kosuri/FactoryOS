import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { WarehousePage } from '@/pages/WarehousePage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('WarehousePage', () => {
  it('renders warehouse management and new transfer button', () => {
    renderWithProviders(<WarehousePage />);
    expect(screen.getByText('Warehouse Management')).toBeInTheDocument();
    expect(screen.getByText('New Transfer')).toBeInTheDocument();
  });
});
