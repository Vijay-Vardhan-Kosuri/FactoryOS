from rest_framework.permissions import BasePermission

from .engine import has_any_permission, has_permission, is_super_admin


class HasModulePermission(BasePermission):
    """
    Centralized DRF permission class.
    Views can define:
      - permission_required: str or list[str]
      - permission_map: dict[str, str | list[str]] keyed by HTTP method (GET, POST, PUT, PATCH, DELETE)
    """

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False

        if is_super_admin(user):
            return True

        perm_map = getattr(view, "permission_map", None)
        required = None
        if perm_map and request.method in perm_map:
            required = perm_map[request.method]
        else:
            required = getattr(view, "permission_required", None)

        if not required:
            return True

        if isinstance(required, (list, tuple, set)):
            return has_any_permission(user, required)
        return has_permission(user, required)

    def has_object_permission(self, request, view, obj):
        if is_super_admin(request.user):
            return True
        dept_id = getattr(obj, "department_id", None)
        if dept_id is None:
            return True
        perm_map = getattr(view, "permission_map", None)
        required = perm_map.get(request.method) if perm_map else getattr(view, "permission_required", None)
        if not required:
            return True
        if isinstance(required, (list, tuple, set)):
            return has_any_permission(request.user, required, department_id=dept_id)
        return has_permission(request.user, required, department_id=dept_id)
