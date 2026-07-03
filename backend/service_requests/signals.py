"""
service_requests/signals.py

Custom signals - the Observer pattern in action.

This app NEVER imports from `notifications` or `activity_logs`.
Those two apps import FROM here and connect their own receivers in
their AppConfig.ready() methods. This keeps the three apps fully
decoupled: a bug in notifications can never break service request
creation/updates.

Flow:
    status updated -> request_status_changed.send(...) -> receiver in
    notifications app creates a Notification row AND receiver in
    activity_logs app creates an ActivityLog row.
"""
import django.dispatch

# Sent whenever a ServiceRequest is created.
request_created = django.dispatch.Signal()  # kwargs: instance, actor

# Sent whenever a ServiceRequest's status changes (including the
# open -> assigned transition that happens via the /assign/ action).
request_status_changed = django.dispatch.Signal()  # kwargs: instance, actor, old_status, new_status

# Sent specifically when a developer is (re)assigned to a request.
request_assigned = django.dispatch.Signal()  # kwargs: instance, actor, developer
