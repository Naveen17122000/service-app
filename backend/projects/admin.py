from django.contrib import admin
from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "client", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("name", "client__username", "client__email")
