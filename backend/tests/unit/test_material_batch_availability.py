from decimal import Decimal

import pytest

from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_batch_available_quantity_respects_qc_and_reserved(db):
    mc = MaterialCategory.objects.create(code="STL", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-01", name="Steel", category=mc)
    wh = Warehouse.objects.create(code="WH-1", name="Main WH", warehouse_type="RAW_MATERIAL")

    b_pending = MaterialBatch.objects.create(
        material=mat, batch_number="B1", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("100"), quality_status="PENDING_INSPECTION", warehouse=wh,
    )
    assert b_pending.available_quantity == Decimal("0.000")

    b_passed = MaterialBatch.objects.create(
        material=mat, batch_number="B2", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("100"), reserved_quantity=Decimal("30"),
        quality_status="PASSED", warehouse=wh,
    )
    assert b_passed.available_quantity == Decimal("70")
