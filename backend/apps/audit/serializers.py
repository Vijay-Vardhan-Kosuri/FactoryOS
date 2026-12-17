from rest_framework import serializers

from .models import AuditLog, SystemSetting


class AuditLogSerializer(serializers.ModelSerializer):
    integrity_valid = serializers.SerializerMethodField()

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "actor",
            "actor_email",
            "action",
            "module",
            "entity_type",
            "entity_id",
            "entity_repr",
            "changes",
            "ip_address",
            "user_agent",
            "request_path",
            "severity",
            "checksum",
            "integrity_valid",
            "created_at",
        ]
        read_only_fields = fields

    def get_integrity_valid(self, obj) -> bool:
        return obj.verify_integrity()


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value", "description", "is_sensitive", "updated_by", "updated_at"]
        read_only_fields = ["id", "updated_by", "updated_at"]
