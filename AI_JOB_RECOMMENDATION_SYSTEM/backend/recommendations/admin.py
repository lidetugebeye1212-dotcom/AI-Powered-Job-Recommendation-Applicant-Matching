from django.contrib import admin

from .models import JobRecommendation, RecommendationFeedback


@admin.register(JobRecommendation)
class JobRecommendationAdmin(admin.ModelAdmin):
    list_display = ("applicant", "job", "score", "status", "updated_at")
    list_filter = ("status",)
    search_fields = ("applicant__user__email", "job__title")


@admin.register(RecommendationFeedback)
class RecommendationFeedbackAdmin(admin.ModelAdmin):
    list_display = ("recommendation", "user", "action", "created_at")
    list_filter = ("action",)
