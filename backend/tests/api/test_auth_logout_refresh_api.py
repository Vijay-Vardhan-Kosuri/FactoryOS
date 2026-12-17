import pytest


@pytest.mark.api
def test_refresh_and_logout(api_client, super_admin):
    login = api_client.post("/api/v1/auth/login/", {"email": "superadmin@test.local", "password": "TestPassword123!"})
    refresh = login.data["refresh"]
    access = login.data["access"]

    ref_resp = api_client.post("/api/v1/auth/refresh/", {"refresh": refresh})
    assert ref_resp.status_code == 200
    assert "access" in ref_resp.data

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    out = api_client.post("/api/v1/auth/logout/", {"refresh": ref_resp.data["refresh"]})
    assert out.status_code == 200
