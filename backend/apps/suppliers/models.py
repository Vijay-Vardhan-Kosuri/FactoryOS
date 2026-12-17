from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class SupplierCategory(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Supplier Categories"

    def __str__(self):
        return self.name


class Supplier(models.Model):
    STATUS_CHOICES = [
        ("PENDING_VERIFICATION", "Pending Verification"),
        ("ACTIVE", "Active"),
        ("ON_HOLD", "On Hold"),
        ("BLACKLISTED", "Blacklisted"),
    ]

    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    category = models.ForeignKey(
        SupplierCategory, on_delete=models.PROTECT, related_name="suppliers"
    )
    contact_person = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=32)
    address = models.TextField()
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80, blank=True, default="")
    country = models.CharField(max_length=80, default="India")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    tax_id = models.CharField(max_length=64, blank=True, default="")
    registration_number = models.CharField(max_length=64, blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="PENDING_VERIFICATION")
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_suppliers",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=Decimal("4.00"),
        validators=[MinValueValidator(Decimal("0.00")), MaxValueValidator(Decimal("5.00"))],
    )
    payment_terms = models.CharField(max_length=64, default="Net 30")
    bank_name = models.CharField(max_length=120, blank=True, default="")
    bank_account_number = models.CharField(max_length=64, blank=True, default="")
    bank_ifsc_swift = models.CharField(max_length=32, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class SupplierMaterialCatalog(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="catalog_items")
    material = models.ForeignKey(
        "materials.RawMaterial", on_delete=models.CASCADE, related_name="supplier_catalogs"
    )
    supplier_sku = models.CharField(max_length=64, blank=True, default="")
    unit_price = models.DecimalField(max_digits=14, decimal_places=4)
    lead_time_days = models.PositiveIntegerField(default=7)
    min_order_qty = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("1.000"))
    is_preferred = models.BooleanField(default=False)

    class Meta:
        unique_together = ("supplier", "material")


class SupplierEvaluation(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name="evaluations")
    evaluator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    quality_score = models.DecimalField(max_digits=3, decimal_places=2)
    delivery_score = models.DecimalField(max_digits=3, decimal_places=2)
    price_score = models.DecimalField(max_digits=3, decimal_places=2)
    overall_score = models.DecimalField(max_digits=3, decimal_places=2, editable=False)
    comments = models.TextField(blank=True, default="")
    evaluation_date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-evaluation_date"]

    def save(self, *args, **kwargs):
        self.overall_score = (self.quality_score + self.delivery_score + self.price_score) / Decimal("3")
        super().save(*args, **kwargs)
