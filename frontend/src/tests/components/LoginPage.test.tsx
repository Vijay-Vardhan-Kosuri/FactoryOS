import { screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { LoginPage } from '@/pages/LoginPage';
import { renderWithProviders } from '../testUtils';

describe('LoginPage', () => {
  it('renders login form and demo account shortcuts', () => {
    renderWithProviders(<LoginPage />);
    expect(screen.getByText('FactoryOS')).toBeInTheDocument();
    expect(screen.getByText('Sign In to FactoryOS')).toBeInTheDocument();
    expect(screen.getByText('Super Admin')).toBeInTheDocument();
  });
});
