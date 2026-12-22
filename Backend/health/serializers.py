from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import HealthRecord


class HealthRecordSerializer(serializers.ModelSerializer):

    rabbit_code = serializers.CharField(
        source="rabbit.rabbit_code",
        read_only=True
    )

    rabbit_name = serializers.CharField(
        source="rabbit.name",
        read_only=True
    )

    event_type_label = serializers.CharField(
        source="get_event_type_display",
        read_only=True
    )

    status_label = serializers.CharField(
        source="get_status_display",
        read_only=True
    )

    class Meta:
        model = HealthRecord
        fields = [
            "id",
            "rabbit",
            "rabbit_code",
            "rabbit_name",
            "event_type",
            "event_type_label",
            "title",
            "event_date",
            "next_date",
            "status",
            "status_label",
            "symptoms",
            "diagnosis",
            "treatment",
            "medication",
            "dosage",
            "veterinarian",
            "cost",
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

        data = {
            "rabbit": attrs.get(
                "rabbit",
                getattr(instance, "rabbit", None)
            ),
            "event_type": attrs.get(
                "event_type",
                getattr(instance, "event_type", None)
            ),
            "title": attrs.get(
                "title",
                getattr(instance, "title", "")
            ),
            "event_date": attrs.get(
                "event_date",
                getattr(instance, "event_date", None)
            ),
            "next_date": attrs.get(
                "next_date",
                getattr(instance, "next_date", None)
            ),
            "status": attrs.get(
                "status",
                getattr(instance, "status", None)
            ),
            "cost": attrs.get(
                "cost",
                getattr(instance, "cost", 0)
            ),
        }

        temporary = HealthRecord(**data)

        try:
            temporary.clean()
        except DjangoValidationError as exc:
            raise serializers.ValidationError(
                getattr(exc, "message_dict", exc.messages)
            )

        return attrs

    def create(self, validated_data):
        validated_data["recorded_by"] = self.context[
            "request"
        ].user

        return super().create(validated_data)
