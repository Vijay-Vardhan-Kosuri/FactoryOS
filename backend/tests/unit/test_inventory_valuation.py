from decimal import Decimal

import pytest

from apps.inventory.services import get_inventory_valuation
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_inventory_valuation_calculation(db):
    wh = Warehouse.objects.create(code="WH-1", name="Main WH")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    MaterialBatch.objects.create(
        material=mat, batch_number="B1", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("80"), unit_cost=Decimal("12.50"),
        quality_status="PASSED", warehouse=wh,
    )
    val = get_inventory_valuation()
    assert val["total_raw_material_value"] == 1000.0
    assert val["by_warehouse"][0]["warehouse"] == "Main WH"
