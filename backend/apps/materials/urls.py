from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    MaterialBatchViewSet,
    MaterialCategoryViewSet,
    MaterialWastageViewSet,
    RawMaterialViewSet,
)

router = DefaultRouter()
router.register("categories", MaterialCategoryViewSet, basename="material-categories")
router.register("raw-materials", RawMaterialViewSet, basename="raw-materials")
router.register("batches", MaterialBatchViewSet, basename="material-batches")
router.register("wastage", MaterialWastageViewSet, basename="material-wastage")

urlpatterns = [
    path("", include(router.urls)),
]
