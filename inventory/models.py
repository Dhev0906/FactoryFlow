from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q


from factory_masters.models import Product, RawMaterial


class StockMovement(models.Model):

    class MovementType(models.TextChoices):
        OPENING = "OPENING", "Opening Stock"
        PURCHASE = "PURCHASE", "Purchase Receipt"
        PRODUCTION_ISSUE = "PRODUCTION_ISSUE", "Production Issue"
        PRODUCTION_OUTPUT = "PRODUCTION_OUTPUT", "Production Output"
        DISPATCH = "DISPATCH", "Dispatch"
        RETURN = "RETURN", "Return"
        ADJUSTMENT = "ADJUSTMENT", "Adjustment"

    raw_material = models.ForeignKey(
        RawMaterial,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="stock_movements",
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="stock_movements",
    )

    movement_type = models.CharField(
        max_length=30,
        choices=MovementType.choices,
    )

    # Positive quantity = stock received
    # Negative quantity = stock consumed or dispatched
    quantity = models.DecimalField(
        max_digits=14,
        decimal_places=3,
    )

    source_reference = models.CharField(
        max_length=100,
    )

    notes = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["created_at", "id"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        raw_material__isnull=False,
                        product__isnull=True,
                    )
                    |
                    Q(
                        raw_material__isnull=True,
                        product__isnull=False,
                    )
                ),
                name="stock_movement_one_item_only",
            ),
            models.CheckConstraint(
                condition=~Q(quantity=Decimal("0.000")),
                name="stock_movement_nonzero_quantity",
            ),
        ]

    def __str__(self):
        item = self.raw_material or self.product

        return (
            f"{self.movement_type}: "
            f"{item} ({self.quantity})"
        )
