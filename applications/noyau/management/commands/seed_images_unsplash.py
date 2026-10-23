from django.core.management.base import BaseCommand

from applications.actualites.models import Article, ImageArticle
from applications.emissions.models import Emission
from applications.noyau.models import Animateur, Parrain
from applications.podcasts.models import EpisodePodcast

UNSPLASH_URL = "https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w=1200&q=85"

ARTICLE_IMAGES = {
    "article-demo-1": "photo-1516321318423-f06f85e504b3",
    "article-demo-2": "photo-1492684223066-81342ee5ff30",
    "article-demo-3": "photo-1461896836934-ffe607ba8211",
}

ARTICLE_GALLERY_IMAGES = {
    "article-demo-1": [
        "photo-1517048676732-d65bc937f952",
        "photo-1497366754035-f200968a6e72",
    ],
    "article-demo-2": [
        "photo-1501386761578-eac5c94b800a",
        "photo-1514525253161-7a46d19cd819",
    ],
    "article-demo-3": [
        "photo-1517649763962-0c623066013b",
        "photo-1531415074968-036ba1b575da",
    ],
}

EMISSION_IMAGES = {
    "le-matin-radyo": "photo-1516280440614-37939bbacd81",
    "musiques-et-cultures": "photo-1470225620780-dba8ba36b745",
    "l-info-du-jour": "photo-1504711434969-e33886168f5c",
    "voix-de-la-communaute": "photo-1529156069898-49953e39b3ac",
}

ANIMATEUR_IMAGES = {
    "marie.jean@example.com": "photo-1534528741775-53994a69daeb",
    "nicolas.lafleur@example.com": "photo-1500648767791-00dcc994a43e",
    "sonia.durocher@example.com": "photo-1544005313-94ddf0286df2",
}

PARRAIN_IMAGES = {
    "Mica Entreprise": "photo-1497366754035-f200968a6e72",
    "Soleil Services": "photo-1521737711867-e3b97375f902",
    "Haïti Digital": "photo-1519389950473-47ba0277781c",
}


class Command(BaseCommand):
    help = "Remplace les images de démonstration par des photos Unsplash."

    def handle(self, *args, **options):
        articles_updated = self.update_external_covers(Article, ARTICLE_IMAGES)
        gallery_images_updated = self.update_article_galleries()
        emissions_updated = self.update_external_covers(Emission, EMISSION_IMAGES)
        animateurs_updated = self.update_animateur_photos()
        parrains_updated = self.update_parrain_logos()

        episode_ids = [
            f"episode-{slug}-{index}"
            for index, slug in enumerate(list(EMISSION_IMAGES)[:3], start=1)
        ]
        episodes = EpisodePodcast.objects.filter(identifiant__in=episode_ids)
        episodes_updated = 0
        for episode in episodes:
            if episode.image_couverture:
                episode.image_couverture = ""
                episode.save(update_fields=["image_couverture", "modifie_le"])
            episodes_updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Images mises à jour : "
                f"{articles_updated} couvertures d’articles, "
                f"{gallery_images_updated} images de galerie, "
                f"{emissions_updated} émissions, "
                f"{animateurs_updated} animateurs, "
                f"{parrains_updated} parrains, "
                f"{episodes_updated} épisodes (couverture reprise de l’émission)."
            )
        )

    def update_article_galleries(self):
        updated = 0
        for identifier, photo_ids in ARTICLE_GALLERY_IMAGES.items():
            article = Article.objects.filter(identifiant=identifier).first()
            if article is None:
                self.stdout.write(self.style.WARNING(f"Article absent : {identifier}"))
                continue

            gallery = list(article.images_galerie.order_by("ordre", "pk"))
            for order, photo_id in enumerate(photo_ids):
                image = (
                    gallery[order]
                    if order < len(gallery)
                    else ImageArticle(
                        article=article,
                        ordre=order,
                    )
                )
                image.url_externe = UNSPLASH_URL.format(photo_id=photo_id)
                image.legende = f"Photo de galerie {order + 1} — {article.titre}"
                image.save(
                    update_fields=["url_externe", "legende"] if image.pk else None
                )
                updated += 1
        return updated

    def update_animateur_photos(self):
        updated = 0
        for email, photo_id in ANIMATEUR_IMAGES.items():
            animateur = Animateur.objects.filter(email=email).first()
            if animateur is None:
                self.stdout.write(self.style.WARNING(f"Animateur absent : {email}"))
                continue

            animateur.url_photo = UNSPLASH_URL.format(photo_id=photo_id)
            animateur.save(update_fields=["url_photo"])
            updated += 1
        return updated

    def update_parrain_logos(self):
        updated = 0
        for nom, photo_id in PARRAIN_IMAGES.items():
            parrain = Parrain.objects.filter(nom=nom).first()
            if parrain is None:
                self.stdout.write(self.style.WARNING(f"Parrain absent : {nom}"))
                continue

            parrain.url_logo = UNSPLASH_URL.format(photo_id=photo_id)
            parrain.save(update_fields=["url_logo"])
            updated += 1
        return updated

    def update_external_covers(self, model, images):
        updated = 0
        for identifier, photo_id in images.items():
            record = model.objects.filter(identifiant=identifier).first()
            if record is None:
                self.stdout.write(
                    self.style.WARNING(f"Enregistrement absent : {identifier}")
                )
                continue

            record.url_image_couverture = UNSPLASH_URL.format(photo_id=photo_id)
            record.save(update_fields=["url_image_couverture", "modifie_le"])
            updated += 1
        return updated
