from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw

from applications.actualites.models import (
    Article,
    Categorie,
    Commentaire,
    Etiquette,
    ImageArticle,
)


def make_placeholder_image(color, label, size=(1200, 800), filename="article.png"):
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.rectangle((80, 80, size[0] - 80, size[1] - 80), fill=(255, 255, 255))
    draw.text((size[0] // 2 - 120, size[1] // 2 - 20), label, fill=color, font=None)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return ContentFile(buffer.getvalue(), filename)


class Command(BaseCommand):
    help = "Remplit la base avec des articles, catégories et commentaires de démonstration."

    def handle(self, *args, **options):
        call_command("seed_noyau", verbosity=0)

        user, _ = User.objects.get_or_create(
            username="demo_redacteur",
            defaults={
                "first_name": "Élodie",
                "last_name": "Saint-Pierre",
                "email": "redacteur@example.com",
                "is_staff": True,
            },
        )
        if not user.has_usable_password():
            user.set_password("demo12345")
            user.save()

        categories = [
            ("Actualités", "actualites", "#E63946", "bi-newspaper"),
            ("Culture", "culture", "#198754", "bi-music-note-beamed"),
            ("Sport", "sport", "#0D6EFD", "bi-trophy"),
        ]

        for nom, identifiant, couleur, icone in categories:
            categorie, _ = Categorie.objects.update_or_create(
                identifiant=identifiant,
                defaults={
                    "nom": nom,
                    "couleur": couleur,
                    "icone": icone,
                    "ordre": 0,
                },
            )
            self.stdout.write(self.style.SUCCESS(f"Catégorie: {categorie.nom}"))

        etiquettes = [
            "Économie",
            "Éducation",
            "Culture",
            "Innovation",
            "Santé",
            "Urbanisme",
        ]
        tags = []
        for nom in etiquettes:
            tag, _ = Etiquette.objects.get_or_create(nom=nom)
            tags.append(tag)

        article_data = [
            (
                "Haïti en marche vers un nouveau modèle numérique",
                "actualites",
                "publie",
                "#E63946",
            ),
            (
                "Les artistes locaux prennent la scène nationale",
                "culture",
                "a_la_une",
                "#198754",
            ),
            (
                "Le sport haïtien attire de nouveaux talents",
                "sport",
                "publie",
                "#0D6EFD",
            ),
        ]

        for index, (titre, identifiant, statut, color) in enumerate(
            article_data, start=1
        ):
            article, created = Article.objects.update_or_create(
                identifiant=slug if False else f"article-demo-{index}",
                defaults={
                    "titre": titre,
                    "sous_titre": "Vue d’ensemble des nouveautés et perspectives du moment.",
                    "auteur": user,
                    "categorie": Categorie.objects.get(identifiant=identifiant),
                    "extrait": "Extrait de démonstration pour prévisualiser le contenu éditorial.",
                    "contenu": f"<p><strong>{titre}</strong></p><p>Ce texte de démonstration montre le rendu d’un article sur le site.</p><p>La mise en page reste claire, lisible et prête pour des contenus réels.</p>",
                    "statut": statut,
                    "actualite_urgente": index == 1,
                    "publie_le": timezone.now(),
                    "titre_meta": titre,
                    "description_meta": "Démonstration de contenu éditorial pour le site RadyoMabyalFM.",
                },
            )

            article.etiquettes.set(tags[: min(len(tags), 3)])

            if not article.image_couverture:
                article.image_couverture.save(
                    f"cover-{index}.png",
                    make_placeholder_image(
                        color, titre[:2].upper(), filename=f"cover-{index}.png"
                    ),
                )
            article.save()

            for j in range(2):
                ImageArticle.objects.get_or_create(
                    article=article,
                    image=article.image_couverture,
                    defaults={
                        "legende": f"Image de galerie {j + 1} pour {titre}",
                        "ordre": j,
                    },
                )

            for name, email, content in [
                (
                    "Jean-Luc",
                    "jean@example.com",
                    "Très bon article, content clair et agréable à lire.",
                ),
                (
                    "Marianne",
                    "marianne@example.com",
                    "Le ton est dynamique et la mise en page fonctionne bien.",
                ),
            ]:
                Commentaire.objects.get_or_create(
                    article=article,
                    nom=name,
                    courriel=email,
                    contenu=content,
                    defaults={"approuve": True},
                )

            self.stdout.write(self.style.SUCCESS(f"Article ajouté: {article.titre}"))
