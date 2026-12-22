from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    FeedTypeViewSet,
    FeedMovementViewSet,
    FeedPurchaseView,
    FeedConsumptionView,
)

router = DefaultRouter()
router.register("types", FeedTypeViewSet, basename="feed-type")
router.register("movements", FeedMovementViewSet, basename="feed-movement")

urlpatterns = [
    path("", include(router.urls)),
    path("purchases/", FeedPurchaseView.as_view(), name="feed-purchase"),
    path(
        "consumptions/",
        FeedConsumptionView.as_view(),
        name="feed-consumption"
    ),
]
