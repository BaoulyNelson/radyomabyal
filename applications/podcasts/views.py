from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import EpisodePodcast, EtiquettePodcast, ProgressionPodcast


class ListeEpisodesView(ListView):
    model = EpisodePodcast
    template_name = "podcasts/liste.html"
    context_object_name = "episodes"
    paginate_by = 12

    def get_queryset(self):
        queryset = EpisodePodcast.objects.filter(est_publie=True).select_related(
            "emission"
        )

        # Filter by show
        identifiant_emission = self.request.GET.get("emission")
        if identifiant_emission:
            queryset = queryset.filter(emission__identifiant=identifiant_emission)

        # Filter by tag
        identifiant_etiquette = self.request.GET.get("etiquette")
        if identifiant_etiquette:
            queryset = queryset.filter(etiquettes__identifiant=identifiant_etiquette)

        # Search
        recherche = self.request.GET.get("recherche")
        if recherche:
            queryset = queryset.filter(
                Q(titre__icontains=recherche)
                | Q(description__icontains=recherche)
                | Q(emission__titre__icontains=recherche)
            )

        return queryset.distinct().order_by("-publie_le")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["etiquettes"] = EtiquettePodcast.objects.all()
        context["etiquette_actuelle"] = self.request.GET.get("etiquette", "")
        context["emission_actuelle"] = self.request.GET.get("emission", "")
        context["recherche"] = self.request.GET.get("recherche", "")
        return context


class DetailEpisodeView(DetailView):
    model = EpisodePodcast
    template_name = "podcasts/detail.html"
    context_object_name = "episode"
    slug_field = "identifiant"
    slug_url_kwarg = "identifiant"

    def get_queryset(self):
        return (
            EpisodePodcast.objects.filter(est_publie=True)
            .select_related("emission")
            .prefetch_related("etiquettes")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Related episodes from the same show
        context["episodes_lies"] = (
            EpisodePodcast.objects.filter(
                emission=self.object.emission, est_publie=True
            )
            .exclude(pk=self.object.pk)
            .order_by("-publie_le")[:4]
        )
        context["progression_podcast"] = None
        if self.request.user.is_authenticated:
            context["progression_podcast"] = ProgressionPodcast.objects.filter(
                utilisateur=self.request.user,
                episode=self.object,
            ).first()

        return context


@login_required(login_url="comptes:login")
@require_POST
def basculer_favori(request, identifiant):
    episode = get_object_or_404(
        EpisodePodcast, identifiant=identifiant, est_publie=True
    )
    progression, cree = ProgressionPodcast.objects.get_or_create(
        utilisateur=request.user,
        episode=episode,
    )
    progression.favori = True if cree else not progression.favori
    if not progression.favori and not progression.position_secondes:
        progression.delete()
    else:
        progression.save(update_fields=["favori", "modifie_le"])

    if progression.favori:
        messages.success(request, "Épisode ajouté à vos favoris.")
    else:
        messages.info(request, "Épisode retiré de vos favoris.")
    return redirect(episode.obtenir_url_absolue())


@login_required(login_url="comptes:login")
@require_POST
def sauvegarder_progression(request, identifiant):
    episode = get_object_or_404(
        EpisodePodcast, identifiant=identifiant, est_publie=True
    )
    try:
        position = max(0, int(request.POST.get("position", "0")))
    except (TypeError, ValueError):
        return JsonResponse(
            {"success": False, "error": "Position invalide."}, status=400
        )

    if episode.duration:
        duree = int(episode.duration.total_seconds())
        if duree and position >= duree:
            position = 0
    else:
        position = min(position, 31_536_000)

    progression, _ = ProgressionPodcast.objects.get_or_create(
        utilisateur=request.user,
        episode=episode,
    )
    progression.position_secondes = position
    if not position and not progression.favori:
        progression.delete()
    else:
        progression.save(update_fields=["position_secondes", "modifie_le"])
    return JsonResponse({"success": True, "position": position})
