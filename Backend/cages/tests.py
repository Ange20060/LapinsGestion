from django.test import TestCase
from django.core.exceptions import ValidationError

from accounts.models import User
from rabbits.models import Rabbit

from .models import (
    Building,
    Cage,
    Compartment,
    RabbitCageAssignment,
)

from .services import assign_rabbit, transfer_rabbit


class CageTestSetup(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="cage_admin",
            password="TestPassword123!"
        )

        self.building = Building.objects.create(
            name="Bâtiment principal"
        )

        self.cage = Cage.objects.create(
            building=self.building,
            name="Cage principale",
        )

        self.compartment = Compartment.objects.create(
            cage=self.cage,
            name="Compartiment 1",
            capacity=3,
        )

    def create_rabbit(self, sex=Rabbit.Sex.MALE):
        return Rabbit.objects.create(
            sex=sex,
            origin=Rabbit.Origin.OTHER,
        )


class CageModelTests(CageTestSetup):

    def test_automatic_cage_code(self):
        self.assertTrue(
            self.cage.code.startswith("CAG-")
        )

    def test_automatic_compartment_code(self):
        self.assertTrue(
            self.compartment.code.startswith("CMP-")
        )

    def test_capacity_is_three(self):
        self.assertEqual(self.compartment.capacity, 3)

    def test_compartment_occupancy(self):
        rabbit = self.create_rabbit()

        assign_rabbit(
            rabbit.pk,
            self.compartment.pk,
            self.user,
        )

        self.assertEqual(
            self.compartment.occupied_count,
            1,
        )

        self.assertEqual(
            self.compartment.available_places,
            2,
        )


class AssignmentTests(CageTestSetup):

    def test_assign_rabbit(self):

        rabbit = self.create_rabbit()

        assignment = assign_rabbit(
            rabbit.pk,
            self.compartment.pk,
            self.user,
        )

        self.assertIsNotNone(assignment.pk)

    def test_prevent_duplicate_assignment(self):

        rabbit = self.create_rabbit()

        assign_rabbit(
            rabbit.pk,
            self.compartment.pk,
            self.user,
        )

        with self.assertRaises(ValidationError):
            assign_rabbit(
                rabbit.pk,
                self.compartment.pk,
                self.user,
            )

    def test_prevent_overcapacity(self):

        for _ in range(3):
            rabbit = self.create_rabbit()

            assign_rabbit(
                rabbit.pk,
                self.compartment.pk,
                self.user,
            )

        extra_rabbit = self.create_rabbit()

        with self.assertRaises(ValidationError):
            assign_rabbit(
                extra_rabbit.pk,
                self.compartment.pk,
                self.user,
            )

    def test_transfer_preserves_history(self):

        rabbit = self.create_rabbit()

        destination = Compartment.objects.create(
            cage=self.cage,
            name="Compartiment 2",
            capacity=3,
        )

        old_assignment = assign_rabbit(
            rabbit.pk,
            self.compartment.pk,
            self.user,
        )

        new_assignment = transfer_rabbit(
            rabbit.pk,
            destination.pk,
            self.user,
        )

        old_assignment.refresh_from_db()

        self.assertIsNotNone(old_assignment.ended_at)

        self.assertIsNone(new_assignment.ended_at)

        self.assertEqual(
            RabbitCageAssignment.objects.filter(
                rabbit=rabbit
            ).count(),
            2,
        )

    def test_inactive_cage_rejects_assignment(self):

        self.cage.status = Cage.Status.MAINTENANCE
        self.cage.save()

        rabbit = self.create_rabbit()

        with self.assertRaises(ValidationError):
            assign_rabbit(
                rabbit.pk,
                self.compartment.pk,
                self.user,
            )
