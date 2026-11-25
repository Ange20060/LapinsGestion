from django.utils import timezone
from rest_framework import serializers

from .models import Rabbit, RabbitPhoto, RabbitStatusHistory, RabbitWeight


class RabbitPhotoSerializer(serializers.ModelSerializer):
  class Meta:
    model = RabbitPhoto
    fields = [
      "id",
      "image",
      "caption",
      "is_primary",
      "uploaded_at",
    ]
    read_only_fields = ["id", "uploaded_at"]

  def validate_image(self, image):
    if image.size > 5 * 1024 * 1024:
      raise serializers.ValidationError("La photo ne doit pas dépasser 5 Mo.")
    return image


class RabbitWeightSerializer(serializers.ModelSerializer):
  recorded_by_username = serializers.CharField(
    source="recorded_by.username",
    read_only=True,
    default=None,
  )

  class Meta:
    model = RabbitWeight
    fields = [
      "id",
      "weight_grams",
      "measured_at",
      "notes",
      "recorded_by",
      "recorded_by_username",
    ]
    read_only_fields = ["id", "recorded_by", "recorded_by_username"]


class RabbitStatusHistorySerializer(serializers.ModelSerializer):
  changed_by_username = serializers.CharField(
    source="changed_by.username",
    read_only=True,
    default=None,
  )

  class Meta:
    model = RabbitStatusHistory
    fields = [
      "id",
      "previous_status",
      "new_status",
      "changed_at",
      "changed_by",
      "changed_by_username",
      "note",
    ]
    read_only_fields = fields


class RabbitListSerializer(serializers.ModelSerializer):
  latest_weight_grams = serializers.SerializerMethodField()

  class Meta:
    model = Rabbit
    fields = [
      "id",
      "rabbit_code",
      "name",
      "sex",
      "breed",
      "birth_date",
      "origin",
      "status",
      "is_archived",
      "latest_weight_grams",
      "created_at",
    ]
    read_only_fields = fields

  def get_latest_weight_grams(self, obj):
    latest_weight = obj.weights.first()
    return latest_weight.weight_grams if latest_weight else None


class RabbitDetailSerializer(serializers.ModelSerializer):
  photos = RabbitPhotoSerializer(many=True, read_only=True)
  weights = RabbitWeightSerializer(many=True, read_only=True)
  status_history = RabbitStatusHistorySerializer(many=True, read_only=True)
  latest_weight_grams = serializers.SerializerMethodField()

  class Meta:
    model = Rabbit
    fields = [
      "id",
      "rabbit_code",
      "name",
      "sex",
      "breed",
      "color",
      "birth_date",
      "origin",
      "acquisition_date",
      "acquisition_cost",
      "status",
      "father",
      "mother",
      "note",
      "is_archived",
      "archived_at",
      "latest_weight_grams",
      "photos",
      "weights",
      "status_history",
      "created_at",
      "updated_at",
    ]
    read_only_fields = [
      "id",
      "rabbit_code",
      "is_archived",
      "archived_at",
      "latest_weight_grams",
      "photos",
      "weights",
      "status_history",
      "created_at",
      "updated_at",
    ]

  def get_latest_weight_grams(self, obj):
    latest_weight = obj.weights.first()
    return latest_weight.weight_grams if latest_weight else None


class RabbitWriteSerializer(serializers.ModelSerializer):
  class Meta:
    model = Rabbit
    fields = [
      "id",
      "rabbit_code",
      "name",
      "sex",
      "breed",
      "color",
      "birth_date",
      "origin",
      "acquisition_date",
      "acquisition_cost",
      "status",
      "father",
      "mother",
      "note",
      "is_archived",
      "archived_at",
      "created_at",
      "updated_at",
    ]
    read_only_fields = [
      "id",
      "rabbit_code",
      "is_archived",
      "archived_at",
      "created_at",
      "updated_at",
    ]

  def validate(self, attrs):
    instance = self.instance
    today = timezone.localdate()
    birth_date = attrs.get(
      "birth_date",
      instance.birth_date if instance else None,
    )
    acquisition_date = attrs.get(
      "acquisition_date",
      instance.acquisition_date if instance else None,
    )
    father = attrs.get("father", instance.father if instance else None)
    mother = attrs.get("mother", instance.mother if instance else None)
    origin = attrs.get(
      "origin",
      instance.origin if instance else Rabbit.Origin.OTHER,
    )

    if birth_date and birth_date > today:
      raise serializers.ValidationError({
        "birth_date": "La date de naissance ne peut pas être dans le futur."
      })
    if acquisition_date and acquisition_date > today:
      raise serializers.ValidationError({
        "acquisition_date": "La date d'acquisition ne peut pas être dans le futur."
      })
    if birth_date and acquisition_date and birth_date > acquisition_date:
      raise serializers.ValidationError({
        "acquisition_date": "La date d'acquisition doit suivre la naissance."
      })
    if father and instance and father.pk == instance.pk:
      raise serializers.ValidationError({
        "father": "Un lapin ne peut pas être son propre père."
      })
    if mother and instance and mother.pk == instance.pk:
      raise serializers.ValidationError({
        "mother": "Un lapin ne peut pas être sa propre mère."
      })
    if father and father.sex != Rabbit.Sex.MALE:
      raise serializers.ValidationError({
        "father": "Le père doit être un mâle."
      })
    if mother and mother.sex != Rabbit.Sex.FEMALE:
      raise serializers.ValidationError({
        "mother": "La mère doit être une femelle."
      })
    if father and mother and father.pk == mother.pk:
      raise serializers.ValidationError({
        "mother": "Le père et la mère doivent être deux lapins différents."
      })
    if origin == Rabbit.Origin.BORN and not birth_date:
      raise serializers.ValidationError({
        "birth_date": "La date de naissance est obligatoire pour un lapin né dans l'élevage."
      })

    return attrs
