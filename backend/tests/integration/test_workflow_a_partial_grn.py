from datetime import date

import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.procurement.models import PurchaseOrder, PurchaseOrderItem
from apps.suppliers.models import Supplier, SupplierCategory
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_partial_goods_receipt_updates_po_status(auth_client, super_admin):
    sc = SupplierCategory.objects.create(code="S1", name="Metals")
    sup = Supplier.objects.create(
        code="SUP-P1", name="Sup", category=sc, contact_person="A", email="a@s.local", phone="1", address="A", city="C"
    )
    wh = Warehouse.objects.create(code="WH-RM", name="RM", warehouse_type="RAW_MATERIAL")
    mc = MaterialCategory.objects.create(code="M1", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-P1", name="Rod", category=mc)
    po = PurchaseOrder.objects.create(
        po_number="PO-PART-1", supplier=sup, ordered_by=super_admin, expected_delivery_date=date.today(), status="SENT_TO_SUPPLIER"
    )
    item = PurchaseOrderItem.objects.create(purchase_order=po, material=mat, ordered_quantity=100, unit_price=10)

    auth_client.post(
        f"/api/v1/procurement/purchase-orders/{po.id}/receive-goods/",
        {"warehouse_id": wh.id, "items": [{"po_item_id": item.id, "received_quantity": "40"}]},
        format="json",
    )
    po.refresh_from_db()
    assert po.status == "PARTIALLY_RECEIVED"

    auth_client.post(
        f"/api/v1/procurement/purchase-orders/{po.id}/receive-goods/",
        {"warehouse_id": wh.id, "items": [{"po_item_id": item.id, "received_quantity": "60"}]},
        format="json",
    )
    po.refresh_from_db()
    assert po.status == "RECEIVED"
