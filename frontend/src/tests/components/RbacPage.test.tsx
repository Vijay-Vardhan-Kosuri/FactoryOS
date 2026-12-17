import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { RbacPage } from '@/pages/RbacPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ count: 0, total_pages: 1, results: [] }),
  postAction: vi.fn(),
}));

describe('RbacPage', () => {
  it('renders RBAC management header and assign role button', () => {
    renderWithProviders(<RbacPage />);
    expect(screen.getByText('RBAC & Access Management')).toBeInTheDocument();
    expect(screen.getByText('Assign Role to User')).toBeInTheDocument();
  });
});
