from decimal import Decimal

import pytest

from apps.quality.models import QualityDefect, QualityInspection, QualityInspectionPlan


@pytest.mark.unit
def test_quality_inspection_and_defect(db, super_admin):
    plan = QualityInspectionPlan.objects.create(code="QIP-1", name="Incoming Check", inspection_type="INCOMING_MATERIAL")
    qi = QualityInspection.objects.create(
        inspection_number="QC-01", plan=plan, inspection_type="INCOMING_MATERIAL",
        inspector=super_admin, sample_size=Decimal("10"), passed_quantity=Decimal("9"), failed_quantity=Decimal("1"),
    )
    defect = QualityDefect.objects.create(
        inspection=qi, defect_code="DEF-01", defect_name="Surface Scratch", severity="MINOR", quantity=Decimal("1")
    )
    assert qi.defects.count() == 1
    assert defect.severity == "MINOR"
