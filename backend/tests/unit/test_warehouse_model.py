import pytest

from apps.warehouse.models import Warehouse


@pytest.mark.unit
def test_warehouse_creation(db):
    wh = Warehouse.objects.create(code="WH-FG", name="FG Store", warehouse_type="FINISHED_GOODS")
    assert str(wh) == "WH-FG - FG Store"
    assert wh.is_active is True
