"""
activity_logs/receivers.py

Like notifications, this app listens to service_requests' signals and
writes immutable audit rows. service_requests has no idea this app
exists.
"""
from django.dispatch import receiver

from service_requests.signals import request_created, request_status_changed, request_assigned
from .models import ActivityLog


@receiver(request_created)
def log_request_created(sender, instance, actor, **kwargs):
    ActivityLog.objects.create(
        service_request=instance,
        user=actor,
        action=f"Request created by {actor.get_full_name() or actor.username} (priority: {instance.priority}).",
    )


@receiver(request_assigned)
def log_request_assigned(sender, instance, actor, developer, **kwargs):
    ActivityLog.objects.create(
        service_request=instance,
        user=actor,
        action=f"Assigned to developer {developer.get_full_name() or developer.username} by {actor.get_full_name() or actor.username}.",
    )


@receiver(request_status_changed)
def log_status_changed(sender, instance, actor, old_status, new_status, **kwargs):
    ActivityLog.objects.create(
        service_request=instance,
        user=actor,
        action=f"Status changed from '{old_status}' to '{new_status}' by {actor.get_full_name() or actor.username}.",
    )
