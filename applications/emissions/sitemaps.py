from django.contrib.sitemaps import Sitemap
from .models import Emission


class PlanDuSiteEmissions(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Emission.objects.filter(actif=True)

    def lastmod(self, obj):
        return obj.modifie_le


EmissionSitemap = PlanDuSiteEmissions
