from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError

from production.models import ProductionBatch
from production.services.costing import (
    calculate_batch_cost,
    calculate_material_variances,
)


class Command(BaseCommand):
    help = "Generate production costing and material variance report"

    def add_arguments(self, parser):
        parser.add_argument("batch_number")

    def handle(self, *args, **options):
        batch_number = options["batch_number"]

        try:
            batch = ProductionBatch.objects.get(
                batch_number=batch_number
            )
        except ProductionBatch.DoesNotExist:
            raise CommandError(
                f"Production batch {batch_number} does not exist."
            )

        if batch.status != ProductionBatch.Status.COMPLETED:
            raise CommandError(
                "Only completed production batches can be costed."
            )

        result = calculate_batch_cost(batch.id)

        costing = result["costing"]

        self.stdout.write("\n" + "=" * 65)
        self.stdout.write("FACTORYFLOW - PRODUCTION COST REPORT")
        self.stdout.write("=" * 65)

        self.stdout.write(f"Batch Number      : {batch.batch_number}")
        self.stdout.write(f"Production Date   : {batch.production_date}")
        self.stdout.write(f"Product           : {batch.bom.product}")
        self.stdout.write(f"Planned Output    : {batch.planned_output}")
        self.stdout.write(f"Actual Good Output: {batch.actual_good_output}")

        self.stdout.write("\nMATERIAL COST BREAKDOWN")
        self.stdout.write("-" * 65)

        material_cost = Decimal("0.00")

        for consumption in batch.consumptions.select_related(
            "raw_material"
        ):
            cost = consumption.actual_quantity * consumption.unit_cost
            material_cost += cost

            self.stdout.write(
                f"{consumption.raw_material.name:<25} "
                f"{consumption.actual_quantity:>10} "
                f"x Rs.{consumption.unit_cost:>10} "
                f"= Rs.{cost:>12.2f}"
            )

        self.stdout.write("-" * 65)
        self.stdout.write(
            f"Total Material Cost: Rs.{material_cost:.2f}"
        )

        self.stdout.write("\nOTHER PRODUCTION COSTS")
        self.stdout.write("-" * 65)
        self.stdout.write(
            f"Labour Cost       : Rs.{costing.labour_cost:.2f}"
        )
        self.stdout.write(
            f"Utilities Cost    : Rs.{costing.utilities_cost:.2f}"
        )
        self.stdout.write(
            f"Other Overhead    : Rs.{costing.other_overhead:.2f}"
        )

        self.stdout.write("\nTOTAL COST")
        self.stdout.write("-" * 65)
        self.stdout.write(
            f"Total Production Cost: Rs.{result['total_cost']:.2f}"
        )
        self.stdout.write(
            f"Cost Per Good Packet : Rs.{result['cost_per_unit']:.2f}"
        )

        self.stdout.write("\nMATERIAL USAGE VARIANCE")
        self.stdout.write("-" * 65)

        variances = calculate_material_variances(batch)

        self.stdout.write(
            f"{'Material':<25} {'Standard':>12} "
            f"{'Actual':>12} {'Variance':>12}"
        )

        for item in variances:
            self.stdout.write(
                f"{item['material'].name:<25} "
                f"{item['standard_quantity']:>12.3f} "
                f"{item['actual_quantity']:>12.3f} "
                f"{item['variance']:>12.3f}"
            )

        yield_loss = (
            batch.planned_output - batch.actual_good_output
        )

        yield_loss_percentage = (
            (yield_loss / batch.planned_output) * 100
            if batch.planned_output > 0
            else Decimal("0")
        )

        self.stdout.write("\nYIELD ANALYSIS")
        self.stdout.write("-" * 65)
        self.stdout.write(
            f"Planned Output : {batch.planned_output}"
        )
        self.stdout.write(
            f"Good Output   : {batch.actual_good_output}"
        )
        self.stdout.write(
            f"Output Loss   : {yield_loss}"
        )
        self.stdout.write(
            f"Yield Loss %  : {yield_loss_percentage:.2f}%"
        )

        self.stdout.write("\n" + "=" * 65)
        self.stdout.write("REPORT COMPLETED")
        self.stdout.write("=" * 65)
