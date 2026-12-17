from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework import response, views

from apps.audit.models import AuditLog
from apps.costing.models import ManufacturingCost
from apps.finished_goods.models import FinishedGoodsBatch
from apps.inventory.services import get_inventory_valuation
from apps.machines.models import Machine, MachineDowntimeLog
from apps.materials.models import RawMaterial
from apps.procurement.models import PurchaseRequisition
from apps.production.models import ProductionOrder, ProductionRecord
from apps.quality.models import QualityInspection
from apps.rbac.permissions import HasModulePermission
from apps.suppliers.models import Supplier


class ExecutiveDashboardView(views.APIView):
    permission_classes = [HasModulePermission]
    permission_required = "dashboard.view"

    def get(self, request):
        now = timezone.now()
        today = timezone.localdate()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        department_id = request.query_params.get("department_id")
        line_id = request.query_params.get("line_id")
        date_from = request.query_params.get("date_from")
        date_to = request.query_params.get("date_to")

        orders_qs = ProductionOrder.objects.all()
        if line_id:
            orders_qs = orders_qs.filter(production_line_id=line_id)
        if department_id:
            orders_qs = orders_qs.filter(production_line__department_id=department_id)
        if date_from:
            orders_qs = orders_qs.filter(planned_start_date__gte=date_from)
        if date_to:
            orders_qs = orders_qs.filter(planned_end_date__lte=date_to)

        total_output = orders_qs.aggregate(total=Sum("actual_quantity"))["total"] or Decimal("0")
        total_planned = orders_qs.aggregate(total=Sum("planned_quantity"))["total"] or Decimal("1")
        efficiency_pct = round(min(100.0, float(total_output / total_planned) * 100), 1) if total_planned > 0 else 0.0

        daily_output = (
            ProductionRecord.objects.filter(recorded_at__date=today).aggregate(t=Sum("produced_quantity"))["t"]
            or Decimal("0")
        )
        weekly_output = (
            ProductionRecord.objects.filter(recorded_at__date__gte=week_ago).aggregate(t=Sum("produced_quantity"))["t"]
            or Decimal("0")
        )
        monthly_output = (
            ProductionRecord.objects.filter(recorded_at__date__gte=month_ago).aggregate(t=Sum("produced_quantity"))["t"]
            or Decimal("0")
        )

        active_orders = orders_qs.filter(status__in=("IN_PROGRESS", "MATERIALS_RESERVED", "SCHEDULED")).count()
        pending_orders = orders_qs.filter(status__in=("DRAFT", "APPROVED")).count()
        delayed_orders = orders_qs.filter(is_delayed=True).count()

        materials = RawMaterial.objects.filter(is_active=True).prefetch_related("batches")
        low_stock_list = [
            {
                "id": m.id,
                "sku": m.sku,
                "name": m.name,
                "available": float(m.total_available_stock),
                "reorder_level": float(m.reorder_level),
                "uom": m.uom,
            }
            for m in materials
            if m.is_low_stock
        ]
        total_rm_stock = sum((float(m.total_available_stock) for m in materials), 0.0)

        fg_available = (
            FinishedGoodsBatch.objects.filter(quality_status__in=("PASSED", "CONDITIONAL_APPROVAL")).aggregate(
                t=Sum("available_quantity")
            )["t"]
            or Decimal("0")
        )

        machines_qs = Machine.objects.all()
        if department_id:
            machines_qs = machines_qs.filter(department_id=department_id)
        avg_utilization = machines_qs.aggregate(avg=Avg("utilization_pct"))["avg"] or Decimal("0")
        downtime_minutes = (
            MachineDowntimeLog.objects.filter(started_at__gte=now - timedelta(days=30)).aggregate(
                t=Sum("duration_minutes")
            )["t"]
            or 0
        )
        machine_status_counts = {
            st: machines_qs.filter(status=st).count()
            for st, _ in Machine.STATUS_CHOICES
        }

        qc_qs = QualityInspection.objects.all()
        total_inspected = qc_qs.aggregate(t=Sum("sample_size"))["t"] or Decimal("0")
        total_failed = qc_qs.aggregate(t=Sum("failed_quantity"))["t"] or Decimal("0")
        rejection_rate = round(float(total_failed / total_inspected) * 100, 2) if total_inspected > 0 else 0.0

        avg_supplier_rating = Supplier.objects.filter(status="ACTIVE").aggregate(avg=Avg("rating"))["avg"] or Decimal("0")
        valuation = get_inventory_valuation()
        pending_prs = PurchaseRequisition.objects.filter(status__in=("SUBMITTED", "REVIEWED")).count()

        # 7-day production trend
        trend = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            qty = (
                ProductionRecord.objects.filter(recorded_at__date=d).aggregate(t=Sum("produced_quantity"))["t"]
                or Decimal("0")
            )
            wastage = (
                ProductionRecord.objects.filter(recorded_at__date=d).aggregate(t=Sum("wastage_quantity"))["t"]
                or Decimal("0")
            )
            trend.append({"date": d.isoformat(), "output": float(qty), "wastage": float(wastage)})

        # Cost summary
        cost_agg = ManufacturingCost.objects.aggregate(
            material=Sum("raw_material_cost"),
            labor=Sum("labor_cost"),
            machine=Sum("machine_cost"),
            overhead=Sum("overhead_cost"),
            wastage=Sum("wastage_cost"),
        )

        recent_activities = [
            {
                "id": a.id,
                "actor_email": a.actor_email,
                "action": a.action,
                "module": a.module,
                "entity_repr": a.entity_repr,
                "severity": a.severity,
                "created_at": a.created_at,
            }
            for a in AuditLog.objects.all()[:12]
        ]

        return response.Response(
            {
                "kpis": {
                    "total_production_output": float(total_output),
                    "daily_production": float(daily_output),
                    "weekly_production": float(weekly_output),
                    "monthly_production": float(monthly_output),
                    "active_production_orders": active_orders,
                    "pending_production_orders": pending_orders,
                    "delayed_production_orders": delayed_orders,
                    "total_raw_material_units": round(total_rm_stock, 2),
                    "low_stock_alerts_count": len(low_stock_list),
                    "finished_goods_available": float(fg_available),
                    "machine_utilization_pct": round(float(avg_utilization), 1),
                    "machine_downtime_minutes": downtime_minutes,
                    "quality_rejection_rate_pct": rejection_rate,
                    "production_efficiency_pct": efficiency_pct,
                    "avg_supplier_rating": round(float(avg_supplier_rating), 2),
                    "inventory_valuation": valuation["total_raw_material_value"],
                    "pending_procurement_requests": pending_prs,
                },
                "machines_by_status": machine_status_counts,
                "low_stock_alerts": low_stock_list[:10],
                "production_trend": trend,
                "cost_breakdown": [
                    {"name": "Raw Material", "value": float(cost_agg["material"] or 0)},
                    {"name": "Labor", "value": float(cost_agg["labor"] or 0)},
                    {"name": "Machine", "value": float(cost_agg["machine"] or 0)},
                    {"name": "Overhead", "value": float(cost_agg["overhead"] or 0)},
                    {"name": "Wastage", "value": float(cost_agg["wastage"] or 0)},
                ],
                "inventory_by_warehouse": valuation["by_warehouse"],
                "recent_activities": recent_activities,
            }
        )
