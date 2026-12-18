from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsApplicant, IsEmployer
from applicants.models import ApplicantProfile
from jobs.models import Job
from matching.serializers import MatchScoreSerializer
from matching.services import rank_candidates_for_job

from .models import JobRecommendation
from .serializers import (
    JobRecommendationSerializer,
    RecommendationFeedbackInputSerializer,
    RecommendationFeedbackSerializer,
)
from .services import (
    record_recommendation_feedback,
    refresh_recommendations_for_applicant,
)


class MyJobRecommendationsView(generics.ListAPIView):
    """Return personalized, active, non-dismissed job recommendations."""

    permission_classes = [IsApplicant]
    serializer_class = JobRecommendationSerializer

    def get_queryset(self):
        profile, _ = ApplicantProfile.objects.get_or_create(user=self.request.user)
        return refresh_recommendations_for_applicant(profile)


class RecommendationHistoryView(generics.ListAPIView):
    """Return full recommendation history for the authenticated applicant."""

    permission_classes = [IsApplicant]
    serializer_class = JobRecommendationSerializer

    def get_queryset(self):
        profile, _ = ApplicantProfile.objects.get_or_create(user=self.request.user)
        return (
            JobRecommendation.objects.filter(applicant=profile)
            .select_related("job", "job__company")
            .order_by("-updated_at")
        )


class RecommendationFeedbackView(APIView):
    """Record applicant feedback (viewed/saved/dismissed/applied) on a recommendation."""

    permission_classes = [IsApplicant]

    def post(self, request, pk):
        profile, _ = ApplicantProfile.objects.get_or_create(user=request.user)
        recommendation = get_object_or_404(
            JobRecommendation, pk=pk, applicant=profile
        )
        serializer = RecommendationFeedbackInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        feedback = record_recommendation_feedback(
            recommendation,
            request.user,
            serializer.validated_data["action"],
            serializer.validated_data["comment"],
        )
        return Response(
            RecommendationFeedbackSerializer(feedback).data,
            status=status.HTTP_201_CREATED,
        )


class JobCandidateRecommendationsView(generics.ListAPIView):
    """Return ranked candidate recommendations for a recruiter's job posting."""

    permission_classes = [IsEmployer]
    serializer_class = MatchScoreSerializer

    def get_queryset(self):
        job = get_object_or_404(
            Job.objects.select_related("employer__user"), pk=self.kwargs["job_id"]
        )
        if job.employer.user != self.request.user:
            raise PermissionDenied("You do not have permission to view recommendations for this job.")
        return rank_candidates_for_job(job)
