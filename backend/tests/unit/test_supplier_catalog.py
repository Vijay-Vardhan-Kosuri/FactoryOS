from decimal import Decimal

import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.suppliers.models import Supplier, SupplierCategory, SupplierMaterialCatalog


@pytest.mark.unit
def test_supplier_material_catalog_entry(db):
    sc = SupplierCategory.objects.create(code="ELEC", name="Electronics")
    sup = Supplier.objects.create(
        code="SUP-102", name="Volt Co", category=sc, contact_person="B",
        email="b@volt.local", phone="123", address="Addr", city="BLR",
    )
    mc = MaterialCategory.objects.create(code="COMP", name="Components")
    mat = RawMaterial.objects.create(sku="RM-001", name="Sensor", category=mc, uom="UNIT")
    item = SupplierMaterialCatalog.objects.create(
        supplier=sup, material=mat, unit_price=Decimal("12.5000"), lead_time_days=4, is_preferred=True
    )
    assert item.is_preferred is True
    assert item.lead_time_days == 4
