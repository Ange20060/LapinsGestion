from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from rabbits.models import Rabbit

from .models import (
    Mating,
    Pregnancy,
    Litter,
    WeaningRecord,
)
from .service import (
    create_mating,
    create_pregnancy,
    record_litter,
    register_litter_kits,
    record_weaning,
)


def raise_api_validation(error):
    if hasattr(error, "message_dict"):
        raise serializers.ValidationError(error.message_dict)
    raise serializers.ValidationError(error.messages)


class MatingSerializer(serializers.ModelSerializer):
    female_code = serializers.CharField(
        source="female.rabbit_code",
        read_only=True,
    )
    male_code = serializers.CharField(
        source="male.rabbit_code",
        read_only=True,
    )

    class Meta:
        model = Mating
        fields = "__all__"
        read_only_fields = [
            "recorded_by",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        try:
            return create_mating(
                female_id=validated_data["female"].pk,
                male_id=validated_data["male"].pk,
                mating_date=validated_data["mating_date"],
                recorded_by=self.context["request"].user,
                observations=validated_data.get("observations", ""),
            )
        except DjangoValidationError as error:
            raise_api_validation(error)


class PregnancySerializer(serializers.ModelSerializer):
    female_code = serializers.CharField(
        source="mating.female.rabbit_code",
        read_only=True,
    )
    male_code = serializers.CharField(
        source="mating.male.rabbit_code",
        read_only=True,
    )

    class Meta:
        model = Pregnancy
        fields = "__all__"
        read_only_fields = [
            "expected_birth_date",
            "actual_birth_date",
            "created_at",
            "updated_at",
        ]

    def create(self, validated_data):
        try:
            return create_pregnancy(
                mating_id=validated_data["mating"].pk,
                gestation_duration=validated_data.get(
                    "gestation_duration", 31
                ),
                confirmation_date=validated_data.get("confirmation_date"),
                status=validated_data.get(
                    "status", Pregnancy.Status.ONGOING
                ),
                observations=validated_data.get("observations", ""),
            )
        except DjangoValidationError as error:
            raise_api_validation(error)


class LitterSerializer(serializers.ModelSerializer):
    mother_code = serializers.CharField(
        source="pregnancy.mating.female.rabbit_code",
        read_only=True,
    )
    father_code = serializers.CharField(
        source="pregnancy.mating.male.rabbit_code",
        read_only=True,
    )
    kits_created = serializers.BooleanField(read_only=True)

    class Meta:
        model = Litter
        fields = "__all__"
        read_only_fields = [
            "recorded_by",
            "created_at",
        ]

    def create(self, validated_data):
        try:
            return record_litter(
                pregnancy_id=validated_data["pregnancy"].pk,
                birth_date=validated_data["birth_date"],
                total_born=validated_data["total_born"],
                alive_count=validated_data["alive_count"],
                stillborn_count=validated_data["stillborn_count"],
                recorded_by=self.context["request"].user,
                observations=validated_data.get("observations", ""),
            )
        except DjangoValidationError as error:
            raise_api_validation(error)


class RegisterKitsSerializer(serializers.Serializer):
    sexes = serializers.ListField(
        child=serializers.ChoiceField(
            choices=Rabbit.Sex.choices
        ),
        required=False,
    )


class WeaningRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeaningRecord
        fields = "__all__"
        read_only_fields = [
            "recorded_by",
            "created_at",
        ]

    def create(self, validated_data):
        try:
            return record_weaning(
                litter_id=validated_data["litter"].pk,
                weaning_date=validated_data["weaning_date"],
                weaned_count=validated_data["weaned_count"],
                recorded_by=self.context["request"].user,
                observations=validated_data.get("observations", ""),
            )
        except DjangoValidationError as error:
            raise_api_validation(error)
