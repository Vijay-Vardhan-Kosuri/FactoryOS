import pytest

from apps.machines.models import MachineCategory


@pytest.mark.api
def test_machines_crud_and_breakdown_api(auth_client):
    cat = MachineCategory.objects.create(code="CNC", name="CNC")
    create = auth_client.post(
        "/api/v1/machines/",
        {"machine_code": "MCH-API-1", "name": "CNC 1", "category": cat.id},
    )
    assert create.status_code == 201
    mid = create.data["id"]
    bd = auth_client.post(f"/api/v1/machines/{mid}/report-breakdown/", {"description": "Coolant leak"})
    assert bd.status_code == 201
    assert bd.data["machine"]["status"] == "BREAKDOWN"
