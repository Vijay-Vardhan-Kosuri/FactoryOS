import pytest


@pytest.mark.api
def test_rbac_roles_list_and_create(auth_client):
    lst = auth_client.get("/api/v1/rbac/roles/?page_size=50")
    assert lst.status_code == 200
    assert lst.data["count"] >= 22

    create = auth_client.post(
        "/api/v1/rbac/roles/",
        {"name": "Shift Lead", "code": "shift_lead", "hierarchy_level": 4},
    )
    assert create.status_code == 201
