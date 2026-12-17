import pytest


@pytest.mark.api
def test_departments_crud(auth_client):
    resp = auth_client.post(
        "/api/v1/auth/departments/",
        {"code": "ENG", "name": "Engineering", "cost_center_code": "CC-900"},
    )
    assert resp.status_code == 201
    lst = auth_client.get("/api/v1/auth/departments/")
    assert lst.status_code == 200
    assert lst.data["count"] >= 1
