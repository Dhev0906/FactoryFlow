from django.contrib import admin
from .models import StockMovement


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "movement_type",
        "raw_material",
        "product",
        "quantity",
        "source_reference",
        "created_at",
    )

    list_filter = (
        "movement_type",
        "created_at",
    )

    search_fields = (
        "source_reference",
        "raw_material__name",
        "product__name",
    )

    readonly_fields = ("created_at",)

    ordering = ("-created_at",)
