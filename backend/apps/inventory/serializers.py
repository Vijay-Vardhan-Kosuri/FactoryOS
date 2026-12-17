from rest_framework import serializers

from .models import InventoryTransaction


class InventoryTransactionSerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    material_sku = serializers.CharField(source="material.sku", read_only=True, default=None)
    material_name = serializers.CharField(source="material.name", read_only=True, default=None)
    performed_by_email = serializers.CharField(source="performed_by.email", read_only=True, default="")

    class Meta:
        model = InventoryTransaction
        fields = [
            "id", "transaction_number", "transaction_type", "warehouse", "warehouse_name",
            "material", "material_sku", "material_name", "material_batch",
            "finished_product", "finished_batch", "quantity", "balance_after",
            "unit_cost", "total_value", "reference_type", "reference_id",
            "notes", "performed_by", "performed_by_email", "created_at",
        ]
        read_only_fields = fields
