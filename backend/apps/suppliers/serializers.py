from rest_framework import serializers

from apps.rbac.engine import has_permission, is_super_admin

from .models import Supplier, SupplierCategory, SupplierEvaluation, SupplierMaterialCatalog


class SupplierCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SupplierCategory
        fields = ["id", "code", "name", "description"]


class SupplierMaterialCatalogSerializer(serializers.ModelSerializer):
    supplier_name = serializers.CharField(source="supplier.name", read_only=True)
    material_name = serializers.CharField(source="material.name", read_only=True)
    material_sku = serializers.CharField(source="material.sku", read_only=True)

    class Meta:
        model = SupplierMaterialCatalog
        fields = [
            "id", "supplier", "supplier_name", "material", "material_sku",
            "material_name", "supplier_sku", "unit_price", "lead_time_days",
            "min_order_qty", "is_preferred",
        ]


class SupplierEvaluationSerializer(serializers.ModelSerializer):
    evaluator_name = serializers.CharField(source="evaluator.full_name", read_only=True, default="")

    class Meta:
        model = SupplierEvaluation
        fields = [
            "id", "supplier", "evaluator", "evaluator_name",
            "quality_score", "delivery_score", "price_score", "overall_score",
            "comments", "evaluation_date",
        ]
        read_only_fields = ["id", "evaluator", "overall_score", "evaluation_date"]


class SupplierSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    verified_by_name = serializers.CharField(source="verified_by.full_name", read_only=True, default=None)

    class Meta:
        model = Supplier
        fields = [
            "id", "code", "name", "category", "category_name", "contact_person",
            "email", "phone", "address", "city", "state", "country", "postal_code",
            "tax_id", "registration_number", "status", "is_verified", "verified_by",
            "verified_by_name", "verified_at", "rating", "payment_terms",
            "bank_name", "bank_account_number", "bank_ifsc_swift", "notes",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "is_verified", "verified_by", "verified_at", "created_at", "updated_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        request = self.context.get("request")
        user = getattr(request, "user", None)
        can_view_payment = bool(
            user
            and (
                is_super_admin(user)
                or has_permission(user, "costing.view")
                or has_permission(user, "suppliers.approve")
            )
        )
        if not can_view_payment:
            acct = data.get("bank_account_number") or ""
            data["bank_account_number"] = f"****{acct[-4:]}" if len(acct) >= 4 else "RESTRICTED"
            data["bank_ifsc_swift"] = "RESTRICTED"
        return data
