from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CostCenterViewSet, ManufacturingCostViewSet

router = DefaultRouter()
router.register("cost-centers", CostCenterViewSet, basename="cost-centers")
router.register("manufacturing-costs", ManufacturingCostViewSet, basename="manufacturing-costs")

urlpatterns = [
    path("", include(router.urls)),
]
