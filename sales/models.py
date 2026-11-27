from decimal import Decimal

from django.db import models
from django.core.validators import MinValueValidator

from factory_masters.models import Customer, Product


class SalesOrder(models.Model):

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        CONFIRMED = "CONFIRMED", "Confirmed"
        DISPATCHED = "DISPATCHED", "Dispatched"
        CANCELLED = "CANCELLED", "Cancelled"

    order_number = models.CharField(
        max_length=100,
        unique=True
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="sales_orders"
    )

    order_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.order_number

    @property
    def subtotal(self):
        return sum(
            (item.line_subtotal for item in self.items.all()),
            Decimal("0.00")
        )

    @property
    def total_gst(self):
        return sum(
            (item.line_gst for item in self.items.all()),
            Decimal("0.00")
        )

    @property
    def total_amount(self):
        return self.subtotal + self.total_gst

    @property
    def total_paid(self):
        return sum(
            (payment.amount for payment in self.payments.all()),
            Decimal("0.00")
        )

    @property
    def outstanding(self):
        return self.total_amount - self.total_paid


class SalesOrderItem(models.Model):

    order = models.ForeignKey(
        SalesOrder,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="sales_items"
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    gst_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    @property
    def line_subtotal(self):
        return Decimal(self.quantity) * self.unit_price

    @property
    def line_gst(self):
        return self.line_subtotal * self.gst_rate / Decimal("100")

    @property
    def line_total(self):
        return self.line_subtotal + self.line_gst

    def __str__(self):
        return f"{self.product} x {self.quantity}"


class SalesInvoice(models.Model):

    class TaxType(models.TextChoices):
        INTRA_STATE = "INTRA_STATE", "CGST + SGST"
        INTER_STATE = "INTER_STATE", "IGST"

    order = models.OneToOneField(
        SalesOrder,
        on_delete=models.PROTECT,
        related_name="invoice"
    )

    invoice_number = models.CharField(
        max_length=100,
        unique=True
    )

    invoice_date = models.DateField()

    tax_type = models.CharField(
        max_length=20,
        choices=TaxType.choices
    )

    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    cgst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    sgst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    igst_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0
    )

    total_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.invoice_number


class SalesPayment(models.Model):

    class PaymentMethod(models.TextChoices):
        CASH = "CASH", "Cash"
        UPI = "UPI", "UPI"
        BANK = "BANK", "Bank Transfer"
        CHEQUE = "CHEQUE", "Cheque"
        OTHER = "OTHER", "Other"

    order = models.ForeignKey(
        SalesOrder,
        on_delete=models.PROTECT,
        related_name="payments"
    )

    payment_date = models.DateField()

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices
    )

    reference_number = models.CharField(
        max_length=100,
        blank=True
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.order.order_number} - {self.amount}"
