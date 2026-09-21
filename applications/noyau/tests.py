from django.test import TestCase

from applications.noyau.context_processors import parametres_station
from applications.noyau.models import StationSettings
from applications.noyau.views import (
    AProposVue,
    AccueilVue,
    ConditionsVue,
    ConfidentialiteVue,
)


class NoyauRefactoringTest(TestCase):
    def test_vues_francaises_presentes(self):
        self.assertIsNotNone(AccueilVue)
        self.assertIsNotNone(AProposVue)
        self.assertIsNotNone(ConfidentialiteVue)
        self.assertIsNotNone(ConditionsVue)


class StationSettingsFrenchContextTest(TestCase):
    def test_le_context_processor_utilise_des_noms_francais(self):
        StationSettings.objects.create(
            nom="Radyo Mabyal",
            frequence="99.5 FM",
            slogan="Votre radio en direct",
            description="Description de la station",
            url_logo="https://example.com/logo.png",
            couleur_primaire="#FF0000",
            couleur_secondaire="#000000",
            couleur_accent="#FFFF00",
            url_flux_icecast="https://stream.example.com/stream",
            url_facebook="https://facebook.com/example",
            url_twitter="https://x.com/example",
            url_instagram="https://instagram.com/example",
            url_youtube="https://youtube.com/example",
            url_tiktok="https://tiktok.com/example",
            courriel="contact@example.com",
            telephone="0102030405",
            adresse="Jacmel",
            texte_pied_page="Tous droits réservés",
            verification_google="abc123",
            description_meta="Meta description",
            mots_cles_meta="radio, musique",
        )

        context = parametres_station(request=None)

        self.assertIn("parametres_station", context)
        self.assertIn("configuration_site", context)
        self.assertIn("categories_navigation", context)
        self.assertIn("emission_en_cours", context)
        self.assertNotIn("station_settings", context)
        self.assertNotIn("site_config", context)
        self.assertNotIn("nav_categories", context)
        self.assertNotIn("current_show", context)
