import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { WorkforcePage } from '@/pages/WorkforcePage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('WorkforcePage Integration', () => {
  it('renders workforce tabs', () => {
    renderWithProviders(<WorkforcePage />);
    expect(screen.getByText('Workforce & Shift Management')).toBeInTheDocument();
    expect(screen.getByText('Shift Assignments')).toBeInTheDocument();
    expect(screen.getByText('Attendance Records')).toBeInTheDocument();
    expect(screen.getByText('Leave Requests')).toBeInTheDocument();
  });
});
