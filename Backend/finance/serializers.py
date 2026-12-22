from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import FinancialCategory, FinancialTransaction


class FinancialCategorySerializer(serializers.ModelSerializer):

    transaction_type_label = serializers.CharField(
        source="get_transaction_type_display",
        read_only=True
    )

    class Meta:
        model = FinancialCategory
        fields = [
            "id",
            "name",
            "transaction_type",
            "transaction_type_label",
            "description",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["created_at"]


class FinancialTransactionSerializer(serializers.ModelSerializer):

    category_name = serializers.CharField(
        source="category.name",
        read_only=True
    )

    rabbit_code = serializers.CharField(
        source="rabbit.rabbit_code",
        read_only=True
    )

    transaction_type_label = serializers.CharField(
        source="get_transaction_type_display",
        read_only=True
    )

    payment_method_label = serializers.CharField(
        source="get_payment_method_display",
        read_only=True
    )

    class Meta:
        model = FinancialTransaction
        fields = [
            "id",
            "category",
            "category_name",
            "transaction_type",
            "transaction_type_label",
            "amount",
            "transaction_date",
            "description",
            "payment_method",
            "payment_method_label",
            "rabbit",
            "rabbit_code",
            "reference",
            "notes",
            "recorded_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "recorded_by",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        instance = self.instance

        category = attrs.get(
            "category",
            getattr(instance, "category", None)
        )

        transaction_type = attrs.get(
            "transaction_type",
            getattr(instance, "transaction_type", None)
        )

        if category and transaction_type:
            if category.transaction_type != transaction_type:
                raise serializers.ValidationError({
                    "category": (
                        "Cette catégorie ne correspond pas "
                        "au type d'opération."
                    )
                })

        return attrs

    def create(self, validated_data):
        validated_data["recorded_by"] = self.context[
            "request"
        ].user

        return super().create(validated_data)


class FinancialSummarySerializer(serializers.Serializer):

    total_income = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )

    total_expenses = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )

    balance = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )

    net_profit = serializers.DecimalField(
        max_digits=16,
        decimal_places=2
    )

    period_start = serializers.DateField(
        allow_null=True
    )

    period_end = serializers.DateField(
        allow_null=True
    )
