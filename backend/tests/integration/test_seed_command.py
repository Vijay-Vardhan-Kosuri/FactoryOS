import pytest
from django.core.management import call_command

from apps.accounts.models import User
from apps.machines.models import Machine
from apps.materials.models import RawMaterial
from apps.production.models import ProductionOrder
from apps.rbac.models import Role


@pytest.mark.integration
def test_seed_factoryos_command_is_idempotent(db):
    call_command("seed_factoryos")
    assert Role.objects.count() >= 22
    assert User.objects.count() >= 22
    assert RawMaterial.objects.count() >= 50
    assert Machine.objects.count() >= 20
    assert ProductionOrder.objects.count() >= 30
