from django.views.generic import TemplateView
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from .models import OnAirStatus
from .icecast_service import icecast_service


class LiveView(TemplateView):
    template_name = 'live/live.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        try:
            on_air = OnAirStatus.get_current()
            # print(f"[LiveView] OnAirStatus trouvé: ID={on_air.id}, is_live={on_air.is_live}")
            context['on_air_status'] = on_air
        except Exception as e:
            # print(f"[LiveView] ERREUR OnAirStatus: {e}")
            context['on_air_status'] = None
        
        return context


@cache_page(10)  # Cache pendant 10 secondes
def icecast_stats_api(request):
    """
    API endpoint pour récupérer les statistiques Icecast en temps réel
    
    Returns:
        JSON: {
            "success": true,
            "stats": {
                "is_online": bool,
                "listeners": int,
                "current_song": str,
                "bitrate": int,
                ...
            },
            "on_air": {
                "is_live": bool,
                "message": str
            }
        }
    """
    stats = icecast_service.fetch_stats()
    
    # Ajouter le statut ON AIR depuis la DB
    try:
        on_air_status = OnAirStatus.get_current()
        on_air_data = {
            'is_live': on_air_status.is_live,
            'message': on_air_status.get_display_message(),
        }
    except:
        on_air_data = {
            'is_live': False,
            'message': None,
        }
    
    response_data = {
        'success': True,
        'stats': stats,
        'on_air': on_air_data,
        'timestamp': __import__('time').time(),
    }
    
    return JsonResponse(response_data)