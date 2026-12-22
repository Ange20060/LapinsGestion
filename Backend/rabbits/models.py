from django.db import models, transaction
from django.conf import settings
from django.core.validators import (MinValueValidator, FileExtensionValidator)
from django.utils import timezone

class Rabbit(models.Model):
  """
  Represente un Lapin du cheptel.
  L'identifiant LAP-XXXX est généré automatiquement à partir de la clé primaire de la base de donnée
  """
  class Sex(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    UNKNOWN = "unknown", "Inconnu"
  class Origin(models.TextChoices):
    PURCHASED = "purchased", "Acheté"
    BORN = "born", "Né dans la ferme"
    OTHER = "other", "Autre"
  class Status(models.TextChoices):
    ACTIVE = "active", "Actif"
    SOLD = "sold", "Vendu"
    DECEASED= "deceased","Décédé"
    MISSING = "missing", "Disparu"
    CULLED = "culled", "Réformé"

  rabbit_code = models.CharField(
    max_length=20,
    unique=True,
    editable=False,
    blank=True,
    null=True,
  )

  name = models.CharField(max_length=100, blank=True)
  sex = models.CharField(
    max_length=10,
    choices=Sex.choices,
    blank=True,
  )
  breed = models.CharField(max_length=100, blank=True)
  color = models.CharField(max_length=100, blank=True)
  birth_date = models.DateField(null=True, blank=True)
  origin = models.CharField(
    max_length=20,
    choices=Origin.choices,
    default=Origin.OTHER,
  )
  acquisition_date = models.DateField(null=True, blank=True)
  acquisition_cost = models.DecimalField(
    max_digits=20,
    decimal_places=2,
    default=0,
    validators=[MinValueValidator(0)],
  )
  status = models.CharField(
    max_length=20,
    choices=Status.choices,
    default=Status.ACTIVE,
  )
  father = models.ForeignKey(
    "self",
    on_delete=models.PROTECT,
    null=True,
    blank=True,
    related_name="offspring_as_father",
  )
  mother = models.ForeignKey(
    "self",
    on_delete=models.PROTECT,
    null=True,
    blank=True,
    related_name="offspring_as_mother",
  )

  note = models.TextField(blank=True)
  is_archived = models.BooleanField(default=False)
  archived_at = models.DateTimeField(null=True, blank=True)
  created_at = models.DateTimeField(auto_now_add=True)
  updated_at = models.DateTimeField(auto_now=True)

  class Meta:
    ordering = ["-created_at"]
    verbose_name = "Lapin"
    verbose_name_plural = "Lapins"
    indexes = [
      models.Index(fields=["rabbit_code"]),
      models.Index(fields=["sex", "status"]),
      models.Index(fields=["birth_date"]),
      models.Index(fields=["is_archived"]),
    ]

  def save(self, *args, **kwargs):
    """Génère automatiquement un identifiant unique et suit les changements de statut."""
    with transaction.atomic():
      previous_status = None
      if self.pk:
        previous_status = (
          Rabbit.objects.filter(pk=self.pk)
          .values_list("status", flat=True)
          .first()
        )
      super().save(*args, **kwargs)

      if not self.rabbit_code:
        generated_code = f"LAP-{self.pk:04d}"
        Rabbit.objects.filter(pk=self.pk, rabbit_code__isnull=True).update(rabbit_code=generated_code)
        self.rabbit_code = generated_code

      if previous_status != self.status:
        RabbitStatusHistory.objects.create(
          rabbit=self,
          previous_status=previous_status or "",
          new_status=self.status,
        )

  def clean(self):
    from django.core.exceptions import ValidationError

    if self.father_id and self.father_id == self.pk:
      raise ValidationError({"father": "Un lapin ne peut pas être son propre père."})
    if self.mother_id and self.mother_id == self.pk:
      raise ValidationError({"mother": "Une lapine ne peut pas être sa propre mère."})
    if self.father_id and self.father.sex != self.Sex.MALE:
      raise ValidationError({"father": "Le père doit être un lapin."})
    if self.mother_id and self.mother.sex != self.Sex.FEMALE:
      raise ValidationError({"mother": "La mère doit être une lapine."})
    if self.birth_date and self.birth_date > timezone.localdate():
      raise ValidationError({"birth_date": "La naissance ne peut pas être dans le futur."})
    if self.acquisition_cost < 0:
      raise ValidationError({"acquisition_cost": "Le coût ne peut pas être négatif."})
    if self.archived_at and not self.is_archived:
      raise ValidationError({"archived_at": "Un lapin archivé doit être marqué comme archivé."})

  def archive(self):
    """Archive le lapin sans supprimer ses données."""
    if not self.is_archived:
      self.is_archived = True
      self.archived_at = timezone.now()
      self.save(update_fields=["is_archived", "archived_at", "updated_at"])

  def __str__(self):
    return self.rabbit_code or f"Lapin #{self.pk}"


class RabbitPhoto(models.Model):
  """Photographies associés à un lapin."""

  rabbit = models.ForeignKey(
    Rabbit,
    on_delete=models.CASCADE,
    related_name="photos",
  )

  image = models.ImageField(
    upload_to="rabbits/photos/%Y/%m",
    validators=[
      FileExtensionValidator(
        allowed_extensions=["jpg", "jpeg", "png", "webp"]
      )
    ],
  )

  caption = models.CharField(
    max_length=255,
    blank=True,
  )

  is_primary = models.BooleanField(default=False)

  uploaded_at = models.DateTimeField(
    auto_now_add=True,
  )

  class Meta:
    ordering = ["-is_primary", "-uploaded_at"]
    verbose_name = "Photo de lapin"
    verbose_name_plural = "Photos de lapins"

  def __str__(self):
    return f"Photo de {self.rabbit.rabbit_code}"


class RabbitWeight(models.Model):
  """Historique des pesées."""

  rabbit = models.ForeignKey(
    Rabbit,
    on_delete=models.CASCADE,
    related_name="weights",
  )
  weight_grams = models.PositiveIntegerField(validators=[MinValueValidator(1)])

  measured_at = models.DateTimeField(
    default=timezone.now,
  )
  notes = models.TextField(blank=True)

  recorded_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="recorded_rabbit_weights",
  )

  class Meta:
    ordering = ["-measured_at"]
    verbose_name = "Pesée"
    verbose_name_plural = "Historique des poids"
    constraints = [
      models.CheckConstraint(
        condition=models.Q(weight_grams__gt=0),
        name="rabbit_weight_must_be_positive",
      )
    ]

  def __str__(self):
    return f"{self.rabbit.rabbit_code}-{self.weight_grams} g"


class RabbitStatusHistory(models.Model):
  """Historique des changement de statut."""

  rabbit = models.ForeignKey(
    Rabbit,
    on_delete=models.CASCADE,
    related_name="status_history",
  )
  previous_status = models.CharField(
    max_length=20,
    blank=True,
  )
  new_status = models.CharField(
    max_length=20,
    blank=True,
  )
  changed_at = models.DateTimeField(
    auto_now_add=True,
  )
  changed_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="rabbit_status_changes",
  )

  note = models.TextField(blank=True)

  class Meta:
    ordering = ["-changed_at"]
    verbose_name = "Historique des statut"
    verbose_name_plural = "Historique des statuts "

  def __str__(self):
    return (
      f"{self.rabbit.rabbit_code}:"
      f"{self.previous_status or 'Creation'} -> {self.new_status}"
    )
