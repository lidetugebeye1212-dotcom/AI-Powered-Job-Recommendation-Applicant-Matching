from types import SimpleNamespace

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .permissions import IsAdminRole, IsApplicant, IsEmployer, IsOwnerOrAdmin

User = get_user_model()


class AuthEndpointsTests(APITestCase):
    def setUp(self):
        self.register_url = reverse("accounts:register")
        self.login_url = reverse("accounts:login")
        self.refresh_url = reverse("accounts:token-refresh")
        self.me_url = reverse("accounts:me")
        self.change_password_url = reverse("accounts:change-password")

    def test_register_applicant_returns_tokens_and_user(self):
        payload = {
            "email": "Applicant@Example.com",
            "first_name": "Ada",
            "last_name": "Lovelace",
            "role": "applicant",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user"]["email"], "applicant@example.com")
        self.assertEqual(response.data["user"]["role"], "applicant")
        self.assertIn("access", response.data["tokens"])
        self.assertIn("refresh", response.data["tokens"])

    def test_register_blocks_admin_role(self):
        payload = {
            "email": "badadmin@example.com",
            "first_name": "Bad",
            "last_name": "Admin",
            "role": "admin",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
        }
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("role", response.data)

    def test_login_me_and_change_password_flow(self):
        user = User.objects.create_user(
            email="employer@example.com",
            password="StrongPassword123!",
            first_name="Grace",
            last_name="Hopper",
            role=User.Role.EMPLOYER,
        )

        # Unauthenticated /me/ is rejected
        unauth_res = self.client.get(self.me_url)
        self.assertEqual(unauth_res.status_code, status.HTTP_401_UNAUTHORIZED)

        # Login
        login_res = self.client.post(
            self.login_url,
            {"email": user.email, "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)
        access = login_res.data["access"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        # Update profile (role cannot be escalated)
        patch_res = self.client.patch(
            self.me_url,
            {"first_name": "Updated", "role": "admin"},
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["first_name"], "Updated")
        self.assertEqual(patch_res.data["role"], User.Role.EMPLOYER)

        # Change password
        pw_res = self.client.post(
            self.change_password_url,
            {
                "old_password": "StrongPassword123!",
                "new_password": "NewStrongPassword456!",
                "new_password_confirm": "NewStrongPassword456!",
            },
            format="json",
        )
        self.assertEqual(pw_res.status_code, status.HTTP_200_OK)

        # Login with new password
        self.client.credentials()
        new_login = self.client.post(
            self.login_url,
            {"email": user.email, "password": "NewStrongPassword456!"},
            format="json",
        )
        self.assertEqual(new_login.status_code, status.HTTP_200_OK)


class RolePermissionsTests(APITestCase):
    def test_role_permission_classes(self):
        applicant = User.objects.create_user(
            email="app@example.com",
            password="StrongPassword123!",
            first_name="App",
            last_name="User",
            role=User.Role.APPLICANT,
        )
        employer = User.objects.create_user(
            email="emp@example.com",
            password="StrongPassword123!",
            first_name="Emp",
            last_name="User",
            role=User.Role.EMPLOYER,
        )
        admin = User.objects.create_user(
            email="adm@example.com",
            password="StrongPassword123!",
            first_name="Adm",
            last_name="User",
            role=User.Role.ADMIN,
        )

        self.assertTrue(IsApplicant().has_permission(SimpleNamespace(user=applicant), None))
        self.assertFalse(IsApplicant().has_permission(SimpleNamespace(user=employer), None))
        self.assertTrue(IsEmployer().has_permission(SimpleNamespace(user=employer), None))
        self.assertTrue(IsAdminRole().has_permission(SimpleNamespace(user=admin), None))

        owned_obj = SimpleNamespace(user=applicant)
        self.assertTrue(
            IsOwnerOrAdmin().has_object_permission(SimpleNamespace(user=applicant), None, owned_obj)
        )
        self.assertFalse(
            IsOwnerOrAdmin().has_object_permission(SimpleNamespace(user=employer), None, owned_obj)
        )
        self.assertTrue(
            IsOwnerOrAdmin().has_object_permission(SimpleNamespace(user=admin), None, owned_obj)
        )
