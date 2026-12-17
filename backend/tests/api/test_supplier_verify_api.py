import pytest

from apps.suppliers.models import Supplier, SupplierCategory


@pytest.mark.api
def test_supplier_verify_and_evaluate_api(auth_client):
    cat = SupplierCategory.objects.create(code="MET", name="Metals")
    sup = Supplier.objects.create(
        code="SUP-V1", name="Verify Co", category=cat, contact_person="A",
        email="a@v.local", phone="1", address="Addr", city="Pune",
    )
    v = auth_client.post(f"/api/v1/suppliers/{sup.id}/verify/")
    assert v.status_code == 200
    assert v.data["is_verified"] is True
    assert v.data["status"] == "ACTIVE"

    ev = auth_client.post(
        f"/api/v1/suppliers/{sup.id}/evaluate/",
        {"quality_score": "5.0", "delivery_score": "4.0", "price_score": "4.5"},
    )
    assert ev.status_code == 201
