from django.contrib import admin

from .models import HealthRecord


@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):

    list_display = (
        "rabbit",
        "title",
        "event_type",
        "event_date",
        "next_date",
        "status",
        "cost",
    )

    list_filter = (
        "event_type",
        "status",
        "event_date",
    )

    search_fields = (
        "rabbit__rabbit_code",
        "rabbit__name",
        "title",
        "medication",
        "diagnosis",
    )

    readonly_fields = (
        "recorded_by",
        "created_at",
        "updated_at",
    )

    date_hierarchy = "event_date"
