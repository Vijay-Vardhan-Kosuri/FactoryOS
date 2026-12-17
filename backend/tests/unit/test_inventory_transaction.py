from decimal import Decimal

import pytest

from apps.inventory.services import record_inventory_transaction
from apps.materials.models import MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_record_inventory_transaction_computes_total_value(db, super_admin):
    wh = Warehouse.objects.create(code="WH-1", name="WH1")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    tx = record_inventory_transaction(
        transaction_type="STOCK_IN",
        warehouse=wh,
        material=mat,
        quantity=Decimal("50.000"),
        balance_after=Decimal("50.000"),
        unit_cost=Decimal("10.0000"),
        performed_by=super_admin,
    )
    assert tx.total_value == Decimal("500.0000")
    assert tx.transaction_number.startswith("INV-")
