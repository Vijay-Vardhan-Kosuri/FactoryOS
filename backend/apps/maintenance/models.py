from decimal import Decimal

from django.conf import settings
from django.db import models


class MaintenanceSchedule(models.Model):
    FREQUENCY_CHOICES = [
        ("WEEKLY", "Weekly"),
        ("MONTHLY", "Monthly"),
        ("QUARTERLY", "Quarterly"),
        ("SEMI_ANNUAL", "Semi-Annual"),
        ("ANNUAL", "Annual"),
    ]

    machine = models.ForeignKey("machines.Machine", on_delete=models.CASCADE, related_name="maintenance_schedules")
    title = models.CharField(max_length=160)
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES, default="MONTHLY")
    next_due_date = models.DateField()
    estimated_duration_hours = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("2.00"))
    checklist = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["next_due_date"]


class MaintenanceWorkOrder(models.Model):
    TYPE_CHOICES = [
        ("PREVENTIVE", "Preventive"),
        ("CORRECTIVE", "Corrective"),
        ("BREAKDOWN", "Breakdown"),
        ("CALIBRATION", "Calibration"),
    ]
    PRIORITY_CHOICES = [("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High"), ("CRITICAL", "Critical")]
    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("ASSIGNED", "Assigned"),
        ("IN_PROGRESS", "In Progress"),
        ("PENDING_APPROVAL", "Pending Verification Approval"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    wo_number = models.CharField(max_length=40, unique=True, db_index=True)
    machine = models.ForeignKey("machines.Machine", on_delete=models.CASCADE, related_name="maintenance_orders")
    schedule = models.ForeignKey(
        MaintenanceSchedule, on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders"
    )
    maintenance_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="CORRECTIVE")
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM")
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="OPEN")
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="reported_maintenance"
    )
    assigned_technician = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_maintenance"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_maintenance"
    )
    downtime_log = models.OneToOneField(
        "machines.MachineDowntimeLog", on_delete=models.SET_NULL, null=True, blank=True
    )
    spare_parts_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    labor_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    resolution_notes = models.TextField(blank=True, default="")
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        self.total_cost = self.spare_parts_cost + self.labor_cost
        super().save(*args, **kwargs)


class MaintenanceSparePartUsage(models.Model):
    work_order = models.ForeignKey(MaintenanceWorkOrder, on_delete=models.CASCADE, related_name="spare_parts")
    part_name = models.CharField(max_length=140)
    part_code = models.CharField(max_length=64, blank=True, default="")
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1.00"))
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    def save(self, *args, **kwargs):
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)
