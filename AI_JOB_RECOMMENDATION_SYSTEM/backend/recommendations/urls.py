from django.urls import path

from .views import (
    JobCandidateRecommendationsView,
    MyJobRecommendationsView,
    RecommendationFeedbackView,
    RecommendationHistoryView,
)

app_name = "recommendations"

urlpatterns = [
    path("my-jobs/", MyJobRecommendationsView.as_view(), name="my-job-recommendations"),
    path("history/", RecommendationHistoryView.as_view(), name="history"),
    path("<uuid:pk>/feedback/", RecommendationFeedbackView.as_view(), name="feedback"),
    path(
        "jobs/<uuid:job_id>/candidates/",
        JobCandidateRecommendationsView.as_view(),
        name="job-candidate-recommendations",
    ),
]
