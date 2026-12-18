from rest_framework import generics, permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from accounts.permissions import IsEmployer

from .models import Company, EmployerProfile
from .serializers import CompanySerializer, EmployerProfileSerializer


class MyEmployerProfileView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated employer's profile."""

    permission_classes = [IsEmployer]
    serializer_class = EmployerProfileSerializer

    def get_object(self):
        profile, _ = EmployerProfile.objects.select_related("company").get_or_create(
            user=self.request.user
        )
        return profile


class CompanyViewSet(viewsets.ModelViewSet):
    """Public read access to companies; employer-scoped write access."""

    queryset = Company.objects.all()
    serializer_class = CompanySerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsEmployer()]

    def perform_create(self, serializer):
        company = serializer.save()
        profile, _ = EmployerProfile.objects.get_or_create(user=self.request.user)
        if profile.company is None:
            profile.company = company
            profile.save(update_fields=["company"])

    def _ensure_company_member(self, company):
        if not company.recruiters.filter(user=self.request.user).exists():
            raise PermissionDenied("You do not have permission to modify this company.")

    def perform_update(self, serializer):
        self._ensure_company_member(serializer.instance)
        serializer.save()

    def perform_destroy(self, instance):
        self._ensure_company_member(instance)
        instance.delete()
