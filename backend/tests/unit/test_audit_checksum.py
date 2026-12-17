import pytest

from apps.audit.models import AuditLog


@pytest.mark.unit
def test_audit_log_checksum_integrity(db, super_admin):
    log = AuditLog.objects.create(
        actor=super_admin,
        action="APPROVAL",
        module="procurement",
        entity_type="PurchaseOrder",
        entity_id="42",
        entity_repr="PO-42",
        changes={"status": "APPROVED"},
    )
    assert len(log.checksum) == 64
    assert log.verify_integrity() is True
    log.changes = {"status": "TAMPERED"}
    assert log.verify_integrity() is False
