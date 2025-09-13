from django.apps import AppConfig


class ConteneursConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "conteneurs"

    def ready(self):
        # import signals to register handlers
        try:
            from . import signals  # noqa: F401
        except Exception:
            pass
