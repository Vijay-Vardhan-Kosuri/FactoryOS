import pytest

from apps.accounts.models import Department
from apps.rbac.engine import has_permission
from apps.rbac.models import Role, UserRole


@pytest.mark.integration
def test_department_scoped_role_permission(db, rbac_setup, make_user_with_role):
    d1 = Department.objects.create(code="D1", name="Dept 1")
    d2 = Department.objects.create(code="D2", name="Dept 2")
    user = make_user_with_role("production_operator")
    UserRole.objects.filter(user=user).delete()
    role = Role.objects.get(code="production_supervisor")
    UserRole.objects.create(user=user, role=role, department_scope=d1)

    assert has_permission(user, "production.view", department_id=d1.id) is True
    assert has_permission(user, "production.view", department_id=d2.id) is False
