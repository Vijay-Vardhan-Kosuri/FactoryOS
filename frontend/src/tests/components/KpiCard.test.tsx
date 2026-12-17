import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { KpiCard } from '@/components/ui/KpiCard';

describe('KpiCard', () => {
  it('renders label, value and subtext', () => {
    render(<KpiCard label="Machine Utilization" value="84.5%" subtext="22 active machines" accent="emerald" />);
    expect(screen.getByText('Machine Utilization')).toBeInTheDocument();
    expect(screen.getByText('84.5%')).toBeInTheDocument();
    expect(screen.getByText('22 active machines')).toBeInTheDocument();
  });
});
