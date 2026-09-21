from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw

from applications.emissions.models import Emission
from applications.podcasts.models import EpisodePodcast, EtiquettePodcast


def make_placeholder_image(color, label, size=(1200, 800), filename="podcast.png"):
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (80, 80, size[0] - 80, size[1] - 80), radius=34, fill=(255, 255, 255)
    )
    draw.text((size[0] // 2 - 120, size[1] // 2 - 25), label, fill=color, font=None)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), filename)


class Command(BaseCommand):
    help = "Remplit la base avec des podcasts et épisodes de démonstration."

    def handle(self, *args, **options):
        call_command("seed_emissions", verbosity=0)

        tags = [
            "Interviews",
            "Culture",
            "Musiques locales",
            "Actualités",
        ]
        etiquettes = []
        for nom in tags:
            etiquette, _ = EtiquettePodcast.objects.get_or_create(nom=nom)
            etiquettes.append(etiquette)

        emissions = list(Emission.objects.all()[:3])
        if not emissions:
            self.stdout.write(
                self.style.WARNING(
                    "Aucune émission trouvée : seed_emissions doit être exécuté avant."
                )
            )
            return

        for index, emission in enumerate(emissions, start=1):
            titre = f"Épisode {index} — {emission.titre}"
            identifiant = f"episode-{emission.identifiant}-{index}"
            episode, created = EpisodePodcast.objects.update_or_create(
                identifiant=identifiant,
                defaults={
                    "emission": emission,
                    "titre": titre,
                    "description": f"Épisode de démonstration pour {emission.titre}. Une analyse, une interview ou un replay du moment.",
                    "url_audio": "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3",
                    "duration": timezone.timedelta(minutes=18 + index),
                    "publie_le": timezone.now() - timezone.timedelta(days=4 - index),
                    "est_publie": True,
                    "mise_en_avant": index == 1,
                    "description_meta": f"Replay de {emission.titre} — épisode {index}.",
                },
            )

            if not episode.image_couverture:
                episode.image_couverture.save(
                    f"episode-{index}.png",
                    make_placeholder_image(
                        "#1A1A1A", f"Ep {index}", filename=f"episode-{index}.png"
                    ),
                )

            episode.etiquettes.set(etiquettes[: min(len(etiquettes), 2)])
            episode.save()
            self.stdout.write(self.style.SUCCESS(f"Épisode ajouté: {episode.titre}"))
