import pytest

from apps.machines.models import Machine, MachineCategory


@pytest.mark.unit
def test_machine_creation_and_statuses(db, department):
    cat = MachineCategory.objects.create(code="CNC", name="CNC Mill")
    m = Machine.objects.create(
        machine_code="MCH-01", name="Haas VF-2", category=cat, department=department
    )
    assert m.status == "OPERATIONAL"
    assert str(m) == "MCH-01 - Haas VF-2"
