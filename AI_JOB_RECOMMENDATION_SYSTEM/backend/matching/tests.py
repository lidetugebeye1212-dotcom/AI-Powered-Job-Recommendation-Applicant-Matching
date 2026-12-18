from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from ai_engine.matching_model import MODEL_VERSION, score_candidate_for_job
from applicants.models import ApplicantProfile, ApplicantSkill, Education
from employers.models import Company, EmployerProfile
from jobs.models import Job, JobRequiredSkill

User = get_user_model()


class MatchingEngineTests(APITestCase):
    def setUp(self):
        self.applicant_strong_user = User.objects.create_user(
            email="strong@example.com",
            password="StrongPassword123!",
            first_name="Ada",
            last_name="Lovelace",
            role=User.Role.APPLICANT,
        )
        self.applicant_weak_user = User.objects.create_user(
            email="weak@example.com",
            password="StrongPassword123!",
            first_name="Bob",
            last_name="Smith",
            role=User.Role.APPLICANT,
        )
        self.employer_user = User.objects.create_user(
            email="recruiter@example.com",
            password="StrongPassword123!",
            first_name="Grace",
            last_name="Hopper",
            role=User.Role.EMPLOYER,
        )
        self.other_employer_user = User.objects.create_user(
            email="other_recruiter@example.com",
            password="StrongPassword123!",
            first_name="Alan",
            last_name="Kay",
            role=User.Role.EMPLOYER,
        )

        # Strong applicant profile
        self.strong_profile = ApplicantProfile.objects.create(
            user=self.applicant_strong_user,
            headline="Senior Python & Django Backend Engineer",
            summary="Built scalable Django REST APIs and PostgreSQL services.",
            years_of_experience=5,
            is_open_to_work=True,
        )
        ApplicantSkill.objects.create(profile=self.strong_profile, name="Python")
        ApplicantSkill.objects.create(profile=self.strong_profile, name="Django")
        ApplicantSkill.objects.create(profile=self.strong_profile, name="PostgreSQL")
        Education.objects.create(
            profile=self.strong_profile,
            institution="State University",
            degree="BSc Computer Science",
            start_date="2016-09-01",
            end_date="2020-06-01",
        )

        # Weak applicant profile
        self.weak_profile = ApplicantProfile.objects.create(
            user=self.applicant_weak_user,
            headline="Junior Designer",
            summary="Graphic design and UI mockups.",
            years_of_experience=1,
            is_open_to_work=True,
        )
        ApplicantSkill.objects.create(profile=self.weak_profile, name="Figma")

        # Employer & Jobs
        company = Company.objects.create(name="NeuralWorks", location="Remote")
        emp_profile = EmployerProfile.objects.create(user=self.employer_user, company=company)
        other_company = Company.objects.create(name="OtherCo", location="NYC")
        EmployerProfile.objects.create(user=self.other_employer_user, company=other_company)

        self.python_job = Job.objects.create(
            employer=emp_profile,
            company=company,
            title="Senior Python Django Engineer",
            description="Build scalable Django REST APIs with PostgreSQL.",
            location="Remote",
            min_experience_years=3,
            status=Job.Status.OPEN,
        )
        JobRequiredSkill.objects.create(job=self.python_job, name="Python", is_mandatory=True)
        JobRequiredSkill.objects.create(job=self.python_job, name="Django", is_mandatory=True)
        JobRequiredSkill.objects.create(job=self.python_job, name="Docker", is_mandatory=False)

        self.java_job = Job.objects.create(
            employer=emp_profile,
            company=company,
            title="Java Spring Boot Engineer",
            description="Enterprise Java microservices.",
            location="Remote",
            min_experience_years=5,
            status=Job.Status.OPEN,
        )
        JobRequiredSkill.objects.create(job=self.java_job, name="Java", is_mandatory=True)

        self.closed_job = Job.objects.create(
            employer=emp_profile,
            company=company,
            title="Closed Python Role",
            description="Python",
            location="Remote",
            status=Job.Status.CLOSED,
        )

    def test_scoring_is_reproducible_and_includes_breakdown(self):
        first = score_candidate_for_job(self.strong_profile, self.python_job)
        second = score_candidate_for_job(self.strong_profile, self.python_job)
        self.assertEqual(first, second)
        self.assertEqual(first["model_version"], MODEL_VERSION)
        self.assertEqual(first["matched_skills"], ["Django", "Python"])
        self.assertEqual(first["missing_skills"], ["Docker"])
        self.assertIn("weights", first["explanation"])

    def test_applicant_job_matches_ranking_and_detail(self):
        self.client.force_authenticate(user=self.applicant_strong_user)
        res = self.client.get(reverse("matching:my-job-matches"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        # Closed job excluded, only 2 active jobs ranked
        self.assertEqual(res.data["count"], 2)
        results = res.data["results"]
        self.assertEqual(results[0]["job_id"], str(self.python_job.id))
        self.assertGreater(results[0]["overall_score"], results[1]["overall_score"])

        detail_res = self.client.get(
            reverse("matching:job-match-score", args=[self.python_job.id])
        )
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_res.data["matched_skills"], ["Django", "Python"])

    def test_employer_candidate_ranking_and_ownership(self):
        url = reverse("matching:job-candidate-matches", args=[self.python_job.id])

        # Other employer is forbidden
        self.client.force_authenticate(user=self.other_employer_user)
        forbidden = self.client.get(url)
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        # Owner gets candidates ranked with strong_profile first
        self.client.force_authenticate(user=self.employer_user)
        res = self.client.get(url)
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 2)
        results = res.data["results"]
        self.assertEqual(results[0]["applicant_email"], "strong@example.com")
        self.assertGreater(results[0]["overall_score"], results[1]["overall_score"])
