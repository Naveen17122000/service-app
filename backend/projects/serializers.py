from rest_framework import serializers
from users.serializers import UserSerializer
from .models import Project


class ProjectSerializer(serializers.ModelSerializer):
    client_detail = UserSerializer(source="client", read_only=True)
    open_requests_count = serializers.SerializerMethodField()

    class Meta:
        model = Project
        fields = [
            "id", "name", "description", "client", "client_detail", "status",
            "start_date", "end_date", "created_at", "updated_at", "open_requests_count",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_open_requests_count(self, obj):
        return obj.requests.exclude(status__in=["resolved", "closed"]).count()

    def validate_client(self, value):
        if value.role != "client":
            raise serializers.ValidationError("A project's client must be a user with role='client'.")
        return value
