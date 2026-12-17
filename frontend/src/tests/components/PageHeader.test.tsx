import { screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { PageHeader } from '@/components/ui/PageHeader';
import { renderWithProviders } from '../testUtils';

describe('PageHeader', () => {
  it('renders title, subtitle and breadcrumbs', () => {
    renderWithProviders(
      <PageHeader
        title="Suppliers"
        subtitle="Manage vendors"
        breadcrumbs={[{ label: 'Supply Chain', to: '/suppliers' }, { label: 'Suppliers' }]}
      />
    );
    expect(screen.getByRole('heading', { name: 'Suppliers' })).toBeInTheDocument();
    expect(screen.getByText('Manage vendors')).toBeInTheDocument();
    expect(screen.getByText('Supply Chain')).toBeInTheDocument();
  });
});
