import uuid
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.inventory.services import record_inventory_transaction, reserve_material_quantity
from apps.materials.models import MaterialBatch
from apps.rbac.permissions import HasModulePermission

from .models import (
    BillOfMaterials,
    ProductionLine,
    ProductionMaterialReservation,
    ProductionOrder,
    ProductionPlan,
    ProductionRecord,
)
from .serializers import (
    BillOfMaterialsSerializer,
    ProductionLineSerializer,
    ProductionOrderSerializer,
    ProductionPlanSerializer,
    ProductionRecordSerializer,
)


class ProductionLineViewSet(viewsets.ModelViewSet):
    queryset = ProductionLine.objects.select_related("department", "supervisor").all()
    serializer_class = ProductionLineSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "production.view",
        "POST": "production.create",
        "PUT": "production.update",
        "PATCH": "production.update",
        "DELETE": "production.delete",
    }


class BillOfMaterialsViewSet(viewsets.ModelViewSet):
    queryset = BillOfMaterials.objects.select_related("product").prefetch_related("items", "items__material").all()
    serializer_class = BillOfMaterialsSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "production.view",
        "POST": "production.create",
        "PUT": "production.update",
        "PATCH": "production.update",
        "DELETE": "production.delete",
    }
    search_fields = ["bom_code", "product__name", "product__sku"]


class ProductionPlanViewSet(viewsets.ModelViewSet):
    queryset = ProductionPlan.objects.select_related("production_line", "created_by", "approved_by").all()
    serializer_class = ProductionPlanSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "production.view",
        "POST": "production.create",
        "PUT": "production.update",
        "PATCH": "production.update",
        "DELETE": "production.delete",
    }
    filterset_fields = ["status", "priority", "production_line"]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def approve(self, request, pk=None):
        self.permission_required = "production.approve"
        self.check_permissions(request)
        plan = self.get_object()
        plan.status = "APPROVED"
        plan.approved_by = request.user
        plan.save(update_fields=["status", "approved_by"])
        return response.Response(ProductionPlanSerializer(plan).data)


class ProductionOrderViewSet(viewsets.ModelViewSet):
    queryset = (
        ProductionOrder.objects.select_related("product", "bom", "production_line", "plan")
        .prefetch_related("material_reservations", "material_reservations__material", "material_reservations__batch")
        .all()
    )
    serializer_class = ProductionOrderSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "production.view",
        "POST": "production.create",
        "PUT": "production.update",
        "PATCH": "production.update",
        "DELETE": "production.delete",
    }
    filterset_fields = ["status", "priority", "production_line", "is_delayed"]
    search_fields = ["order_number", "product__name", "product__sku"]

    def perform_create(self, serializer):
        po = serializer.save(created_by=self.request.user)
        log_audit_event(
            action="CREATE", module="production", actor=self.request.user,
            entity_type="ProductionOrder", entity_id=po.id, entity_repr=po.order_number,
        )

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def approve(self, request, pk=None):
        self.permission_required = "production.approve"
        self.check_permissions(request)
        order = self.get_object()
        if order.status != "DRAFT":
            return response.Response({"error": "Only DRAFT orders can be approved."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = "APPROVED"
        order.approved_by = request.user
        order.save(update_fields=["status", "approved_by"])
        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"])
    def schedule(self, request, pk=None):
        order = self.get_object()
        if order.status != "APPROVED":
            return response.Response({"error": "Order must be APPROVED before scheduling."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = "SCHEDULED"
        order.save(update_fields=["status"])
        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["get"], url_path="check-availability")
    def check_availability(self, request, pk=None):
        order = self.get_object()
        report = []
        all_ok = True
        for item in order.bom.items.select_related("material").all():
            factor = Decimal("1.00") + (item.scrap_factor_pct / Decimal("100.00"))
            required = (order.planned_quantity * item.quantity_per_unit * factor).quantize(Decimal("0.001"))
            available = item.material.total_available_stock
            sufficient = available >= required
            if not sufficient:
                all_ok = False
            report.append({
                "material_id": item.material.id,
                "sku": item.material.sku,
                "name": item.material.name,
                "required": float(required),
                "available": float(available),
                "sufficient": sufficient,
            })
        return response.Response({"all_available": all_ok, "materials": report})

    @decorators.action(detail=True, methods=["post"], url_path="reserve-materials")
    @transaction.atomic
    def reserve_materials(self, request, pk=None):
        order = self.get_object()
        if order.status not in ("APPROVED", "SCHEDULED"):
            return response.Response(
                {"error": "Order must be APPROVED or SCHEDULED to reserve materials."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            for item in order.bom.items.select_related("material").all():
                factor = Decimal("1.00") + (item.scrap_factor_pct / Decimal("100.00"))
                required = (order.planned_quantity * item.quantity_per_unit * factor).quantize(Decimal("0.001"))
                allocations = reserve_material_quantity(
                    material=item.material,
                    required_qty=required,
                    reference_type="ProductionOrder",
                    reference_id=order.id,
                    performed_by=request.user,
                )
                for batch, qty in allocations:
                    ProductionMaterialReservation.objects.create(
                        production_order=order,
                        material=item.material,
                        batch=batch,
                        reserved_quantity=qty,
                    )
        except ValidationError as exc:
            return response.Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        order.status = "MATERIALS_RESERVED"
        order.save(update_fields=["status"])
        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"])
    @transaction.atomic
    def start(self, request, pk=None):
        order = self.get_object()
        if order.status not in ("MATERIALS_RESERVED", "SCHEDULED", "ON_HOLD"):
            return response.Response(
                {"error": "Order cannot be started from its current status."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        order.status = "IN_PROGRESS"
        if not order.actual_start_date:
            order.actual_start_date = timezone.now()
        order.save(update_fields=["status", "actual_start_date"])

        from apps.work_orders.models import WorkOrder
        if not order.work_orders.exists():
            steps = order.bom.routing_steps or [{"sequence": 10, "operation": "Primary Assembly"}]
            for step in steps:
                WorkOrder.objects.create(
                    wo_number=f"WO-{order.order_number}-{step.get('sequence', 10)}",
                    production_order=order,
                    operation_name=step.get("operation", "Production Operation"),
                    sequence=step.get("sequence", 10),
                    target_quantity=order.planned_quantity,
                    supervisor=request.user,
                    status="PENDING",
                )

        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="record-progress")
    @transaction.atomic
    def record_progress(self, request, pk=None):
        order = self.get_object()
        if order.status != "IN_PROGRESS":
            return response.Response({"error": "Order must be IN_PROGRESS."}, status=status.HTTP_400_BAD_REQUEST)

        produced = Decimal(str(request.data.get("produced_quantity", "0")))
        wastage = Decimal(str(request.data.get("wastage_quantity", "0")))
        if produced <= 0 and wastage <= 0:
            return response.Response({"error": "produced_quantity or wastage_quantity must be positive."}, status=status.HTTP_400_BAD_REQUEST)

        ProductionRecord.objects.create(
            production_order=order,
            machine_id=request.data.get("machine_id"),
            produced_quantity=produced,
            wastage_quantity=wastage,
            recorded_by=request.user,
            notes=request.data.get("notes", ""),
        )
        order.actual_quantity += produced
        order.wastage_quantity += wastage
        order.save(update_fields=["actual_quantity", "wastage_quantity"])

        # Consume proportional reserved materials
        ratio = produced / order.planned_quantity if order.planned_quantity > 0 else Decimal("0")
        for res in order.material_reservations.select_for_update().all():
            to_consume = min(res.reserved_quantity - res.consumed_quantity, (res.reserved_quantity * ratio).quantize(Decimal("0.001")))
            if to_consume > 0:
                batch = MaterialBatch.objects.select_for_update().get(pk=res.batch_id)
                batch.reserved_quantity = max(Decimal("0"), batch.reserved_quantity - to_consume)
                batch.remaining_quantity = max(Decimal("0"), batch.remaining_quantity - to_consume)
                batch.save(update_fields=["reserved_quantity", "remaining_quantity"])
                res.consumed_quantity += to_consume
                res.save(update_fields=["consumed_quantity"])
                record_inventory_transaction(
                    transaction_type="PRODUCTION_ISSUE",
                    warehouse=batch.warehouse,
                    material=batch.material,
                    material_batch=batch,
                    quantity=to_consume,
                    balance_after=batch.remaining_quantity,
                    unit_cost=batch.unit_cost,
                    reference_type="ProductionOrder",
                    reference_id=order.id,
                    performed_by=request.user,
                )

        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="submit-qc")
    @transaction.atomic
    def submit_qc(self, request, pk=None):
        order = self.get_object()
        if order.status != "IN_PROGRESS":
            return response.Response({"error": "Only IN_PROGRESS orders can be submitted for QC."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = "QUALITY_INSPECTION"
        order.save(update_fields=["status"])

        from apps.finished_goods.models import FinishedGoodsBatch
        from apps.warehouse.models import Warehouse
        fg_warehouse = Warehouse.objects.filter(warehouse_type="FINISHED_GOODS").first() or Warehouse.objects.first()
        if fg_warehouse and order.actual_quantity > 0:
            FinishedGoodsBatch.objects.create(
                product=order.product,
                batch_number=f"FG-{order.order_number}-{uuid.uuid4().hex[:4].upper()}",
                production_order=order,
                quantity=order.actual_quantity,
                available_quantity=order.actual_quantity,
                warehouse=fg_warehouse,
                quality_status="PENDING_INSPECTION",
            )
        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"])
    @transaction.atomic
    def complete(self, request, pk=None):
        order = self.get_object()
        if order.status not in ("QUALITY_INSPECTION", "IN_PROGRESS"):
            return response.Response({"error": "Order cannot be completed from its current status."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = "COMPLETED"
        order.actual_end_date = timezone.now()
        order.save(update_fields=["status", "actual_end_date"])

        from apps.costing.services import calculate_production_order_cost
        calculate_production_order_cost(order)

        log_audit_event(
            action="STATUS_CHANGE", module="production", actor=request.user,
            entity_type="ProductionOrder", entity_id=order.id, entity_repr=order.order_number,
            changes={"status": "COMPLETED", "actual_quantity": str(order.actual_quantity)},
        )
        return response.Response(ProductionOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        order = self.get_object()
        if order.status in ("COMPLETED", "CLOSED"):
            return response.Response({"error": "Completed orders cannot be cancelled."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = "CANCELLED"
        order.save(update_fields=["status"])
        return response.Response(ProductionOrderSerializer(order).data)


class ProductionRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ProductionRecord.objects.select_related("production_order", "machine", "recorded_by").all()
    serializer_class = ProductionRecordSerializer
    permission_classes = [HasModulePermission]
    permission_required = "production.view"
    filterset_fields = ["production_order", "machine"]
