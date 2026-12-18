from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsApplicant, IsEmployer
from applicants.models import ApplicantProfile
from jobs.models import Job

from .serializers import MatchScoreSerializer
from .services import (
    calculate_and_save_match,
    rank_candidates_for_job,
    rank_jobs_for_applicant,
)


class ApplicantJobMatchesView(generics.ListAPIView):
    """Return active jobs ranked by AI match score for the authenticated applicant."""

    permission_classes = [IsApplicant]
    serializer_class = MatchScoreSerializer

    def get_queryset(self):
        profile, _ = ApplicantProfile.objects.get_or_create(user=self.request.user)
        return rank_jobs_for_applicant(profile)


class JobMatchDetailView(APIView):
    """Compute and return detailed match score for an applicant and a specific active job."""

    permission_classes = [IsApplicant]

    def get(self, request, job_id):
        profile, _ = ApplicantProfile.objects.get_or_create(user=request.user)
        job = get_object_or_404(Job.objects.active(), pk=job_id)
        match = calculate_and_save_match(profile, job)
        return Response(MatchScoreSerializer(match).data, status=status.HTTP_200_OK)


class JobCandidateMatchesView(generics.ListAPIView):
    """Return open-to-work candidates ranked by AI match score for an employer's job."""

    permission_classes = [IsEmployer]
    serializer_class = MatchScoreSerializer

    def get_queryset(self):
        job = get_object_or_404(Job.objects.select_related("employer__user"), pk=self.kwargs["job_id"])
        if job.employer.user != self.request.user:
            raise PermissionDenied("You do not have permission to view candidates for this job.")
        return rank_candidates_for_job(job)
