import pytest

from apps.machines.models import Machine, MachineCategory


@pytest.mark.integration
def test_workflow_c_maintenance_approval_restores_machine(auth_client):
    cat = MachineCategory.objects.create(code="CNC", name="CNC")
    m = Machine.objects.create(machine_code="MCH-WFC-2", name="CNC 2", category=cat, status="OPERATIONAL")
    bd = auth_client.post(f"/api/v1/machines/{m.id}/report-breakdown/", {"description": "Belt snapped"}).data
    mwo_id = bd["maintenance_work_order_id"]

    auth_client.post(f"/api/v1/maintenance/work-orders/{mwo_id}/start/")
    m.refresh_from_db()
    assert m.status == "UNDER_MAINTENANCE"

    auth_client.post(f"/api/v1/maintenance/work-orders/{mwo_id}/submit-completion/", {"resolution_notes": "Belt replaced"})
    auth_client.post(f"/api/v1/maintenance/work-orders/{mwo_id}/approve/")
    m.refresh_from_db()
    assert m.status == "OPERATIONAL"
