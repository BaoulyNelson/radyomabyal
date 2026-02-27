# core/context_processors.py
from .models import StationSettings
from news.models import Category

def station_settings(request):
    try:
        settings = StationSettings.get_settings()
    except:
        settings = None

    return {
        'station_settings': settings,  # ← pour les templates radio
        'site_config': settings,        # ← pour les templates news
        'nav_categories': Category.objects.order_by('order', 'name'),
    }