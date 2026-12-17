from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    PermissionViewSet,
    RoleAssignmentHistoryViewSet,
    RoleViewSet,
    UserRoleViewSet,
)

router = DefaultRouter()
router.register("permissions", PermissionViewSet, basename="rbac-permissions")
router.register("roles", RoleViewSet, basename="rbac-roles")
router.register("user-roles", UserRoleViewSet, basename="rbac-user-roles")
router.register("history", RoleAssignmentHistoryViewSet, basename="rbac-history")

urlpatterns = [
    path("", include(router.urls)),
]
