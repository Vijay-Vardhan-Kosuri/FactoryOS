# FactoryOS Architecture

FactoryOS follows a **Modular Monolithic Architecture** with strict separation between the React TypeScript SPA frontend and the Django REST Framework backend.

## Backend (`backend/`)
- `config/`: Settings (`base.py`, `development.py`, `testing.py`, `production.py`), URL routing, ASGI/Channels, Celery, pagination, and centralized exception handling.
- `apps/`: 20 domain-driven Django applications (`accounts`, `rbac`, `audit`, `dashboard`, `suppliers`, `procurement`, `materials`, `inventory`, `warehouse`, `production`, `work_orders`, `machines`, `maintenance`, `quality`, `finished_goods`, `dispatch`, `workforce`, `costing`, `reports`, `notifications`).

## Frontend (`frontend/src/`)
- `contexts/`: `AuthContext` (JWT + refresh rotation + permission helpers) and `ToastContext`.
- `permissions/`: `ProtectedRoute` and `RequirePermission` UI guards.
- `components/ui/`: Reusable enterprise design system (`DataTable`, `Modal`, `ConfirmDialog`, `StatusBadge`, `PageHeader`, `KpiCard`).
- `layouts/`: `ErpLayout` with fixed permission-filtered sidebar and live unread notification badge.
- `pages/`: Full-featured operational pages for all 20 modules.
