from django.core.management.base import BaseCommand, CommandError

from purchases.models import Purchase
from purchases.services.receiving import receive_purchase
from django.core.exceptions import ValidationError


class Command(BaseCommand):

    help = "Receive a purchase and update inventory"

    def add_arguments(self, parser):

        parser.add_argument(
            "purchase_id",
            type=int,
            help="ID of the purchase to receive",
        )

    def handle(self, *args, **options):

        purchase_id = options["purchase_id"]

        try:
            purchase = Purchase.objects.get(
                id=purchase_id
            )
        except Purchase.DoesNotExist:
            raise CommandError(
                f"Purchase with ID {purchase_id} not found."
            )

        try:
            received_purchase = receive_purchase(
                purchase_id
            )

        except ValidationError as error:
            raise CommandError(str(error))

        self.stdout.write(
            self.style.SUCCESS(
                f"Purchase {received_purchase.invoice_number} "
                "successfully received."
            )
        )
