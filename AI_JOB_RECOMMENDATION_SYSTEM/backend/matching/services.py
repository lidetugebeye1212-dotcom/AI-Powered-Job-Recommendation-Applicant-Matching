from ai_engine.matching_model import score_candidate_for_job
from applicants.models import ApplicantProfile
from jobs.models import Job

from .models import MatchScore


def calculate_and_save_match(applicant_profile: ApplicantProfile, job: Job) -> MatchScore:
    """Compute and persist the match score for an applicant-job pair."""
    result = score_candidate_for_job(applicant_profile, job)
    match, _ = MatchScore.objects.update_or_create(
        applicant=applicant_profile,
        job=job,
        defaults={
            "overall_score": result["overall_score"],
            "skill_score": result["skill_score"],
            "experience_score": result["experience_score"],
            "education_score": result["education_score"],
            "semantic_score": result["semantic_score"],
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"],
            "explanation": result["explanation"],
            "model_version": result["model_version"],
        },
    )
    return match


def rank_jobs_for_applicant(applicant_profile: ApplicantProfile):
    """Score all active jobs for an applicant and return them ranked by score."""
    active_jobs = Job.objects.active().select_related("company").prefetch_related(
        "required_skills"
    )
    for job in active_jobs:
        calculate_and_save_match(applicant_profile, job)

    return (
        MatchScore.objects.filter(
            applicant=applicant_profile,
            job__in=active_jobs,
        )
        .select_related("job", "job__company", "applicant", "applicant__user")
        .order_by("-overall_score", "-computed_at")
    )


def rank_candidates_for_job(job: Job):
    """Score all open-to-work applicants for a job and return them ranked by score."""
    applicants = ApplicantProfile.objects.filter(is_open_to_work=True).select_related(
        "user"
    ).prefetch_related("skills", "educations", "experiences", "resumes__parsed_data")

    for profile in applicants:
        calculate_and_save_match(profile, job)

    return (
        MatchScore.objects.filter(
            job=job,
            applicant__is_open_to_work=True,
        )
        .select_related("job", "job__company", "applicant", "applicant__user")
        .order_by("-overall_score", "-computed_at")
    )
