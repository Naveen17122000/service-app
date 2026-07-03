from django.conf import settings
from rest_framework import serializers
from .models import Attachment


class AttachmentSerializer(serializers.ModelSerializer):
    uploaded_by_name = serializers.CharField(source="uploaded_by.get_full_name", read_only=True)

    class Meta:
        model = Attachment
        fields = [
            "id", "service_request", "file", "original_filename",
            "file_size", "uploaded_by", "uploaded_by_name", "uploaded_at",
        ]
        read_only_fields = ["id", "original_filename", "file_size", "uploaded_by", "uploaded_at"]

    def validate_file(self, value):
        if value.size > settings.MAX_UPLOAD_SIZE:
            max_mb = settings.MAX_UPLOAD_SIZE / (1024 * 1024)
            raise serializers.ValidationError(f"File too large. Maximum size is {max_mb:.0f} MB.")
        return value

    def create(self, validated_data):
        file_obj = validated_data["file"]
        validated_data["original_filename"] = file_obj.name
        validated_data["file_size"] = file_obj.size
        validated_data["uploaded_by"] = self.context["request"].user
        return super().create(validated_data)
