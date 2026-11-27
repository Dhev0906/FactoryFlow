import json
from decimal import Decimal

from django.shortcuts import render
from django.db.models import Sum

from factory_masters.models import Product, RawMaterial
from inventory.models import StockMovement
from production.models import ProductionBatch
from purchases.models import Purchase
from sales.models import SalesOrder


def dashboard(request):
    products = Product.objects.filter(is_active=True)
    raw_materials = RawMaterial.objects.filter(is_active=True)

    finished_stock = []
    raw_stock = []
    low_stock = []

    for product in products:
        stock = StockMovement.objects.filter(
            product=product
        ).aggregate(total=Sum("quantity"))["total"] or 0

        finished_stock.append({
            "name": product.name,
            "stock": stock,
        })

    for material in raw_materials:
        stock = StockMovement.objects.filter(
            raw_material=material
        ).aggregate(total=Sum("quantity"))["total"] or 0

        item = {
            "name": material.name,
            "stock": stock,
            "reorder": material.reorder_level,
        }

        raw_stock.append(item)

        if stock <= material.reorder_level:
            low_stock.append(item)

    completed_batches = ProductionBatch.objects.filter(status="COMPLETED")
    received_purchases = Purchase.objects.filter(status="RECEIVED")
    dispatched_orders = SalesOrder.objects.filter(status="DISPATCHED")

    total_production = completed_batches.count()
    total_purchases = received_purchases.count()
    total_sales_orders = dispatched_orders.count()

    total_sales = sum(
        (order.total_amount for order in dispatched_orders),
        Decimal("0")
    )

    outstanding = sum(
        (order.outstanding for order in dispatched_orders),
        Decimal("0")
    )

    total_finished_stock = sum(
        (item["stock"] for item in finished_stock),
        0
    )

    context = {
        "finished_stock": finished_stock,
        "finished_stock_json": json.dumps(finished_stock, default=str),
        "raw_stock": raw_stock,
        "low_stock": low_stock,
        "total_finished_stock": total_finished_stock,
        "total_production": total_production,
        "total_purchases": total_purchases,
        "total_sales_orders": total_sales_orders,
        "total_sales": total_sales,
        "outstanding": outstanding,
    }

    return render(request, "dashboard.html", context)
