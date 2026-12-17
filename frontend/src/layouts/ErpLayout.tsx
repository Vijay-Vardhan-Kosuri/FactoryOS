import React, { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import {
  Activity,
  BarChart3,
  Bell,
  Boxes,
  Building2,
  ClipboardCheck,
  ClipboardList,
  Cog,
  DollarSign,
  Factory,
  FileSpreadsheet,
  LogOut,
  Menu,
  Package,
  ShieldCheck,
  ShoppingCart,
  Truck,
  Users,
  Warehouse,
  Wrench,
  Clock,
  ChevronDown,
} from 'lucide-react';
import { useAuth } from '@/contexts/AuthContext';
import { fetchList } from '@/services/api';

interface NavItem {
  label: string;
  to: string;
  icon: React.ReactNode;
  permission?: string;
}

interface NavGroup {
  title: string;
  items: NavItem[];
}

const NAV_GROUPS: NavGroup[] = [
  {
    title: 'Overview',
    items: [
      { label: 'Executive Dashboard', to: '/dashboard', icon: <BarChart3 className="h-4 w-4" />, permission: 'dashboard.view' },
      { label: 'Reports & Analytics', to: '/reports', icon: <FileSpreadsheet className="h-4 w-4" />, permission: 'reports.view' },
      { label: 'Notifications', to: '/notifications', icon: <Bell className="h-4 w-4" /> },
    ],
  },
  {
    title: 'Supply Chain',
    items: [
      { label: 'Suppliers', to: '/suppliers', icon: <Building2 className="h-4 w-4" />, permission: 'suppliers.view' },
      { label: 'Procurement', to: '/procurement', icon: <ShoppingCart className="h-4 w-4" />, permission: 'procurement.view' },
      { label: 'Raw Materials', to: '/materials', icon: <Boxes className="h-4 w-4" />, permission: 'materials.view' },
      { label: 'Inventory Ledger', to: '/inventory', icon: <ClipboardList className="h-4 w-4" />, permission: 'inventory.view' },
      { label: 'Warehouses', to: '/warehouse', icon: <Warehouse className="h-4 w-4" />, permission: 'warehouse.view' },
    ],
  },
  {
    title: 'Manufacturing',
    items: [
      { label: 'Production & BOM', to: '/production', icon: <Factory className="h-4 w-4" />, permission: 'production.view' },
      { label: 'Shop-Floor Work Orders', to: '/work-orders', icon: <Activity className="h-4 w-4" />, permission: 'work_orders.view' },
      { label: 'Machines & Equipment', to: '/machines', icon: <Cog className="h-4 w-4" />, permission: 'machines.view' },
      { label: 'Maintenance', to: '/maintenance', icon: <Wrench className="h-4 w-4" />, permission: 'maintenance.view' },
      { label: 'Quality & CAPA', to: '/quality', icon: <ClipboardCheck className="h-4 w-4" />, permission: 'quality.view' },
    ],
  },
  {
    title: 'Fulfillment & Finance',
    items: [
      { label: 'Finished Goods', to: '/finished-goods', icon: <Package className="h-4 w-4" />, permission: 'finished_goods.view' },
      { label: 'Dispatch & Logistics', to: '/dispatch', icon: <Truck className="h-4 w-4" />, permission: 'dispatch.view' },
      { label: 'Manufacturing Costing', to: '/costing', icon: <DollarSign className="h-4 w-4" />, permission: 'costing.view' },
    ],
  },
  {
    title: 'Workforce & Admin',
    items: [
      { label: 'Workforce & Shifts', to: '/workforce', icon: <Clock className="h-4 w-4" />, permission: 'workforce.view' },
      { label: 'Users & Employees', to: '/employees', icon: <Users className="h-4 w-4" />, permission: 'users.view' },
      { label: 'RBAC & Permissions', to: '/rbac', icon: <ShieldCheck className="h-4 w-4" />, permission: 'rbac.view' },
      { label: 'Audit Logs & System', to: '/audit', icon: <ShieldCheck className="h-4 w-4" />, permission: 'audit.view' },
    ],
  },
];

export const ErpLayout: React.FC = () => {
  const { user, logout, hasPermission } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const { data: unreadData } = useQuery({
    queryKey: ['unread-notifications-count'],
    queryFn: () => fetchList<{ unread_count: number }>('/notifications/unread-count/'),
    refetchInterval: 30000,
    enabled: !!user,
  });

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      {/* Fixed Enterprise Sidebar */}
      <aside
        className={`${
          sidebarOpen ? 'w-64' : 'w-0 md:w-16'
        } flex flex-col bg-slate-900 text-slate-300 transition-all duration-200 shrink-0 overflow-hidden border-r border-slate-800`}
      >
        <div className="flex h-14 items-center gap-2.5 border-b border-slate-800 px-4 shrink-0">
          <div className="flex h-8 w-8 items-center justify-center rounded bg-blue-600 text-white font-bold text-sm shrink-0">
            FO
          </div>
          {sidebarOpen && (
            <div className="min-w-0">
              <div className="text-sm font-semibold text-white tracking-tight truncate">FactoryOS</div>
              <div className="text-[10px] uppercase tracking-wider text-slate-400">Manufacturing ERP</div>
            </div>
          )}
        </div>

        <nav className="flex-1 overflow-y-auto px-2.5 py-3 space-y-5">
          {NAV_GROUPS.map((group) => {
            const visibleItems = group.items.filter((it) => !it.permission || hasPermission(it.permission));
            if (visibleItems.length === 0) return null;
            return (
              <div key={group.title}>
                {sidebarOpen && (
                  <div className="px-2.5 mb-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                    {group.title}
                  </div>
                )}
                <div className="space-y-0.5">
                  {visibleItems.map((item) => (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      className={({ isActive }) =>
                        `flex items-center gap-2.5 rounded px-2.5 py-1.5 text-xs font-medium transition-colors ${
                          isActive
                            ? 'bg-blue-700 text-white'
                            : 'text-slate-300 hover:bg-slate-800 hover:text-white'
                        }`
                      }
                      title={item.label}
                    >
                      <span className="shrink-0">{item.icon}</span>
                      {sidebarOpen && <span className="truncate">{item.label}</span>}
                    </NavLink>
                  ))}
                </div>
              </div>
            );
          })}
        </nav>

        {sidebarOpen && user && (
          <div className="border-t border-slate-800 p-3 text-xs">
            <div className="font-medium text-white truncate">{user.full_name}</div>
            <div className="text-slate-400 truncate">{user.designation || user.roles[0]?.name}</div>
          </div>
        )}
      </aside>

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col min-w-0 overflow-hidden">
        <header className="flex h-14 items-center justify-between border-b border-slate-200 bg-white px-4 shrink-0">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen((v) => !v)}
              className="rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-800"
              aria-label="Toggle sidebar"
            >
              <Menu className="h-5 w-5" />
            </button>
            <span className="hidden sm:inline-block text-xs font-medium text-slate-500">
              Plant Operations Portal — {user?.department_name || 'Enterprise HQ'}
            </span>
          </div>

          <div className="flex items-center gap-3">
            <NavLink
              to="/notifications"
              className="relative rounded p-1.5 text-slate-500 hover:bg-slate-100 hover:text-slate-800"
              aria-label="Notifications"
            >
              <Bell className="h-5 w-5" />
              {(unreadData?.unread_count ?? 0) > 0 && (
                <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-bold text-white">
                  {unreadData?.unread_count}
                </span>
              )}
            </NavLink>

            <div className="h-5 w-px bg-slate-200" />

            <div className="flex items-center gap-2 text-xs">
              <div className="text-right hidden sm:block">
                <div className="font-medium text-slate-800">{user?.full_name}</div>
                <div className="text-[11px] text-slate-500">{user?.employee_id}</div>
              </div>
              <button
                onClick={handleLogout}
                className="inline-flex items-center gap-1 rounded border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
                title="Sign out"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">Sign Out</span>
              </button>
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-5">
          <Outlet />
        </main>
      </div>
    </div>
  );
};
