import { screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { RequirePermission } from '@/permissions/PermissionGuard';
import { renderWithProviders } from '../testUtils';

describe('RequirePermission', () => {
  it('renders children when permission is granted', () => {
    renderWithProviders(
      <RequirePermission code="suppliers.create">
        <button>Add Supplier</button>
      </RequirePermission>
    );
    expect(screen.getByText('Add Supplier')).toBeInTheDocument();
  });
});
