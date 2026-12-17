import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { SuppliersPage } from '@/pages/SuppliersPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('SuppliersPage', () => {
  it('renders suppliers page and register button', () => {
    renderWithProviders(<SuppliersPage />);
    expect(screen.getByText('Supplier Management')).toBeInTheDocument();
    expect(screen.getByText('Register Supplier')).toBeInTheDocument();
  });
});
