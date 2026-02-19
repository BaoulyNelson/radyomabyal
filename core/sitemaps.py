from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone
from shows.models import Show
from podcasts.models import Episode


# ----------------------------
# 1️⃣ Pages statiques
# ----------------------------
class StaticViewSitemap(Sitemap):
    changefreq = "daily"
    priority = 1.0  # homepage prioritaire

    def items(self):
        return [
            'core:home',
            'core:about',
            'live:live',
            'shows:show_list',
            'shows:schedule',
            'podcasts:episode_list',
            'contact:contact',
        ]

    def location(self, item):
        return reverse(item)


# ----------------------------
# 2️⃣ Emissions actives
# ----------------------------
class ShowSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Show.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at

    def priority(self, obj):
        """
        Si tu veux prioriser certains shows plus populaires,
        tu peux ajouter une logique ici.
        """
        return 0.9 if obj.is_featured else 0.7


# ----------------------------
# 3️⃣ Episodes publiés
# ----------------------------
class EpisodeSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return Episode.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def priority(self, obj):
        """
        Episodes récents = plus prioritaires
        """
        if obj.updated_at and obj.updated_at >= timezone.now() - timezone.timedelta(days=7):
            return 0.8
        return 0.5


# ----------------------------
# 4️⃣ Configuration finale
# ----------------------------
sitemaps = {
    'static': StaticViewSitemap,
    'shows': ShowSitemap,
    'episodes': EpisodeSitemap,
}
