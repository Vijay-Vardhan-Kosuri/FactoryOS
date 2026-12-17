from rest_framework import decorators, response, viewsets

from apps.rbac.permissions import HasModulePermission

from .models import AttendanceRecord, LeaveRequest, Shift, ShiftAssignment, ShiftHandoverReport
from .serializers import (
    AttendanceRecordSerializer,
    LeaveRequestSerializer,
    ShiftAssignmentSerializer,
    ShiftHandoverReportSerializer,
    ShiftSerializer,
)


class ShiftViewSet(viewsets.ModelViewSet):
    queryset = Shift.objects.all()
    serializer_class = ShiftSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "workforce.view",
        "POST": "workforce.create",
        "PUT": "workforce.update",
        "PATCH": "workforce.update",
        "DELETE": "workforce.delete",
    }


class ShiftAssignmentViewSet(viewsets.ModelViewSet):
    queryset = ShiftAssignment.objects.select_related("employee", "shift", "department", "machine").all()
    serializer_class = ShiftAssignmentSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "workforce.view",
        "POST": "workforce.create",
        "PUT": "workforce.update",
        "PATCH": "workforce.update",
        "DELETE": "workforce.delete",
    }
    filterset_fields = ["shift", "department", "date", "employee"]


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.select_related("employee", "shift").all()
    serializer_class = AttendanceRecordSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "workforce.view",
        "POST": "workforce.create",
        "PUT": "workforce.update",
        "PATCH": "workforce.update",
        "DELETE": "workforce.delete",
    }
    filterset_fields = ["employee", "status", "date", "shift"]


class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.select_related("employee", "approved_by").all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "workforce.view",
        "POST": "workforce.create",
        "PUT": "workforce.update",
        "PATCH": "workforce.update",
        "DELETE": "workforce.delete",
    }
    filterset_fields = ["employee", "status", "leave_type"]

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def approve(self, request, pk=None):
        self.permission_required = "workforce.approve"
        self.check_permissions(request)
        leave = self.get_object()
        leave.status = "APPROVED"
        leave.approved_by = request.user
        leave.save(update_fields=["status", "approved_by"])
        return response.Response(LeaveRequestSerializer(leave).data)

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def reject(self, request, pk=None):
        self.permission_required = "workforce.approve"
        self.check_permissions(request)
        leave = self.get_object()
        leave.status = "REJECTED"
        leave.approved_by = request.user
        leave.save(update_fields=["status", "approved_by"])
        return response.Response(LeaveRequestSerializer(leave).data)


class ShiftHandoverReportViewSet(viewsets.ModelViewSet):
    queryset = ShiftHandoverReport.objects.select_related("shift", "department", "outgoing_supervisor").all()
    serializer_class = ShiftHandoverReportSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "workforce.view",
        "POST": "workforce.create",
        "PUT": "workforce.update",
        "PATCH": "workforce.update",
        "DELETE": "workforce.delete",
    }

    def perform_create(self, serializer):
        serializer.save(outgoing_supervisor=self.request.user)
