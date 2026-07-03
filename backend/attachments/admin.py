from django.contrib import admin
from .models import Attachment


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ("id", "original_filename", "service_request", "uploaded_by", "file_size", "uploaded_at")
    search_fields = ("original_filename",)
