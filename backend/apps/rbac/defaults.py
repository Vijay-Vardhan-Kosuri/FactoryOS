from .models import Permission, Role, RolePermission

MODULES = [
    "dashboard",
    "users",
    "departments",
    "rbac",
    "suppliers",
    "procurement",
    "materials",
    "inventory",
    "warehouse",
    "production",
    "work_orders",
    "machines",
    "maintenance",
    "quality",
    "finished_goods",
    "dispatch",
    "workforce",
    "costing",
    "reports",
    "notifications",
    "audit",
    "system",
]

MODULE_ACTIONS = {
    "dashboard": ["view"],
    "users": ["view", "create", "update", "delete", "manage"],
    "departments": ["view", "create", "update", "delete"],
    "rbac": ["view", "create", "update", "delete", "manage"],
    "suppliers": ["view", "create", "update", "delete", "approve"],
    "procurement": ["view", "create", "update", "delete", "approve"],
    "materials": ["view", "create", "update", "delete"],
    "inventory": ["view", "create", "update", "delete", "manage"],
    "warehouse": ["view", "create", "update", "delete", "manage"],
    "production": ["view", "create", "update", "delete", "approve"],
    "work_orders": ["view", "create", "update", "delete", "manage"],
    "machines": ["view", "create", "update", "delete"],
    "maintenance": ["view", "create", "update", "delete", "approve"],
    "quality": ["view", "create", "update", "delete", "approve"],
    "finished_goods": ["view", "create", "update", "delete"],
    "dispatch": ["view", "create", "update", "delete", "approve"],
    "workforce": ["view", "create", "update", "delete", "approve"],
    "costing": ["view", "create", "update", "delete", "approve"],
    "reports": ["view", "export"],
    "notifications": ["view", "manage"],
    "audit": ["view"],
    "system": ["view", "manage"],
}

INITIAL_ROLES = [
    ("super_admin", "Super Admin", 1, "Highest level of application authority with full access."),
    ("factory_admin", "Factory Administrator", 2, "Manages operational departments, factory settings, and users."),
    ("plant_manager", "Plant Manager", 3, "Oversees overall plant operations, production, and quality."),
    ("production_manager", "Production Manager", 3, "Manages production planning, BOMs, and production orders."),
    ("production_supervisor", "Production Supervisor", 4, "Assigns work orders and monitors shop-floor progress."),
    ("production_operator", "Production Operator", 5, "Executes assigned work orders and records production."),
    ("inventory_manager", "Inventory Manager", 3, "Manages stock levels, valuations, and inventory adjustments."),
    ("warehouse_manager", "Warehouse Manager", 3, "Manages warehouses, bins, racks, picking, and transfers."),
    ("procurement_manager", "Procurement Manager", 3, "Approves purchase orders and manages supplier contracts."),
    ("procurement_officer", "Procurement Officer", 5, "Handles requisitions, RFQs, and purchase order creation."),
    ("qa_manager", "Quality Assurance Manager", 3, "Manages quality plans, CAPA, and inspection approvals."),
    ("quality_inspector", "Quality Inspector", 5, "Performs incoming, in-process, and finished goods inspections."),
    ("maintenance_manager", "Maintenance Manager", 3, "Manages preventive/corrective maintenance and approvals."),
    ("maintenance_technician", "Maintenance Technician", 5, "Executes maintenance work orders and logs spare parts."),
    ("finance_manager", "Finance Manager", 3, "Oversees manufacturing costing, budgets, and supplier payments."),
    ("accountant", "Accountant", 5, "Tracks costing entries, invoices, and inventory valuation."),
    ("hr_manager", "HR Manager", 3, "Manages workforce, departments, shifts, and leave approvals."),
    ("hr_executive", "HR Executive", 5, "Maintains employee records, attendance, and shift schedules."),
    ("dispatch_manager", "Dispatch Manager", 3, "Approves finished goods dispatch and transporter logistics."),
    ("dispatch_executive", "Dispatch Executive", 5, "Prepares picking/packing lists and shipment records."),
    ("auditor", "Auditor", 6, "Read-only access to operational, financial, and audit records."),
    ("read_only_management", "Read-Only Management User", 6, "Executive read-only access to dashboards and reports."),
]


def _all_perms():
    return [f"{m}.{a}" for m, acts in MODULE_ACTIONS.items() for a in acts]


def _view_all_perms():
    return [f"{m}.view" for m in MODULE_ACTIONS if "view" in MODULE_ACTIONS[m]] + ["reports.export"]


ROLE_PERMISSION_PRESETS = {
    "super_admin": _all_perms(),
    "factory_admin": [p for p in _all_perms() if p not in ("rbac.delete",)],
    "plant_manager": _view_all_perms() + [
        "production.create", "production.update", "production.approve",
        "work_orders.create", "work_orders.update", "work_orders.manage",
        "quality.approve", "maintenance.approve", "dispatch.approve",
        "procurement.approve", "workforce.approve",
    ],
    "production_manager": [
        "dashboard.view", "production.view", "production.create", "production.update", "production.approve",
        "work_orders.view", "work_orders.create", "work_orders.update", "work_orders.manage",
        "materials.view", "inventory.view", "machines.view", "quality.view",
        "finished_goods.view", "workforce.view", "costing.view", "reports.view", "reports.export", "notifications.view",
    ],
    "production_supervisor": [
        "dashboard.view", "production.view", "production.update",
        "work_orders.view", "work_orders.create", "work_orders.update", "work_orders.manage",
        "materials.view", "inventory.view", "machines.view", "maintenance.view", "maintenance.create",
        "quality.view", "workforce.view", "workforce.update", "notifications.view",
    ],
    "production_operator": [
        "dashboard.view", "production.view", "work_orders.view", "work_orders.update",
        "materials.view", "machines.view", "maintenance.view", "maintenance.create",
        "quality.view", "notifications.view",
    ],
    "inventory_manager": [
        "dashboard.view", "materials.view", "materials.create", "materials.update",
        "inventory.view", "inventory.create", "inventory.update", "inventory.manage",
        "warehouse.view", "finished_goods.view", "procurement.view", "reports.view", "reports.export", "notifications.view",
    ],
    "warehouse_manager": [
        "dashboard.view", "warehouse.view", "warehouse.create", "warehouse.update", "warehouse.manage",
        "inventory.view", "inventory.create", "inventory.update",
        "materials.view", "finished_goods.view", "finished_goods.update", "dispatch.view", "notifications.view",
    ],
    "procurement_manager": [
        "dashboard.view", "suppliers.view", "suppliers.create", "suppliers.update", "suppliers.approve",
        "procurement.view", "procurement.create", "procurement.update", "procurement.approve",
        "materials.view", "inventory.view", "reports.view", "reports.export", "notifications.view",
    ],
    "procurement_officer": [
        "dashboard.view", "suppliers.view", "suppliers.create", "suppliers.update",
        "procurement.view", "procurement.create", "procurement.update",
        "materials.view", "inventory.view", "notifications.view",
    ],
    "qa_manager": [
        "dashboard.view", "quality.view", "quality.create", "quality.update", "quality.approve",
        "materials.view", "production.view", "finished_goods.view", "finished_goods.update",
        "reports.view", "reports.export", "notifications.view",
    ],
    "quality_inspector": [
        "dashboard.view", "quality.view", "quality.create", "quality.update",
        "materials.view", "production.view", "finished_goods.view", "notifications.view",
    ],
    "maintenance_manager": [
        "dashboard.view", "machines.view", "machines.create", "machines.update",
        "maintenance.view", "maintenance.create", "maintenance.update", "maintenance.approve",
        "inventory.view", "reports.view", "reports.export", "notifications.view",
    ],
    "maintenance_technician": [
        "dashboard.view", "machines.view", "machines.update",
        "maintenance.view", "maintenance.create", "maintenance.update",
        "inventory.view", "notifications.view",
    ],
    "finance_manager": [
        "dashboard.view", "costing.view", "costing.create", "costing.update", "costing.approve",
        "suppliers.view", "procurement.view", "inventory.view", "production.view",
        "reports.view", "reports.export", "audit.view", "notifications.view",
    ],
    "accountant": [
        "dashboard.view", "costing.view", "costing.create", "costing.update",
        "suppliers.view", "procurement.view", "inventory.view", "reports.view", "notifications.view",
    ],
    "hr_manager": [
        "dashboard.view", "users.view", "users.create", "users.update",
        "departments.view", "departments.create", "departments.update",
        "workforce.view", "workforce.create", "workforce.update", "workforce.approve",
        "reports.view", "reports.export", "notifications.view",
    ],
    "hr_executive": [
        "dashboard.view", "users.view", "departments.view",
        "workforce.view", "workforce.create", "workforce.update", "notifications.view",
    ],
    "dispatch_manager": [
        "dashboard.view", "dispatch.view", "dispatch.create", "dispatch.update", "dispatch.approve",
        "finished_goods.view", "warehouse.view", "quality.view", "reports.view", "reports.export", "notifications.view",
    ],
    "dispatch_executive": [
        "dashboard.view", "dispatch.view", "dispatch.create", "dispatch.update",
        "finished_goods.view", "warehouse.view", "notifications.view",
    ],
    "auditor": _view_all_perms(),
    "read_only_management": [p for p in _view_all_perms() if p not in ("audit.view", "system.view")],
}


def sync_default_rbac():
    perm_map = {}
    for module, actions in MODULE_ACTIONS.items():
        for action in actions:
            code = f"{module}.{action}"
            perm, _ = Permission.objects.get_or_create(
                code=code,
                defaults={
                    "name": f"{action.title()} {module.replace('_', ' ').title()}",
                    "module": module,
                    "action": action,
                    "description": f"Allows {action} operations on {module.replace('_', ' ')}",
                    "is_system": True,
                },
            )
            perm_map[code] = perm

    for code, name, level, desc in INITIAL_ROLES:
        role, _ = Role.objects.get_or_create(
            code=code,
            defaults={
                "name": name,
                "hierarchy_level": level,
                "description": desc,
                "is_system_role": True,
                "is_active": True,
            },
        )
        desired_codes = ROLE_PERMISSION_PRESETS.get(code, [])
        for pcode in desired_codes:
            if pcode in perm_map:
                RolePermission.objects.get_or_create(role=role, permission=perm_map[pcode])
