from django.contrib.syndication.views import Feed
from django.urls import reverse
from .models import EpisodePodcast
from applications.noyau.models import StationSettings


class EpisodeFeed(Feed):
    """RSS feed for podcast episodes"""

    def title(self):
        settings = StationSettings.obtenir_configuration()
        return f"{settings.nom} - Podcasts"

    def link(self):
        return reverse("podcasts:liste")

    def description(self):
        settings = StationSettings.obtenir_configuration()
        return (
            settings.description or f"Écoutez les replays et podcasts de {settings.nom}"
        )

    def items(self):
        return (
            EpisodePodcast.objects.filter(est_publie=True)
            .select_related("emission")
            .order_by("-publie_le")[:50]
        )

    def item_title(self, item):
        return f"{item.emission.titre} - {item.titre}"

    def item_description(self, item):
        return item.description

    def item_link(self, item):
        return item.obtenir_url_absolue()

    def item_pubdate(self, item):
        return item.publie_le

    def item_enclosure_url(self, item):
        """Audio file URL for podcast clients"""
        audio_url = item.obtenir_url_audio()
        if audio_url:
            # Convert relative URL to absolute
            if not audio_url.startswith("http"):
                # Obtenir le domaine depuis les settings
                from django.conf import settings

                domain = getattr(settings, "SITE_DOMAIN", "radyomabyal.fm")
                protocol = (
                    "https"
                    if getattr(settings, "SECURE_SSL_REDIRECT", False)
                    else "http"
                )
                audio_url = f"{protocol}://{domain}{audio_url}"
            return audio_url
        return None

    def item_enclosure_length(self, item):
        """File size in bytes"""
        return item.file_size or 0

    def item_enclosure_mime_type(self, item):
        """MIME type for audio"""
        return "audio/mpeg"
