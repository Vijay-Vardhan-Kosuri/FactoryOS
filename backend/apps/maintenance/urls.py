from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    MaintenanceScheduleViewSet,
    MaintenanceSparePartUsageViewSet,
    MaintenanceWorkOrderViewSet,
)

router = DefaultRouter()
router.register("schedules", MaintenanceScheduleViewSet, basename="maintenance-schedules")
router.register("work-orders", MaintenanceWorkOrderViewSet, basename="maintenance-work-orders")
router.register("spare-parts", MaintenanceSparePartUsageViewSet, basename="maintenance-spare-parts")

urlpatterns = [
    path("", include(router.urls)),
]
