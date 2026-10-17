import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.urls import reverse

from applications.emissions.models import CreneauHoraire, RappelEmission

logger = logging.getLogger(__name__)


def _prochaine_occurrence(creneau, maintenant):
    jours_restants = (creneau.jour_semaine - maintenant.weekday()) % 7
    date_occurrence = maintenant.date() + timedelta(days=jours_restants)
    occurrence = datetime.combine(
        date_occurrence,
        creneau.heure_debut,
        tzinfo=maintenant.tzinfo,
    )
    if occurrence <= maintenant:
        occurrence += timedelta(days=7)
    return occurrence


def envoyer_rappels(maintenant=None):
    maintenant = maintenant or datetime.now(ZoneInfo(settings.TIME_ZONE))
    date_limite = maintenant + timedelta(minutes=15)
    url_base = settings.SITE_URL.rstrip("/")
    nombre_envoye = 0

    creneaux = CreneauHoraire.objects.filter(
        actif=True,
        recurrent=True,
        emission__actif=True,
    ).select_related("emission")

    for creneau in creneaux:
        occurrence = _prochaine_occurrence(creneau, maintenant)
        if occurrence <= maintenant or occurrence > date_limite:
            continue

        occurrence_enregistree = (
            occurrence if settings.USE_TZ else occurrence.replace(tzinfo=None)
        )
        rappels = RappelEmission.objects.filter(
            emission=creneau.emission,
            actif=True,
        ).select_related("utilisateur")

        for rappel in rappels:
            adresse = rappel.utilisateur.email.strip()
            if (
                not adresse
                or rappel.derniere_occurrence_envoyee == occurrence_enregistree
            ):
                continue

            url_emission = url_base + reverse(
                "emissions:detail_emission",
                kwargs={"identifiant": creneau.emission.identifiant},
            )
            prenom = rappel.utilisateur.first_name or rappel.utilisateur.username
            sujet = f"Rappel : {creneau.emission.titre} commence bientôt"
            message = (
                f"Bonjour {prenom},\n\n"
                f"L’émission « {creneau.emission.titre} » commence dans moins de 15 minutes, "
                f"le {creneau.get_jour_semaine_display().lower()} à {creneau.heure_debut:%H:%M}.\n\n"
                f"Écouter le direct : {url_emission}\n\n"
                "Vous recevez ce message parce que vous avez activé un rappel pour cette émission. "
                f"Vous pouvez le désactiver ici : {url_emission}"
            )

            try:
                envoye = send_mail(
                    sujet,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [adresse],
                    fail_silently=False,
                )
            except Exception:
                logger.exception("Échec de l’envoi du rappel %s", rappel.pk)
                continue

            if envoye:
                rappel.derniere_occurrence_envoyee = occurrence_enregistree
                rappel.save(update_fields=["derniere_occurrence_envoyee"])
                nombre_envoye += 1

    return nombre_envoye


class Command(BaseCommand):
    help = "Envoie les rappels d’émissions prévues dans les 15 prochaines minutes."

    def handle(self, *args, **options):
        nombre_envoye = envoyer_rappels()
        self.stdout.write(self.style.SUCCESS(f"{nombre_envoye} rappel(s) envoyé(s)."))
