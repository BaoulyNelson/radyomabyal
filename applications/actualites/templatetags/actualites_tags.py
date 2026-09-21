from django import template
from applications.actualites.models import Article, Categorie

register = template.Library()


@register.simple_tag
def dernieres_actualites(n=5):
    return (
        Article.objects.filter(statut__in=["publie", "a_la_une"])
        .select_related("categorie")
        .order_by("-publie_le")[:n]
    )


@register.simple_tag
def articles_populaires(n=5):
    return (
        Article.objects.filter(statut__in=["publie", "a_la_une"])
        .select_related("categorie")
        .order_by("-vues")[:n]
    )


@register.filter
def etiquette_lecture(minutes):
    if minutes <= 1:
        return "1 min de lecture"
    return f"{minutes} min de lecture"


# ✅ Nouveau filtre pour splitter une chaîne
@register.filter
def separer(value, cle):
    """Divise une chaîne par un séparateur et retourne la liste"""
    if not value:
        return []
    return value.split(cle)


@register.filter
def retirer_espaces(value):
    """Supprime les espaces au début et à la fin"""
    if not value:
        return ""
    return value.strip()
