from datetime import date, timedelta

import pytest

from apps.finished_goods.models import FinishedProduct
from apps.production.models import BillOfMaterials, ProductionLine


@pytest.mark.api
def test_production_order_create_and_approve_api(auth_client, department):
    fp = FinishedProduct.objects.create(sku="FG-1", name="Valve")
    bom = BillOfMaterials.objects.create(bom_code="BOM-1", product=fp)
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    resp = auth_client.post(
        "/api/v1/production/orders/",
        {
            "order_number": "PO-API-01",
            "product": fp.id,
            "bom": bom.id,
            "production_line": line.id,
            "planned_quantity": "100",
            "planned_start_date": str(date.today()),
            "planned_end_date": str(date.today() + timedelta(days=5)),
        },
    )
    assert resp.status_code == 201
    app = auth_client.post(f"/api/v1/production/orders/{resp.data['id']}/approve/")
    assert app.status_code == 200
    assert app.data["status"] == "APPROVED"
