from django.urls import path

from .views import (
    ApplicantAnalyticsView,
    EmployerAnalyticsView,
    PlatformAnalyticsView,
)

app_name = "analytics"

urlpatterns = [
    path("platform/", PlatformAnalyticsView.as_view(), name="platform-analytics"),
    path("employer/", EmployerAnalyticsView.as_view(), name="employer-analytics"),
    path("applicant/", ApplicantAnalyticsView.as_view(), name="applicant-analytics"),
]
