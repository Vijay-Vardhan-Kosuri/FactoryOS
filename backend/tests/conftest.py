import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Department, User
from apps.rbac.defaults import sync_default_rbac
from apps.rbac.models import Role, UserRole


@pytest.fixture
def rbac_setup(db):
    sync_default_rbac()
    return True


@pytest.fixture
def department(db):
    return Department.objects.create(code="PROD", name="Production", cost_center_code="CC-100")


@pytest.fixture
def super_admin(db, rbac_setup, department):
    user = User.objects.create_superuser(
        email="superadmin@test.local",
        password="TestPassword123!",
        first_name="Super",
        last_name="Admin",
        department=department,
    )
    role = Role.objects.get(code="super_admin")
    UserRole.objects.get_or_create(user=user, role=role)
    return user


@pytest.fixture
def make_user_with_role(db, rbac_setup, department):
    def _factory(role_code: str, email: str | None = None):
        email = email or f"{role_code}@test.local"
        user = User.objects.create_user(
            email=email,
            password="TestPassword123!",
            first_name=role_code.title(),
            last_name="User",
            department=department,
        )
        role = Role.objects.get(code=role_code)
        UserRole.objects.get_or_create(user=user, role=role)
        return user

    return _factory


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, super_admin):
    api_client.force_authenticate(user=super_admin)
    return api_client
