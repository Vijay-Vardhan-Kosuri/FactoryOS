from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone


class PurchaseRequisition(models.Model):
    PRIORITY_CHOICES = [("LOW", "Low"), ("MEDIUM", "Medium"), ("HIGH", "High"), ("URGENT", "Urgent")]
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("SUBMITTED", "Submitted"),
        ("REVIEWED", "Reviewed"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
        ("CONVERTED", "Converted to PO"),
    ]

    req_number = models.CharField(max_length=40, unique=True, db_index=True)
    department = models.ForeignKey("accounts.Department", on_delete=models.PROTECT, related_name="requisitions")
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="requested_prs"
    )
    required_by_date = models.DateField()
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="MEDIUM")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_prs"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_prs"
    )
    justification = models.TextField(blank=True, default="")
    rejection_reason = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.req_number


class PurchaseRequisitionItem(models.Model):
    requisition = models.ForeignKey(PurchaseRequisition, on_delete=models.CASCADE, related_name="items")
    material = models.ForeignKey("materials.RawMaterial", on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    estimated_unit_price = models.DecimalField(max_digits=14, decimal_places=4, default=Decimal("0.0000"))
    notes = models.CharField(max_length=255, blank=True, default="")


class SupplierQuotation(models.Model):
    STATUS_CHOICES = [
        ("RECEIVED", "Received"),
        ("SHORTLISTED", "Shortlisted"),
        ("SELECTED", "Selected"),
        ("REJECTED", "Rejected"),
    ]

    quotation_number = models.CharField(max_length=40, unique=True)
    requisition = models.ForeignKey(
        PurchaseRequisition, on_delete=models.CASCADE, related_name="quotations"
    )
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="quotations")
    valid_until = models.DateField()
    total_amount = models.DecimalField(max_digits=16, decimal_places=2)
    lead_time_days = models.PositiveIntegerField(default=7)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="RECEIVED")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["total_amount", "lead_time_days"]


class PurchaseOrder(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("PENDING_APPROVAL", "Pending Approval"),
        ("APPROVED", "Approved"),
        ("SENT_TO_SUPPLIER", "Sent to Supplier"),
        ("PARTIALLY_RECEIVED", "Partially Received"),
        ("RECEIVED", "Received"),
        ("CANCELLED", "Cancelled"),
    ]

    po_number = models.CharField(max_length=40, unique=True, db_index=True)
    requisition = models.ForeignKey(
        PurchaseRequisition, on_delete=models.SET_NULL, null=True, blank=True, related_name="purchase_orders"
    )
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT, related_name="purchase_orders")
    ordered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="created_pos"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_pos"
    )
    order_date = models.DateField(default=timezone.localdate)
    expected_delivery_date = models.DateField()
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="DRAFT")
    total_amount = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal("0.00"))
    terms = models.TextField(blank=True, default="Net 30. Standard quality inspection applies.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def recalculate_total(self):
        total = sum(
            (item.ordered_quantity * item.unit_price for item in self.items.all()),
            Decimal("0.00"),
        )
        self.total_amount = total
        self.save(update_fields=["total_amount"])

    def __str__(self):
        return self.po_number


class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.CASCADE, related_name="items")
    material = models.ForeignKey("materials.RawMaterial", on_delete=models.PROTECT)
    ordered_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    received_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    unit_price = models.DecimalField(max_digits=14, decimal_places=4)


class GoodsReceiptNote(models.Model):
    STATUS_CHOICES = [
        ("PENDING_QC", "Pending Quality Inspection"),
        ("INSPECTED", "Inspected"),
        ("COMPLETED", "Completed"),
    ]

    grn_number = models.CharField(max_length=40, unique=True, db_index=True)
    purchase_order = models.ForeignKey(PurchaseOrder, on_delete=models.PROTECT, related_name="grns")
    warehouse = models.ForeignKey("warehouse.Warehouse", on_delete=models.PROTECT, related_name="grns")
    received_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    received_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING_QC")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class GoodsReceiptItem(models.Model):
    grn = models.ForeignKey(GoodsReceiptNote, on_delete=models.CASCADE, related_name="items")
    po_item = models.ForeignKey(PurchaseOrderItem, on_delete=models.PROTECT, related_name="receipt_items")
    material = models.ForeignKey("materials.RawMaterial", on_delete=models.PROTECT)
    batch_number = models.CharField(max_length=64)
    lot_number = models.CharField(max_length=64, blank=True, default="")
    received_quantity = models.DecimalField(max_digits=14, decimal_places=3)
    accepted_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    rejected_quantity = models.DecimalField(max_digits=14, decimal_places=3, default=Decimal("0.000"))
    expiry_date = models.DateField(null=True, blank=True)


class PurchaseReturn(models.Model):
    STATUS_CHOICES = [
        ("INITIATED", "Initiated"),
        ("SHIPPED", "Shipped to Supplier"),
        ("CREDITED", "Credit Note Received"),
    ]

    return_number = models.CharField(max_length=40, unique=True)
    grn = models.ForeignKey(GoodsReceiptNote, on_delete=models.PROTECT, related_name="returns")
    supplier = models.ForeignKey("suppliers.Supplier", on_delete=models.PROTECT)
    material = models.ForeignKey("materials.RawMaterial", on_delete=models.PROTECT)
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="INITIATED")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
