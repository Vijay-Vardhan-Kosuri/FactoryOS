from rest_framework import serializers

from .models import DispatchItem, DispatchOrder, Transporter


class TransporterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transporter
        fields = ["id", "code", "name", "contact_person", "phone", "email", "vehicle_types", "is_active"]


class DispatchItemSerializer(serializers.ModelSerializer):
    product_sku = serializers.CharField(source="product.sku", read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    batch_number = serializers.CharField(source="finished_batch.batch_number", read_only=True)
    batch_quality_status = serializers.CharField(source="finished_batch.quality_status", read_only=True)

    class Meta:
        model = DispatchItem
        fields = [
            "id", "product", "product_sku", "product_name", "finished_batch",
            "batch_number", "batch_quality_status", "quantity", "picked_quantity", "packed_quantity",
        ]


class DispatchOrderSerializer(serializers.ModelSerializer):
    items = DispatchItemSerializer(many=True, required=False)
    transporter_name = serializers.CharField(source="transporter.name", read_only=True, default=None)
    requested_by_name = serializers.CharField(source="requested_by.full_name", read_only=True, default="")

    class Meta:
        model = DispatchOrder
        fields = [
            "id", "dispatch_number", "customer_name", "customer_address", "customer_contact",
            "requested_by", "requested_by_name", "approved_by", "transporter", "transporter_name",
            "vehicle_number", "driver_name", "driver_phone", "status", "scheduled_date",
            "dispatched_at", "delivered_at", "notes", "items", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "requested_by", "approved_by", "dispatched_at", "delivered_at", "created_at", "updated_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        order = DispatchOrder.objects.create(**validated_data)
        for item in items_data:
            DispatchItem.objects.create(dispatch_order=order, **item)
        return order
