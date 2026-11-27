from django.core.management.base import BaseCommand

from sales.models import SalesOrder


class Command(BaseCommand):
    help = "Display sales, invoice and receivables report"

    def handle(self, *args, **options):
        orders = SalesOrder.objects.select_related(
            "customer"
        ).prefetch_related(
            "items",
            "payments",
        ).order_by("order_date")

        self.stdout.write("\n" + "=" * 80)
        self.stdout.write("FACTORYFLOW - SALES & RECEIVABLES REPORT")
        self.stdout.write("=" * 80)

        total_sales = 0
        total_received = 0
        total_outstanding = 0

        for order in orders:
            if order.status != SalesOrder.Status.DISPATCHED:
                continue

            invoice = getattr(order, "invoice", None)

            if invoice is None:
                continue

            paid = order.total_paid
            outstanding = order.outstanding

            total_sales += invoice.total_amount
            total_received += paid
            total_outstanding += outstanding

            self.stdout.write(
                f"\nOrder       : {order.order_number}"
            )
            self.stdout.write(
                f"Customer    : {order.customer.name}"
            )
            self.stdout.write(
                f"Invoice     : {invoice.invoice_number}"
            )
            self.stdout.write(
                f"Subtotal    : Rs.{invoice.subtotal:.2f}"
            )
            self.stdout.write(
                f"CGST        : Rs.{invoice.cgst_amount:.2f}"
            )
            self.stdout.write(
                f"SGST        : Rs.{invoice.sgst_amount:.2f}"
            )
            self.stdout.write(
                f"IGST        : Rs.{invoice.igst_amount:.2f}"
            )
            self.stdout.write(
                f"Total        : Rs.{invoice.total_amount:.2f}"
            )
            self.stdout.write(
                f"Paid         : Rs.{paid:.2f}"
            )
            self.stdout.write(
                f"Outstanding  : Rs.{outstanding:.2f}"
            )

        self.stdout.write("\n" + "=" * 80)
        self.stdout.write("OVERALL SUMMARY")
        self.stdout.write("=" * 80)
        self.stdout.write(
            f"Total Sales     : Rs.{total_sales:.2f}"
        )
        self.stdout.write(
            f"Total Received  : Rs.{total_received:.2f}"
        )
        self.stdout.write(
            f"Total Outstanding: Rs.{total_outstanding:.2f}"
        )
        self.stdout.write("=" * 80)
