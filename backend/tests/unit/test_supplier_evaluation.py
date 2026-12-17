from decimal import Decimal

import pytest

from apps.suppliers.models import Supplier, SupplierCategory, SupplierEvaluation


@pytest.mark.unit
def test_supplier_evaluation_computes_overall_score(db, super_admin):
    cat = SupplierCategory.objects.create(code="POLY", name="Polymers")
    sup = Supplier.objects.create(
        code="SUP-101", name="Poly Co", category=cat, contact_person="A",
        email="a@poly.local", phone="123", address="Addr", city="Mumbai",
    )
    ev = SupplierEvaluation.objects.create(
        supplier=sup,
        evaluator=super_admin,
        quality_score=Decimal("4.50"),
        delivery_score=Decimal("4.20"),
        price_score=Decimal("3.90"),
    )
    assert ev.overall_score == Decimal("4.20")
