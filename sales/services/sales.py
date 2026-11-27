from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.core.exceptions import ValidationError

from sales.models import SalesOrder, SalesInvoice
from sales.models import SalesPayment
from inventory.models import StockMovement
from inventory.services.stock import get_product_stock


@transaction.atomic
def dispatch_sales_order(order_id, invoice_number, invoice_date):
    order = SalesOrder.objects.select_for_update().get(id=order_id)

    if order.status == SalesOrder.Status.DISPATCHED:
        raise ValidationError("This order has already been dispatched.")

    if order.status == SalesOrder.Status.CANCELLED:
        raise ValidationError("Cancelled orders cannot be dispatched.")

    items = list(
        order.items.select_related("product").all()
    )

    if not items:
        raise ValidationError("Sales order has no items.")

    if SalesInvoice.objects.filter(order=order).exists():
        raise ValidationError("An invoice already exists for this order.")

    for item in items:
        if item.quantity <= 0:
            raise ValidationError("Order quantities must be positive.")

        available = get_product_stock(item.product)

        if available < item.quantity:
            raise ValidationError(
                f"Insufficient stock for {item.product}. "
                f"Available: {available}, "
                f"Required: {item.quantity}"
            )

    subtotal = order.subtotal
    total_gst = order.total_gst
    total_amount = subtotal + total_gst

    company_state_code = getattr(
        settings,
        "FACTORYFLOW_STATE_CODE",
        "33"
    )

    is_intra_state = (
        order.customer.state_code == company_state_code
    )

    if is_intra_state:
        tax_type = SalesInvoice.TaxType.INTRA_STATE
        cgst_amount = total_gst / Decimal("2")
        sgst_amount = total_gst / Decimal("2")
        igst_amount = Decimal("0.00")
    else:
        tax_type = SalesInvoice.TaxType.INTER_STATE
        cgst_amount = Decimal("0.00")
        sgst_amount = Decimal("0.00")
        igst_amount = total_gst

    invoice = SalesInvoice.objects.create(
        order=order,
        invoice_number=invoice_number,
        invoice_date=invoice_date,
        tax_type=tax_type,
        subtotal=subtotal,
        cgst_amount=cgst_amount,
        sgst_amount=sgst_amount,
        igst_amount=igst_amount,
        total_amount=total_amount,
    )

    for item in items:
        StockMovement.objects.create(
            product=item.product,
            movement_type=StockMovement.MovementType.DISPATCH,
            quantity=-Decimal(item.quantity),
            source_reference=f"SALES-{order.order_number}",
            notes=(
                f"Dispatched for sales order "
                f"{order.order_number}"
            ),
        )

    order.status = SalesOrder.Status.DISPATCHED
    order.save(update_fields=["status"])

    return invoice


@transaction.atomic
def record_sales_payment(
    order_id,
    payment_date,
    amount,
    payment_method,
    reference_number="",
    notes=""
):
    order = SalesOrder.objects.select_for_update().get(id=order_id)

    if not hasattr(order, "invoice"):
        raise ValidationError(
            "Payment cannot be recorded before invoice generation."
        )

    amount = Decimal(str(amount))

    if amount <= 0:
        raise ValidationError("Payment amount must be positive.")

    outstanding = order.outstanding

    if amount > outstanding:
        raise ValidationError(
            f"Payment exceeds outstanding balance. "
            f"Outstanding: {outstanding}"
        )

    return SalesPayment.objects.create(
        order=order,
        payment_date=payment_date,
        amount=amount,
        payment_method=payment_method,
        reference_number=reference_number,
        notes=notes,
    )
