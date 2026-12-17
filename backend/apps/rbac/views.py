from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event

from .models import Permission, Role, RoleAssignmentHistory, RolePermission, UserRole
from .permissions import HasModulePermission
from .serializers import (
    PermissionSerializer,
    RoleAssignmentHistorySerializer,
    RoleSerializer,
    UserRoleSerializer,
)


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "rbac.view",
        "POST": "rbac.create",
        "PUT": "rbac.update",
        "PATCH": "rbac.update",
        "DELETE": "rbac.delete",
    }
    filterset_fields = ["module", "action", "is_system"]
    search_fields = ["code", "name", "description"]


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "rbac.view",
        "POST": "rbac.create",
        "PUT": "rbac.update",
        "PATCH": "rbac.update",
        "DELETE": "rbac.delete",
    }
    filterset_fields = ["hierarchy_level", "is_system_role", "is_active"]
    search_fields = ["name", "code", "description"]

    def perform_create(self, serializer):
        role = serializer.save()
        log_audit_event(
            action="CREATE",
            module="rbac",
            actor=self.request.user,
            entity_type="Role",
            entity_id=role.id,
            entity_repr=role.name,
            changes={"code": role.code, "hierarchy_level": role.hierarchy_level},
        )

    def perform_update(self, serializer):
        role = serializer.save()
        log_audit_event(
            action="PERMISSION_CHANGE",
            module="rbac",
            actor=self.request.user,
            entity_type="Role",
            entity_id=role.id,
            entity_repr=role.name,
            changes={"permissions": list(role.permissions.values_list("code", flat=True))},
            severity="WARNING",
        )

    @decorators.action(detail=True, methods=["post"], url_path="set-permissions")
    def set_permissions(self, request, pk=None):
        role = self.get_object()
        perm_codes = request.data.get("permission_codes", [])
        perms = Permission.objects.filter(code__in=perm_codes)
        RolePermission.objects.filter(role=role).delete()
        for perm in perms:
            RolePermission.objects.create(role=role, permission=perm, granted_by=request.user)
        log_audit_event(
            action="PERMISSION_CHANGE",
            module="rbac",
            actor=request.user,
            entity_type="Role",
            entity_id=role.id,
            entity_repr=role.name,
            changes={"permission_codes": list(perms.values_list("code", flat=True))},
            severity="WARNING",
        )
        return response.Response(RoleSerializer(role).data, status=status.HTTP_200_OK)


class UserRoleViewSet(viewsets.ModelViewSet):
    queryset = UserRole.objects.select_related("user", "role", "department_scope").all()
    serializer_class = UserRoleSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "rbac.view",
        "POST": "rbac.manage",
        "PUT": "rbac.manage",
        "PATCH": "rbac.manage",
        "DELETE": "rbac.manage",
    }
    filterset_fields = ["user", "role", "is_active"]

    def perform_create(self, serializer):
        instance = serializer.save(assigned_by=self.request.user)
        RoleAssignmentHistory.objects.create(
            target_user=instance.user,
            role=instance.role,
            action="ASSIGNED",
            performed_by=self.request.user,
            reason=self.request.data.get("reason", "Role assigned via RBAC management"),
        )
        log_audit_event(
            action="ROLE_CHANGE",
            module="rbac",
            actor=self.request.user,
            entity_type="UserRole",
            entity_id=instance.id,
            entity_repr=f"{instance.user.email} -> {instance.role.code}",
            changes={"action": "ASSIGNED", "role": instance.role.code},
            severity="WARNING",
        )

    def perform_destroy(self, instance):
        RoleAssignmentHistory.objects.create(
            target_user=instance.user,
            role=instance.role,
            action="REVOKED",
            performed_by=self.request.user,
            reason="Role revoked via RBAC management",
        )
        log_audit_event(
            action="ROLE_CHANGE",
            module="rbac",
            actor=self.request.user,
            entity_type="UserRole",
            entity_id=instance.id,
            entity_repr=f"{instance.user.email} -> {instance.role.code}",
            changes={"action": "REVOKED", "role": instance.role.code},
            severity="WARNING",
        )
        instance.delete()


class RoleAssignmentHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RoleAssignmentHistory.objects.select_related("target_user", "role", "performed_by").all()
    serializer_class = RoleAssignmentHistorySerializer
    permission_classes = [HasModulePermission]
    permission_required = "rbac.view"
    filterset_fields = ["target_user", "role", "action"]
