from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.quality.models import QualityInspection
from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_quality_inspection_decision_updates_batch_api(auth_client, super_admin):
    fp = FinishedProduct.objects.create(sku="FG-1", name="Valve")
    wh = Warehouse.objects.create(code="WH-FG", name="FG WH", warehouse_type="FINISHED_GOODS")
    fb = FinishedGoodsBatch.objects.create(
        product=fp, batch_number="FG-B1", quantity=Decimal("50"), available_quantity=Decimal("50"), warehouse=wh
    )
    qi = QualityInspection.objects.create(
        inspection_number="QC-API-1", inspection_type="FINISHED_GOODS", finished_batch=fb, inspector=super_admin
    )
    resp = auth_client.post(f"/api/v1/quality/inspections/{qi.id}/decide/", {"status": "PASSED"})
    assert resp.status_code == 200
    fb.refresh_from_db()
    assert fb.quality_status == "PASSED"
