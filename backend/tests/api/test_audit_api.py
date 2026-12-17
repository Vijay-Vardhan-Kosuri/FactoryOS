import pytest

from apps.audit.models import AuditLog


@pytest.mark.api
def test_audit_logs_api_read_only(auth_client, super_admin):
    AuditLog.objects.create(actor=super_admin, action="CREATE", module="test", entity_repr="X")
    resp = auth_client.get("/api/v1/audit/logs/")
    assert resp.status_code == 200
    assert resp.data["count"] >= 1
    assert resp.data["results"][0]["integrity_valid"] is True
