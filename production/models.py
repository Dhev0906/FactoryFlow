from django.db import models
from factory_masters.models import BOM, RawMaterial


class ProductionBatch(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        COMPLETED = "COMPLETED", "Completed"

    batch_number = models.CharField(max_length=100, unique=True)

    bom = models.ForeignKey(
        BOM,
        on_delete=models.PROTECT,
        related_name="production_batches"
    )

    production_date = models.DateField()

    planned_output = models.DecimalField(
        max_digits=12,
        decimal_places=3
    )

    actual_good_output = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.batch_number


class ProductionConsumption(models.Model):
    batch = models.ForeignKey(
        ProductionBatch,
        on_delete=models.CASCADE,
        related_name="consumptions"
    )

    raw_material = models.ForeignKey(
        RawMaterial,
        on_delete=models.PROTECT,
        related_name="production_consumptions"
    )

    actual_quantity = models.DecimalField(
        max_digits=14,
        decimal_places=3
    )

    unit_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    @property
    def total_cost(self):
        return self.actual_quantity * self.unit_cost

    def __str__(self):
        return (
            f"{self.batch.batch_number} - "
            f"{self.raw_material} - "
            f"{self.actual_quantity}"
        )


class ProductionCost(models.Model):
    batch = models.OneToOneField(
        ProductionBatch,
        on_delete=models.CASCADE,
        related_name="costing"
    )

    labour_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    utilities_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    other_overhead = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_material_cost(self):
        return sum(
            consumption.total_cost
            for consumption in self.batch.consumptions.all()
        )

    @property
    def total_production_cost(self):
        return (
            self.total_material_cost
            + self.labour_cost
            + self.utilities_cost
            + self.other_overhead
        )

    @property
    def cost_per_unit(self):
        output = self.batch.actual_good_output

        if output <= 0:
            return 0

        return self.total_production_cost / output

    def __str__(self):
        return f"Costing - {self.batch.batch_number}"
