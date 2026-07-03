"""
service_requests/permissions.py

Object-level permission: a client may only ever touch their own
requests; a developer may only touch requests assigned to them; an
admin may touch anything. This runs AFTER the view-level
IsAuthenticated check, on each individual object.
"""
from rest_framework.permissions import BasePermission, SAFE_METHODS


class ServiceRequestObjectPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user

        if user.is_admin:
            return True

        if user.is_client:
            # Clients can read their own requests, and create comments/
            # attachments on them, but cannot edit status/assignment.
            if request.method in SAFE_METHODS:
                return obj.client_id == user.id
            return obj.client_id == user.id and view.action in ("retrieve",)

        if user.is_developer:
            # Developers can read & update (status/notes) requests
            # assigned to them.
            return obj.assigned_to_id == user.id

        return False
