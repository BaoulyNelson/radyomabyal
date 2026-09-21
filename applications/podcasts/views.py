from django.views.generic import ListView, DetailView
from django.db.models import Q
from .models import EpisodePodcast, EtiquettePodcast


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

        return context
