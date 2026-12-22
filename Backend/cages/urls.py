""" from django.db.models import Count, Q
from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError

from .models import (
    Building,
    Cage,
    Compartment,
    RabbitCageAssignment,
    CageCleaning,
)

from .serializers import (
    BuildingSerializer,
    CageSerializer,
    CompartmentSerializer,
    RabbitCageAssignmentSerializer,
    CageCleaningSerializer,
    TransferSerializer,
)

from .services import transfer_rabbit


def handle_business_error(error):
    if isinstance(error, DjangoValidationError):
        detail = error.message_dict if hasattr(error, "message_dict") else error.messages
        raise ValidationError(detail)

    raise error


class BuildingViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]
    serializer_class = BuildingSerializer

    def get_queryset(self):
        return Building.objects.annotate(
            cage_count=Count("cages")
        )


class CageViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]
    serializer_class = CageSerializer

    def get_queryset(self):
        queryset = Cage.objects.select_related("building").prefetch_related(
            "compartments__assignments"
        )

        building = self.request.query_params.get("building")
        cage_status = self.request.query_params.get("status")

        if building:
            queryset = queryset.filter(building_id=building)

        if cage_status:
            queryset = queryset.filter(status=cage_status)

        return queryset

    @action(detail=True, methods=["get"])
    def compartments(self, request, pk=None):

        cage = self.get_object()

        compartments = cage.compartments.select_related(
            "cage"
        ).prefetch_related("assignments")

        serializer = CompartmentSerializer(
            compartments,
            many=True,
        )

        return Response(serializer.data)


class CompartmentViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]
    serializer_class = CompartmentSerializer

    def get_queryset(self):
        queryset = Compartment.objects.select_related(
            "cage",
            "cage__building",
        ).prefetch_related("assignments")

        cage = self.request.query_params.get("cage")
        compartment_status = self.request.query_params.get("status")

        if cage:
            queryset = queryset.filter(cage_id=cage)

        if compartment_status:
            queryset = queryset.filter(status=compartment_status)

        return queryset


class AssignmentViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]
    serializer_class = RabbitCageAssignmentSerializer

    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = RabbitCageAssignment.objects.select_related(
            "rabbit",
            "compartment",
            "compartment__cage",
            "assigned_by",
        )

        current = self.request.query_params.get("current")

        if current == "true":
            queryset = queryset.filter(ended_at__isnull=True)

        elif current == "false":
            queryset = queryset.filter(ended_at__isnull=False)

        rabbit = self.request.query_params.get("rabbit")

        if rabbit:
            queryset = queryset.filter(rabbit_id=rabbit)

        return queryset

    @action(detail=True, methods=["post"])
    def transfer(self, request, pk=None):

        assignment = self.get_object()

        if not assignment.is_current:
            return Response(
                {"detail": "Cette affectation n'est plus active."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            new_assignment = transfer_rabbit(
                rabbit_id=assignment.rabbit_id,
                destination_id=serializer.validated_data["destination_id"],
                assigned_by=request.user,
                reason=serializer.validated_data["reason"],
                notes=serializer.validated_data["notes"],
            )

        except DjangoValidationError as error:
            handle_business_error(error)

        return Response(
            RabbitCageAssignmentSerializer(new_assignment).data,
            status=status.HTTP_201_CREATED,
        )


class CageCleaningViewSet(viewsets.ModelViewSet):

    permission_classes = [IsAuthenticated]
    serializer_class = CageCleaningSerializer

    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        queryset = CageCleaning.objects.select_related(
            "cage",
            "compartment",
            "performed_by",
        )

        cage = self.request.query_params.get("cage")

        if cage:
            queryset = queryset.filter(cage_id=cage)

        return queryset
 """
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("buildings", views.BuildingViewSet, basename="building")
router.register("cages", views.CageViewSet, basename="cage")
router.register("compartments", views.CompartmentViewSet, basename="compartment")
router.register("assignments", views.AssignmentViewSet, basename="assignment")
router.register("cleanings", views.CageCleaningViewSet, basename="cleaning")

urlpatterns = router.urls
