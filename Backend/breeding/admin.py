from django.contrib import admin

from .models import (
    Mating,
    Pregnancy,
    Litter,
    WeaningRecord,
)


@admin.register(Mating)
class MatingAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "female",
        "male",
        "mating_date",
        "status",
    )
    list_filter = ("status", "mating_date")
    search_fields = (
        "female__rabbit_code",
        "male__rabbit_code",
    )
    date_hierarchy = "mating_date"


@admin.register(Pregnancy)
class PregnancyAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "mating",
        "expected_birth_date",
        "actual_birth_date",
        "status",
    )
    list_filter = ("status",)
    search_fields = (
        "mating__female__rabbit_code",
        "mating__male__rabbit_code",
    )


class WeaningInline(admin.StackedInline):
    model = WeaningRecord
    extra = 0
    max_num = 1


@admin.register(Litter)
class LitterAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "birth_date",
        "total_born",
        "alive_count",
        "stillborn_count",
        "kits_created",
    )
    list_filter = ("birth_date", "kits_created")
    inlines = [WeaningInline]


@admin.register(WeaningRecord)
class WeaningRecordAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "litter",
        "weaning_date",
        "weaned_count",
    )
    list_filter = ("weaning_date",)
