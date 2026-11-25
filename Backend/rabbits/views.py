from django.db import transaction
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Rabbit, RabbitPhoto, RabbitStatusHistory
from .serializers import (
  RabbitDetailSerializer,
  RabbitListSerializer,
  RabbitPhotoSerializer,
  RabbitStatusHistorySerializer,
  RabbitWeightSerializer,
  RabbitWriteSerializer,
)


class RabbitViewSet(viewsets.ModelViewSet):
  authentication_classes = [TokenAuthentication]
  permission_classes = [IsAuthenticated]

  def get_queryset(self):
    queryset = Rabbit.objects.select_related("father", "mother")

    if self.action == "retrieve":
      queryset = queryset.prefetch_related(
        "photos",
        "weights",
        "status_history",
      )
    elif self.action == "list":
      queryset = queryset.prefetch_related("weights")

    include_archived = (
      self.request.query_params.get("include_archived", "false").lower() == "true"
    )
    if not include_archived:
      queryset = queryset.filter(is_archived=False)

    sex = self.request.query_params.get("sex")
    rabbit_status = self.request.query_params.get("status")
    origin = self.request.query_params.get("origin")
    breed = self.request.query_params.get("breed")
    search = self.request.query_params.get("search")

    if sex:
      queryset = queryset.filter(sex=sex)
    if rabbit_status:
      queryset = queryset.filter(status=rabbit_status)
    if origin:
      queryset = queryset.filter(origin=origin)
    if breed:
      queryset = queryset.filter(breed__icontains=breed)
    if search:
      queryset = queryset.filter(
        Q(rabbit_code__icontains=search)
        | Q(name__icontains=search)
        | Q(breed__icontains=search)
        | Q(color__icontains=search)
      )

    return queryset

  def get_serializer_class(self):
    if self.action == "list":
      return RabbitListSerializer
    if self.action == "retrieve":
      return RabbitDetailSerializer
    return RabbitWriteSerializer

  def perform_create(self, serializer):
    rabbit = serializer.save()
    history = rabbit.status_history.first()
    if history:
      history.changed_by = self.request.user
      history.save(update_fields=["changed_by"])

  def perform_update(self, serializer):
    previous_status = serializer.instance.status
    rabbit = serializer.save()

    if previous_status != rabbit.status:
      history = rabbit.status_history.first()
      if history:
        history.changed_by = self.request.user
        history.save(update_fields=["changed_by"])

  def perform_destroy(self, instance):
    instance.archive()

  @action(
    detail=True,
    methods=["get", "post"],
    parser_classes=[MultiPartParser, FormParser],
    url_path="photos",
  )
  def photos(self, request, pk=None):
    rabbit = self.get_object()
    if request.method == "GET":
      serializer = RabbitPhotoSerializer(
        rabbit.photos.all(),
        many=True,
        context=self.get_serializer_context(),
      )
      return Response(serializer.data)

    serializer = RabbitPhotoSerializer(
      data=request.data,
      context=self.get_serializer_context(),
    )
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
      photo = serializer.save(rabbit=rabbit)
      if photo.is_primary:
        RabbitPhoto.objects.filter(rabbit=rabbit).exclude(pk=photo.pk).update(
          is_primary=False,
        )

    return Response(
      RabbitPhotoSerializer(
        photo,
        context=self.get_serializer_context(),
      ).data,
      status=status.HTTP_201_CREATED,
    )

  @action(
    detail=True,
    methods=["get", "post"],
    url_path="weights",
  )
  def weights(self, request, pk=None):
    rabbit = self.get_object()

    if request.method == "GET":
      serializer = RabbitWeightSerializer(rabbit.weights.all(), many=True)
      return Response(serializer.data)

    serializer = RabbitWeightSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    weight = serializer.save(rabbit=rabbit, recorded_by=request.user)

    return Response(
      RabbitWeightSerializer(weight).data,
      status=status.HTTP_201_CREATED,
    )

  @action(
    detail=True,
    methods=["get"],
    url_path="history",
  )
  def history(self, request, pk=None):
    rabbit = self.get_object()
    serializer = RabbitStatusHistorySerializer(
      rabbit.status_history.all(),
      many=True,
    )
    return Response(serializer.data)
