from django.contrib.auth import get_user_model
from django.db.models import Avg, Count
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdminRole, IsApplicant, IsEmployer
from applicants.models import ApplicantProfile
from applications.models import Application, Interview
from employers.models import EmployerProfile
from jobs.models import Job
from matching.models import MatchScore
from recommendations.models import JobRecommendation

User = get_user_model()


class PlatformAnalyticsView(APIView):
    """Platform-wide summary metrics for administrators."""

    permission_classes = [IsAdminRole]

    def get(self, request):
        avg_match = MatchScore.objects.aggregate(avg=Avg("overall_score"))["avg"]
        return Response(
            {
                "users": {
                    "total": User.objects.count(),
                    "applicants": User.objects.filter(role=User.Role.APPLICANT).count(),
                    "employers": User.objects.filter(role=User.Role.EMPLOYER).count(),
                },
                "jobs": {
                    "total": Job.objects.count(),
                    "active": Job.objects.active().count(),
                },
                "applications": {
                    "total": Application.objects.count(),
                    "interviews": Interview.objects.count(),
                },
                "average_match_score": round(avg_match, 2) if avg_match is not None else 0.0,
            },
            status=status.HTTP_200_OK,
        )


class EmployerAnalyticsView(APIView):
    """Recruitment pipeline metrics for the authenticated employer."""

    permission_classes = [IsEmployer]

    def get(self, request):
        profile, _ = EmployerProfile.objects.get_or_create(user=request.user)
        jobs = Job.objects.filter(employer=profile)
        applications = Application.objects.filter(job__employer=profile)
        status_counts = {
            row["status"]: row["count"]
            for row in applications.values("status").annotate(count=Count("id"))
        }
        return Response(
            {
                "jobs_total": jobs.count(),
                "jobs_active": jobs.filter(status=Job.Status.OPEN).count(),
                "applications_total": applications.count(),
                "applications_by_status": status_counts,
                "interviews_total": Interview.objects.filter(
                    application__job__employer=profile
                ).count(),
            },
            status=status.HTTP_200_OK,
        )


class ApplicantAnalyticsView(APIView):
    """Personal job search metrics for the authenticated applicant."""

    permission_classes = [IsApplicant]

    def get(self, request):
        profile, _ = ApplicantProfile.objects.get_or_create(user=request.user)
        applications = Application.objects.filter(applicant=profile)
        status_counts = {
            row["status"]: row["count"]
            for row in applications.values("status").annotate(count=Count("id"))
        }
        return Response(
            {
                "profile_completion_percentage": profile.completion_percentage,
                "skills_count": profile.skills.count(),
                "applications_total": applications.count(),
                "applications_by_status": status_counts,
                "saved_recommendations": JobRecommendation.objects.filter(
                    applicant=profile, status=JobRecommendation.Status.SAVED
                ).count(),
            },
            status=status.HTTP_200_OK,
        )
