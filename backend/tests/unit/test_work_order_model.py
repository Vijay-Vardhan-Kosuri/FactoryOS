from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.production.models import BillOfMaterials, ProductionLine, ProductionOrder
from apps.work_orders.models import WorkOrder


@pytest.mark.unit
def test_work_order_creation(db, department, super_admin):
    fp = FinishedProduct.objects.create(sku="FG-01", name="Valve")
    bom = BillOfMaterials.objects.create(bom_code="BOM-01", product=fp)
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-01", product=fp, bom=bom, production_line=line,
        planned_quantity=Decimal("50"), planned_start_date=date.today(), planned_end_date=date.today() + timedelta(days=2),
    )
    wo = WorkOrder.objects.create(
        wo_number="WO-01-10", production_order=po, operation_name="Milling",
        target_quantity=Decimal("50"), supervisor=super_admin,
    )
    assert wo.status == "PENDING"
    assert str(wo) == "WO-01-10"
