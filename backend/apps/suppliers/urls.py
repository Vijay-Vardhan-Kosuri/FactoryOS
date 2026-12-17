from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    SupplierCategoryViewSet,
    SupplierEvaluationViewSet,
    SupplierMaterialCatalogViewSet,
    SupplierViewSet,
)

router = DefaultRouter()
router.register("categories", SupplierCategoryViewSet, basename="supplier-categories")
router.register("catalog", SupplierMaterialCatalogViewSet, basename="supplier-catalog")
router.register("evaluations", SupplierEvaluationViewSet, basename="supplier-evaluations")
router.register("", SupplierViewSet, basename="suppliers")

urlpatterns = [
    path("", include(router.urls)),
]
