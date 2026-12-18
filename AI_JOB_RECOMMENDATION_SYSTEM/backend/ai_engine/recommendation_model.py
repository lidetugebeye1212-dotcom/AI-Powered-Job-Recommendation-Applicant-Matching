from .matching_model import score_candidate_for_job


def score_job_recommendation(applicant_profile, job) -> dict:
    """Score a job for personalized recommendation, adding preference alignment."""
    match = score_candidate_for_job(applicant_profile, job)
    bonus = 0.0
    reasons = []

    if (
        applicant_profile.desired_work_type != "any"
        and applicant_profile.desired_work_type == job.work_type
    ):
        bonus += 5.0
        reasons.append(f"Matches preferred work type ({job.work_type})")

    if (
        applicant_profile.desired_job_title
        and applicant_profile.desired_job_title.strip().lower() in job.title.lower()
    ):
        bonus += 5.0
        reasons.append("Matches desired job title")

    if match["matched_skills"]:
        reasons.append(f"Matched skills: {', '.join(match['matched_skills'][:5])}")

    final_score = round(min(100.0, match["overall_score"] + bonus), 2)
    return {
        "score": final_score,
        "base_match_score": match["overall_score"],
        "preference_bonus": bonus,
        "reason": "; ".join(reasons) if reasons else "General profile and semantic alignment",
        "match_details": match,
    }
