from django.contrib import admin

from .models import (
    Product,
    Customer,
    Supplier,
    RawMaterial,
    BOM,
    BOMItem,
)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "sku",
        "name",
        "pack_size",
        "pack_unit",
        "selling_price",
        "gst_rate",
        "is_active",
    )

    search_fields = ("sku", "name")
    list_filter = ("pack_unit", "gst_rate", "is_active")


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "customer_type",
        "state",
        "state_code",
        "gstin",
        "is_active",
    )

    search_fields = ("name", "gstin", "phone")
    list_filter = ("customer_type", "state", "is_active")


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "state",
        "gstin",
        "phone",
        "is_active",
    )

    search_fields = ("name", "gstin")
    list_filter = ("state", "is_active")


@admin.register(RawMaterial)
class RawMaterialAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "name",
        "category",
        "base_unit",
        "reorder_level",
        "is_active",
    )

    search_fields = ("code", "name")
    list_filter = ("category", "base_unit", "is_active")


class BOMItemInline(admin.TabularInline):
    model = BOMItem
    extra = 1


@admin.register(BOM)
class BOMAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "version",
        "expected_yield",
        "is_active",
    )

    list_filter = ("is_active",)
    inlines = [BOMItemInline]
