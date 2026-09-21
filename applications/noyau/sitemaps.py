from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from applications.emissions.models import Emission
from applications.podcasts.models import EpisodePodcast
from applications.actualites.models import Article


# ----------------------------
# 1️⃣ Pages statiques
# ----------------------------
class PlanDuSitePagesStatiques(Sitemap):
    changefreq = "daily"
    priority = 1.0

    def items(self):
        return [
            "noyau:home",
            "noyau:about",
            "direct:live",
            "emissions:liste",
            "emissions:grille",
            "podcasts:liste_episodes",
            "contact:contacter",
        ]

    def location(self, item):
        return reverse(item)


# ----------------------------
# 2️⃣ Emissions actives
# ----------------------------
class PlanDuSiteEmissions(Sitemap):
    changefreq = "weekly"

    def items(self):
        return Emission.objects.filter(actif=True)

    def lastmod(self, obj):
        return obj.modifie_le

    def priority(self, obj):
        return 0.9 if obj.mise_en_avant else 0.7


# ----------------------------
# 3️⃣ Épisodes publiés
# ----------------------------
class PlanDuSiteEpisodes(Sitemap):
    changefreq = "weekly"

    def items(self):
        return EpisodePodcast.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def priority(self, obj):
        if obj.updated_at and obj.updated_at >= timezone.now() - timedelta(days=7):
            return 0.8
        return 0.5


# ----------------------------
# 4️⃣ Articles publiés
# ----------------------------
class PlanDuSiteArticles(Sitemap):
    changefreq = "daily"

    def items(self):
        return Article.objects.filter(statut__in=["publie", "a_la_une"])

    def lastmod(self, obj):
        return obj.modifie_le

    def priority(self, obj):
        return 0.9 if obj.statut == "a_la_une" else 0.7


# Alias de compatibilité avec les anciens noms.
StaticViewSitemap = PlanDuSitePagesStatiques
ShowSitemap = PlanDuSiteEmissions
EpisodeSitemap = PlanDuSiteEpisodes
ArticleSitemap = PlanDuSiteArticles

# ----------------------------
# 5️⃣ Configuration finale
# ----------------------------
plan_du_site = {
    "statique": PlanDuSitePagesStatiques,
    "emissions": PlanDuSiteEmissions,
    "episodes": PlanDuSiteEpisodes,
    "articles": PlanDuSiteArticles,
}

# Compatibilité Django / imports historiques.
sitemaps = plan_du_site

__all__ = [
    "PlanDuSitePagesStatiques",
    "PlanDuSiteEmissions",
    "PlanDuSiteEpisodes",
    "PlanDuSiteArticles",
    "StaticViewSitemap",
    "ShowSitemap",
    "EpisodeSitemap",
    "ArticleSitemap",
    "plan_du_site",
    "sitemaps",
]
