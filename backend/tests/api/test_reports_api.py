import pytest


@pytest.mark.api
def test_reports_catalog_and_json_preview_api(auth_client):
    cat = auth_client.get("/api/v1/reports/catalog/")
    assert cat.status_code == 200
    assert len(cat.data) == 17

    rep = auth_client.get("/api/v1/reports/production_order_status/")
    assert rep.status_code == 200
    assert "headers" in rep.data
    assert "rows" in rep.data
