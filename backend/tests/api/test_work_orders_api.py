from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.production.models import BillOfMaterials, ProductionLine, ProductionOrder
from apps.work_orders.models import WorkOrder


@pytest.mark.api
def test_work_order_start_pause_complete_api(auth_client, department):
    fp = FinishedProduct.objects.create(sku="FG-1", name="Valve")
    bom = BillOfMaterials.objects.create(bom_code="BOM-1", product=fp)
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-1", product=fp, bom=bom, production_line=line,
        planned_quantity=Decimal("50"), planned_start_date=date.today(), planned_end_date=date.today() + timedelta(days=2),
    )
    wo = WorkOrder.objects.create(wo_number="WO-1", production_order=po, operation_name="Drilling", target_quantity=Decimal("50"))
    assert auth_client.post(f"/api/v1/work-orders/{wo.id}/start/").data["status"] == "IN_PROGRESS"
    assert auth_client.post(f"/api/v1/work-orders/{wo.id}/pause/").data["status"] == "PAUSED"
    comp = auth_client.post(f"/api/v1/work-orders/{wo.id}/complete/", {"completed_quantity": "50"})
    assert comp.data["status"] == "COMPLETED"
