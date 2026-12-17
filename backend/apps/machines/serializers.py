from rest_framework import serializers

from .models import Machine, MachineCategory, MachineDowntimeLog


class MachineCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = MachineCategory
        fields = ["id", "code", "name", "description"]


class MachineSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)
    operator_name = serializers.CharField(source="assigned_operator.full_name", read_only=True, default=None)

    class Meta:
        model = Machine
        fields = [
            "id", "machine_code", "name", "category", "category_name", "manufacturer",
            "model_number", "serial_number", "department", "department_name", "location",
            "status", "capacity_per_hour", "operating_hours", "utilization_pct",
            "hourly_operating_cost", "installation_date", "last_maintenance_date",
            "next_maintenance_date", "assigned_operator", "operator_name", "notes",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class MachineDowntimeLogSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)

    class Meta:
        model = MachineDowntimeLog
        fields = [
            "id", "machine", "machine_code", "machine_name", "reason", "description",
            "started_at", "ended_at", "duration_minutes", "reported_by", "created_at",
        ]
        read_only_fields = ["id", "reported_by", "created_at"]
