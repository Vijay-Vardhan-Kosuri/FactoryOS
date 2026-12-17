from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    GoodsReceiptNoteViewSet,
    PurchaseOrderViewSet,
    PurchaseRequisitionViewSet,
    PurchaseReturnViewSet,
    SupplierQuotationViewSet,
)

router = DefaultRouter()
router.register("requisitions", PurchaseRequisitionViewSet, basename="purchase-requisitions")
router.register("quotations", SupplierQuotationViewSet, basename="supplier-quotations")
router.register("purchase-orders", PurchaseOrderViewSet, basename="purchase-orders")
router.register("grns", GoodsReceiptNoteViewSet, basename="goods-receipt-notes")
router.register("returns", PurchaseReturnViewSet, basename="purchase-returns")

urlpatterns = [
    path("", include(router.urls)),
]
