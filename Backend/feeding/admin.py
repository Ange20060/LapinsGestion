from django.contrib import admin
from .models import FeedType, FeedMovement


@admin.register(FeedType)
class FeedTypeAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "current_stock",
        "average_cost",
        "minimum_stock",
        "is_active",
    )
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(FeedMovement)
class FeedMovementAdmin(admin.ModelAdmin):
    list_display = (
        "feed_type",
        "movement_type",
        "quantity",
        "unit_cost",
        "total_cost",
        "movement_date",
    )
    list_filter = ("movement_type", "movement_date", "feed_type")
    search_fields = ("feed_type__name", "supplier")
    readonly_fields = (
        "feed_type",
        "movement_type",
        "quantity",
        "unit_cost",
        "total_cost",
        "movement_date",
        "supplier",
        "notes",
        "recorded_by",
        "created_at",
    )
