import uuid
from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.materials.models import MaterialBatch, RawMaterial

from .models import InventoryTransaction


def _next_tx_number() -> str:
    return f"INV-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"


def record_inventory_transaction(
    *,
    transaction_type: str,
    warehouse,
    quantity: Decimal,
    balance_after: Decimal,
    unit_cost: Decimal = Decimal("0.0000"),
    material=None,
    material_batch=None,
    finished_product=None,
    finished_batch=None,
    reference_type: str = "",
    reference_id="",
    notes: str = "",
    performed_by=None,
) -> InventoryTransaction:
    return InventoryTransaction.objects.create(
        transaction_number=_next_tx_number(),
        transaction_type=transaction_type,
        warehouse=warehouse,
        material=material,
        material_batch=material_batch,
        finished_product=finished_product,
        finished_batch=finished_batch,
        quantity=quantity,
        balance_after=balance_after,
        unit_cost=unit_cost,
        reference_type=reference_type,
        reference_id=str(reference_id) if reference_id else "",
        notes=notes,
        performed_by=performed_by,
    )


@transaction.atomic
def reserve_material_quantity(
    *, material: RawMaterial, required_qty: Decimal, reference_type: str, reference_id, performed_by=None
) -> list[tuple[MaterialBatch, Decimal]]:
    """
    FEFO/FIFO reservation across PASSED MaterialBatches using select_for_update()
    to prevent overselling or negative inventory under concurrency.
    """
    if required_qty <= Decimal("0"):
        raise ValidationError("Reservation quantity must be greater than zero.")

    batches = list(
        MaterialBatch.objects.select_for_update()
        .filter(material=material, quality_status__in=("PASSED", "CONDITIONAL"), remaining_quantity__gt=0)
        .order_by("expiry_date", "received_at")
    )

    total_avail = sum((b.available_quantity for b in batches), Decimal("0.000"))
    if total_avail < required_qty:
        raise ValidationError(
            f"Insufficient available stock for {material.sku}: required {required_qty}, available {total_avail}."
        )

    allocations = []
    remaining_to_reserve = required_qty
    for batch in batches:
        if remaining_to_reserve <= 0:
            break
        avail = batch.available_quantity
        if avail <= 0:
            continue
        take = min(avail, remaining_to_reserve)
        batch.reserved_quantity += take
        batch.save(update_fields=["reserved_quantity"])
        record_inventory_transaction(
            transaction_type="RESERVATION",
            warehouse=batch.warehouse,
            material=material,
            material_batch=batch,
            quantity=take,
            balance_after=batch.available_quantity,
            unit_cost=batch.unit_cost,
            reference_type=reference_type,
            reference_id=reference_id,
            notes=f"Reserved {take} {material.uom}",
            performed_by=performed_by,
        )
        allocations.append((batch, take))
        remaining_to_reserve -= take

    return allocations


@transaction.atomic
def adjust_batch_stock(
    *, batch_id: int, delta_quantity: Decimal, reason: str, performed_by=None
) -> MaterialBatch:
    batch = MaterialBatch.objects.select_for_update().get(pk=batch_id)
    new_remaining = batch.remaining_quantity + delta_quantity
    if new_remaining < batch.reserved_quantity:
        raise ValidationError(
            f"Cannot adjust stock below reserved quantity ({batch.reserved_quantity})."
        )
    if new_remaining < Decimal("0"):
        raise ValidationError("Stock adjustment cannot result in negative inventory.")

    batch.remaining_quantity = new_remaining
    batch.save(update_fields=["remaining_quantity"])

    record_inventory_transaction(
        transaction_type="ADJUSTMENT",
        warehouse=batch.warehouse,
        material=batch.material,
        material_batch=batch,
        quantity=delta_quantity,
        balance_after=batch.remaining_quantity,
        unit_cost=batch.unit_cost,
        reference_type="StockAdjustment",
        reference_id=batch.id,
        notes=reason,
        performed_by=performed_by,
    )
    return batch


def get_inventory_valuation() -> dict:
    batches = MaterialBatch.objects.filter(remaining_quantity__gt=0).select_related("material", "warehouse")
    total_value = Decimal("0.00")
    by_warehouse: dict[str, Decimal] = {}
    for b in batches:
        val = b.remaining_quantity * b.unit_cost
        total_value += val
        wname = b.warehouse.name
        by_warehouse[wname] = by_warehouse.get(wname, Decimal("0.00")) + val
    return {
        "total_raw_material_value": round(float(total_value), 2),
        "by_warehouse": [{"warehouse": k, "value": round(float(v), 2)} for k, v in by_warehouse.items()],
    }


def get_expiring_batches(days: int = 30):
    cutoff = timezone.localdate() + timedelta(days=days)
    return MaterialBatch.objects.filter(
        expiry_date__isnull=False,
        expiry_date__lte=cutoff,
        remaining_quantity__gt=0,
    ).select_related("material", "warehouse")
