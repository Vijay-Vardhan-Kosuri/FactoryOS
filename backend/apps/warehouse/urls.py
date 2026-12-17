from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    StorageBinViewSet,
    StorageRackViewSet,
    StorageZoneViewSet,
    WarehouseActivityLogViewSet,
    WarehouseTransferViewSet,
    WarehouseViewSet,
)

router = DefaultRouter()
router.register("warehouses", WarehouseViewSet, basename="warehouses")
router.register("zones", StorageZoneViewSet, basename="warehouse-zones")
router.register("racks", StorageRackViewSet, basename="warehouse-racks")
router.register("bins", StorageBinViewSet, basename="warehouse-bins")
router.register("transfers", WarehouseTransferViewSet, basename="warehouse-transfers")
router.register("activity-logs", WarehouseActivityLogViewSet, basename="warehouse-activity-logs")

urlpatterns = [
    path("", include(router.urls)),
]
