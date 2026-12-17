import '@testing-library/jest-dom';
import React from 'react';
import { vi } from 'vitest';

class ResizeObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}
window.ResizeObserver = ResizeObserverMock;

Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation((query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
});

vi.mock('@/contexts/AuthContext', () => ({
  useAuth: () => ({
    user: {
      id: 1,
      email: 'admin@factoryos.local',
      employee_id: 'EMP-00001',
      first_name: 'Arjun',
      last_name: 'Mehta',
      full_name: 'Arjun Mehta',
      department_name: 'Admin',
      designation: 'Super Admin',
      is_active: true,
      is_super_admin: true,
      roles: [{ id: 1, code: 'super_admin', name: 'Super Admin', hierarchy_level: 1 }],
      permissions: [
        'dashboard.view', 'users.view', 'users.create', 'users.update', 'departments.create',
        'rbac.view', 'rbac.update', 'rbac.manage', 'suppliers.view', 'suppliers.create',
        'suppliers.update', 'suppliers.approve', 'procurement.view', 'procurement.create',
        'procurement.approve', 'materials.view', 'materials.create', 'inventory.view',
        'inventory.manage', 'warehouse.view', 'warehouse.create', 'warehouse.manage',
        'production.view', 'production.create', 'production.approve', 'work_orders.view',
        'machines.view', 'machines.create', 'maintenance.view', 'maintenance.approve',
        'quality.view', 'quality.approve', 'finished_goods.view', 'dispatch.view',
        'dispatch.create', 'dispatch.approve', 'workforce.view', 'workforce.approve',
        'costing.view', 'reports.view', 'reports.export', 'audit.view',
      ],
    },
    isLoading: false,
    isAuthenticated: true,
    login: vi.fn(),
    logout: vi.fn(),
    refreshProfile: vi.fn(),
    hasPermission: () => true,
    hasAnyPermission: () => true,
  }),
  AuthProvider: ({ children }: { children: React.ReactNode }) =>
    React.createElement(React.Fragment, null, children),
}));
