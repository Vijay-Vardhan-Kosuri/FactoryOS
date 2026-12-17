import pytest


@pytest.mark.integration
def test_auditor_has_readonly_access(api_client, make_user_with_role):
    auditor = make_user_with_role("auditor")
    api_client.force_authenticate(user=auditor)

    assert api_client.get("/api/v1/audit/logs/").status_code == 200
    assert api_client.get("/api/v1/suppliers/").status_code == 200
    assert api_client.post("/api/v1/suppliers/", {"code": "X"}).status_code == 403
    assert api_client.post("/api/v1/production/orders/", {}).status_code == 403
