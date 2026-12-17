from django.conf import settings
from django.db import models
from django.utils import timezone


class Permission(models.Model):
    ACTION_CHOICES = [
        ("view", "View"),
        ("create", "Create"),
        ("update", "Update"),
        ("delete", "Delete"),
        ("approve", "Approve"),
        ("export", "Export"),
        ("manage", "Manage"),
    ]

    code = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=150)
    module = models.CharField(max_length=64, db_index=True)
    action = models.CharField(max_length=32, choices=ACTION_CHOICES)
    description = models.TextField(blank=True, default="")
    is_system = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["module", "action", "code"]

    def __str__(self):
        return f"{self.code} ({self.name})"


class Role(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=64, unique=True, db_index=True)
    description = models.TextField(blank=True, default="")
    hierarchy_level = models.PositiveSmallIntegerField(
        default=5,
        help_text="1=Super Admin, 2=Factory Admin, 3=Dept Manager, 4=Supervisor, 5=Operator/Exec, 6=Auditor/ReadOnly",
    )
    is_system_role = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    department_scoped = models.BooleanField(default=False)
    permissions = models.ManyToManyField(
        Permission,
        through="RolePermission",
        related_name="roles",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["hierarchy_level", "name"]

    def __str__(self):
        return f"{self.name} (L{self.hierarchy_level})"


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="role_permissions")
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="granted_role_permissions",
    )
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("role", "permission")

    def __str__(self):
        return f"{self.role.code} -> {self.permission.code}"


class UserRole(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")
    department_scope = models.ForeignKey(
        "accounts.Department",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scoped_user_roles",
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_user_roles",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "role", "department_scope")

    def is_valid_now(self) -> bool:
        if not self.is_active or not self.role.is_active:
            return False
        if self.expires_at and self.expires_at < timezone.now():
            return False
        return True

    def __str__(self):
        return f"{self.user} -> {self.role.code}"


class RoleAssignmentHistory(models.Model):
    ACTION_CHOICES = [
        ("ASSIGNED", "Assigned"),
        ("REVOKED", "Revoked"),
        ("MODIFIED", "Modified"),
    ]

    target_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="role_history",
    )
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="assignment_history")
    action = models.CharField(max_length=16, choices=ACTION_CHOICES)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="performed_role_changes",
    )
    reason = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
