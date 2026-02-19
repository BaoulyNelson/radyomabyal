from django.contrib.sitemaps import Sitemap
from .models import Show


class ShowSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return Show.objects.filter(is_active=True)

    def lastmod(self, obj):
        return obj.updated_at