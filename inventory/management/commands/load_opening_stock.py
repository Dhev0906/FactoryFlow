from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from factory_masters.models import Product, RawMaterial
from inventory.models import StockMovement


class Command(BaseCommand):
    help = "Load FactoryFlow benchmark opening stock"

    @transaction.atomic
    def handle(self, *args, **options):

        reference = "BENCHMARK-OPENING-2026"

        # Prevent accidental duplicate opening stock
        if StockMovement.objects.filter(
            source_reference=reference
        ).exists():
            self.stdout.write(
                self.style.WARNING(
                    "Opening stock already exists. Nothing was added."
                )
            )
            return

        opening_materials = {
            "RM-FLOUR": Decimal("100.000"),
            "RM-OIL": Decimal("30.000"),
            "RM-SPICE": Decimal("5.000"),
            "PK-POUCH-200": Decimal("500.000"),
            "PK-CARTON": Decimal("30.000"),
        }

        # Verify all materials exist before creating movements
        materials = {}

        for code, quantity in opening_materials.items():
            try:
                material = RawMaterial.objects.get(code=code)
            except RawMaterial.DoesNotExist:
                raise CommandError(
                    f"Raw material with code '{code}' not found. "
                    "Check factory_masters/models.py and seed data."
                )

            materials[code] = material

        # Verify finished product
        try:
            product = Product.objects.get(sku="MUR-200")
        except Product.DoesNotExist:
            raise CommandError(
                "Product with SKU 'MUR-200' not found."
            )

        # Record opening raw-material and packaging stock
        for code, quantity in opening_materials.items():

            StockMovement.objects.create(
                raw_material=materials[code],
                movement_type=StockMovement.MovementType.OPENING,
                quantity=quantity,
                source_reference=reference,
                notes="Benchmark opening raw material/packaging stock",
            )

        # Record opening finished goods
        StockMovement.objects.create(
            product=product,
            movement_type=StockMovement.MovementType.OPENING,
            quantity=Decimal("50.000"),
            source_reference=reference,
            notes="Benchmark opening finished-goods stock",
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Benchmark opening stock successfully loaded!"
            )
        )
