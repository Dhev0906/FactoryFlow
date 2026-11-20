from django.core.management.base import BaseCommand

from inventory.services.stock import (
    get_all_raw_material_stocks,
    get_all_product_stocks,
)


class Command(BaseCommand):
    help = "Display current inventory balances"

    def handle(self, *args, **options):

        self.stdout.write("\nRAW MATERIAL AND PACKAGING STOCK")
        self.stdout.write("=" * 60)

        for entry in get_all_raw_material_stocks():

            material = entry["material"]
            balance = entry["balance"]

            self.stdout.write(
                f"{material.name:<30} "
                f"{balance:>12} {material.base_unit}"
            )

        self.stdout.write("\nFINISHED GOODS STOCK")
        self.stdout.write("=" * 60)

        for entry in get_all_product_stocks():

            product = entry["product"]
            balance = entry["balance"]

            self.stdout.write(
                f"{product.name:<30} "
                f"{balance:>12} packets"
            )
