from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class Building(models.Model):
  """Bâtiment appartenant a l'exploitation."""

  code = models.CharField(
    max_length=20,
    unique=True,
    null=True,
    blank=True,
    editable=False,
  )
  name= models.CharField(max_length=100)
  location= models.CharField(max_length=255,blank=True)
  description= models.TextField(blank=True)
  is_active= models.BooleanField(default=True)

  created_at= models.DateTimeField(auto_now_add=True)
  updated_at=models.DateTimeField(auto_now=True)

  class Meta:
    ordering = ["name"]
    verbose_name= "Bâtiment"
    verbose_name_plural= "Bâtiments"

  def save(self, *args, **kwargs):
    super().save(*args, **kwargs)

    if not self.code:
      self.code= f"BAT-{self.pk:03d}"
      Building.objects.filter(pk=self.pk).update(code= self.code)

  def __str__(self):
    return f"{self.code or 'Nouveau'} - {self.name}"

class Cage(models.Model):
  """Structure physique de pouvant contenir plusieur compartiment"""

  class Status(models.TextChoices):
    ACTIVE= "actives", "En service"
    MAINTENACE= "maintenance", "En travaux"
    UNUSABLE = "unusable", "Inutilisable"

  code= models.CharField(
    max_length=20,
    unique=True,
    null=True,
    blank=True,
    editable=False,
  )
  building= models.ForeignKey(
    Building,
    on_delete=models.PROTECT,
    related_name="cages",
  )
  name = models.CharField(max_length=100)
  status=models.CharField(
    max_length=20,
    choices=Status.choices,
    default=Status.ACTIVE,
  )

  description = models.TextField(blank=True)

  created_at= models.DateTimeField(auto_now_add=True)
  updated_at= models.DateTimeField(auto_now=True)

  class Meta:
    ordering= ["code"],
    verbose_name= "Cage"
    verbose_name_plural= "Cages",

  def save(self, *args, **kwargs):
    super().save(*args, **kwargs)
    if not self.code:
      self.code= f"CAG-{self.pk:03d}"
      Cage.objects.filter(pk=self.pk).update(code=self.code)

  @property
  def compartment_count(self):
    return self.compartments.count()

  @property
  def occupied_compartment(self):
    return sum(
      1 for compartment in self.compartments.all()
      if compartment.occupied_count > 0
    )

  @property
  def current_occupancy(self):
    return sum(compartment.occupied_count for compartment in self.compartments.all())
  @property
  def total_capacity(self):
    return sum(
      compartment.capacity
      for compartment in self.compartments.all()
    )
  def __str__(self):
    return f"{self.code or 'Nouvelle cage'} - {self.name}"


class Compartment(models.Model):
  """Emplacement individuel dans une cage """

  class Status(models.TextChoices):
    AVAILABLE = "available", "Disponible"
    MAINTANCE = "maintenance", "En travaux"
    UNUSABLE = "unusable", "Inutiisable"


  capacity = models.PositiveSmallIntegerField(default=1)
  status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )

  code= models.CharField(
    max_length=25,
    unique=True,
    null=True,
    blank=True,
    editable=False
  )

  cage = models.ForeignKey(
    Cage,
    on_delete=models.PROTECT,
    related_name="compartments",
  )

  name = models.CharField(max_length=100)

  created_at= models.DateTimeField(auto_now_add=True)

  class Meta:
    ordering = ["cage", "code"],
    verbose_name= "Compartiment"
    verbose_name_plural= "Compartiments"

  def save(self, *args, **kwargs):
    super().save(*args, **kwargs)

    if not self.code:
      self.code = f"CMP-{self.pk:04d}"
      Compartment.objects.filter(pk=self.pk).update(code= self.code)

  @property
  def occupied_count(self):
    return self.assignments.filter(ended_at__isnull=True).count()

  @property
  def available_places(self):
    return max(0, self.capacity - self.occupied_count)

  @property

  def effective_status(self):
    if self.cage.status == Cage.Status.MAINTENACE:
      return "maintenace"
    if self.cage.status == Cage.Status.UNUSABLE:
      return "unusable"
    if self.status != self.Status.AVAILABLE:
      return self.Status
    if self.occupied_count >= self.capacity:
      return "occupied"

    return "available"

  def __str__(self):
    return f"{self.code or 'Nouveau'} - {self.name}"


class RabbitCageAssignment(models.Model):
  """Historique permanent des emplacement des lapins"""

  rabbit = models.ForeignKey(
    "rabbits.Rabbit",
    on_delete=models.PROTECT,
    related_name="assignments"
  )
  compartment = models.ForeignKey(
    Compartment,
    on_delete=models.PROTECT,
    related_name="assignments"
    )

  started_at = models.DateTimeField(default=timezone.now)

  ended_at = models.DateTimeField(
    null= True,
    blank=True
  )

  reason= models.CharField(
    max_length=100,
    blank=True,
  )

  notes = models.TextField(blank=True)

  assigned_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    related_name="rabbit_assigments",
  )

  class Meta:
    ordering = ["-started_at"]
    verbose_name= "Affectation de lapin"
    verbose_name_plural= "Historique des affectations"

    constraints = [
      models.UniqueConstraint(
        fields=["rabbit"],
        condition=models.Q(ended_at__isnull=True),
        name= "unique_active_rabbit_assignement",
      ),
    ]
    indexes = [
      models.Index(fields=["rabbit", "started_at"]),
      models.Index(fields=["compartment","ended_at"]),
    ]

  @property
  def is_current(self):
    return self.ended_at is None

  def __str__(self):
    return(
      f"{self.rabbit.rabbit_code}->"
      f"{self.compartment.code}"
    )
class CageCleaning(models.Model):
  """Historique des nettoyage et désinfection des cages"""
  class CleaningType(models.TextChoices):
    CLEANING="cleaning", "Nettoyage",
    DISINFECTION= "disinfection", "Désinfection"
    COMPLETE= "complete", "Nettoyage et désinfection"

  cage = models.ForeignKey(
    Cage,
    on_delete=models.PROTECT,
    related_name="cleaning_reccords"
  )

  compartment = models.ForeignKey(
    Compartment,
    on_delete=models.PROTECT,
    related_name="cleaning_reccords"
  )

  cleaning_type = models.CharField(
    max_length=20,
    choices=CleaningType.choices,
  )

  performed_at = models.DateTimeField(auto_now_add=True)

  observations= models.TextField(blank=True)

  performed_by= models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    null=True,
    related_name="cage_cleanings",
  )
  created_at = models.DateTimeField(auto_now_add=True)

  class Meta:
    ordering = ["-performed_at"]
    verbose_name = "Intervention de nettoyage et de désinfection"
    verbose_name_plural ="Historique des nettoyage et désinfection"

  def clean(self):
    from django.core.exceptions import ValidationError

    if( self.compartment_id and self.compartment.cage_id != self.cage_id):
      raise ValidationError({
        "compartment": "Ce compartiment n'appartient pas a cette cage."
      })

    def __str__(self):
      return(
        f"{self.cage.code}-"
        f"{self.get_cleaning_type_display()}"
      )
