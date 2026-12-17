import uuid
from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework import decorators, response, status, viewsets

from apps.audit.services import log_audit_event
from apps.inventory.services import record_inventory_transaction
from apps.materials.models import MaterialBatch
from apps.rbac.permissions import HasModulePermission
from apps.warehouse.models import Warehouse

from .models import (
    GoodsReceiptItem,
    GoodsReceiptNote,
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseRequisition,
    PurchaseReturn,
    SupplierQuotation,
)
from .serializers import (
    GoodsReceiptNoteSerializer,
    PurchaseOrderSerializer,
    PurchaseRequisitionSerializer,
    PurchaseReturnSerializer,
    SupplierQuotationSerializer,
)


class PurchaseRequisitionViewSet(viewsets.ModelViewSet):
    queryset = PurchaseRequisition.objects.select_related("department", "requested_by").prefetch_related("items").all()
    serializer_class = PurchaseRequisitionSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "procurement.view",
        "POST": "procurement.create",
        "PUT": "procurement.update",
        "PATCH": "procurement.update",
        "DELETE": "procurement.delete",
    }
    filterset_fields = ["status", "priority", "department"]
    search_fields = ["req_number", "justification"]

    def perform_create(self, serializer):
        pr = serializer.save(requested_by=self.request.user)
        log_audit_event(
            action="CREATE", module="procurement", actor=self.request.user,
            entity_type="PurchaseRequisition", entity_id=pr.id, entity_repr=pr.req_number,
        )

    @decorators.action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        pr = self.get_object()
        if pr.status != "DRAFT":
            return response.Response({"error": "Only DRAFT requisitions can be submitted."}, status=status.HTTP_400_BAD_REQUEST)
        pr.status = "SUBMITTED"
        pr.save(update_fields=["status"])
        return response.Response(PurchaseRequisitionSerializer(pr).data)

    @decorators.action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        pr = self.get_object()
        if pr.status != "SUBMITTED":
            return response.Response({"error": "Only SUBMITTED requisitions can be reviewed."}, status=status.HTTP_400_BAD_REQUEST)
        pr.status = "REVIEWED"
        pr.reviewed_by = request.user
        pr.save(update_fields=["status", "reviewed_by"])
        return response.Response(PurchaseRequisitionSerializer(pr).data)

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def approve(self, request, pk=None):
        self.permission_required = "procurement.approve"
        self.check_permissions(request)
        pr = self.get_object()
        if pr.status not in ("SUBMITTED", "REVIEWED"):
            return response.Response({"error": "Requisition must be submitted or reviewed before approval."}, status=status.HTTP_400_BAD_REQUEST)
        pr.status = "APPROVED"
        pr.approved_by = request.user
        pr.save(update_fields=["status", "approved_by"])
        log_audit_event(
            action="APPROVAL", module="procurement", actor=request.user,
            entity_type="PurchaseRequisition", entity_id=pr.id, entity_repr=pr.req_number,
        )
        return response.Response(PurchaseRequisitionSerializer(pr).data)

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def reject(self, request, pk=None):
        self.permission_required = "procurement.approve"
        self.check_permissions(request)
        pr = self.get_object()
        pr.status = "REJECTED"
        pr.rejection_reason = request.data.get("reason", "")
        pr.save(update_fields=["status", "rejection_reason"])
        log_audit_event(
            action="REJECTION", module="procurement", actor=request.user,
            entity_type="PurchaseRequisition", entity_id=pr.id, entity_repr=pr.req_number,
            changes={"reason": pr.rejection_reason},
        )
        return response.Response(PurchaseRequisitionSerializer(pr).data)

    @decorators.action(detail=True, methods=["post"], url_path="convert-to-po")
    @transaction.atomic
    def convert_to_po(self, request, pk=None):
        pr = self.get_object()
        if pr.status != "APPROVED":
            return response.Response({"error": "Only APPROVED requisitions can be converted to PO."}, status=status.HTTP_400_BAD_REQUEST)
        supplier_id = request.data.get("supplier_id")
        if not supplier_id:
            return response.Response({"error": "supplier_id is required."}, status=status.HTTP_400_BAD_REQUEST)
        po = PurchaseOrder.objects.create(
            po_number=f"PO-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}",
            requisition=pr,
            supplier_id=supplier_id,
            ordered_by=request.user,
            expected_delivery_date=request.data.get("expected_delivery_date", pr.required_by_date),
            status="PENDING_APPROVAL",
        )
        for item in pr.items.all():
            PurchaseOrderItem.objects.create(
                purchase_order=po,
                material=item.material,
                ordered_quantity=item.quantity,
                unit_price=item.estimated_unit_price or item.material.standard_cost,
            )
        po.recalculate_total()
        pr.status = "CONVERTED"
        pr.save(update_fields=["status"])
        return response.Response(PurchaseOrderSerializer(po).data, status=status.HTTP_201_CREATED)


class SupplierQuotationViewSet(viewsets.ModelViewSet):
    queryset = SupplierQuotation.objects.select_related("requisition", "supplier").all()
    serializer_class = SupplierQuotationSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "procurement.view",
        "POST": "procurement.create",
        "PUT": "procurement.update",
        "PATCH": "procurement.update",
        "DELETE": "procurement.delete",
    }
    filterset_fields = ["requisition", "supplier", "status"]


class PurchaseOrderViewSet(viewsets.ModelViewSet):
    queryset = PurchaseOrder.objects.select_related("supplier", "ordered_by", "requisition").prefetch_related("items").all()
    serializer_class = PurchaseOrderSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "procurement.view",
        "POST": "procurement.create",
        "PUT": "procurement.update",
        "PATCH": "procurement.update",
        "DELETE": "procurement.delete",
    }
    filterset_fields = ["status", "supplier"]
    search_fields = ["po_number", "supplier__name"]

    def perform_create(self, serializer):
        po = serializer.save(ordered_by=self.request.user)
        log_audit_event(
            action="CREATE", module="procurement", actor=self.request.user,
            entity_type="PurchaseOrder", entity_id=po.id, entity_repr=po.po_number,
        )

    @decorators.action(detail=True, methods=["post"], permission_classes=[HasModulePermission])
    def approve(self, request, pk=None):
        self.permission_required = "procurement.approve"
        self.check_permissions(request)
        po = self.get_object()
        if po.status not in ("DRAFT", "PENDING_APPROVAL"):
            return response.Response({"error": "PO cannot be approved in its current state."}, status=status.HTTP_400_BAD_REQUEST)
        po.status = "APPROVED"
        po.approved_by = request.user
        po.save(update_fields=["status", "approved_by"])
        log_audit_event(
            action="APPROVAL", module="procurement", actor=request.user,
            entity_type="PurchaseOrder", entity_id=po.id, entity_repr=po.po_number,
        )
        return response.Response(PurchaseOrderSerializer(po).data)

    @decorators.action(detail=True, methods=["post"], url_path="send-to-supplier")
    def send_to_supplier(self, request, pk=None):
        po = self.get_object()
        if po.status != "APPROVED":
            return response.Response({"error": "PO must be APPROVED before sending."}, status=status.HTTP_400_BAD_REQUEST)
        po.status = "SENT_TO_SUPPLIER"
        po.save(update_fields=["status"])
        return response.Response(PurchaseOrderSerializer(po).data)

    @decorators.action(detail=True, methods=["post"], url_path="receive-goods")
    @transaction.atomic
    def receive_goods(self, request, pk=None):
        """
        Workflow A step 6: Warehouse records goods receipt (supports partial receipt),
        creates MaterialBatch in PENDING_INSPECTION (or PASSED if auto_accept=True for trusted flow),
        and logs InventoryTransaction.
        """
        po = self.get_object()
        if po.status not in ("APPROVED", "SENT_TO_SUPPLIER", "PARTIALLY_RECEIVED"):
            return response.Response(
                {"error": "PO must be approved/sent before receiving goods."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        warehouse_id = request.data.get("warehouse_id")
        warehouse = Warehouse.objects.filter(id=warehouse_id).first() if warehouse_id else Warehouse.objects.filter(warehouse_type="RAW_MATERIAL").first()
        if not warehouse:
            return response.Response({"error": "Valid warehouse_id is required."}, status=status.HTTP_400_BAD_REQUEST)

        items_payload = request.data.get("items", [])
        if not items_payload:
            return response.Response({"error": "At least one receipt item is required."}, status=status.HTTP_400_BAD_REQUEST)

        grn = GoodsReceiptNote.objects.create(
            grn_number=f"GRN-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}",
            purchase_order=po,
            warehouse=warehouse,
            received_by=request.user,
            notes=request.data.get("notes", ""),
            status="PENDING_QC",
        )

        auto_pass = bool(request.data.get("auto_pass_qc", False))
        for row in items_payload:
            po_item = PurchaseOrderItem.objects.select_for_update().get(
                id=row["po_item_id"], purchase_order=po
            )
            qty = Decimal(str(row["received_quantity"]))
            if qty <= 0:
                continue
            batch_no = row.get("batch_number") or f"BAT-{timezone.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:5].upper()}"
            GoodsReceiptItem.objects.create(
                grn=grn,
                po_item=po_item,
                material=po_item.material,
                batch_number=batch_no,
                lot_number=row.get("lot_number", ""),
                received_quantity=qty,
                accepted_quantity=qty if auto_pass else Decimal("0.000"),
                expiry_date=row.get("expiry_date") or None,
            )
            po_item.received_quantity += qty
            po_item.save(update_fields=["received_quantity"])

            batch = MaterialBatch.objects.create(
                material=po_item.material,
                batch_number=batch_no,
                lot_number=row.get("lot_number", ""),
                supplier=po.supplier,
                expiry_date=row.get("expiry_date") or None,
                initial_quantity=qty,
                remaining_quantity=qty,
                unit_cost=po_item.unit_price,
                quality_status="PASSED" if auto_pass else "PENDING_INSPECTION",
                warehouse=warehouse,
            )
            record_inventory_transaction(
                transaction_type="STOCK_IN",
                warehouse=warehouse,
                material=po_item.material,
                material_batch=batch,
                quantity=qty,
                balance_after=batch.remaining_quantity,
                unit_cost=po_item.unit_price,
                reference_type="GRN",
                reference_id=grn.id,
                notes=f"Goods received from PO {po.po_number}",
                performed_by=request.user,
            )

        all_received = all(
            item.received_quantity >= item.ordered_quantity
            for item in PurchaseOrderItem.objects.filter(purchase_order=po)
        )
        po.status = "RECEIVED" if all_received else "PARTIALLY_RECEIVED"
        po.save(update_fields=["status"])

        log_audit_event(
            action="CREATE", module="procurement", actor=request.user,
            entity_type="GoodsReceiptNote", entity_id=grn.id, entity_repr=grn.grn_number,
        )
        return response.Response(GoodsReceiptNoteSerializer(grn).data, status=status.HTTP_201_CREATED)


class GoodsReceiptNoteViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = GoodsReceiptNote.objects.select_related("purchase_order", "warehouse", "received_by").prefetch_related("items").all()
    serializer_class = GoodsReceiptNoteSerializer
    permission_classes = [HasModulePermission]
    permission_required = "procurement.view"
    filterset_fields = ["status", "purchase_order", "warehouse"]
    search_fields = ["grn_number", "purchase_order__po_number"]


class PurchaseReturnViewSet(viewsets.ModelViewSet):
    queryset = PurchaseReturn.objects.select_related("grn", "supplier", "material").all()
    serializer_class = PurchaseReturnSerializer
    permission_classes = [HasModulePermission]
    permission_map = {
        "GET": "procurement.view",
        "POST": "procurement.create",
        "PUT": "procurement.update",
        "PATCH": "procurement.update",
        "DELETE": "procurement.delete",
    }

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
