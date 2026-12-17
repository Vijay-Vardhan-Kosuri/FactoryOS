import { screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ProcurementPage } from '@/pages/ProcurementPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('ProcurementWorkflow Integration', () => {
  it('opens New Requisition modal on button click', () => {
    renderWithProviders(<ProcurementPage />);
    fireEvent.click(screen.getByText('New Requisition'));
    expect(screen.getByText('Create Purchase Requisition')).toBeInTheDocument();
  });
});
