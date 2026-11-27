from django.contrib import admin

from sales.models import (
    SalesOrder,
    SalesOrderItem,
    SalesInvoice,
    SalesPayment,
)


class SalesOrderItemInline(admin.TabularInline):
    model = SalesOrderItem
    extra = 1


@admin.register(SalesOrder)
class SalesOrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_number",
        "customer",
        "order_date",
        "status",
    )

    list_filter = (
        "status",
        "order_date",
    )

    search_fields = (
        "order_number",
        "customer__name",
    )

    inlines = [SalesOrderItemInline]


@admin.register(SalesOrderItem)
class SalesOrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "product",
        "quantity",
        "unit_price",
        "gst_rate",
    )

    search_fields = (
        "order__order_number",
        "product__name",
    )


@admin.register(SalesInvoice)
class SalesInvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number",
        "order",
        "invoice_date",
        "tax_type",
        "subtotal",
        "total_amount",
    )

    search_fields = (
        "invoice_number",
        "order__order_number",
        "order__customer__name",
    )


@admin.register(SalesPayment)
class SalesPaymentAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "payment_date",
        "amount",
        "payment_method",
        "reference_number",
    )

    list_filter = (
        "payment_method",
        "payment_date",
    )

    search_fields = (
        "order__order_number",
        "reference_number",
    )
