from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from accounts.permissions import IsApplicant
from applicants.models import ApplicantProfile

from .models import Resume
from .serializers import ParsedResumeDataSerializer, ResumeSerializer
from .services import apply_parsed_skills_to_profile, parse_and_save_resume


class ResumeViewSet(viewsets.ModelViewSet):
    """Upload, parse, review, and manage applicant resumes."""

    permission_classes = [IsApplicant]
    serializer_class = ResumeSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def _get_profile(self):
        profile, _ = ApplicantProfile.objects.get_or_create(user=self.request.user)
        return profile

    def get_queryset(self):
        return Resume.objects.filter(applicant=self._get_profile()).select_related(
            "parsed_data"
        )

    def perform_create(self, serializer):
        profile = self._get_profile()
        is_first = not profile.resumes.exists()
        is_primary = True if is_first else serializer.validated_data.get("is_primary", False)
        resume = serializer.save(
            applicant=profile,
            is_primary=is_primary,
        )
        if resume.is_primary:
            profile.resumes.exclude(pk=resume.pk).update(is_primary=False)
        parse_and_save_resume(resume)

    @action(detail=True, methods=["get", "patch"], url_path="parsed-data")
    def parsed_data(self, request, pk=None):
        """Retrieve or correct parsed data extracted from this resume."""
        resume = self.get_object()
        parsed = getattr(resume, "parsed_data", None)
        if not parsed:
            return Response(
                {"detail": "Parsed data is not available for this resume."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if request.method == "GET":
            return Response(ParsedResumeDataSerializer(parsed).data)

        serializer = ParsedResumeDataSerializer(
            parsed, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(is_reviewed_by_applicant=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="apply-skills")
    def apply_skills(self, request, pk=None):
        """Sync extracted resume skills into the applicant's profile."""
        resume = self.get_object()
        added = apply_parsed_skills_to_profile(resume)
        return Response({"added_skills": added}, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="set-primary")
    def set_primary(self, request, pk=None):
        """Mark this resume as the applicant's primary resume."""
        resume = self.get_object()
        resume.applicant.resumes.exclude(pk=resume.pk).update(is_primary=False)
        resume.is_primary = True
        resume.save(update_fields=["is_primary", "updated_at"])
        return Response(ResumeSerializer(resume).data, status=status.HTTP_200_OK)
