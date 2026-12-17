from decimal import Decimal

import pytest

from apps.inventory.models import InventoryTransaction
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_warehouse_transfer_records_both_out_and_in_ledger(auth_client):
    w1 = Warehouse.objects.create(code="W1", name="Source WH")
    w2 = Warehouse.objects.create(code="W2", name="Dest WH")
    mc = MaterialCategory.objects.create(code="C1", name="Cat")
    mat = RawMaterial.objects.create(sku="RM-TR", name="Plate", category=mc)
    MaterialBatch.objects.create(
        material=mat, batch_number="BAT-TR", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("100"), quality_status="PASSED", warehouse=w1,
    )
    tr = auth_client.post(
        "/api/v1/warehouse/transfers/",
        {
            "transfer_number": "TRF-LED-1",
            "from_warehouse": w1.id,
            "to_warehouse": w2.id,
            "material": mat.id,
            "batch_number": "BAT-TR",
            "quantity": "35",
        },
    ).data
    auth_client.post(f"/api/v1/warehouse/transfers/{tr['id']}/complete/")

    assert InventoryTransaction.objects.filter(transaction_type="TRANSFER_OUT", warehouse=w1).exists()
    assert InventoryTransaction.objects.filter(transaction_type="TRANSFER_IN", warehouse=w2).exists()
