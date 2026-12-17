from decimal import Decimal

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.materials.models import MaterialCategory, RawMaterial
from apps.production.models import BillOfMaterials, BOMItem


@pytest.mark.unit
def test_bom_and_items_creation(db):
    fp = FinishedProduct.objects.create(sku="FG-01", name="Valve V1")
    mc = MaterialCategory.objects.create(code="M1", name="Metals")
    mat = RawMaterial.objects.create(sku="RM-01", name="Brass", category=mc)
    bom = BillOfMaterials.objects.create(bom_code="BOM-01", product=fp, version="1.0")
    item = BOMItem.objects.create(bom=bom, material=mat, quantity_per_unit=Decimal("2.5000"))
    assert bom.items.count() == 1
    assert item.scrap_factor_pct == Decimal("2.00")
