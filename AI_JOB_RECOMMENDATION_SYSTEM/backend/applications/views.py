from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from accounts.permissions import IsApplicant, IsEmployer
from applicants.models import ApplicantProfile
from matching.services import calculate_and_save_match
from notifications.models import Notification

from .models import Application
from .serializers import (
    ApplicationSerializer,
    ApplicationStatusUpdateSerializer,
    InterviewSerializer,
)


class ApplicationViewSet(viewsets.ModelViewSet):
    """Submit, track, review, withdraw, and schedule interviews for applications."""

    serializer_class = ApplicationSerializer
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action in ("create", "withdraw"):
            return [IsApplicant()]
        if self.action in ("update_status", "schedule_interview"):
            return [IsEmployer()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        base = Application.objects.select_related(
            "job", "job__company", "job__employer__user", "applicant__user", "resume"
        ).prefetch_related("interviews")

        if user.role == "applicant":
            return base.filter(applicant__user=user)
        if user.role == "employer":
            qs = base.filter(job__employer__user=user)
            job_id = self.request.query_params.get("job_id")
            if job_id:
                qs = qs.filter(job_id=job_id)
            return qs
        if user.role == "admin" or user.is_staff:
            return base
        return base.none()

    def perform_create(self, serializer):
        profile, _ = ApplicantProfile.objects.get_or_create(user=self.request.user)
        job = serializer.validated_data["job"]
        if Application.objects.filter(applicant=profile, job=job).exists():
            raise ValidationError(
                {"detail": "You have already applied for this job."}
            )
        match = calculate_and_save_match(profile, job)
        application = serializer.save(
            applicant=profile,
            match_score_snapshot=match.overall_score,
        )
        Notification.objects.create(
            user=job.employer.user,
            title="New Job Application",
            message=f"{self.request.user.email} applied for {job.title}.",
            notification_type=Notification.NotificationType.APPLICATION,
        )

    @action(detail=True, methods=["post"], url_path="withdraw")
    def withdraw(self, request, pk=None):
        """Allow an applicant to withdraw their application."""
        application = self.get_object()
        if application.applicant.user != request.user:
            raise PermissionDenied("You can only withdraw your own application.")
        if application.status == Application.Status.WITHDRAWN:
            raise ValidationError({"detail": "Application is already withdrawn."})
        application.status = Application.Status.WITHDRAWN
        application.save(update_fields=["status", "updated_at"])
        return Response(ApplicationSerializer(application).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="status")
    def update_status(self, request, pk=None):
        """Allow the job-owning recruiter to update application status."""
        application = self.get_object()
        if application.job.employer.user != request.user:
            raise PermissionDenied("You do not have permission to review this application.")

        serializer = ApplicationStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        application.status = serializer.validated_data["status"]
        if serializer.validated_data["reviewer_notes"]:
            application.reviewer_notes = serializer.validated_data["reviewer_notes"]
        application.save(update_fields=["status", "reviewer_notes", "updated_at"])

        Notification.objects.create(
            user=application.applicant.user,
            title="Application Status Updated",
            message=f"Your application for {application.job.title} is now {application.get_status_display()}.",
            notification_type=Notification.NotificationType.APPLICATION,
        )
        return Response(ApplicationSerializer(application).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="interviews")
    def schedule_interview(self, request, pk=None):
        """Allow the job-owning recruiter to schedule an interview."""
        application = self.get_object()
        if application.job.employer.user != request.user:
            raise PermissionDenied("You do not have permission to schedule interviews for this application.")

        serializer = InterviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        interview = serializer.save(
            application=application,
            scheduled_by=request.user,
        )
        application.status = Application.Status.INTERVIEW_SCHEDULED
        application.save(update_fields=["status", "updated_at"])

        Notification.objects.create(
            user=application.applicant.user,
            title="Interview Scheduled",
            message=f"An interview for {application.job.title} has been scheduled.",
            notification_type=Notification.NotificationType.INTERVIEW,
        )
        return Response(InterviewSerializer(interview).data, status=status.HTTP_201_CREATED)
