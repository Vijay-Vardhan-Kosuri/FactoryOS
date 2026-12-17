import pytest
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError


@pytest.mark.unit
def test_short_password_rejected():
    with pytest.raises(ValidationError):
        validate_password("short")


@pytest.mark.unit
def test_numeric_password_rejected():
    with pytest.raises(ValidationError):
        validate_password("1234567890")


@pytest.mark.unit
def test_strong_password_accepted():
    validate_password("FactoryOS@2026Secure")
