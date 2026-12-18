import uuid

from django.conf import settings
from django.db import models

from applicants.models import ApplicantProfile
from jobs.models import Job


class JobRecommendation(models.Model):
    """Personalized job recommendation generated for an applicant."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        VIEWED = "viewed", "Viewed"
        SAVED = "saved", "Saved"
        DISMISSED = "dismissed", "Dismissed"
        APPLIED = "applied", "Applied"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    applicant = models.ForeignKey(
        ApplicantProfile,
        on_delete=models.CASCADE,
        related_name="recommendations",
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="recommendations",
    )
    score = models.FloatField()
    reason = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["applicant", "job"],
                name="unique_applicant_job_recommendation",
            )
        ]
        ordering = ["-score", "-updated_at"]

    def __str__(self):
        return f"Rec({self.applicant.user.email} -> {self.job.title}: {self.score}%)"


class RecommendationFeedback(models.Model):
    """Tracks user feedback events on recommendations."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recommendation = models.ForeignKey(
        JobRecommendation,
        on_delete=models.CASCADE,
        related_name="feedback_events",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recommendation_feedback",
    )
    action = models.CharField(max_length=30)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email}: {self.action}"
