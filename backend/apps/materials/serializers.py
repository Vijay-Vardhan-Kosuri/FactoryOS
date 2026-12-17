from rest_framework import serializers

from .models import MaterialBatch, MaterialCategory, MaterialWastage, RawMaterial


class MaterialCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MaterialCategory
        fields = ["id", "code", "name", "description"]


class MaterialBatchSerializer(serializers.ModelSerializer):
    material_sku = serializers.CharField(source="material.sku", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True, default=None)
    available_quantity = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True)

    class Meta:
        model = MaterialBatch
        fields = [
            "id", "material", "material_sku", "material_name", "batch_number", "lot_number",
            "supplier", "supplier_name", "manufactured_date", "expiry_date",
            "initial_quantity", "remaining_quantity", "reserved_quantity", "available_quantity",
            "unit_cost", "quality_status", "warehouse", "warehouse_name", "storage_bin", "received_at",
        ]
        read_only_fields = ["id", "received_at"]


class RawMaterialSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    total_available_stock = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True)
    is_low_stock = serializers.BooleanField(read_only=True)
    is_active = serializers.BooleanField(default=True)

    class Meta:
        model = RawMaterial
        fields = [
            "id", "sku", "name", "category", "category_name", "uom", "description",
            "specifications", "shelf_life_days", "reorder_level", "safety_stock",
            "min_stock", "max_stock", "standard_cost", "total_available_stock",
            "is_low_stock", "is_active", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MaterialWastageSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = MaterialWastage
        fields = ["id", "material", "material_name", "batch", "quantity", "reason", "recorded_by", "recorded_at"]
        read_only_fields = ["id", "recorded_by", "recorded_at"]
