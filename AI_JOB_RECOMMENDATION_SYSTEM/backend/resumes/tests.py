import io
import tempfile
import zipfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


def _build_sample_docx(lines: list[str]) -> bytes:
    """Create a minimal valid .docx archive in memory for testing."""
    paragraphs = "".join(
        f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in lines
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{paragraphs}</w:body></w:document>"
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", document_xml)
    return buf.getvalue()


class ResumeProcessingTests(APITestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            email="resume_user@example.com",
            password="StrongPassword123!",
            first_name="Ada",
            last_name="Lovelace",
            role=User.Role.APPLICANT,
        )
        self.employer = User.objects.create_user(
            email="resume_emp@example.com",
            password="StrongPassword123!",
            first_name="Grace",
            last_name="Hopper",
            role=User.Role.EMPLOYER,
        )
        self.resumes_url = reverse("resumes:resume-list")

    def test_rejects_unsupported_file_type_and_employer_access(self):
        self.client.force_authenticate(user=self.employer)
        emp_res = self.client.get(self.resumes_url)
        self.assertEqual(emp_res.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.applicant)
        bad_file = SimpleUploadedFile("notes.txt", b"hello", content_type="text/plain")
        res = self.client.post(self.resumes_url, {"file": bad_file}, format="multipart")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("file", res.data)

    def test_upload_docx_parses_reviews_and_applies_skills(self):
        docx_bytes = _build_sample_docx(
            [
                "Ada Lovelace",
                "Skills: Python, Django, PostgreSQL, Docker",
                "Experience",
                "Senior Backend Engineer at NeuralWorks (2022-2026)",
                "Education",
                "BSc Computer Science, State University",
                "Certifications",
                "AWS Certified Developer",
            ]
        )
        with tempfile.TemporaryDirectory() as tmp_media:
            with override_settings(MEDIA_ROOT=tmp_media):
                self.client.force_authenticate(user=self.applicant)
                upload = SimpleUploadedFile(
                    "ada_resume.docx",
                    docx_bytes,
                    content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
                create_res = self.client.post(
                    self.resumes_url, {"file": upload}, format="multipart"
                )
                self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
                self.assertEqual(create_res.data["parsing_status"], "completed")
                self.assertTrue(create_res.data["is_primary"])
                self.assertIn("Python", create_res.data["parsed_data"]["extracted_skills"])
                self.assertIn("Django", create_res.data["parsed_data"]["extracted_skills"])

                resume_id = create_res.data["id"]

                # Review & correct parsed data
                parsed_url = reverse("resumes:resume-parsed-data", args=[resume_id])
                patch_res = self.client.patch(
                    parsed_url,
                    {"extracted_skills": ["Python", "Django", "FastAPI"]},
                    format="json",
                )
                self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
                self.assertTrue(patch_res.data["is_reviewed_by_applicant"])
                self.assertIn("FastAPI", patch_res.data["extracted_skills"])

                # Apply skills to ApplicantProfile
                apply_url = reverse("resumes:resume-apply-skills", args=[resume_id])
                apply_res = self.client.post(apply_url)
                self.assertEqual(apply_res.status_code, status.HTTP_200_OK)
                self.assertEqual(
                    set(apply_res.data["added_skills"]),
                    {"Python", "Django", "FastAPI"},
                )

                # Re-applying does not create duplicates
                second_apply = self.client.post(apply_url)
                self.assertEqual(second_apply.data["added_skills"], [])
