from decimal import Decimal

from django.db import models


class CostCenter(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=120)
    department = models.ForeignKey(
        "accounts.Department", on_delete=models.SET_NULL, null=True, blank=True
    )
    overhead_rate_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("15.00"))
    hourly_labor_rate = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("25.00"))
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]


class ManufacturingCost(models.Model):
    production_order = models.OneToOneField(
        "production.ProductionOrder", on_delete=models.CASCADE, related_name="manufacturing_cost"
    )
    raw_material_cost = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    labor_cost = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    machine_cost = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    overhead_cost = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    wastage_cost = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    rework_cost = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    total_actual_cost = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal("0.00"))
    planned_cost = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal("0.00"))
    cost_variance = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal("0.00"))
    cost_per_unit = models.DecimalField(max_digits=14, decimal_places=4, default=Decimal("0.0000"))
    calculated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-calculated_at"]

    def save(self, *args, **kwargs):
        self.total_actual_cost = (
            self.raw_material_cost
            + self.labor_cost
            + self.machine_cost
            + self.overhead_cost
            + self.wastage_cost
            + self.rework_cost
        )
        self.cost_variance = self.total_actual_cost - self.planned_cost
        qty = self.production_order.actual_quantity or self.production_order.planned_quantity
        if qty and qty > 0:
            self.cost_per_unit = (self.total_actual_cost / qty).quantize(Decimal("0.0001"))
        super().save(*args, **kwargs)
