from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.test import TestCase

from applications.noyau.context_processors import parametres_station
from applications.noyau.models import StationSettings
from applications.emissions.models import CreneauHoraire, Emission
from applications.noyau.views import (
    AProposVue,
    AccueilVue,
    ConditionsVue,
    ConfidentialiteVue,
    _prochain_creneau,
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


class ProchainCreneauTests(TestCase):
    def test_retourne_le_prochain_creneau_du_jour(self):
        emission = Emission.objects.create(
            titre="Émission suivante",
            identifiant="emission-suivante-test",
        )
        now = datetime(2026, 10, 15, 12, 30, tzinfo=ZoneInfo("America/Port-au-Prince"))
        CreneauHoraire.objects.create(
            emission=emission,
            jour_semaine=now.weekday(),
            heure_debut=time(11, 0),
            heure_fin=time(12, 0),
        )
        prochain = CreneauHoraire.objects.create(
            emission=emission,
            jour_semaine=now.weekday(),
            heure_debut=time(13, 0),
            heure_fin=time(14, 0),
        )

        creneau, jours_restants = _prochain_creneau(now)

        self.assertEqual(creneau, prochain)
        self.assertEqual(jours_restants, 0)

    def test_passe_a_la_semaine_suivante_quand_il_n_y_a_plus_de_creneau(self):
        emission = Emission.objects.create(
            titre="Émission du lundi",
            identifiant="emission-lundi-test",
        )
        now = datetime(2026, 10, 18, 22, 0, tzinfo=ZoneInfo("America/Port-au-Prince"))
        prochain = CreneauHoraire.objects.create(
            emission=emission,
            jour_semaine=0,
            heure_debut=time(8, 0),
            heure_fin=time(9, 0),
        )

        creneau, jours_restants = _prochain_creneau(now)

        self.assertEqual(creneau, prochain)
        self.assertEqual(jours_restants, 1)
