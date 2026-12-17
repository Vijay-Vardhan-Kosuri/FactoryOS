from rest_framework import serializers

from .models import AttendanceRecord, LeaveRequest, Shift, ShiftAssignment, ShiftHandoverReport


class ShiftSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shift
        fields = ["id", "code", "name", "start_time", "end_time", "break_minutes", "is_active"]


class ShiftAssignmentSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    shift_name = serializers.CharField(source="shift.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default=None)

    class Meta:
        model = ShiftAssignment
        fields = [
            "id", "employee", "employee_name", "shift", "shift_name",
            "department", "department_name", "date", "machine", "notes",
        ]


class AttendanceRecordSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    employee_id_code = serializers.CharField(source="employee.employee_id", read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = [
            "id", "employee", "employee_name", "employee_id_code", "date", "shift",
            "check_in", "check_out", "status", "hours_worked", "overtime_hours", "notes",
        ]


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)

    class Meta:
        model = LeaveRequest
        fields = [
            "id", "employee", "employee_name", "leave_type", "start_date",
            "end_date", "reason", "status", "approved_by", "created_at",
        ]
        read_only_fields = ["id", "approved_by", "created_at"]


class ShiftHandoverReportSerializer(serializers.ModelSerializer):
    shift_name = serializers.CharField(source="shift.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = ShiftHandoverReport
        fields = [
            "id", "shift", "shift_name", "department", "department_name", "date",
            "outgoing_supervisor", "incoming_supervisor", "production_summary",
            "pending_issues", "safety_incidents", "created_at",
        ]
        read_only_fields = ["id", "outgoing_supervisor", "created_at"]
