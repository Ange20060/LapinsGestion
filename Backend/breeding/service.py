from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from rabbits.models import Rabbit

from .models import (
    Mating,
    Pregnancy,
    Litter,
    WeaningRecord,
)


@transaction.atomic
def create_mating(
    female_id,
    male_id,
    mating_date,
    recorded_by=None,
    observations="",
):
    mating = Mating(
        female_id=female_id,
        male_id=male_id,
        mating_date=mating_date,
        recorded_by=recorded_by,
        observations=observations,
    )
    mating.full_clean()
    mating.save()
    return mating


@transaction.atomic
def create_pregnancy(
    mating_id,
    gestation_duration=31,
    confirmation_date=None,
    status=Pregnancy.Status.ONGOING,
    observations="",
):
    mating = Mating.objects.select_for_update().get(pk=mating_id)

    if mating.status != Mating.Status.COMPLETED:
        raise ValidationError(
            "Une gestation doit être liée à un accouplement effectué."
        )

    if Pregnancy.objects.filter(mating=mating).exists():
        raise ValidationError("Une gestation existe déjà pour cet accouplement.")

    pregnancy = Pregnancy(
        mating=mating,
        gestation_duration=gestation_duration,
        confirmation_date=confirmation_date,
        status=status,
        observations=observations,
    )
    pregnancy.full_clean()
    pregnancy.save()
    return pregnancy


@transaction.atomic
def record_litter(
    pregnancy_id,
    birth_date,
    total_born,
    alive_count,
    stillborn_count,
    recorded_by=None,
    observations="",
):
    pregnancy = Pregnancy.objects.select_for_update().get(pk=pregnancy_id)

    if pregnancy.status not in [
        Pregnancy.Status.ONGOING,
        Pregnancy.Status.CONFIRMED,
    ]:
        raise ValidationError(
            "Cette gestation ne peut plus recevoir de mise bas."
        )

    if Litter.objects.filter(pregnancy=pregnancy).exists():
        raise ValidationError("Une portée existe déjà pour cette gestation.")

    litter = Litter(
        pregnancy=pregnancy,
        birth_date=birth_date,
        total_born=total_born,
        alive_count=alive_count,
        stillborn_count=stillborn_count,
        recorded_by=recorded_by,
        observations=observations,
    )
    litter.full_clean()
    litter.save()

    pregnancy.actual_birth_date = birth_date
    pregnancy.status = Pregnancy.Status.COMPLETED
    pregnancy.save(
        update_fields=[
            "actual_birth_date",
            "status",
            "updated_at",
        ]
    )

    return litter


@transaction.atomic
def register_litter_kits(litter_id, sexes=None):
    """
    Crée les lapereaux vivants dans Rabbit.

    sexes est une liste facultative :
    ["male", "female", "unknown", ...]
    """
    litter = Litter.objects.select_for_update().select_related(
        "pregnancy__mating__female",
        "pregnancy__mating__male",
    ).get(pk=litter_id)

    if hasattr(litter, "weaning"):
        raise ValidationError(
            "Impossible de créer les lapereaux après le sevrage enregistré."
        )

    if litter.kits_created:
        raise ValidationError("Les lapereaux de cette portée ont déjà été créés.")

    mother = litter.pregnancy.mating.female
    father = litter.pregnancy.mating.male

    if sexes is not None and len(sexes) != litter.alive_count:
        raise ValidationError(
            "La liste des sexes doit correspondre au nombre de lapereaux vivants."
        )

    allowed_sexes = {
        Rabbit.Sex.MALE,
        Rabbit.Sex.FEMALE,
        Rabbit.Sex.UNKNOWN,
    }

    if sexes is not None and any(sex not in allowed_sexes for sex in sexes):
        raise ValidationError("Un sexe fourni est invalide.")

    kits = []

    for index in range(litter.alive_count):
        sex = sexes[index] if sexes is not None else Rabbit.Sex.UNKNOWN

        kit = Rabbit(
            sex=sex,
            birth_date=litter.birth_date,
            origin=Rabbit.Origin.BORN,
            father=father,
            mother=mother,
            status=Rabbit.Status.ACTIVE,
            name="",
            note=f"Né dans la portée #{litter.pk}.",
        )
        kit.full_clean()
        kit.save()
        kits.append(kit)

    # On marque explicitement la portée comme traitée.
    litter.kits_created = True
    litter.save(update_fields=["kits_created"])

    return kits


@transaction.atomic
def record_weaning(
    litter_id,
    weaning_date,
    weaned_count,
    recorded_by=None,
    observations="",
):
    litter = Litter.objects.select_for_update().get(pk=litter_id)

    if not litter.kits_created:
        raise ValidationError(
            "Crée d'abord les lapereaux dans le cheptel avant d'enregistrer le sevrage."
        )

    if WeaningRecord.objects.filter(litter=litter).exists():
        raise ValidationError("Le sevrage de cette portée est déjà enregistré.")

    record = WeaningRecord(
        litter=litter,
        weaning_date=weaning_date,
        weaned_count=weaned_count,
        recorded_by=recorded_by,
        observations=observations,
    )
    record.full_clean()
    record.save()

    return record
