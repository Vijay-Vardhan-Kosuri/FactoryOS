from rest_framework import decorators, response, viewsets

from apps.rbac.permissions import HasModulePermission

from .models import FinishedGoodsBatch, FinishedProduct
from .serializers import FinishedGoodsBatchSerializer, FinishedProductSerializer


class FinishedProductViewSet(viewsets.ModelViewSet):
    queryset = FinishedProduct.objects.prefetch_related("batches").all()
    serializer_class = FinishedProductSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "finished_goods.view",
        "POST": "finished_goods.create",
        "PUT": "finished_goods.update",
        "PATCH": "finished_goods.update",
        "DELETE": "finished_goods.delete",
    }
    filterset_fields = ["category", "is_active"]
    search_fields = ["sku", "name", "description"]


class FinishedGoodsBatchViewSet(viewsets.ModelViewSet):
    queryset = FinishedGoodsBatch.objects.select_related("product", "warehouse", "production_order").all()
    serializer_class = FinishedGoodsBatchSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "finished_goods.view",
        "POST": "finished_goods.create",
        "PUT": "finished_goods.update",
        "PATCH": "finished_goods.update",
        "DELETE": "finished_goods.delete",
    }
    filterset_fields = ["product", "quality_status", "warehouse"]
    search_fields = ["batch_number", "product__sku", "product__name"]

    @decorators.action(detail=True, methods=["post"], url_path="mark-packaged")
    def mark_packaged(self, request, pk=None):
        batch = self.get_object()
        batch.packaging_status = "PACKAGED"
        batch.label_printed = True
        batch.save(update_fields=["packaging_status", "label_printed"])
        return response.Response(FinishedGoodsBatchSerializer(batch).data)
