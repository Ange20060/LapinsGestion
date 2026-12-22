from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Mating(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Planifié"
        COMPLETED = "completed", "Effectué"
        FAILED = "failed", "Sans résultat"
        CANCELLED = "cancelled", "Annulé"

    female = models.ForeignKey(
        "rabbits.Rabbit",
        on_delete=models.PROTECT,
        related_name="matings_as_female",
    )
    male = models.ForeignKey(
        "rabbits.Rabbit",
        on_delete=models.PROTECT,
        related_name="matings_as_male",
    )
    mating_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.COMPLETED,
    )
    observations = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_matings",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-mating_date"]
        verbose_name = "Accouplement"
        verbose_name_plural = "Accouplements"
        indexes = [
            models.Index(fields=["female", "mating_date"]),
            models.Index(fields=["male", "mating_date"]),
            models.Index(fields=["status"]),
        ]

    def clean(self):
        super().clean()

        if self.female_id and self.male_id:
            if self.female_id == self.male_id:
                raise ValidationError(
                    "Un lapin ne peut pas être accouplé avec lui-même."
                )

            if self.female.sex != "female":
                raise ValidationError({
                    "female": "Le reproducteur sélectionné doit être une femelle."
                })

            if self.male.sex != "male":
                raise ValidationError({
                    "male": "Le reproducteur sélectionné doit être un mâle."
                })

            if (
                self.female.status != "active"
                or self.male.status != "active"
                or self.female.is_archived
                or self.male.is_archived
            ):
                raise ValidationError(
                    "Les deux reproducteurs doivent être actifs et non archivés."
                )

        if self.mating_date and self.mating_date > timezone.localdate():
            if self.status != self.Status.PLANNED:
                raise ValidationError({
                    "mating_date": "Un accouplement effectué ne peut pas être dans le futur."
                })

    def __str__(self):
        return (
            f"{self.female.rabbit_code} × "
            f"{self.male.rabbit_code} - {self.mating_date}"
        )


class Pregnancy(models.Model):
    class Status(models.TextChoices):
        ONGOING = "ongoing", "En cours"
        CONFIRMED = "confirmed", "Confirmée"
        COMPLETED = "completed", "Terminée"
        FAILED = "failed", "Échec"
        UNKNOWN = "unknown", "Incertaine"

    mating = models.OneToOneField(
        Mating,
        on_delete=models.PROTECT,
        related_name="pregnancy",
    )
    confirmation_date = models.DateField(null=True, blank=True)
    expected_birth_date = models.DateField(null=True, blank=True)
    actual_birth_date = models.DateField(null=True, blank=True)
    gestation_duration = models.PositiveSmallIntegerField(
        default=31,
        validators=[MinValueValidator(1)],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ONGOING,
    )
    observations = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Gestation"
        verbose_name_plural = "Gestations"
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["expected_birth_date"]),
        ]

    @property
    def female(self):
        return self.mating.female

    @property
    def male(self):
        return self.mating.male

    def save(self, *args, **kwargs):
        if not self.expected_birth_date:
            self.expected_birth_date = (
                self.mating.mating_date
                + timedelta(days=self.gestation_duration)
            )
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()

        if self.actual_birth_date:
            if self.actual_birth_date < self.mating.mating_date:
                raise ValidationError({
                    "actual_birth_date": "La mise bas ne peut pas précéder l'accouplement."
                })

            if self.status != self.Status.COMPLETED:
                raise ValidationError({
                    "status": "Une mise bas enregistrée exige une gestation terminée."
                })

    def __str__(self):
        return f"Gestation de {self.female.rabbit_code}"


class Litter(models.Model):
    pregnancy = models.OneToOneField(
        Pregnancy,
        on_delete=models.PROTECT,
        related_name="litter",
    )
    birth_date = models.DateField()
    total_born = models.PositiveSmallIntegerField(default=0)
    alive_count = models.PositiveSmallIntegerField(default=0)
    stillborn_count = models.PositiveSmallIntegerField(default=0)
    observations = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_litters",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    kits_created = models.BooleanField(default=False)

    class Meta:
        ordering = ["-birth_date"]
        verbose_name = "Portée"
        verbose_name_plural = "Portées"

    def clean(self):
        super().clean()

        if self.alive_count + self.stillborn_count != self.total_born:
            raise ValidationError({
                "total_born": (
                    "Le total doit être égal au nombre de vivants "
                    "plus le nombre de mort-nés."
                )
            })

        if self.birth_date and self.birth_date > timezone.localdate():
            raise ValidationError({
                "birth_date": "La naissance ne peut pas être dans le futur."
            })

        if self.pregnancy_id:
            if self.birth_date < self.pregnancy.mating.mating_date:
                raise ValidationError({
                    "birth_date": "La naissance ne peut pas précéder l'accouplement."
                })

    def __str__(self):
        return f"Portée du {self.birth_date} ({self.alive_count} vivants)"


class WeaningRecord(models.Model):
    litter = models.OneToOneField(
        Litter,
        on_delete=models.PROTECT,
        related_name="weaning",
    )
    weaning_date = models.DateField()
    weaned_count = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0)]
    )
    observations = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_weanings",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-weaning_date"]
        verbose_name = "Sevrage"
        verbose_name_plural = "Sevrages"

    def clean(self):
        super().clean()

        if self.litter_id:
            if self.weaned_count > self.litter.alive_count:
                raise ValidationError({
                    "weaned_count": "Le nombre sevré dépasse le nombre de lapereaux vivants."
                })

            if self.weaning_date < self.litter.birth_date:
                raise ValidationError({
                    "weaning_date": "Le sevrage ne peut pas précéder la naissance."
                })

        if self.weaning_date > timezone.localdate():
            raise ValidationError({
                "weaning_date": "La date du sevrage ne peut pas être dans le futur."
            })

    def __str__(self):
        return f"Sevrage du {self.weaning_date}"
