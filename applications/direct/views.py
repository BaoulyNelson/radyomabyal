import logging
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

from django.core.files.base import ContentFile
from django.views.generic import TemplateView
from django.http import JsonResponse
from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.cache import cache_page
from .forms import MessageAuditeurForm
from .models import MessageAuditeur, StatutAntenne
from .icecast_service import icecast_service

logger = logging.getLogger(__name__)
MAX_AUDIO_BYTES = 15 * 1024 * 1024


def convertir_audio_en_mp3(fichier):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg n’est pas installé sur le serveur.")

    chemins_temporaires = []
    try:
        with tempfile.NamedTemporaryFile(
            suffix=Path(fichier.name).suffix or ".audio", delete=False
        ) as source:
            chemins_temporaires.append(source.name)
            for morceau in fichier.chunks():
                source.write(morceau)

        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as sortie:
            chemin_sortie = sortie.name
            chemins_temporaires.append(chemin_sortie)

        subprocess.run(
            [
                ffmpeg,
                "-nostdin",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                source.name,
                "-map_metadata",
                "-1",
                "-vn",
                "-ac",
                "1",
                "-ar",
                "44100",
                "-codec:a",
                "libmp3lame",
                "-b:a",
                "96k",
                chemin_sortie,
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )

        taille_sortie = os.path.getsize(chemin_sortie)
        if taille_sortie == 0:
            raise ValueError("La conversion n’a produit aucun son.")
        if taille_sortie > MAX_AUDIO_BYTES:
            raise ValueError("Le MP3 converti dépasse la limite de 15 Mo.")

        return ContentFile(
            Path(chemin_sortie).read_bytes(),
            name=f"message-vocal-{uuid.uuid4().hex}.mp3",
        )
    finally:
        for chemin in chemins_temporaires:
            try:
                os.unlink(chemin)
            except FileNotFoundError:
                pass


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
            fichier_audio = form.cleaned_data.get("fichier_audio")
            if fichier_audio and Path(fichier_audio.name).suffix.lower() != ".mp3":
                try:
                    soumission.fichier_audio = convertir_audio_en_mp3(fichier_audio)
                except (OSError, RuntimeError, subprocess.SubprocessError, ValueError):
                    logger.exception("Échec de conversion du message vocal en MP3")
                    form.add_error(
                        "fichier_audio",
                        "La conversion en MP3 a échoué. Vérifie le fichier et réessaie.",
                    )
                    return render(
                        request, "direct/message_auditeur.html", {"form": form}
                    )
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
