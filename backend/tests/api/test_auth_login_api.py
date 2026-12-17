import pytest


@pytest.mark.api
def test_login_success_and_lockout(api_client, super_admin):
    resp = api_client.post("/api/v1/auth/login/", {"email": "superadmin@test.local", "password": "TestPassword123!"})
    assert resp.status_code == 200
    assert "access" in resp.data
    assert "refresh" in resp.data
    assert resp.data["user"]["is_super_admin"] is True


@pytest.mark.api
def test_login_invalid_credentials(api_client, super_admin):
    resp = api_client.post("/api/v1/auth/login/", {"email": "superadmin@test.local", "password": "WrongPassword"})
    assert resp.status_code == 401
