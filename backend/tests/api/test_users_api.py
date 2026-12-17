import pytest


@pytest.mark.api
def test_users_crud_and_activate_deactivate(auth_client, department):
    create = auth_client.post(
        "/api/v1/auth/users/",
        {
            "email": "emp99@test.local",
            "first_name": "Emp",
            "last_name": "NinetyNine",
            "department": department.id,
            "password": "StrongPassword123!",
        },
    )
    assert create.status_code == 201
    uid = create.data["id"]

    deact = auth_client.post(f"/api/v1/auth/users/{uid}/deactivate/")
    assert deact.status_code == 200
    assert deact.data["is_active"] is False

    act = auth_client.post(f"/api/v1/auth/users/{uid}/activate/")
    assert act.status_code == 200
    assert act.data["is_active"] is True
