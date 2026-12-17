from decimal import Decimal

import pytest

from apps.materials.models import MaterialCategory, RawMaterial


@pytest.mark.unit
def test_raw_material_creation_and_str(db):
    mc = MaterialCategory.objects.create(code="STL", name="Steel")
    mat = RawMaterial.objects.create(
        sku="RM-STL-01",
        name="304 Stainless Rod",
        category=mc,
        uom="KG",
        reorder_level=Decimal("100.000"),
        standard_cost=Decimal("45.0000"),
    )
    assert str(mat) == "RM-STL-01 - 304 Stainless Rod"
    assert mat.total_available_stock == Decimal("0.000")
