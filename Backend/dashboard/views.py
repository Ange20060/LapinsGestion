import json

from django.core import serializers as django_serializers
from django.http import JsonResponse
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

from .services import get_dashboard_history, get_dashboard_overview
from .serializers import DashboardHistorySerializer, DashboardOverviewSerializer


class DashboardBackupView(APIView):
    """Authenticated business-data export without users, PIN hashes or tokens."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        from breeding.models import Litter, Mating, Pregnancy, WeaningRecord
        from cages.models import Building, Cage, CageCleaning, Compartment, RabbitCageAssignment
        from feeding.models import FeedMovement, FeedType
        from finance.models import FinancialCategory, FinancialTransaction
        from health.models import HealthRecord
        from rabbits.models import Rabbit, RabbitPhoto, RabbitStatusHistory, RabbitWeight

        models = [
            Rabbit, RabbitPhoto, RabbitWeight, RabbitStatusHistory,
            Building, Cage, Compartment, RabbitCageAssignment, CageCleaning,
            Mating, Pregnancy, Litter, WeaningRecord, FeedType, FeedMovement,
            HealthRecord, FinancialCategory, FinancialTransaction,
        ]
        records = []
        for model in models:
            records.extend(json.loads(django_serializers.serialize("json", model.objects.all())))
        return JsonResponse({
            "application": "LapinsGestion",
            "generated_at": timezone.now().isoformat(),
            "records": records,
        })


class DashboardOverviewView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        data = get_dashboard_overview()

        serializer = DashboardOverviewSerializer(data)

        return Response(serializer.data)


class DashboardHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            months = int(request.query_params.get("months", 6))
        except (TypeError, ValueError):
            months = 6
        serializer = DashboardHistorySerializer(get_dashboard_history(months))
        return Response(serializer.data)
