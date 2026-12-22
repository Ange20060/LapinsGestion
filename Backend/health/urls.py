from rest_framework.routers import DefaultRouter

from .views import HealthRecordViewSet

router = DefaultRouter()

router.register(
    "records",
    HealthRecordViewSet,
    basename="health-record"
)

urlpatterns = router.urls
