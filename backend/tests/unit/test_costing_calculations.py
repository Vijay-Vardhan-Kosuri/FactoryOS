from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.costing.services import calculate_production_order_cost
from apps.finished_goods.models import FinishedProduct
from apps.materials.models import MaterialCategory, RawMaterial
from apps.production.models import BillOfMaterials, BOMItem, ProductionLine, ProductionOrder


@pytest.mark.unit
def test_manufacturing_cost_calculation(db, department):
    fp = FinishedProduct.objects.create(sku="FG-01", name="Valve")
    mc = MaterialCategory.objects.create(code="M1", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-01", name="Steel", category=mc, standard_cost=Decimal("10.00"))
    bom = BillOfMaterials.objects.create(bom_code="BOM-01", product=fp)
    BOMItem.objects.create(bom=bom, material=mat, quantity_per_unit=Decimal("2.00"))
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-C1", product=fp, bom=bom, production_line=line,
        planned_quantity=Decimal("10"), actual_quantity=Decimal("10"),
        planned_start_date=date.today(), planned_end_date=date.today() + timedelta(days=1),
    )
    cost = calculate_production_order_cost(po)
    assert cost.raw_material_cost == Decimal("200.00")
    assert cost.total_actual_cost > Decimal("200.00")
    assert cost.cost_per_unit > Decimal("20.00")
