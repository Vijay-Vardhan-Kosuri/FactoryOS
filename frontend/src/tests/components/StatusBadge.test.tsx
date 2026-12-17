import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { StatusBadge } from '@/components/ui/StatusBadge';

describe('StatusBadge', () => {
  it('renders formatted status label', () => {
    render(<StatusBadge status="MATERIALS_RESERVED" />);
    expect(screen.getByText('MATERIALS RESERVED')).toBeInTheDocument();
  });
});
