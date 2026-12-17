from decimal import Decimal

import pytest

from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_material_low_stock_flag(db):
    mc = MaterialCategory.objects.create(code="AL", name="Aluminum")
    mat = RawMaterial.objects.create(sku="RM-AL-01", name="Alum Bar", category=mc, reorder_level=Decimal("100"))
    wh = Warehouse.objects.create(code="WH-1", name="Main WH", warehouse_type="RAW_MATERIAL")
    assert mat.is_low_stock is True

    MaterialBatch.objects.create(
        material=mat, batch_number="B-AL-1", initial_quantity=Decimal("150"),
        remaining_quantity=Decimal("150"), quality_status="PASSED", warehouse=wh,
    )
    assert mat.is_low_stock is False
