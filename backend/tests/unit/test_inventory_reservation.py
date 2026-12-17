from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from apps.inventory.services import reserve_material_quantity
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_reserve_material_prevents_overselling(db, super_admin):
    wh = Warehouse.objects.create(code="WH-1", name="WH1")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    batch = MaterialBatch.objects.create(
        material=mat, batch_number="B1", initial_quantity=Decimal("50"),
        remaining_quantity=Decimal("50"), quality_status="PASSED", warehouse=wh,
    )
    allocs = reserve_material_quantity(
        material=mat, required_qty=Decimal("30"), reference_type="Test", reference_id=1, performed_by=super_admin
    )
    assert len(allocs) == 1
    batch.refresh_from_db()
    assert batch.reserved_quantity == Decimal("30")
    assert batch.available_quantity == Decimal("20")

    with pytest.raises(ValidationError):
        reserve_material_quantity(
            material=mat, required_qty=Decimal("25"), reference_type="Test", reference_id=2, performed_by=super_admin
        )
