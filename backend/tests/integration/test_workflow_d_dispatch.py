from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.inventory.models import InventoryTransaction
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_workflow_d_end_to_end_dispatch(auth_client):
    wh = Warehouse.objects.create(code="WH-FG", name="FG WH", warehouse_type="FINISHED_GOODS")
    fp = FinishedProduct.objects.create(sku="FG-WFD-1", name="Valve V9", standard_selling_price=Decimal("300"))
    fb = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-BAT-D1", quantity=Decimal("100"),
        available_quantity=Decimal("100"), warehouse=wh, quality_status="PASSED",
    )
    dsp = auth_client.post(
        "/api/v1/dispatch/orders/",
        {
            "dispatch_number": "DSP-WFD-1",
            "customer_name": "Bharat Heavy Electricals",
            "customer_address": "Bhopal Plant",
            "items": [{"product": fp.id, "finished_batch": fb.id, "quantity": "30"}],
        },
        format="json",
    ).data

    assert auth_client.post(f"/api/v1/dispatch/orders/{dsp['id']}/approve/").data["status"] == "APPROVED"
    assert auth_client.post(f"/api/v1/dispatch/orders/{dsp['id']}/pick-and-pack/").data["status"] == "PACKED"
    assert auth_client.post(f"/api/v1/dispatch/orders/{dsp['id']}/complete-dispatch/").data["status"] == "DISPATCHED"
    assert auth_client.post(f"/api/v1/dispatch/orders/{dsp['id']}/confirm-delivery/").data["status"] == "DELIVERED"

    fb.refresh_from_db()
    assert fb.available_quantity == Decimal("70.000")
    assert InventoryTransaction.objects.filter(transaction_type="DISPATCH", reference_id=str(dsp["id"])).exists()
