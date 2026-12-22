from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone

from .models import FinancialTransaction


def calculate_financial_summary(start_date=None, end_date=None):

    queryset = FinancialTransaction.objects.all()

    if start_date:
        queryset = queryset.filter(
            transaction_date__gte=start_date
        )

    if end_date:
        queryset = queryset.filter(
            transaction_date__lte=end_date
        )

    income = queryset.filter(
        transaction_type="income"
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    expenses = queryset.filter(
        transaction_type="expense"
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    balance = income - expenses

    return {
        "total_income": income,
        "total_expenses": expenses,
        "balance": balance,
        "net_profit": balance,
        "period_start": start_date,
        "period_end": end_date,
    }


def get_current_month_summary():

    today = timezone.localdate()

    start_date = today.replace(day=1)

    return calculate_financial_summary(
        start_date=start_date,
        end_date=today
    )
