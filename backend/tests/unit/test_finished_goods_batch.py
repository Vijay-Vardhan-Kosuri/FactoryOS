from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_finished_goods_dispatchable_quantity_respects_qc(db):
    fp = FinishedProduct.objects.create(sku="FG-10", name="Pump")
    wh = Warehouse.objects.create(code="WH-FG", name="FG WH", warehouse_type="FINISHED_GOODS")

    b_fail = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-B1", quantity=Decimal("50"),
        available_quantity=Decimal("50"), warehouse=wh, quality_status="FAILED",
    )
    assert b_fail.dispatchable_quantity == Decimal("0.000")

    b_pass = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-B2", quantity=Decimal("50"),
        available_quantity=Decimal("50"), reserved_quantity=Decimal("10"),
        warehouse=wh, quality_status="PASSED",
    )
    assert b_pass.dispatchable_quantity == Decimal("40")
    assert fp.total_available_stock == Decimal("40")
