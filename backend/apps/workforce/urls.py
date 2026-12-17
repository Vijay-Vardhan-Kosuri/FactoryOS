from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttendanceRecordViewSet,
    LeaveRequestViewSet,
    ShiftAssignmentViewSet,
    ShiftHandoverReportViewSet,
    ShiftViewSet,
)

router = DefaultRouter()
router.register("shifts", ShiftViewSet, basename="workforce-shifts")
router.register("assignments", ShiftAssignmentViewSet, basename="workforce-assignments")
router.register("attendance", AttendanceRecordViewSet, basename="workforce-attendance")
router.register("leaves", LeaveRequestViewSet, basename="workforce-leaves")
router.register("handovers", ShiftHandoverReportViewSet, basename="workforce-handovers")

urlpatterns = [
    path("", include(router.urls)),
]
