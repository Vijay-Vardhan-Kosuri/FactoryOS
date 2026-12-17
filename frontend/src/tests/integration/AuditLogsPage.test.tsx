import { screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { AuditLogsPage } from '@/pages/AuditLogsPage';
import { renderWithProviders } from '../testUtils';

vi.mock('@/services/api', () => ({
  fetchList: vi.fn().mockResolvedValue({
    count: 1,
    total_pages: 1,
    results: [
      {
        id: 1,
        actor_email: 'admin@factoryos.local',
        action: 'APPROVAL',
        module: 'procurement',
        entity_type: 'PurchaseOrder',
        entity_repr: 'PO-001',
        severity: 'INFO',
        integrity_valid: true,
        ip_address: '127.0.0.1',
        created_at: new Date().toISOString(),
      },
    ],
  }),
}));

describe('AuditLogsPage Integration', () => {
  it('renders audit log entry with Verified checksum badge', async () => {
    renderWithProviders(<AuditLogsPage />);
    expect(await screen.findByText('admin@factoryos.local')).toBeInTheDocument();
    expect(screen.getByText('Verified')).toBeInTheDocument();
  });
});
