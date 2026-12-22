from django.contrib import admin

from .models import (
    Building,
    Cage,
    Compartment,
    RabbitCageAssignment,
    CageCleaning,
)


class CompartmentInline(admin.TabularInline):
    model = Compartment
    extra = 1
    readonly_fields = ["code"]


@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = [
        "code",
        "name",
        "location",
        "is_active",
    ]

    search_fields = ["code", "name", "location"]


@admin.register(Cage)
class CageAdmin(admin.ModelAdmin):
    list_display = [
        "code",
        "name",
        "building",
        "status",
    ]

    list_filter = ["status", "building"]
    search_fields = ["code", "name"]

    inlines = [CompartmentInline]

    readonly_fields = ["code", "created_at", "updated_at"]


@admin.register(Compartment)
class CompartmentAdmin(admin.ModelAdmin):
    list_display = [
        "code",
        "cage",
        "name",
        "capacity",
        "occupied_count",
        "available_places",
        "effective_status",
    ]

    list_filter = ["status", "cage"]
    search_fields = ["code", "name"]

    readonly_fields = ["code", "created_at"]


@admin.register(RabbitCageAssignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = [
        "rabbit",
        "compartment",
        "started_at",
        "ended_at",
        "assigned_by",
    ]

    list_filter = ["compartment__cage", "started_at"]
    search_fields = [
        "rabbit__rabbit_code",
        "compartment__code",
    ]

    readonly_fields = [
        "rabbit",
        "compartment",
        "started_at",
        "ended_at",
        "assigned_by",
        "reason",
        "notes",
    ]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CageCleaning)
class CageCleaningAdmin(admin.ModelAdmin):
    list_display = [
        "cage",
        "compartment",
        "cleaning_type",
        "performed_at",
        "performed_by",
    ]

    list_filter = ["cleaning_type", "performed_at"]
    search_fields = ["cage__code", "observations"]

    readonly_fields = ["created_at"]
