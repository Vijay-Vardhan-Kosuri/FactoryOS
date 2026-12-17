from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from apps.inventory.services import reserve_material_quantity
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_fefo_reservation_across_multiple_batches(db, super_admin):
    wh = Warehouse.objects.create(code="WH-1", name="WH1")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-FEFO", name="Resin", category=mc)
    b1 = MaterialBatch.objects.create(
        material=mat, batch_number="B1", initial_quantity=Decimal("30"),
        remaining_quantity=Decimal("30"), quality_status="PASSED", warehouse=wh,
    )
    b2 = MaterialBatch.objects.create(
        material=mat, batch_number="B2", initial_quantity=Decimal("40"),
        remaining_quantity=Decimal("40"), quality_status="PASSED", warehouse=wh,
    )
    allocs = reserve_material_quantity(
        material=mat, required_qty=Decimal("50"), reference_type="PO", reference_id=1, performed_by=super_admin
    )
    assert len(allocs) == 2
    b1.refresh_from_db()
    b2.refresh_from_db()
    assert b1.reserved_quantity == Decimal("30")
    assert b2.reserved_quantity == Decimal("20")
    assert mat.total_available_stock == Decimal("20")

    with pytest.raises(ValidationError):
        reserve_material_quantity(
            material=mat, required_qty=Decimal("21"), reference_type="PO", reference_id=2, performed_by=super_admin
        )
