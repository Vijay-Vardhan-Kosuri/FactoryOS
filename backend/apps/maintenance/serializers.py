from rest_framework import serializers

from .models import MaintenanceSchedule, MaintenanceSparePartUsage, MaintenanceWorkOrder


class MaintenanceScheduleSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)

    class Meta:
        model = MaintenanceSchedule
        fields = [
            "id", "machine", "machine_code", "machine_name", "title", "frequency",
            "next_due_date", "estimated_duration_hours", "checklist", "is_active", "created_at",
        ]


class MaintenanceSparePartUsageSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceSparePartUsage
        fields = ["id", "work_order", "part_name", "part_code", "quantity", "unit_cost", "total_cost"]
        read_only_fields = ["id", "total_cost"]


class MaintenanceWorkOrderSerializer(serializers.ModelSerializer):
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True)
    machine_name = serializers.CharField(source="machine.name", read_only=True)
    technician_name = serializers.CharField(source="assigned_technician.full_name", read_only=True, default=None)
    spare_parts = MaintenanceSparePartUsageSerializer(many=True, read_only=True)

    class Meta:
        model = MaintenanceWorkOrder
        fields = [
            "id", "wo_number", "machine", "machine_code", "machine_name", "schedule",
            "maintenance_type", "priority", "title", "description", "status",
            "reported_by", "assigned_technician", "technician_name", "approved_by",
            "spare_parts_cost", "labor_cost", "total_cost", "resolution_notes",
            "spare_parts", "started_at", "completed_at", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "reported_by", "approved_by", "total_cost", "created_at", "updated_at"]
