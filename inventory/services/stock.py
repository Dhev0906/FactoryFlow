from decimal import Decimal
from django.db.models import Sum

from inventory.models import StockMovement


def get_raw_material_stock(raw_material):
    result = StockMovement.objects.filter(
        raw_material=raw_material
    ).aggregate(
        total=Sum("quantity")
    )

    return result["total"] or Decimal("0.000")


def get_product_stock(product):
    result = StockMovement.objects.filter(
        product=product
    ).aggregate(
        total=Sum("quantity")
    )

    return result["total"] or Decimal("0.000")


def get_all_raw_material_stocks():
    from factory_masters.models import RawMaterial

    materials = RawMaterial.objects.filter(is_active=True)

    results = []

    for material in materials:
        results.append({
            "material": material,
            "balance": get_raw_material_stock(material),
        })

    return results


def get_all_product_stocks():
    from factory_masters.models import Product

    products = Product.objects.filter(is_active=True)

    results = []

    for product in products:
        results.append({
            "product": product,
            "balance": get_product_stock(product),
        })

    return results
