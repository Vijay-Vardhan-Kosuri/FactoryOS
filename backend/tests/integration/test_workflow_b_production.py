from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.costing.models import ManufacturingCost
from apps.finished_goods.models import FinishedGoodsBatch, FinishedProduct
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.production.models import BillOfMaterials, BOMItem, ProductionLine
from apps.warehouse.models import Warehouse
from apps.work_orders.models import WorkOrder


@pytest.mark.integration
def test_workflow_b_end_to_end_production_execution(auth_client, department):
    wh_rm = Warehouse.objects.create(code="WH-RM", name="RM", warehouse_type="RAW_MATERIAL")
    Warehouse.objects.create(code="WH-FG", name="FG", warehouse_type="FINISHED_GOODS")
    mc = MaterialCategory.objects.create(code="M1", name="Metals")
    mat = RawMaterial.objects.create(sku="RM-B1", name="Brass", category=mc, standard_cost=Decimal("20.00"))
    batch = MaterialBatch.objects.create(
        material=mat, batch_number="BAT-B1", initial_quantity=Decimal("500"),
        remaining_quantity=Decimal("500"), unit_cost=Decimal("20.00"), quality_status="PASSED", warehouse=wh_rm,
    )
    fp = FinishedProduct.objects.create(sku="FG-B1", name="Valve V1")
    bom = BillOfMaterials.objects.create(bom_code="BOM-B1", product=fp, routing_steps=[{"sequence": 10, "operation": "Machining"}])
    BOMItem.objects.create(bom=bom, material=mat, quantity_per_unit=Decimal("2.00"), scrap_factor_pct=Decimal("0.00"))
    line = ProductionLine.objects.create(code="LINE-1", name="Line 1", department=department)

    po = auth_client.post(
        "/api/v1/production/orders/",
        {
            "order_number": "PO-WFB-1",
            "product": fp.id,
            "bom": bom.id,
            "production_line": line.id,
            "planned_quantity": "50",
            "planned_start_date": str(date.today()),
            "planned_end_date": str(date.today() + timedelta(days=3)),
        },
    ).data

    assert auth_client.post(f"/api/v1/production/orders/{po['id']}/approve/").data["status"] == "APPROVED"
    assert auth_client.post(f"/api/v1/production/orders/{po['id']}/schedule/").data["status"] == "SCHEDULED"

    avail = auth_client.get(f"/api/v1/production/orders/{po['id']}/check-availability/")
    assert avail.data["all_available"] is True

    res = auth_client.post(f"/api/v1/production/orders/{po['id']}/reserve-materials/")
    assert res.data["status"] == "MATERIALS_RESERVED"
    batch.refresh_from_db()
    assert batch.reserved_quantity == Decimal("100.000")

    start = auth_client.post(f"/api/v1/production/orders/{po['id']}/start/")
    assert start.data["status"] == "IN_PROGRESS"
    assert WorkOrder.objects.filter(production_order_id=po["id"]).exists()

    prog = auth_client.post(
        f"/api/v1/production/orders/{po['id']}/record-progress/",
        {"produced_quantity": "50", "wastage_quantity": "1"},
    )
    assert float(prog.data["actual_quantity"]) == 50.0

    qc = auth_client.post(f"/api/v1/production/orders/{po['id']}/submit-qc/")
    assert qc.data["status"] == "QUALITY_INSPECTION"
    assert FinishedGoodsBatch.objects.filter(production_order_id=po["id"]).exists()

    comp = auth_client.post(f"/api/v1/production/orders/{po['id']}/complete/")
    assert comp.data["status"] == "COMPLETED"
    assert ManufacturingCost.objects.filter(production_order_id=po["id"]).exists()
