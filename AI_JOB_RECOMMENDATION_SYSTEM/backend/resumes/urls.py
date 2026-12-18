from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ResumeViewSet

app_name = "resumes"

router = DefaultRouter()
router.register("", ResumeViewSet, basename="resume")

urlpatterns = [
    path("", include(router.urls)),
]
