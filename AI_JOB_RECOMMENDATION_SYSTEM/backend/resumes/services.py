from ai_engine.resume_parser import extract_text_from_file, parse_resume_text
from applicants.models import ApplicantSkill

from .models import ParsedResumeData, Resume


def parse_and_save_resume(resume: Resume) -> Resume:
    """Extract text and structured fields from a resume without altering the original file."""
    resume.parsing_status = Resume.ParsingStatus.PROCESSING
    resume.parsing_error = ""
    resume.save(update_fields=["parsing_status", "parsing_error", "updated_at"])

    try:
        raw_text = extract_text_from_file(resume.file.path)
        parsed = parse_resume_text(raw_text)
        ParsedResumeData.objects.update_or_create(
            resume=resume,
            defaults={
                "raw_text": parsed["raw_text"],
                "extracted_skills": parsed["skills"],
                "extracted_education": parsed["education"],
                "extracted_experience": parsed["experience"],
                "extracted_certifications": parsed["certifications"],
            },
        )
        resume.parsing_status = Resume.ParsingStatus.COMPLETED
        resume.save(update_fields=["parsing_status", "updated_at"])
    except Exception as exc:
        resume.parsing_status = Resume.ParsingStatus.FAILED
        resume.parsing_error = str(exc)
        resume.save(update_fields=["parsing_status", "parsing_error", "updated_at"])

    return resume


def apply_parsed_skills_to_profile(resume: Resume) -> list[str]:
    """Sync extracted skills from a parsed resume into the applicant's profile."""
    parsed_data = getattr(resume, "parsed_data", None)
    if not parsed_data:
        return []

    existing = set(
        resume.applicant.skills.values_list("normalized_name", flat=True)
    )
    added = []
    for raw_skill in parsed_data.extracted_skills:
        cleaned = " ".join(str(raw_skill).split())
        normalized = cleaned.lower()
        if not cleaned or normalized in existing:
            continue
        ApplicantSkill.objects.create(
            profile=resume.applicant,
            name=cleaned,
        )
        existing.add(normalized)
        added.append(cleaned)
    return added
