import pytest

from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_finished_goods_and_mark_packaged_api(auth_client):
    wh = Warehouse.objects.create(code="WH-FG", name="FG WH", warehouse_type="FINISHED_GOODS")
    prod = auth_client.post("/api/v1/finished-goods/products/", {"sku": "FG-API-1", "name": "Gearbox"})
    assert prod.status_code == 201
    batch = auth_client.post(
        "/api/v1/finished-goods/batches/",
        {
            "product": prod.data["id"],
            "batch_number": "FG-BAT-API-1",
            "quantity": "100",
            "available_quantity": "100",
            "warehouse": wh.id,
        },
    )
    assert batch.status_code == 201
    pkg = auth_client.post(f"/api/v1/finished-goods/batches/{batch.data['id']}/mark-packaged/")
    assert pkg.data["packaging_status"] == "PACKAGED"
    assert pkg.data["label_printed"] is True
