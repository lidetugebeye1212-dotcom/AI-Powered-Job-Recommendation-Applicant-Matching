from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from accounts.permissions import IsAdminRole, IsEmployer
from employers.models import EmployerProfile

from .models import Job, JobCategory
from .serializers import JobCategorySerializer, JobSerializer


class JobCategoryViewSet(viewsets.ModelViewSet):
    """Public read access to job categories; admin-only writes."""

    queryset = JobCategory.objects.all()
    serializer_class = JobCategorySerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsAdminRole()]


class JobViewSet(viewsets.ModelViewSet):
    """Job CRUD, search, filtering, and closing workflow."""

    serializer_class = JobSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsEmployer()]

    def get_queryset(self):
        qs = Job.objects.select_related("company", "category", "employer").prefetch_related(
            "required_skills"
        )

        # Employers requesting ?mine=true or modifying/closing their own jobs see all statuses
        user = getattr(self.request, "user", None)
        if self.action in ("update", "partial_update", "destroy", "close"):
            return qs

        if (
            self.action in ("list", "retrieve")
            and self.request.query_params.get("mine") == "true"
            and user
            and user.is_authenticated
            and user.role == "employer"
        ):
            qs = qs.filter(employer__user=user)
        else:
            qs = qs.active()

        return self._apply_filters(qs)

    def _apply_filters(self, qs):
        params = self.request.query_params

        q = params.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(description__icontains=q)
                | Q(location__icontains=q)
                | Q(company__name__icontains=q)
                | Q(required_skills__name__icontains=q)
            ).distinct()

        for field in ("work_type", "employment_type", "experience_level", "status"):
            val = params.get(field, "").strip()
            if val:
                qs = qs.filter(**{field: val})

        category = params.get("category", "").strip()
        if category:
            qs = qs.filter(Q(category__slug=category) | Q(category__id=category))

        location = params.get("location", "").strip()
        if location:
            qs = qs.filter(location__icontains=location)

        skill = params.get("skill", "").strip().lower()
        if skill:
            qs = qs.filter(required_skills__normalized_name=skill).distinct()

        return qs

    def _ensure_job_owner(self, job):
        if job.employer.user != self.request.user:
            raise PermissionDenied("You do not have permission to modify this job.")

    def perform_create(self, serializer):
        profile, _ = EmployerProfile.objects.select_related("company").get_or_create(
            user=self.request.user
        )
        if profile.company is None:
            raise ValidationError(
                {"company": "Create or link a company before posting a job."}
            )
        serializer.save(employer=profile, company=profile.company)

    def perform_update(self, serializer):
        self._ensure_job_owner(serializer.instance)
        serializer.save()

    def perform_destroy(self, instance):
        self._ensure_job_owner(instance)
        instance.delete()

    @action(detail=True, methods=["post"], url_path="close")
    def close(self, request, pk=None):
        """Close an open or draft job posting."""
        job = self.get_object()
        self._ensure_job_owner(job)
        job.status = Job.Status.CLOSED
        job.save(update_fields=["status", "updated_at"])
        return Response(JobSerializer(job).data, status=status.HTTP_200_OK)
