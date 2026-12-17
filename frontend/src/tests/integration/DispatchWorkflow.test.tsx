import { screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { DispatchPage } from '@/pages/DispatchPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('DispatchWorkflow Integration', () => {
  it('opens Create Dispatch Order modal', () => {
    renderWithProviders(<DispatchPage />);
    fireEvent.click(screen.getByText('New Dispatch Order'));
    expect(screen.getByText('Create Dispatch Order')).toBeInTheDocument();
  });
});
