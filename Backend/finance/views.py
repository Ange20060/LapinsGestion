from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError

from .models import FinancialCategory, FinancialTransaction
from .serializers import (
    FinancialCategorySerializer,
    FinancialTransactionSerializer,
    FinancialSummarySerializer,
)
from .services import (
    calculate_financial_summary,
    get_current_month_summary,
)


class FinancialCategoryViewSet(viewsets.ModelViewSet):

    queryset = FinancialCategory.objects.all()
    serializer_class = FinancialCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()

        transaction_type = self.request.query_params.get(
            "transaction_type"
        )

        if transaction_type:
            queryset = queryset.filter(
                transaction_type=transaction_type
            )

        return queryset


class FinancialTransactionViewSet(viewsets.ModelViewSet):

    queryset = FinancialTransaction.objects.select_related(
        "category",
        "rabbit",
        "recorded_by"
    ).all()

    serializer_class = FinancialTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params

        transaction_type = params.get("transaction_type")
        category_id = params.get("category")
        rabbit_id = params.get("rabbit")
        start_date = params.get("start_date")
        end_date = params.get("end_date")

        if transaction_type:
            queryset = queryset.filter(
                transaction_type=transaction_type
            )

        if category_id:
            queryset = queryset.filter(
                category_id=category_id
            )

        if rabbit_id:
            queryset = queryset.filter(
                rabbit_id=rabbit_id
            )

        if start_date:
            queryset = queryset.filter(
                transaction_date__gte=start_date
            )

        if end_date:
            queryset = queryset.filter(
                transaction_date__lte=end_date
            )

        return queryset

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


class FinancialSummaryView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")

        if start_date and end_date and start_date > end_date:
            raise ValidationError({
                "date": "La date de début doit précéder la date de fin."
            })

        summary = calculate_financial_summary(
            start_date=start_date,
            end_date=end_date
        )

        serializer = FinancialSummarySerializer(summary)

        return Response(serializer.data)


class MonthlyFinancialSummaryView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        summary = get_current_month_summary()

        serializer = FinancialSummarySerializer(summary)

        return Response(serializer.data)
