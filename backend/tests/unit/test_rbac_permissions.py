import pytest

from apps.rbac.defaults import MODULE_ACTIONS, sync_default_rbac
from apps.rbac.models import Permission


@pytest.mark.unit
def test_all_module_permissions_created(db):
    sync_default_rbac()
    expected_count = sum(len(acts) for acts in MODULE_ACTIONS.values())
    assert Permission.objects.count() == expected_count
    assert Permission.objects.filter(code="procurement.approve").exists()
    assert Permission.objects.filter(code="audit.view").exists()
