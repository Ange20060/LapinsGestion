from rest_framework import serializers
from .models import (Cage, Building, Compartment, RabbitCageAssignment, CageCleaning)

class BuildingSerializer(serializers.ModelSerializer):
    cage_count = serializers.IntegerField(source="cages.count", read_only=True)
    class Meta:
        model = Building
        fields = ["id","code","name","location","description","is_active","cage_count","created_at","updated_at"]
        read_only_fields = ["id","code","created_at","updated_at", "cage_count"]

class CageSerializer(serializers.ModelSerializer):
        building_name = serializers.CharField(source="building.name", read_only=True)

        compartment_count = serializers.IntegerField(read_only=True)
        occupied_compartment = serializers.IntegerField(read_only=True)
        total_capacity = serializers.IntegerField(read_only=True)
        current_occupancy = serializers.IntegerField(read_only=True)

        class Meta:
            model = Cage
            fields = ["id","code","building","building_name","name","status","description","compartment_count","occupied_compartment","total_capacity","current_occupancy","created_at","updated_at"]
            read_only_fields = ["id","code","created_at","updated_at"]

        def validate_status(self, value):
            if self.instance and value != Cage.Status.ACTIVE :
                if self.instance.current_occupancy > 0:
                  raise serializers.ValidationError("Déplacé tous les lapins avant de rendre la cage indisponible.")
            return value

class CompartmentSerializer(serializers.ModelSerializer):
        cage_name = serializers.CharField(source="cage.name", read_only=True)
        cage_code = serializers.CharField(source="cage.code", read_only=True)

        occupied_count = serializers.IntegerField(read_only=True)
        available_places = serializers.IntegerField(read_only=True)   # et non available_capacity
        effective_status = serializers.CharField(read_only=True)



        class Meta:
            model = Compartment
            fields = [
                        "id", "code", "cage", "cage_name", "cage_code", "name",
                        "capacity", "status", "occupied_count", "available_places",
                        "effective_status", "created_at",
                    ]
            read_only_fields = ["id", "code", "occupied_count", "available_places", "effective_status", "created_at"]

        def validate_capacity(self, value):
            if not 1 <= value <= 3:
                raise serializers.ValidationError("La capacité doit être comprise entre 1 et 3.")
            return value

        def validate_status(self, value):
            instance = self.instance
            if instance and instance.occupied_count > 0 and value != Compartment.Status.AVAILABLE:
                raise serializers.ValidationError("Impossible de changer le statut d'une cage occupée à disponible.")
            return value

        def validate(self, attrs):
            attrs = super().validate(attrs)
            capacity = attrs.get(
                "capacity",
                self.instance.capacity if self.instance else 1
            )
            if self.instance and capacity < self.instance.occupied_count:
                raise serializers.ValidationError({
                    "capacity": "La capacité ne peut pas être inférieure au nombre de lapins présents."
                })

            return attrs

class RabbitCageAssignmentSerializer(serializers.ModelSerializer):
    rabbit_code = serializers.CharField(source="rabbit.rabbit_code", read_only=True)
    cage_code = serializers.CharField(source="compartment.cage.code", read_only=True)

    class Meta:
        model = RabbitCageAssignment
        fields = [
            "id", "rabbit", "rabbit_code", "compartment", "cage_code",
            "started_at", "ended_at", "is_current",
            "reason", "notes", "assigned_by",
        ]
        read_only_fields = ["id", "started_at", "ended_at", "assigned_by", "is_current"]

    def create(self, validated_data):
        from django.core.exceptions import ValidationError as DjangoValidationError
        from rest_framework.exceptions import ValidationError

        from .services import assign_rabbit

        try:
            return assign_rabbit(
                rabbit_id=validated_data["rabbit"].pk,
                compartment_id=validated_data["compartment"].pk,
                assigned_by=self.context["request"].user,
                reason=validated_data.get("reason", ""),
                notes=validated_data.get("notes", ""),
            )
        except DjangoValidationError as error:
            if hasattr(error, "message_dict"):
                raise ValidationError(error.message_dict)
            raise ValidationError(error.messages)
class TransferSerializer(serializers.Serializer):
        destination_id = serializers.IntegerField(min_value=1)
        reason = serializers.CharField(max_length=255, required=False, allow_blank=True, default="Transfert")
        notes = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")

class CageCleaningSerializer(serializers.ModelSerializer):
        cage_code = serializers.CharField(source="cage.code", read_only=True)

        compartment_code = serializers.CharField(source="compartment.code", read_only=True, default=0)

        performed_by_username = serializers.CharField(source="performed_by.username", read_only=True, default="none")

        class Meta:
            model = CageCleaning
        fields = ["id", "cage", "compartment", "cleaning_type", "observations", "performed_at", "performed_by", "compartment_code", "cage_code", "performed_by_username", "created_at"]
        read_only_fields = ["id", "performed_at", "performed_by", "created_at", "compartment_code", "cage_code", "performed_by_username"]

        def validate(self, attrs):
            cage = attrs.get("cage")
            compartment = attrs.get("compartment")
            if compartment and cage and compartment.cage_id != cage.id:
                raise serializers.ValidationError({"compartment": "Le compartiment sélectionné n'appartient pas à la cage."})
            return attrs
        def create(self, validated_data):
            return CageCleaning.objects.create( **validated_data, performed_by=self.context["request"].user
            )
