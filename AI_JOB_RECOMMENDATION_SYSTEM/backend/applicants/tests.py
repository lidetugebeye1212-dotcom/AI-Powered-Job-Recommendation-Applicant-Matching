from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class ApplicantProfileTests(APITestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            email="applicant1@example.com",
            password="StrongPassword123!",
            first_name="Ada",
            last_name="Lovelace",
            role=User.Role.APPLICANT,
        )
        self.other_applicant = User.objects.create_user(
            email="applicant2@example.com",
            password="StrongPassword123!",
            first_name="Alan",
            last_name="Turing",
            role=User.Role.APPLICANT,
        )
        self.employer = User.objects.create_user(
            email="employer1@example.com",
            password="StrongPassword123!",
            first_name="Grace",
            last_name="Hopper",
            role=User.Role.EMPLOYER,
        )
        self.profile_url = reverse("applicants:my-profile")
        self.skills_url = reverse("applicants:skill-list")
        self.educations_url = reverse("applicants:education-list")
        self.experiences_url = reverse("applicants:experience-list")

    def test_employer_cannot_access_applicant_profile(self):
        self.client.force_authenticate(user=self.employer)
        res = self.client.get(self.profile_url)
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_profile_completion_and_nested_items(self):
        self.client.force_authenticate(user=self.applicant)

        # Auto-created empty profile starts at 0%
        initial = self.client.get(self.profile_url)
        self.assertEqual(initial.status_code, status.HTTP_200_OK)
        self.assertEqual(initial.data["completion_percentage"], 0)

        # Update core profile fields
        patch_res = self.client.patch(
            self.profile_url,
            {
                "headline": "Backend Python Developer",
                "summary": "Experienced with Django and ML.",
                "location": "Remote",
                "desired_job_title": "AI Engineer",
                "desired_work_type": "remote",
            },
            format="json",
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)

        # Add skill, education, and experience
        skill_res = self.client.post(
            self.skills_url,
            {"name": "  Python  ", "proficiency": "expert", "years_used": 5},
            format="json",
        )
        self.assertEqual(skill_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(skill_res.data["name"], "Python")
        self.assertEqual(skill_res.data["normalized_name"], "python")

        edu_res = self.client.post(
            self.educations_url,
            {
                "institution": "State University",
                "degree": "BSc",
                "field_of_study": "Computer Science",
                "start_date": "2018-09-01",
                "end_date": "2022-06-01",
            },
            format="json",
        )
        self.assertEqual(edu_res.status_code, status.HTTP_201_CREATED)

        exp_res = self.client.post(
            self.experiences_url,
            {
                "company_name": "Tech Corp",
                "job_title": "Software Engineer",
                "start_date": "2022-07-01",
                "is_current": True,
            },
            format="json",
        )
        self.assertEqual(exp_res.status_code, status.HTTP_201_CREATED)

        final = self.client.get(self.profile_url)
        self.assertEqual(final.status_code, status.HTTP_200_OK)
        self.assertEqual(final.data["completion_percentage"], 100)

    def test_duplicate_skill_and_invalid_dates_rejected(self):
        self.client.force_authenticate(user=self.applicant)

        first = self.client.post(self.skills_url, {"name": "Django"}, format="json")
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)

        dup = self.client.post(self.skills_url, {"name": "  django "}, format="json")
        self.assertEqual(dup.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", dup.data)

        bad_edu = self.client.post(
            self.educations_url,
            {
                "institution": "State University",
                "degree": "BSc",
                "start_date": "2022-01-01",
                "end_date": "2020-01-01",
            },
            format="json",
        )
        self.assertEqual(bad_edu.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("end_date", bad_edu.data)

    def test_applicant_cannot_access_other_applicant_skill(self):
        self.client.force_authenticate(user=self.applicant)
        created = self.client.post(self.skills_url, {"name": "SQL"}, format="json")
        skill_id = created.data["id"]

        self.client.force_authenticate(user=self.other_applicant)
        detail_url = reverse("applicants:skill-detail", args=[skill_id])
        res = self.client.get(detail_url)
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
