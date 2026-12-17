import pytest

from apps.audit.models import AuditLog
from apps.suppliers.models import SupplierCategory


@pytest.mark.integration
def test_cross_module_actions_write_audit_logs(auth_client):
    cat = SupplierCategory.objects.create(code="C1", name="Metals")
    auth_client.post(
        "/api/v1/suppliers/",
        {
            "code": "SUP-AUD",
            "name": "Audit Supplier",
            "category": cat.id,
            "contact_person": "A",
            "email": "a@aud.local",
            "phone": "1",
            "address": "Addr",
            "city": "Pune",
        },
    )
    assert AuditLog.objects.filter(module="suppliers", action="CREATE").exists()
