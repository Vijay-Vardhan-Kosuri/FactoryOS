import uuid

from django.db import transaction
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasModulePermission

from .models import NonConformanceReport, QualityDefect, QualityInspection, QualityInspectionPlan
from .serializers import (
    NonConformanceReportSerializer,
    QualityDefectSerializer,
    QualityInspectionPlanSerializer,
    QualityInspectionSerializer,
)


class QualityInspectionPlanViewSet(viewsets.ModelViewSet):
    queryset = QualityInspectionPlan.objects.all()
    serializer_class = QualityInspectionPlanSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "quality.view",
        "POST": "quality.create",
        "PUT": "quality.update",
        "PATCH": "quality.update",
        "DELETE": "quality.delete",
    }


class QualityInspectionViewSet(viewsets.ModelViewSet):
    queryset = QualityInspection.objects.select_related(
        "plan", "material_batch", "production_order", "finished_batch", "inspector"
    ).prefetch_related("defects").all()
    serializer_class = QualityInspectionSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "quality.view",
        "POST": "quality.create",
        "PUT": "quality.update",
        "PATCH": "quality.update",
        "DELETE": "quality.delete",
    }
    filterset_fields = ["inspection_type", "status", "material_batch", "finished_batch", "production_order"]
    search_fields = ["inspection_number", "remarks"]

    def perform_create(self, serializer):
        serializer.save(inspector=self.request.user)

    @transaction.atomic
    def _apply_decision(self, request, inspection: QualityInspection, new_status: str):
        inspection.status = new_status
        inspection.approved_by = request.user
        if "remarks" in request.data:
            inspection.remarks = request.data["remarks"]
        if "passed_quantity" in request.data:
            inspection.passed_quantity = request.data["passed_quantity"]
        if "failed_quantity" in request.data:
            inspection.failed_quantity = request.data["failed_quantity"]
        inspection.save()

        if inspection.material_batch:
            mb = inspection.material_batch
            mb.quality_status = (
                "PASSED" if new_status == "PASSED"
                else "CONDITIONAL" if new_status == "CONDITIONAL_APPROVAL"
                else "QUARANTINED" if new_status == "FAILED"
                else "FAILED"
            )
            mb.save(update_fields=["quality_status"])

        if inspection.finished_batch:
            fb = inspection.finished_batch
            fb.quality_status = new_status
            fb.save(update_fields=["quality_status"])

        if new_status in ("FAILED", "REWORK_REQUIRED"):
            NonConformanceReport.objects.get_or_create(
                inspection=inspection,
                defaults={
                    "ncr_number": f"NCR-{uuid.uuid4().hex[:8].upper()}",
                    "title": f"Quality failure on {inspection.inspection_number}",
                    "status": "OPEN",
                },
            )

        log_audit_event(
            action="APPROVAL" if new_status == "PASSED" else "REJECTION",
            module="quality",
            actor=request.user,
            entity_type="QualityInspection",
            entity_id=inspection.id,
            entity_repr=inspection.inspection_number,
            changes={"status": new_status},
        )
        return response.Response(QualityInspectionSerializer(inspection).data)

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def decide(self, request, pk=None):
        self.permission_required = "quality.approve"
        self.check_permissions(request)
        inspection = self.get_object()
        decision = request.data.get("status", "PASSED")
        if decision not in ("PASSED", "FAILED", "CONDITIONAL_APPROVAL", "REWORK_REQUIRED"):
            return response.Response({"error": "Invalid quality decision."}, status=status.HTTP_400_BAD_REQUEST)
        return self._apply_decision(request, inspection, decision)


class QualityDefectViewSet(viewsets.ModelViewSet):
    queryset = QualityDefect.objects.select_related("inspection").all()
    serializer_class = QualityDefectSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "quality.view",
        "POST": "quality.create",
        "PUT": "quality.update",
        "PATCH": "quality.update",
        "DELETE": "quality.delete",
    }
    filterset_fields = ["inspection", "severity"]


class NonConformanceReportViewSet(viewsets.ModelViewSet):
    queryset = NonConformanceReport.objects.select_related("inspection", "assigned_to", "closed_by").all()
    serializer_class = NonConformanceReportSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "quality.view",
        "POST": "quality.create",
        "PUT": "quality.update",
        "PATCH": "quality.update",
        "DELETE": "quality.delete",
    }
    filterset_fields = ["status"]

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def close(self, request, pk=None):
        self.permission_required = "quality.approve"
        self.check_permissions(request)
        ncr = self.get_object()
        ncr.status = "CLOSED"
        ncr.closed_by = request.user
        ncr.save(update_fields=["status", "closed_by"])
        return response.Response(NonConformanceReportSerializer(ncr).data)
