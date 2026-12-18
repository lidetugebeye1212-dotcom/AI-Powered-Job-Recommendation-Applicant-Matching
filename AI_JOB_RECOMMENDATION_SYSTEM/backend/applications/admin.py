from django.contrib import admin

from .models import Application, Interview


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "applicant",
        "job",
        "status",
        "match_score_snapshot",
        "applied_at",
    )
    list_filter = ("status",)
    search_fields = ("applicant__user__email", "job__title")


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("application", "scheduled_at", "mode", "outcome")
    list_filter = ("mode", "outcome")
