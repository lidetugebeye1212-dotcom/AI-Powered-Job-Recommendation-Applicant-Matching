from ai_engine.recommendation_model import score_job_recommendation
from applicants.models import ApplicantProfile
from jobs.models import Job

from .models import JobRecommendation, RecommendationFeedback


def refresh_recommendations_for_applicant(applicant_profile: ApplicantProfile):
    """Generate or update personalized recommendations for active jobs."""
    active_jobs = Job.objects.active().select_related("company").prefetch_related(
        "required_skills"
    )
    existing_map = {
        rec.job_id: rec
        for rec in JobRecommendation.objects.filter(applicant=applicant_profile)
    }

    for job in active_jobs:
        scored = score_job_recommendation(applicant_profile, job)
        existing = existing_map.get(job.id)
        if existing:
            existing.score = scored["score"]
            existing.reason = scored["reason"]
            existing.save(update_fields=["score", "reason", "updated_at"])
        else:
            JobRecommendation.objects.create(
                applicant=applicant_profile,
                job=job,
                score=scored["score"],
                reason=scored["reason"],
            )

    return (
        JobRecommendation.objects.filter(
            applicant=applicant_profile,
            job__in=active_jobs,
        )
        .exclude(status=JobRecommendation.Status.DISMISSED)
        .select_related("job", "job__company")
        .order_by("-score", "-updated_at")
    )


def record_recommendation_feedback(
    recommendation: JobRecommendation, user, action: str, comment: str = ""
) -> RecommendationFeedback:
    """Record user feedback and update recommendation status when applicable."""
    valid_statuses = {
        JobRecommendation.Status.VIEWED,
        JobRecommendation.Status.SAVED,
        JobRecommendation.Status.DISMISSED,
        JobRecommendation.Status.APPLIED,
    }
    if action in valid_statuses and recommendation.status != action:
        recommendation.status = action
        recommendation.save(update_fields=["status", "updated_at"])

    return RecommendationFeedback.objects.create(
        recommendation=recommendation,
        user=user,
        action=action,
        comment=comment,
    )
