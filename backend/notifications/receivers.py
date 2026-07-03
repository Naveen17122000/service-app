"""
notifications/receivers.py

The notification engine. Listens to signals fired by service_requests
(see service_requests/signals.py) and creates Notification rows
automatically - no polling, no manual notification code in the views.

  - request_created          -> notify every admin
  - request_assigned         -> notify the newly assigned developer
  - request_status_changed   -> notify the client when their request is
                                 resolved or closed; notify the developer
                                 if an admin re-opens/reassigns work back
                                 to "in_progress"
"""
from django.contrib.auth import get_user_model
from django.dispatch import receiver

from service_requests.signals import request_created, request_status_changed, request_assigned
from service_requests.models import ServiceRequest
from .models import Notification

User = get_user_model()


@receiver(request_created)
def notify_admins_on_new_request(sender, instance, actor, **kwargs):
    admins = User.objects.filter(role=User.Role.ADMIN)
    Notification.objects.bulk_create([
        Notification(
            user=admin,
            service_request=instance,
            message=f"New service request '{instance.title}' submitted by {instance.client.get_full_name() or instance.client.username}.",
        )
        for admin in admins
    ])


@receiver(request_assigned)
def notify_developer_on_assignment(sender, instance, actor, developer, **kwargs):
    Notification.objects.create(
        user=developer,
        service_request=instance,
        message=f"You have been assigned to request '{instance.title}'.",
    )


@receiver(request_status_changed)
def notify_on_status_change(sender, instance, actor, old_status, new_status, **kwargs):
    if new_status == ServiceRequest.Status.RESOLVED:
        Notification.objects.create(
            user=instance.client,
            service_request=instance,
            message=f"Your request '{instance.title}' has been marked as resolved.",
        )
    elif new_status == ServiceRequest.Status.CLOSED:
        Notification.objects.create(
            user=instance.client,
            service_request=instance,
            message=f"Your request '{instance.title}' has been closed.",
        )
    elif new_status == ServiceRequest.Status.IN_PROGRESS:
        Notification.objects.create(
            user=instance.client,
            service_request=instance,
            message=f"Work has started on your request '{instance.title}'.",
        )
