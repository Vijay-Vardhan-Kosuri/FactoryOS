import pytest

from apps.machines.models import Machine, MachineCategory, MachineDowntimeLog
from apps.maintenance.models import MaintenanceWorkOrder


@pytest.mark.integration
def test_workflow_c_breakdown_creates_mwo_and_downtime(auth_client):
    cat = MachineCategory.objects.create(code="CNC", name="CNC")
    m = Machine.objects.create(machine_code="MCH-WFC-1", name="CNC 1", category=cat, status="OPERATIONAL")
    resp = auth_client.post(f"/api/v1/machines/{m.id}/report-breakdown/", {"description": "Hydraulic pressure drop"})
    assert resp.status_code == 201
    m.refresh_from_db()
    assert m.status == "BREAKDOWN"
    assert MachineDowntimeLog.objects.filter(machine=m).exists()
    assert MaintenanceWorkOrder.objects.filter(machine=m, status="OPEN").exists()
