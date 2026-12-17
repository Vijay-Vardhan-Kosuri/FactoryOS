from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.production.models import BillOfMaterials, ProductionLine, ProductionOrder


@pytest.mark.unit
def test_production_order_defaults(db, department, super_admin):
    fp = FinishedProduct.objects.create(sku="FG-01", name="Valve")
    bom = BillOfMaterials.objects.create(bom_code="BOM-01", product=fp)
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-MFG-01",
        product=fp,
        bom=bom,
        production_line=line,
        planned_quantity=Decimal("100.000"),
        planned_start_date=date.today(),
        planned_end_date=date.today() + timedelta(days=3),
        created_by=super_admin,
    )
    assert po.status == "DRAFT"
    assert po.actual_quantity == Decimal("0.000")
    assert str(po) == "PO-MFG-01"
