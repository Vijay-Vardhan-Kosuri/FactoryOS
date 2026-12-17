import pytest

from apps.notifications.models import Notification, NotificationPreference


@pytest.mark.unit
def test_notification_and_preferences(db, super_admin):
    n = Notification.objects.create(
        recipient=super_admin,
        title="Low Stock",
        message="Steel below reorder level",
        category="LOW_STOCK",
        severity="WARNING",
    )
    pref = NotificationPreference.objects.create(user=super_admin)
    assert n.is_read is False
    assert pref.in_app_enabled is True
