from datetime import date

from django.core.management.base import BaseCommand, CommandError

from sales.models import SalesOrder
from sales.services.sales import dispatch_sales_order


class Command(BaseCommand):
    help = "Dispatch a sales order and generate its GST invoice"

    def add_arguments(self, parser):
        parser.add_argument("order_number")
        parser.add_argument("invoice_number")
        parser.add_argument("invoice_date")

    def handle(self, *args, **options):
        order_number = options["order_number"]
        invoice_number = options["invoice_number"]

        try:
            invoice_date = date.fromisoformat(
                options["invoice_date"]
            )
        except ValueError:
            raise CommandError(
                "Invoice date must be YYYY-MM-DD."
            )

        try:
            order = SalesOrder.objects.get(
                order_number=order_number
            )
        except SalesOrder.DoesNotExist:
            raise CommandError(
                f"Order {order_number} does not exist."
            )

        try:
            invoice = dispatch_sales_order(
                order.id,
                invoice_number,
                invoice_date,
            )
        except Exception as exc:
            raise CommandError(str(exc))

        self.stdout.write(
            self.style.SUCCESS(
                f"Order dispatched successfully.\n"
                f"Invoice: {invoice.invoice_number}\n"
                f"Subtotal: Rs.{invoice.subtotal}\n"
                f"CGST: Rs.{invoice.cgst_amount}\n"
                f"SGST: Rs.{invoice.sgst_amount}\n"
                f"IGST: Rs.{invoice.igst_amount}\n"
                f"Total: Rs.{invoice.total_amount}"
            )
        )
