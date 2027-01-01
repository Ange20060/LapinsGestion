from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter

from .models import Litter, Mating, Pregnancy, WeaningRecord
from .serializer import (
    LitterSerializer,
    MatingSerializer,
    PregnancySerializer,
    RegisterKitsSerializer,
    WeaningRecordSerializer,
)
from .service import register_litter_kits


def handle_business_error(error):
    if hasattr(error, "message_dict"):
        raise ValidationError(error.message_dict)
    raise ValidationError(error.messages)


class MatingViewSet(viewsets.ModelViewSet):
    serializer_class = MatingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Mating.objects.select_related("female", "male", "recorded_by")
        female_id = self.request.query_params.get("female")
        male_id = self.request.query_params.get("male")
        mating_status = self.request.query_params.get("status")
        if female_id:
            queryset = queryset.filter(female_id=female_id)
        if male_id:
            queryset = queryset.filter(male_id=male_id)
        if mating_status:
            queryset = queryset.filter(status=mating_status)
        return queryset


class PregnancyViewSet(viewsets.ModelViewSet):
    serializer_class = PregnancySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Pregnancy.objects.select_related("mating", "mating__female", "mating__male")
        pregnancy_status = self.request.query_params.get("status")
        female_id = self.request.query_params.get("female")
        if pregnancy_status:
            queryset = queryset.filter(status=pregnancy_status)
        if female_id:
            queryset = queryset.filter(mating__female_id=female_id)
        return queryset


class LitterViewSet(viewsets.ModelViewSet):
    serializer_class = LitterSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Litter.objects.select_related(
            "pregnancy", "pregnancy__mating", "pregnancy__mating__female",
            "pregnancy__mating__male", "recorded_by",
        )
        pregnancy_id = self.request.query_params.get("pregnancy")
        if pregnancy_id:
            queryset = queryset.filter(pregnancy_id=pregnancy_id)
        return queryset

    @action(detail=True, methods=["post"], url_path="register-kits")
    def register_kits(self, request, pk=None):
        litter = self.get_object()
        serializer = RegisterKitsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            kits = register_litter_kits(
                litter_id=litter.pk,
                sexes=serializer.validated_data.get("sexes"),
            )
        except DjangoValidationError as error:
            handle_business_error(error)
        return Response({
            "message": "Les lapereaux ont été créés dans le cheptel.",
            "count": len(kits),
            "rabbits": [{
                "id": rabbit.pk,
                "rabbit_code": rabbit.rabbit_code,
                "sex": rabbit.sex,
                "birth_date": rabbit.birth_date,
            } for rabbit in kits],
        }, status=status.HTTP_201_CREATED)


class WeaningRecordViewSet(viewsets.ModelViewSet):
    serializer_class = WeaningRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = WeaningRecord.objects.select_related("litter", "recorded_by")
        litter_id = self.request.query_params.get("litter")
        if litter_id:
            queryset = queryset.filter(litter_id=litter_id)
        return queryset


router = DefaultRouter()
router.register("matings", MatingViewSet, basename="breeding-mating")
router.register("pregnancies", PregnancyViewSet, basename="breeding-pregnancy")
router.register("litters", LitterViewSet, basename="breeding-litter")
router.register("weanings", WeaningRecordViewSet, basename="breeding-weaning")

urlpatterns = router.urls
