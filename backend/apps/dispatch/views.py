from django.db import transaction
from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.finished_goods.models import FinishedGoodsBatch
from apps.inventory.services import record_inventory_transaction
from apps.rbac.permissions import HasModulePermission

from .models import DispatchOrder, Transporter
from .serializers import DispatchOrderSerializer, TransporterSerializer


class TransporterViewSet(viewsets.ModelViewSet):
    queryset = Transporter.objects.all()
    serializer_class = TransporterSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "dispatch.view",
        "POST": "dispatch.create",
        "PUT": "dispatch.update",
        "PATCH": "dispatch.update",
        "DELETE": "dispatch.delete",
    }
    search_fields = ["code", "name", "contact_person"]


class DispatchOrderViewSet(viewsets.ModelViewSet):
    queryset = DispatchOrder.objects.select_related("transporter", "requested_by", "approved_by").prefetch_related(
        "items", "items__product", "items__finished_batch"
    ).all()
    serializer_class = DispatchOrderSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "dispatch.view",
        "POST": "dispatch.create",
        "PUT": "dispatch.update",
        "PATCH": "dispatch.update",
        "DELETE": "dispatch.delete",
    }
    filterset_fields = ["status", "transporter", "scheduled_date"]
    search_fields = ["dispatch_number", "customer_name", "vehicle_number"]

    def perform_create(self, serializer):
        order = serializer.save(requested_by=self.request.user)
        log_audit_event(
            action="CREATE", module="dispatch", actor=self.request.user,
            entity_type="DispatchOrder", entity_id=order.id, entity_repr=order.dispatch_number,
        )

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    @transaction.atomic
    def approve(self, request, pk=None):
        """
        Workflow D step 2-6: Verify finished goods quality status (PASSED/CONDITIONAL_APPROVAL)
        and available stock before approving and reserving quantities.
        """
        self.permission_required = "dispatch.approve"
        self.check_permissions(request)
        order = self.get_object()
        if order.status not in ("DRAFT", "PENDING_APPROVAL"):
            return response.Response({"error": "Dispatch order cannot be approved in current status."}, status=status.HTTP_400_BAD_REQUEST)

        for item in order.items.all():
            batch = FinishedGoodsBatch.objects.select_for_update().get(pk=item.finished_batch_id)
            if batch.quality_status not in ("PASSED", "CONDITIONAL_APPROVAL"):
                return response.Response(
                    {"error": f"Batch {batch.batch_number} has quality status {batch.quality_status} and cannot be dispatched."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if batch.dispatchable_quantity < item.quantity:
                return response.Response(
                    {"error": f"Insufficient dispatchable quantity in batch {batch.batch_number}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            batch.reserved_quantity += item.quantity
            batch.save(update_fields=["reserved_quantity"])

        order.status = "APPROVED"
        order.approved_by = request.user
        order.save(update_fields=["status", "approved_by"])
        log_audit_event(
            action="APPROVAL", module="dispatch", actor=request.user,
            entity_type="DispatchOrder", entity_id=order.id, entity_repr=order.dispatch_number,
        )
        return response.Response(DispatchOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="pick-and-pack")
    @transaction.atomic
    def pick_and_pack(self, request, pk=None):
        order = self.get_object()
        if order.status not in ("APPROVED", "PICKING"):
            return response.Response({"error": "Order must be APPROVED before picking/packing."}, status=status.HTTP_400_BAD_REQUEST)
        for item in order.items.all():
            item.picked_quantity = item.quantity
            item.packed_quantity = item.quantity
            item.save(update_fields=["picked_quantity", "packed_quantity"])
        order.status = "PACKED"
        order.save(update_fields=["status"])
        return response.Response(DispatchOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="complete-dispatch")
    @transaction.atomic
    def complete_dispatch(self, request, pk=None):
        order = self.get_object()
        if order.status not in ("APPROVED", "PACKED"):
            return response.Response({"error": "Order must be APPROVED or PACKED to dispatch."}, status=status.HTTP_400_BAD_REQUEST)

        if "vehicle_number" in request.data:
            order.vehicle_number = request.data["vehicle_number"]
        if "driver_name" in request.data:
            order.driver_name = request.data["driver_name"]
        if "transporter_id" in request.data:
            order.transporter_id = request.data["transporter_id"]

        for item in order.items.all():
            batch = FinishedGoodsBatch.objects.select_for_update().get(pk=item.finished_batch_id)
            batch.reserved_quantity = max(0, batch.reserved_quantity - item.quantity)
            batch.available_quantity = max(0, batch.available_quantity - item.quantity)
            batch.save(update_fields=["reserved_quantity", "available_quantity"])

            record_inventory_transaction(
                transaction_type="DISPATCH",
                warehouse=batch.warehouse,
                finished_product=item.product,
                finished_batch=batch,
                quantity=item.quantity,
                balance_after=batch.available_quantity,
                unit_cost=item.product.standard_selling_price,
                reference_type="DispatchOrder",
                reference_id=order.id,
                notes=f"Dispatched to {order.customer_name}",
                performed_by=request.user,
            )

        order.status = "DISPATCHED"
        order.dispatched_at = timezone.now()
        order.save()
        log_audit_event(
            action="STATUS_CHANGE", module="dispatch", actor=request.user,
            entity_type="DispatchOrder", entity_id=order.id, entity_repr=order.dispatch_number,
            changes={"status": "DISPATCHED"},
        )
        return response.Response(DispatchOrderSerializer(order).data)

    @decorators.action(detail=True, methods=["post"], url_path="confirm-delivery")
    def confirm_delivery(self, request, pk=None):
        order = self.get_object()
        if order.status != "DISPATCHED":
            return response.Response({"error": "Only DISPATCHED orders can be marked delivered."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = "DELIVERED"
        order.delivered_at = timezone.now()
        order.save(update_fields=["status", "delivered_at"])
        return response.Response(DispatchOrderSerializer(order).data)
