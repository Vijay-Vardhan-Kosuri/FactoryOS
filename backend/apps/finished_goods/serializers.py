from rest_framework import serializers

from .models import FinishedGoodsBatch, FinishedProduct


class FinishedProductSerializer(serializers.ModelSerializer):
    total_available_stock = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True)

    class Meta:
        model = FinishedProduct
        fields = [
            "id", "sku", "name", "category", "uom", "description",
            "standard_selling_price", "packaging_type", "units_per_pack",
            "label_template_code", "total_available_stock", "is_active",
            "created_at", "updated_at",
        ]


class FinishedGoodsBatchSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    dispatchable_quantity = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True)

    class Meta:
        model = FinishedGoodsBatch
        fields = [
            "id", "product", "product_sku", "product_name", "batch_number",
            "production_order", "quantity", "available_quantity", "reserved_quantity",
            "dispatchable_quantity", "warehouse", "warehouse_name", "storage_bin",
            "quality_status", "manufactured_date", "expiry_date",
            "packaging_status", "label_printed", "created_at",
        ]
