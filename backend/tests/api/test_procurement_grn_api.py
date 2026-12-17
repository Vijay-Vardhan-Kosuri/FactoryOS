from datetime import date

import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.procurement.models import PurchaseOrder, PurchaseOrderItem
from apps.suppliers.models import Supplier, SupplierCategory
from apps.warehouse.models import Warehouse


@pytest.mark.api
def test_procurement_receive_goods_grn_api(auth_client, super_admin):
    sc = SupplierCategory.objects.create(code="S1", name="Metals")
    sup = Supplier.objects.create(
        code="SUP-1", name="Sup1", category=sc, contact_person="A", email="a@s.local", phone="1", address="A", city="C"
    )
    wh = Warehouse.objects.create(code="WH-RM", name="RM Store", warehouse_type="RAW_MATERIAL")
    mc = MaterialCategory.objects.create(code="C1", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-1", name="Rod", category=mc)
    po = PurchaseOrder.objects.create(
        po_number="PO-GRN-1", supplier=sup, ordered_by=super_admin, expected_delivery_date=date.today(), status="SENT_TO_SUPPLIER"
    )
    item = PurchaseOrderItem.objects.create(purchase_order=po, material=mat, ordered_quantity=50, unit_price=10)

    resp = auth_client.post(
        f"/api/v1/procurement/purchase-orders/{po.id}/receive-goods/",
        {"warehouse_id": wh.id, "auto_pass_qc": True, "items": [{"po_item_id": item.id, "received_quantity": "50"}]},
        format="json",
    )
    assert resp.status_code == 201
    po.refresh_from_db()
    assert po.status == "RECEIVED"
