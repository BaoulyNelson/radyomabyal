from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from applications.noyau.models import Animateur, Don, Parrain, StationSettings


def make_placeholder_image(color, label, size=(800, 600), filename="demo.png"):
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (60, 60, size[0] - 60, size[1] - 60), radius=36, fill=(255, 255, 255)
    )
    draw.text((size[0] // 2 - 60, size[1] // 2 - 20), label, fill=color, font=None)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), filename)


class Command(BaseCommand):
    help = "Remplit la base avec des données démo pour le module noyau."

    def handle(self, *args, **options):
        settings, _ = StationSettings.objects.update_or_create(
            pk=1,
            defaults={
                "nom": "RadyoMabyalFM",
                "frequence": "99.5 FM",
                "slogan": "L’information qui fait bouger Haïti",
                "accroche": "Des nouvelles, de la musique et des voix qui résonnent.",
                "description": "Station de radio indépendante, engagée et connectée à la communauté.",
                "couleur_primaire": "#E63946",
                "couleur_secondaire": "#1A1A1A",
                "couleur_accent": "#FFD700",
                "url_flux_icecast": "http://localhost:8000/stream",
                "courriel": "contact@radyomabyalfm.com",
                "telephone": "+509 4890 1234",
                "adresse": "Port-au-Prince, Haïti",
                "texte_pied_page": "© 2026 RadyoMabyalFM. Tous droits réservés.",
                "description_meta": "RadyoMabyalFM, la radio numérique de Haïti.",
                "mots_cles_meta": "radio, haïti, actualités, musique, podcasts",
                "fil_alerte": "Concert live | Nouveau podcast | Émission spéciale | Nouveaux contenus",
            },
        )
        self.stdout.write(self.style.SUCCESS(f"Configuration station: {settings.nom}"))

        animateurs = [
            ("Marie", "Jean", "marie.jean@example.com", "#E63946", "MJ"),
            ("Nicolas", "Lafleur", "nicolas.lafleur@example.com", "#1A1A1A", "NL"),
            ("Sonia", "Durocher", "sonia.durocher@example.com", "#FFD700", "SD"),
        ]

        for prenom, nom, email, color, label in animateurs:
            animateur, _ = Animateur.objects.update_or_create(
                email=email,
                defaults={
                    "prenom": prenom,
                    "nom": nom,
                    "bio": f"{prenom} est un animateur engagé, curieux et passionné par la culture locale.",
                    "role": "Journaliste / animateur",
                    "facebook": "https://facebook.com/demo",
                    "twitter": "https://twitter.com/demo",
                    "instagram": "https://instagram.com/demo",
                    "mise_en_avant": True,
                },
            )
            if not animateur.logo:
                animateur.logo.save(
                    f"{label.lower()}-logo.png",
                    make_placeholder_image(
                        color, label, filename=f"{label.lower()}-logo.png"
                    ),
                )
            animateur.save()
            self.stdout.write(self.style.SUCCESS(f"Animateur ajouté: {animateur}"))

        parrains = [
            (
                "Mica Entreprise",
                "+509 3610 0001",
                "or",
                "Partenaire média pour les événements culturels.",
            ),
            (
                "Soleil Services",
                "+509 3710 0002",
                "argent",
                "Soutien aux initiatives locales et radios.",
            ),
            (
                "Haïti Digital",
                "+509 3810 0003",
                "bronze",
                "Accompagnement numérique et marketing digital.",
            ),
        ]

        for nom, contact, type_parrainage, details in parrains:
            parrain, _ = Parrain.objects.update_or_create(
                nom=nom,
                defaults={
                    "contact": contact,
                    "type_parrainage": type_parrainage,
                    "details": details,
                },
            )
            if not parrain.logo:
                parrain.logo.save(
                    f"{nom.lower().replace(' ', '-')}.png",
                    make_placeholder_image(
                        "#2A2A2A",
                        nom[:2].upper(),
                        filename=f"{nom.lower().replace(' ', '-')}.png",
                    ),
                )
            parrain.save()
            self.stdout.write(self.style.SUCCESS(f"Parrain ajouté: {parrain.nom}"))

        for index, montant in enumerate([25, 50, 100], start=1):
            don, created = Don.objects.update_or_create(
                nom_envoyeur=f"Donateur {index}",
                montant=montant,
                methode="mobile_money",
                defaults={
                    "statut": "valide",
                    "note_admin": "Données de démonstration",
                },
            )
            if not don.preuve:
                don.preuve.save(
                    f"preuve-{index}.png",
                    make_placeholder_image(
                        "#198754", f"$ {montant}", filename=f"preuve-{index}.png"
                    ),
                )
            don.save()
            self.stdout.write(
                self.style.SUCCESS(f"Don de démonstration: {don.montant} USD")
            )

        User.objects.filter(username__in=["demo_admin", "demo_redacteur"]).delete()
        User.objects.create_superuser("demo_admin", "admin@example.com", "demo12345")
        self.stdout.write(
            self.style.SUCCESS(
                "Compte admin de démonstration prêt : demo_admin / demo12345"
            )
        )
