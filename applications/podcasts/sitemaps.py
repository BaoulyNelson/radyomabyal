from django.contrib.sitemaps import Sitemap
from .models import EpisodePodcast


class PlanDuSiteEpisodes(Sitemap):
    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return EpisodePodcast.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at


EpisodeSitemap = PlanDuSiteEpisodes
