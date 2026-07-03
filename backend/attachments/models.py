"""
attachments/models.py

Table 4 of 6: Attachment

Storing BLOBs in the database is an anti-pattern - it bloats the DB,
makes backups massive, and slows every query on the table. Instead we
store the file on disk (Django's FileField writes to MEDIA_ROOT) and
keep only the path string + lightweight metadata in this table. In
production this `upload_to` path would point at S3 / Cloudflare R2
instead of local disk (a known limitation of the free-tier deploy -
see "What would you do differently" in the interview notes).
"""
from django.conf import settings
from django.db import models


def attachment_upload_path(instance, filename):
    return f"attachments/request_{instance.service_request_id}/{filename}"


class Attachment(models.Model):
    service_request = models.ForeignKey(
        "service_requests.ServiceRequest",
        related_name="attachments",
        on_delete=models.CASCADE,
        db_index=True,
    )
    file = models.FileField(upload_to=attachment_upload_path)
    original_filename = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField(help_text="Size in bytes")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="uploaded_attachments",
        on_delete=models.CASCADE,
        db_index=True,
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.original_filename} (request #{self.service_request_id})"
