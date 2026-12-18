from django.contrib import admin

from .models import (
    ApplicantProfile,
    ApplicantSkill,
    Certification,
    Education,
    Experience,
)


@admin.register(ApplicantProfile)
class ApplicantProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "headline",
        "location",
        "years_of_experience",
        "desired_work_type",
        "is_open_to_work",
    )
    search_fields = ("user__email", "headline", "desired_job_title", "location")
    list_filter = ("desired_work_type", "is_open_to_work")


@admin.register(ApplicantSkill)
class ApplicantSkillAdmin(admin.ModelAdmin):
    list_display = ("name", "profile", "proficiency", "years_used")
    search_fields = ("name", "normalized_name", "profile__user__email")
    list_filter = ("proficiency",)


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("degree", "institution", "profile", "start_date", "is_current")
    search_fields = ("institution", "degree", "field_of_study", "profile__user__email")


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("job_title", "company_name", "profile", "start_date", "is_current")
    search_fields = ("company_name", "job_title", "profile__user__email")


@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ("name", "issuing_organization", "profile", "issue_date")
    search_fields = ("name", "issuing_organization", "profile__user__email")
