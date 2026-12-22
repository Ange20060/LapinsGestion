from django.test import TestCase
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model


User = get_user_model()


class DashboardTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="dashboardtest",
            password="testpassword123"
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_dashboard_endpoint(self):

        response = self.client.get(
            "/api/dashboard/overview/"
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn("livestock", response.data)
        self.assertIn("breeding", response.data)
        self.assertIn("cages", response.data)
        self.assertIn("feeding", response.data)
        self.assertIn("health", response.data)
        self.assertIn("finance", response.data)

    def test_dashboard_livestock_structure(self):

        response = self.client.get(
            "/api/dashboard/overview/"
        )

        livestock = response.data["livestock"]

        self.assertIn("total", livestock)
        self.assertIn("active", livestock)
        self.assertIn("male", livestock)
        self.assertIn("female", livestock)

    def test_dashboard_finance_structure(self):

        response = self.client.get(
            "/api/dashboard/overview/"
        )

        finance = response.data["finance"]

        self.assertIn("total_income", finance)
        self.assertIn("total_expenses", finance)
        self.assertIn("balance", finance)
        self.assertIn("monthly_balance", finance)
