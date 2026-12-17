from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_workflow_d_blocks_failed_qc_batch_from_dispatch(auth_client):
    wh = Warehouse.objects.create(code="WH-FG", name="FG WH", warehouse_type="FINISHED_GOODS")
    fp = FinishedProduct.objects.create(sku="FG-FAIL", name="Defective Valve")
    fb = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-BAT-FAIL", quantity=Decimal("50"),
        available_quantity=Decimal("50"), warehouse=wh, quality_status="FAILED",
    )
    dsp = auth_client.post(
        "/api/v1/dispatch/orders/",
        {
            "dispatch_number": "DSP-FAIL-1",
            "customer_name": "Customer",
            "customer_address": "Address",
            "items": [{"product": fp.id, "finished_batch": fb.id, "quantity": "10"}],
        },
        format="json",
    ).data
    app = auth_client.post(f"/api/v1/dispatch/orders/{dsp['id']}/approve/")
    assert app.status_code == 400
    assert "cannot be dispatched" in app.data["error"]
