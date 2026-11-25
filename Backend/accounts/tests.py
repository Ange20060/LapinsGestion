from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from .models import User


class PinAuthenticationTests(TestCase):
  def setUp(self):
    self.user = User.objects.create_user(
      username="pinuser",
      password="TestPassword123!",
    )
    self.user.set_pin("123456")
    self.user.save()
    self.client = APIClient()

  def test_expired_lock_resets_failed_attempts(self):
    self.user.pin_failed_attempts = 5
    self.user.pin_locked_until = timezone.now() - timedelta(minutes=1)
    self.user.save(update_fields=["pin_failed_attempts", "pin_locked_until"])

    response = self.client.post(
      "/api/auth/login/",
      {"username": self.user.username, "pin": "000000"},
      format="json",
    )

    self.user.refresh_from_db()
    self.assertEqual(response.status_code, 401)
    self.assertEqual(self.user.pin_failed_attempts, 1)

  def test_set_pin_uses_matching_confirmation(self):
    self.client.force_authenticate(user=self.user)

    response = self.client.post(
      "/api/auth/set-pin/",
      {"pin": "654321", "confirmation": "654321"},
      format="json",
    )

    self.user.refresh_from_db()
    self.assertEqual(response.status_code, 200)
    self.assertTrue(self.user.verify_pin("654321"))

  def test_login_with_correct_pin_returns_token(self):
    response = self.client.post(
      "/api/auth/login/",
      {"username": self.user.username, "pin": "123456"},
      format="json",
    )

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response.data["user"]["username"], self.user.username)
    self.assertTrue(response.data["token"])
