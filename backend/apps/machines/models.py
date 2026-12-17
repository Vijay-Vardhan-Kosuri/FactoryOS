from decimal import Decimal

from django.conf import settings
from django.db import models


class MachineCategory(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Machine Categories"

    def __str__(self):
        return self.name


class Machine(models.Model):
    STATUS_CHOICES = [
        ("OPERATIONAL", "Operational"),
        ("IDLE", "Idle"),
        ("UNDER_MAINTENANCE", "Under Maintenance"),
        ("BREAKDOWN", "Breakdown"),
        ("DECOMMISSIONED", "Decommissioned"),
    ]

    machine_code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=140)
    category = models.ForeignKey(MachineCategory, on_delete=models.PROTECT, related_name="machines")
    manufacturer = models.CharField(max_length=120, blank=True, default="")
    model_number = models.CharField(max_length=80, blank=True, default="")
    serial_number = models.CharField(max_length=80, blank=True, default="")
    department = models.ForeignKey(
        "accounts.Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="machines"
    )
    location = models.CharField(max_length=120, blank=True, default="Shop Floor A")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="OPERATIONAL", db_index=True)
    capacity_per_hour = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("100.00"))
    operating_hours = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    utilization_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("78.50"))
    hourly_operating_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("45.00"))
    installation_date = models.DateField(null=True, blank=True)
    last_maintenance_date = models.DateField(null=True, blank=True)
    next_maintenance_date = models.DateField(null=True, blank=True)
    assigned_operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_machines"
    )
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["machine_code"]

    def __str__(self):
        return f"{self.machine_code} - {self.name}"


class MachineDowntimeLog(models.Model):
    REASON_CHOICES = [
        ("BREAKDOWN", "Unplanned Breakdown"),
        ("PREVENTIVE", "Preventive Maintenance"),
        ("CHANGEOVER", "Tooling / Line Changeover"),
        ("MATERIAL_SHORTAGE", "Material Shortage"),
        ("POWER_OUTAGE", "Power / Utility Outage"),
    ]

    machine = models.ForeignKey(Machine, on_delete=models.CASCADE, related_name="downtime_logs")
    reason = models.CharField(max_length=32, choices=REASON_CHOICES)
    description = models.TextField(blank=True, default="")
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-started_at"]
