from datetime import date, timedelta

import pytest

from apps.production.models import ProductionLine, ProductionPlan


@pytest.mark.unit
def test_production_plan_creation(db, department, super_admin):
    line = ProductionLine.objects.create(code="L1", name="Line 1", department=department)
    plan = ProductionPlan.objects.create(
        plan_number="PLAN-01",
        name="Weekly Plan",
        production_line=line,
        start_date=date.today(),
        end_date=date.today() + timedelta(days=7),
        created_by=super_admin,
    )
    assert plan.status == "DRAFT"
    assert plan.priority == "MEDIUM"
