import pytest

from apps.quality.models import NonConformanceReport, QualityInspection


@pytest.mark.unit
def test_ncr_creation(db, super_admin):
    qi = QualityInspection.objects.create(
        inspection_number="QC-02", inspection_type="FINISHED_GOODS", inspector=super_admin, status="FAILED"
    )
    ncr = NonConformanceReport.objects.create(
        ncr_number="NCR-01", inspection=qi, title="Dimension Out of Spec", root_cause="Tool wear"
    )
    assert ncr.status == "OPEN"
