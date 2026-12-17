from decimal import Decimal

from .models import ManufacturingCost


def calculate_production_order_cost(production_order) -> ManufacturingCost:
    # 1. Planned BOM material cost
    planned_mat_cost = Decimal("0.00")
    for item in production_order.bom.items.select_related("material").all():
        planned_mat_cost += production_order.planned_quantity * item.quantity_per_unit * item.material.standard_cost

    # 2. Actual consumed material cost from reservations or fallback to actual qty * BOM
    actual_mat_cost = Decimal("0.00")
    reservations = production_order.material_reservations.select_related("batch", "material").all()
    if reservations.exists():
        for res in reservations:
            qty = res.consumed_quantity if res.consumed_quantity > 0 else res.reserved_quantity
            cost = res.batch.unit_cost if res.batch.unit_cost > 0 else res.material.standard_cost
            actual_mat_cost += qty * cost
    else:
        qty_basis = production_order.actual_quantity or production_order.planned_quantity
        for item in production_order.bom.items.select_related("material").all():
            actual_mat_cost += qty_basis * item.quantity_per_unit * item.material.standard_cost

    # 3. Labor & Machine cost based on work orders
    wo_count = max(1, production_order.work_orders.count())
    labor_cost = Decimal("120.00") * wo_count
    machine_cost = Decimal("95.00") * wo_count
    overhead_cost = ((actual_mat_cost + labor_cost + machine_cost) * Decimal("0.15")).quantize(Decimal("0.01"))

    # 4. Wastage cost
    unit_mat_avg = (
        actual_mat_cost / production_order.actual_quantity
        if production_order.actual_quantity > 0
        else Decimal("10.00")
    )
    wastage_cost = (production_order.wastage_quantity * unit_mat_avg).quantize(Decimal("0.01"))
    planned_total = (planned_mat_cost * Decimal("1.25")).quantize(Decimal("0.01"))

    cost_obj, _ = ManufacturingCost.objects.update_or_create(
        production_order=production_order,
        defaults={
            "raw_material_cost": actual_mat_cost.quantize(Decimal("0.01")),
            "labor_cost": labor_cost,
            "machine_cost": machine_cost,
            "overhead_cost": overhead_cost,
            "wastage_cost": wastage_cost,
            "rework_cost": Decimal("0.00"),
            "planned_cost": planned_total,
        },
    )
    return cost_obj
