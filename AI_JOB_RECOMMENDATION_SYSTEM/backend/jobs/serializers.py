from rest_framework import serializers

from .models import Job, JobCategory, JobRequiredSkill


class JobCategorySerializer(serializers.ModelSerializer):
    """Serializer for job categories."""

    class Meta:
        model = JobCategory
        fields = ["id", "name", "slug"]
        read_only_fields = ["id", "slug"]


class JobRequiredSkillSerializer(serializers.ModelSerializer):
    """Serializer for skills required by a job posting."""

    class Meta:
        model = JobRequiredSkill
        fields = ["id", "name", "normalized_name", "is_mandatory"]
        read_only_fields = ["id", "normalized_name"]

    def validate_name(self, value):
        cleaned = " ".join(value.split())
        if not cleaned:
            raise serializers.ValidationError("Skill name cannot be blank.")
        return cleaned


def _sync_required_skills(job, skills_data):
    """Replace a job's required skills with a deduplicated list."""
    job.required_skills.all().delete()
    seen = set()
    to_create = []
    for item in skills_data:
        cleaned = " ".join(item["name"].split())
        normalized = cleaned.lower()
        if not cleaned or normalized in seen:
            continue
        seen.add(normalized)
        to_create.append(
            JobRequiredSkill(
                job=job,
                name=cleaned,
                normalized_name=normalized,
                is_mandatory=item.get("is_mandatory", True),
            )
        )
    if to_create:
        JobRequiredSkill.objects.bulk_create(to_create)


class JobSerializer(serializers.ModelSerializer):
    """Serializer for job postings with nested required skills."""

    company_name = serializers.CharField(source="company.name", read_only=True)
    category_name = serializers.CharField(
        source="category.name", read_only=True, default=None
    )
    required_skills = JobRequiredSkillSerializer(many=True, required=False)
    is_expired = serializers.BooleanField(read_only=True)

    class Meta:
        model = Job
        fields = [
            "id",
            "employer",
            "company",
            "company_name",
            "category",
            "category_name",
            "title",
            "description",
            "responsibilities",
            "requirements",
            "location",
            "work_type",
            "employment_type",
            "experience_level",
            "min_experience_years",
            "salary_min",
            "salary_max",
            "currency",
            "status",
            "expires_at",
            "is_expired",
            "required_skills",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "employer",
            "company",
            "company_name",
            "category_name",
            "is_expired",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        salary_min = attrs.get("salary_min", getattr(self.instance, "salary_min", None))
        salary_max = attrs.get("salary_max", getattr(self.instance, "salary_max", None))
        if salary_min is not None and salary_max is not None and salary_max < salary_min:
            raise serializers.ValidationError(
                {"salary_max": "Maximum salary cannot be less than minimum salary."}
            )
        return attrs

    def create(self, validated_data):
        skills_data = validated_data.pop("required_skills", [])
        job = super().create(validated_data)
        if skills_data:
            _sync_required_skills(job, skills_data)
        return job

    def update(self, instance, validated_data):
        skills_data = validated_data.pop("required_skills", None)
        job = super().update(instance, validated_data)
        if skills_data is not None:
            _sync_required_skills(job, skills_data)
        return job
