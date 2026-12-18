from rest_framework import serializers

from .models import MatchScore


class MatchScoreSerializer(serializers.ModelSerializer):
    """Serializer for AI match scores and transparent criteria breakdown."""

    job_id = serializers.UUIDField(source="job.id", read_only=True)
    job_title = serializers.CharField(source="job.title", read_only=True)
    company_name = serializers.CharField(source="job.company.name", read_only=True)
    applicant_id = serializers.UUIDField(source="applicant.id", read_only=True)
    applicant_email = serializers.EmailField(source="applicant.user.email", read_only=True)
    applicant_name = serializers.SerializerMethodField()

    class Meta:
        model = MatchScore
        fields = [
            "id",
            "job_id",
            "job_title",
            "company_name",
            "applicant_id",
            "applicant_email",
            "applicant_name",
            "overall_score",
            "skill_score",
            "experience_score",
            "education_score",
            "semantic_score",
            "matched_skills",
            "missing_skills",
            "explanation",
            "model_version",
            "computed_at",
        ]
        read_only_fields = fields

    def get_applicant_name(self, obj):
        user = obj.applicant.user
        return f"{user.first_name} {user.last_name}".strip()
