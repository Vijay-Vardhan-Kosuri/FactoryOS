import pytest

from apps.rbac.defaults import INITIAL_ROLES, sync_default_rbac
from apps.rbac.models import Role


@pytest.mark.unit
def test_all_22_initial_roles_seeded(db):
    sync_default_rbac()
    assert Role.objects.count() >= 22
    for code, name, level, _ in INITIAL_ROLES:
        role = Role.objects.get(code=code)
        assert role.name == name
        assert role.hierarchy_level == level
