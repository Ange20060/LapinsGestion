from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class FeedType(models.Model):
    name = models.CharField(max_length=120, unique=True, verbose_name="Nom de l'aliment")
    description = models.TextField(blank=True)
    current_stock = models.DecimalField(
        max_digits=12, decimal_places=3, default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Stock actuel (kg)"
    )
    average_cost = models.DecimalField(
        max_digits=12, decimal_places=2, default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Coût moyen pondéré (FCFA/kg)"
    )
    minimum_stock = models.DecimalField(
        max_digits=12, decimal_places=3, default=0,
        validators=[MinValueValidator(0)],
        verbose_name="Seuil d'alerte (kg)"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Type d'aliment"
        verbose_name_plural = "Types d'aliments"

    def __str__(self):
        return self.name

    @property
    def stock_value(self):
        return self.current_stock * self.average_cost

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock


class FeedMovement(models.Model):
    class MovementType(models.TextChoices):
        PURCHASE = "purchase", "Achat"
        CONSUMPTION = "consumption", "Consommation"

    feed_type = models.ForeignKey(
        FeedType,
        on_delete=models.PROTECT,
        related_name="movements"
    )
    movement_type = models.CharField(
        max_length=20,
        choices=MovementType.choices
    )
    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(0.001)]
    )
    unit_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    total_cost = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    movement_date = models.DateField()
    supplier = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-movement_date", "-created_at"]
        verbose_name = "Mouvement alimentaire"
        verbose_name_plural = "Mouvements alimentaires"

    def __str__(self):
        return f"{self.feed_type.name} - {self.get_movement_type_display()}"
