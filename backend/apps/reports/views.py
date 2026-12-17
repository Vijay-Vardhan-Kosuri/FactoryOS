import csv
import io

from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from rest_framework import response, status, views

from apps.accounts.models import Department
from apps.costing.models import ManufacturingCost
from apps.dispatch.models import DispatchOrder
from apps.finished_goods.models import FinishedGoodsBatch
from apps.inventory.models import InventoryTransaction
from apps.machines.models import Machine, MachineDowntimeLog
from apps.materials.models import MaterialBatch
from apps.procurement.models import PurchaseOrder
from apps.production.models import ProductionOrder, ProductionRecord
from apps.quality.models import QualityDefect, QualityInspection
from apps.rbac.permissions import HasModulePermission
from apps.suppliers.models import Supplier

REPORT_DEFINITIONS = {
    "daily_production": "Daily Production Report",
    "monthly_production": "Monthly Production Summary",
    "production_efficiency": "Production Efficiency Analysis",
    "production_order_status": "Production Order Status Report",
    "material_consumption": "Raw Material Consumption Report",
    "inventory_valuation": "Inventory Valuation Report",
    "stock_movement": "Stock Movement Ledger Report",
    "procurement_spending": "Procurement Spending Report",
    "supplier_performance": "Supplier Performance Report",
    "machine_utilization": "Machine Utilization Report",
    "machine_downtime": "Machine Downtime Report",
    "quality_inspection": "Quality Inspection Report",
    "defect_analysis": "Defect Analysis Report",
    "finished_goods_inventory": "Finished Goods Inventory Report",
    "dispatch_performance": "Dispatch Performance Report",
    "manufacturing_cost": "Manufacturing Cost & Variance Report",
    "department_performance": "Department Performance Report",
}


def build_report_data(report_type: str, params: dict) -> tuple[list[str], list[list]]:
    if report_type in ("daily_production", "monthly_production"):
        qs = ProductionRecord.objects.select_related("production_order", "machine", "recorded_by").all()[:100]
        headers = ["Order #", "Machine", "Produced Qty", "Wastage Qty", "Recorded By", "Date"]
        rows = [
            [
                r.production_order.order_number,
                r.machine.machine_code if r.machine else "-",
                str(r.produced_quantity),
                str(r.wastage_quantity),
                r.recorded_by.full_name if r.recorded_by else "-",
                r.recorded_at.strftime("%Y-%m-%d %H:%M"),
            ]
            for r in qs
        ]
        return headers, rows

    if report_type in ("production_efficiency", "production_order_status"):
        qs = ProductionOrder.objects.select_related("product", "production_line").all()[:100]
        headers = ["Order #", "Product", "Line", "Planned Qty", "Actual Qty", "Wastage", "Status"]
        rows = [
            [
                o.order_number, o.product.name, o.production_line.name,
                str(o.planned_quantity), str(o.actual_quantity), str(o.wastage_quantity), o.status,
            ]
            for o in qs
        ]
        return headers, rows

    if report_type == "material_consumption":
        qs = InventoryTransaction.objects.filter(transaction_type="PRODUCTION_ISSUE").select_related("material", "warehouse")[:100]
        headers = ["Tx #", "Material", "Warehouse", "Quantity", "Unit Cost", "Total Value", "Date"]
        rows = [
            [
                t.transaction_number,
                t.material.name if t.material else "-",
                t.warehouse.name,
                str(t.quantity),
                str(t.unit_cost),
                str(t.total_value),
                t.created_at.strftime("%Y-%m-%d"),
            ]
            for t in qs
        ]
        return headers, rows

    if report_type == "inventory_valuation":
        qs = MaterialBatch.objects.filter(remaining_quantity__gt=0).select_related("material", "warehouse")[:100]
        headers = ["SKU", "Material", "Batch #", "Warehouse", "Remaining Qty", "Unit Cost", "Total Value"]
        rows = [
            [
                b.material.sku, b.material.name, b.batch_number, b.warehouse.name,
                str(b.remaining_quantity), str(b.unit_cost),
                str(round(b.remaining_quantity * b.unit_cost, 2)),
            ]
            for b in qs
        ]
        return headers, rows

    if report_type == "stock_movement":
        qs = InventoryTransaction.objects.select_related("warehouse", "material").all()[:100]
        headers = ["Tx #", "Type", "Warehouse", "Material", "Qty", "Balance After", "Date"]
        rows = [
            [
                t.transaction_number, t.transaction_type, t.warehouse.code,
                t.material.sku if t.material else "-", str(t.quantity), str(t.balance_after),
                t.created_at.strftime("%Y-%m-%d %H:%M"),
            ]
            for t in qs
        ]
        return headers, rows

    if report_type == "procurement_spending":
        qs = PurchaseOrder.objects.select_related("supplier").all()[:100]
        headers = ["PO #", "Supplier", "Order Date", "Expected Delivery", "Total Amount", "Status"]
        rows = [
            [p.po_number, p.supplier.name, str(p.order_date), str(p.expected_delivery_date), str(p.total_amount), p.status]
            for p in qs
        ]
        return headers, rows

    if report_type == "supplier_performance":
        qs = Supplier.objects.select_related("category").all()[:100]
        headers = ["Code", "Supplier Name", "Category", "Rating", "Verified", "Status"]
        rows = [
            [s.code, s.name, s.category.name, str(s.rating), "Yes" if s.is_verified else "No", s.status]
            for s in qs
        ]
        return headers, rows

    if report_type == "machine_utilization":
        qs = Machine.objects.select_related("category", "department").all()[:100]
        headers = ["Code", "Machine", "Category", "Location", "Status", "Utilization %", "Operating Hrs"]
        rows = [
            [m.machine_code, m.name, m.category.name, m.location, m.status, str(m.utilization_pct), str(m.operating_hours)]
            for m in qs
        ]
        return headers, rows

    if report_type == "machine_downtime":
        qs = MachineDowntimeLog.objects.select_related("machine").all()[:100]
        headers = ["Machine", "Reason", "Duration (min)", "Started At", "Ended At"]
        rows = [
            [
                d.machine.machine_code, d.reason, str(d.duration_minutes),
                d.started_at.strftime("%Y-%m-%d %H:%M"),
                d.ended_at.strftime("%Y-%m-%d %H:%M") if d.ended_at else "Ongoing",
            ]
            for d in qs
        ]
        return headers, rows

    if report_type == "quality_inspection":
        qs = QualityInspection.objects.select_related("inspector").all()[:100]
        headers = ["Inspection #", "Type", "Sample Size", "Passed", "Failed", "Status", "Date"]
        rows = [
            [
                q.inspection_number, q.inspection_type, str(q.sample_size),
                str(q.passed_quantity), str(q.failed_quantity), q.status,
                q.inspected_at.strftime("%Y-%m-%d"),
            ]
            for q in qs
        ]
        return headers, rows

    if report_type == "defect_analysis":
        qs = QualityDefect.objects.select_related("inspection").all()[:100]
        headers = ["Inspection #", "Defect Code", "Defect Name", "Severity", "Quantity"]
        rows = [
            [d.inspection.inspection_number, d.defect_code, d.defect_name, d.severity, str(d.quantity)]
            for d in qs
        ]
        return headers, rows

    if report_type == "finished_goods_inventory":
        qs = FinishedGoodsBatch.objects.select_related("product", "warehouse").all()[:100]
        headers = ["SKU", "Product", "Batch #", "Warehouse", "Available Qty", "Quality Status"]
        rows = [
            [b.product.sku, b.product.name, b.batch_number, b.warehouse.code, str(b.available_quantity), b.quality_status]
            for b in qs
        ]
        return headers, rows

    if report_type == "dispatch_performance":
        qs = DispatchOrder.objects.select_related("transporter").all()[:100]
        headers = ["Dispatch #", "Customer", "Transporter", "Vehicle", "Scheduled", "Status"]
        rows = [
            [
                d.dispatch_number, d.customer_name,
                d.transporter.name if d.transporter else "-",
                d.vehicle_number or "-", str(d.scheduled_date), d.status,
            ]
            for d in qs
        ]
        return headers, rows

    if report_type == "manufacturing_cost":
        qs = ManufacturingCost.objects.select_related("production_order", "production_order__product").all()[:100]
        headers = ["Order #", "Product", "Material", "Labor", "Machine", "Overhead", "Total Actual", "Variance", "Unit Cost"]
        rows = [
            [
                c.production_order.order_number, c.production_order.product.name,
                str(c.raw_material_cost), str(c.labor_cost), str(c.machine_cost),
                str(c.overhead_cost), str(c.total_actual_cost), str(c.cost_variance), str(c.cost_per_unit),
            ]
            for c in qs
        ]
        return headers, rows

    # department_performance
    qs = Department.objects.all()
    headers = ["Code", "Department", "Cost Center", "Active Employees", "Status"]
    rows = [
        [d.code, d.name, d.cost_center_code, str(d.employees.filter(is_active=True).count()), "Active" if d.is_active else "Inactive"]
        for d in qs
    ]
    return headers, rows


class ReportCatalogView(views.APIView):
    permission_classes = [HasModulePermission]
    permission_required = "reports.view"

    def get(self, request):
        return response.Response(
            [{"key": k, "title": v} for k, v in REPORT_DEFINITIONS.items()]
        )


class ReportGenerateView(views.APIView):
    permission_classes = [HasModulePermission]
    permission_required = "reports.view"

    def get(self, request, report_type: str):
        if report_type not in REPORT_DEFINITIONS:
            return response.Response({"error": "Unknown report type."}, status=status.HTTP_404_NOT_FOUND)

        headers, rows = build_report_data(report_type, request.query_params)
        export_fmt = request.query_params.get("export", "json").lower()

        if export_fmt == "csv":
            if not request.user.is_super_admin and not request.user.user_roles.filter(role__permissions__code="reports.export").exists():
                return response.Response({"error": "Missing reports.export permission."}, status=status.HTTP_403_FORBIDDEN)
            resp = HttpResponse(content_type="text/csv")
            resp["Content-Disposition"] = f'attachment; filename="factoryos_{report_type}.csv"'
            writer = csv.writer(resp)
            writer.writerow(headers)
            writer.writerows(rows)
            return resp

        if export_fmt == "pdf":
            if not request.user.is_super_admin and not request.user.user_roles.filter(role__permissions__code="reports.export").exists():
                return response.Response({"error": "Missing reports.export permission."}, status=status.HTTP_403_FORBIDDEN)
            buf = io.BytesIO()
            doc = SimpleDocTemplate(buf, pagesize=landscape(letter))
            styles = getSampleStyleSheet()
            elements = [
                Paragraph(f"FactoryOS — {REPORT_DEFINITIONS[report_type]}", styles["Title"]),
                Spacer(1, 12),
            ]
            table_data = [headers] + (rows[:40] if rows else [["No records found"] + [""] * (len(headers) - 1)])
            t = Table(table_data)
            t.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ])
            )
            elements.append(t)
            doc.build(elements)
            buf.seek(0)
            resp = HttpResponse(buf.getvalue(), content_type="application/pdf")
            resp["Content-Disposition"] = f'attachment; filename="factoryos_{report_type}.pdf"'
            return resp

        return response.Response({
            "report_type": report_type,
            "title": REPORT_DEFINITIONS[report_type],
            "headers": headers,
            "rows": rows,
            "total_rows": len(rows),
        })
