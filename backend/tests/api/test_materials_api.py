import pytest

from apps.materials.models import MaterialCategory


@pytest.mark.api
def test_materials_crud_and_low_stock_api(auth_client):
    cat = MaterialCategory.objects.create(code="POLY", name="Polymers")
    resp = auth_client.post(
        "/api/v1/materials/raw-materials/",
        {"sku": "RM-POLY-9", "name": "ABS Pellets", "category": cat.id, "uom": "KG", "reorder_level": "100"},
    )
    assert resp.status_code == 201
    low = auth_client.get("/api/v1/materials/raw-materials/low-stock/")
    assert low.status_code == 200
    assert len(low.data) >= 1
