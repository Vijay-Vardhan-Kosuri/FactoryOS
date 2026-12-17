from decimal import Decimal

from django.conf import settings
from django.db import models


class MaterialCategory(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Material Categories"

    def __str__(self):
        return self.name


class RawMaterial(models.Model):
    UOM_CHOICES = [
        ("KG", "Kilogram (kg)"),
        ("G", "Gram (g)"),
        ("LITER", "Liter (L)"),
        ("UNIT", "Unit / Piece"),
        ("METER", "Meter (m)"),
        ("TON", "Metric Ton"),
        ("BOX", "Box"),
        ("ROLL", "Roll"),
    ]

    sku = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    category = models.ForeignKey(
        MaterialCategory, on_delete=models.PROTECT, related_name="materials"
    )
    uom = models.CharField(max_length=16, choices=UOM_CHOICES, default="KG")
    description = models.TextField(blank=True, default="")
    specifications = models.JSONField(default=dict, blank=True)
    shelf_life_days = models.PositiveIntegerField(null=True, blank=True)
    reorder_level = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("100.000"))
    safety_stock = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("50.000"))
    min_stock = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("25.000"))
    max_stock = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("5000.000"))
    standard_cost = models.DecimalField(max_digits=14, decimal_places=4, default=Decimal("0.0000"))
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sku"]

    @property
    def total_available_stock(self) -> Decimal:
        total = Decimal("0.000")
        for batch in self.batches.filter(quality_status="PASSED", remaining_quantity__gt=0):
            total += batch.available_quantity
        return total

    @property
    def is_low_stock(self) -> bool:
        return self.total_available_stock <= self.reorder_level

    def __str__(self):
        return f"{self.sku} - {self.name}"


class MaterialBatch(models.Model):
    QUALITY_STATUS_CHOICES = [
        ("PENDING_INSPECTION", "Pending Inspection"),
        ("PASSED", "Passed"),
        ("FAILED", "Failed"),
        ("CONDITIONAL", "Conditional Approval"),
        ("QUARANTINED", "Quarantined"),
    ]

    material = models.ForeignKey(RawMaterial, on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=64, db_index=True)
    lot_number = models.CharField(max_length=64, blank=True, default="")
    supplier = models.ForeignKey(
        "suppliers.Supplier", on_delete=models.SET_NULL, null=True, blank=True, related_name="supplied_batches"
    )
    manufactured_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True, db_index=True)
    initial_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    remaining_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    reserved_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    unit_cost = models.DecimalField(max_digits=14, decimal_places=4, default=Decimal("0.0000"))
    quality_status = models.CharField(
        max_length=24, choices=QUALITY_STATUS_CHOICES, default="PENDING_INSPECTION"
    )
    warehouse = models.ForeignKey(
        "warehouse.Warehouse", on_delete=models.PROTECT, related_name="material_batches"
    )
    storage_bin = models.ForeignKey(
        "warehouse.StorageBin", on_delete=models.SET_NULL, null=True, blank=True, related_name="material_batches"
    )
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("material", "batch_number")
        ordering = ["expiry_date", "received_at"]

    @property
    def available_quantity(self) -> Decimal:
        if self.quality_status not in ("PASSED", "CONDITIONAL"):
            return Decimal("0.000")
        return max(Decimal("0.000"), self.remaining_quantity - self.reserved_quantity)

    def __str__(self):
        return f"{self.material.sku} [{self.batch_number}]"


class MaterialWastage(models.Model):
    material = models.ForeignKey(RawMaterial, on_delete=models.CASCADE, related_name="wastage_records")
    batch = models.ForeignKey(MaterialBatch, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    reason = models.CharField(max_length=255)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at"]
