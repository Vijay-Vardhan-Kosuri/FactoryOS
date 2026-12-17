from decimal import Decimal

from django.db import models
from django.utils import timezone


class FinishedProduct(models.Model):
    sku = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    category = models.CharField(max_length=80, default="Industrial Assembly")
    uom = models.CharField(max_length=20, default="UNIT")
    description = models.TextField(blank=True, default="")
    standard_selling_price = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    packaging_type = models.CharField(max_length=64, default="Corrugated Carton")
    units_per_pack = models.PositiveIntegerField(default=10)
    label_template_code = models.CharField(max_length=40, default="LBL-STD-01")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sku"]

    @property
    def total_available_stock(self) -> Decimal:
        total = Decimal("0.000")
        for b in self.batches.filter(quality_status__in=("PASSED", "CONDITIONAL_APPROVAL"), available_quantity__gt=0):
            total += max(Decimal("0.000"), b.available_quantity - b.reserved_quantity)
        return total

    def __str__(self):
        return f"{self.sku} - {self.name}"


class FinishedGoodsBatch(models.Model):
    QUALITY_STATUS_CHOICES = [
        ("PENDING_INSPECTION", "Pending Inspection"),
        ("PASSED", "Passed"),
        ("FAILED", "Failed"),
        ("CONDITIONAL_APPROVAL", "Conditional Approval"),
        ("REWORK_REQUIRED", "Rework Required"),
    ]

    product = models.ForeignKey(FinishedProduct, on_delete=models.CASCADE, related_name="batches")
    batch_number = models.CharField(max_length=64, unique=True, db_index=True)
    production_order = models.ForeignKey(
        "production.ProductionOrder",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="finished_batches",
    )
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    available_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    reserved_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    warehouse = models.ForeignKey(
        "warehouse.Warehouse", on_delete=models.PROTECT, related_name="finished_batches"
    )
    storage_bin = models.ForeignKey(
        "warehouse.StorageBin", on_delete=models.SET_NULL, null=True, blank=True
    )
    quality_status = models.CharField(
        max_length=24, choices=QUALITY_STATUS_CHOICES, default="PENDING_INSPECTION", db_index=True
    )
    manufactured_date = models.DateField(default=timezone.localdate)
    expiry_date = models.DateField(null=True, blank=True)
    packaging_status = models.CharField(max_length=32, default="UNPACKED")
    label_printed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def dispatchable_quantity(self) -> Decimal:
        if self.quality_status not in ("PASSED", "CONDITIONAL_APPROVAL"):
            return Decimal("0.000")
        return max(Decimal("0.000"), self.available_quantity - self.reserved_quantity)

    def __str__(self):
        return f"{self.product.sku} [{self.batch_number}]"
