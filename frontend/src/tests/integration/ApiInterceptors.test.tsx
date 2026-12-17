import { describe, it, expect } from 'vitest';
import { apiClient } from '@/services/api';

describe('ApiInterceptors Integration', () => {
  it('attaches Authorization Bearer header when token exists in localStorage', async () => {
    localStorage.setItem('factoryos_access_token', 'test-jwt-token');
    const handlers = (apiClient.interceptors.request as unknown as { handlers: Array<{ fulfilled: (c: unknown) => { headers: Record<string, string> } }> }).handlers;
    const config = handlers[0].fulfilled({ headers: {} });
    expect(config.headers.Authorization).toBe('Bearer test-jwt-token');
    localStorage.removeItem('factoryos_access_token');
  });
});
