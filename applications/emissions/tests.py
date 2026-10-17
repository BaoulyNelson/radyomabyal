from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.utils import timezone
from django.urls import reverse

from applications.emissions.management.commands.envoyer_rappels_emissions import (
    envoyer_rappels,
)
from applications.emissions.models import CreneauHoraire, Emission, RappelEmission
from applications.podcasts.models import EpisodePodcast


class EmissionDetailViewTests(TestCase):
    def test_detail_emission_uses_identifiant_slug(self):
        emission = Emission.objects.create(
            titre="Musiques et Cultures",
            identifiant="musiques-et-cultures",
            description="Émission de démonstration.",
            actif=True,
        )

        response = self.client.get(f"/emissions/{emission.identifiant}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["emission"].pk, emission.pk)

    def test_obtenir_derniers_episodes_uses_real_relation(self):
        emission = Emission.objects.create(
            titre="Musiques et Cultures",
            identifiant="musiques-et-cultures-2",
            description="Émission de démonstration.",
            actif=True,
        )
        EpisodePodcast.objects.create(
            emission=emission,
            titre="Épisode test",
            identifiant="episode-test-2",
            description="Test",
            publie_le=timezone.now(),
            est_publie=True,
        )

        result = emission.obtenir_derniers_episodes(nombre=5)

        self.assertEqual(result.count(), 1)
        self.assertEqual(result[0].titre, "Épisode test")

    def test_utilisateur_peut_activer_et_desactiver_un_rappel(self):
        user = get_user_model().objects.create_user(
            username="auditeur-rappel",
            email="auditeur@example.com",
            password="test-password",
        )
        emission = Emission.objects.create(
            titre="Rappel test",
            identifiant="rappel-test",
        )
        self.client.force_login(user)
        url = reverse(
            "emissions:basculer_rappel",
            kwargs={"identifiant": emission.identifiant},
        )

        response = self.client.post(url)
        rappel = RappelEmission.objects.get(utilisateur=user, emission=emission)
        self.assertRedirects(response, emission.obtenir_url_absolue())
        self.assertTrue(rappel.actif)

        self.client.post(url)
        rappel.refresh_from_db()
        self.assertFalse(rappel.actif)

    @override_settings(
        EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
        SITE_URL="https://example.test",
        USE_TZ=False,
    )
    def test_commande_envoie_une_fois_par_occurrence(self):
        user = get_user_model().objects.create_user(
            username="abonne-rappel",
            email="abonne@example.com",
            password="test-password",
        )
        emission = Emission.objects.create(
            titre="Le Matin Radyo",
            identifiant="le-matin-radyo-rappel-test",
        )
        creneau = CreneauHoraire.objects.create(
            emission=emission,
            jour_semaine=4,
            heure_debut=time(18, 0),
            heure_fin=time(19, 0),
            recurrent=True,
        )
        rappel = RappelEmission.objects.create(utilisateur=user, emission=emission)
        maintenant = datetime(
            2026,
            10,
            16,
            17,
            50,
            tzinfo=ZoneInfo("America/Port-au-Prince"),
        )

        self.assertEqual(envoyer_rappels(maintenant), 1)
        rappel.refresh_from_db()
        self.assertEqual(
            rappel.derniere_occurrence_envoyee,
            datetime(2026, 10, 16, 18, 0),
        )
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(emission.titre, mail.outbox[0].subject)
        self.assertIn("/emissions/le-matin-radyo-rappel-test/", mail.outbox[0].body)

        self.assertEqual(envoyer_rappels(maintenant), 0)
        self.assertEqual(len(mail.outbox), 1)
