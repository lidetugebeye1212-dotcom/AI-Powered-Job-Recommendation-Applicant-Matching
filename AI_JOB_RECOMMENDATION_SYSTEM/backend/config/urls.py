
from django.contrib import admin
from django.urls import include, path

from .views import health_check

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health_check, name="health-check"),
    path("api/v1/auth/", include("accounts.urls")),
    path("api/v1/applicants/", include("applicants.urls")),
    path("api/v1/employers/", include("employers.urls")),
    path("api/v1/jobs/", include("jobs.urls")),
    path("api/v1/resumes/", include("resumes.urls")),
    path("api/v1/matching/", include("matching.urls")),
    path("api/v1/recommendations/", include("recommendations.urls")),
    path("api/v1/applications/", include("applications.urls")),
    path("api/v1/notifications/", include("notifications.urls")),
    path("api/v1/analytics/", include("analytics.urls")),
]
