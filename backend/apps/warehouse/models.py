from django.conf import settings
from django.db import models


class Warehouse(models.Model):
    TYPE_CHOICES = [
        ("RAW_MATERIAL", "Raw Material Warehouse"),
        ("FINISHED_GOODS", "Finished Goods Warehouse"),
        ("QUARANTINE", "Quarantine Warehouse"),
        ("GENERAL", "General Purpose"),
    ]

    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=120)
    warehouse_type = models.CharField(max_length=24, choices=TYPE_CHOICES, default="GENERAL")
    address = models.TextField(blank=True, default="")
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_warehouses",
    )
    capacity_units = models.DecimalField(max_digits=14, decimal_places=2, default=10000)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class StorageZone(models.Model):
    ZONE_TYPE_CHOICES = [
        ("AMBIENT", "Ambient"),
        ("COLD", "Cold Storage"),
        ("HAZMAT", "Hazardous Materials"),
        ("HIGH_BAY", "High Bay"),
        ("QUARANTINE", "Quarantine"),
    ]

    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="zones")
    code = models.CharField(max_length=24)
    name = models.CharField(max_length=100)
    zone_type = models.CharField(max_length=24, choices=ZONE_TYPE_CHOICES, default="AMBIENT")
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("warehouse", "code")
        ordering = ["warehouse", "code"]

    def __str__(self):
        return f"{self.warehouse.code}/{self.code}"


class StorageRack(models.Model):
    zone = models.ForeignKey(StorageZone, on_delete=models.CASCADE, related_name="racks")
    code = models.CharField(max_length=24)
    aisle = models.CharField(max_length=24, blank=True, default="A1")
    levels = models.PositiveSmallIntegerField(default=4)

    class Meta:
        unique_together = ("zone", "code")
        ordering = ["zone", "code"]

    def __str__(self):
        return f"{self.zone}/{self.code}"


class StorageBin(models.Model):
    rack = models.ForeignKey(StorageRack, on_delete=models.CASCADE, related_name="bins")
    code = models.CharField(max_length=24)
    capacity = models.DecimalField(max_digits=12, decimal_places=2, default=1000)
    current_occupancy = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("rack", "code")
        ordering = ["rack", "code"]

    def __str__(self):
        return f"{self.rack}/{self.code}"


class WarehouseTransfer(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("IN_TRANSIT", "In Transit"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    transfer_number = models.CharField(max_length=40, unique=True)
    from_warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="outgoing_transfers"
    )
    to_warehouse = models.ForeignKey(
        Warehouse, on_delete=models.PROTECT, related_name="incoming_transfers"
    )
    material = models.ForeignKey(
        "materials.RawMaterial", on_delete=models.PROTECT, null=True, blank=True
    )
    batch_number = models.CharField(max_length=64, blank=True, default="")
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    initiated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="initiated_transfers"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_transfers"
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]


class WarehouseActivityLog(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE, related_name="activity_logs")
    action = models.CharField(max_length=64)
    reference = models.CharField(max_length=100, blank=True, default="")
    performed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
