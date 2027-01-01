from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView
)


def api_home(request):
    return JsonResponse({
        "application": "LapinsGestion",
        "message": "Bienvenue sur l'API LapinsGestion.",
        "version": "1.0.0",
        "status": "operational",
    })


urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/", api_home, name="api-home"),

    path("api/auth/", include("accounts.urls")),

    path("api/rabbits/", include("rabbits.urls")),

    path("api/cages/", include("cages.urls")),

    path("api/breeding/", include("breeding.urls")),

    path("api/feeding/", include("feeding.urls")),

    path("api/health/", include("health.urls")),

    path("api/finance/", include("finance.urls")),

    path("api/dashboard/", include("dashboard.urls")),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),

    path("api/docs/",SpectacularSwaggerView.as_view(url_name="schema"),name="swagger-ui",),

    path("api/redoc/",SpectacularRedocView.as_view(url_name="schema"),name="redoc")
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
