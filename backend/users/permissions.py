"""
users/permissions.py

Role-Based Access Control (RBAC) enforced at the API permission layer -
not just hidden in the UI. A developer hitting an admin-only endpoint
gets 403 (authenticated but not authorised), not just a hidden button.

These permission classes are reused across every app.
"""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdmin(BasePermission):
    """Allows access only to admin users."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsDeveloper(BasePermission):
    """Allows access only to developer users."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_developer)


class IsClient(BasePermission):
    """Allows access only to client users."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_client)


class IsAdminOrDeveloper(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_admin or request.user.is_developer)
        )


class IsAdminOrReadOnly(BasePermission):
    """Anyone authenticated can read; only admins can write."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)
