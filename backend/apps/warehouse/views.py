from django.db import transaction
from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasModulePermission

from .models import StorageBin, StorageRack, StorageZone, Warehouse, WarehouseActivityLog, WarehouseTransfer
from .serializers import (
    StorageBinSerializer,
    StorageRackSerializer,
    StorageZoneSerializer,
    WarehouseActivityLogSerializer,
    WarehouseSerializer,
    WarehouseTransferSerializer,
)


class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.select_related("manager").all()
    serializer_class = WarehouseSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "warehouse.view",
        "POST": "warehouse.create",
        "PUT": "warehouse.update",
        "PATCH": "warehouse.update",
        "DELETE": "warehouse.delete",
    }
    filterset_fields = ["warehouse_type", "is_active"]
    search_fields = ["code", "name", "address"]


class StorageZoneViewSet(viewsets.ModelViewSet):
    queryset = StorageZone.objects.select_related("warehouse").all()
    serializer_class = StorageZoneSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "warehouse.view",
        "POST": "warehouse.create",
        "PUT": "warehouse.update",
        "PATCH": "warehouse.update",
        "DELETE": "warehouse.delete",
    }
    filterset_fields = ["warehouse", "zone_type", "is_active"]
    search_fields = ["code", "name"]


class StorageRackViewSet(viewsets.ModelViewSet):
    queryset = StorageRack.objects.select_related("zone", "zone__warehouse").all()
    serializer_class = StorageRackSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "warehouse.view",
        "POST": "warehouse.create",
        "PUT": "warehouse.update",
        "PATCH": "warehouse.update",
        "DELETE": "warehouse.delete",
    }
    filterset_fields = ["zone"]


class StorageBinViewSet(viewsets.ModelViewSet):
    queryset = StorageBin.objects.select_related("rack", "rack__zone").all()
    serializer_class = StorageBinSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "warehouse.view",
        "POST": "warehouse.create",
        "PUT": "warehouse.update",
        "PATCH": "warehouse.update",
        "DELETE": "warehouse.delete",
    }
    filterset_fields = ["rack", "is_active"]


class WarehouseTransferViewSet(viewsets.ModelViewSet):
    queryset = WarehouseTransfer.objects.select_related("from_warehouse", "to_warehouse", "material").all()
    serializer_class = WarehouseTransferSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "warehouse.view",
        "POST": "warehouse.create",
        "PUT": "warehouse.update",
        "PATCH": "warehouse.update",
        "DELETE": "warehouse.delete",
    }
    filterset_fields = ["status", "from_warehouse", "to_warehouse"]
    search_fields = ["transfer_number", "batch_number"]

    def perform_create(self, serializer):
        obj = serializer.save(initiated_by=self.request.user)
        WarehouseActivityLog.objects.create(
            warehouse=obj.from_warehouse,
            action="TRANSFER_INITIATED",
            reference=obj.transfer_number,
            performed_by=self.request.user,
            details={"to_warehouse": obj.to_warehouse.code, "quantity": str(obj.quantity)},
        )

    @decorators.action(detail=True, methods=["post"])
    @transaction.atomic
    def complete(self, request, pk=None):
        transfer = self.get_object()
        if transfer.status == "COMPLETED":
            return response.Response({"error": "Transfer is already completed."}, status=status.HTTP_400_BAD_REQUEST)
        if transfer.from_warehouse_id == transfer.to_warehouse_id:
            return response.Response({"error": "Source and destination warehouses must differ."}, status=status.HTTP_400_BAD_REQUEST)

        if transfer.material and transfer.batch_number:
            from apps.inventory.services import record_inventory_transaction
            from apps.materials.models import MaterialBatch

            batch = MaterialBatch.objects.select_for_update().filter(
                material=transfer.material,
                batch_number=transfer.batch_number,
                warehouse=transfer.from_warehouse,
            ).first()
            if not batch or batch.available_quantity < transfer.quantity:
                return response.Response(
                    {"error": "Insufficient available batch quantity in source warehouse."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            batch.remaining_quantity -= transfer.quantity
            batch.save(update_fields=["remaining_quantity"])

            record_inventory_transaction(
                transaction_type="TRANSFER_OUT",
                warehouse=transfer.from_warehouse,
                material=transfer.material,
                material_batch=batch,
                quantity=transfer.quantity,
                balance_after=batch.remaining_quantity,
                unit_cost=batch.unit_cost,
                reference_type="WarehouseTransfer",
                reference_id=transfer.id,
                performed_by=request.user,
            )

            dest_batch, created = MaterialBatch.objects.get_or_create(
                material=transfer.material,
                batch_number=f"{transfer.batch_number}-TR-{transfer.id}",
                defaults={
                    "lot_number": batch.lot_number,
                    "supplier": batch.supplier,
                    "expiry_date": batch.expiry_date,
                    "initial_quantity": transfer.quantity,
                    "remaining_quantity": transfer.quantity,
                    "unit_cost": batch.unit_cost,
                    "quality_status": batch.quality_status,
                    "warehouse": transfer.to_warehouse,
                },
            )
            if not created:
                dest_batch.remaining_quantity += transfer.quantity
                dest_batch.save(update_fields=["remaining_quantity"])

            record_inventory_transaction(
                transaction_type="TRANSFER_IN",
                warehouse=transfer.to_warehouse,
                material=transfer.material,
                material_batch=dest_batch,
                quantity=transfer.quantity,
                balance_after=dest_batch.remaining_quantity,
                unit_cost=dest_batch.unit_cost,
                reference_type="WarehouseTransfer",
                reference_id=transfer.id,
                performed_by=request.user,
            )

        transfer.status = "COMPLETED"
        transfer.approved_by = request.user
        transfer.completed_at = timezone.now()
        transfer.save(update_fields=["status", "approved_by", "completed_at"])

        WarehouseActivityLog.objects.create(
            warehouse=transfer.to_warehouse,
            action="TRANSFER_COMPLETED",
            reference=transfer.transfer_number,
            performed_by=request.user,
        )
        log_audit_event(
            action="STATUS_CHANGE",
            module="warehouse",
            actor=request.user,
            entity_type="WarehouseTransfer",
            entity_id=transfer.id,
            entity_repr=transfer.transfer_number,
            changes={"status": "COMPLETED"},
        )
        return response.Response(WarehouseTransferSerializer(transfer).data)


class WarehouseActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WarehouseActivityLog.objects.select_related("warehouse", "performed_by").all()
    serializer_class = WarehouseActivityLogSerializer
    permission_classes = [HasModulePermission]
    permission_required = "warehouse.view"
    filterset_fields = ["warehouse", "action"]
