from django.contrib.syndication.views import Feed
from django.urls import reverse
from .models import Episode
from core.models import StationSettings


class EpisodeFeed(Feed):
    """RSS feed for podcast episodes"""
    
    def title(self):
        settings = StationSettings.get_settings()
        return f"{settings.name} - Podcasts"
    
    def link(self):
        return reverse('podcasts:episode_list')
    
    def description(self):
        settings = StationSettings.get_settings()
        return settings.description or f"Écoutez les replays et podcasts de {settings.name}"
    
    def items(self):
        return Episode.objects.filter(is_published=True).select_related('show').order_by('-published_date')[:50]
    
    def item_title(self, item):
        return f"{item.show.title} - {item.title}"
    
    def item_description(self, item):
        return item.description
    
    def item_link(self, item):
        return item.get_absolute_url()
    
    def item_pubdate(self, item):
        return item.published_date
    
    def item_enclosure_url(self, item):
        """Audio file URL for podcast clients"""
        audio_url = item.get_audio_url()
        if audio_url:
            # Convert relative URL to absolute
            if not audio_url.startswith('http'):
                # Obtenir le domaine depuis les settings
                from django.conf import settings
                domain = getattr(settings, 'SITE_DOMAIN', 'radyomabyal.fm')
                protocol = 'https' if getattr(settings, 'SECURE_SSL_REDIRECT', False) else 'http'
                audio_url = f"{protocol}://{domain}{audio_url}"
            return audio_url
        return None
    
    def item_enclosure_length(self, item):
        """File size in bytes"""
        return item.file_size or 0
    
    def item_enclosure_mime_type(self, item):
        """MIME type for audio"""
        return "audio/mpeg"