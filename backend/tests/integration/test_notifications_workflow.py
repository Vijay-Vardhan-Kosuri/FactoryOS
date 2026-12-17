import pytest

from apps.notifications.models import Notification


@pytest.mark.integration
def test_notifications_mark_read_and_unread_count(auth_client, super_admin):
    n = Notification.objects.create(recipient=super_admin, title="Alert 1", message="Check stock")
    c1 = auth_client.get("/api/v1/notifications/unread-count/")
    assert c1.data["unread_count"] == 1

    auth_client.post(f"/api/v1/notifications/{n.id}/mark-read/")
    c2 = auth_client.get("/api/v1/notifications/unread-count/")
    assert c2.data["unread_count"] == 0
