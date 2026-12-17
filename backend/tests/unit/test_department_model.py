import pytest

from apps.accounts.models import Department, User


@pytest.mark.unit
def test_department_creation_and_str(db):
    dept = Department.objects.create(code="QA", name="Quality Assurance", cost_center_code="CC-400")
    assert str(dept) == "QA - Quality Assurance"
    assert dept.is_active is True


@pytest.mark.unit
def test_department_employee_count(db):
    dept = Department.objects.create(code="MAINT", name="Maintenance")
    User.objects.create_user(email="t1@test.local", password="Pwd12345!", first_name="A", last_name="B", department=dept)
    User.objects.create_user(email="t2@test.local", password="Pwd12345!", first_name="C", last_name="D", department=dept, is_active=False)
    assert dept.employees.filter(is_active=True).count() == 1
