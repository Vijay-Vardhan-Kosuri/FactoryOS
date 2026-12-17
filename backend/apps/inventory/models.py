from decimal import Decimal

from django.conf import settings
from django.db import models


class InventoryTransaction(models.Model):
    TYPE_CHOICES = [
        ("STOCK_IN", "Stock In"),
        ("STOCK_OUT", "Stock Out"),
        ("ADJUSTMENT", "Stock Adjustment"),
        ("TRANSFER_IN", "Transfer In"),
        ("TRANSFER_OUT", "Transfer Out"),
        ("RESERVATION", "Material Reservation"),
        ("RELEASE_RESERVATION", "Release Reservation"),
        ("PRODUCTION_ISSUE", "Issue to Production"),
        ("PRODUCTION_RETURN", "Return from Production"),
        ("WASTAGE", "Wastage"),
        ("DISPATCH", "Finished Goods Dispatch"),
    ]

    transaction_number = models.CharField(max_length=48, unique=True, db_index=True)
    transaction_type = models.CharField(max_length=24, choices=TYPE_CHOICES, db_index=True)
    warehouse = models.ForeignKey(
        "warehouse.Warehouse", on_delete=models.PROTECT, related_name="inventory_transactions"
    )
    material = models.ForeignKey(
        "materials.RawMaterial",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="inventory_transactions",
    )
    material_batch = models.ForeignKey(
        "materials.MaterialBatch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory_transactions",
    )
    finished_product = models.ForeignKey(
        "finished_goods.FinishedProduct",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="inventory_transactions",
    )
    finished_batch = models.ForeignKey(
        "finished_goods.FinishedGoodsBatch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inventory_transactions",
    )
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    balance_after = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    unit_cost = models.DecimalField(max_digits=14, decimal_places=4, default=Decimal("0.0000"))
    total_value = models.DecimalField(max_digits=16, decimal_places=4, default=Decimal("0.0000"))
    reference_type = models.CharField(max_length=64, blank=True, default="")
    reference_id = models.CharField(max_length=64, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        self.total_value = abs(self.quantity) * self.unit_cost
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_number} ({self.transaction_type})"
