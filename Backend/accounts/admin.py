from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


# Register your models here.
@admin.register(User)
class CustomUserAdmin(UserAdmin):
  exclude =(
    "pin_hash",
    "failed_pin_attempts"
    "pin_locked_until",
  )
  list_display = (
    "username",
    "is_active",
    "is_staff",
    "date_joined",
  )
  readonly_fields = (
    'last_login',
    'date_joined',
    )  # Rendre ces champs en lecture seule dans l'admin
