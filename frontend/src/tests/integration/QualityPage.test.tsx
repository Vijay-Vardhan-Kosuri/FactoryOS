import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { QualityPage } from '@/pages/QualityPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    total_pages: 1,
    results: [
      {
        id: 1,
        inspection_number: 'QC-2026-001',
        inspection_type: 'FINISHED_GOODS',
        material_batch_number: null,
        finished_batch_number: 'FG-B1',
        sample_size: '20',
        passed_quantity: '20',
        failed_quantity: '0',
        status: 'PENDING_INSPECTION',
      },
    ],
  }),
  postAction: vi.fn().mockResolvedValue({}),
}));

describe('QualityPage Integration', () => {
  it('renders pending inspection with Pass and Fail decision buttons', async () => {
    renderWithProviders(<QualityPage />);
    expect(await screen.findByText('QC-2026-001')).toBeInTheDocument();
    expect(screen.getByText('Pass')).toBeInTheDocument();
    expect(screen.getByText('Fail')).toBeInTheDocument();
  });
});
