from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import User

from .models import Rabbit


class RabbitModelTests(TestCase):
  def test_code_is_generated_and_persisted(self):
    rabbit = Rabbit.objects.create(sex=Rabbit.Sex.MALE)

    self.assertEqual(rabbit.rabbit_code, f"LAP-{rabbit.pk:04d}")
    self.assertEqual(
      Rabbit.objects.get(pk=rabbit.pk).rabbit_code,
      rabbit.rabbit_code,
    )

  def test_status_changes_are_recorded(self):
    rabbit = Rabbit.objects.create()
    rabbit.status = Rabbit.Status.SOLD
    rabbit.save()

    self.assertEqual(rabbit.status_history.count(), 2)
    self.assertEqual(
      rabbit.status_history.first().new_status,
      Rabbit.Status.SOLD,
    )

  def test_archive_preserves_rabbit(self):
    rabbit = Rabbit.objects.create()

    rabbit.archive()

    self.assertTrue(rabbit.is_archived)
    self.assertTrue(Rabbit.objects.filter(pk=rabbit.pk).exists())


class RabbitAPITests(TestCase):
  def setUp(self):
    self.user = User.objects.create_user(
      username="testuser",
      password="TestPassword123!",
    )
    self.client = APIClient()
    self.client.force_authenticate(user=self.user)

  def test_create_and_list_rabbits(self):
    create_response = self.client.post(
      "/api/rabbits/",
      {
        "name": "Flocon",
        "sex": Rabbit.Sex.FEMALE,
        "breed": "Lapin local",
        "origin": Rabbit.Origin.OTHER,
        "status": Rabbit.Status.ACTIVE,
      },
      format="json",
    )

    self.assertEqual(create_response.status_code, 201)
    self.assertTrue(create_response.data["rabbit_code"].startswith("LAP-"))

    list_response = self.client.get("/api/rabbits/")

    self.assertEqual(list_response.status_code, 200)
    self.assertEqual(list_response.data["results"][0]["name"], "Flocon")

  def test_archived_rabbits_are_hidden_unless_requested(self):
    rabbit = Rabbit.objects.create(name="Archivé", is_archived=True)

    response = self.client.get("/api/rabbits/")
    included_response = self.client.get(
      "/api/rabbits/",
      {"include_archived": "true"},
    )

    self.assertEqual(response.data["count"], 0)
    self.assertEqual(included_response.data["count"], 1)
    self.assertEqual(included_response.data["results"][0]["id"], rabbit.pk)

  def test_retrieve_includes_status_history(self):
    rabbit = Rabbit.objects.create(name="Flocon")

    response = self.client.get(f"/api/rabbits/{rabbit.pk}/")

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data["name"], "Flocon")
    self.assertEqual(len(response.data["status_history"]), 1)

  def test_weight_action_records_authenticated_user(self):
    rabbit = Rabbit.objects.create()

    response = self.client.post(
      f"/api/rabbits/{rabbit.pk}/weights/",
      {"weight_grams": 1250},
      format="json",
    )

    self.assertEqual(response.status_code, 201)
    self.assertEqual(response.data["recorded_by"], self.user.pk)

  def test_status_update_records_authenticated_user(self):
    rabbit = Rabbit.objects.create()

    response = self.client.patch(
      f"/api/rabbits/{rabbit.pk}/",
      {"status": Rabbit.Status.SOLD},
      format="json",
    )

    self.assertEqual(response.status_code, 200)
    latest_history = rabbit.status_history.first()
    self.assertEqual(latest_history.new_status, Rabbit.Status.SOLD)
    self.assertEqual(latest_history.changed_by, self.user)

  def test_unauthenticated_requests_are_rejected(self):
    self.client.force_authenticate(user=None)

    response = self.client.get("/api/rabbits/")

    self.assertEqual(response.status_code, 401)
