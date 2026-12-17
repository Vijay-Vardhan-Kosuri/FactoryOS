import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { ConfirmDialog } from '@/components/ui/ConfirmDialog';

describe('ConfirmDialog', () => {
  it('triggers onConfirm when confirmed', () => {
    const onConfirm = vi.fn();
    render(
      <ConfirmDialog
        isOpen={true}
        onClose={vi.fn()}
        onConfirm={onConfirm}
        title="Deactivate User"
        message="Are you sure?"
        confirmLabel="Deactivate"
        variant="danger"
      />
    );
    fireEvent.click(screen.getByText('Deactivate'));
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });
});
