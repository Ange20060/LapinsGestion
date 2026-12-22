from decimal import Decimal
from datetime import date

from django.test import TestCase
from django.core.exceptions import ValidationError

from .models import FinancialCategory, FinancialTransaction
from .services import calculate_financial_summary


class FinanceTests(TestCase):

    def setUp(self):

        self.income_category = FinancialCategory.objects.create(
            name="Vente de lapins",
            transaction_type="income"
        )

        self.expense_category = FinancialCategory.objects.create(
            name="Alimentation",
            transaction_type="expense"
        )

    def create_transaction(
        self,
        category,
        transaction_type,
        amount,
        description
    ):

        transaction = FinancialTransaction(
            category=category,
            transaction_type=transaction_type,
            amount=Decimal(amount),
            transaction_date=date.today(),
            description=description
        )

        transaction.full_clean()
        transaction.save()

        return transaction

    def test_create_income(self):

        transaction = self.create_transaction(
            self.income_category,
            "income",
            "15000.00",
            "Vente de lapins"
        )

        self.assertEqual(
            transaction.amount,
            Decimal("15000.00")
        )

    def test_create_expense(self):

        transaction = self.create_transaction(
            self.expense_category,
            "expense",
            "5000.00",
            "Achat alimentaire"
        )

        self.assertEqual(
            transaction.transaction_type,
            "expense"
        )

    def test_financial_summary(self):

        self.create_transaction(
            self.income_category,
            "income",
            "20000.00",
            "Vente"
        )

        self.create_transaction(
            self.expense_category,
            "expense",
            "7000.00",
            "Alimentation"
        )

        summary = calculate_financial_summary()

        self.assertEqual(
            summary["total_income"],
            Decimal("20000.00")
        )

        self.assertEqual(
            summary["total_expenses"],
            Decimal("7000.00")
        )

        self.assertEqual(
            summary["balance"],
            Decimal("13000.00")
        )

    def test_category_type_must_match(self):

        transaction = FinancialTransaction(
            category=self.income_category,
            transaction_type="expense",
            amount=Decimal("1000.00"),
            transaction_date=date.today(),
            description="Test incohérence"
        )

        with self.assertRaises(ValidationError):
            transaction.full_clean()

    def test_negative_amount_is_rejected(self):

        transaction = FinancialTransaction(
            category=self.expense_category,
            transaction_type="expense",
            amount=Decimal("-500.00"),
            transaction_date=date.today(),
            description="Montant invalide"
        )

        with self.assertRaises(ValidationError):
            transaction.full_clean()
