from decimal import Decimal

import pytest

from apps.dispatch.models import DispatchItem, DispatchOrder, Transporter
from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_dispatch_order_creation(db, super_admin):
    trn = Transporter.objects.create(code="T1", name="FastFreight", contact_person="Ali", phone="123")
    fp = FinishedProduct.objects.create(sku="FG-1", name="Unit")
    wh = Warehouse.objects.create(code="WH-FG", name="FG", warehouse_type="FINISHED_GOODS")
    batch = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-B1", quantity=Decimal("20"), available_quantity=Decimal("20"),
        warehouse=wh, quality_status="PASSED",
    )
    order = DispatchOrder.objects.create(
        dispatch_number="DSP-01", customer_name="Acme Corp", customer_address="123 Ind Park",
        requested_by=super_admin, transporter=trn,
    )
    DispatchItem.objects.create(dispatch_order=order, product=fp, finished_batch=batch, quantity=Decimal("10"))
    assert order.items.count() == 1
    assert order.status == "DRAFT"
