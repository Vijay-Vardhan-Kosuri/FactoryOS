import hashlib
import json

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import models


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ("CREATE", "Create"),
        ("UPDATE", "Update"),
        ("DELETE", "Delete / Archive"),
        ("LOGIN_SUCCESS", "Login Success"),
        ("LOGIN_FAILED", "Login Failed"),
        ("LOGOUT", "Logout"),
        ("ROLE_CHANGE", "Role Assignment Change"),
        ("PERMISSION_CHANGE", "Permission Change"),
        ("APPROVAL", "Approval"),
        ("REJECTION", "Rejection"),
        ("STATUS_CHANGE", "Status Change"),
        ("SYSTEM_CONFIG", "System Configuration"),
    ]

    SEVERITY_CHOICES = [
        ("INFO", "Info"),
        ("WARNING", "Warning"),
        ("CRITICAL", "Critical"),
    ]

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    actor_email = models.CharField(max_length=255, blank=True, default="")
    action = models.CharField(max_length=32, choices=ACTION_CHOICES, db_index=True)
    module = models.CharField(max_length=64, db_index=True)
    entity_type = models.CharField(max_length=64, blank=True, default="")
    entity_id = models.CharField(max_length=64, blank=True, default="")
    entity_repr = models.CharField(max_length=255, blank=True, default="")
    changes = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=512, blank=True, default="")
    request_path = models.CharField(max_length=255, blank=True, default="")
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default="INFO")
    checksum = models.CharField(max_length=64, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["module", "action"]),
            models.Index(fields=["entity_type", "entity_id"]),
        ]

    def _compute_checksum(self) -> str:
        payload = json.dumps(
            {
                "actor_email": self.actor_email,
                "action": self.action,
                "module": self.module,
                "entity_type": self.entity_type,
                "entity_id": str(self.entity_id),
                "changes": self.changes,
                "severity": self.severity,
            },
            sort_keys=True,
            default=str,
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def verify_integrity(self) -> bool:
        return self.checksum == self._compute_checksum()

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise PermissionDenied("AuditLog records are immutable and cannot be modified.")
        if self.actor and not self.actor_email:
            self.actor_email = getattr(self.actor, "email", "")
        self.checksum = self._compute_checksum()
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise PermissionDenied("AuditLog records cannot be deleted.")

    def __str__(self):
        return f"[{self.created_at}] {self.actor_email or 'system'} - {self.action} ({self.module})"


class SystemSetting(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.JSONField(default=dict)
    description = models.TextField(blank=True, default="")
    is_sensitive = models.BooleanField(default=False)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["key"]

    def __str__(self):
        return self.key
