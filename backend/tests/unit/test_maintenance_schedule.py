from datetime import date, timedelta

import pytest

from apps.machines.models import Machine, MachineCategory
from apps.maintenance.models import MaintenanceSchedule


@pytest.mark.unit
def test_maintenance_schedule(db):
    cat = MachineCategory.objects.create(code="INJ", name="Injection")
    m = Machine.objects.create(machine_code="MCH-03", name="Molder 1", category=cat)
    sched = MaintenanceSchedule.objects.create(
        machine=m, title="Monthly Lubrication", frequency="MONTHLY", next_due_date=date.today() + timedelta(days=30)
    )
    assert sched.is_active is True
    assert sched.frequency == "MONTHLY"
