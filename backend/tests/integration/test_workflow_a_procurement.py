from datetime import date
from decimal import Decimal

import pytest

from apps.inventory.models import InventoryTransaction
from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.quality.models import QualityInspection
from apps.suppliers.models import Supplier, SupplierCategory
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_workflow_a_end_to_end_procurement_to_qc_inventory(auth_client, department, super_admin):
    sc = SupplierCategory.objects.create(code="MET", name="Metals")
    sup = Supplier.objects.create(
        code="SUP-WF-A", name="Bharat Steels", category=sc, contact_person="A",
        email="a@bs.local", phone="1", address="MIDC", city="Pune", status="ACTIVE", is_verified=True,
    )
    wh = Warehouse.objects.create(code="WH-RM", name="RM Store", warehouse_type="RAW_MATERIAL")
    mc = MaterialCategory.objects.create(code="STL", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-WF-A", name="Alloy Rod", category=mc, standard_cost=Decimal("50.00"))

    # 1-3: PR -> Submit -> Review -> Approve
    pr = auth_client.post(
        "/api/v1/procurement/requisitions/",
        {
            "req_number": "PR-WFA-1",
            "department": department.id,
            "required_by_date": str(date.today()),
            "items": [{"material": mat.id, "quantity": "100"}],
        },
        format="json",
    ).data
    auth_client.post(f"/api/v1/procurement/requisitions/{pr['id']}/submit/")
    auth_client.post(f"/api/v1/procurement/requisitions/{pr['id']}/review/")
    auth_client.post(f"/api/v1/procurement/requisitions/{pr['id']}/approve/")

    # 4: Convert to PO -> Approve -> Send
    po = auth_client.post(
        f"/api/v1/procurement/requisitions/{pr['id']}/convert-to-po/",
        {"supplier_id": sup.id},
    ).data
    auth_client.post(f"/api/v1/procurement/purchase-orders/{po['id']}/approve/")
    auth_client.post(f"/api/v1/procurement/purchase-orders/{po['id']}/send-to-supplier/")

    # 5-6: Receive Goods (GRN) -> Creates MaterialBatch in PENDING_INSPECTION
    grn = auth_client.post(
        f"/api/v1/procurement/purchase-orders/{po['id']}/receive-goods/",
        {
            "warehouse_id": wh.id,
            "auto_pass_qc": False,
            "items": [{"po_item_id": po["items"][0]["id"], "received_quantity": "100", "batch_number": "BAT-WFA-1"}],
        },
        format="json",
    )
    assert grn.status_code == 201
    batch = MaterialBatch.objects.get(batch_number="BAT-WFA-1")
    assert batch.quality_status == "PENDING_INSPECTION"
    assert batch.available_quantity == Decimal("0.000")

    # 7-8: Quality Inspector passes incoming batch -> available inventory updates
    qi = QualityInspection.objects.create(
        inspection_number="QC-WFA-1", inspection_type="INCOMING_MATERIAL", material_batch=batch, inspector=super_admin
    )
    auth_client.post(f"/api/v1/quality/inspections/{qi.id}/decide/", {"status": "PASSED"})
    batch.refresh_from_db()
    assert batch.quality_status == "PASSED"
    assert batch.available_quantity == Decimal("100.000")
    assert InventoryTransaction.objects.filter(reference_type="GRN", reference_id=str(grn.data["id"])).exists()
