import pytest

from apps.accounts.models import User


@pytest.mark.unit
def test_create_user_generates_employee_id(db, department):
    u = User.objects.create_user(
        email="op1@factoryos.local",
        password="StrongPassword123!",
        first_name="Raj",
        last_name="Sharma",
        department=department,
    )
    assert u.employee_id.startswith("EMP-")
    assert u.full_name == "Raj Sharma"
    assert u.check_password("StrongPassword123!")


@pytest.mark.unit
def test_create_superuser_sets_flags(db):
    su = User.objects.create_superuser(
        email="root@factoryos.local",
        password="StrongPassword123!",
        first_name="Root",
        last_name="Admin",
    )
    assert su.is_superuser is True
    assert su.is_super_admin is True
    assert su.is_staff is True
