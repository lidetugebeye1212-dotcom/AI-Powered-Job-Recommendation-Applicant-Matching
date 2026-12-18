from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CompanyViewSet, MyEmployerProfileView

app_name = "employers"

router = DefaultRouter()
router.register("companies", CompanyViewSet, basename="company")

urlpatterns = [
    path("me/", MyEmployerProfileView.as_view(), name="my-profile"),
    path("", include(router.urls)),
]
