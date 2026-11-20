from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from factory_masters.models import (
    Product,
    Customer,
    Supplier,
    RawMaterial,
    BOM,
    BOMItem,
)


class Command(BaseCommand):
    help = "Load FactoryFlow benchmark master data"

    @transaction.atomic
    def handle(self, *args, **options):

        # -----------------------------
        # PRODUCT
        # -----------------------------
        product, _ = Product.objects.update_or_create(
            sku="MUR-200",
            defaults={
                "name": "Murukku",
                "pack_size": Decimal("200"),
                "pack_unit": "G",
                "hsn_code": "2106",
                "selling_price": Decimal("50.00"),
                "gst_rate": Decimal("5.00"),
                "is_active": True,
            },
        )

        # -----------------------------
        # CUSTOMERS
        # -----------------------------
        retailer, _ = Customer.objects.update_or_create(
            name="Retailer A",
            defaults={
                "customer_type": "RETAILER",
                "address": "Dummy address, Tamil Nadu",
                "state": "Tamil Nadu",
                "state_code": "33",
                "credit_days": 30,
                "is_active": True,
            },
        )

        distributor, _ = Customer.objects.update_or_create(
            name="Distributor B",
            defaults={
                "customer_type": "DISTRIBUTOR",
                "address": "Dummy address, Karnataka",
                "state": "Karnataka",
                "state_code": "29",
                "credit_days": 30,
                "is_active": True,
            },
        )

        # -----------------------------
        # SUPPLIER
        # -----------------------------
        supplier, _ = Supplier.objects.update_or_create(
            name="Benchmark Flour Supplier",
            defaults={
                "address": "Dummy supplier address",
                "state": "Tamil Nadu",
                "state_code": "33",
                "is_active": True,
            },
        )

        # -----------------------------
        # RAW MATERIALS
        # -----------------------------
        flour, _ = RawMaterial.objects.update_or_create(
            code="RM-FLOUR",
            defaults={
                "name": "Flour",
                "category": "RAW",
                "base_unit": "KG",
                "reorder_level": Decimal("20.000"),
                "is_active": True,
            },
        )

        oil, _ = RawMaterial.objects.update_or_create(
            code="RM-OIL",
            defaults={
                "name": "Cooking Oil",
                "category": "RAW",
                "base_unit": "L",
                "reorder_level": Decimal("5.000"),
                "is_active": True,
            },
        )

        spice, _ = RawMaterial.objects.update_or_create(
            code="RM-SPICE",
            defaults={
                "name": "Salt and Spice Mix",
                "category": "RAW",
                "base_unit": "KG",
                "reorder_level": Decimal("2.000"),
                "is_active": True,
            },
        )

        pouch, _ = RawMaterial.objects.update_or_create(
            code="PK-POUCH-200",
            defaults={
                "name": "200 g Pouch",
                "category": "PACKAGING",
                "base_unit": "PCS",
                "reorder_level": Decimal("100.000"),
                "is_active": True,
            },
        )

        carton, _ = RawMaterial.objects.update_or_create(
            code="PK-CARTON",
            defaults={
                "name": "Carton (20 packets)",
                "category": "PACKAGING",
                "base_unit": "PCS",
                "reorder_level": Decimal("10.000"),
                "is_active": True,
            },
        )

        # -----------------------------
        # BILL OF MATERIALS
        # -----------------------------
        bom, _ = BOM.objects.update_or_create(
            product=product,
            version=1,
            defaults={
                "expected_yield": 200,
                "is_active": True,
            },
        )

        bom_items = [
            (flour, Decimal("40.000")),
            (oil, Decimal("10.000")),
            (spice, Decimal("1.200")),
            (pouch, Decimal("200.000")),
            (carton, Decimal("10.000")),
        ]

        for material, quantity in bom_items:
            BOMItem.objects.update_or_create(
                bom=bom,
                material=material,
                defaults={
                    "quantity_per_batch": quantity,
                },
            )

        # -----------------------------
        # SUCCESS MESSAGE
        # -----------------------------
        self.stdout.write(
            self.style.SUCCESS(
                "FactoryFlow benchmark master data loaded successfully!"
            )
        )

        self.stdout.write(f"Product: {product}")
        self.stdout.write(f"Retailer: {retailer}")
        self.stdout.write(f"Distributor: {distributor}")
        self.stdout.write(f"Supplier: {supplier}")
        self.stdout.write(f"BOM: {bom}")
        self.stdout.write(
            f"Expected production yield: {bom.expected_yield} packets"
        )
