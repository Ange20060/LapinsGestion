from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

from rabbits.models import Rabbit
from .models import HealthRecord
from .services import complete_health_record, cancel_health_record


User = get_user_model()


class HealthRecordTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="healthtest",
            password="testpassword123"
        )

        self.rabbit = Rabbit.objects.create(
            sex=Rabbit.Sex.MALE,
            birth_date=date.today() - timedelta(days=60),
            origin=Rabbit.Origin.BORN,
            status=Rabbit.Status.ACTIVE
        )

    def create_record(self, **kwargs):
        data = {
            "rabbit": self.rabbit,
            "event_type": HealthRecord.EventType.VACCINATION,
            "title": "Vaccination de contrôle",
            "event_date": date.today(),
            "status": HealthRecord.Status.PLANNED,
            "cost": Decimal("1500.00"),
        }

        data.update(kwargs)

        return HealthRecord.objects.create(**data)

    def test_create_health_record(self):
        record = self.create_record()

        self.assertEqual(record.rabbit, self.rabbit)
        self.assertEqual(
            record.event_type,
            HealthRecord.EventType.VACCINATION
        )

    def test_complete_planned_record(self):
        record = self.create_record()

        complete_health_record(record.pk)

        record.refresh_from_db()

        self.assertEqual(
            record.status,
            HealthRecord.Status.COMPLETED
        )

    def test_cancel_planned_record(self):
        record = self.create_record()

        cancel_health_record(record.pk)

        record.refresh_from_db()

        self.assertEqual(
            record.status,
            HealthRecord.Status.CANCELLED
        )

    def test_completed_record_cannot_be_cancelled(self):
        record = self.create_record(
            status=HealthRecord.Status.COMPLETED
        )

        with self.assertRaises(ValidationError):
            cancel_health_record(record.pk)

    def test_cancelled_record_cannot_be_completed(self):
        record = self.create_record(
            status=HealthRecord.Status.CANCELLED
        )

        with self.assertRaises(ValidationError):
            complete_health_record(record.pk)

    def test_next_date_cannot_precede_event_date(self):
        record = self.create_record(
            next_date=date.today() - timedelta(days=1)
        )

        with self.assertRaises(ValidationError):
            record.full_clean()
