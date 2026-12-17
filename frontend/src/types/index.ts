export interface RoleSummary {
  id: number;
  code: string;
  name: string;
  hierarchy_level: number;
}

export interface User {
  id: number;
  email: string;
  employee_id: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone: string;
  department: number | null;
  department_name: string | null;
  designation: string;
  employment_status: 'ACTIVE' | 'ON_LEAVE' | 'SUSPENDED' | 'TERMINATED';
  shift_preference: string;
  is_active: boolean;
  is_super_admin: boolean;
  roles: RoleSummary[];
  permissions: string[];
  last_login: string | null;
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  page_size: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface Department {
  id: number;
  code: string;
  name: string;
  description: string;
  cost_center_code: string;
  manager: number | null;
  manager_name: string | null;
  employee_count: number;
  is_active: boolean;
}

export interface Role {
  id: number;
  name: string;
  code: string;
  description: string;
  hierarchy_level: number;
  is_system_role: boolean;
  is_active: boolean;
  permission_codes: string[];
  user_count: number;
}

export interface Permission {
  id: number;
  code: string;
  name: string;
  module: string;
  action: string;
  description: string;
}

export interface DashboardData {
  kpis: {
    total_production_output: number;
    daily_production: number;
    weekly_production: number;
    monthly_production: number;
    active_production_orders: number;
    pending_production_orders: number;
    delayed_production_orders: number;
    total_raw_material_units: number;
    low_stock_alerts_count: number;
    finished_goods_available: number;
    machine_utilization_pct: number;
    machine_downtime_minutes: number;
    quality_rejection_rate_pct: number;
    production_efficiency_pct: number;
    avg_supplier_rating: number;
    inventory_valuation: number;
    pending_procurement_requests: number;
  };
  machines_by_status: Record<string, number>;
  low_stock_alerts: Array<{
    id: number;
    sku: string;
    name: string;
    available: number;
    reorder_level: number;
    uom: string;
  }>;
  production_trend: Array<{ date: string; output: number; wastage: number }>;
  cost_breakdown: Array<{ name: string; value: number }>;
  inventory_by_warehouse: Array<{ warehouse: string; value: number }>;
  recent_activities: Array<{
    id: number;
    actor_email: string;
    action: string;
    module: string;
    entity_repr: string;
    severity: string;
    created_at: string;
  }>;
}
