from datetime import date, timedelta

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.materials.models import MaterialCategory, RawMaterial
from apps.production.models import BillOfMaterials, BOMItem, ProductionLine, ProductionOrder


@pytest.mark.integration
def test_production_material_shortage_blocks_reservation(auth_client, department):
    mc = MaterialCategory.objects.create(code="M1", name="Metals")
    mat = RawMaterial.objects.create(sku="RM-SHORT", name="Rare Alloy", category=mc)
    fp = FinishedProduct.objects.create(sku="FG-S1", name="Sensor")
    bom = BillOfMaterials.objects.create(bom_code="BOM-S1", product=fp)
    BOMItem.objects.create(bom=bom, material=mat, quantity_per_unit=5)
    line = ProductionLine.objects.create(code="L1", name="L1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-SHORT", product=fp, bom=bom, production_line=line,
        planned_quantity=100, planned_start_date=date.today(), planned_end_date=date.today() + timedelta(days=2),
        status="APPROVED",
    )
    resp = auth_client.post(f"/api/v1/production/orders/{po.id}/reserve-materials/")
    assert resp.status_code == 400
    assert "Insufficient available stock" in resp.data["error"]
