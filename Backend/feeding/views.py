from rest_framework import viewsets, generics, permissions
from rest_framework.response import Response
from rest_framework import status

from .models import FeedType, FeedMovement
from .serializers import (
    FeedTypeSerializer,
    FeedMovementSerializer,
    FeedPurchaseSerializer,
    FeedConsumptionSerializer,
)


class FeedTypeViewSet(viewsets.ModelViewSet):
    queryset = FeedType.objects.all()
    serializer_class = FeedTypeSerializer
    permission_classes = [permissions.IsAuthenticated]


class FeedMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = FeedMovement.objects.select_related(
        "feed_type", "recorded_by"
    ).all()
    serializer_class = FeedMovementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        feed_type = self.request.query_params.get("feed_type")
        movement_type = self.request.query_params.get("movement_type")

        if feed_type:
            queryset = queryset.filter(feed_type_id=feed_type)

        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)

        return queryset


class FeedPurchaseView(generics.GenericAPIView):
    serializer_class = FeedPurchaseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(
            data=request.data,
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        movement = serializer.save()

        return Response(
            FeedMovementSerializer(movement).data,
            status=status.HTTP_201_CREATED
        )


class FeedConsumptionView(generics.GenericAPIView):
    serializer_class = FeedConsumptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(
            data=request.data,
            context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        movement = serializer.save()

        return Response(
            FeedMovementSerializer(movement).data,
            status=status.HTTP_201_CREATED
        )
    