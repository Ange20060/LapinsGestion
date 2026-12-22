"""Règles métier des cages.

La vue reçoit la requête HTTP ; le service décide si l'action est permise.
"""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Cage, Compartment, RabbitCageAssignment


def _lock_compartment(compartment_id):
    """Récupère le compartiment et verrouille sa ligne jusqu'à la fin de la transaction.

    Sans verrou, deux requêtes simultanées pourraient prendre la même dernière place.
    """
    try:
        return (
            Compartment.objects.select_for_update()
            .select_related("cage")
            .get(pk=compartment_id)
        )
    except Compartment.DoesNotExist:
        raise ValidationError("Compartiment introuvable.")


def _check_can_receive(compartment):
    """Refuse un compartiment hors service ou plein."""
    if compartment.cage.status != Cage.Status.ACTIVE:
        raise ValidationError("La cage n'est pas en service.")

    if compartment.status != Compartment.Status.AVAILABLE:
        raise ValidationError("Ce compartiment n'est pas disponible.")

    occupied = compartment.assignments.filter(ended_at__isnull=True).count()
    if occupied >= compartment.capacity:
        raise ValidationError("Ce compartiment est plein.")


@transaction.atomic
def assign_rabbit(*, rabbit_id, compartment_id, assigned_by, reason="", notes=""):
    """Première affectation d'un lapin qui n'a pas encore de place."""
    compartment = _lock_compartment(compartment_id)

    if RabbitCageAssignment.objects.filter(rabbit_id=rabbit_id, ended_at__isnull=True).exists():
        raise ValidationError("Ce lapin a déjà une place : utilisez le transfert.")

    _check_can_receive(compartment)

    return RabbitCageAssignment.objects.create(
        rabbit_id=rabbit_id,
        compartment=compartment,
        assigned_by=assigned_by,
        reason=reason,
        notes=notes,
    )


@transaction.atomic
def transfer_rabbit(*, rabbit_id, destination_id, assigned_by, reason="", notes=""):
    """Ferme l'affectation en cours puis en ouvre une nouvelle.

    atomic : si une étape échoue, rien n'est enregistré.
    """
    destination = _lock_compartment(destination_id)

    current = (
        RabbitCageAssignment.objects.select_for_update()
        .filter(rabbit_id=rabbit_id, ended_at__isnull=True)
        .first()
    )
    if current is None:
        raise ValidationError("Ce lapin n'a aucune affectation active.")

    if current.compartment_id == destination.pk:
        raise ValidationError("Le lapin est déjà dans ce compartiment.")

    _check_can_receive(destination)

    now = timezone.now()
    current.ended_at = now
    current.save(update_fields=["ended_at"])

    return RabbitCageAssignment.objects.create(
        rabbit_id=rabbit_id,
        compartment=destination,
        started_at=now,
        assigned_by=assigned_by,
        reason=reason,
        notes=notes,
    )
