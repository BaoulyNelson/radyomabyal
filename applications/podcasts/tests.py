from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from applications.emissions.models import Emission
from .models import EpisodePodcast, ProgressionPodcast


class PodcastListeningTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="auditeur-podcast",
            email="auditeur@example.com",
            password="test-password",
        )
        self.emission = Emission.objects.create(
            titre="Émission test",
            identifiant="emission-podcast-test",
        )
        self.episode = EpisodePodcast.objects.create(
            emission=self.emission,
            titre="Épisode test",
            identifiant="episode-podcast-test",
            publie_le=timezone.now(),
            url_audio="https://example.test/episode.mp3",
        )

    def test_un_auditeur_peut_ajouter_et_retirer_un_favori(self):
        self.client.force_login(self.user)
        url = reverse(
            "podcasts:basculer_favori",
            kwargs={"identifiant": self.episode.identifiant},
        )

        response = self.client.post(url)
        progression = ProgressionPodcast.objects.get(
            utilisateur=self.user,
            episode=self.episode,
        )
        self.assertRedirects(response, self.episode.obtenir_url_absolue())
        self.assertTrue(progression.favori)

        self.client.post(url)
        self.assertFalse(
            ProgressionPodcast.objects.filter(
                utilisateur=self.user,
                episode=self.episode,
            ).exists()
        )

    def test_un_auditeur_peut_enregistrer_sa_position(self):
        self.client.force_login(self.user)
        url = reverse(
            "podcasts:sauvegarder_progression",
            kwargs={"identifiant": self.episode.identifiant},
        )

        response = self.client.post(url, {"position": "137"})

        self.assertEqual(response.status_code, 200)
        progression = ProgressionPodcast.objects.get(
            utilisateur=self.user,
            episode=self.episode,
        )
        self.assertEqual(progression.position_secondes, 137)

    def test_la_fiche_reprend_la_progression_de_l_auditeur(self):
        progression = ProgressionPodcast.objects.create(
            utilisateur=self.user,
            episode=self.episode,
            position_secondes=92,
            favori=True,
        )
        self.client.force_login(self.user)

        response = self.client.get(self.episode.obtenir_url_absolue())

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["progression_podcast"].position_affichee,
            progression.position_affichee,
        )
        self.assertContains(response, "Reprendre à 01:32")
        self.assertContains(response, "Retirer des favoris")

    def test_une_couverture_episode_absente_utilise_celle_de_l_emission(self):
        image_emission = "https://images.example.test/emission.png"
        self.emission.url_image_couverture = image_emission
        self.emission.save(update_fields=["url_image_couverture"])
        self.episode.image_couverture = "episodes/image-absente.png"

        self.assertEqual(self.episode.obtenir_url_couverture(), image_emission)
