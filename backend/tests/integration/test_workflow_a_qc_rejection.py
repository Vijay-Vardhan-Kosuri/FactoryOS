from decimal import Decimal

import pytest

from apps.materials.models import MaterialBatch, MaterialCategory, RawMaterial
from apps.quality.models import NonConformanceReport, QualityInspection
from apps.warehouse.models import Warehouse


@pytest.mark.integration
def test_incoming_qc_failure_quarantines_batch_and_opens_ncr(auth_client, super_admin):
    wh = Warehouse.objects.create(code="WH-RM", name="RM", warehouse_type="RAW_MATERIAL")
    mc = MaterialCategory.objects.create(code="M1", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-Q1", name="Rod", category=mc)
    batch = MaterialBatch.objects.create(
        material=mat, batch_number="BAT-FAIL-1", initial_quantity=Decimal("100"),
        remaining_quantity=Decimal("100"), warehouse=wh, quality_status="PENDING_INSPECTION",
    )
    qi = QualityInspection.objects.create(
        inspection_number="QC-FAIL-1", inspection_type="INCOMING_MATERIAL", material_batch=batch, inspector=super_admin
    )
    resp = auth_client.post(f"/api/v1/quality/inspections/{qi.id}/decide/", {"status": "FAILED"})
    assert resp.status_code == 200
    batch.refresh_from_db()
    assert batch.quality_status == "QUARANTINED"
    assert batch.available_quantity == Decimal("0.000")
    assert NonConformanceReport.objects.filter(inspection=qi).exists()
