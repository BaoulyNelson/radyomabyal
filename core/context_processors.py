# core/context_processors.py
from .models import StationSettings
from news.models import Category
from datetime import datetime

def station_settings(request):
    try:
        settings = StationSettings.get_settings()
    except:
        settings = None

    # Émission en cours
    current_show = None
    try:
        from shows.models import ScheduleBlock
        now = datetime.now()
        block = ScheduleBlock.objects.filter(
            is_active=True,
            day_of_week=now.weekday(),
            start_time__lte=now.time(),
            end_time__gte=now.time(),
        ).select_related('show').first()

        if block:
            current_show = block.show
    except Exception:
        pass

    return {
        'station_settings': settings,
        'site_config': settings,
        'nav_categories': Category.objects.order_by('order', 'name'),
        'current_show': current_show,
    }