import { screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MachinesPage } from '@/pages/MachinesPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    total_pages: 1,
    results: [
      {
        id: 1,
        machine_code: 'MCH-CNC-01',
        name: 'Haas VF-2',
        category_name: 'CNC',
        location: 'Bay 1',
        status: 'OPERATIONAL',
        utilization_pct: '80.0',
        operating_hours: '1200.0',
      },
    ],
  }),
  postAction: vi.fn(),
}));

describe('MaintenanceWorkflow Integration', () => {
  it('opens Report Breakdown modal for operational machine', async () => {
    renderWithProviders(<MachinesPage />);
    const btn = await screen.findByText('Report Breakdown');
    fireEvent.click(btn);
    expect(screen.getByText(/Report Breakdown — MCH-CNC-01/)).toBeInTheDocument();
  });
});
