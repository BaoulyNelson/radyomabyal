from django import template
from news.models import Article, Category

register = template.Library()

@register.simple_tag
def latest_articles(n=5):
    return Article.objects.filter(status__in=['published','featured'])\
               .select_related('category').order_by('-published_at')[:n]

@register.simple_tag
def popular_articles(n=5):
    return Article.objects.filter(status__in=['published','featured'])\
               .select_related('category').order_by('-views')[:n]

@register.filter
def reading_label(minutes):
    if minutes <= 1:
        return "1 min de lecture"
    return f"{minutes} min de lecture"

# ✅ Nouveau filtre pour splitter une chaîne
@register.filter
def split(value, key):
    """Divise une chaîne par un séparateur et retourne la liste"""
    if not value:
        return []
    return value.split(key)

@register.filter
def trim(value):
    """Supprime les espaces au début et à la fin"""
    if not value:
        return ""
    return value.strip()