from rest_framework import serializers

from .models import NonConformanceReport, QualityDefect, QualityInspection, QualityInspectionPlan


class QualityInspectionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = QualityInspectionPlan
        fields = ["id", "code", "name", "inspection_type", "parameters", "is_active", "created_at"]


class QualityDefectSerializer(serializers.ModelSerializer):
    class Meta:
        model = QualityDefect
        fields = ["id", "inspection", "defect_code", "defect_name", "severity", "quantity", "description"]


class QualityInspectionSerializer(serializers.ModelSerializer):
    defects = QualityDefectSerializer(many=True, read_only=True)
    inspector_name = serializers.CharField(source="inspector.full_name", read_only=True, default="")
    material_batch_number = serializers.CharField(source="material_batch.batch_number", read_only=True, default=None)
    finished_batch_number = serializers.CharField(source="finished_batch.batch_number", read_only=True, default=None)
    production_order_number = serializers.CharField(source="production_order.order_number", read_only=True, default=None)

    class Meta:
        model = QualityInspection
        fields = [
            "id", "inspection_number", "plan", "inspection_type",
            "material_batch", "material_batch_number",
            "production_order", "production_order_number",
            "finished_batch", "finished_batch_number",
            "inspector", "inspector_name", "approved_by",
            "sample_size", "passed_quantity", "failed_quantity",
            "measurements", "status", "remarks", "defects",
            "inspected_at", "created_at",
        ]
        read_only_fields = ["id", "inspector", "approved_by", "created_at"]


class NonConformanceReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = NonConformanceReport
        fields = [
            "id", "ncr_number", "inspection", "title", "root_cause",
            "corrective_action", "preventive_action", "status",
            "assigned_to", "closed_by", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "closed_by", "created_at", "updated_at"]
