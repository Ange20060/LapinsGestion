from django.urls import path

from .views import DashboardBackupView, DashboardHistoryView, DashboardOverviewView


urlpatterns = [
    path(
        "overview/",
        DashboardOverviewView.as_view(),
        name="dashboard-overview"
    ),
    path("history/", DashboardHistoryView.as_view(), name="dashboard-history"),
    path("backup/", DashboardBackupView.as_view(), name="dashboard-backup"),
]
