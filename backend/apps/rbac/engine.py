from collections.abc import Iterable

from django.db.models import Q
from django.utils import timezone

from .models import Permission, Role, UserRole


def is_super_admin(user) -> bool:
    if not user or not getattr(user, "is_authenticated", False):
        return False
    if getattr(user, "is_super_admin", False) or getattr(user, "is_superuser", False):
        return True
    return UserRole.objects.filter(
        user=user,
        role__code="super_admin",
        role__is_active=True,
        is_active=True,
    ).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=timezone.now())).exists()


def get_user_roles(user) -> list[Role]:
    if not user or not getattr(user, "is_authenticated", False):
        return []
    now = timezone.now()
    user_roles = (
        UserRole.objects.filter(user=user, is_active=True, role__is_active=True)
        .filter(Q(expires_at__isnull=True) | Q(expires_at__gte=now))
        .select_related("role")
    )
    return [ur.role for ur in user_roles]


def get_user_permissions(user) -> set[str]:
    if not user or not getattr(user, "is_authenticated", False):
        return set()
    if is_super_admin(user):
        return set(Permission.objects.values_list("code", flat=True))

    now = timezone.now()
    perms = Permission.objects.filter(
        roles__user_roles__user=user,
        roles__user_roles__is_active=True,
        roles__is_active=True,
    ).filter(
        Q(roles__user_roles__expires_at__isnull=True)
        | Q(roles__user_roles__expires_at__gte=now)
    ).values_list("code", flat=True).distinct()
    return set(perms)


def has_permission(user, perm_code: str, department_id: int | None = None) -> bool:
    if not user or not getattr(user, "is_authenticated", False) or not getattr(user, "is_active", False):
        return False
    if is_super_admin(user):
        return True

    now = timezone.now()
    qs = UserRole.objects.filter(
        user=user,
        is_active=True,
        role__is_active=True,
        role__permissions__code=perm_code,
    ).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=now))

    if department_id is not None:
        qs = qs.filter(Q(department_scope__isnull=True) | Q(department_scope_id=department_id))

    return qs.exists()


def has_any_permission(user, perm_codes: Iterable[str], department_id: int | None = None) -> bool:
    return any(has_permission(user, code, department_id=department_id) for code in perm_codes)
