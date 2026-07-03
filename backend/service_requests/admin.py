from django.contrib import admin
from .models import ServiceRequest


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "client", "assigned_to", "priority", "status", "created_at")
    list_filter = ("status", "priority")
    search_fields = ("title", "description", "client__username", "assigned_to__username")
