from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView


def health_check(_request):
    return JsonResponse({"status": "healthy", "service": "FactoryOS API", "version": "1.0.0"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/rbac/", include("apps.rbac.urls")),
    path("api/v1/audit/", include("apps.audit.urls")),
    path("api/v1/dashboard/", include("apps.dashboard.urls")),
    path("api/v1/suppliers/", include("apps.suppliers.urls")),
    path("api/v1/procurement/", include("apps.procurement.urls")),
    path("api/v1/materials/", include("apps.materials.urls")),
    path("api/v1/inventory/", include("apps.inventory.urls")),
    path("api/v1/warehouse/", include("apps.warehouse.urls")),
    path("api/v1/production/", include("apps.production.urls")),
    path("api/v1/work-orders/", include("apps.work_orders.urls")),
    path("api/v1/machines/", include("apps.machines.urls")),
    path("api/v1/maintenance/", include("apps.maintenance.urls")),
    path("api/v1/quality/", include("apps.quality.urls")),
    path("api/v1/finished-goods/", include("apps.finished_goods.urls")),
    path("api/v1/dispatch/", include("apps.dispatch.urls")),
    path("api/v1/workforce/", include("apps.workforce.urls")),
    path("api/v1/costing/", include("apps.costing.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
]
