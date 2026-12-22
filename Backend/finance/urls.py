from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    FinancialCategoryViewSet,
    FinancialTransactionViewSet,
    FinancialSummaryView,
    MonthlyFinancialSummaryView,
)

router = DefaultRouter()

router.register(
    "categories",
    FinancialCategoryViewSet,
    basename="financial-category"
)

router.register(
    "transactions",
    FinancialTransactionViewSet,
    basename="financial-transaction"
)

urlpatterns = [
    path("", include(router.urls)),

    path(
        "summary/",
        FinancialSummaryView.as_view(),
        name="financial-summary"
    ),

    path(
        "summary/monthly/",
        MonthlyFinancialSummaryView.as_view(),
        name="monthly-financial-summary"
    ),
]
