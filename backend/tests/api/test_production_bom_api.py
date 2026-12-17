import pytest

from apps.finished_goods.models import FinishedProduct
from apps.materials.models import MaterialCategory, RawMaterial


@pytest.mark.api
def test_production_bom_create_api(auth_client):
    fp = FinishedProduct.objects.create(sku="FG-BOM", name="Pump")
    mc = MaterialCategory.objects.create(code="M1", name="Metals")
    mat = RawMaterial.objects.create(sku="RM-BOM", name="Alloy", category=mc)
    resp = auth_client.post(
        "/api/v1/production/boms/",
        {
            "bom_code": "BOM-API-1",
            "product": fp.id,
            "version": "1.0",
            "items": [{"material": mat.id, "quantity_per_unit": "3.0000"}],
        },
        format="json",
    )
    assert resp.status_code == 201
    assert len(resp.data["items"]) == 1
