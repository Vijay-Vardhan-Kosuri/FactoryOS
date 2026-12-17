import pytest

from apps.suppliers.models import Supplier, SupplierCategory


@pytest.mark.unit
def test_supplier_defaults_and_str(db):
    cat = SupplierCategory.objects.create(code="MET", name="Metals")
    sup = Supplier.objects.create(
        code="SUP-100",
        name="Steel Works",
        category=cat,
        contact_person="Ravi",
        email="ravi@steel.local",
        phone="9999999999",
        address="Plot 1",
        city="Pune",
    )
    assert sup.status == "PENDING_VERIFICATION"
    assert sup.is_verified is False
    assert str(sup) == "SUP-100 - Steel Works"
