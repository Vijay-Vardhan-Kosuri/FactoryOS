from decimal import Decimal

from django.core.exceptions import ValidationError
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.materials.models import RawMaterial
from apps.materials.serializers import MaterialBatchSerializer, RawMaterialSerializer
from apps.rbac.permissions import HasModulePermission

from .models import InventoryTransaction
from .serializers import InventoryTransactionSerializer
from .services import adjust_batch_stock, get_expiring_batches, get_inventory_valuation


class InventoryTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = InventoryTransaction.objects.select_related(
        "warehouse", "material", "material_batch", "performed_by"
    ).all()
    serializer_class = InventoryTransactionSerializer
    permission_classes = [HasModulePermission]
    permission_required = "inventory.view"
    filterset_fields = ["transaction_type", "warehouse", "material", "reference_type"]
    search_fields = ["transaction_number", "notes", "reference_id", "material__sku", "material__name"]

    @decorators.action(detail=False, methods=["get"])
    def valuation(self, request):
        return response.Response(get_inventory_valuation())

    @decorators.action(detail=False, methods=["get"], url_path="expiring-batches")
    def expiring_batches(self, request):
        days = int(request.query_params.get("days", 30))
        qs = get_expiring_batches(days=days)
        return response.Response(MaterialBatchSerializer(qs, many=True).data)

    @decorators.action(detail=False, methods=["get"], url_path="low-stock-alerts")
    def low_stock_alerts(self, request):
        materials = RawMaterial.objects.filter(is_active=True).prefetch_related("batches")
        low = [m for m in materials if m.is_low_stock]
        return response.Response(RawMaterialSerializer(low, many=True).data)

    @decorators.action(detail=False, methods=["post"], permission_classes=[HasModulePermission])
    def adjust(self, request):
        self.permission_required = "inventory.manage"
        self.check_permissions(request)
        batch_id = request.data.get("batch_id")
        delta = Decimal(str(request.data.get("delta_quantity", "0")))
        reason = request.data.get("reason", "Manual inventory reconciliation")
        try:
            batch = adjust_batch_stock(
                batch_id=int(batch_id),
                delta_quantity=delta,
                reason=reason,
                performed_by=request.user,
            )
        except ValidationError as exc:
            return response.Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        log_audit_event(
            action="UPDATE",
            module="inventory",
            actor=request.user,
            entity_type="MaterialBatch",
            entity_id=batch.id,
            entity_repr=batch.batch_number,
            changes={"delta_quantity": str(delta), "reason": reason},
        )
        return response.Response(MaterialBatchSerializer(batch).data)
