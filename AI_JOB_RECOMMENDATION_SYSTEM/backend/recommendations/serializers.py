from rest_framework import serializers

from .models import JobRecommendation, RecommendationFeedback


class JobRecommendationSerializer(serializers.ModelSerializer):
    """Serializer for personalized job recommendations."""

    job_id = serializers.UUIDField(source="job.id", read_only=True)
    job_title = serializers.CharField(source="job.title", read_only=True)
    company_name = serializers.CharField(source="job.company.name", read_only=True)
    location = serializers.CharField(source="job.location", read_only=True)
    work_type = serializers.CharField(source="job.work_type", read_only=True)

    class Meta:
        model = JobRecommendation
        fields = [
            "id",
            "job_id",
            "job_title",
            "company_name",
            "location",
            "work_type",
            "score",
            "reason",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class RecommendationFeedbackInputSerializer(serializers.Serializer):
    """Validates feedback actions on a recommendation."""

    action = serializers.ChoiceField(
        choices=["viewed", "saved", "dismissed", "applied", "helpful", "not_relevant"]
    )
    comment = serializers.CharField(required=False, allow_blank=True, default="")


class RecommendationFeedbackSerializer(serializers.ModelSerializer):
    """Read serializer for stored feedback events."""

    class Meta:
        model = RecommendationFeedback
        fields = ["id", "recommendation", "action", "comment", "created_at"]
        read_only_fields = fields
