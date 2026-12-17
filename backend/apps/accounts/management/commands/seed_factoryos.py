from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Department, User
from apps.audit.services import log_audit_event
from apps.costing.models import CostCenter
from apps.costing.services import calculate_production_order_cost
from apps.dispatch.models import DispatchItem, DispatchOrder, Transporter
from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.inventory.services import record_inventory_transaction
from apps.machines.models import Machine, MachineCategory, MachineDowntimeLog
from apps.maintenance.models import MaintenanceSchedule, MaintenanceWorkOrder
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.notifications.models import Notification
from apps.procurement.models import (
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseRequisition,
    PurchaseRequisitionItem,
)
from apps.production.models import (
    BillOfMaterials,
    BOMItem,
    ProductionLine,
    ProductionOrder,
    ProductionPlan,
    ProductionRecord,
)
from apps.quality.models import NonConformanceReport, QualityInspection, QualityInspectionPlan
from apps.rbac.defaults import INITIAL_ROLES, sync_default_rbac
from apps.rbac.models import Role, UserRole
from apps.suppliers.models import Supplier, SupplierCategory, SupplierEvaluation, SupplierMaterialCatalog
from apps.warehouse.models import StorageBin, StorageRack, StorageZone, Warehouse
from apps.work_orders.models import WorkOrder
from apps.workforce.models import AttendanceRecord, Shift, ShiftAssignment


class Command(BaseCommand):
    help = "Seed FactoryOS with realistic enterprise manufacturing ERP demonstration data."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Syncing RBAC roles and permissions...")
        sync_default_rbac()

        # 1. Departments
        dept_defs = [
            ("PROD", "Production Operations", "CC-100"),
            ("PROC", "Procurement & Sourcing", "CC-200"),
            ("WHSE", "Warehouse & Logistics", "CC-300"),
            ("QUAL", "Quality Assurance", "CC-400"),
            ("MAINT", "Plant Maintenance", "CC-500"),
            ("FIN", "Finance & Costing", "CC-600"),
            ("HR", "Human Resources", "CC-700"),
            ("ADMIN", "Plant Administration", "CC-800"),
        ]
        departments = {}
        for code, name, cc in dept_defs:
            dept, _ = Department.objects.get_or_create(
                code=code, defaults={"name": name, "cost_center_code": cc}
            )
            departments[code] = dept
            CostCenter.objects.get_or_create(code=cc, defaults={"name": f"{name} Cost Center", "department": dept})

        # 2. Users (22+ users across all roles)
        super_admin, created = User.objects.get_or_create(
            email="admin@factoryos.local",
            defaults={
                "employee_id": "EMP-00001",
                "first_name": "Arjun",
                "last_name": "Mehta",
                "designation": "Super Administrator",
                "department": departments["ADMIN"],
                "is_staff": True,
                "is_superuser": True,
                "is_super_admin": True,
            },
        )
        if created:
            super_admin.set_password("FactoryOS@Admin2026!")
            super_admin.save()
        sa_role = Role.objects.get(code="super_admin")
        UserRole.objects.get_or_create(user=super_admin, role=sa_role)

        role_dept_map = {
            "factory_admin": ("ADMIN", "Vikram", "Rao"),
            "plant_manager": ("PROD", "Suresh", "Nair"),
            "production_manager": ("PROD", "Priya", "Sharma"),
            "production_supervisor": ("PROD", "Rakesh", "Verma"),
            "production_operator": ("PROD", "Manoj", "Kumar"),
            "inventory_manager": ("WHSE", "Deepak", "Joshi"),
            "warehouse_manager": ("WHSE", "Anand", "Patel"),
            "procurement_manager": ("PROC", "Kavita", "Iyer"),
            "procurement_officer": ("PROC", "Neha", "Gupta"),
            "qa_manager": ("QUAL", "Dr. Sanjay", "Kulkarni"),
            "quality_inspector": ("QUAL", "Pooja", "Desai"),
            "maintenance_manager": ("MAINT", "Rajesh", "Pillai"),
            "maintenance_technician": ("MAINT", "Sunil", "Yadav"),
            "finance_manager": ("FIN", "Meera", "Krishnan"),
            "accountant": ("FIN", "Rohit", "Bansal"),
            "hr_manager": ("HR", "Anjali", "Menon"),
            "hr_executive": ("HR", "Sneha", "Kapoor"),
            "dispatch_manager": ("WHSE", "Karan", "Malhotra"),
            "dispatch_executive": ("WHSE", "Amit", "Tiwari"),
            "auditor": ("FIN", "Nitin", "Choudhary"),
            "read_only_management": ("ADMIN", "Ritu", "Sen"),
        }
        users_by_role = {"super_admin": super_admin}
        idx = 2
        for role_code, role_name, _, _ in INITIAL_ROLES:
            if role_code == "super_admin":
                continue
            dcode, fname, lname = role_dept_map.get(role_code, ("PROD", "Demo", role_code.title()))
            email = f"{role_code}@factoryos.local"
            u, u_created = User.objects.get_or_create(
                email=email,
                defaults={
                    "employee_id": f"EMP-{idx:05d}",
                    "first_name": fname,
                    "last_name": lname,
                    "designation": role_name,
                    "department": departments[dcode],
                    "shift_preference": "DAY" if "operator" in role_code or "supervisor" in role_code else "GENERAL",
                },
            )
            if u_created:
                u.set_password("FactoryOS@Demo2026!")
                u.save()
            r = Role.objects.get(code=role_code)
            UserRole.objects.get_or_create(user=u, role=r)
            users_by_role[role_code] = u
            idx += 1

        # 3. Warehouses, Zones, Racks, Bins
        wh_defs = [
            ("WH-RM-01", "Central Raw Material Warehouse", "RAW_MATERIAL"),
            ("WH-FG-01", "Finished Goods Distribution Center", "FINISHED_GOODS"),
            ("WH-QT-01", "Quality Quarantine Store", "QUARANTINE"),
            ("WH-GN-01", "MRO & Spare Parts Store", "GENERAL"),
        ]
        warehouses = {}
        bins = []
        for code, name, wtype in wh_defs:
            wh, _ = Warehouse.objects.get_or_create(
                code=code,
                defaults={"name": name, "warehouse_type": wtype, "manager": users_by_role["warehouse_manager"]},
            )
            warehouses[code] = wh
            zone, _ = StorageZone.objects.get_or_create(warehouse=wh, code="Z-A", defaults={"name": "Zone A"})
            rack, _ = StorageRack.objects.get_or_create(zone=zone, code="R-01", defaults={"aisle": "A1"})
            b, _ = StorageBin.objects.get_or_create(rack=rack, code="B-01")
            bins.append(b)

        # 4. Suppliers (10 suppliers)
        sup_cats = {}
        for ccode, cname in [("MET", "Metals & Alloys"), ("POLY", "Polymers & Resins"), ("ELEC", "Electronics & Sensors"), ("CHEM", "Industrial Chemicals"), ("PKG", "Packaging Materials")]:
            sc, _ = SupplierCategory.objects.get_or_create(code=ccode, defaults={"name": cname})
            sup_cats[ccode] = sc

        suppliers = []
        sup_names = [
            ("SUP-001", "Bharat Precision Steels Ltd", "MET", "Mumbai"),
            ("SUP-002", "Apex Polymer Industries", "POLY", "Pune"),
            ("SUP-003", "VoltEdge Microelectronics", "ELEC", "Bengaluru"),
            ("SUP-004", "ChemCore Industrial Solutions", "CHEM", "Vadodara"),
            ("SUP-005", "PackRight Corrugated Co", "PKG", "Chennai"),
            ("SUP-006", "Hindalco Alloy Extrusions", "MET", "Nagpur"),
            ("SUP-007", "TechnoFasteners Pvt Ltd", "MET", "Ludhiana"),
            ("SUP-008", "SinoTech PCB Assemblies", "ELEC", "Hyderabad"),
            ("SUP-009", "GreenCoat Industrial Paints", "CHEM", "Ahmedabad"),
            ("SUP-010", "OmniSeal Elastomers", "POLY", "Coimbatore"),
        ]
        for code, name, cat_code, city in sup_names:
            sup, _ = Supplier.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "category": sup_cats[cat_code],
                    "contact_person": f"{name.split()[0]} Sales Desk",
                    "email": f"orders@{code.lower()}.example.com",
                    "phone": "+91-98200-11223",
                    "address": f"Plot 42, MIDC Industrial Area, {city}",
                    "city": city,
                    "tax_id": f"27AABCU{code[-3:]}1Z5",
                    "status": "ACTIVE",
                    "is_verified": True,
                    "verified_by": users_by_role["procurement_manager"],
                    "verified_at": timezone.now(),
                    "rating": Decimal("4.40"),
                    "bank_name": "HDFC Corporate Bank",
                    "bank_account_number": f"50200019283{code[-3:]}",
                },
            )
            suppliers.append(sup)
            SupplierEvaluation.objects.get_or_create(
                supplier=sup,
                evaluator=users_by_role["procurement_manager"],
                defaults={"quality_score": Decimal("4.5"), "delivery_score": Decimal("4.3"), "price_score": Decimal("4.4")},
            )

        # 5. Raw Materials (55 materials + batches)
        mat_cats = {}
        for ccode, cname in [("STEEL", "Steel & Alloys"), ("ALUM", "Aluminum"), ("RESIN", "Polymers"), ("COMP", "Electronic Components"), ("FAST", "Fasteners & Hardware")]:
            mc, _ = MaterialCategory.objects.get_or_create(code=ccode, defaults={"name": cname})
            mat_cats[ccode] = mc

        materials = []
        cat_keys = list(mat_cats.keys())
        today = timezone.localdate()
        for i in range(1, 56):
            ccode = cat_keys[(i - 1) % len(cat_keys)]
            sku = f"RM-{ccode}-{i:03d}"
            mat, _ = RawMaterial.objects.get_or_create(
                sku=sku,
                defaults={
                    "name": f"{mat_cats[ccode].name} Grade-{i:02d}",
                    "category": mat_cats[ccode],
                    "uom": "KG" if ccode in ("STEEL", "ALUM", "RESIN") else "UNIT",
                    "reorder_level": Decimal("150.000"),
                    "safety_stock": Decimal("75.000"),
                    "standard_cost": Decimal(str(round(12.5 + (i * 1.75), 2))),
                    "shelf_life_days": 365 if ccode == "RESIN" else None,
                },
            )
            materials.append(mat)
            sup = suppliers[(i - 1) % len(suppliers)]
            SupplierMaterialCatalog.objects.get_or_create(
                supplier=sup, material=mat,
                defaults={"unit_price": mat.standard_cost, "lead_time_days": 5, "is_preferred": True},
            )
            qty = Decimal("60.000") if i <= 5 else Decimal(str(350 + (i * 12)))
            batch, b_created = MaterialBatch.objects.get_or_create(
                material=mat,
                batch_number=f"BAT-2026-{i:04d}",
                defaults={
                    "lot_number": f"LOT-{i:03d}",
                    "supplier": sup,
                    "expiry_date": today + timedelta(days=15 if i <= 3 else 180) if ccode == "RESIN" else None,
                    "initial_quantity": qty,
                    "remaining_quantity": qty,
                    "unit_cost": mat.standard_cost,
                    "quality_status": "PASSED",
                    "warehouse": warehouses["WH-RM-01"],
                },
            )
            if b_created:
                record_inventory_transaction(
                    transaction_type="STOCK_IN",
                    warehouse=warehouses["WH-RM-01"],
                    material=mat,
                    material_batch=batch,
                    quantity=qty,
                    balance_after=qty,
                    unit_cost=mat.standard_cost,
                    reference_type="SeedInit",
                    reference_id=batch.id,
                    performed_by=users_by_role["warehouse_manager"],
                )

        # 6. Machines (22 machines) & Production Lines (4 lines)
        lines = []
        for _idx_l, (lcode, lname) in enumerate([("LINE-A", "Precision CNC Line A"), ("LINE-B", "Injection Molding Line B"), ("LINE-C", "PCB & Electronics Assembly C"), ("LINE-D", "Final Packaging & Testing D")], 1):
            ln, _ = ProductionLine.objects.get_or_create(
                code=lcode,
                defaults={
                    "name": lname,
                    "department": departments["PROD"],
                    "supervisor": users_by_role["production_supervisor"],
                    "daily_capacity_units": Decimal("600.00"),
                },
            )
            lines.append(ln)

        m_cats = {}
        for ccode, cname in [("CNC", "CNC Machining Center"), ("INJ", "Injection Molder"), ("SMT", "SMT Pick & Place"), ("PRESS", "Hydraulic Press"), ("TEST", "Automated Test Rig")]:
            mc, _ = MachineCategory.objects.get_or_create(code=ccode, defaults={"name": cname})
            m_cats[ccode] = mc

        machines = []
        m_cat_keys = list(m_cats.keys())
        statuses = ["OPERATIONAL"] * 17 + ["IDLE", "IDLE", "UNDER_MAINTENANCE", "BREAKDOWN", "OPERATIONAL"]
        for i in range(1, 23):
            ccode = m_cat_keys[(i - 1) % len(m_cat_keys)]
            m, _ = Machine.objects.get_or_create(
                machine_code=f"MCH-{ccode}-{i:02d}",
                defaults={
                    "name": f"{m_cats[ccode].name} #{i:02d}",
                    "category": m_cats[ccode],
                    "manufacturer": "Haas / Fanuc Industrial",
                    "department": departments["PROD"],
                    "location": f"Bay {(i - 1) // 6 + 1} - Shop Floor",
                    "status": statuses[i - 1],
                    "capacity_per_hour": Decimal("85.00"),
                    "operating_hours": Decimal(str(1200 + i * 45)),
                    "utilization_pct": Decimal(str(round(72 + (i % 20), 1))),
                    "assigned_operator": users_by_role["production_operator"],
                    "next_maintenance_date": today + timedelta(days=7 + i),
                },
            )
            machines.append(m)
            MaintenanceSchedule.objects.get_or_create(
                machine=m,
                title=f"Monthly Preventive Check - {m.machine_code}",
                defaults={"frequency": "MONTHLY", "next_due_date": today + timedelta(days=10 + i)},
            )

        # Breakdown MWO
        breakdown_machine = machines[20]
        dl, _ = MachineDowntimeLog.objects.get_or_create(
            machine=breakdown_machine,
            reason="BREAKDOWN",
            defaults={
                "description": "Spindle servo drive fault during high-load run",
                "started_at": timezone.now() - timedelta(hours=3),
                "duration_minutes": 180,
                "reported_by": users_by_role["production_operator"],
            },
        )
        MaintenanceWorkOrder.objects.get_or_create(
            wo_number="MWO-2026-0001",
            defaults={
                "machine": breakdown_machine,
                "maintenance_type": "BREAKDOWN",
                "priority": "CRITICAL",
                "title": f"Spindle Drive Fault on {breakdown_machine.machine_code}",
                "status": "IN_PROGRESS",
                "reported_by": users_by_role["production_operator"],
                "assigned_technician": users_by_role["maintenance_technician"],
                "downtime_log": dl,
                "spare_parts_cost": Decimal("450.00"),
                "labor_cost": Decimal("180.00"),
            },
        )

        # 7. Finished Products, BOMs, Production Orders (32 orders)
        products = []
        boms = []
        for i in range(1, 11):
            fp, _ = FinishedProduct.objects.get_or_create(
                sku=f"FG-ASM-{i:03d}",
                defaults={
                    "name": f"Precision Industrial Valve Assembly V{i}",
                    "standard_selling_price": Decimal(str(240 + i * 35)),
                    "units_per_pack": 12,
                },
            )
            products.append(fp)
            if i <= 6:
                bom, b_created = BillOfMaterials.objects.get_or_create(
                    bom_code=f"BOM-V{i:02d}",
                    defaults={
                        "product": fp,
                        "version": "1.0",
                        "routing_steps": [
                            {"sequence": 10, "operation": "CNC Machining"},
                            {"sequence": 20, "operation": "Sub-Assembly & Torquing"},
                            {"sequence": 30, "operation": "Pressure & Leak Test"},
                        ],
                    },
                )
                if b_created:
                    BOMItem.objects.create(bom=bom, material=materials[i + 5], quantity_per_unit=Decimal("2.0000"))
                    BOMItem.objects.create(bom=bom, material=materials[i + 10], quantity_per_unit=Decimal("1.5000"))
                boms.append(bom)

        plan, _ = ProductionPlan.objects.get_or_create(
            plan_number="PLAN-2026-Q4",
            defaults={
                "name": "Q4 Industrial Valve Ramp-Up Plan",
                "production_line": lines[0],
                "start_date": today - timedelta(days=15),
                "end_date": today + timedelta(days=30),
                "priority": "HIGH",
                "status": "IN_EXECUTION",
                "created_by": users_by_role["production_manager"],
                "approved_by": users_by_role["plant_manager"],
            },
        )

        order_statuses = ["COMPLETED", "COMPLETED", "IN_PROGRESS", "IN_PROGRESS", "MATERIALS_RESERVED", "SCHEDULED", "APPROVED", "DRAFT"]
        prod_orders = []
        for i in range(1, 33):
            st = order_statuses[(i - 1) % len(order_statuses)]
            bom = boms[(i - 1) % len(boms)]
            planned_qty = Decimal(str(100 + (i % 5) * 50))
            actual_qty = planned_qty if st == "COMPLETED" else (planned_qty * Decimal("0.6") if st == "IN_PROGRESS" else Decimal("0"))
            po, po_created = ProductionOrder.objects.get_or_create(
                order_number=f"PO-MFG-2026-{i:04d}",
                defaults={
                    "plan": plan,
                    "product": bom.product,
                    "bom": bom,
                    "production_line": lines[(i - 1) % len(lines)],
                    "planned_quantity": planned_qty,
                    "actual_quantity": actual_qty,
                    "wastage_quantity": Decimal("2.000") if st == "COMPLETED" else Decimal("0.000"),
                    "planned_start_date": today - timedelta(days=10 - (i % 8)),
                    "planned_end_date": today + timedelta(days=5 + (i % 10)),
                    "status": st,
                    "is_delayed": i in (4, 12, 20),
                    "delay_reason": "Material lead-time delay" if i in (4, 12, 20) else "",
                    "created_by": users_by_role["production_manager"],
                },
            )
            prod_orders.append(po)
            if po_created:
                if actual_qty > 0:
                    ProductionRecord.objects.create(
                        production_order=po,
                        machine=machines[(i - 1) % len(machines)],
                        produced_quantity=actual_qty,
                        wastage_quantity=po.wastage_quantity,
                        recorded_by=users_by_role["production_operator"],
                        recorded_at=timezone.now() - timedelta(days=i % 6),
                    )
                if st == "COMPLETED":
                    WorkOrder.objects.create(
                        wo_number=f"WO-{po.order_number}-10",
                        production_order=po,
                        operation_name="CNC Machining",
                        machine=machines[(i - 1) % len(machines)],
                        assigned_operator=users_by_role["production_operator"],
                        target_quantity=planned_qty,
                        completed_quantity=actual_qty,
                        status="COMPLETED",
                    )
                    calculate_production_order_cost(po)

        # 8. Finished Goods Batches, Quality Inspections, Dispatch Orders
        qc_plan, _ = QualityInspectionPlan.objects.get_or_create(
            code="QIP-FG-01",
            defaults={
                "name": "Final Valve Dimensional & Pressure Check",
                "inspection_type": "FINISHED_GOODS",
                "parameters": ["Outer Diameter +/-0.05mm", "Hydrostatic 150 PSI Hold"],
            },
        )
        fg_batches = []
        for idx_fg, po in enumerate([o for o in prod_orders if o.status == "COMPLETED"][:8], 1):
            fb, _ = FinishedGoodsBatch.objects.get_or_create(
                batch_number=f"FG-BAT-2026-{idx_fg:04d}",
                defaults={
                    "product": po.product,
                    "production_order": po,
                    "quantity": po.actual_quantity,
                    "available_quantity": po.actual_quantity,
                    "warehouse": warehouses["WH-FG-01"],
                    "quality_status": "PASSED" if idx_fg <= 6 else "FAILED",
                    "packaging_status": "PACKAGED",
                    "label_printed": True,
                },
            )
            fg_batches.append(fb)
            qi, _ = QualityInspection.objects.get_or_create(
                inspection_number=f"QC-2026-{idx_fg:04d}",
                defaults={
                    "plan": qc_plan,
                    "inspection_type": "FINISHED_GOODS",
                    "production_order": po,
                    "finished_batch": fb,
                    "inspector": users_by_role["quality_inspector"],
                    "approved_by": users_by_role["qa_manager"],
                    "sample_size": Decimal("20.000"),
                    "passed_quantity": Decimal("20.000") if idx_fg <= 6 else Decimal("16.000"),
                    "failed_quantity": Decimal("0.000") if idx_fg <= 6 else Decimal("4.000"),
                    "status": "PASSED" if idx_fg <= 6 else "FAILED",
                },
            )
            if idx_fg > 6:
                NonConformanceReport.objects.get_or_create(
                    ncr_number=f"NCR-2026-{idx_fg:03d}",
                    defaults={
                        "inspection": qi,
                        "title": f"Seal Leakage on {fb.batch_number}",
                        "root_cause": "O-ring seating tolerance drift",
                        "corrective_action": "Re-machine groove and replace O-ring batch",
                        "status": "OPEN",
                        "assigned_to": users_by_role["qa_manager"],
                    },
                )

        transporter, _ = Transporter.objects.get_or_create(
            code="TRN-01",
            defaults={"name": "BlueDart Industrial Freight", "contact_person": "Ramesh Singh", "phone": "+91-98111-22334"},
        )
        if fg_batches:
            d_order, d_created = DispatchOrder.objects.get_or_create(
                dispatch_number="DSP-2026-0001",
                defaults={
                    "customer_name": "Larsen & Toubro Heavy Engineering",
                    "customer_address": "Hazira Manufacturing Complex, Surat, Gujarat",
                    "requested_by": users_by_role["dispatch_executive"],
                    "approved_by": users_by_role["dispatch_manager"],
                    "transporter": transporter,
                    "vehicle_number": "GJ-05-BT-4821",
                    "status": "DISPATCHED",
                    "dispatched_at": timezone.now() - timedelta(days=1),
                },
            )
            if d_created:
                DispatchItem.objects.create(
                    dispatch_order=d_order,
                    product=fg_batches[0].product,
                    finished_batch=fg_batches[0],
                    quantity=Decimal("25.000"),
                    picked_quantity=Decimal("25.000"),
                    packed_quantity=Decimal("25.000"),
                )

        # 9. Procurement Requisitions & POs
        pr, pr_created = PurchaseRequisition.objects.get_or_create(
            req_number="PR-2026-0001",
            defaults={
                "department": departments["PROD"],
                "requested_by": users_by_role["production_supervisor"],
                "required_by_date": today + timedelta(days=10),
                "priority": "HIGH",
                "status": "SUBMITTED",
                "justification": "Replenish low-stock steel & polymer materials for Q4 orders",
            },
        )
        if pr_created:
            PurchaseRequisitionItem.objects.create(
                requisition=pr, material=materials[0], quantity=Decimal("500.000"), estimated_unit_price=materials[0].standard_cost
            )

        po_proc, po_proc_created = PurchaseOrder.objects.get_or_create(
            po_number="PO-PUR-2026-0001",
            defaults={
                "supplier": suppliers[0],
                "ordered_by": users_by_role["procurement_officer"],
                "approved_by": users_by_role["procurement_manager"],
                "expected_delivery_date": today + timedelta(days=5),
                "status": "SENT_TO_SUPPLIER",
            },
        )
        if po_proc_created:
            PurchaseOrderItem.objects.create(
                purchase_order=po_proc, material=materials[1], ordered_quantity=Decimal("400.000"), unit_price=materials[1].standard_cost
            )
            po_proc.recalculate_total()

        # 10. Shifts & Attendance
        shift_day, _ = Shift.objects.get_or_create(
            code="SHIFT-A", defaults={"name": "Morning Shift", "start_time": "06:00:00", "end_time": "14:00:00"}
        )
        Shift.objects.get_or_create(
            code="SHIFT-B", defaults={"name": "Afternoon Shift", "start_time": "14:00:00", "end_time": "22:00:00"}
        )
        ShiftAssignment.objects.get_or_create(
            employee=users_by_role["production_operator"], date=today,
            defaults={"shift": shift_day, "department": departments["PROD"], "machine": machines[0]},
        )
        AttendanceRecord.objects.get_or_create(
            employee=users_by_role["production_operator"], date=today,
            defaults={"shift": shift_day, "status": "PRESENT", "hours_worked": Decimal("8.00")},
        )

        # 11. Notifications & Audit Logs
        Notification.objects.get_or_create(
            recipient=super_admin,
            title="Low Stock Alert: 5 Raw Materials Below Reorder Level",
            defaults={
                "message": "RM-STEEL-001 and 4 other materials have fallen below reorder threshold.",
                "category": "LOW_STOCK",
                "severity": "WARNING",
                "link_url": "/materials",
            },
        )
        Notification.objects.get_or_create(
            recipient=super_admin,
            title="Machine Breakdown: MCH-CNC-21",
            defaults={
                "message": "Spindle servo drive fault reported on MCH-CNC-21. Maintenance WO MWO-2026-0001 active.",
                "category": "MACHINE_BREAKDOWN",
                "severity": "CRITICAL",
                "link_url": "/maintenance",
            },
        )
        log_audit_event(
            action="SYSTEM_CONFIG",
            module="system",
            actor=super_admin,
            entity_type="SeedData",
            entity_repr="FactoryOS Demonstration Dataset Initialized",
        )

        self.stdout.write(self.style.SUCCESS("FactoryOS seed data created successfully!"))
