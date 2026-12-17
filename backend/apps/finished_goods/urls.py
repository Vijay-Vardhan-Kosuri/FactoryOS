from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FinishedGoodsBatchViewSet, FinishedProductViewSet

router = DefaultRouter()
router.register("products", FinishedProductViewSet, basename="finished-products")
router.register("batches", FinishedGoodsBatchViewSet, basename="finished-batches")

urlpatterns = [
    path("", include(router.urls)),
]
