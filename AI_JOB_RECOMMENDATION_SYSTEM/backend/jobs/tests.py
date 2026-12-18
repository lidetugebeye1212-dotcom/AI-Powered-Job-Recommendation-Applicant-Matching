from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from employers.models import Company, EmployerProfile
from .models import Job

User = get_user_model()


class JobWorkflowTests(APITestCase):
    def setUp(self):
        self.employer1 = User.objects.create_user(
            email="recruiter1@example.com",
            password="StrongPassword123!",
            first_name="Recruiter",
            last_name="One",
            role=User.Role.EMPLOYER,
        )
        self.employer2 = User.objects.create_user(
            email="recruiter2@example.com",
            password="StrongPassword123!",
            first_name="Recruiter",
            last_name="Two",
            role=User.Role.EMPLOYER,
        )
        self.company1 = Company.objects.create(name="NeuralWorks", location="Remote")
        self.company2 = Company.objects.create(name="OtherCorp", location="NYC")
        self.profile1 = EmployerProfile.objects.create(
            user=self.employer1, company=self.company1
        )
        self.profile2 = EmployerProfile.objects.create(
            user=self.employer2, company=self.company2
        )
        self.jobs_url = reverse("jobs:job-list")

    def test_employer_without_company_cannot_post_job(self):
        no_co_user = User.objects.create_user(
            email="noco@example.com",
            password="StrongPassword123!",
            first_name="No",
            last_name="Company",
            role=User.Role.EMPLOYER,
        )
        self.client.force_authenticate(user=no_co_user)
        res = self.client.post(
            self.jobs_url,
            {"title": "ML Engineer", "description": "Build models", "location": "Remote"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("company", res.data)

    def test_create_search_filter_close_and_ownership(self):
        self.client.force_authenticate(user=self.employer1)
        create_res = self.client.post(
            self.jobs_url,
            {
                "title": "Senior Django & AI Engineer",
                "description": "Build recommendation pipelines.",
                "location": "Remote",
                "work_type": "remote",
                "employment_type": "full_time",
                "experience_level": "senior",
                "salary_min": 120000,
                "salary_max": 160000,
                "required_skills": [
                    {"name": "Python", "is_mandatory": True},
                    {"name": "  python ", "is_mandatory": False},
                    {"name": "Django", "is_mandatory": True},
                ],
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        job_id = create_res.data["id"]
        # Duplicate Python was deduplicated
        self.assertEqual(len(create_res.data["required_skills"]), 2)

        # Expired job should be excluded from public listing
        Job.objects.create(
            employer=self.profile1,
            company=self.company1,
            title="Expired Role",
            description="Old",
            location="NYC",
            status=Job.Status.OPEN,
            expires_at=timezone.now() - timedelta(days=1),
        )

        # Public search & filter (unauthenticated)
        self.client.force_authenticate(user=None)
        list_res = self.client.get(self.jobs_url, {"q": "Django", "skill": "python"})
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data["count"], 1)
        self.assertEqual(list_res.data["results"][0]["id"], job_id)

        # Another employer cannot modify or close the job
        self.client.force_authenticate(user=self.employer2)
        close_url = reverse("jobs:job-close", args=[job_id])
        forbidden_close = self.client.post(close_url)
        self.assertEqual(forbidden_close.status_code, status.HTTP_403_FORBIDDEN)

        # Owner closes the job
        self.client.force_authenticate(user=self.employer1)
        close_res = self.client.post(close_url)
        self.assertEqual(close_res.status_code, status.HTTP_200_OK)
        self.assertEqual(close_res.data["status"], Job.Status.CLOSED)

        # Public list now excludes closed job; ?mine=true still includes it
        public_after = self.client.get(self.jobs_url)
        self.assertEqual(public_after.data["count"], 0)

        mine_after = self.client.get(self.jobs_url, {"mine": "true"})
        self.assertEqual(mine_after.data["count"], 2)
