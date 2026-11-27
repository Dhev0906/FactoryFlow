from decimal import Decimal

from production.models import ProductionBatch, ProductionCost
from purchases.models import PurchaseItem


def get_latest_purchase_price(raw_material):
    item = (
        PurchaseItem.objects
        .filter(
            raw_material=raw_material,
            purchase__status="RECEIVED",
        )
        .order_by("-purchase__purchase_date", "-id")
        .first()
    )

    if item:
        return item.unit_price

    return Decimal("0.00")


def calculate_batch_cost(batch_id):
    batch = ProductionBatch.objects.select_related("bom").get(id=batch_id)

    if batch.status != ProductionBatch.Status.COMPLETED:
        raise ValueError("Costing requires a completed production batch.")

    consumptions = batch.consumptions.select_related("raw_material")

    # Automatically populate missing material unit costs
    for consumption in consumptions:
        if consumption.unit_cost == 0:
            price = get_latest_purchase_price(consumption.raw_material)

            if price > 0:
                consumption.unit_cost = price
                consumption.save(update_fields=["unit_cost"])

    costing, _ = ProductionCost.objects.get_or_create(
        batch=batch
    )

    material_cost = sum(
        (c.actual_quantity * c.unit_cost for c in consumptions),
        Decimal("0.00")
    )

    total_cost = (
        material_cost
        + costing.labour_cost
        + costing.utilities_cost
        + costing.other_overhead
    )

    output = batch.actual_good_output

    cost_per_unit = (
        total_cost / output
        if output > 0
        else Decimal("0.00")
    )

    return {
        "batch": batch,
        "costing": costing,
        "material_cost": material_cost,
        "total_cost": total_cost,
        "cost_per_unit": cost_per_unit,
    }


def calculate_material_variances(batch):
    bom = batch.bom

    standard_factor = (
        batch.planned_output / bom.expected_yield
        if bom.expected_yield > 0
        else Decimal("0")
    )

    results = []

    for item in bom.items.select_related("material"):
        standard_quantity = item.quantity_per_batch * standard_factor

        consumption = batch.consumptions.filter(
            raw_material=item.material
        ).first()

        actual_quantity = (
            consumption.actual_quantity
            if consumption
            else Decimal("0")
        )

        variance = actual_quantity - standard_quantity

        results.append({
            "material": item.material,
            "standard_quantity": standard_quantity,
            "actual_quantity": actual_quantity,
            "variance": variance,
        })

    return results
