"""
service_requests/models.py

Table 3 of 6: ServiceRequest - the core domain table.

- `status` and `priority` use Django's TextChoices, which Django renders
  as serializer validation and explicit database CHECK constraints below -
  invalid values like "in-progres" are rejected by both layers.
- `client` and `assigned_to` are FKs to users.User, both indexed, because
  "all requests for client X" and "all requests assigned to developer Y"
  are the two most common queries.
- `project` is an optional FK to projects.Project.

Status state machine (enforced in the serializer, not here, because
state-machine rules are business logic / Tier 2):

    open -> assigned -> in_progress -> resolved -> closed

A request can also move directly open -> in_progress if an admin
assigns AND a developer starts work in the same update, but it can
never move backwards (e.g. closed -> open) through the normal API.
"""
from django.conf import settings
from django.db import models


class ServiceRequest(models.Model):
    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        URGENT = "urgent", "Urgent"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ASSIGNED = "assigned", "Assigned"
        IN_PROGRESS = "in_progress", "In Progress"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    title = models.CharField(max_length=255)
    description = models.TextField()
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM, db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN, db_index=True)

    client = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="requests_raised",
        on_delete=models.CASCADE,
        db_index=True,
        limit_choices_to={"role": "client"},
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="requests_assigned",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_index=True,
        limit_choices_to={"role": "developer"},
    )
    project = models.ForeignKey(
        "projects.Project",
        related_name="requests",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_index=True,
    )

    resolution_notes = models.TextField(blank=True)
    due_date = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "priority"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(priority__in=["low", "medium", "high", "urgent"]),
                name="service_request_priority_valid",
            ),
            models.CheckConstraint(
                check=models.Q(status__in=["open", "assigned", "in_progress", "resolved", "closed"]),
                name="service_request_status_valid",
            ),
        ]

    def __str__(self):
        return f"#{self.id} {self.title} ({self.status})"

    # ------------------------------------------------------------------
    # State machine helper - used by the serializer to validate
    # transitions before saving.
    # ------------------------------------------------------------------
    ALLOWED_TRANSITIONS = {
        Status.OPEN: {Status.ASSIGNED, Status.IN_PROGRESS},
        Status.ASSIGNED: {Status.IN_PROGRESS},
        Status.IN_PROGRESS: {Status.RESOLVED},
        Status.RESOLVED: {Status.CLOSED, Status.IN_PROGRESS},
        Status.CLOSED: set(),  # closed is terminal
    }

    def can_transition_to(self, new_status: str) -> bool:
        if new_status == self.status:
            return True
        return new_status in self.ALLOWED_TRANSITIONS.get(self.status, set())
