from rest_framework import serializers

from .models import WorkOrder, WorkOrderLog


class WorkOrderLogSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source="actor.full_name", read_only=True, default="")

    class Meta:
        model = WorkOrderLog
        fields = ["id", "work_order", "actor", "actor_name", "action", "details", "created_at"]


class WorkOrderSerializer(serializers.ModelSerializer):
    production_order_number = serializers.CharField(source="production_order.order_number", read_only=True)
    machine_code = serializers.CharField(source="machine.machine_code", read_only=True, default=None)
    operator_name = serializers.CharField(source="assigned_operator.full_name", read_only=True, default=None)
    supervisor_name = serializers.CharField(source="supervisor.full_name", read_only=True, default=None)
    logs = WorkOrderLogSerializer(many=True, read_only=True)

    class Meta:
        model = WorkOrder
        fields = [
            "id", "wo_number", "production_order", "production_order_number",
            "operation_name", "sequence", "machine", "machine_code",
            "supervisor", "supervisor_name", "assigned_operator", "operator_name",
            "target_quantity", "completed_quantity", "rejected_quantity", "status",
            "started_at", "completed_at", "notes", "logs", "created_at",
        ]
        read_only_fields = ["id", "created_at"]
