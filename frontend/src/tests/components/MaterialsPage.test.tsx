import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MaterialsPage } from '@/pages/MaterialsPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('MaterialsPage', () => {
  it('renders raw materials management and register button', () => {
    renderWithProviders(<MaterialsPage />);
    expect(screen.getByText('Raw Material Management')).toBeInTheDocument();
    expect(screen.getByText('Register Material')).toBeInTheDocument();
  });
});
