from datetime import date

import pytest

from apps.procurement.models import GoodsReceiptNote, PurchaseOrder
from apps.suppliers.models import Supplier, SupplierCategory
from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_grn_default_status_pending_qc(db, super_admin):
    sc = SupplierCategory.objects.create(code="S1", name="SC")
    sup = Supplier.objects.create(
        code="SUP-1", name="Sup1", category=sc, contact_person="X", email="x@s.local", phone="1", address="A", city="C"
    )
    wh = Warehouse.objects.create(code="WH-RM", name="RM WH")
    po = PurchaseOrder.objects.create(
        po_number="PO-001", supplier=sup, ordered_by=super_admin, expected_delivery_date=date.today()
    )
    grn = GoodsReceiptNote.objects.create(grn_number="GRN-001", purchase_order=po, warehouse=wh, received_by=super_admin)
    assert grn.status == "PENDING_QC"
