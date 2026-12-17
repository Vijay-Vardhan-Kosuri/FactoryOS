from decimal import Decimal

from django.conf import settings
from django.db import models


class WorkOrder(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("ASSIGNED", "Assigned"),
        ("IN_PROGRESS", "In Progress"),
        ("PAUSED", "Paused"),
        ("COMPLETED", "Completed"),
    ]

    wo_number = models.CharField(max_length=48, unique=True, db_index=True)
    production_order = models.ForeignKey(
        "production.ProductionOrder", on_delete=models.CASCADE, related_name="work_orders"
    )
    operation_name = models.CharField(max_length=120)
    sequence = models.PositiveSmallIntegerField(default=10)
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.SET_NULL, null=True, blank=True, related_name="work_orders"
    )
    supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="supervised_work_orders"
    )
    assigned_operator = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="operator_work_orders"
    )
    target_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    completed_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    rejected_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING", db_index=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["production_order", "sequence"]

    def __str__(self):
        return self.wo_number


class WorkOrderLog(models.Model):
    work_order = models.ForeignKey(WorkOrder, on_delete=models.CASCADE, related_name="logs")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=64)
    details = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
