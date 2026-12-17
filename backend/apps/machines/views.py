import uuid

from django.db import transaction
from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasModulePermission

from .models import Machine, MachineCategory, MachineDowntimeLog
from .serializers import MachineCategorySerializer, MachineDowntimeLogSerializer, MachineSerializer


class MachineCategoryViewSet(viewsets.ModelViewSet):
    queryset = MachineCategory.objects.all()
    serializer_class = MachineCategorySerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "machines.view",
        "POST": "machines.create",
        "PUT": "machines.update",
        "PATCH": "machines.update",
        "DELETE": "machines.delete",
    }


class MachineViewSet(viewsets.ModelViewSet):
    queryset = Machine.objects.select_related("category", "department", "assigned_operator").all()
    serializer_class = MachineSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "machines.view",
        "POST": "machines.create",
        "PUT": "machines.update",
        "PATCH": "machines.update",
        "DELETE": "machines.delete",
    }
    filterset_fields = ["category", "status", "department"]
    search_fields = ["machine_code", "name", "location", "serial_number"]

    @decorators.action(detail=True, methods=["post"], url_path="report-breakdown")
    @transaction.atomic
    def report_breakdown(self, request, pk=None):
        """
        Workflow C step 1-4: Operator reports machine breakdown,
        updates machine status to BREAKDOWN, logs downtime, and creates a corrective MaintenanceWorkOrder.
        """
        machine = self.get_object()
        description = request.data.get("description", "Machine breakdown reported from shop floor.")
        machine.status = "BREAKDOWN"
        machine.save(update_fields=["status"])

        downtime = MachineDowntimeLog.objects.create(
            machine=machine,
            reason="BREAKDOWN",
            description=description,
            started_at=timezone.now(),
            reported_by=request.user,
        )

        from apps.maintenance.models import MaintenanceWorkOrder
        mwo = MaintenanceWorkOrder.objects.create(
            wo_number=f"MWO-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:5].upper()}",
            machine=machine,
            maintenance_type="BREAKDOWN",
            priority=request.data.get("priority", "HIGH"),
            title=f"Breakdown Repair: {machine.machine_code}",
            description=description,
            status="OPEN",
            reported_by=request.user,
            downtime_log=downtime,
        )

        log_audit_event(
            action="STATUS_CHANGE",
            module="machines",
            actor=request.user,
            entity_type="Machine",
            entity_id=machine.id,
            entity_repr=machine.machine_code,
            changes={"status": "BREAKDOWN", "maintenance_wo": mwo.wo_number},
            severity="CRITICAL",
        )
        return response.Response(
            {
                "machine": MachineSerializer(machine).data,
                "maintenance_work_order_id": mwo.id,
                "maintenance_wo_number": mwo.wo_number,
            },
            status=status.HTTP_201_CREATED,
        )


class MachineDowntimeLogViewSet(viewsets.ModelViewSet):
    queryset = MachineDowntimeLog.objects.select_related("machine", "reported_by").all()
    serializer_class = MachineDowntimeLogSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "machines.view",
        "POST": "machines.update",
        "PUT": "machines.update",
        "PATCH": "machines.update",
        "DELETE": "machines.delete",
    }
    filterset_fields = ["machine", "reason"]

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)
