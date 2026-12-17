from django.urls import path

from .views import ReportCatalogView, ReportGenerateView

urlpatterns = [
    path("catalog/", ReportCatalogView.as_view(), name="report-catalog"),
    path("<str:report_type>/", ReportGenerateView.as_view(), name="report-generate"),
]
