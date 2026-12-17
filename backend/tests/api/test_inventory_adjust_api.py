from decimal import Decimal

import pytest

from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_inventory_adjust_api(auth_client):
    wh = Warehouse.objects.create(code="WH-1", name="WH1")
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    batch = MaterialBatch.objects.create(
        material=mat, batch_number="B1", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("100"), quality_status="PASSED", warehouse=wh,
    )
    resp = auth_client.post(
        "/api/v1/inventory/transactions/adjust/",
        {"batch_id": batch.id, "delta_quantity": "-10", "reason": "Audit"},
        format="json",
    )
    assert resp.status_code == 200
    assert float(resp.data["remaining_quantity"]) == 90.0
