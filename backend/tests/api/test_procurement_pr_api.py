from datetime import date

import pytest

from apps.materials.models import MaterialCategory, RawMaterial


@pytest.mark.api
def test_procurement_pr_lifecycle_api(auth_client, department):
    mc = MaterialCategory.objects.create(code="C1", name="Steel")
    mat = RawMaterial.objects.create(sku="RM-1", name="Rod", category=mc)
    resp = auth_client.post(
        "/api/v1/procurement/requisitions/",
        {
            "req_number": "PR-API-1",
            "department": department.id,
            "required_by_date": str(date.today()),
            "priority": "HIGH",
            "items": [{"material": mat.id, "quantity": "100"}],
        },
        format="json",
    )
    assert resp.status_code == 201
    pr_id = resp.data["id"]

    assert auth_client.post(f"/api/v1/procurement/requisitions/{pr_id}/submit/").data["status"] == "SUBMITTED"
    assert auth_client.post(f"/api/v1/procurement/requisitions/{pr_id}/review/").data["status"] == "REVIEWED"
    assert auth_client.post(f"/api/v1/procurement/requisitions/{pr_id}/approve/").data["status"] == "APPROVED"
