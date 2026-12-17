from decimal import Decimal

import pytest

from apps.machines.models import Machine, MachineCategory
from apps.maintenance.models import MaintenanceSparePartUsage, MaintenanceWorkOrder


@pytest.mark.unit
def test_maintenance_work_order_total_cost(db, super_admin):
    cat = MachineCategory.objects.create(code="CNC", name="CNC")
    m = Machine.objects.create(machine_code="MCH-04", name="Mill 4", category=cat)
    mwo = MaintenanceWorkOrder.objects.create(
        wo_number="MWO-1", machine=m, title="Bearing Replace",
        spare_parts_cost=Decimal("120.00"), labor_cost=Decimal("80.00"), reported_by=super_admin,
    )
    assert mwo.total_cost == Decimal("200.00")
    part = MaintenanceSparePartUsage.objects.create(
        work_order=mwo, part_name="SKF Bearing", quantity=Decimal("2"), unit_cost=Decimal("60.00")
    )
    assert part.total_cost == Decimal("120.00")
