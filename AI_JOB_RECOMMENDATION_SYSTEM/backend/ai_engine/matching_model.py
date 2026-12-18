from .job_analyzer import build_job_profile_text, get_job_skill_sets
from .similarity import text_similarity

MODEL_VERSION = "hybrid-tfidf-v1"

WEIGHTS = {
    "skills": 0.50,
    "experience": 0.20,
    "education": 0.10,
    "semantic": 0.20,
}


def _build_applicant_text(applicant_profile) -> str:
    """Build combined text from applicant profile, skills, experience, and primary resume."""
    parts = [
        applicant_profile.headline,
        applicant_profile.summary,
        applicant_profile.desired_job_title,
        " ".join(s.name for s in applicant_profile.skills.all()),
        " ".join(
            f"{e.job_title} {e.description}" for e in applicant_profile.experiences.all()
        ),
        " ".join(
            f"{ed.degree} {ed.field_of_study}" for ed in applicant_profile.educations.all()
        ),
    ]
    primary_resume = applicant_profile.resumes.filter(
        is_primary=True, parsing_status="completed"
    ).select_related("parsed_data").first()
    if primary_resume and getattr(primary_resume, "parsed_data", None):
        parts.append(primary_resume.parsed_data.raw_text)
    return "\n".join(p for p in parts if p)


def _score_skills(applicant_profile, job) -> tuple[float, list[str], list[str]]:
    mandatory, optional = get_job_skill_sets(job)
    applicant_skills = {
        s.normalized_name: s.name for s in applicant_profile.skills.all()
    }

    if not mandatory and not optional:
        return 100.0, [], []

    matched_mandatory = [name for norm, name in mandatory.items() if norm in applicant_skills]
    missing_mandatory = [name for norm, name in mandatory.items() if norm not in applicant_skills]
    matched_optional = [name for norm, name in optional.items() if norm in applicant_skills]
    missing_optional = [name for norm, name in optional.items() if norm not in applicant_skills]

    if mandatory and optional:
        m_ratio = len(matched_mandatory) / len(mandatory)
        o_ratio = len(matched_optional) / len(optional)
        score = (0.75 * m_ratio + 0.25 * o_ratio) * 100.0
    elif mandatory:
        score = (len(matched_mandatory) / len(mandatory)) * 100.0
    else:
        score = (len(matched_optional) / len(optional)) * 100.0

    matched = sorted(set(matched_mandatory + matched_optional))
    missing = sorted(set(missing_mandatory + missing_optional))
    return round(score, 2), matched, missing


def _score_experience(applicant_profile, job) -> float:
    required = job.min_experience_years or 0
    if required == 0:
        return 100.0
    actual = applicant_profile.years_of_experience or 0
    if actual >= required:
        return 100.0
    return round((actual / required) * 100.0, 2)


def _score_education(applicant_profile) -> float:
    return 100.0 if applicant_profile.educations.exists() else 40.0


def score_candidate_for_job(applicant_profile, job) -> dict:
    """Calculate reproducible hybrid match score and breakdown for an applicant-job pair."""
    skill_score, matched_skills, missing_skills = _score_skills(applicant_profile, job)
    experience_score = _score_experience(applicant_profile, job)
    education_score = _score_education(applicant_profile)

    applicant_text = _build_applicant_text(applicant_profile)
    job_text = build_job_profile_text(job)
    semantic_score = round(text_similarity(applicant_text, job_text) * 100.0, 2)

    overall = (
        WEIGHTS["skills"] * skill_score
        + WEIGHTS["experience"] * experience_score
        + WEIGHTS["education"] * education_score
        + WEIGHTS["semantic"] * semantic_score
    )

    return {
        "overall_score": round(overall, 2),
        "skill_score": skill_score,
        "experience_score": experience_score,
        "education_score": education_score,
        "semantic_score": semantic_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "model_version": MODEL_VERSION,
        "explanation": {
            "weights": WEIGHTS,
            "applicant_years_experience": applicant_profile.years_of_experience,
            "job_min_experience_years": job.min_experience_years,
            "matched_skill_count": len(matched_skills),
            "missing_skill_count": len(missing_skills),
        },
    }
