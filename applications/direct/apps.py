from django.apps import AppConfig


class DirectConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "applications.direct"
    label = "live"
    verbose_name = "Diffusion en direct"
