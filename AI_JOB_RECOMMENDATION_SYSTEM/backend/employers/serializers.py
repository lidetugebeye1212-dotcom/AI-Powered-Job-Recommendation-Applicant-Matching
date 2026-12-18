from rest_framework import serializers

from .models import Company, EmployerProfile


class CompanySerializer(serializers.ModelSerializer):
    """Serializer for company details."""

    class Meta:
        model = Company
        fields = [
            "id",
            "name",
            "industry",
            "company_size",
            "website",
            "location",
            "description",
            "is_verified",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_verified", "created_at", "updated_at"]


class EmployerProfileSerializer(serializers.ModelSerializer):
    """Serializer for recruiter profile with nested company info."""

    user_email = serializers.EmailField(source="user.email", read_only=True)
    company = CompanySerializer(read_only=True)
    company_id = serializers.PrimaryKeyRelatedField(
        queryset=Company.objects.all(),
        source="company",
        write_only=True,
        required=False,
        allow_null=True,
    )

    class Meta:
        model = EmployerProfile
        fields = [
            "id",
            "user_email",
            "company",
            "company_id",
            "job_title",
            "phone",
            "is_primary_recruiter",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "user_email", "created_at", "updated_at"]
