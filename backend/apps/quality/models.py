from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class QualityInspectionPlan(models.Model):
    TYPE_CHOICES = [
        ("INCOMING_MATERIAL", "Incoming Material Inspection"),
        ("IN_PROCESS", "In-Process Quality Check"),
        ("FINISHED_GOODS", "Finished Goods Inspection"),
    ]

    code = models.CharField(max_length=32, unique=True)
    name = models.CharField(max_length=140)
    inspection_type = models.CharField(max_length=24, choices=TYPE_CHOICES)
    parameters = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["code"]


class QualityInspection(models.Model):
    TYPE_CHOICES = QualityInspectionPlan.TYPE_CHOICES
    STATUS_CHOICES = [
        ("PENDING_INSPECTION", "Pending Inspection"),
        ("PASSED", "Passed"),
        ("FAILED", "Failed"),
        ("CONDITIONAL_APPROVAL", "Conditional Approval"),
        ("REWORK_REQUIRED", "Rework Required"),
    ]

    inspection_number = models.CharField(max_length=40, unique=True, db_index=True)
    plan = models.ForeignKey(
        QualityInspectionPlan, on_delete=models.SET_NULL, null=True, blank=True
    )
    inspection_type = models.CharField(max_length=24, choices=TYPE_CHOICES)
    material_batch = models.ForeignKey(
        "materials.MaterialBatch", on_delete=models.SET_NULL, null=True, blank=True, related_name="inspections"
    )
    production_order = models.ForeignKey(
        "production.ProductionOrder", on_delete=models.SET_NULL, null=True, blank=True, related_name="inspections"
    )
    finished_batch = models.ForeignKey(
        "finished_goods.FinishedGoodsBatch", on_delete=models.SET_NULL, null=True, blank=True, related_name="inspections"
    )
    inspector = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="conducted_inspections"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_inspections"
    )
    sample_size = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("10.000"))
    passed_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("0.000"))
    failed_quantity = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("0.000"))
    measurements = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="PENDING_INSPECTION", db_index=True)
    remarks = models.TextField(blank=True, default="")
    inspected_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class QualityDefect(models.Model):
    SEVERITY_CHOICES = [("MINOR", "Minor"), ("MAJOR", "Major"), ("CRITICAL", "Critical")]

    inspection = models.ForeignKey(QualityInspection, on_delete=models.CASCADE, related_name="defects")
    defect_code = models.CharField(max_length=32)
    defect_name = models.CharField(max_length=120)
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default="MINOR")
    quantity = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("1.000"))
    description = models.TextField(blank=True, default="")


class NonConformanceReport(models.Model):
    STATUS_CHOICES = [
        ("OPEN", "Open"),
        ("UNDER_INVESTIGATION", "Under Investigation"),
        ("CAPA_IMPLEMENTED", "CAPA Implemented"),
        ("CLOSED", "Closed"),
    ]

    ncr_number = models.CharField(max_length=40, unique=True)
    inspection = models.ForeignKey(
        QualityInspection, on_delete=models.SET_NULL, null=True, blank=True, related_name="ncrs"
    )
    title = models.CharField(max_length=160)
    root_cause = models.TextField(blank=True, default="")
    corrective_action = models.TextField(blank=True, default="")
    preventive_action = models.TextField(blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="OPEN")
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_ncrs"
    )
    closed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="closed_ncrs"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
