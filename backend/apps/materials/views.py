from rest_framework import decorators, response, viewsets

from apps.audit.services import log_audit_event
from apps.rbac.permissions import HasModulePermission

from .models import MaterialBatch, MaterialCategory, MaterialWastage, RawMaterial
from .serializers import (
    MaterialBatchSerializer,
    MaterialCategorySerializer,
    MaterialWastageSerializer,
    RawMaterialSerializer,
)


class MaterialCategoryViewSet(viewsets.ModelViewSet):
    queryset = MaterialCategory.objects.all()
    serializer_class = MaterialCategorySerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "materials.view",
        "POST": "materials.create",
        "PUT": "materials.update",
        "PATCH": "materials.update",
        "DELETE": "materials.delete",
    }
    search_fields = ["code", "name"]


class RawMaterialViewSet(viewsets.ModelViewSet):
    queryset = RawMaterial.objects.select_related("category").prefetch_related("batches").all()
    serializer_class = RawMaterialSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "materials.view",
        "POST": "materials.create",
        "PUT": "materials.update",
        "PATCH": "materials.update",
        "DELETE": "materials.delete",
    }
    filterset_fields = ["category", "uom", "is_active"]
    search_fields = ["sku", "name", "description"]

    def perform_create(self, serializer):
        obj = serializer.save()
        log_audit_event(
            action="CREATE",
            module="materials",
            actor=self.request.user,
            entity_type="RawMaterial",
            entity_id=obj.id,
            entity_repr=f"{obj.sku} - {obj.name}",
        )

    @decorators.action(detail=False, methods=["get"], url_path="low-stock")
    def low_stock(self, request):
        low = [m for m in self.get_queryset().filter(is_active=True) if m.is_low_stock]
        return response.Response(RawMaterialSerializer(low, many=True).data)


class MaterialBatchViewSet(viewsets.ModelViewSet):
    queryset = MaterialBatch.objects.select_related("material", "supplier", "warehouse", "storage_bin").all()
    serializer_class = MaterialBatchSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "materials.view",
        "POST": "materials.create",
        "PUT": "materials.update",
        "PATCH": "materials.update",
        "DELETE": "materials.delete",
    }
    filterset_fields = ["material", "quality_status", "warehouse", "supplier"]
    search_fields = ["batch_number", "lot_number", "material__sku", "material__name"]


class MaterialWastageViewSet(viewsets.ModelViewSet):
    queryset = MaterialWastage.objects.select_related("material", "batch", "recorded_by").all()
    serializer_class = MaterialWastageSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "materials.view",
        "POST": "materials.create",
        "PUT": "materials.update",
        "PATCH": "materials.update",
        "DELETE": "materials.delete",
    }

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)
