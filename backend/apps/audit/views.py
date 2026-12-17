from rest_framework import mixins, viewsets

from apps.rbac.permissions import HasModulePermission

from .models import AuditLog, SystemSetting
from .serializers import AuditLogSerializer, SystemSettingSerializer
from .services import log_audit_event


class AuditLogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = AuditLog.objects.select_related("actor").all()
    serializer_class = AuditLogSerializer
    permission_classes = [HasModulePermission]
    permission_required = "audit.view"
    filterset_fields = ["action", "module", "severity", "actor_email"]
    search_fields = ["actor_email", "entity_type", "entity_repr", "module"]
    ordering_fields = ["created_at", "severity", "action"]


class SystemSettingViewSet(viewsets.ModelViewSet):
    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "system.view",
        "POST": "system.manage",
        "PUT": "system.manage",
        "PATCH": "system.manage",
        "DELETE": "system.manage",
    }
    search_fields = ["key", "description"]

    def perform_create(self, serializer):
        instance = serializer.save(updated_by=self.request.user)
        log_audit_event(
            action="SYSTEM_CONFIG",
            module="audit",
            actor=self.request.user,
            entity_type="SystemSetting",
            entity_id=instance.id,
            entity_repr=instance.key,
            changes={"key": instance.key, "value": instance.value},
            severity="WARNING",
        )

    def perform_update(self, serializer):
        old_val = serializer.instance.value
        instance = serializer.save(updated_by=self.request.user)
        log_audit_event(
            action="SYSTEM_CONFIG",
            module="audit",
            actor=self.request.user,
            entity_type="SystemSetting",
            entity_id=instance.id,
            entity_repr=instance.key,
            changes={"key": instance.key, "old": old_val, "new": instance.value},
            severity="WARNING",
        )
