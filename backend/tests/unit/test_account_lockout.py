from datetime import timedelta

import pytest
from django.utils import timezone

from apps.accounts.models import User


@pytest.mark.unit
def test_user_is_locked_when_locked_until_in_future(db):
    u = User.objects.create_user(email="lock@test.local", password="Pwd12345!", first_name="L", last_name="U")
    assert u.is_locked() is False
    u.locked_until = timezone.now() + timedelta(minutes=15)
    u.save()
    assert u.is_locked() is True


@pytest.mark.unit
def test_user_is_not_locked_when_expired(db):
    u = User.objects.create_user(email="unlock@test.local", password="Pwd12345!", first_name="U", last_name="L")
    u.locked_until = timezone.now() - timedelta(minutes=1)
    u.save()
    assert u.is_locked() is False
