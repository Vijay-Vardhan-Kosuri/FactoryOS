import pytest

from apps.machines.models import Machine, MachineCategory
from apps.maintenance.models import MaintenanceWorkOrder


@pytest.mark.api
def test_maintenance_work_order_workflow_api(auth_client, super_admin):
    cat = MachineCategory.objects.create(code="CNC", name="CNC")
    m = Machine.objects.create(machine_code="MCH-1", name="Mill", category=cat, status="BREAKDOWN")
    mwo = MaintenanceWorkOrder.objects.create(wo_number="MWO-API-1", machine=m, title="Repair", reported_by=super_admin)

    assert auth_client.post(f"/api/v1/maintenance/work-orders/{mwo.id}/start/").data["status"] == "IN_PROGRESS"
    assert auth_client.post(f"/api/v1/maintenance/work-orders/{mwo.id}/submit-completion/").data["status"] == "PENDING_APPROVAL"
    app = auth_client.post(f"/api/v1/maintenance/work-orders/{mwo.id}/approve/")
    assert app.data["status"] == "COMPLETED"
    m.refresh_from_db()
    assert m.status == "OPERATIONAL"
