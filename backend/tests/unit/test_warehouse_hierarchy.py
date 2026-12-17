import pytest

from apps.warehouse.models import StorageBin, StorageRack, StorageZone, Warehouse


@pytest.mark.unit
def test_warehouse_zone_rack_bin_hierarchy(db):
    wh = Warehouse.objects.create(code="WH-A", name="Alpha")
    zone = StorageZone.objects.create(warehouse=wh, code="Z1", name="Cold Zone", zone_type="COLD")
    rack = StorageRack.objects.create(zone=zone, code="R1", aisle="A2", levels=5)
    b = StorageBin.objects.create(rack=rack, code="B1")
    assert str(b) == "WH-A/Z1/R1/B1"
