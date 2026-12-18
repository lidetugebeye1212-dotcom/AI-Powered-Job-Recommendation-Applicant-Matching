from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class AnalyticsTests(APITestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            email="ana_app@example.com",
            password="StrongPassword123!",
            first_name="App",
            last_name="User",
            role=User.Role.APPLICANT,
        )
        self.employer = User.objects.create_user(
            email="ana_emp@example.com",
            password="StrongPassword123!",
            first_name="Emp",
            last_name="User",
            role=User.Role.EMPLOYER,
        )
        self.admin = User.objects.create_user(
            email="ana_adm@example.com",
            password="StrongPassword123!",
            first_name="Adm",
            last_name="User",
            role=User.Role.ADMIN,
        )

    def test_role_scoped_analytics_endpoints(self):
        self.client.force_authenticate(user=self.applicant)
        self.assertEqual(
            self.client.get(reverse("analytics:applicant-analytics")).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.get(reverse("analytics:platform-analytics")).status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.client.force_authenticate(user=self.employer)
        self.assertEqual(
            self.client.get(reverse("analytics:employer-analytics")).status_code,
            status.HTTP_200_OK,
        )

        self.client.force_authenticate(user=self.admin)
        plat = self.client.get(reverse("analytics:platform-analytics"))
        self.assertEqual(plat.status_code, status.HTTP_200_OK)
        self.assertEqual(plat.data["users"]["total"], 3)

        health = self.client.get(reverse("health-check"))
        self.assertEqual(health.status_code, status.HTTP_200_OK)
        self.assertEqual(health.json()["status"], "ok")
