from django.apps import AppConfig


class NoyauConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "applications.noyau"
    label = "core"
    verbose_name = "Configuration générale"
