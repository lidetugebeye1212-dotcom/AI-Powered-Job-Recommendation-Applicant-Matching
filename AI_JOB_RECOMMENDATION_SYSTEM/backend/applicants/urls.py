from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ApplicantSkillViewSet,
    CertificationViewSet,
    EducationViewSet,
    ExperienceViewSet,
    MyApplicantProfileView,
)

app_name = "applicants"

router = DefaultRouter()
router.register("skills", ApplicantSkillViewSet, basename="skill")
router.register("educations", EducationViewSet, basename="education")
router.register("experiences", ExperienceViewSet, basename="experience")
router.register("certifications", CertificationViewSet, basename="certification")

urlpatterns = [
    path("me/", MyApplicantProfileView.as_view(), name="my-profile"),
    path("me/", include(router.urls)),
]
