from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasModulePermission

from .models import Supplier, SupplierCategory, SupplierEvaluation, SupplierMaterialCatalog
from .serializers import (
    SupplierCategorySerializer,
    SupplierEvaluationSerializer,
    SupplierMaterialCatalogSerializer,
    SupplierSerializer,
)


class SupplierCategoryViewSet(viewsets.ModelViewSet):
    queryset = SupplierCategory.objects.all()
    serializer_class = SupplierCategorySerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "suppliers.view",
        "POST": "suppliers.create",
        "PUT": "suppliers.update",
        "PATCH": "suppliers.update",
        "DELETE": "suppliers.delete",
    }
    search_fields = ["code", "name"]


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.select_related("category", "verified_by").all()
    serializer_class = SupplierSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "suppliers.view",
        "POST": "suppliers.create",
        "PUT": "suppliers.update",
        "PATCH": "suppliers.update",
        "DELETE": "suppliers.delete",
    }
    filterset_fields = ["category", "status", "is_verified", "country"]
    search_fields = ["code", "name", "contact_person", "email", "tax_id"]

    def perform_create(self, serializer):
        obj = serializer.save()
        log_audit_event(
            action="CREATE",
            module="suppliers",
            actor=self.request.user,
            entity_type="Supplier",
            entity_id=obj.id,
            entity_repr=f"{obj.code} - {obj.name}",
        )

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def verify(self, request, pk=None):
        self.permission_required = "suppliers.approve"
        self.check_permissions(request)
        supplier = self.get_object()
        supplier.is_verified = True
        supplier.status = "ACTIVE"
        supplier.verified_by = request.user
        supplier.verified_at = timezone.now()
        supplier.save(update_fields=["is_verified", "status", "verified_by", "verified_at"])
        log_audit_event(
            action="APPROVAL",
            module="suppliers",
            actor=request.user,
            entity_type="Supplier",
            entity_id=supplier.id,
            entity_repr=supplier.name,
            changes={"is_verified": True, "status": "ACTIVE"},
        )
        return response.Response(SupplierSerializer(supplier, context={"request": request}).data)

    @decorators.action(detail=True, methods=["post"])
    def evaluate(self, request, pk=None):
        supplier = self.get_object()
        payload = request.data.copy()
        payload["supplier"] = supplier.id
        serializer = SupplierEvaluationSerializer(data=payload)
        serializer.is_valid(raise_exception=True)
        evaluation = serializer.save(evaluator=request.user)
        avg = supplier.evaluations.values_list("overall_score", flat=True)
        if avg:
            supplier.rating = sum(avg) / len(avg)
            supplier.save(update_fields=["rating"])
        return response.Response(SupplierEvaluationSerializer(evaluation).data, status=status.HTTP_201_CREATED)


class SupplierMaterialCatalogViewSet(viewsets.ModelViewSet):
    queryset = SupplierMaterialCatalog.objects.select_related("supplier", "material").all()
    serializer_class = SupplierMaterialCatalogSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "suppliers.view",
        "POST": "suppliers.create",
        "PUT": "suppliers.update",
        "PATCH": "suppliers.update",
        "DELETE": "suppliers.delete",
    }
    filterset_fields = ["supplier", "material", "is_preferred"]


class SupplierEvaluationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SupplierEvaluation.objects.select_related("supplier", "evaluator").all()
    serializer_class = SupplierEvaluationSerializer
    permission_classes = [HasModulePermission]
    permission_required = "suppliers.view"
    filterset_fields = ["supplier"]
