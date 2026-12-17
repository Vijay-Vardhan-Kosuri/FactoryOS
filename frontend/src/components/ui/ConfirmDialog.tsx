import React from 'react';
import { Modal } from './Modal';

export const ConfirmDialog: React.FC<{
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  title: string;
  message: string;
  confirmLabel?: string;
  variant?: 'danger' | 'primary';
  isLoading?: boolean;
}> = ({ isOpen, onClose, onConfirm, title, message, confirmLabel = 'Confirm', variant = 'primary', isLoading = false }) => (
  <Modal isOpen={isOpen} onClose={onClose} title={title} maxWidth="max-w-md">
    <p className="text-sm text-slate-600">{message}</p>
    <div className="mt-5 flex justify-end gap-2">
      <button type="button" onClick={onClose} className="erp-btn-secondary">
        Cancel
      </button>
      <button
        type="button"
        onClick={onConfirm}
        disabled={isLoading}
        className={variant === 'danger' ? 'erp-btn-danger' : 'erp-btn-primary'}
      >
        {isLoading ? 'Processing...' : confirmLabel}
      </button>
    </div>
  </Modal>
);
