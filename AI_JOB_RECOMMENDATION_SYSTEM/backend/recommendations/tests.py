from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from applicants.models import ApplicantProfile, ApplicantSkill
from employers.models import Company, EmployerProfile
from jobs.models import Job, JobRequiredSkill

User = get_user_model()


class RecommendationTests(APITestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            email="rec_app@example.com",
            password="StrongPassword123!",
            first_name="Ada",
            last_name="Lovelace",
            role=User.Role.APPLICANT,
        )
        self.employer = User.objects.create_user(
            email="rec_emp@example.com",
            password="StrongPassword123!",
            first_name="Grace",
            last_name="Hopper",
            role=User.Role.EMPLOYER,
        )
        self.profile = ApplicantProfile.objects.create(
            user=self.applicant,
            desired_job_title="AI Engineer",
            desired_work_type="remote",
            years_of_experience=4,
        )
        ApplicantSkill.objects.create(profile=self.profile, name="Python")

        company = Company.objects.create(name="NeuralWorks", location="Remote")
        emp_profile = EmployerProfile.objects.create(user=self.employer, company=company)
        self.job = Job.objects.create(
            employer=emp_profile,
            company=company,
            title="AI Engineer",
            description="Python ML systems",
            location="Remote",
            work_type="remote",
            status=Job.Status.OPEN,
        )
        JobRequiredSkill.objects.create(job=self.job, name="Python")
        self.closed_job = Job.objects.create(
            employer=emp_profile,
            company=company,
            title="Closed AI Engineer",
            description="Old",
            location="Remote",
            status=Job.Status.CLOSED,
        )

    def test_recommendations_exclude_closed_and_dismissed_jobs(self):
        self.client.force_authenticate(user=self.applicant)
        my_recs_url = reverse("recommendations:my-job-recommendations")

        res = self.client.get(my_recs_url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        rec_id = res.data["results"][0]["id"]

        # Dismiss the recommendation via feedback
        feedback_url = reverse("recommendations:feedback", args=[rec_id])
        fb_res = self.client.post(
            feedback_url,
            {"action": "dismissed", "comment": "Already interviewed"},
            format="json",
        )
        self.assertEqual(fb_res.status_code, status.HTTP_201_CREATED)

        # Dismissed recommendation is excluded from active feed, still in history
        after = self.client.get(my_recs_url)
        self.assertEqual(after.data["count"], 0)

        history = self.client.get(reverse("recommendations:history"))
        self.assertEqual(history.data["count"], 1)
        self.assertEqual(history.data["results"][0]["status"], "dismissed")
