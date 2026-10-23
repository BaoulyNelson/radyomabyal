from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.base import ContentFile
from django.test import override_settings
from django.urls import reverse
from tempfile import TemporaryDirectory
from unittest.mock import patch

from applications.noyau.models import StationSettings
from .models import MessageAuditeur


class MessageAuditeurTests(TestCase):
    def test_une_dedicace_est_enregistree_en_attente(self):
        response = self.client.post(
            reverse("direct:message_auditeur"),
            {
                "nom": "Auditeur test",
                "courriel": "auditeur@example.com",
                "message": "Un salut à toute l’équipe.",
            },
        )

        self.assertRedirects(response, reverse("direct:message_auditeur"))
        soumission = MessageAuditeur.objects.get()
        self.assertEqual(soumission.message, "Un salut à toute l’équipe.")
        self.assertEqual(soumission.statut, MessageAuditeur.EN_ATTENTE)

    def test_un_formulaire_vide_est_refuse(self):
        response = self.client.post(
            reverse("direct:message_auditeur"),
            {"nom": "Auditeur test"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(MessageAuditeur.objects.count(), 0)
        self.assertContains(response, "Écris une dédicace ou joins un message vocal.")

    def test_un_fichier_audio_autorise_est_accepte(self):
        fichier = SimpleUploadedFile(
            "dedicace.mp3",
            b"audio de test",
            content_type="audio/mpeg",
        )

        with TemporaryDirectory() as media_root, override_settings(
            MEDIA_ROOT=media_root
        ):
            response = self.client.post(
                reverse("direct:message_auditeur"),
                {"nom": "Auditeur test", "fichier_audio": fichier},
            )

            self.assertRedirects(response, reverse("direct:message_auditeur"))
            soumission = MessageAuditeur.objects.get()
            self.assertTrue(soumission.fichier_audio.name.endswith("dedicace.mp3"))
            self.assertEqual(soumission.statut, MessageAuditeur.EN_ATTENTE)

    @patch(
        "applications.direct.views.convertir_audio_en_mp3",
        return_value=ContentFile(b"audio mp3 converti", name="message-vocal-test.mp3"),
    )
    def test_un_enregistrement_webm_est_converti_en_mp3(self, convertir):
        fichier = SimpleUploadedFile(
            "dedicace.webm",
            b"audio de test",
            content_type="audio/webm",
        )

        with TemporaryDirectory() as media_root, override_settings(
            MEDIA_ROOT=media_root
        ):
            response = self.client.post(
                reverse("direct:message_auditeur"),
                {"nom": "Auditeur test", "fichier_audio": fichier},
            )

            self.assertRedirects(response, reverse("direct:message_auditeur"))
            soumission = MessageAuditeur.objects.get()
            self.assertTrue(
                soumission.fichier_audio.name.endswith("message-vocal-test.mp3")
            )
            convertir.assert_called_once()


class DirectVideoTests(TestCase):
    def test_la_page_direct_integre_la_source_video_configuree(self):
        video_url = "https://www.youtube-nocookie.com/embed/direct-test"
        StationSettings.objects.create(pk=1, url_video_direct=video_url)

        response = self.client.get(reverse("direct:live"))

        self.assertContains(response, video_url)
        self.assertContains(response, 'title="Vidéo du studio de RadyoMabyalFM"')

    def test_la_page_direct_masque_la_section_video_sans_source(self):
        response = self.client.get(reverse("direct:live"))

        self.assertNotContains(response, "studio-video-section")
        self.assertNotContains(response, "<iframe")
        self.assertContains(response, 'id="stream-status"')
