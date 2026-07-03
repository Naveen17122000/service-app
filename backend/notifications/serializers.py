from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    request_title = serializers.CharField(source="service_request.title", read_only=True, default=None)

    class Meta:
        model = Notification
        fields = ["id", "service_request", "request_title", "message", "is_read", "created_at"]
        read_only_fields = ["id", "service_request", "request_title", "message", "created_at"]
