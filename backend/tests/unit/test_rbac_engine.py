import pytest

from apps.rbac.engine import get_user_permissions, has_permission, is_super_admin


@pytest.mark.unit
def test_super_admin_has_all_permissions(super_admin):
    assert is_super_admin(super_admin) is True
    assert has_permission(super_admin, "rbac.delete") is True
    assert has_permission(super_admin, "audit.view") is True


@pytest.mark.unit
def test_operator_has_limited_permissions(make_user_with_role):
    op = make_user_with_role("production_operator")
    assert is_super_admin(op) is False
    assert has_permission(op, "work_orders.view") is True
    assert has_permission(op, "rbac.manage") is False
    assert "work_orders.view" in get_user_permissions(op)
