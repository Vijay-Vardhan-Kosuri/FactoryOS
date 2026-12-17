from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.production.models import BillOfMaterials, ProductionLine, ProductionOrder


@pytest.mark.api
def test_costing_recalculate_api(auth_client, department):
    fp = FinishedProduct.objects.create(sku="FG-1", name="Valve")
    bom = BillOfMaterials.objects.create(bom_code="BOM-1", product=fp)
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-COST-1", product=fp, bom=bom, production_line=line,
        planned_quantity=Decimal("20"), actual_quantity=Decimal("20"),
        planned_start_date=date.today(), planned_end_date=date.today() + timedelta(days=1),
    )
    resp = auth_client.post("/api/v1/costing/manufacturing-costs/recalculate/", {"production_order_id": po.id})
    assert resp.status_code == 200
    assert float(resp.data["total_actual_cost"]) > 0
