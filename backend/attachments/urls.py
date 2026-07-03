from django.urls import path
from .views import AttachmentListCreateView

urlpatterns = [
    path("requests/<int:request_id>/attachments/", AttachmentListCreateView.as_view(), name="request-attachments"),
]
