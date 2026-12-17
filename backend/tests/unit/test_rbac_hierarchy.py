import pytest

from apps.rbac.models import Role


@pytest.mark.unit
def test_role_hierarchy_levels(rbac_setup):
    sa = Role.objects.get(code="super_admin")
    fa = Role.objects.get(code="factory_admin")
    pm = Role.objects.get(code="production_manager")
    sup = Role.objects.get(code="production_supervisor")
    op = Role.objects.get(code="production_operator")
    aud = Role.objects.get(code="auditor")
    assert sa.hierarchy_level < fa.hierarchy_level < pm.hierarchy_level < sup.hierarchy_level < op.hierarchy_level < aud.hierarchy_level
