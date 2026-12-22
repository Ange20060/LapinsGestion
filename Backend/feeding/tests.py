from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.core.exceptions import ValidationError

from .models import FeedType, FeedMovement
from .services import register_purchase, register_consumption


class FeedingTests(TestCase):

    def setUp(self):
        self.feed = FeedType.objects.create(
            name="Provandre",
            minimum_stock=Decimal("5.000")
        )

    def test_purchase_updates_stock(self):
        register_purchase(
            feed_type_id=self.feed.pk,
            quantity=Decimal("10"),
            unit_cost=Decimal("300"),
            movement_date=date.today()
        )

        self.feed.refresh_from_db()

        self.assertEqual(self.feed.current_stock, Decimal("10"))
        self.assertEqual(self.feed.average_cost, Decimal("300.00"))

    def test_weighted_average_cost(self):
        register_purchase(
            feed_type_id=self.feed.pk,
            quantity=Decimal("10"),
            unit_cost=Decimal("300"),
            movement_date=date.today()
        )

        register_purchase(
            feed_type_id=self.feed.pk,
            quantity=Decimal("20"),
            unit_cost=Decimal("350"),
            movement_date=date.today()
        )

        self.feed.refresh_from_db()

        self.assertEqual(self.feed.current_stock, Decimal("30"))
        self.assertEqual(self.feed.average_cost, Decimal("333.33"))

    def test_consumption_reduces_stock(self):
        register_purchase(
            feed_type_id=self.feed.pk,
            quantity=Decimal("10"),
            unit_cost=Decimal("300"),
            movement_date=date.today()
        )

        movement = register_consumption(
            feed_type_id=self.feed.pk,
            quantity=Decimal("3"),
            movement_date=date.today()
        )

        self.feed.refresh_from_db()

        self.assertEqual(self.feed.current_stock, Decimal("7"))
        self.assertEqual(movement.total_cost, Decimal("900.00"))
        self.assertEqual(
            movement.movement_type,
            FeedMovement.MovementType.CONSUMPTION
        )

    def test_insufficient_stock_is_rejected(self):
        with self.assertRaises(ValidationError):
            register_consumption(
                feed_type_id=self.feed.pk,
                quantity=Decimal("5"),
                movement_date=date.today()
            )

    def test_purchase_creates_movement(self):
        register_purchase(
            feed_type_id=self.feed.pk,
            quantity=Decimal("10"),
            unit_cost=Decimal("300"),
            movement_date=date.today()
        )

        self.assertEqual(FeedMovement.objects.count(), 1)
