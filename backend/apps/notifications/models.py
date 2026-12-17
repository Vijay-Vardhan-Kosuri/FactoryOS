from django.conf import settings
from django.db import models


class Notification(models.Model):
    CATEGORY_CHOICES = [
        ("LOW_STOCK", "Low Stock Alert"),
        ("PROCUREMENT", "Procurement Approval"),
        ("PRODUCTION_DELAY", "Production Delay"),
        ("MACHINE_BREAKDOWN", "Machine Breakdown"),
        ("MAINTENANCE", "Maintenance Reminder"),
        ("QUALITY_REJECTION", "Quality Rejection"),
        ("EXPIRY", "Material Expiry Alert"),
        ("DISPATCH", "Dispatch Update"),
        ("SYSTEM", "System Activity"),
    ]
    SEVERITY_CHOICES = [("INFO", "Info"), ("WARNING", "Warning"), ("CRITICAL", "Critical")]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=160)
    message = models.TextField()
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES, default="SYSTEM")
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default="INFO")
    is_read = models.BooleanField(default=False, db_index=True)
    link_url = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]


class NotificationPreference(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preference"
    )
    in_app_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    muted_categories = models.JSONField(default=list, blank=True)
