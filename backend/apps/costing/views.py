from rest_framework import decorators, response, viewsets

from apps.production.models import ProductionOrder
from apps.rbac.permissions import HasModulePermission

from .models import CostCenter, ManufacturingCost
from .serializers import CostCenterSerializer, ManufacturingCostSerializer
from .services import calculate_production_order_cost


class CostCenterViewSet(viewsets.ModelViewSet):
    queryset = CostCenter.objects.select_related("department").all()
    serializer_class = CostCenterSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "costing.view",
        "POST": "costing.create",
        "PUT": "costing.update",
        "PATCH": "costing.update",
        "DELETE": "costing.delete",
    }


class ManufacturingCostViewSet(viewsets.ModelViewSet):
    queryset = ManufacturingCost.objects.select_related("production_order", "production_order__product").all()
    serializer_class = ManufacturingCostSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "costing.view",
        "POST": "costing.create",
        "PUT": "costing.update",
        "PATCH": "costing.update",
        "DELETE": "costing.delete",
    }
    filterset_fields = ["production_order"]

    @decorators.action(detail=False, methods=["post"], url_path="recalculate")
    def recalculate(self, request):
        order_id = request.data.get("production_order_id")
        order = ProductionOrder.objects.get(pk=order_id)
        cost_obj = calculate_production_order_cost(order)
        return response.Response(ManufacturingCostSerializer(cost_obj).data)
