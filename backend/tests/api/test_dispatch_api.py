from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_dispatch_order_create_and_approve_api(auth_client):
    fp = FinishedProduct.objects.create(sku="FG-1", name="Valve")
    wh = Warehouse.objects.create(code="WH-FG", name="FG WH", warehouse_type="FINISHED_GOODS")
    fb = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-B1", quantity=Decimal("50"), available_quantity=Decimal("50"),
        warehouse=wh, quality_status="PASSED",
    )
    resp = auth_client.post(
        "/api/v1/dispatch/orders/",
        {
            "dispatch_number": "DSP-API-1",
            "customer_name": "Tata Motors",
            "customer_address": "Pune Plant",
            "items": [{"product": fp.id, "finished_batch": fb.id, "quantity": "20"}],
        },
        format="json",
    )
    assert resp.status_code == 201
    app = auth_client.post(f"/api/v1/dispatch/orders/{resp.data['id']}/approve/")
    assert app.status_code == 200
    assert app.data["status"] == "APPROVED"
