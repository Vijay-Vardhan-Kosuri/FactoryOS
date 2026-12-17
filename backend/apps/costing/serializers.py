from rest_framework import serializers

from .models import CostCenter, ManufacturingCost


class CostCenterSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = CostCenter
        fields = ["id", "code", "name", "department", "department_name", "overhead_rate_pct", "hourly_labor_rate", "is_active"]


class ManufacturingCostSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="production_order.order_number", read_only=True)
    product_name = serializers.CharField(source="production_order.product.name", read_only=True)
    planned_quantity = serializers.DecimalField(
        source="production_order.planned_quantity", max_digits=14, decimal_places=3, read_only=True
    )
    actual_quantity = serializers.DecimalField(
        source="production_order.actual_quantity", max_digits=14, decimal_places=3, read_only=True
    )

    class Meta:
        model = ManufacturingCost
        fields = [
            "id", "production_order", "order_number", "product_name",
            "planned_quantity", "actual_quantity", "raw_material_cost",
            "labor_cost", "machine_cost", "overhead_cost", "wastage_cost",
            "rework_cost", "total_actual_cost", "planned_cost",
            "cost_variance", "cost_per_unit", "calculated_at",
        ]
