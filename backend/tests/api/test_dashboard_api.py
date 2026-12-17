import pytest


@pytest.mark.api
def test_executive_dashboard_api(auth_client):
    resp = auth_client.get("/api/v1/dashboard/executive/")
    assert resp.status_code == 200
    assert "kpis" in resp.data
    assert "production_trend" in resp.data
    assert "cost_breakdown" in resp.data
