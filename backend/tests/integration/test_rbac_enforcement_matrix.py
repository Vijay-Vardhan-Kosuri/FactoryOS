import pytest


@pytest.mark.integration
def test_rbac_denies_unauthorized_endpoints(api_client, make_user_with_role):
    op = make_user_with_role("production_operator")
    api_client.force_authenticate(user=op)

    assert api_client.get("/api/v1/work-orders/").status_code == 200
    assert api_client.get("/api/v1/rbac/roles/").status_code == 403
    assert api_client.get("/api/v1/audit/logs/").status_code == 403
    assert api_client.post("/api/v1/suppliers/", {}).status_code == 403
