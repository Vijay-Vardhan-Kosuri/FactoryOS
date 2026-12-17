from rest_framework import serializers

from .models import Permission, Role, RoleAssignmentHistory, RolePermission, UserRole


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "action", "description", "is_system", "created_at"]
        read_only_fields = ["id", "created_at"]


class RoleSerializer(serializers.ModelSerializer):
    permission_codes = serializers.SerializerMethodField()
    permission_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Permission.objects.all(),
        write_only=True,
        required=False,
        source="permissions",
    )
    user_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = [
            "id",
            "name",
            "code",
            "description",
            "hierarchy_level",
            "is_system_role",
            "is_active",
            "department_scoped",
            "permission_codes",
            "permission_ids",
            "user_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_system_role", "created_at", "updated_at"]

    def get_permission_codes(self, obj) -> list[str]:
        return list(obj.permissions.values_list("code", flat=True))

    def get_user_count(self, obj) -> int:
        return obj.user_roles.filter(is_active=True).count()

    def create(self, validated_data):
        perms = validated_data.pop("permissions", [])
        role = Role.objects.create(**validated_data)
        for perm in perms:
            RolePermission.objects.get_or_create(role=role, permission=perm)
        return role

    def update(self, instance, validated_data):
        perms = validated_data.pop("permissions", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        if perms is not None:
            RolePermission.objects.filter(role=instance).delete()
            for perm in perms:
                RolePermission.objects.get_or_create(role=instance, permission=perm)
        return instance


class UserRoleSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source="role.name", read_only=True)
    role_code = serializers.CharField(source="role.code", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)
    department_name = serializers.CharField(source="department_scope.name", read_only=True, default=None)

    class Meta:
        model = UserRole
        fields = [
            "id",
            "user",
            "user_email",
            "role",
            "role_name",
            "role_code",
            "department_scope",
            "department_name",
            "assigned_by",
            "assigned_at",
            "expires_at",
            "is_active",
        ]
        read_only_fields = ["id", "assigned_by", "assigned_at"]


class RoleAssignmentHistorySerializer(serializers.ModelSerializer):
    target_user_email = serializers.CharField(source="target_user.email", read_only=True)
    role_name = serializers.CharField(source="role.name", read_only=True)
    performed_by_email = serializers.CharField(source="performed_by.email", read_only=True, default="")

    class Meta:
        model = RoleAssignmentHistory
        fields = [
            "id",
            "target_user",
            "target_user_email",
            "role",
            "role_name",
            "action",
            "performed_by",
            "performed_by_email",
            "reason",
            "created_at",
        ]
