from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import FeedType, FeedMovement


CENT = Decimal("0.01")


def money(value):
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


@transaction.atomic
def register_purchase(
    feed_type_id,
    quantity,
    unit_cost,
    movement_date,
    supplier="",
    notes="",
    recorded_by=None
):
    quantity = Decimal(str(quantity))
    unit_cost = Decimal(str(unit_cost))

    if quantity <= 0:
        raise ValidationError("La quantité doit être supérieure à zéro.")

    if unit_cost < 0:
        raise ValidationError("Le prix unitaire ne peut pas être négatif.")

    feed = FeedType.objects.select_for_update().get(pk=feed_type_id)

    if not feed.is_active:
        raise ValidationError("Ce type d'aliment est désactivé.")

    old_quantity = feed.current_stock
    old_cost = feed.average_cost

    new_quantity = old_quantity + quantity

    if new_quantity > 0:
        new_average = (
            (old_quantity * old_cost) + (quantity * unit_cost)
        ) / new_quantity
    else:
        new_average = Decimal("0")

    feed.current_stock = new_quantity
    feed.average_cost = money(new_average)
    feed.save(update_fields=[
        "current_stock", "average_cost", "updated_at"
    ])

    movement = FeedMovement.objects.create(
        feed_type=feed,
        movement_type=FeedMovement.MovementType.PURCHASE,
        quantity=quantity,
        unit_cost=unit_cost,
        total_cost=money(quantity * unit_cost),
        movement_date=movement_date,
        supplier=supplier,
        notes=notes,
        recorded_by=recorded_by
    )

    return movement


@transaction.atomic
def register_consumption(
    feed_type_id,
    quantity,
    movement_date,
    notes="",
    recorded_by=None
):
    quantity = Decimal(str(quantity))

    if quantity <= 0:
        raise ValidationError("La quantité doit être supérieure à zéro.")

    feed = FeedType.objects.select_for_update().get(pk=feed_type_id)

    if not feed.is_active:
        raise ValidationError("Ce type d'aliment est désactivé.")

    if quantity > feed.current_stock:
        raise ValidationError(
            f"Stock insuffisant. Disponible : {feed.current_stock} kg."
        )

    unit_cost = feed.average_cost
    total_cost = money(quantity * unit_cost)

    feed.current_stock -= quantity
    feed.save(update_fields=["current_stock", "updated_at"])

    movement = FeedMovement.objects.create(
        feed_type=feed,
        movement_type=FeedMovement.MovementType.CONSUMPTION,
        quantity=quantity,
        unit_cost=unit_cost,
        total_cost=total_cost,
        movement_date=movement_date,
        notes=notes,
        recorded_by=recorded_by
    )

    return movement
