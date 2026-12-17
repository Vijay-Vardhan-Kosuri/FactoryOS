import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ErpLayout } from '@/layouts/ErpLayout';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({ unread_count: 3 }),
}));

describe('RbacSidebar Integration', () => {
  it('renders authorized sidebar modules and unread badge', async () => {
    renderWithProviders(<ErpLayout />);
    expect(screen.getByText('Executive Dashboard')).toBeInTheDocument();
    expect(screen.getByText('Production & BOM')).toBeInTheDocument();
    expect(screen.getByText('RBAC & Permissions')).toBeInTheDocument();
    expect(await screen.findByText('3')).toBeInTheDocument();
  });
});
