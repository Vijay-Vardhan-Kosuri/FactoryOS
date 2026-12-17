# FactoryOS API Reference

Base URL: `http://127.0.0.1:8120/api/v1`
Interactive Swagger Docs: `http://127.0.0.1:8120/api/docs/`
Health Check: `http://127.0.0.1:8120/api/health/`

## Endpoints by Module
- `/auth/login/`, `/auth/refresh/`, `/auth/logout/`, `/auth/profile/`, `/auth/users/`, `/auth/departments/`
- `/rbac/roles/`, `/rbac/permissions/`, `/rbac/user-roles/`, `/rbac/history/`
- `/audit/logs/`, `/audit/settings/`
- `/dashboard/executive/`
- `/suppliers/`, `/suppliers/categories/`, `/suppliers/catalog/`, `/suppliers/evaluations/`
- `/procurement/requisitions/`, `/procurement/quotations/`, `/procurement/purchase-orders/`, `/procurement/grns/`, `/procurement/returns/`
- `/materials/categories/`, `/materials/raw-materials/`, `/materials/batches/`, `/materials/wastage/`
- `/inventory/transactions/` (plus `/valuation/`, `/expiring-batches/`, `/low-stock-alerts/`, `/adjust/`)
- `/warehouse/warehouses/`, `/warehouse/zones/`, `/warehouse/racks/`, `/warehouse/bins/`, `/warehouse/transfers/`, `/warehouse/activity-logs/`
- `/production/lines/`, `/production/boms/`, `/production/plans/`, `/production/orders/`, `/production/records/`
- `/work-orders/`
- `/machines/`, `/machines/categories/`, `/machines/downtime-logs/`
- `/maintenance/schedules/`, `/maintenance/work-orders/`, `/maintenance/spare-parts/`
- `/quality/plans/`, `/quality/inspections/`, `/quality/defects/`, `/quality/ncrs/`
- `/finished-goods/products/`, `/finished-goods/batches/`
- `/dispatch/transporters/`, `/dispatch/orders/`
- `/workforce/shifts/`, `/workforce/assignments/`, `/workforce/attendance/`, `/workforce/leaves/`, `/workforce/handovers/`
- `/costing/cost-centers/`, `/costing/manufacturing-costs/`
- `/reports/catalog/`, `/reports/<report_type>/?export=csv|pdf`
- `/notifications/`
