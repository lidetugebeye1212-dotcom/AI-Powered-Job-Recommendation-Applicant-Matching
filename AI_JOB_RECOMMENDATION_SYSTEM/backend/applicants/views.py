from rest_framework import generics, viewsets

from accounts.permissions import IsApplicant

from .models import (
    ApplicantProfile,
    ApplicantSkill,
    Certification,
    Education,
    Experience,
)
from .serializers import (
    ApplicantProfileSerializer,
    ApplicantSkillSerializer,
    CertificationSerializer,
    EducationSerializer,
    ExperienceSerializer,
)


class MyApplicantProfileView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated applicant's profile."""

    permission_classes = [IsApplicant]
    serializer_class = ApplicantProfileSerializer

    def get_object(self):
        profile, _ = ApplicantProfile.objects.get_or_create(user=self.request.user)
        return profile


class _BaseProfileItemViewSet(viewsets.ModelViewSet):
    """Shared CRUD ViewSet scoped to the authenticated applicant's profile."""

    permission_classes = [IsApplicant]
    model = None

    def get_profile(self):
        if not hasattr(self, "_cached_profile"):
            self._cached_profile, _ = ApplicantProfile.objects.get_or_create(
                user=self.request.user
            )
        return self._cached_profile

    def get_queryset(self):
        return self.model.objects.filter(profile=self.get_profile())

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if getattr(self, "request", None) and self.request.user.is_authenticated:
            context["profile"] = self.get_profile()
        return context

    def perform_create(self, serializer):
        serializer.save(profile=self.get_profile())


class ApplicantSkillViewSet(_BaseProfileItemViewSet):
    model = ApplicantSkill
    serializer_class = ApplicantSkillSerializer


class EducationViewSet(_BaseProfileItemViewSet):
    model = Education
    serializer_class = EducationSerializer


class ExperienceViewSet(_BaseProfileItemViewSet):
    model = Experience
    serializer_class = ExperienceSerializer


class CertificationViewSet(_BaseProfileItemViewSet):
    model = Certification
    serializer_class = CertificationSerializer
