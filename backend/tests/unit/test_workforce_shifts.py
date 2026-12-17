from datetime import date, timedelta

import pytest

from apps.workforce.models import AttendanceRecord, LeaveRequest, Shift, ShiftAssignment


@pytest.mark.unit
def test_workforce_shift_and_leave(db, department, super_admin):
    shift = Shift.objects.create(code="DAY", name="Day Shift", start_time="06:00:00", end_time="14:00:00")
    sa = ShiftAssignment.objects.create(employee=super_admin, shift=shift, department=department, date=date.today())
    att = AttendanceRecord.objects.create(employee=super_admin, shift=shift, date=date.today(), status="PRESENT")
    leave = LeaveRequest.objects.create(
        employee=super_admin, start_date=date.today(), end_date=date.today() + timedelta(days=1), reason="Personal"
    )
    assert sa.shift.code == "DAY"
    assert att.status == "PRESENT"
    assert leave.status == "PENDING"
