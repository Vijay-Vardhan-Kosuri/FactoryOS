import pytest


@pytest.mark.api
def test_warehouse_crud_api(auth_client):
    resp = auth_client.post(
        "/api/v1/warehouse/warehouses/",
        {"code": "WH-NEW", "name": "New Storage", "warehouse_type": "GENERAL"},
    )
    assert resp.status_code == 201
    lst = auth_client.get("/api/v1/warehouse/warehouses/")
    assert lst.status_code == 200
    assert lst.data["count"] >= 1
