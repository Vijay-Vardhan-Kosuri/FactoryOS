import pytest


@pytest.mark.integration
def test_dashboard_filters_by_department_and_date(auth_client, department):
    resp = auth_client.get(
        f"/api/v1/dashboard/executive/?department_id={department.id}&date_from=2026-01-01&date_to=2026-12-31"
    )
    assert resp.status_code == 200
    assert "kpis" in resp.data
    assert "machines_by_status" in resp.data
