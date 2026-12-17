from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BillOfMaterialsViewSet,
    ProductionLineViewSet,
    ProductionOrderViewSet,
    ProductionPlanViewSet,
    ProductionRecordViewSet,
)

router = DefaultRouter()
router.register("lines", ProductionLineViewSet, basename="production-lines")
router.register("boms", BillOfMaterialsViewSet, basename="production-boms")
router.register("plans", ProductionPlanViewSet, basename="production-plans")
router.register("orders", ProductionOrderViewSet, basename="production-orders")
router.register("records", ProductionRecordViewSet, basename="production-records")

urlpatterns = [
    path("", include(router.urls)),
]
