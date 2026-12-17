import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { NotificationsPage } from '@/pages/NotificationsPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    results: [
      {
        id: 1,
        title: 'Low Stock Warning',
        message: 'RM-001 below threshold',
        category: 'LOW_STOCK',
        severity: 'WARNING',
        is_read: false,
        created_at: new Date().toISOString(),
      },
    ],
  }),
  postAction: vi.fn(),
}));

describe('NotificationsPage Integration', () => {
  it('renders unread notification and Mark Read button', async () => {
    renderWithProviders(<NotificationsPage />);
    expect(await screen.findByText('Low Stock Warning')).toBeInTheDocument();
    expect(screen.getByText('Mark Read')).toBeInTheDocument();
  });
});
