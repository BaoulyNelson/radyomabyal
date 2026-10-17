from django.views.generic import TemplateView
from django.http import JsonResponse
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.cache import cache_page
from .forms import MessageAuditeurForm
from .models import MessageAuditeur, StatutAntenne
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


def envoyer_message_auditeur(request):
    if request.method == "POST":
        form = MessageAuditeurForm(request.POST, request.FILES)
        if form.is_valid():
            soumission = form.save(commit=False)
            if request.user.is_authenticated:
                soumission.utilisateur = request.user
            soumission.save()
            messages.success(
                request,
                "Merci ! Ton message a été envoyé à l’équipe pour modération.",
            )
            return redirect("direct:message_auditeur")
    else:
        initial = {}
        if request.user.is_authenticated:
            initial["nom"] = request.user.get_full_name() or request.user.username
            initial["courriel"] = request.user.email
        form = MessageAuditeurForm(initial=initial)

    return render(request, "direct/message_auditeur.html", {"form": form})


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
