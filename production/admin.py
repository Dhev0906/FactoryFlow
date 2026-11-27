from django.contrib import admin

from production.models import (
    ProductionBatch,
    ProductionConsumption,
    ProductionCost,
)


class ProductionConsumptionInline(admin.TabularInline):
    model = ProductionConsumption
    extra = 0
    fields = (
        "raw_material",
        "actual_quantity",
        "unit_cost",
    )


@admin.register(ProductionBatch)
class ProductionBatchAdmin(admin.ModelAdmin):
    list_display = (
        "batch_number",
        "bom",
        "production_date",
        "planned_output",
        "actual_good_output",
        "status",
    )

    list_filter = (
        "status",
        "production_date",
    )

    search_fields = (
        "batch_number",
    )

    inlines = [ProductionConsumptionInline]


@admin.register(ProductionConsumption)
class ProductionConsumptionAdmin(admin.ModelAdmin):
    list_display = (
        "batch",
        "raw_material",
        "actual_quantity",
        "unit_cost",
    )

    list_filter = (
        "raw_material",
    )

    search_fields = (
        "batch__batch_number",
        "raw_material__name",
    )


@admin.register(ProductionCost)
class ProductionCostAdmin(admin.ModelAdmin):
    list_display = (
        "batch",
        "labour_cost",
        "utilities_cost",
        "other_overhead",
    )

    search_fields = (
        "batch__batch_number",
    )
