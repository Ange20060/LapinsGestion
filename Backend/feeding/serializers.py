from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import FeedType, FeedMovement
from .services import register_purchase, register_consumption


class FeedTypeSerializer(serializers.ModelSerializer):
    stock_value = serializers.ReadOnlyField()
    is_low_stock = serializers.ReadOnlyField()

    class Meta:
        model = FeedType
        fields = [
            "id",
            "name",
            "description",
            "current_stock",
            "average_cost",
            "stock_value",
            "minimum_stock",
            "is_low_stock",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "current_stock",
            "average_cost",
            "stock_value",
            "is_low_stock",
            "created_at",
            "updated_at",
        ]


class FeedMovementSerializer(serializers.ModelSerializer):
    feed_name = serializers.CharField(
        source="feed_type.name",
        read_only=True
    )
    movement_label = serializers.CharField(
        source="get_movement_type_display",
        read_only=True
    )

    class Meta:
        model = FeedMovement
        fields = [
            "id",
            "feed_type",
            "feed_name",
            "movement_type",
            "movement_label",
            "quantity",
            "unit_cost",
            "total_cost",
            "movement_date",
            "supplier",
            "notes",
            "recorded_by",
            "created_at",
        ]


class FeedPurchaseSerializer(serializers.Serializer):
    feed_type = serializers.PrimaryKeyRelatedField(
        queryset=FeedType.objects.all()
    )
    quantity = serializers.DecimalField(
        max_digits=12, decimal_places=3, min_value=0.001
    )
    unit_cost = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=0
    )
    movement_date = serializers.DateField()
    supplier = serializers.CharField(
        max_length=150, required=False, allow_blank=True
    )
    notes = serializers.CharField(required=False, allow_blank=True)

    def create(self, validated_data):
        user = self.context["request"].user
        try:
            return register_purchase(
                feed_type_id=validated_data["feed_type"].pk,
                quantity=validated_data["quantity"],
                unit_cost=validated_data["unit_cost"],
                movement_date=validated_data["movement_date"],
                supplier=validated_data.get("supplier", ""),
                notes=validated_data.get("notes", ""),
                recorded_by=user
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages)


class FeedConsumptionSerializer(serializers.Serializer):
    feed_type = serializers.PrimaryKeyRelatedField(
        queryset=FeedType.objects.all()
    )
    quantity = serializers.DecimalField(
        max_digits=12, decimal_places=3, min_value=0.001
    )
    movement_date = serializers.DateField()
    notes = serializers.CharField(required=False, allow_blank=True)

    def create(self, validated_data):
        user = self.context["request"].user
        try:
            return register_consumption(
                feed_type_id=validated_data["feed_type"].pk,
                quantity=validated_data["quantity"],
                movement_date=validated_data["movement_date"],
                notes=validated_data.get("notes", ""),
                recorded_by=user
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages)
