from django.contrib import admin

from .models import MatchScore


@admin.register(MatchScore)
class MatchScoreAdmin(admin.ModelAdmin):
    list_display = (
        "applicant",
        "job",
        "overall_score",
        "skill_score",
        "semantic_score",
        "model_version",
        "computed_at",
    )
    search_fields = ("applicant__user__email", "job__title", "model_version")
    list_filter = ("model_version",)
