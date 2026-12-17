from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class ProductionLine(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=120)
    department = models.ForeignKey(
        "accounts.Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="production_lines"
    )
    supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    daily_capacity_units = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("500.00"))
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class BillOfMaterials(models.Model):
    bom_code = models.CharField(max_length=40, unique=True)
    product = models.ForeignKey(
        "finished_goods.FinishedProduct", on_delete=models.CASCADE, related_name="boms"
    )
    version = models.CharField(max_length=16, default="1.0")
    description = models.TextField(blank=True, default="")
    routing_steps = models.JSONField(
        default=list,
        blank=True,
        help_text="List of operation steps, e.g. [{'sequence': 10, 'operation': 'Cutting', 'std_hours': 1.5}]",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["bom_code"]

    def __str__(self):
        return f"{self.bom_code} (v{self.version})"


class BOMItem(models.Model):
    bom = models.ForeignKey(BillOfMaterials, on_delete=models.CASCADE, related_name="items")
    material = models.ForeignKey("materials.RawMaterial", on_delete=models.PROTECT)
    quantity_per_unit = models.DecimalField(max_digits=12, decimal_places=4)
    scrap_factor_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("2.00"))

    class Meta:
        unique_together = ("bom", "material")


class ProductionPlan(models.Model):
    PRIORITY_CHOICES = [("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High"), ("URGENT", "Urgent")]
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("APPROVED", "Approved"),
        ("IN_EXECUTION", "In Execution"),
        ("COMPLETED", "Completed"),
    ]

    plan_number = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    production_line = models.ForeignKey(ProductionLine, on_delete=models.PROTECT, related_name="plans")
    start_date = models.DateField()
    end_date = models.DateField()
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_plans"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_plans"
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ProductionOrder(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("APPROVED", "Approved"),
        ("SCHEDULED", "Scheduled"),
        ("MATERIALS_RESERVED", "Materials Reserved"),
        ("IN_PROGRESS", "In Progress"),
        ("QUALITY_INSPECTION", "Quality Inspection"),
        ("COMPLETED", "Completed"),
        ("CLOSED", "Closed"),
        ("ON_HOLD", "On Hold"),
        ("CANCELLED", "Cancelled"),
    ]
    PRIORITY_CHOICES = [("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High"), ("URGENT", "Urgent")]

    order_number = models.CharField(max_length=40, unique=True, db_index=True)
    plan = models.ForeignKey(
        ProductionPlan, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders"
    )
    product = models.ForeignKey(
        "finished_goods.FinishedProduct", on_delete=models.PROTECT, related_name="production_orders"
    )
    bom = models.ForeignKey(BillOfMaterials, on_delete=models.PROTECT, related_name="production_orders")
    production_line = models.ForeignKey(ProductionLine, on_delete=models.PROTECT, related_name="orders")
    planned_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    actual_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    wastage_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    planned_start_date = models.DateField()
    planned_end_date = models.DateField()
    actual_start_date = models.DateTimeField(null=True, blank=True)
    actual_end_date = models.DateTimeField(null=True, blank=True)
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="DRAFT", db_index=True)
    is_delayed = models.BooleanField(default=False)
    delay_reason = models.CharField(max_length=255, blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_prod_orders"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_prod_orders"
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.order_number


class ProductionMaterialReservation(models.Model):
    production_order = models.ForeignKey(
        ProductionOrder, on_delete=models.CASCADE, related_name="material_reservations"
    )
    material = models.ForeignKey("materials.RawMaterial", on_delete=models.PROTECT)
    batch = models.ForeignKey("materials.MaterialBatch", on_delete=models.PROTECT)
    reserved_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    consumed_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    returned_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    created_at = models.DateTimeField(auto_now_add=True)


class ProductionRecord(models.Model):
    production_order = models.ForeignKey(
        ProductionOrder, on_delete=models.CASCADE, related_name="production_records"
    )
    machine = models.ForeignKey("machines.Machine", on_delete=models.SET_NULL, null=True, blank=True)
    produced_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    wastage_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True, default="")
    recorded_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-recorded_at"]
