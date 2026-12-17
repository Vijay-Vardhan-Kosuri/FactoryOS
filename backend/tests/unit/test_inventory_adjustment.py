from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from apps.inventory.services import adjust_batch_stock
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_adjust_stock_blocks_negative_inventory(db, super_admin):
    wh = Warehouse.objects.create(code="WH-1", name="WH1")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    batch = MaterialBatch.objects.create(
        material=mat, batch_number="B1", initial_quantity=Decimal("20"),
        remaining_quantity=Decimal("20"), reserved_quantity=Decimal("10"),
        quality_status="PASSED", warehouse=wh,
    )
    with pytest.raises(ValidationError):
        adjust_batch_stock(batch_id=batch.id, delta_quantity=Decimal("-15"), reason="Bad", performed_by=super_admin)

    updated = adjust_batch_stock(batch_id=batch.id, delta_quantity=Decimal("5"), reason="Found", performed_by=super_admin)
    assert updated.remaining_quantity == Decimal("25")
