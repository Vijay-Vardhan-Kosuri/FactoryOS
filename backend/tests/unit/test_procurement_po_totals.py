from datetime import date
from decimal import Decimal

import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.procurement.models import PurchaseOrder, PurchaseOrderItem
from apps.suppliers.models import Supplier, SupplierCategory


@pytest.mark.unit
def test_purchase_order_recalculate_total(db, super_admin):
    sc = SupplierCategory.objects.create(code="S1", name="SC")
    sup = Supplier.objects.create(
        code="SUP-1", name="Sup1", category=sc, contact_person="X", email="x@s.local", phone="1", address="A", city="C"
    )
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    po = PurchaseOrder.objects.create(
        po_number="PO-001", supplier=sup, ordered_by=super_admin, expected_delivery_date=date.today()
    )
    PurchaseOrderItem.objects.create(purchase_order=po, material=mat, ordered_quantity=Decimal("10"), unit_price=Decimal("25.50"))
    po.recalculate_total()
    assert po.total_amount == Decimal("255.00")
