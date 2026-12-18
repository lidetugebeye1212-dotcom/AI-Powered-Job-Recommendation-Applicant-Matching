def build_job_profile_text(job) -> str:
    """Combine job title, description, requirements, and skills into searchable text."""
    skill_names = [s.name for s in job.required_skills.all()]
    parts = [
        job.title,
        job.description,
        job.responsibilities,
        job.requirements,
        " ".join(skill_names),
    ]
    return "\n".join(p for p in parts if p)


def get_job_skill_sets(job) -> tuple[dict[str, str], dict[str, str]]:
    """Return (mandatory_skills, optional_skills) mapped from normalized_name -> display name."""
    mandatory = {}
    optional = {}
    for skill in job.required_skills.all():
        if skill.is_mandatory:
            mandatory[skill.normalized_name] = skill.name
        else:
            optional[skill.normalized_name] = skill.name
    return mandatory, optional
