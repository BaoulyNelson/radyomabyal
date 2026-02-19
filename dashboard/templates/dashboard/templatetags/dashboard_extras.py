from django import template
from live.icecast_service import icecast_service

register = template.Library()


@register.inclusion_tag('dashboard/components/icecast_widget.html')
def icecast_stats_widget():
    """
    Template tag pour afficher le widget de stats Icecast dans le dashboard
    
    Usage:
        {% load dashboard_extras %}
        {% icecast_stats_widget %}
    """
    stats = icecast_service.fetch_stats()
    
    return {
        'stats': stats,
        'is_online': stats.get('is_online', False) if stats else False,
        'listeners': stats.get('listeners', 0) if stats else 0,
        'current_song': stats.get('current_song', 'N/A') if stats else 'N/A',
    }


@register.simple_tag
def get_icecast_listeners():
    """
    Récupère uniquement le nombre d'auditeurs
    
    Usage:
        {% load dashboard_extras %}
        {% get_icecast_listeners %}
    """
    return icecast_service.get_listener_count()


@register.simple_tag
def is_stream_online():
    """
    Vérifie si le flux est en ligne
    
    Usage:
        {% load dashboard_extras %}
        {% is_stream_online %}
    """
    return icecast_service.is_stream_online()