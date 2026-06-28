"""
projects/models.py

Table 2 of 6: Project
A client can have multiple projects; each ServiceRequest can optionally
belong to one project. `client` is a foreign key to users.User
(indexed, since "all projects for client X" is a frequent query).
"""
from django.conf import settings
from django.db import models


class Project(models.Model):
    class Status(models.TextChoices):
        PLANNING = "planning", "Planning"
        ACTIVE = "active", "Active"
        ON_HOLD = "on_hold", "On Hold"
        COMPLETED = "completed", "Completed"

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="projects",
        on_delete=models.CASCADE,
        db_index=True,
        limit_choices_to={"role": "client"},
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNING, db_index=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.client})"
