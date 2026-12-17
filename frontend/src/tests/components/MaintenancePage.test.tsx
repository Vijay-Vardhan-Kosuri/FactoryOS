import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MaintenancePage } from '@/pages/MaintenancePage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('MaintenancePage', () => {
  it('renders maintenance management and tabs', () => {
    renderWithProviders(<MaintenancePage />);
    expect(screen.getByText('Maintenance Management')).toBeInTheDocument();
    expect(screen.getByText('Preventive Schedules')).toBeInTheDocument();
  });
});
