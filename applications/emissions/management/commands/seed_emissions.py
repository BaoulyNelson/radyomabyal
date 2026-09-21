from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw

from applications.emissions.models import CreneauHoraire, Emission
from applications.noyau.models import Animateur


def make_placeholder_image(color, label, size=(1200, 800), filename="cover.png"):
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (80, 80, size[0] - 80, size[1] - 80), radius=40, fill=(255, 255, 255)
    )
    draw.text((size[0] // 2 - 110, size[1] // 2 - 30), label, fill=color, font=None)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), filename)


class Command(BaseCommand):
    help = "Remplit la base avec des émissions de démonstration."

    def handle(self, *args, **options):
        animateurs = list(Animateur.objects.all()[:3])

        emissions = [
            ("Le Matin Radyo", "le-matin-radyo", "#E63946", True, 1),
            ("Musiques et Cultures", "musiques-et-cultures", "#1A1A1A", True, 2),
            ("L’info du jour", "l-info-du-jour", "#0D6EFD", False, 3),
            ("Voix de la communauté", "voix-de-la-communaute", "#198754", False, 4),
        ]

        for titre, identifiant, color, mise_en_avant, ordre in emissions:
            emission, created = Emission.objects.update_or_create(
                identifiant=identifiant,
                defaults={
                    "titre": titre,
                    "description": f"Émission de démonstration : {titre}. Un programme pensé pour la découverte, les infos locales et la culture haïtienne.",
                    "mise_en_avant": mise_en_avant,
                    "actif": True,
                    "ordre": ordre,
                },
            )
            if not emission.image_couverture:
                emission.image_couverture.save(
                    f"{identifiant}.png",
                    make_placeholder_image(
                        color, titre[:2].upper(), filename=f"{identifiant}.png"
                    ),
                )
            emission.save()
            emission.animateurs.set(animateurs[: min(len(animateurs), 2)])

            for jour, heure_debut, heure_fin in [
                (0, "07:00:00", "09:00:00"),
                (2, "12:00:00", "14:00:00"),
                (4, "18:00:00", "20:00:00"),
            ]:
                CreneauHoraire.objects.update_or_create(
                    emission=emission,
                    jour_semaine=jour,
                    heure_debut=heure_debut,
                    defaults={
                        "heure_fin": heure_fin,
                        "recurrent": True,
                        "actif": True,
                        "notes": "Créneau de démonstration",
                    },
                )

            self.stdout.write(self.style.SUCCESS(f"Émission ajoutée: {emission.titre}"))
