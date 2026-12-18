from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class EmployerAndCompanyTests(APITestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            email="app@example.com",
            password="StrongPassword123!",
            first_name="App",
            last_name="User",
            role=User.Role.APPLICANT,
        )
        self.employer1 = User.objects.create_user(
            email="emp1@example.com",
            password="StrongPassword123!",
            first_name="Emp",
            last_name="One",
            role=User.Role.EMPLOYER,
        )
        self.employer2 = User.objects.create_user(
            email="emp2@example.com",
            password="StrongPassword123!",
            first_name="Emp",
            last_name="Two",
            role=User.Role.EMPLOYER,
        )
        self.me_url = reverse("employers:my-profile")
        self.companies_url = reverse("employers:company-list")

    def test_applicant_blocked_from_employer_profile(self):
        self.client.force_authenticate(user=self.applicant)
        res = self.client.get(self.me_url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_create_company_links_profile_and_enforces_ownership(self):
        self.client.force_authenticate(user=self.employer1)
        create_res = self.client.post(
            self.companies_url,
            {"name": "Acme AI", "industry": "Software", "location": "Remote"},
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        company_id = create_res.data["id"]

        me_res = self.client.get(self.me_url)
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data["company"]["id"], company_id)

        # Another employer cannot update Acme AI
        self.client.force_authenticate(user=self.employer2)
        detail_url = reverse("employers:company-detail", args=[company_id])
        patch_res = self.client.patch(detail_url, {"name": "Hijacked"}, format="json")
        self.assertEqual(patch_res.status_code, status.HTTP_403_FORBIDDEN)
