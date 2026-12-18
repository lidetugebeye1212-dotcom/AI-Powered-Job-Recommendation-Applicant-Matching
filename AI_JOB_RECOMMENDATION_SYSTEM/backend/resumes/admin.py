from django.contrib import admin

from .models import ParsedResumeData, Resume


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = (
        "original_filename",
        "applicant",
        "file_type",
        "file_size",
        "is_primary",
        "parsing_status",
        "uploaded_at",
    )
    search_fields = ("original_filename", "applicant__user__email")
    list_filter = ("file_type", "parsing_status", "is_primary")


@admin.register(ParsedResumeData)
class ParsedResumeDataAdmin(admin.ModelAdmin):
    list_display = ("resume", "is_reviewed_by_applicant", "parsed_at", "updated_at")
    list_filter = ("is_reviewed_by_applicant",)
