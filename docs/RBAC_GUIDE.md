# FactoryOS RBAC & Permissions Guide

## 22 Initial Roles (Hierarchy Levels L1–L6)
1. **L1**: Super Admin (`super_admin`)
2. **L2**: Factory Administrator (`factory_admin`)
3. **L3**: Plant Manager, Production Manager, Inventory Manager, Warehouse Manager, Procurement Manager, Quality Assurance Manager, Maintenance Manager, Finance Manager, HR Manager, Dispatch Manager
4. **L4**: Production Supervisor
5. **L5**: Production Operator, Procurement Officer, Quality Inspector, Maintenance Technician, Accountant, HR Executive, Dispatch Executive
6. **L6**: Auditor, Read-Only Management User

## Centralized Permission Engine (`apps/rbac/engine.py` & `apps/rbac/permissions.py`)
- Every API ViewSet enforces `HasModulePermission` using `permission_required` or `permission_map` (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`).
- Sensitive actions (`approve`, `verify`, `decide`, `adjust`, `reports.export`) enforce dedicated action permissions on the backend.
- The frontend mirrors permissions via `useAuth().hasPermission(code)`, `ProtectedRoute`, and `RequirePermission`, while never relying solely on frontend checks.
