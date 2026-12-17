import pytest


@pytest.mark.api
def test_rbac_permissions_list(auth_client):
    resp = auth_client.get("/api/v1/rbac/permissions/?page_size=200")
    assert resp.status_code == 200
    assert resp.data["count"] > 50
