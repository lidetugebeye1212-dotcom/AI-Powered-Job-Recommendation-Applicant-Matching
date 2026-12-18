import uuid

from django.db import models

from applicants.models import ApplicantProfile
from jobs.models import Job


class MatchScore(models.Model):
    """Stores reproducible AI match scores and breakdown for an applicant-job pair."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    applicant = models.ForeignKey(
        ApplicantProfile,
        on_delete=models.CASCADE,
        related_name="match_scores",
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name="match_scores",
    )
    overall_score = models.FloatField()
    skill_score = models.FloatField()
    experience_score = models.FloatField()
    education_score = models.FloatField()
    semantic_score = models.FloatField()
    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    explanation = models.JSONField(default=dict, blank=True)
    model_version = models.CharField(max_length=50)
    computed_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["applicant", "job"],
                name="unique_applicant_job_match_score",
            )
        ]
        ordering = ["-overall_score", "-computed_at"]

    def __str__(self):
        return f"{self.applicant.user.email} -> {self.job.title}: {self.overall_score}%"
