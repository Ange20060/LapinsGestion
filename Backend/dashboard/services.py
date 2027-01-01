from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum, F, Q
from django.utils import timezone

from rabbits.models import Rabbit
from cages.models import Compartment, RabbitCageAssignment
from breeding.models import Litter, Pregnancy
from feeding.models import FeedType
from health.models import HealthRecord
from finance.models import FinancialTransaction
from feeding.models import FeedMovement


def get_dashboard_history(months=6):
    """Return monthly facts and a merged activity feed from persisted records."""
    today = timezone.localdate()
    first = today.replace(day=1)
    starts = []
    cursor = first
    for _ in range(max(1, min(months, 24))):
        starts.append(cursor)
        cursor = (cursor - timedelta(days=1)).replace(day=1)
    starts.reverse()

    history = []
    for index, month_start in enumerate(starts):
        next_month = starts[index + 1] if index + 1 < len(starts) else (
            (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
        )
        month_transactions = FinancialTransaction.objects.filter(
            transaction_date__gte=month_start,
            transaction_date__lt=next_month,
        )
        history.append({
            "month": month_start.strftime("%Y-%m"),
            "rabbit_registrations": Rabbit.objects.filter(
                created_at__date__gte=month_start,
                created_at__date__lt=next_month,
                is_archived=False,
            ).count(),
            "births": Litter.objects.filter(
                birth_date__gte=month_start,
                birth_date__lt=next_month,
            ).aggregate(total=Sum("alive_count"))["total"] or 0,
            "income": month_transactions.filter(
                transaction_type="income"
            ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00"),
            "expenses": month_transactions.filter(
                transaction_type="expense"
            ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00"),
            "feed_consumption_kg": FeedMovement.objects.filter(
                movement_type=FeedMovement.MovementType.CONSUMPTION,
                movement_date__gte=month_start,
                movement_date__lt=next_month,
            ).aggregate(total=Sum("quantity"))["total"] or Decimal("0.000"),
        })

    activities = []
    for rabbit in Rabbit.objects.filter(is_archived=False).order_by("-created_at")[:12]:
        activities.append({"kind": "rabbit", "label": "Lapin ajouté", "detail": rabbit.rabbit_code, "occurred_at": rabbit.created_at})
    for litter in Litter.objects.select_related("pregnancy__mating__female").order_by("-created_at")[:12]:
        activities.append({"kind": "birth", "label": "Naissance enregistrée", "detail": f"{litter.alive_count} lapereaux · {litter.pregnancy.mating.female.rabbit_code}", "occurred_at": litter.created_at})
    for assignment in RabbitCageAssignment.objects.select_related("rabbit", "compartment").order_by("-started_at")[:12]:
        activities.append({"kind": "cage", "label": "Affectation de cage", "detail": f"{assignment.rabbit.rabbit_code} · {assignment.compartment.code}", "occurred_at": assignment.started_at})
    for movement in FeedMovement.objects.select_related("feed_type").order_by("-created_at")[:12]:
        activities.append({"kind": "feeding", "label": movement.get_movement_type_display(), "detail": f"{movement.feed_type.name} · {movement.quantity} kg", "occurred_at": movement.created_at})
    for record in HealthRecord.objects.select_related("rabbit").order_by("-created_at")[:12]:
        activities.append({"kind": "health", "label": "Soin sanitaire", "detail": f"{record.rabbit.rabbit_code} · {record.title}", "occurred_at": record.created_at})
    for transaction in FinancialTransaction.objects.order_by("-created_at")[:12]:
        activities.append({"kind": "finance", "label": "Transaction", "detail": transaction.description, "occurred_at": transaction.created_at})
    activities.sort(key=lambda item: item["occurred_at"], reverse=True)
    for item in activities:
        item["occurred_at"] = item["occurred_at"].isoformat()

    return {"months": history, "recent_activity": activities[:20]}


def get_dashboard_overview():

    today = timezone.localdate()
    month_start = today.replace(day=1)
    next_month = (
        month_start.replace(day=28) + timedelta(days=4)
    ).replace(day=1)

    # --------------------------------------------------
    # 1. CHEPTEL
    # --------------------------------------------------

    rabbits = Rabbit.objects.filter(is_archived=False)

    total_rabbits = rabbits.count()

    active_rabbits = rabbits.filter(status="active").count()
    sold_rabbits = rabbits.filter(status="sold").count()
    deceased_rabbits = rabbits.filter(status="deceased").count()
    missing_rabbits = rabbits.filter(status="missing").count()
    culled_rabbits = rabbits.filter(status="culled").count()

    male_rabbits = rabbits.filter(sex="male").count()
    female_rabbits = rabbits.filter(sex="female").count()
    unknown_sex = rabbits.filter(sex="unknown").count()

    # --------------------------------------------------
    # 2. REPRODUCTION
    # --------------------------------------------------

    births_this_month = Litter.objects.filter(
        birth_date__gte=month_start,
        birth_date__lt=next_month
    ).aggregate(
        total=Sum("alive_count")
    )["total"] or 0

    litters_this_month = Litter.objects.filter(
        birth_date__gte=month_start,
        birth_date__lt=next_month
    ).count()

    upcoming_births = Pregnancy.objects.filter(
        expected_birth_date__gte=today,
        expected_birth_date__lte=today + timedelta(days=30),
        status__in=["ongoing", "confirmed"]
    ).count()

    # --------------------------------------------------
    # 3. CAGES
    # --------------------------------------------------

    total_compartments = Compartment.objects.count()

    total_capacity = Compartment.objects.aggregate(
        total=Sum("capacity")
    )["total"] or 0

    occupied_compartments = (
        Compartment.objects.annotate(
            occupied_count=Count(
                "assignments",
                filter=Q(assignments__ended_at__isnull=True)
            )
        ).filter(occupied_count__gt=0).count()
    )

    occupied_places = RabbitCageAssignment.objects.filter(
        ended_at__isnull=True
    ).count()

    available_places = max(total_capacity - occupied_places, 0)

    occupancy_rate = (
        round((occupied_places / total_capacity) * 100, 2)
        if total_capacity > 0 else 0
    )

    # --------------------------------------------------
    # 4. ALIMENTATION
    # --------------------------------------------------

    feed_types = FeedType.objects.filter(is_active=True)

    total_feed_stock = feed_types.aggregate(
        total=Sum("current_stock")
    )["total"] or Decimal("0.000")

    low_stock_count = feed_types.filter(
        current_stock__lte=F("minimum_stock")
    ).count()

    feed_stock = []

    for feed in feed_types:
        feed_stock.append({
            "id": feed.id,
            "name": feed.name,
            "current_stock": feed.current_stock,
            "minimum_stock": feed.minimum_stock,
            "average_cost": feed.average_cost,
            "is_low_stock": feed.is_low_stock,
        })

    # --------------------------------------------------
    # 5. SANTE
    # --------------------------------------------------

    upcoming_health_records = HealthRecord.objects.filter(
        status="planned",
        event_date__gte=today,
        event_date__lte=today + timedelta(days=30)
    ).count()

    overdue_health_records = HealthRecord.objects.filter(
        status="planned",
        event_date__lt=today
    ).count()

    health_records_this_month = HealthRecord.objects.filter(
        event_date__gte=month_start,
        event_date__lt=next_month
    ).count()
    health_cost_this_month = HealthRecord.objects.filter(
        event_date__gte=month_start,
        event_date__lt=next_month,
    ).aggregate(total=Sum("cost"))["total"] or Decimal("0.00")

    # --------------------------------------------------
    # 6. FINANCES
    # --------------------------------------------------

    financial_transactions = FinancialTransaction.objects.all()

    total_income = financial_transactions.filter(
        transaction_type="income"
    ).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    total_expenses = financial_transactions.filter(
        transaction_type="expense"
    ).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    monthly_transactions = financial_transactions.filter(
        transaction_date__gte=month_start,
        transaction_date__lt=next_month
    )

    monthly_income = monthly_transactions.filter(
        transaction_type="income"
    ).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    monthly_expenses = monthly_transactions.filter(
        transaction_type="expense"
    ).aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    return {
        "generated_at": timezone.now(),

        "livestock": {
            "total": total_rabbits,
            "active": active_rabbits,
            "sold": sold_rabbits,
            "deceased": deceased_rabbits,
            "missing": missing_rabbits,
            "culled": culled_rabbits,
            "male": male_rabbits,
            "female": female_rabbits,
            "unknown_sex": unknown_sex,
        },

        "breeding": {
            "births_this_month": births_this_month,
            "litters_this_month": litters_this_month,
            "upcoming_births": upcoming_births,
        },

        "cages": {
            "total_compartments": total_compartments,
            "total_capacity": total_capacity,
            "occupied_compartments": occupied_compartments,
            "occupied_places": occupied_places,
            "available_places": available_places,
            "occupancy_rate": occupancy_rate,
        },

        "feeding": {
            "total_stock_kg": total_feed_stock,
            "low_stock_count": low_stock_count,
            "feed_types": feed_stock,
        },

        "health": {
            "upcoming_records": upcoming_health_records,
            "overdue_records": overdue_health_records,
            "records_this_month": health_records_this_month,
            "monthly_cost": health_cost_this_month,
        },

        "finance": {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": total_income - total_expenses,
            "monthly_income": monthly_income,
            "monthly_expenses": monthly_expenses,
            "monthly_balance": monthly_income - monthly_expenses,
        },
    }
