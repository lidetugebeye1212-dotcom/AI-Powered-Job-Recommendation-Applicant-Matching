from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from employers.models import Company, EmployerProfile
from jobs.models import Job
from notifications.models import Notification

User = get_user_model()


class ApplicationAndInterviewTests(APITestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            email="app_flow@example.com",
            password="StrongPassword123!",
            first_name="Ada",
            last_name="Lovelace",
            role=User.Role.APPLICANT,
        )
        self.employer = User.objects.create_user(
            email="emp_flow@example.com",
            password="StrongPassword123!",
            first_name="Grace",
            last_name="Hopper",
            role=User.Role.EMPLOYER,
        )
        company = Company.objects.create(name="NeuralWorks", location="Remote")
        emp_profile = EmployerProfile.objects.create(user=self.employer, company=company)
        self.job = Job.objects.create(
            employer=emp_profile,
            company=company,
            title="Backend Engineer",
            description="Django APIs",
            location="Remote",
            status=Job.Status.OPEN,
        )
        self.apps_url = reverse("applications:application-list")

    def test_apply_prevent_duplicate_review_interview_and_withdraw(self):
        self.client.force_authenticate(user=self.applicant)
        create_res = self.client.post(
            self.apps_url,
            {"job": str(self.job.id), "cover_letter": "Excited to join!"},
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        app_id = create_res.data["id"]
        self.assertIsNotNone(create_res.data["match_score_snapshot"])

        # Duplicate application blocked
        dup_res = self.client.post(
            self.apps_url, {"job": str(self.job.id)}, format="json"
        )
        self.assertEqual(dup_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Employer received notification, shortlists, and schedules interview
        self.assertEqual(Notification.objects.filter(user=self.employer).count(), 1)
        self.client.force_authenticate(user=self.employer)

        status_res = self.client.post(
            reverse("applications:application-update-status", args=[app_id]),
            {"status": "shortlisted", "reviewer_notes": "Strong match"},
            format="json",
        )
        self.assertEqual(status_res.status_code, status.HTTP_200_OK)
        self.assertEqual(status_res.data["status"], "shortlisted")

        interview_res = self.client.post(
            reverse("applications:application-schedule-interview", args=[app_id]),
            {
                "scheduled_at": "2027-01-15T10:00:00Z",
                "mode": "online",
                "location_or_link": "https://meet.example.com/abc",
            },
            format="json",
        )
        self.assertEqual(interview_res.status_code, status.HTTP_201_CREATED)

        # Applicant received notifications and can withdraw
        self.assertEqual(Notification.objects.filter(user=self.applicant).count(), 2)
        self.client.force_authenticate(user=self.applicant)
        withdraw_res = self.client.post(
            reverse("applications:application-withdraw", args=[app_id])
        )
        self.assertEqual(withdraw_res.status_code, status.HTTP_200_OK)
        self.assertEqual(withdraw_res.data["status"], "withdrawn")
