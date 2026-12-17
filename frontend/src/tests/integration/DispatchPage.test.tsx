import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { DispatchPage } from '@/pages/DispatchPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    total_pages: 1,
    results: [
      {
        id: 1,
        dispatch_number: 'DSP-2026-01',
        customer_name: 'L&T Heavy',
        transporter_name: 'BlueDart',
        vehicle_number: 'GJ-05-1234',
        scheduled_date: '2026-12-17',
        status: 'DRAFT',
      },
    ],
  }),
  postAction: vi.fn(),
}));

describe('DispatchPage Integration', () => {
  it('displays dispatch order and Approve button', async () => {
    renderWithProviders(<DispatchPage />);
    expect(await screen.findByText('DSP-2026-01')).toBeInTheDocument();
    expect(screen.getByText('Approve')).toBeInTheDocument();
  });
});
