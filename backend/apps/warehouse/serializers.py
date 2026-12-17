from rest_framework import serializers

from .models import StorageBin, StorageRack, StorageZone, Warehouse, WarehouseActivityLog, WarehouseTransfer


class StorageBinSerializer(serializers.ModelSerializer):
    rack_code = serializers.CharField(source="rack.code", read_only=True)

    class Meta:
        model = StorageBin
        fields = ["id", "rack", "rack_code", "code", "capacity", "current_occupancy", "is_active"]


class StorageRackSerializer(serializers.ModelSerializer):
    bins_count = serializers.IntegerField(source="bins.count", read_only=True)

    class Meta:
        model = StorageRack
        fields = ["id", "zone", "code", "aisle", "levels", "bins_count"]


class StorageZoneSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)

    class Meta:
        model = StorageZone
        fields = ["id", "warehouse", "warehouse_name", "code", "name", "zone_type", "is_active"]


class WarehouseSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, default=None)
    zones_count = serializers.IntegerField(source="zones.count", read_only=True)

    class Meta:
        model = Warehouse
        fields = [
            "id", "code", "name", "warehouse_type", "address", "manager",
            "manager_name", "capacity_units", "is_active", "zones_count", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class WarehouseTransferSerializer(serializers.ModelSerializer):
    from_warehouse_name = serializers.CharField(source="from_warehouse.name", read_only=True)
    to_warehouse_name = serializers.CharField(source="to_warehouse.name", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True, default=None)

    class Meta:
        model = WarehouseTransfer
        fields = [
            "id", "transfer_number", "from_warehouse", "from_warehouse_name",
            "to_warehouse", "to_warehouse_name", "material", "material_name",
            "batch_number", "quantity", "status", "initiated_by", "approved_by",
            "notes", "created_at", "completed_at",
        ]
        read_only_fields = ["id", "initiated_by", "approved_by", "created_at", "completed_at"]


class WarehouseActivityLogSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    performed_by_email = serializers.CharField(source="performed_by.email", read_only=True, default="")

    class Meta:
        model = WarehouseActivityLog
        fields = ["id", "warehouse", "warehouse_name", "action", "reference", "performed_by_email", "details", "created_at"]
