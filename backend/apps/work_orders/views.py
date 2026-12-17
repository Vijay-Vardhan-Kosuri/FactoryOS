from decimal import Decimal

from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.rbac.permissions import HasModulePermission

from .models import WorkOrder, WorkOrderLog
from .serializers import WorkOrderSerializer


class WorkOrderViewSet(viewsets.ModelViewSet):
    queryset = WorkOrder.objects.select_related(
        "production_order", "machine", "assigned_operator", "supervisor"
    ).prefetch_related("logs").all()
    serializer_class = WorkOrderSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "work_orders.view",
        "POST": "work_orders.create",
        "PUT": "work_orders.update",
        "PATCH": "work_orders.update",
        "DELETE": "work_orders.delete",
    }
    filterset_fields = ["status", "production_order", "machine", "assigned_operator"]
    search_fields = ["wo_number", "operation_name", "production_order__order_number"]

    @decorators.action(detail=True, methods=["post"])
    def assign(self, request, pk=None):
        wo = self.get_object()
        operator_id = request.data.get("operator_id")
        machine_id = request.data.get("machine_id")
        if operator_id:
            wo.assigned_operator_id = operator_id
        if machine_id:
            wo.machine_id = machine_id
        wo.status = "ASSIGNED"
        wo.save()
        WorkOrderLog.objects.create(
            work_order=wo, actor=request.user, action="ASSIGNED",
            details=f"Assigned to operator {wo.assigned_operator_id}",
        )
        return response.Response(WorkOrderSerializer(wo).data)

    @decorators.action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        wo = self.get_object()
        wo.status = "IN_PROGRESS"
        if not wo.started_at:
            wo.started_at = timezone.now()
        wo.save(update_fields=["status", "started_at"])
        WorkOrderLog.objects.create(work_order=wo, actor=request.user, action="STARTED", details="Work order started")
        return response.Response(WorkOrderSerializer(wo).data)

    @decorators.action(detail=True, methods=["post"])
    def pause(self, request, pk=None):
        wo = self.get_object()
        wo.status = "PAUSED"
        wo.save(update_fields=["status"])
        WorkOrderLog.objects.create(
            work_order=wo, actor=request.user, action="PAUSED",
            details=request.data.get("reason", "Paused by operator/supervisor"),
        )
        return response.Response(WorkOrderSerializer(wo).data)

    @decorators.action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        wo = self.get_object()
        completed = Decimal(str(request.data.get("completed_quantity", wo.target_quantity)))
        rejected = Decimal(str(request.data.get("rejected_quantity", "0")))
        if completed < 0 or rejected < 0:
            return response.Response({"error": "Quantities cannot be negative."}, status=status.HTTP_400_BAD_REQUEST)
        wo.completed_quantity = completed
        wo.rejected_quantity = rejected
        wo.status = "COMPLETED"
        wo.completed_at = timezone.now()
        wo.save()
        WorkOrderLog.objects.create(
            work_order=wo, actor=request.user, action="COMPLETED",
            details=f"Completed {completed}, rejected {rejected}",
        )
        return response.Response(WorkOrderSerializer(wo).data)
