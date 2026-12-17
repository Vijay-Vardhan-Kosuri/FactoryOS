import pytest

from apps.suppliers.models import SupplierCategory


@pytest.mark.api
def test_suppliers_crud_api(auth_client):
    cat = SupplierCategory.objects.create(code="MET", name="Metals")
    resp = auth_client.post(
        "/api/v1/suppliers/",
        {
            "code": "SUP-API-1",
            "name": "API Metals",
            "category": cat.id,
            "contact_person": "John",
            "email": "j@api.local",
            "phone": "123456",
            "address": "12 Ind Rd",
            "city": "Chennai",
        },
    )
    assert resp.status_code == 201
    lst = auth_client.get("/api/v1/suppliers/")
    assert lst.status_code == 200
    assert lst.data["count"] == 1
