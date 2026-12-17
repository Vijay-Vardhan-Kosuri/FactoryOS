from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import MachineCategoryViewSet, MachineDowntimeLogViewSet, MachineViewSet

router = DefaultRouter()
router.register("categories", MachineCategoryViewSet, basename="machine-categories")
router.register("downtime-logs", MachineDowntimeLogViewSet, basename="machine-downtime")
router.register("", MachineViewSet, basename="machines")

urlpatterns = [
    path("", include(router.urls)),
]
