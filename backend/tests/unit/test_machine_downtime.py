import pytest
from django.utils import timezone

from apps.machines.models import Machine, MachineCategory, MachineDowntimeLog


@pytest.mark.unit
def test_machine_downtime_log(db, super_admin):
    cat = MachineCategory.objects.create(code="CNC", name="CNC")
    m = Machine.objects.create(machine_code="MCH-02", name="Mill 2", category=cat)
    log = MachineDowntimeLog.objects.create(
        machine=m, reason="BREAKDOWN", started_at=timezone.now(), duration_minutes=45, reported_by=super_admin
    )
    assert log.duration_minutes == 45
    assert log.reason == "BREAKDOWN"
