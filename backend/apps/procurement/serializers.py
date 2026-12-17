from rest_framework import serializers

from .models import (
    GoodsReceiptItem,
    GoodsReceiptNote,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseRequisition,
    PurchaseRequisitionItem,
    PurchaseReturn,
    SupplierQuotation,
)


class PurchaseRequisitionItemSerializer(serializers.ModelSerializer):
    material_sku = serializers.CharField(source="material.sku", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = PurchaseRequisitionItem
        fields = ["id", "material", "material_sku", "material_name", "quantity", "estimated_unit_price", "notes"]


class PurchaseRequisitionSerializer(serializers.ModelSerializer):
    items = PurchaseRequisitionItemSerializer(many=True, required=False)
    department_name = serializers.CharField(source="department.name", read_only=True)
    requested_by_name = serializers.CharField(source="requested_by.full_name", read_only=True, default="")

    class Meta:
        model = PurchaseRequisition
        fields = [
            "id", "req_number", "department", "department_name", "requested_by", "requested_by_name",
            "required_by_date", "priority", "status", "reviewed_by", "approved_by",
            "justification", "rejection_reason", "items", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "requested_by", "reviewed_by", "approved_by", "created_at", "updated_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        pr = PurchaseRequisition.objects.create(**validated_data)
        for item in items_data:
            PurchaseRequisitionItem.objects.create(requisition=pr, **item)
        return pr


class SupplierQuotationSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)

    class Meta:
        model = SupplierQuotation
        fields = [
            "id", "quotation_number", "requisition", "supplier", "supplier_name",
            "valid_until", "total_amount", "lead_time_days", "status", "notes", "created_at",
        ]


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    material_sku = serializers.CharField(source="material.sku", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = PurchaseOrderItem
        fields = [
            "id", "material", "material_sku", "material_name",
            "ordered_quantity", "received_quantity", "unit_price",
        ]


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, required=False)
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    ordered_by_name = serializers.CharField(source="ordered_by.full_name", read_only=True, default="")

    class Meta:
        model = PurchaseOrder
        fields = [
            "id", "po_number", "requisition", "supplier", "supplier_name",
            "ordered_by", "ordered_by_name", "approved_by", "order_date",
            "expected_delivery_date", "status", "total_amount", "terms",
            "items", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "ordered_by", "approved_by", "total_amount", "created_at", "updated_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        po = PurchaseOrder.objects.create(**validated_data)
        for item in items_data:
            PurchaseOrderItem.objects.create(purchase_order=po, **item)
        po.recalculate_total()
        return po


class GoodsReceiptItemSerializer(serializers.ModelSerializer):
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = GoodsReceiptItem
        fields = [
            "id", "po_item", "material", "material_name", "batch_number", "lot_number",
            "received_quantity", "accepted_quantity", "rejected_quantity", "expiry_date",
        ]


class GoodsReceiptNoteSerializer(serializers.ModelSerializer):
    items = GoodsReceiptItemSerializer(many=True, read_only=True)
    po_number = serializers.CharField(source="purchase_order.po_number", read_only=True)
    warehouse_name = serializers.CharField(source="warehouse.name", read_only=True)

    class Meta:
        model = GoodsReceiptNote
        fields = [
            "id", "grn_number", "purchase_order", "po_number", "warehouse", "warehouse_name",
            "received_by", "received_date", "status", "notes", "items", "created_at",
        ]


class PurchaseReturnSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)

    class Meta:
        model = PurchaseReturn
        fields = [
            "id", "return_number", "grn", "supplier", "supplier_name", "material",
            "material_name", "quantity", "reason", "status", "created_by", "created_at",
        ]
        read_only_fields = ["id", "created_by", "created_at"]
