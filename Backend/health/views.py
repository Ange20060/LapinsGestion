from django.core.exceptions import ValidationError as DjangoValidationError

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import HealthRecord
from .serializers import HealthRecordSerializer
from .services import (
    complete_health_record,
    cancel_health_record
)


class HealthRecordViewSet(viewsets.ModelViewSet):

    queryset = HealthRecord.objects.select_related(
        "rabbit",
        "recorded_by"
    ).all()

    serializer_class = HealthRecordSerializer

    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        rabbit_id = self.request.query_params.get("rabbit")
        event_type = self.request.query_params.get("event_type")
        record_status = self.request.query_params.get("status")

        if rabbit_id:
            queryset = queryset.filter(rabbit_id=rabbit_id)

        if event_type:
            queryset = queryset.filter(event_type=event_type)

        if record_status:
            queryset = queryset.filter(status=record_status)

        return queryset

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        try:
            record = complete_health_record(pk)

        except DjangoValidationError as exc:
            return Response(
                {"detail": exc.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            self.get_serializer(record).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        try:
            record = cancel_health_record(pk)

        except DjangoValidationError as exc:
            return Response(
                {"detail": exc.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            self.get_serializer(record).data,
            status=status.HTTP_200_OK
        )
