from django.views.generic import ListView, DetailView
from django.shortcuts import render
from .models import Emission, CreneauHoraire


class ListeEmissionsView(ListView):
    model = Emission
    template_name = "emissions/liste.html"
    context_object_name = "emissions"
    paginate_by = 12

    def get_queryset(self):
        return Emission.objects.filter(actif=True).order_by("ordre", "titre")


class DetailEmissionView(DetailView):
    model = Emission
    template_name = "emissions/detail.html"
    context_object_name = "emission"
    slug_field = "identifiant"
    slug_url_kwarg = "identifiant"

    def get_queryset(self):
        return Emission.objects.filter(actif=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["creneaux"] = self.object.obtenir_creneaux()
        context["derniers_episodes"] = self.object.obtenir_derniers_episodes(nombre=10)
        return context


def afficher_grille(request):
    """Afficher la grille hebdomadaire."""

    # Get all schedule blocks grouped by day
    schedule_data = {}
    for day_num in range(7):
        nom_jour = dict(CreneauHoraire.JOURS_SEMAINE)[day_num]
        creneaux = (
            CreneauHoraire.objects.filter(jour_semaine=day_num, actif=True)
            .select_related("emission")
            .order_by("heure_debut")
        )
        schedule_data[nom_jour] = creneaux

    context = {
        "grille": schedule_data,
        "jours_semaine": [jour[1] for jour in CreneauHoraire.JOURS_SEMAINE],
    }

    return render(request, "emissions/grille.html", context)
