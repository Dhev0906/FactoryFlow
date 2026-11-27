from django.contrib import admin

from .models import Purchase, PurchaseItem


class PurchaseItemInline(admin.TabularInline):
    model = PurchaseItem
    extra = 1


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):

    list_display = (
        "invoice_number",
        "supplier",
        "purchase_date",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "purchase_date",
    )

    search_fields = (
        "invoice_number",
        "supplier__name",
    )

    inlines = [PurchaseItemInline]


@admin.register(PurchaseItem)
class PurchaseItemAdmin(admin.ModelAdmin):

    list_display = (
        "purchase",
        "raw_material",
        "quantity",
        "unit_price",
    )

    search_fields = (
        "purchase__invoice_number",
        "raw_material__name",
    )
