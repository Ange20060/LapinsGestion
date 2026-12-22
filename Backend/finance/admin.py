from django.contrib import admin

from .models import FinancialCategory, FinancialTransaction


@admin.register(FinancialCategory)
class FinancialCategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "transaction_type",
        "is_active",
    )

    list_filter = (
        "transaction_type",
        "is_active",
    )

    search_fields = ("name",)


@admin.register(FinancialTransaction)
class FinancialTransactionAdmin(admin.ModelAdmin):

    list_display = (
        "description",
        "transaction_type",
        "category",
        "amount",
        "transaction_date",
        "payment_method",
    )

    list_filter = (
        "transaction_type",
        "category",
        "payment_method",
        "transaction_date",
    )

    search_fields = (
        "description",
        "reference",
        "rabbit__rabbit_code",
    )

    readonly_fields = (
        "recorded_by",
        "created_at",
        "updated_at",
    )

    date_hierarchy = "transaction_date"
