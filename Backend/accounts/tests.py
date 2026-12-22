from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework.authtoken.models import Token
from rest_framework import status

User = get_user_model()


class AccountTests(APITestCase):

    def setUp(self):
        self.pin = "123456"

    def create_account(self):
        user = User.objects.create_user(
            username="admin",
            password=None,
            is_staff=True,
            is_superuser=True
        )
        user.set_pin(self.pin)
        return user

    def test_setup_account(self):
        response = self.client.post(
            "/api/auth/setup/",
            {
                "pin": self.pin,
                "pin_confirmation": self.pin
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="admin").exists())

    def test_setup_cannot_be_repeated(self):
        self.create_account()

        response = self.client.post(
            "/api/auth/setup/",
            {
                "pin": self.pin,
                "pin_confirmation": self.pin
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_login_success(self):
        self.create_account()

        response = self.client.post(
            "/api/auth/login/",
            {"pin": self.pin},
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_login_wrong_pin(self):
        self.create_account()

        response = self.client.post(
            "/api/auth/login/",
            {"pin": "654321"},
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_pin_is_hashed(self):
        user = self.create_account()

        self.assertNotEqual(user.pin_hash, self.pin)
        self.assertTrue(user.check_pin(self.pin))

    def test_change_pin(self):
        user = self.create_account()
        token = Token.objects.create(user=user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.post(
            "/api/auth/change-pin/",
            {
                "current_pin": self.pin,
                "new_pin": "987654",
                "new_confirmation": "987654"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.check_pin("987654"))

    def test_logout(self):
        user = self.create_account()
        token = Token.objects.create(user=user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

        response = self.client.post("/api/auth/logout/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=user).exists())
