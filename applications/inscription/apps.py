from django.apps import AppConfig


class InscriptionConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "applications.inscription"
    label = "registration"
    verbose_name = "Inscription des utilisateurs"
