from rest_framework.routers import DefaultRouter
from .views import RabbitViewSet


router = DefaultRouter()

router.register(
  r"",
  RabbitViewSet,
  basename="rabbit",
)
urlpatterns = router.urls
