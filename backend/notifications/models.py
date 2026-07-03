"""
notifications/models.py

Table 5 of 6: Notification

Created automatically by signal receivers (see receivers.py) - never
created directly from service_requests' views. `user` (the recipient)
and `service_request` (what it's about) are both indexed FKs.
"""
from django.conf import settings
from django.db import models


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="notifications",
        on_delete=models.CASCADE,
        db_index=True,
    )
    service_request = models.ForeignKey(
        "service_requests.ServiceRequest",
        related_name="notifications",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        db_index=True,
    )
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"To {self.user}: {self.message}"
