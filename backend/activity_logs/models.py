"""
activity_logs/models.py

Table 6 of 6: ActivityLog

Append-only by design - deliberately NO update or delete endpoint
exists anywhere for this model. `service_request` and `user` (the
actor) are both indexed FKs, so "show me the full history of request
#42" is a single indexed JOIN.

This gives admins a complete forensic history of any request -
essential for SLA accountability, client disputes, and compliance
audits.
"""
from django.conf import settings
from django.db import models


class ActivityLog(models.Model):
    service_request = models.ForeignKey(
        "service_requests.ServiceRequest",
        related_name="activity_logs",
        on_delete=models.CASCADE,
        db_index=True,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="activity_logs",
        on_delete=models.SET_NULL,
        null=True,
        db_index=True,
    )
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"[{self.timestamp}] {self.action} (request #{self.service_request_id})"
