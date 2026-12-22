from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from accounts.models import User
from rabbits.models import Rabbit
from .models import Mating, Pregnancy, Litter, WeaningRecord
from .service import (
    create_mating,
    create_pregnancy,
    record_litter,
    register_litter_kits,
    record_weaning,
)


class BreedingTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="breeding_test",
            password="test12345",
        )

        self.female = Rabbit.objects.create(
            sex=Rabbit.Sex.FEMALE,
            status=Rabbit.Status.ACTIVE,
            origin=Rabbit.Origin.PURCHASED,
        )

        self.male = Rabbit.objects.create(
            sex=Rabbit.Sex.MALE,
            status=Rabbit.Status.ACTIVE,
            origin=Rabbit.Origin.PURCHASED,
        )

        self.mating_date = timezone.localdate() - timedelta(days=40)

        self.mating = create_mating(
            female_id=self.female.pk,
            male_id=self.male.pk,
            mating_date=self.mating_date,
            recorded_by=self.user,
        )

        self.pregnancy = create_pregnancy(
            mating_id=self.mating.pk,
            gestation_duration=31,
            status=Pregnancy.Status.CONFIRMED,
        )

        self.birth_date = self.mating_date + timedelta(days=31)

        self.litter = record_litter(
            pregnancy_id=self.pregnancy.pk,
            birth_date=self.birth_date,
            total_born=5,
            alive_count=4,
            stillborn_count=1,
            recorded_by=self.user,
        )


class MatingTests(BreedingTestCase):

    def test_mating_is_created(self):
        self.assertEqual(self.mating.female, self.female)
        self.assertEqual(self.mating.male, self.male)

    def test_same_rabbit_cannot_be_both_parents(self):
        mating = Mating(
            female=self.female,
            male=self.female,
            mating_date=timezone.localdate(),
        )

        with self.assertRaises(ValidationError):
            mating.full_clean()


class PregnancyTests(BreedingTestCase):

    def test_expected_birth_date(self):
        self.assertEqual(
            self.pregnancy.expected_birth_date,
            self.mating_date + timedelta(days=31),
        )

    def test_one_pregnancy_per_mating(self):
        with self.assertRaises(ValidationError):
            create_pregnancy(
                mating_id=self.mating.pk,
            )


class LitterTests(BreedingTestCase):

    def test_litter_counts(self):
        self.assertEqual(self.litter.total_born, 5)
        self.assertEqual(self.litter.alive_count, 4)
        self.assertEqual(self.litter.stillborn_count, 1)

    def test_invalid_litter_counts(self):
        litter = Litter(
            pregnancy=self.pregnancy,
            birth_date=self.birth_date,
            total_born=5,
            alive_count=4,
            stillborn_count=2,
        )

        with self.assertRaises(ValidationError):
            litter.full_clean()

    def test_register_kits_creates_rabbits(self):
        kits = register_litter_kits(
            litter_id=self.litter.pk,
            sexes=[
                Rabbit.Sex.MALE,
                Rabbit.Sex.FEMALE,
                Rabbit.Sex.MALE,
                Rabbit.Sex.UNKNOWN,
            ],
        )

        self.assertEqual(len(kits), 4)

        for kit in kits:
            self.assertEqual(kit.mother, self.female)
            self.assertEqual(kit.father, self.male)
            self.assertEqual(kit.origin, Rabbit.Origin.BORN)
            self.assertEqual(kit.birth_date, self.birth_date)
            self.assertTrue(kit.rabbit_code.startswith("LAP-"))

    def test_kits_cannot_be_created_twice(self):
        register_litter_kits(self.litter.pk)

        with self.assertRaises(ValidationError):
            register_litter_kits(self.litter.pk)


class WeaningTests(BreedingTestCase):

    def test_weaning_requires_registered_kits(self):
        with self.assertRaises(ValidationError):
            record_weaning(
                litter_id=self.litter.pk,
                weaning_date=timezone.localdate(),
                weaned_count=4,
            )

    def test_weaning_is_recorded(self):
        register_litter_kits(self.litter.pk)

        record = record_weaning(
            litter_id=self.litter.pk,
            weaning_date=timezone.localdate(),
            weaned_count=4,
            recorded_by=self.user,
        )

        self.assertEqual(record.weaned_count, 4)
        self.assertEqual(record.litter, self.litter)

    def test_weaning_cannot_exceed_alive_count(self):
        register_litter_kits(self.litter.pk)

        with self.assertRaises(ValidationError):
            record_weaning(
                litter_id=self.litter.pk,
                weaning_date=timezone.localdate(),
                weaned_count=5,
            )
