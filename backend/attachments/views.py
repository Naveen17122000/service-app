"""
attachments/views.py

API Endpoint (1 of the 16, nested under service requests):
  15. GET/POST /api/v1/requests/{request_id}/attachments/

Access rule: only the admin, the request's client, or the developer
it is assigned to may view/upload attachments for that request.
"""
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied

from service_requests.models import ServiceRequest
from .models import Attachment
from .serializers import AttachmentSerializer


class AttachmentListCreateView(generics.ListCreateAPIView):
    serializer_class = AttachmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def _get_service_request(self):
        return get_object_or_404(ServiceRequest, pk=self.kwargs["request_id"])

    def _check_access(self, service_request):
        user = self.request.user
        if user.is_admin:
            return
        if user.is_client and service_request.client_id == user.id:
            return
        if user.is_developer and service_request.assigned_to_id == user.id:
            return
        raise PermissionDenied("You do not have access to this request's attachments.")

    def get_queryset(self):
        service_request = self._get_service_request()
        self._check_access(service_request)
        return Attachment.objects.filter(service_request=service_request).select_related("uploaded_by")

    def perform_create(self, serializer):
        service_request = self._get_service_request()
        self._check_access(service_request)
        serializer.save(service_request=service_request)
