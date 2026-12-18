from rest_framework.permissions import BasePermission


class IsApplicant(BasePermission):
    """Allow access only to authenticated users with the applicant role."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "applicant"
        )


class IsEmployer(BasePermission):
    """Allow access only to authenticated users with the employer role."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == "employer"
        )


class IsAdminRole(BasePermission):
    """Allow access only to authenticated users with the admin role or staff flag."""

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.role == "admin" or request.user.is_staff)
        )


class IsOwnerOrAdmin(BasePermission):
    """Allow object access to the owning user or an administrator."""

    def has_object_permission(self, request, view, obj):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.user.role == "admin" or request.user.is_staff:
            return True
        owner = getattr(obj, "user", obj)
        return owner == request.user
