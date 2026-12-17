from datetime import date

import pytest

from apps.materials.models import MaterialCategory, RawMaterial
from apps.procurement.models import PurchaseRequisition, PurchaseRequisitionItem


@pytest.mark.unit
def test_purchase_requisition_items(db, department, super_admin):
    mc = MaterialCategory.objects.create(code="C1", name="Cat1")
    mat = RawMaterial.objects.create(sku="SKU-1", name="Mat1", category=mc)
    pr = PurchaseRequisition.objects.create(
        req_number="PR-001", department=department, requested_by=super_admin, required_by_date=date.today()
    )
    PurchaseRequisitionItem.objects.create(requisition=pr, material=mat, quantity=100)
    assert pr.items.count() == 1
    assert pr.status == "DRAFT"
