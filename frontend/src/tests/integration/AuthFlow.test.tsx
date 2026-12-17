import { screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { LoginPage } from '@/pages/LoginPage';
import { renderWithProviders } from '../testUtils';

describe('AuthFlow Integration', () => {
  it('fills demo credentials when Super Admin quick-fill is clicked', () => {
    renderWithProviders(<LoginPage />);
    fireEvent.click(screen.getByText('Super Admin'));
    const emailInput = screen.getByPlaceholderText('admin@factoryos.local') as HTMLInputElement;
    expect(emailInput.value).toBe('admin@factoryos.local');
  });
});
