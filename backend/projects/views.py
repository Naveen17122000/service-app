"""
projects/views.py

API Endpoints (3 of the 16):
  6. GET    /api/v1/projects/        - list (role-scoped)
  7. POST   /api/v1/projects/        - create (admin only)
  8. GET/PUT/PATCH/DELETE /api/v1/projects/{id}/

Role scoping:
  - admin:     sees every project
  - client:    sees only their own projects
  - developer: sees projects that contain at least one request assigned to them
"""
from rest_framework import viewsets, permissions
from .models import Project
from .serializers import ProjectSerializer
from users.permissions import IsAdminOrReadOnly


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrReadOnly]
    filterset_fields = ["status", "client"]
    search_fields = ["name", "description"]
    ordering_fields = ["created_at", "name", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = Project.objects.select_related("client")

        if user.is_admin:
            return qs
        if user.is_client:
            return qs.filter(client=user)
        if user.is_developer:
            return qs.filter(requests__assigned_to=user).distinct()
        return qs.none()

    def perform_create(self, serializer):
        # If a client somehow has create access (they don't, via IsAdminOrReadOnly),
        # always force-link the project to themselves for safety.
        if self.request.user.is_client:
            serializer.save(client=self.request.user)
        else:
            serializer.save()
