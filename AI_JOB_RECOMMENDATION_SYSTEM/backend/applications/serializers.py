from rest_framework import serializers

from jobs.models import Job
from resumes.models import Resume

from .models import Application, Interview


class InterviewSerializer(serializers.ModelSerializer):
    """Serializer for interview scheduling and outcomes."""

    class Meta:
        model = Interview
        fields = [
            "id",
            "application",
            "scheduled_at",
            "mode",
            "location_or_link",
            "notes",
            "outcome",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "application", "created_at", "updated_at"]


class ApplicationSerializer(serializers.ModelSerializer):
    """Read/create serializer for job applications."""

    job_title = serializers.CharField(source="job.title", read_only=True)
    company_name = serializers.CharField(source="job.company.name", read_only=True)
    applicant_email = serializers.EmailField(source="applicant.user.email", read_only=True)
    interviews = InterviewSerializer(many=True, read_only=True)

    class Meta:
        model = Application
        fields = [
            "id",
            "job",
            "job_title",
            "company_name",
            "applicant_email",
            "resume",
            "cover_letter",
            "status",
            "match_score_snapshot",
            "reviewer_notes",
            "interviews",
            "applied_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "job_title",
            "company_name",
            "applicant_email",
            "status",
            "match_score_snapshot",
            "reviewer_notes",
            "interviews",
            "applied_at",
            "updated_at",
        ]

    def validate_job(self, value):
        if not Job.objects.active().filter(pk=value.pk).exists():
            raise serializers.ValidationError("This job is closed or expired.")
        return value

    def validate_resume(self, value):
        if value is not None:
            request = self.context.get("request")
            if request and value.applicant.user != request.user:
                raise serializers.ValidationError("You can only attach your own resume.")
        return value


class ApplicationStatusUpdateSerializer(serializers.Serializer):
    """Validates recruiter status updates on an application."""

    status = serializers.ChoiceField(
        choices=[
            Application.Status.UNDER_REVIEW,
            Application.Status.SHORTLISTED,
            Application.Status.INTERVIEW_SCHEDULED,
            Application.Status.OFFERED,
            Application.Status.REJECTED,
        ]
    )
    reviewer_notes = serializers.CharField(required=False, allow_blank=True, default="")
