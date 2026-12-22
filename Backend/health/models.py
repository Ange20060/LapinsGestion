from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class HealthRecord(models.Model):

    class EventType(models.TextChoices):
        VACCINATION = "vaccination", "Vaccination"
        TREATMENT = "treatment", "Traitement"
        CONSULTATION = "consultation", "Consultation vétérinaire"
        DEWORMING = "deworming", "Vermifugation"
        ILLNESS = "illness", "Maladie"
        INJURY = "injury", "Blessure"
        OTHER = "other", "Autre"

    class Status(models.TextChoices):
        PLANNED = "planned", "Planifié"
        COMPLETED = "completed", "Terminé"
        CANCELLED = "cancelled", "Annulé"

    rabbit = models.ForeignKey(
        "rabbits.Rabbit",
        on_delete=models.PROTECT,
        related_name="health_records",
        verbose_name="Lapin"
    )

    event_type = models.CharField(
        max_length=20,
        choices=EventType.choices,
        verbose_name="Type d'intervention"
    )

    title = models.CharField(
        max_length=150,
        verbose_name="Titre"
    )

    event_date = models.DateField(
        default=timezone.localdate,
        verbose_name="Date de l'intervention"
    )

    next_date = models.DateField(
        null=True,
        blank=True,
        verbose_name="Prochaine intervention"
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.COMPLETED
    )

    symptoms = models.TextField(
        blank=True,
        verbose_name="Symptômes"
    )

    diagnosis = models.TextField(
        blank=True,
        verbose_name="Diagnostic"
    )

    treatment = models.TextField(
        blank=True,
        verbose_name="Traitement prescrit"
    )

    medication = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Médicament"
    )

    dosage = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Dosage"
    )

    veterinarian = models.CharField(
        max_length=150,
        blank=True,
        verbose_name="Vétérinaire"
    )

    cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Coût (FCFA)"
    )

    notes = models.TextField(blank=True)

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="health_records"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-event_date", "-created_at"]
        verbose_name = "Dossier sanitaire"
        verbose_name_plural = "Dossiers sanitaires"

    def __str__(self):
        return f"{self.rabbit.rabbit_code} - {self.title}"

    def clean(self):
        from django.core.exceptions import ValidationError

        errors = {}

        if self.next_date and self.next_date < self.event_date:
            errors["next_date"] = (
                "La prochaine intervention ne peut pas précéder "
                "la date de l'intervention actuelle."
            )

        if self.cost is not None and self.cost < 0:
            errors["cost"] = "Le coût ne peut pas être négatif."

        if self.status == self.Status.PLANNED:
            if self.event_date < timezone.localdate():
                errors["event_date"] = (
                    "Une intervention planifiée ne peut pas être "
                    "enregistrée à une date passée."
                )

        if errors:
            raise ValidationError(errors)
