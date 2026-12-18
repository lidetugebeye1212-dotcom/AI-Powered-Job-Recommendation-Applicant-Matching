import os

from rest_framework import serializers

from .models import ParsedResumeData, Resume

MAX_RESUME_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".pdf": Resume.FileType.PDF, ".docx": Resume.FileType.DOCX}


class ParsedResumeDataSerializer(serializers.ModelSerializer):
    """Serializer allowing applicants to review and correct parsed resume fields."""

    class Meta:
        model = ParsedResumeData
        fields = [
            "id",
            "raw_text",
            "extracted_skills",
            "extracted_education",
            "extracted_experience",
            "extracted_certifications",
            "is_reviewed_by_applicant",
            "parsed_at",
            "updated_at",
        ]
        read_only_fields = ["id", "raw_text", "parsed_at", "updated_at"]


class ResumeSerializer(serializers.ModelSerializer):
    """Serializer for resume uploads and status tracking."""

    parsed_data = ParsedResumeDataSerializer(read_only=True)

    class Meta:
        model = Resume
        fields = [
            "id",
            "file",
            "original_filename",
            "file_type",
            "file_size",
            "is_primary",
            "parsing_status",
            "parsing_error",
            "parsed_data",
            "uploaded_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "original_filename",
            "file_type",
            "file_size",
            "parsing_status",
            "parsing_error",
            "parsed_data",
            "uploaded_at",
            "updated_at",
        ]

    def validate_file(self, value):
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise serializers.ValidationError(
                "Unsupported file type. Only PDF and DOCX files are allowed."
            )
        if value.size > MAX_RESUME_SIZE_BYTES:
            raise serializers.ValidationError(
                "Resume file size must not exceed 5 MB."
            )
        return value

    def create(self, validated_data):
        uploaded_file = validated_data["file"]
        ext = os.path.splitext(uploaded_file.name)[1].lower()
        validated_data["original_filename"] = os.path.basename(uploaded_file.name)
        validated_data["file_type"] = ALLOWED_EXTENSIONS[ext]
        validated_data["file_size"] = uploaded_file.size
        return super().create(validated_data)
