import { screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ProductionPage } from '@/pages/ProductionPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('ProductionWorkflow Integration', () => {
  it('opens Create Production Order modal on button click', () => {
    renderWithProviders(<ProductionPage />);
    fireEvent.click(screen.getByText('New Production Order'));
    expect(screen.getByText('Create Production Order')).toBeInTheDocument();
  });
});
