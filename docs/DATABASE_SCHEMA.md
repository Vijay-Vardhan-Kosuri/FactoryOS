# FactoryOS Database Schema

FactoryOS uses normalized relational models across 20 Django apps, supporting **MySQL 8+** in production/Docker and **SQLite** for zero-dependency local development and CI unit/API testing.

## Key Entities & Integrity Controls
- **Users, Departments, Roles, Permissions, UserRoles, RolePermissions, RoleAssignmentHistory**
- **Suppliers, SupplierCategories, SupplierMaterialCatalog, SupplierEvaluation**
- **PurchaseRequisitions, PurchaseOrders, GoodsReceiptNotes, PurchaseReturns**
- **RawMaterials, MaterialBatches, InventoryTransactions, Warehouses, StorageZones/Racks/Bins, WarehouseTransfers**
- **ProductionLines, BillsOfMaterials, BOMItems, ProductionPlans, ProductionOrders, ProductionMaterialReservations, WorkOrders**
- **Machines, MachineDowntimeLogs, MaintenanceSchedules, MaintenanceWorkOrders, MaintenanceSparePartUsage**
- **QualityInspectionPlans, QualityInspections, QualityDefects, NonConformanceReports**
- **FinishedProducts, FinishedGoodsBatches, Transporters, DispatchOrders, DispatchItems**
- **Shifts, ShiftAssignments, AttendanceRecords, LeaveRequests, ShiftHandoverReports**
- **CostCenters, ManufacturingCosts, Notifications, AuditLogs**

Critical stock mutations (`reserve_material_quantity`, `adjust_batch_stock`, `receive_goods`, `complete_dispatch`, `complete` transfer) execute inside `@transaction.atomic` blocks with `select_for_update()` row locks to prevent negative inventory or overselling.
