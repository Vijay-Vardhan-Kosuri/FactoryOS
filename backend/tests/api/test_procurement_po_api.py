from datetime import date

import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.suppliers.models import Supplier, SupplierCategory


@pytest.mark.api
def test_procurement_po_create_and_approve_api(auth_client):
    sc = SupplierCategory.objects.create(code="S1", name="Metals")
    sup = Supplier.objects.create(
        code="SUP-1", name="Sup1", category=sc, contact_person="A", email="a@s.local", phone="1", address="A", city="C"
    )
    mc = MaterialCategory.objects.create(code="C1", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-1", name="Rod", category=mc)
    resp = auth_client.post(
        "/api/v1/procurement/purchase-orders/",
        {
            "po_number": "PO-API-1",
            "supplier": sup.id,
            "expected_delivery_date": str(date.today()),
            "items": [{"material": mat.id, "ordered_quantity": "50", "unit_price": "20.00"}],
        },
        format="json",
    )
    assert resp.status_code == 201
    assert float(resp.data["total_amount"]) == 1000.0
    po_id = resp.data["id"]
    app = auth_client.post(f"/api/v1/procurement/purchase-orders/{po_id}/approve/")
    assert app.status_code == 200
    assert app.data["status"] == "APPROVED"
