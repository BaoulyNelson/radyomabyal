from .models import StationSettings


def station_settings(request):
    """Make station settings available in all templates"""
    try:
        settings = StationSettings.get_settings()
    except:
        settings = None
    
    return {
        'station_settings': settings,
    }