from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.costing.services import calculate_production_order_cost
from apps.finished_goods.models import FinishedProduct
from apps.materials.models import MaterialCategory, RawMaterial
from apps.production.models import BillOfMaterials, BOMItem, ProductionLine, ProductionOrder


@pytest.mark.integration
def test_cost_variance_reflects_wastage(db, department):
    mc = MaterialCategory.objects.create(code="M1", name="Metals")
    mat = RawMaterial.objects.create(sku="RM-C1", name="Copper", category=mc, standard_cost=Decimal("50.00"))
    fp = FinishedProduct.objects.create(sku="FG-C1", name="Coil")
    bom = BillOfMaterials.objects.create(bom_code="BOM-C1", product=fp)
    BOMItem.objects.create(bom=bom, material=mat, quantity_per_unit=Decimal("2.00"))
    line = ProductionLine.objects.create(code="L1", name="L1", department=department)
    po = ProductionOrder.objects.create(
        order_number="PO-VAR-1", product=fp, bom=bom, production_line=line,
        planned_quantity=Decimal("10"), actual_quantity=Decimal("10"), wastage_quantity=Decimal("3"),
        planned_start_date=date.today(), planned_end_date=date.today() + timedelta(days=1),
    )
    cost = calculate_production_order_cost(po)
    assert cost.wastage_cost > Decimal("0.00")
    assert cost.total_actual_cost > cost.raw_material_cost
