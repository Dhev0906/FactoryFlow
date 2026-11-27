from django.db import transaction
from django.core.exceptions import ValidationError

from purchases.models import Purchase
from inventory.models import StockMovement


@transaction.atomic
def receive_purchase(purchase_id):

    purchase = Purchase.objects.select_for_update().get(
        id=purchase_id
    )

    if purchase.status == Purchase.Status.RECEIVED:
        raise ValidationError(
            "This purchase has already been received."
        )

    items = purchase.items.select_related(
        "raw_material"
    ).all()

    if not items.exists():
        raise ValidationError(
            "Cannot receive a purchase with no items."
        )

    for item in items:

        StockMovement.objects.create(
            raw_material=item.raw_material,
            movement_type=StockMovement.MovementType.PURCHASE,
            quantity=item.quantity,
            source_reference=(
                f"PURCHASE-{purchase.invoice_number}"
            ),
            notes=(
                f"Purchase received from "
                f"{purchase.supplier}"
            ),
        )

    purchase.status = Purchase.Status.RECEIVED

    purchase.save(
        update_fields=["status"]
    )

    return purchase
