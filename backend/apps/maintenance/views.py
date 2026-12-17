from django.db import transaction
from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasModulePermission

from .models import MaintenanceSchedule, MaintenanceSparePartUsage, MaintenanceWorkOrder
from .serializers import (
    MaintenanceScheduleSerializer,
    MaintenanceSparePartUsageSerializer,
    MaintenanceWorkOrderSerializer,
)


class MaintenanceScheduleViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceSchedule.objects.select_related("machine").all()
    serializer_class = MaintenanceScheduleSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "maintenance.view",
        "POST": "maintenance.create",
        "PUT": "maintenance.update",
        "PATCH": "maintenance.update",
        "DELETE": "maintenance.delete",
    }
    filterset_fields = ["machine", "frequency", "is_active"]


class MaintenanceWorkOrderViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceWorkOrder.objects.select_related(
        "machine", "assigned_technician", "reported_by", "approved_by"
    ).prefetch_related("spare_parts").all()
    serializer_class = MaintenanceWorkOrderSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "maintenance.view",
        "POST": "maintenance.create",
        "PUT": "maintenance.update",
        "PATCH": "maintenance.update",
        "DELETE": "maintenance.delete",
    }
    filterset_fields = ["status", "maintenance_type", "priority", "machine", "assigned_technician"]
    search_fields = ["wo_number", "title", "machine__machine_code", "machine__name"]

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)

    @decorators.action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        mwo = self.get_object()
        tech_id = request.data.get("technician_id")
        if not tech_id:
            return response.Response({"error": "technician_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        mwo.assigned_technician_id = tech_id
        mwo.status = "ASSIGNED"
        mwo.save(update_fields=["assigned_technician", "status"])
        return response.Response(MaintenanceWorkOrderSerializer(mwo).data)

    @decorators.action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        mwo = self.get_object()
        mwo.status = "IN_PROGRESS"
        mwo.started_at = timezone.now()
        mwo.machine.status = "UNDER_MAINTENANCE"
        mwo.machine.save(update_fields=["status"])
        mwo.save(update_fields=["status", "started_at"])
        return response.Response(MaintenanceWorkOrderSerializer(mwo).data)

    @decorators.action(detail=True, methods=["post"], url_path="submit-completion")
    def submit_completion(self, request, pk=None):
        mwo = self.get_object()
        mwo.resolution_notes = request.data.get("resolution_notes", mwo.resolution_notes)
        if "labor_cost" in request.data:
            mwo.labor_cost = request.data["labor_cost"]
        mwo.status = "PENDING_APPROVAL"
        mwo.save()
        return response.Response(MaintenanceWorkOrderSerializer(mwo).data)

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    @transaction.atomic
    def approve(self, request, pk=None):
        """
        Workflow C step 9-10: Maintenance manager approves repair, closes downtime log,
        and sets Machine back to OPERATIONAL.
        """
        self.permission_required = "maintenance.approve"
        self.check_permissions(request)
        mwo = self.get_object()
        mwo.status = "COMPLETED"
        mwo.approved_by = request.user
        mwo.completed_at = timezone.now()
        mwo.save()

        machine = mwo.machine
        machine.status = "OPERATIONAL"
        machine.last_maintenance_date = timezone.localdate()
        machine.save(update_fields=["status", "last_maintenance_date"])

        if mwo.downtime_log and not mwo.downtime_log.ended_at:
            dl = mwo.downtime_log
            dl.ended_at = timezone.now()
            dl.duration_minutes = max(1, int((dl.ended_at - dl.started_at).total_seconds() // 60))
            dl.save(update_fields=["ended_at", "duration_minutes"])

        log_audit_event(
            action="APPROVAL",
            module="maintenance",
            actor=request.user,
            entity_type="MaintenanceWorkOrder",
            entity_id=mwo.id,
            entity_repr=mwo.wo_number,
            changes={"machine_status": "OPERATIONAL"},
        )
        return response.Response(MaintenanceWorkOrderSerializer(mwo).data)


class MaintenanceSparePartUsageViewSet(viewsets.ModelViewSet):
    queryset = MaintenanceSparePartUsage.objects.select_related("work_order").all()
    serializer_class = MaintenanceSparePartUsageSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "maintenance.view",
        "POST": "maintenance.update",
        "PUT": "maintenance.update",
        "PATCH": "maintenance.update",
        "DELETE": "maintenance.delete",
    }

    def perform_create(self, serializer):
        usage = serializer.save()
        wo = usage.work_order
        wo.spare_parts_cost = sum(p.total_cost for p in wo.spare_parts.all())
        wo.save()
