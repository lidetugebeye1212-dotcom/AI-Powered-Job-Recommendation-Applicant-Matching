from rest_framework import serializers

from .models import (
    ApplicantProfile,
    ApplicantSkill,
    Certification,
    Education,
    Experience,
)


def _validate_date_range(attrs, instance=None, start_key="start_date", end_key="end_date", current_key=None):
    """Ensure end_date is not earlier than start_date and clear end_date when current."""
    start = attrs.get(start_key, getattr(instance, start_key, None))
    end = attrs.get(end_key, getattr(instance, end_key, None))
    is_current = attrs.get(current_key, getattr(instance, current_key, False)) if current_key else False

    if is_current:
        attrs[end_key] = None
        return attrs

    if start and end and end < start:
        raise serializers.ValidationError(
            {end_key: f"{end_key.replace('_', ' ').capitalize()} cannot be earlier than {start_key.replace('_', ' ')}."}
        )
    return attrs


class ApplicantSkillSerializer(serializers.ModelSerializer):
    """Serializer for applicant skills with case-insensitive duplicate prevention."""

    class Meta:
        model = ApplicantSkill
        fields = ["id", "name", "normalized_name", "proficiency", "years_used", "created_at"]
        read_only_fields = ["id", "normalized_name", "created_at"]

    def validate_name(self, value):
        cleaned = " ".join(value.split())
        if not cleaned:
            raise serializers.ValidationError("Skill name cannot be blank.")
        return cleaned

    def validate(self, attrs):
        profile = self.context.get("profile")
        if profile and "name" in attrs:
            normalized = attrs["name"].lower()
            qs = profile.skills.filter(normalized_name=normalized)
            if self.instance is not None:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": "This skill is already added to your profile."}
                )
        return attrs


class EducationSerializer(serializers.ModelSerializer):
    """Serializer for applicant education records."""

    class Meta:
        model = Education
        fields = [
            "id",
            "institution",
            "degree",
            "field_of_study",
            "start_date",
            "end_date",
            "is_current",
            "description",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        return _validate_date_range(attrs, instance=self.instance, current_key="is_current")


class ExperienceSerializer(serializers.ModelSerializer):
    """Serializer for applicant work experience records."""

    class Meta:
        model = Experience
        fields = [
            "id",
            "company_name",
            "job_title",
            "location",
            "start_date",
            "end_date",
            "is_current",
            "description",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        return _validate_date_range(attrs, instance=self.instance, current_key="is_current")


class CertificationSerializer(serializers.ModelSerializer):
    """Serializer for applicant certification records."""

    class Meta:
        model = Certification
        fields = [
            "id",
            "name",
            "issuing_organization",
            "issue_date",
            "expiration_date",
            "credential_url",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        return _validate_date_range(
            attrs,
            instance=self.instance,
            start_key="issue_date",
            end_key="expiration_date",
        )


class ApplicantProfileSerializer(serializers.ModelSerializer):
    """Full applicant profile with nested items and completion percentage."""

    user_email = serializers.EmailField(source="user.email", read_only=True)
    completion_percentage = serializers.IntegerField(read_only=True)
    skills = ApplicantSkillSerializer(many=True, read_only=True)
    educations = EducationSerializer(many=True, read_only=True)
    experiences = ExperienceSerializer(many=True, read_only=True)
    certifications = CertificationSerializer(many=True, read_only=True)

    class Meta:
        model = ApplicantProfile
        fields = [
            "id",
            "user_email",
            "headline",
            "summary",
            "phone",
            "location",
            "years_of_experience",
            "desired_job_title",
            "desired_work_type",
            "portfolio_url",
            "linkedin_url",
            "github_url",
            "is_open_to_work",
            "completion_percentage",
            "skills",
            "educations",
            "experiences",
            "certifications",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "user_email",
            "completion_percentage",
            "created_at",
            "updated_at",
        ]
