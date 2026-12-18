from django.urls import path

from .views import (
    ApplicantJobMatchesView,
    JobCandidateMatchesView,
    JobMatchDetailView,
)

app_name = "matching"

urlpatterns = [
    path("my-jobs/", ApplicantJobMatchesView.as_view(), name="my-job-matches"),
    path("jobs/<uuid:job_id>/score/", JobMatchDetailView.as_view(), name="job-match-score"),
    path(
        "jobs/<uuid:job_id>/candidates/",
        JobCandidateMatchesView.as_view(),
        name="job-candidate-matches",
    ),
]
