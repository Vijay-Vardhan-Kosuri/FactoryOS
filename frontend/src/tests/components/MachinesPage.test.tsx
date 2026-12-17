import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { MachinesPage } from '@/pages/MachinesPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('MachinesPage', () => {
  it('renders machines management and register button', () => {
    renderWithProviders(<MachinesPage />);
    expect(screen.getByText('Machine & Equipment Management')).toBeInTheDocument();
    expect(screen.getByText('Register Machine')).toBeInTheDocument();
  });
});
