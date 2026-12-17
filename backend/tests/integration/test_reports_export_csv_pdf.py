import pytest


@pytest.mark.integration
def test_reports_export_csv_and_pdf(auth_client):
    csv_resp = auth_client.get("/api/v1/reports/supplier_performance/?export=csv")
    assert csv_resp.status_code == 200
    assert csv_resp["Content-Type"] == "text/csv"

    pdf_resp = auth_client.get("/api/v1/reports/inventory_valuation/?export=pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp["Content-Type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
