from django.core.exceptions import ValidationError
from django.db import transaction

from .models import HealthRecord


@transaction.atomic
def complete_health_record(record_id):
    record = HealthRecord.objects.select_for_update().get(
        pk=record_id
    )

    if record.status == HealthRecord.Status.CANCELLED:
        raise ValidationError(
            "Impossible de terminer une intervention annulée."
        )

    if record.status == HealthRecord.Status.COMPLETED:
        raise ValidationError(
            "Cette intervention est déjà terminée."
        )

    record.status = HealthRecord.Status.COMPLETED
    record.save(update_fields=["status", "updated_at"])

    return record


@transaction.atomic
def cancel_health_record(record_id):
    record = HealthRecord.objects.select_for_update().get(
        pk=record_id
    )

    if record.status == HealthRecord.Status.COMPLETED:
        raise ValidationError(
            "Une intervention terminée ne peut pas être annulée."
        )

    if record.status == HealthRecord.Status.CANCELLED:
        raise ValidationError(
            "Cette intervention est déjà annulée."
        )

    record.status = HealthRecord.Status.CANCELLED
    record.save(update_fields=["status", "updated_at"])

    return record
