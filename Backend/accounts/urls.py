from django.urls import path

from .views import (SetupView, LogoutView, LoginView, ChangePinView)


urlpatterns = [
    path('login/', LoginView.as_view(), name='account-login'),
    path('logout/', LogoutView.as_view(), name='account-logout'),
    path('setup/', SetupView.as_view(), name='account-setup'),
    path('change-pin/', ChangePinView.as_view(), name='account-change-pin'),
]
