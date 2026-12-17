from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class Transporter(models.Model):
    code = models.CharField(max_length=24, unique=True)
    name = models.CharField(max_length=140)
    contact_person = models.CharField(max_length=120)
    phone = models.CharField(max_length=32)
    email = models.EmailField(blank=True, default="")
    vehicle_types = models.CharField(max_length=160, default="20ft Container, 10T Truck")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.code} - {self.name}"


class DispatchOrder(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PENDING_APPROVAL", "Pending Approval"),
        ("APPROVED", "Approved"),
        ("PICKING", "Picking"),
        ("PACKED", "Packed"),
        ("DISPATCHED", "Dispatched"),
        ("DELIVERED", "Delivered"),
        ("CANCELLED", "Cancelled"),
    ]

    dispatch_number = models.CharField(max_length=40, unique=True, db_index=True)
    customer_name = models.CharField(max_length=160)
    customer_address = models.TextField()
    customer_contact = models.CharField(max_length=120, blank=True, default="")
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="requested_dispatches"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_dispatches"
    )
    transporter = models.ForeignKey(
        Transporter, on_delete=models.SET_NULL, null=True, blank=True, related_name="dispatch_orders"
    )
    vehicle_number = models.CharField(max_length=40, blank=True, default="")
    driver_name = models.CharField(max_length=100, blank=True, default="")
    driver_phone = models.CharField(max_length=32, blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="DRAFT", db_index=True)
    scheduled_date = models.DateField(default=timezone.localdate)
    dispatched_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.dispatch_number


class DispatchItem(models.Model):
    dispatch_order = models.ForeignKey(DispatchOrder, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("finished_goods.FinishedProduct", on_delete=models.PROTECT)
    finished_batch = models.ForeignKey(
        "finished_goods.FinishedGoodsBatch", on_delete=models.PROTECT, related_name="dispatch_items"
    )
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    picked_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    packed_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
