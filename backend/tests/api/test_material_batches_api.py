import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_material_batches_api(auth_client):
    cat = MaterialCategory.objects.create(code="M1", name="Metals")
    mat = RawMaterial.objects.create(sku="RM-1", name="Bar", category=cat)
    wh = Warehouse.objects.create(code="WH-1", name="Main WH")
    resp = auth_client.post(
        "/api/v1/materials/batches/",
        {
            "material": mat.id,
            "batch_number": "BAT-API-01",
            "initial_quantity": "200",
            "remaining_quantity": "200",
            "warehouse": wh.id,
            "quality_status": "PASSED",
        },
    )
    assert resp.status_code == 201
    assert float(resp.data["available_quantity"]) == 200.0
