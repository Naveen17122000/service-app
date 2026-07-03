"""
activity_logs/views.py

API Endpoint (nested under service requests, read-only / immutable):
  GET /api/v1/requests/{request_id}/activity/
"""
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied

from service_requests.models import ServiceRequest
from .models import ActivityLog
from .serializers import ActivityLogSerializer


class ActivityLogListView(generics.ListAPIView):
    serializer_class = ActivityLogSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        service_request = get_object_or_404(ServiceRequest, pk=self.kwargs["request_id"])
        user = self.request.user

        if not (
            user.is_admin
            or (user.is_client and service_request.client_id == user.id)
            or (user.is_developer and service_request.assigned_to_id == user.id)
        ):
            raise PermissionDenied("You do not have access to this request's activity log.")

        return ActivityLog.objects.filter(service_request=service_request).select_related("user")
