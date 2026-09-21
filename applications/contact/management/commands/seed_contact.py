from django.core.management.base import BaseCommand

from applications.contact.models import MessageContact


class Command(BaseCommand):
    help = "Remplit la base avec des messages de contact de démonstration."

    def handle(self, *args, **options):
        messages = [
            (
                "Jean-Pierre",
                "jeanpierre@example.com",
                "Partenariat",
                "Bonjour, nous aimerions organiser un partenariat avec la station pour un événement local.",
            ),
            (
                "Sophie Duvall",
                "sophie@example.com",
                "Interview",
                "Pouvez-vous me recontacter pour une demande d’interview sur les projets culturels de la ville ?",
            ),
            (
                "Mélanie",
                "melanie@example.com",
                "Feedback",
                "Très bon contenu et excellente qualité de diffusion. Continuez ainsi !",
            ),
        ]

        for nom, courriel, sujet, contenu in messages:
            message, created = MessageContact.objects.get_or_create(
                nom=nom,
                courriel=courriel,
                sujet=sujet,
                contenu=contenu,
            )
            message.est_lu = created
            message.save()
            self.stdout.write(
                self.style.SUCCESS(f"Message ajouté: {message.nom} - {message.sujet}")
            )
