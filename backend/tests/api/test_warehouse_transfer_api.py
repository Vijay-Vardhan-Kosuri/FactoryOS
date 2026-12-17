from decimal import Decimal

import pytest

from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_warehouse_transfer_complete_api(auth_client):
    wh1 = Warehouse.objects.create(code="WH-1", name="Source")
    wh2 = Warehouse.objects.create(code="WH-2", name="Dest")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    MaterialBatch.objects.create(
        material=mat, batch_number="B-TR-1", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("100"), quality_status="PASSED", warehouse=wh1,
    )
    tr = auth_client.post(
        "/api/v1/warehouse/transfers/",
        {
            "transfer_number": "TRF-001",
            "from_warehouse": wh1.id,
            "to_warehouse": wh2.id,
            "material": mat.id,
            "batch_number": "B-TR-1",
            "quantity": "40",
        },
    )
    assert tr.status_code == 201
    comp = auth_client.post(f"/api/v1/warehouse/transfers/{tr.data['id']}/complete/")
    assert comp.status_code == 200
    assert comp.data["status"] == "COMPLETED"
