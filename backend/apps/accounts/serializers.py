from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from apps.rbac.engine import get_user_permissions, get_user_roles

from .models import Department, User, UserActivityHistory


class DepartmentSerializer(serializers.ModelSerializer):
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, default=None)
    employee_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = [
            "id",
            "code",
            "name",
            "description",
            "cost_center_code",
            "manager",
            "manager_name",
            "employee_count",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_employee_count(self, obj) -> int:
        return obj.employees.filter(is_active=True).count()


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    password = serializers.CharField(write_only=True, required=False)
    employee_id = serializers.CharField(required=False, allow_blank=True)
    is_active = serializers.BooleanField(default=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "employee_id",
            "first_name",
            "last_name",
            "full_name",
            "phone",
            "department",
            "department_name",
            "designation",
            "employment_status",
            "shift_preference",
            "date_joined_company",
            "emergency_contact",
            "is_active",
            "is_super_admin",
            "failed_login_attempts",
            "locked_until",
            "last_login",
            "last_login_ip",
            "roles",
            "permissions",
            "password",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "failed_login_attempts",
            "locked_until",
            "last_login",
            "last_login_ip",
            "created_at",
            "updated_at",
        ]

    def get_roles(self, obj) -> list[dict]:
        return [
            {"id": r.id, "code": r.code, "name": r.name, "hierarchy_level": r.hierarchy_level}
            for r in get_user_roles(obj)
        ]

    def get_permissions(self, obj) -> list[str]:
        return sorted(get_user_permissions(obj))

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        if password:
            validate_password(password)
        user = User.objects.create_user(password=password, **validated_data)
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        if password:
            validate_password(password)
            instance.set_password(password)
        instance.save()
        return instance


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_new_password(self, value):
        validate_password(value)
        return value


class UserActivityHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserActivityHistory
        fields = ["id", "user", "action", "module", "description", "ip_address", "created_at"]
