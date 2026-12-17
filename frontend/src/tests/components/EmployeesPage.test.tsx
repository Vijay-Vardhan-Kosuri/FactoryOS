import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { EmployeesPage } from '@/pages/EmployeesPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 1, total_pages: 1, results: [] }),
  postAction: vi.fn(),
  patchAction: vi.fn(),
}));

describe('EmployeesPage', () => {
  it('renders employee directory and register button', () => {
    renderWithProviders(<EmployeesPage />);
    expect(screen.getByText('Users, Employees & Departments')).toBeInTheDocument();
    expect(screen.getByText('Register Employee')).toBeInTheDocument();
  });
});
