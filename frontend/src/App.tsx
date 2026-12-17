import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from '@/contexts/AuthContext';
import { ToastProvider } from '@/contexts/ToastContext';
import { ProtectedRoute } from '@/permissions/PermissionGuard';
import { ErpLayout } from '@/layouts/ErpLayout';
import { LoginPage } from '@/pages/LoginPage';
import { DashboardPage } from '@/pages/DashboardPage';
import { EmployeesPage } from '@/pages/EmployeesPage';
import { RbacPage } from '@/pages/RbacPage';
import { SuppliersPage } from '@/pages/SuppliersPage';
import { ProcurementPage } from '@/pages/ProcurementPage';
import { MaterialsPage } from '@/pages/MaterialsPage';
import { InventoryPage } from '@/pages/InventoryPage';
import { WarehousePage } from '@/pages/WarehousePage';
import { ProductionPage } from '@/pages/ProductionPage';
import { WorkOrdersPage } from '@/pages/WorkOrdersPage';
import { MachinesPage } from '@/pages/MachinesPage';
import { MaintenancePage } from '@/pages/MaintenancePage';
import { QualityPage } from '@/pages/QualityPage';
import { FinishedGoodsPage } from '@/pages/FinishedGoodsPage';
import { DispatchPage } from '@/pages/DispatchPage';
import { WorkforcePage } from '@/pages/WorkforcePage';
import { CostingPage } from '@/pages/CostingPage';
import { ReportsPage } from '@/pages/ReportsPage';
import { NotificationsPage } from '@/pages/NotificationsPage';
import { AuditLogsPage } from '@/pages/AuditLogsPage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 15000,
      retry: 1,
    },
  },
});

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route
                path="/"
                element={
                  <ProtectedRoute>
                    <ErpLayout />
                  </ProtectedRoute>
                }
              >
                <Route index element={<Navigate to="/dashboard" replace />} />
                <Route path="dashboard" element={<ProtectedRoute permission="dashboard.view"><DashboardPage /></ProtectedRoute>} />
                <Route path="employees" element={<ProtectedRoute permission="users.view"><EmployeesPage /></ProtectedRoute>} />
                <Route path="rbac" element={<ProtectedRoute permission="rbac.view"><RbacPage /></ProtectedRoute>} />
                <Route path="suppliers" element={<ProtectedRoute permission="suppliers.view"><SuppliersPage /></ProtectedRoute>} />
                <Route path="procurement" element={<ProtectedRoute permission="procurement.view"><ProcurementPage /></ProtectedRoute>} />
                <Route path="materials" element={<ProtectedRoute permission="materials.view"><MaterialsPage /></ProtectedRoute>} />
                <Route path="inventory" element={<ProtectedRoute permission="inventory.view"><InventoryPage /></ProtectedRoute>} />
                <Route path="warehouse" element={<ProtectedRoute permission="warehouse.view"><WarehousePage /></ProtectedRoute>} />
                <Route path="production" element={<ProtectedRoute permission="production.view"><ProductionPage /></ProtectedRoute>} />
                <Route path="work-orders" element={<ProtectedRoute permission="work_orders.view"><WorkOrdersPage /></ProtectedRoute>} />
                <Route path="machines" element={<ProtectedRoute permission="machines.view"><MachinesPage /></ProtectedRoute>} />
                <Route path="maintenance" element={<ProtectedRoute permission="maintenance.view"><MaintenancePage /></ProtectedRoute>} />
                <Route path="quality" element={<ProtectedRoute permission="quality.view"><QualityPage /></ProtectedRoute>} />
                <Route path="finished-goods" element={<ProtectedRoute permission="finished_goods.view"><FinishedGoodsPage /></ProtectedRoute>} />
                <Route path="dispatch" element={<ProtectedRoute permission="dispatch.view"><DispatchPage /></ProtectedRoute>} />
                <Route path="workforce" element={<ProtectedRoute permission="workforce.view"><WorkforcePage /></ProtectedRoute>} />
                <Route path="costing" element={<ProtectedRoute permission="costing.view"><CostingPage /></ProtectedRoute>} />
                <Route path="reports" element={<ProtectedRoute permission="reports.view"><ReportsPage /></ProtectedRoute>} />
                <Route path="notifications" element={<NotificationsPage />} />
                <Route path="audit" element={<ProtectedRoute permission="audit.view"><AuditLogsPage /></ProtectedRoute>} />
              </Route>
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </QueryClientProvider>
  );
}

export default App;
