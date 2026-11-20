from decimal import Decimal

from django.db import models
from django.core.validators import MinValueValidator


class Product(models.Model):

    sku = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)

    pack_size = models.DecimalField(
        max_digits=10,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))]
    )

    pack_unit = models.CharField(
        max_length=10,
        choices=[
            ("G", "Gram"),
            ("KG", "Kilogram"),
            ("ML", "Millilitre"),
            ("L", "Litre"),
        ],
        default="G"
    )

    hsn_code = models.CharField(max_length=20)

    selling_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )

    gst_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("5.00")
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} {self.pack_size} {self.pack_unit}"

    class Meta:
        ordering = ["name"]


class Customer(models.Model):

    class CustomerType(models.TextChoices):
        RETAILER = "RETAILER", "Retailer"
        DISTRIBUTOR = "DISTRIBUTOR", "Distributor"

    name = models.CharField(max_length=150)

    customer_type = models.CharField(
        max_length=20,
        choices=CustomerType.choices
    )

    gstin = models.CharField(max_length=15, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)

    address = models.TextField()
    state = models.CharField(max_length=50)
    state_code = models.CharField(max_length=2)

    credit_days = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.customer_type})"

    class Meta:
        ordering = ["name"]


class Supplier(models.Model):

    name = models.CharField(max_length=150)
    gstin = models.CharField(max_length=15, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)

    address = models.TextField()
    state = models.CharField(max_length=50)
    state_code = models.CharField(max_length=2)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


class RawMaterial(models.Model):

    class Category(models.TextChoices):
        RAW = "RAW", "Raw Material"
        PACKAGING = "PACKAGING", "Packaging Material"

    class Unit(models.TextChoices):
        KG = "KG", "Kilogram"
        LITRE = "L", "Litre"
        PIECE = "PCS", "Piece"

    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)

    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )

    base_unit = models.CharField(
        max_length=10,
        choices=Unit.choices
    )

    reorder_level = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=Decimal("0.000")
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.base_unit})"

    class Meta:
        ordering = ["name"]


class BOM(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="boms"
    )

    version = models.PositiveIntegerField(default=1)

    expected_yield = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product} - BOM Version {self.version}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["product", "version"],
                name="unique_product_bom_version"
            )
        ]


class BOMItem(models.Model):

    bom = models.ForeignKey(
        BOM,
        on_delete=models.CASCADE,
        related_name="items"
    )

    material = models.ForeignKey(
        RawMaterial,
        on_delete=models.PROTECT,
        related_name="bom_usages"
    )

    quantity_per_batch = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["bom", "material"],
                name="unique_material_per_bom"
            )
        ]

    def __str__(self):
        return (
            f"{self.material.name}: "
            f"{self.quantity_per_batch} "
            f"{self.material.base_unit}"
        )
