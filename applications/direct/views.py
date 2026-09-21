from django.views.generic import TemplateView
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from .models import StatutAntenne
from .icecast_service import icecast_service


class LiveView(TemplateView):
    template_name = "direct/direct.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        try:
            statut_actuel = StatutAntenne.obtenir_actuel()
            context["statut_antenne"] = statut_actuel
        except Exception:
            context["statut_antenne"] = None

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
        statut_antenne = StatutAntenne.obtenir_actuel()
        on_air_data = {
            "est_en_direct": statut_antenne.est_en_direct,
            "message": statut_antenne.obtenir_message_affiche(),
        }
    except Exception:
        on_air_data = {
            "est_en_direct": False,
            "message": None,
        }

    response_data = {
        "success": True,
        "stats": stats,
        "on_air": on_air_data,
        "timestamp": __import__("time").time(),
    }

    return JsonResponse(response_data)
