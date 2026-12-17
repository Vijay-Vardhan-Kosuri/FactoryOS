from rest_framework import serializers

from .models import (
    BillOfMaterials,
    BOMItem,
    ProductionLine,
    ProductionMaterialReservation,
    ProductionOrder,
    ProductionPlan,
    ProductionRecord,
)


class ProductionLineSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    supervisor_name = serializers.CharField(source="supervisor.full_name", read_only=True, default=None)

    class Meta:
        model = ProductionLine
        fields = [
            "id", "code", "name", "department", "department_name",
            "supervisor", "supervisor_name", "daily_capacity_units", "is_active",
        ]


class BOMItemSerializer(serializers.ModelSerializer):
    material_sku = serializers.CharField(source="material.sku", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)
    uom = serializers.CharField(source="material.uom", read_only=True)

    class Meta:
        model = BOMItem
        fields = ["id", "material", "material_sku", "material_name", "uom", "quantity_per_unit", "scrap_factor_pct"]


class BillOfMaterialsSerializer(serializers.ModelSerializer):
    items = BOMItemSerializer(many=True, required=False)
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_sku = serializers.CharField(source="product.sku", read_only=True)

    class Meta:
        model = BillOfMaterials
        fields = [
            "id", "bom_code", "product", "product_sku", "product_name",
            "version", "description", "routing_steps", "is_active", "items", "created_at",
        ]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        bom = BillOfMaterials.objects.create(**validated_data)
        for item in items_data:
            BOMItem.objects.create(bom=bom, **item)
        return bom


class ProductionPlanSerializer(serializers.ModelSerializer):
    line_name = serializers.CharField(source="production_line.name", read_only=True)

    class Meta:
        model = ProductionPlan
        fields = [
            "id", "plan_number", "name", "production_line", "line_name",
            "start_date", "end_date", "priority", "status", "created_by",
            "approved_by", "notes", "created_at",
        ]
        read_only_fields = ["id", "created_by", "approved_by", "created_at"]


class ProductionMaterialReservationSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source="material.name", read_only=True)
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)

    class Meta:
        model = ProductionMaterialReservation
        fields = [
            "id", "material", "material_name", "batch", "batch_number",
            "reserved_quantity", "consumed_quantity", "returned_quantity", "created_at",
        ]


class ProductionRecordSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True, default=None)
    recorded_by_name = serializers.CharField(source="recorded_by.full_name", read_only=True, default="")

    class Meta:
        model = ProductionRecord
        fields = [
            "id", "production_order", "machine", "machine_code",
            "produced_quantity", "wastage_quantity", "recorded_by",
            "recorded_by_name", "notes", "recorded_at",
        ]
        read_only_fields = ["id", "recorded_by", "recorded_at"]


class ProductionOrderSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    bom_code = serializers.CharField(source="bom.bom_code", read_only=True)
    line_name = serializers.CharField(source="production_line.name", read_only=True)
    reservations = ProductionMaterialReservationSerializer(source="material_reservations", many=True, read_only=True)
    completion_pct = serializers.SerializerMethodField()

    class Meta:
        model = ProductionOrder
        fields = [
            "id", "order_number", "plan", "product", "product_sku", "product_name",
            "bom", "bom_code", "production_line", "line_name",
            "planned_quantity", "actual_quantity", "wastage_quantity", "completion_pct",
            "planned_start_date", "planned_end_date", "actual_start_date", "actual_end_date",
            "priority", "status", "is_delayed", "delay_reason", "created_by", "approved_by",
            "notes", "reservations", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_by", "approved_by", "created_at", "updated_at"]

    def get_completion_pct(self, obj) -> float:
        if not obj.planned_quantity:
            return 0.0
        return round(min(100.0, float(obj.actual_quantity / obj.planned_quantity) * 100), 1)
