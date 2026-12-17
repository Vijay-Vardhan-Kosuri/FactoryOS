from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class Shift(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=80)
    start_time = models.TimeField()
    end_time = models.TimeField()
    break_minutes = models.PositiveSmallIntegerField(default=30)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return f"{self.code} ({self.name})"


class ShiftAssignment(models.Model):
    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shift_assignments"
    )
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT, related_name="assignments")
    department = models.ForeignKey(
        "accounts.Department", on_delete=models.SET_NULL, null=True, blank=True
    )
    date = models.DateField(default=timezone.localdate, db_index=True)
    machine = models.ForeignKey(
        "machines.Machine", on_delete=models.SET_NULL, null=True, blank=True
    )
    notes = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        unique_together = ("employee", "date")
        ordering = ["-date"]


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ("PRESENT", "Present"),
        ("ABSENT", "Absent"),
        ("LATE", "Late"),
        ("HALF_DAY", "Half Day"),
        ("ON_LEAVE", "On Leave"),
    ]

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attendance_records"
    )
    date = models.DateField(default=timezone.localdate, db_index=True)
    shift = models.ForeignKey(Shift, on_delete=models.SET_NULL, null=True, blank=True)
    check_in = models.DateTimeField(null=True, blank=True)
    check_out = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="PRESENT")
    hours_worked = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("8.00"))
    overtime_hours = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        unique_together = ("employee", "date")
        ordering = ["-date"]


class LeaveRequest(models.Model):
    LEAVE_TYPE_CHOICES = [
        ("ANNUAL", "Annual Leave"),
        ("SICK", "Sick Leave"),
        ("CASUAL", "Casual Leave"),
        ("UNPAID", "Unpaid Leave"),
    ]
    STATUS_CHOICES = [("PENDING", "Pending"), ("APPROVED", "Approved"), ("REJECTED", "Rejected")]

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="leave_requests"
    )
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPE_CHOICES, default="CASUAL")
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="PENDING")
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_leaves"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ShiftHandoverReport(models.Model):
    shift = models.ForeignKey(Shift, on_delete=models.PROTECT)
    department = models.ForeignKey("accounts.Department", on_delete=models.PROTECT)
    date = models.DateField(default=timezone.localdate)
    outgoing_supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="outgoing_handovers"
    )
    incoming_supervisor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="incoming_handovers"
    )
    production_summary = models.TextField()
    pending_issues = models.TextField(blank=True, default="")
    safety_incidents = models.TextField(blank=True, default="None reported")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]
