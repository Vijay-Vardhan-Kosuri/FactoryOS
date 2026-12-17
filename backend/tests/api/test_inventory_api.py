import pytest


@pytest.mark.api
def test_inventory_transactions_and_valuation_api(auth_client):
    txs = auth_client.get("/api/v1/inventory/transactions/")
    assert txs.status_code == 200
    val = auth_client.get("/api/v1/inventory/transactions/valuation/")
    assert val.status_code == 200
    assert "total_raw_material_value" in val.data
