from django.db import transaction
from django.core.exceptions import ValidationError

from production.models import ProductionBatch
from inventory.models import StockMovement
from inventory.services.stock import get_raw_material_stock


@transaction.atomic
def complete_production_batch(batch_id):
    batch = ProductionBatch.objects.select_for_update().get(id=batch_id)

    if batch.status == ProductionBatch.Status.COMPLETED:
        raise ValidationError("This production batch has already been completed.")

    consumptions = list(
        batch.consumptions.select_related("raw_material").all()
    )

    if not consumptions:
        raise ValidationError("Production batch has no consumption records.")

    for consumption in consumptions:
        available_stock = get_raw_material_stock(consumption.raw_material)

        if consumption.actual_quantity <= 0:
            raise ValidationError(
                f"Consumption for {consumption.raw_material} must be greater than zero."
            )

        if available_stock < consumption.actual_quantity:
            raise ValidationError(
                f"Insufficient stock for {consumption.raw_material}. "
                f"Available: {available_stock}, "
                f"Required: {consumption.actual_quantity}"
            )

    if batch.actual_good_output <= 0:
        raise ValidationError("Actual good output must be greater than zero.")

    # Record actual raw material and packaging consumption
    for consumption in consumptions:
        StockMovement.objects.create(
            raw_material=consumption.raw_material,
            movement_type=StockMovement.MovementType.PRODUCTION_ISSUE,
            quantity=-consumption.actual_quantity,
            source_reference=f"PRODUCTION-{batch.batch_number}",
            notes=f"Consumed in production batch {batch.batch_number}",
        )

    # Record finished goods produced
    StockMovement.objects.create(
        product=batch.bom.product,
        movement_type=StockMovement.MovementType.PRODUCTION_OUTPUT,
        quantity=batch.actual_good_output,
        source_reference=f"PRODUCTION-{batch.batch_number}",
        notes=f"Good finished goods produced in batch {batch.batch_number}",
    )

    batch.status = ProductionBatch.Status.COMPLETED
    batch.save(update_fields=["status"])

    return batch
