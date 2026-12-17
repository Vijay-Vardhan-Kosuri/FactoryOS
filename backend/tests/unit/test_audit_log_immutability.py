import pytest
from django.core.exceptions import PermissionDenied

from apps.audit.models import AuditLog


@pytest.mark.unit
def test_audit_log_cannot_be_updated_or_deleted(db, super_admin):
    log = AuditLog.objects.create(
        actor=super_admin,
        action="CREATE",
        module="suppliers",
        entity_type="Supplier",
        entity_id="1",
        entity_repr="Test Supplier",
    )
    log.action = "DELETE"
    with pytest.raises(PermissionDenied):
        log.save()

    with pytest.raises(PermissionDenied):
        log.delete()
