from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    NonConformanceReportViewSet,
    QualityDefectViewSet,
    QualityInspectionPlanViewSet,
    QualityInspectionViewSet,
)

router = DefaultRouter()
router.register("plans", QualityInspectionPlanViewSet, basename="quality-plans")
router.register("inspections", QualityInspectionViewSet, basename="quality-inspections")
router.register("defects", QualityDefectViewSet, basename="quality-defects")
router.register("ncrs", NonConformanceReportViewSet, basename="quality-ncrs")

urlpatterns = [
    path("", include(router.urls)),
]
