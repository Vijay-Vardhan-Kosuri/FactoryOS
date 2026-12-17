from datetime import date, timedelta

import pytest


@pytest.mark.api
def test_workforce_shifts_and_leaves_api(auth_client, super_admin):
    shift = auth_client.post(
        "/api/v1/workforce/shifts/",
        {"code": "NIGHT", "name": "Night Shift", "start_time": "22:00:00", "end_time": "06:00:00"},
    )
    assert shift.status_code == 201

    leave = auth_client.post(
        "/api/v1/workforce/leaves/",
        {
            "employee": super_admin.id,
            "leave_type": "CASUAL",
            "start_date": str(date.today()),
            "end_date": str(date.today() + timedelta(days=1)),
            "reason": "Family",
        },
    )
    assert leave.status_code == 201
    app = auth_client.post(f"/api/v1/workforce/leaves/{leave.data['id']}/approve/")
    assert app.data["status"] == "APPROVED"
