from django.apps import AppConfig


class NotificationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "notifications"
    verbose_name = "Notifications"

    def ready(self):
        # Connect receivers to service_requests' signals. service_requests
        # never imports anything from this app - complete decoupling.
        from . import receivers  # noqa: F401
