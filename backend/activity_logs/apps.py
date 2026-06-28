from django.apps import AppConfig


class ActivityLogsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "activity_logs"
    verbose_name = "Activity Logs"

    def ready(self):
        from . import receivers  # noqa: F401
