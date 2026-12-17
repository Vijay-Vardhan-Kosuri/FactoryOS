from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DispatchOrderViewSet, TransporterViewSet

router = DefaultRouter()
router.register("transporters", TransporterViewSet, basename="transporters")
router.register("orders", DispatchOrderViewSet, basename="dispatch-orders")

urlpatterns = [
    path("", include(router.urls)),
]
