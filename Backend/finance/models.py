from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class FinancialCategory(models.Model):

    class TransactionType(models.TextChoices):
        INCOME = "income", "Recette"
        EXPENSE = "expense", "Dépense"

    name = models.CharField(max_length=120)
    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["transaction_type", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "transaction_type"],
                name="unique_financial_category_type"
            )
        ]
        verbose_name = "Catégorie financière"
        verbose_name_plural = "Catégories financières"

    def __str__(self):
        return f"{self.name} ({self.get_transaction_type_display()})"


class FinancialTransaction(models.Model):

    class PaymentMethod(models.TextChoices):
        CASH = "cash", "Espèces"
        MOBILE_MONEY = "mobile_money", "Mobile Money"
        BANK = "bank", "Virement bancaire"
        OTHER = "other", "Autre"

    category = models.ForeignKey(
        FinancialCategory,
        on_delete=models.PROTECT,
        related_name="transactions"
    )

    transaction_type = models.CharField(
        max_length=10,
        choices=FinancialCategory.TransactionType.choices
    )

    amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    transaction_date = models.DateField(
        default=timezone.localdate
    )

    description = models.CharField(max_length=255)

    payment_method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CASH
    )

    rabbit = models.ForeignKey(
        "rabbits.Rabbit",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="financial_transactions"
    )

    reference = models.CharField(
        max_length=100,
        blank=True
    )

    notes = models.TextField(blank=True)

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="financial_transactions"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-transaction_date", "-created_at"]
        verbose_name = "Opération financière"
        verbose_name_plural = "Opérations financières"

    def __str__(self):
        return f"{self.description} - {self.amount} FCFA"

    def clean(self):
        from django.core.exceptions import ValidationError

        errors = {}

        if self.amount is not None and self.amount <= 0:
            errors["amount"] = "Le montant doit être supérieur à zéro."

        if self.category_id and self.transaction_type:
            if self.category.transaction_type != self.transaction_type:
                errors["category"] = (
                    "La catégorie ne correspond pas au type d'opération."
                )

        if errors:
            raise ValidationError(errors)
