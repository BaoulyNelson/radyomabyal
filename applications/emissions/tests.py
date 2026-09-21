from django.test import TestCase
from django.utils import timezone

from applications.emissions.models import Emission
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
