from datetime import date

from django.core.management.base import BaseCommand, CommandError

from sales.models import SalesOrder, SalesPayment
from sales.services.sales import record_sales_payment


class Command(BaseCommand):
    help = "Record a customer payment"

    def add_arguments(self, parser):
        parser.add_argument("order_number")
        parser.add_argument("amount")
        parser.add_argument("payment_date")
        parser.add_argument("payment_method")
        parser.add_argument("--reference", default="")
        parser.add_argument("--notes", default="")

    def handle(self, *args, **options):
        try:
            order = SalesOrder.objects.get(
                order_number=options["order_number"]
            )
        except SalesOrder.DoesNotExist:
            raise CommandError("Sales order not found.")

        try:
            payment_date = date.fromisoformat(
                options["payment_date"]
            )
        except ValueError:
            raise CommandError(
                "Payment date must be YYYY-MM-DD."
            )

        method = options["payment_method"].upper()

        valid_methods = [
            choice[0]
            for choice in SalesPayment.PaymentMethod.choices
        ]

        if method not in valid_methods:
            raise CommandError(
                f"Invalid method. Use: {', '.join(valid_methods)}"
            )

        try:
            payment = record_sales_payment(
                order_id=order.id,
                payment_date=payment_date,
                amount=options["amount"],
                payment_method=method,
                reference_number=options["reference"],
                notes=options["notes"],
            )
        except Exception as exc:
            raise CommandError(str(exc))

        self.stdout.write(
            self.style.SUCCESS(
                f"Payment recorded: Rs.{payment.amount}"
            )
        )
